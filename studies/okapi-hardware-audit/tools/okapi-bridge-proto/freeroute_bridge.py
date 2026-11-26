"""Route chosen nets of a KiCad board with Freerouting while every existing track stays where it is.

usage: freeroute_bridge.py <board.kicad_pcb> <work dir> NET [NET ...]

1. Copies the board into the work dir (which must be new) and records every track and via.
2. Makes an "obstacle board" from the copy: every pad that is not on a chosen net loses its net, and the
   copper pours are removed. The other nets' tracks keep their nets (KiCad's export drops a netless track)
   and are fixed, with no pin left for Freerouting to connect. What is left to route is the chosen nets. (Two things were tried first and did not work on Okapi: the whole board, where
   Freerouting counts every pin that a pour joins as unrouted, 786 items; and a second net class passed to
   -inc, which it did not honor in its fan-out stage and which left 792 items unrouted.)
3. Locks every track and via, exports a Specctra DSN with pcbnew (KiCad writes a locked track as fixed), and
   runs Freerouting 2.5.0 on one thread with its GUI, analytics, API and MCP servers off.
4. Imports the session into the obstacle board, takes the tracks and vias that are new, and adds exactly
   those to a fresh copy of the real board with their nets, saved as routed.kicad_pcb. The real board's
   own copper is never passed through the import.

It writes nothing outside the work dir. KiCad's DRC on the project's own copy is the judge afterwards.
"""
import json, os, re, shutil, subprocess, sys
import pcbnew

JAVA = os.path.expanduser('~/.local/share/freerouting/jre25/jdk-25.0.5.1+2-jre/bin/java')
JAR = os.path.expanduser('~/.local/share/freerouting/freerouting-2.5.0.jar')
board, work, nets = sys.argv[1], sys.argv[2], sys.argv[3:]
assert nets and not os.path.exists(work), 'give nets, and a work dir that does not exist yet'
os.makedirs(work)
MM = pcbnew.ToMM


def key(t):
    if t.GetClass() == 'PCB_VIA':
        p = t.GetPosition()
        return ('via', t.GetNetname(), round(MM(p.x), 4), round(MM(p.y), 4), round(MM(t.GetWidth(pcbnew.F_Cu)), 4), round(MM(t.GetDrill()), 4))
    s, e = t.GetStart(), t.GetEnd()
    a, c = sorted([(round(MM(s.x), 4), round(MM(s.y), 4)), (round(MM(e.x), 4), round(MM(e.y), 4))])
    return ('trk', t.GetNetname(), t.GetLayerName(), a, c, round(MM(t.GetWidth()), 4))


src = os.path.join(work, 'board.kicad_pcb')
shutil.copy(board, src)
pro = os.path.splitext(board)[0] + '.kicad_pro'      # the net class's clearance lives in the project file:
assert os.path.exists(pro), 'no project file beside the board'   # without it KiCad exports its 0.2 mm default
shutil.copy(pro, os.path.join(work, 'board.kicad_pro'))
shutil.copy(pro, os.path.join(work, 'obstacle.kicad_pro'))
real = pcbnew.LoadBoard(src)
before = sorted(key(t) for t in real.GetTracks())
print('recorded', len(before), 'tracks and vias')

# ---- the obstacle board
obs_path = os.path.join(work, 'obstacle.kicad_pcb')
shutil.copy(board, obs_path)
b = pcbnew.LoadBoard(obs_path)
for z in list(b.Zones()):
    if not z.GetIsRuleArea():
        b.RemoveNative(z)
stripped = 0
for fp in b.GetFootprints():
    for pad in fp.Pads():
        if pad.GetNetname() not in nets:
            pad.SetNetCode(0); stripped += 1
for t in b.GetTracks():
    t.SetLocked(True)      # tracks keep their nets: KiCad's export drops a track that has none
obs_before = set(key(t) for t in b.GetTracks())
dsn = os.path.join(work, 'board.dsn')
assert pcbnew.ExportSpecctraDSN(b, dsn)
text = open(dsn, encoding='utf-8').read()
# The export carries one clearance per class. The board's 6 mil rules around vias and through-hole pads
# (Okapi.kicad_dru) are written here by Specctra clearance type, and FR_WIDTH (um) narrows the track for fine work.
extra = ''.join('\n      (clearance 152.4 (type %s))' % k for k in ('wire_via', 'via_via', 'pin_via', 'wire_pin'))
text, n_rules = re.subn(r'(\(clearance 127\))', r'\1' + extra, text)
if os.environ.get('FR_WIDTH'):
    text = text.replace('(width 200)', '(width %s)' % os.environ['FR_WIDTH'])
open(dsn, 'w', encoding='utf-8').write(text)
print('6 mil clearance types written into %d rule blocks; track width %s um' % (n_rules, os.environ.get('FR_WIDTH', '200')))
print('clearances in the DSN:', sorted(set(re.findall(r'\(clearance [^)]*\)', text))))
print('obstacle board: %d pads made netless; DSN holds %d fixed items and %d nets' % (stripped, text.count('(type fix)'), text.count('\n    (net ')))

# ---- Freerouting
ses = os.path.join(work, 'board.ses')
cmd = [JAVA, '-Djava.awt.headless=true', '-jar', JAR, '--gui.enabled=false',
       '--usage_and_diagnostic_data.disable_analytics=true', '--profile.allow_telemetry=false',
       '--api_server.enabled=false', '--mcp_server.enabled=false',
       '-de', dsn, '-do', ses, '--router.autorouter.max_passes=%s' % os.environ.get('PASSES', '10'), '-mt', '1']
log = open(os.path.join(work, 'freerouting.log'), 'w')
try:
    rc = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, timeout=int(os.environ.get('TIMEOUT', '480'))).returncode
except subprocess.TimeoutExpired:
    rc = 'timeout'
log.close()
print('Freerouting exit:', rc, '; session file:', os.path.exists(ses))
for line in open(os.path.join(work, 'freerouting.log')):
    if re.search(r'Auto-routing (pass|stage)|Fanout stage|Exception|violation|Optimiz', line):
        print('  ', line.strip()[24:190])
if not os.path.exists(ses):
    sys.exit(1)

# ---- take only what is new, and add it to the real board
assert pcbnew.ImportSpecctraSES(b, ses)
new_items = [t for t in b.GetTracks() if key(t) not in obs_before]
summary = {}
for t in new_items:
    net = t.GetNetname()
    assert net in nets, ('Freerouting added copper to a net that was not chosen', net)
    ni = real.FindNet(net)
    d = summary.setdefault(net, {'tracks': 0, 'vias': 0, 'mm': 0.0, 'layers': set()})
    if t.GetClass() == 'PCB_VIA':
        v = pcbnew.PCB_VIA(real); v.SetPosition(t.GetPosition()); v.SetWidth(pcbnew.F_Cu, t.GetWidth(pcbnew.F_Cu))
        v.SetDrill(t.GetDrill()); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(ni); real.Add(v); d['vias'] += 1
    else:
        s = pcbnew.PCB_TRACK(real); s.SetStart(t.GetStart()); s.SetEnd(t.GetEnd()); s.SetWidth(t.GetWidth())
        s.SetLayer(t.GetLayer()); s.SetNet(ni); real.Add(s)
        d['tracks'] += 1; d['mm'] += MM(t.GetLength()); d['layers'].add(t.GetLayerName())
after = set(key(t) for t in real.GetTracks())
lost = [k for k in before if k not in after]
out = os.path.join(work, 'routed.kicad_pcb')
real.Save(out)
print('existing tracks and vias lost or changed:', len(lost))
print('added:')
for net in nets:
    d = summary.get(net)
    print('   %-26s %s' % (net, 'nothing' if not d else '%2d segments, %6.2f mm, %d vias, %s' % (d['tracks'], d['mm'], d['vias'], ' '.join(sorted(d['layers'])))))
print('wrote', out)

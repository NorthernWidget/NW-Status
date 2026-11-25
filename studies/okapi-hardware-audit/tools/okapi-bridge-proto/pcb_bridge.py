"""Okapi prototype: the SC16IS752IPW bridge on the board (Project-Okapi #80), placed and routed.

usage: pcb_bridge.py place <board.kicad_pcb>      add U46, XTAL2, C62, C63, C64 on the top side
       pcb_bridge.py route <board.kicad_pcb>      lift what the new parts displace, re-net the UART arms, route

Between the two, the footprints are linked to the schematic and their pads given the schematic's nets
(link_paths.py and rename_nets.py --pads, NW-Tests/kicad). KiCad's DRC judges the result afterwards.

The bridge sits south-west of IC1, at the place the room study found once six nets are lifted
(okapi-telemetry-room-study.md). This is a prototype: valid copper, not Andy's layout.
"""
import os, sys, math, json
import pcbnew
from router import Router, MM, IU, F, B

LIB = '/home/awickert/Dropbox/NorthernWidget/github/NW-Cold-Silicon/nw-cold-silicon.pretty'
# reference: (footprint, x, y, rotation, value)
PARTS = {
    # rot 90: pins 3 and 4 (TXA, RXA) sit over the PRIME arm, pins 23 and 24 (TXB, RXB) face the trunk to IC1,
    # pin 5 (RESET) is beside RST, and pins 13 and 14 (SCL, SDA) are beside the I2C tracks
    'U46': ('TSSOP28', 139.30, 112.70, 90, 'SC16IS752IPW'),
    'XTAL2': ('CRYSTAL_3.2X2.5_4-SMD', 132.40, 107.10, 90, 'open (#80)'),
    'C62': ('C0402', 134.50, 105.60, 90, 'open (#80)'),
    'C63': ('C0402', 132.30, 109.70, 0, 'open (#80)'),
    'C64': ('C0402', 139.62, 117.46, 0, '0.1uF'),               # 1.90 mm from U46's VDD pad
}
WINDOW = (118.0, 96.0, 172.0, 142.0)
mode, path = sys.argv[1], sys.argv[2]
b = pcbnew.LoadBoard(path)


def courtyard_box(fp, grow=0.0):
    c = fp.GetCourtyard(pcbnew.F_CrtYd)
    bb = c.BBox() if c.OutlineCount() else fp.GetBoundingBox(False)
    return (MM(bb.GetX()) - grow, MM(bb.GetY()) - grow, MM(bb.GetRight()) + grow, MM(bb.GetBottom()) + grow)


if mode == 'place':
    io = pcbnew.PCB_IO_KICAD_SEXPR()
    for ref, (name, x, y, rot, value) in PARTS.items():
        old = [f for f in b.GetFootprints() if f.GetReference() == ref]
        if old:                                   # already on the board: move it
            old[0].SetPosition(pcbnew.VECTOR2I(IU(x), IU(y))); old[0].SetOrientationDegrees(rot)
            print('moved', ref, 'to (%.2f, %.2f) rot %d' % (x, y, rot))
            continue
        fp = io.FootprintLoad(LIB, name)
        fp.SetFPID(pcbnew.LIB_ID('nw-cold-silicon', name))
        fp.SetReference(ref); fp.SetValue(value)
        fp.Reference().SetVisible(False)          # references are hidden on this board
        fp.SetPosition(pcbnew.VECTOR2I(IU(x), IU(y))); fp.SetOrientationDegrees(rot)
        b.Add(fp)
        print('placed', ref, name, 'at (%.2f, %.2f) rot %d' % (x, y, rot))
    b.Save(path)
    sys.exit(0)

assert mode == 'route'
r = Router(b, WINDOW, b_cost=1.4, via_cost=3.0)
failed = []
by_ref = {f.GetReference(): f for f in b.GetFootprints()}
new = [by_ref[k] for k in PARTS]
report = {'lifted': {}, 'renetted': {}, 'routed': []}

# 1. lift every track and via of another net that comes within the clearance of a new pad. A track that
#    passes under a new part's body, between its pad rows, stays where it is.
LIFT_CLR = 0.1524 + 0.02
newpads = []
for fp in new:
    for p in fp.Pads():
        poly = pcbnew.SHAPE_POLY_SET()
        p.TransformShapeToPolygon(poly, F, IU(LIFT_CLR), IU(0.005), pcbnew.ERROR_OUTSIDE)
        newpads.append((p.GetNetname(), poly, p.GetBoundingBox()))


def crosses(t):
    if t.GetClass() != 'PCB_VIA' and t.GetLayer() != F:
        return False                        # the parts are on the top side; bottom tracks stay
    tp = pcbnew.SHAPE_POLY_SET()
    t.TransformShapeToPolygon(tp, F, 0, IU(0.005), pcbnew.ERROR_OUTSIDE)
    tb = t.GetBoundingBox(); tb.Inflate(IU(0.3))
    for net, poly, bb in newpads:
        if net == t.GetNetname() or not tb.Intersects(bb):
            continue
        x = pcbnew.SHAPE_POLY_SET(poly)
        x.BooleanIntersection(tp)
        if x.OutlineCount() > 0:
            return True
    return False


def keep_runs(t):
    """The parts of a colliding track that stay: runs of the segment clear of every new pad's halo."""
    s, e = t.GetStart(), t.GetEnd()
    xa, ya, xb, yb = MM(s.x), MM(s.y), MM(e.x), MM(e.y)
    L = math.hypot(xb - xa, yb - ya); m = max(1, int(L / 0.01))
    halo = MM(t.GetWidth()) / 2 + 0.03
    polys = []
    for net, poly, bb in newpads:
        if net != t.GetNetname():
            q = pcbnew.SHAPE_POLY_SET(poly); q.Inflate(IU(halo), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, IU(0.005))
            polys.append(q)
    runs = []; cur = None
    for k in range(m + 1):
        x = xa + (xb - xa) * k / m; y = ya + (yb - ya) * k / m
        hit = any(q.Contains(pcbnew.VECTOR2I(IU(x), IU(y))) for q in polys)
        if not hit:
            cur = [(x, y), (x, y)] if cur is None else [cur[0], (x, y)]
        elif cur is not None:
            runs.append(cur); cur = None
    if cur is not None:
        runs.append(cur)
    return [r_ for r_ in runs if math.hypot(r_[1][0] - r_[0][0], r_[1][1] - r_[0][1]) > 0.15]


for t in list(b.GetTracks()):
    if crosses(t):
        net = t.GetNetname()
        d = report['lifted'].setdefault(net, [0, 0.0, 0])
        if t.GetClass() == 'PCB_VIA':
            d[0] += 1; d[2] += 1
            b.RemoveNative(t)
            continue
        kept = keep_runs(t)
        gone = MM(t.GetLength()) - sum(math.hypot(c[1][0] - c[0][0], c[1][1] - c[0][1]) for c in kept)
        d[0] += 1; d[1] = round(d[1] + gone, 2)
        for (a0, a1) in kept:                 # the track is cut at the pads; what is clear of them stays in place
            n_ = pcbnew.PCB_TRACK(b)
            n_.SetStart(pcbnew.VECTOR2I(IU(a0[0]), IU(a0[1]))); n_.SetEnd(pcbnew.VECTOR2I(IU(a1[0]), IU(a1[1])))
            n_.SetWidth(t.GetWidth()); n_.SetLayer(t.GetLayer()); n_.SetNet(t.GetNet())
            b.Add(n_)
        b.RemoveNative(t)
displaced = sorted(report['lifted'])
print('lifted:', {k: v for k, v in report['lifted'].items()})

# 2. the UART arms: the star at IC1 goes, and each arm takes the net of the level shifter it reaches
for old in ('TX_EXT', 'RX_EXT'):
    # connected groups of the old net's tracks, by touching ends
    trk = [t for t in b.GetTracks() if t.GetNetname() == old]
    parent = {id(t): id(t) for t in trk}
    byid = {id(t): t for t in trk}

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a

    def ends(t):
        return [t.GetPosition()] if t.GetClass() == 'PCB_VIA' else [t.GetStart(), t.GetEnd()]

    for a in trk:
        for c in trk:
            if a is c or find(id(a)) == find(id(c)):
                continue
            same_layer = a.GetClass() == 'PCB_VIA' or c.GetClass() == 'PCB_VIA' or a.GetLayer() == c.GetLayer()
            if same_layer and any(c.HitTest(e, IU(0.01)) for e in ends(a)):
                parent[find(id(a))] = find(id(c))
    groups = {}
    for t in trk:
        groups.setdefault(find(id(t)), []).append(t)
    for g in groups.values():
        hit = {}
        for fp in b.GetFootprints():
            for p in fp.Pads():
                if p.GetNetname() in ('TX_PRIME', 'RX_PRIME', 'TX_SEC', 'RX_SEC', old):
                    for t in g:
                        lay = None if t.GetClass() == 'PCB_VIA' else t.GetLayer()
                        if (lay is None or p.IsOnLayer(lay)) and any(p.HitTest(e, IU(0.01)) for e in ends(t)):
                            hit[fp.GetReference() + '.' + p.GetNumber()] = p.GetNetname()
        targets = {v for v in hit.values() if v != old}
        if len(targets) == 1:
            net = b.FindNet(targets.pop())
            for t in g:
                t.SetNet(net)
            report['renetted'].setdefault(net.GetNetname(), 0)
            report['renetted'][net.GetNetname()] += len(g)
        else:
            # the trunk at IC1 (it reached both arms before the lift) or a loose piece: removed
            for t in g:
                b.RemoveNative(t)
            report['renetted'].setdefault('removed from ' + old, 0)
            report['renetted']['removed from ' + old] += len(g)
ic1 = by_ref['IC1']
for p in ic1.Pads():
    if p.GetNumber() in ('11', '12'):
        for t in list(b.GetTracks()):
            if t.GetNetname() in ('TX_PRIME', 'RX_PRIME', 'TX_SEC', 'RX_SEC') and t.GetClass() != 'PCB_VIA' and \
                    t.GetLayer() == F and (p.HitTest(t.GetStart(), IU(0.01)) or p.HitTest(t.GetEnd(), IU(0.01))):
                report['renetted']['cut at IC1.' + p.GetNumber()] = t.GetNetname()
                b.RemoveNative(t)
print('re-netted:', report['renetted'])


def note(net, fn):
    try:
        res = fn()
    except RuntimeError as e:
        failed.append(str(e)); print('NO ROUTE:', e); return
    for item in res:
        report['routed'].append([net] + list(item))
    print('routed', net, res)


islands = r.drop_islands([n_ for n_ in displaced if n_ not in ('GND', '3V3_AUX', '3V3_CORE', 'TX_EXT', 'RX_EXT')] + ['TX_PRIME', 'RX_PRIME', 'TX_SEC', 'RX_SEC'])
print('cut-off pieces and stubs removed before routing:', islands)
report['islands_removed'] = islands
if os.environ.get('STOP_AFTER_LIFT'):
    b.Save(os.environ['STOP_AFTER_LIFT']); sys.exit(0)
# 3. route: the bridge's short landings first, then the nets it displaced, then its clock and supply
order = ['TX_PRIME', 'RX_PRIME', 'SDA_OB', 'SCL', 'RST', 'TX_SEC', 'RX_SEC']
order += [n for n in displaced if n not in order and n not in ('TX_EXT', 'RX_EXT', '', 'GND', '3V3_AUX', '3V3_CORE')]
order += ['/GPIO_Expander/BR_XTAL1', '/GPIO_Expander/BR_XTAL2']
for net in order:
    note(net, lambda: r.join(net))
for net in ('GND', '3V3_AUX'):
    pads = ['%s.%s' % (fp.GetReference(), p.GetNumber()) for fp in new for p in fp.Pads() if p.GetNetname() == net]
    note(net, lambda: r.attach(net, pads))
removed = 0      # stubs left by the cuts stay; DRC lists them, and they are Andy's to tidy
print('dead-end stubs removed:', removed)
report['stubs_removed'] = removed
report['failed'] = failed
print('failed:', failed)
b.Save(path)
json.dump(report, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'route_report.json'), 'w'), indent=1)

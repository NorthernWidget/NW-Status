"""Okapi prototype, stage 3 of the routing notes: make the room for the bridge and route only what that disturbs.

usage: make_room.py <board.kicad_pcb, a scratch copy> [orders] [seed]

The room is S1's old ground: x 160.75 to 167.50, y 112.75 to 122.15 on the top layer (ROOM below). The gates
U11 and U14 south of it can only be reached from the north, so 1.2 mm is left between them and the room. To make it:
1. the 3V3_AUX track on its east side is displaced 1.01 mm east along its own diagonal (two corners where
   there were seven);
2. switch S1 goes to the clear western pocket, (133.3, 106.4) at 270 degrees, pins east and lever west. Its
   gates U11 and U14 stay: their outputs go to U17 and U18 beside them, so moving them would trade one long
   line for three;
3. the top tracks under S1's new land are cut, and FAULT_SEC's top run and via inside the room are removed;
4. a fence of top-layer tracks on a net of its own fills the room while the router works, so that nothing is
   laid through it, and is removed at the end. The 0.8 mm strip west of the room is left for vias;
5. everything disturbed is routed again with router.py on a 0.025 mm grid, in random orders until one
   completes: FAULT_SEC, RST, LOG_INT, Net-(JP4-Pad2), S1's own line to U11 and U14, and S1's supply and ground.

It writes the board in place and prints what it cut and what each job laid. The gate is KiCad's DRC on the
project's copy: no errors and nothing unconnected, with the room empty.
"""
import math, random, sys
import pcbnew
from router import Router, MM, IU, F

path = sys.argv[1]
ORDERS = int(sys.argv[2]) if len(sys.argv) > 2 else 6
random.seed(int(sys.argv[3]) if len(sys.argv) > 3 else 1)
ROOM = (160.75, 112.75, 167.50, 122.15)
S1_TO = (133.3, 106.4, 270)     # pads disturb only RST and both locating holes clear all copper (scan, 2026-11-26)
WINDOW = (117.0, 95.0, 180.0, 148.0)
FENCE = 'ROOM_KEEP'
V = lambda x, y: pcbnew.VECTOR2I(IU(x), IU(y))


def track(b, p, q, w, net, layer=F):
    k = pcbnew.PCB_TRACK(b)
    k.SetStart(V(*p)); k.SetEnd(V(*q)); k.SetWidth(IU(w)); k.SetLayer(layer); k.SetNet(net); b.Add(k)


def shift_3v3_aux(b):
    old = [((168.20, 111.54), (166.89, 112.85)), ((166.89, 112.85), (166.89, 118.94)), ((166.89, 118.94), (167.25, 119.30)),
           ((167.25, 119.30), (167.25, 120.37)), ((167.25, 120.37), (166.89, 120.73)), ((166.89, 120.73), (166.89, 121.64)),
           ((166.89, 121.64), (166.89, 122.71)), ((166.89, 122.71), (165.40, 124.20))]
    near = lambda p, q: abs(p[0] - q[0]) < 0.02 and abs(p[1] - q[1]) < 0.02
    n = 0
    for t in list(b.GetTracks()):
        if t.GetNetname() == '3V3_AUX' and t.GetClass() != 'PCB_VIA' and t.GetLayer() == F:
            s = (MM(t.GetStart().x), MM(t.GetStart().y)); e = (MM(t.GetEnd().x), MM(t.GetEnd().y))
            if any((near(s, p) and near(e, q)) or (near(s, q) and near(e, p)) for p, q in old):
                b.RemoveNative(t); n += 1
    assert n == len(old), ('3V3_AUX segments found', n)
    net = b.FindNet('3V3_AUX')
    track(b, (168.20, 111.54), (167.90, 111.84), 0.305, net)
    track(b, (167.90, 111.84), (167.90, 121.70), 0.305, net)
    track(b, (167.90, 121.70), (165.40, 124.20), 0.1524, net)      # the board's minimum, as the thin run it replaces


def cut(b, rect, nets=None):
    """Cut top tracks at the rect's edge and remove vias inside it. Returns {net: mm removed}."""
    inside = lambda x, y: rect[0] <= x <= rect[2] and rect[1] <= y <= rect[3]
    gone = {}
    for t in list(b.GetTracks()):
        name = t.GetNetname()
        if nets and name not in nets:
            continue
        if t.GetClass() == 'PCB_VIA':
            q = t.GetPosition()
            if rect[0] - 0.26 <= MM(q.x) <= rect[2] + 0.26 and rect[1] - 0.26 <= MM(q.y) <= rect[3] + 0.26:
                gone[name] = gone.get(name, 0.0); b.RemoveNative(t)
            continue
        if t.GetLayer() != F:
            continue
        sx, sy, ex, ey = MM(t.GetStart().x), MM(t.GetStart().y), MM(t.GetEnd().x), MM(t.GetEnd().y)
        L = math.hypot(ex - sx, ey - sy); m = max(1, int(L / 0.01))
        runs = []; cur = None
        for k in range(m + 1):
            x = sx + (ex - sx) * k / m; y = sy + (ey - sy) * k / m
            if not inside(x, y):
                cur = [(x, y), (x, y)] if cur is None else [cur[0], (x, y)]
            elif cur is not None:
                runs.append(cur); cur = None
        if cur is not None:
            runs.append(cur)
        kept = sum(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) for p0, p1 in runs)
        if kept > L - 0.02:
            continue
        gone[name] = gone.get(name, 0.0) + L - kept
        for p0, p1 in runs:
            if math.hypot(p1[0] - p0[0], p1[1] - p0[1]) > 0.15:
                k_ = pcbnew.PCB_TRACK(b)
                k_.SetStart(V(*p0)); k_.SetEnd(V(*p1)); k_.SetWidth(t.GetWidth()); k_.SetLayer(F); k_.SetNet(t.GetNet()); b.Add(k_)
        b.RemoveNative(t)
    return gone


def trim(b, nets):
    """Shorten each dead-end track of the nets back to the last point where something joins it.

    router.py's prune removes a whole segment whose end touches nothing, and a segment that a new track meets
    in its middle then loses the part that carries the connection (FAULT_SEC lost U41 that way). This keeps
    that part and removes only the tail.
    """
    tol = IU(0.01)
    again = True
    while again:
        again = False
        for net in nets:
            trk = [t for t in b.GetTracks() if t.GetNetname() == net]
            segs = [t for t in trk if t.GetClass() != 'PCB_VIA']; vias = [t for t in trk if t.GetClass() == 'PCB_VIA']
            pads = [p for f in b.GetFootprints() for p in f.Pads() if p.GetNetname() == net]
            for s in segs:
                def joined(pt):
                    return any(o is not s and o.GetLayer() == s.GetLayer() and o.HitTest(pt, tol) for o in segs) or \
                           any(v.HitTest(pt, tol) for v in vias) or any(p.HitTest(pt, tol) and p.IsOnLayer(s.GetLayer()) for p in pads)
                for which in (0, 1):
                    end = s.GetEnd() if which else s.GetStart(); other = s.GetStart() if which else s.GetEnd()
                    if joined(end):
                        continue
                    marks = [o.GetStart() for o in segs if o is not s and o.GetLayer() == s.GetLayer()] + \
                            [o.GetEnd() for o in segs if o is not s and o.GetLayer() == s.GetLayer()] + [v.GetPosition() for v in vias]
                    on = [m for m in marks if s.HitTest(m, tol)]
                    if on:                      # keep up to the joining point nearest the dead end
                        m = min(on, key=lambda q: math.hypot(q.x - end.x, q.y - end.y))
                        if which:
                            s.SetEnd(m)
                        else:
                            s.SetStart(m)
                        if math.hypot(s.GetEnd().x - s.GetStart().x, s.GetEnd().y - s.GetStart().y) < IU(0.02):
                            b.RemoveNative(s)
                    else:
                        b.RemoveNative(s)
                    again = True
                    break
                if again:
                    break
            if again:
                break


def prepare():
    b = pcbnew.LoadBoard(path)
    shift_3v3_aux(b)
    s1 = [f for f in b.GetFootprints() if f.GetReference() == 'S1'][0]
    old3 = [p for p in s1.Pads() if p.GetNumber() == '3'][0].GetBoundingBox()
    old3 = (MM(old3.GetLeft()), MM(old3.GetTop()), MM(old3.GetRight()), MM(old3.GetBottom()))
    gone = {}
    for t in list(b.GetTracks()):                         # S1's own line is laid again whole; its ground stub goes
        ends = [t.GetPosition()] if t.GetClass() == 'PCB_VIA' else [t.GetStart(), t.GetEnd()]
        at_pad3 = any(old3[0] - 0.05 <= MM(e.x) <= old3[2] + 0.05 and old3[1] - 0.05 <= MM(e.y) <= old3[3] + 0.85 and MM(e.x) > 0 for e in ends)
        s1p_lead = t.GetNetname() == 'Net-(S1-P)' and all(MM(e.y) < 122.6 for e in ends)   # the two segments from S1 pin 2;
        if s1p_lead or (t.GetNetname() == 'GND' and t.GetClass() != 'PCB_VIA' and t.GetLayer() == F and at_pad3):
            gone[t.GetNetname()] = gone.get(t.GetNetname(), 0.0) + (0 if t.GetClass() == 'PCB_VIA' else MM(t.GetLength()))
            b.RemoveNative(t)
    for t in list(b.GetTracks()):                         # the gates' own ground link ran through S1's lead: put it back
        if t.GetNetname() == 'GND' and t.GetClass() != 'PCB_VIA' and t.GetLayer() == F and \
           all(161.9 < MM(e.x) < 163.0 and 123.2 < MM(e.y) < 123.3 for e in (t.GetStart(), t.GetEnd())):
            b.RemoveNative(t)                             # as one straight segment at the hand-routed width
    track(b, (161.948, 123.253), (162.926, 123.253), 0.1524, b.FindNet('GND'))
    s1.SetPosition(V(S1_TO[0], S1_TO[1])); s1.SetOrientationDegrees(S1_TO[2])
    xs = []; ys = []
    for p in s1.Pads():
        q = p.GetBoundingBox(); xs += [MM(q.GetLeft()), MM(q.GetRight())]; ys += [MM(q.GetTop()), MM(q.GetBottom())]
    for n, v in cut(b, (min(xs) - 0.35, min(ys) - 0.35, max(xs) + 0.35, max(ys) + 0.35)).items():
        gone[n] = gone.get(n, 0.0) + v
    for n, v in cut(b, ROOM).items():
        gone[n] = gone.get(n, 0.0) + v
    for t in list(b.GetTracks()):                         # FAULT_SEC's bottom runs under and south of the room go too:
        if t.GetNetname() == 'FAULT_SEC' and t.GetClass() != 'PCB_VIA' and t.GetLayer() != F:   # they wall off the gates
            if all(159.9 < MM(e.x) < 167.0 and 116.2 < MM(e.y) < 123.0 for e in (t.GetStart(), t.GetEnd())):
                gone['FAULT_SEC'] = gone.get('FAULT_SEC', 0.0) + MM(t.GetLength()); b.RemoveNative(t)
    fence = pcbnew.NETINFO_ITEM(b, FENCE); b.Add(fence)
    y = ROOM[1] + 0.25
    while y <= ROOM[3] - 0.25 + 1e-6:
        track(b, (ROOM[0] + 0.25, y), (ROOM[2] - 0.25, y), 0.5, fence)
        y += 0.5
    return b, gone


best = None
for k in range(ORDERS):
    b, gone = prepare()
    r = Router(b, WINDOW, grid=0.025, b_cost=1.2, via_cost=1.5, turn_cost=0.05); r.margin = 0.006
    r.clr_via = 0.16                    # 6 mil around vias, with a little over: one run laid a track 0.15 mm from a via
    moved = sorted(n for n in gone if n not in ('GND', '3V3_AUX', FENCE))
    r.drop_islands(moved)
    if k == 0:
        print('cut, mm of track by net:', {n: round(v, 2) for n, v in gone.items()})
        print('room kept clear: x %.2f..%.2f, y %.2f..%.2f; S1 to (%.1f, %.1f) at %d degrees' % ((ROOM[0], ROOM[2], ROOM[1], ROOM[3]) + S1_TO), flush=True)
    jobs = {n: ('join', n, None) for n in moved}
    jobs['S1 supply'] = ('attach', '3V3_AUX', ['S1.1'])
    jobs['S1 ground'] = ('attach', 'GND', ['S1.3'])
    order = list(jobs)
    if k:
        random.shuffle(order)
    bad = []; laid = []
    for j in order:
        kind, n, pads = jobs[j]
        try:
            res = r.join(n) if kind == 'join' else r.attach(n, pads)
            laid.append('%s %.2f mm, %d vias' % (j, sum(x[-2] for x in res), sum(x[-1] for x in res)))
        except (RuntimeError, AssertionError) as e:
            bad.append(j)
    trim(b, moved)
    print('order %d (%s): failed: %s' % (k, ' > '.join(order), ', '.join(bad) or 'none'), flush=True)
    if best is None or len(bad) < best[0]:
        for t in list(b.GetTracks()):
            if t.GetNetname() == FENCE:
                b.RemoveNative(t)
        b.Save(path + '.best')
        best = (len(bad), k, laid, bad)
    if not bad:
        break
print('kept order %d, failed %d:' % (best[1], best[0]), best[3])
for line in best[2]:
    print('   laid', line)

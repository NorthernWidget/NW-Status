"""Okapi prototype: try the HVQFN32 bridge, with its crystal and capacitors, at a site that existing tracks cross.

usage: site_trials.py <master Okapi.kicad_pcb> <out dir> CX CY [orders per configuration] [seed]

For each of four rotations and two channel mappings, in memory:
1. places U46 at (CX, CY), then XTAL2, C62, C63 and C64 at the nearest spots that hit no pad, preferring
   spots with little top copper beneath;
2. clears the ground under each new part: top tracks are cut at the edge of the part's land (0.35 mm margin),
   vias inside it are removed, and what is left stranded of a signal net is dropped;
3. gives the UART trunk's pieces their new nets by the level shifter that each still reaches;
4. routes everything again with router.py on a 0.025 mm grid, in several random orders: the nets it cut
   (the "moves"), then the bridge's own.

Nothing is written to the project. Each trial's board goes to the out dir, and each line printed says which
jobs failed. IC1's pads 11 and 12 are left on the trunk unless CUT_IC1 is set, which a site away from the
trunk needs. SHARED leaves the trunk whole on channel A, both level shifters on it as they are today, and
routes no channel B. S1_TO (x,y,orientation) moves switch S1 first and routes its three nets again, and
AUX_SHIFT displaces the 3V3_AUX track east of S1's old ground, PARTS fixes part places by hand, and
TRUNK_CUT (x0,y0,x1,y1) opens the trunk on both layers where it does not pass under a new part. ROTS, MAPS and WINDOW (x0,y0,x1,y1) in the environment narrow or widen a run.
KiCad's DRC on the project's own copy is the judge of a trial that is kept.
"""
import math, os, random, sys
import pcbnew
from router import Router, MM, IU, F

LIB = '/home/awickert/Dropbox/NorthernWidget/github/NW-Cold-Silicon/nw-cold-silicon.pretty'
src, outdir, CX, CY = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
ORDERS = int(sys.argv[5]) if len(sys.argv) > 5 else 3
random.seed(int(sys.argv[6]) if len(sys.argv) > 6 else 1)
os.makedirs(outdir, exist_ok=True)
MARGIN = 0.35
POWER = ('GND', '3V3_AUX', '3V3_CORE', '3V3_CORE_ISO', '5V_AUX', 'PARTICLE_VCC')
io = pcbnew.PCB_IO_KICAD_SEXPR()


def net(b, name):
    n = b.FindNet(name)
    if n is None:
        n = pcbnew.NETINFO_ITEM(b, name); b.Add(n)
    return n


def land(fp):
    xs = []; ys = []
    for p in fp.Pads():
        q = p.GetBoundingBox()
        xs += [MM(q.GetLeft()), MM(q.GetRight())]; ys += [MM(q.GetTop()), MM(q.GetBottom())]
    return (min(xs) - MARGIN, min(ys) - MARGIN, max(xs) + MARGIN, max(ys) + MARGIN)


def hits(r, q):
    return r[2] > q[0] and r[0] < q[2] and r[3] > q[1] and r[1] < q[3]


def add_part(b, ref, name, x, y, rot, value, pinnet):
    fp = io.FootprintLoad(LIB, name)
    fp.SetFPID(pcbnew.LIB_ID('nw-cold-silicon', name))
    fp.SetReference(ref); fp.SetValue(value); fp.Reference().SetVisible(False)
    fp.SetPosition(pcbnew.VECTOR2I(IU(x), IU(y))); fp.SetOrientationDegrees(rot)
    b.Add(fp)
    for p in fp.Pads():
        if p.GetNumber() in pinnet:
            p.SetNet(net(b, pinnet[p.GetNumber()]))
    return fp


def find_spot(b, name, target, taken, radius=7.0):
    """Nearest place for a footprint that hits no pad and no new part; top copper beneath costs distance."""
    old = []
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.IsOnLayer(F) or p.HasHole():
                q = p.GetBoundingBox()
                old.append((MM(q.GetLeft()) - 0.2, MM(q.GetTop()) - 0.2, MM(q.GetRight()) + 0.2, MM(q.GetBottom()) + 0.2))
        cy = f.GetCourtyard(pcbnew.F_CrtYd)
        if f.GetLayer() == F and cy.OutlineCount():
            q = cy.BBox(); old.append((MM(q.GetLeft()), MM(q.GetTop()), MM(q.GetRight()), MM(q.GetBottom())))
    segs = []
    for t in b.GetTracks():
        if t.GetClass() == 'PCB_VIA':
            q = t.GetPosition(); segs.append((MM(q.x), MM(q.y), MM(q.x), MM(q.y), 1.5))
        elif t.GetLayer() == F:
            segs.append((MM(t.GetStart().x), MM(t.GetStart().y), MM(t.GetEnd().x), MM(t.GetEnd().y), 0.0))
    best = None
    for rot in (0, 90):
        fp = io.FootprintLoad(LIB, name); fp.SetOrientationDegrees(rot)
        x0, y0, x1, y1 = land(fp)
        k = int(radius / 0.25)
        for i in range(-k, k + 1):
            for j in range(-k, k + 1):
                x = target[0] + i * 0.25; y = target[1] + j * 0.25
                d = math.hypot(i, j) * 0.25
                if d > radius or (best and d >= best[0]):
                    continue
                r = (x + x0, y + y0, x + x1, y + y1)
                if any(hits(r, q) for q in old) or any(hits(r, q) for q in taken):
                    continue
                cost = d
                for xa, ya, xb, yb, fixed in segs:
                    if max(xa, xb) < r[0] or min(xa, xb) > r[2] or max(ya, yb) < r[1] or min(ya, yb) > r[3]:
                        continue
                    cost += fixed + 0.6 * min(math.hypot(xb - xa, yb - ya), 3.0)
                if best is None or cost < best[0]:
                    best = (cost, x, y, rot)
    assert best, ('no spot for', name)
    return best[1:]


def clear(b, rects):
    """Cut top tracks at the rects' edges and remove vias inside. Returns {net: mm removed}."""
    inside = lambda x, y: any(r[0] <= x <= r[2] and r[1] <= y <= r[3] for r in rects)
    gone = {}
    for t in list(b.GetTracks()):
        name = t.GetNetname()
        if t.GetClass() == 'PCB_VIA':
            q = t.GetPosition()
            if any(r[0] - 0.26 <= MM(q.x) <= r[2] + 0.26 and r[1] - 0.26 <= MM(q.y) <= r[3] + 0.26 for r in rects):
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
                n_ = pcbnew.PCB_TRACK(b)
                n_.SetStart(pcbnew.VECTOR2I(IU(p0[0]), IU(p0[1]))); n_.SetEnd(pcbnew.VECTOR2I(IU(p1[0]), IU(p1[1])))
                n_.SetWidth(t.GetWidth()); n_.SetLayer(F); n_.SetNet(t.GetNet()); b.Add(n_)
        b.RemoveNative(t)
    return gone


def shift_3v3_aux(b):
    """Displace the 3V3_AUX top track that bounds S1's old ground 1.01 mm east, with no added corner.

    It ran from the via at (168.20, 111.54) down x = 166.89, jogged around S1's body pad, met S1 pin 1 and
    went on thin to (165.40, 124.20). It now leaves the via on the same diagonal, runs straight down
    x = 167.90 (0.195 mm from the BT1 track at x = 168.45, against a 0.127 mm rule) and meets the old
    thin diagonal's line at (167.90, 121.70): two corners where there were seven.
    """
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
    for p, q, w in (((168.20, 111.54), (167.90, 111.84), 0.305), ((167.90, 111.84), (167.90, 121.70), 0.305),
                    ((167.90, 121.70), (165.40, 124.20), 0.152)):
        k = pcbnew.PCB_TRACK(b)
        k.SetStart(pcbnew.VECTOR2I(IU(p[0]), IU(p[1]))); k.SetEnd(pcbnew.VECTOR2I(IU(q[0]), IU(q[1])))
        k.SetWidth(IU(w)); k.SetLayer(F); k.SetNet(b.FindNet('3V3_AUX')); b.Add(k)


def build(rot, mapping):
    b = pcbnew.LoadBoard(src)
    if os.environ.get('S1_TO'):         # move switch S1 first: "x,y,orientation"; its old ground is then free
        x, y, o = [float(v) for v in os.environ['S1_TO'].split(',')]
        s1 = [f for f in b.GetFootprints() if f.GetReference() == 'S1'][0]
        s1.SetPosition(pcbnew.VECTOR2I(IU(x), IU(y))); s1.SetOrientationDegrees(o)
    if os.environ.get('AUX_SHIFT'):
        shift_3v3_aux(b)
    a, s = ('PRIME', 'SEC') if mapping == 'A=PRIME' else ('SEC', 'PRIME')
    pinnet = {'32': 'TX_' + a, '1': 'RX_' + a, '22': 'TX_' + s, '23': 'RX_' + s, '10': 'SCL', '11': 'SDA_OB', '2': 'RST',
              '3': 'BR_XTAL1', '4': 'BR_XTAL2', '5': '3V3_AUX', '13': '3V3_AUX', '28': '3V3_AUX', '6': '3V3_AUX',
              '12': 'GND', '21': 'GND', '29': 'GND', 'TH': 'GND', '7': 'GND', '8': 'GND'}
    u = add_part(b, 'U46', 'MLF32-5X5', CX, CY, rot, 'SC16IS752IBS', pinnet)
    pos = {p.GetNumber(): (MM(p.GetPosition().x), MM(p.GetPosition().y)) for p in u.Pads()}
    rects = [land(u)]
    keep = [[float(v) for v in os.environ['TRUNK_CUT'].split(',')]] if os.environ.get('TRUNK_CUT') else []   # no part on the cut
    mid = ((pos['3'][0] + pos['4'][0]) / 2, (pos['3'][1] + pos['4'][1]) / 2)
    fixed = {}                          # PARTS="XTAL2:x,y,rot;C62:x,y,rot": places chosen by hand
    for item in filter(None, os.environ.get('PARTS', '').split(';')):
        fixed[item.split(':')[0]] = [float(v) for v in item.split(':')[1].split(',')]
    x, y, r_ = fixed.get('XTAL2') or find_spot(b, 'CRYSTAL_3.2X2.5_4-SMD', mid, rects + keep)
    xt = add_part(b, 'XTAL2', 'CRYSTAL_3.2X2.5_4-SMD', x, y, r_, 'open (#80)', {'1': 'BR_XTAL1', '3': 'BR_XTAL2', '2': 'GND', '4': 'GND'})
    rects.append(land(xt)); placed = {'XTAL2': (x, y, r_)}
    xp = {p.GetNumber(): (MM(p.GetPosition().x), MM(p.GetPosition().y)) for p in xt.Pads()}
    for ref, tgt, nets_ in (('C62', xp['1'], {'1': 'BR_XTAL1', '2': 'GND'}), ('C63', xp['3'], {'1': 'BR_XTAL2', '2': 'GND'}),
                            ('C64', pos[os.environ.get('C64_PIN', '28')], {'1': '3V3_AUX', '2': 'GND'})):
        x, y, r_ = fixed.get(ref) or find_spot(b, 'C0402', tgt, rects + keep)
        c = add_part(b, ref, 'C0402', x, y, r_, '0.1uF' if ref == 'C64' else 'open (#80)', nets_)
        rects.append(land(c)); placed[ref] = (x, y, r_)
    gone = clear(b, rects)
    if os.environ.get('S1_TO'):
        s1 = [f for f in b.GetFootprints() if f.GetReference() == 'S1'][0]
        for n, v in clear(b, [land(s1)]).items():
            gone[n] = gone.get(n, 0.0) + v
    if os.environ.get('TRUNK_CUT'):     # open the trunk on both layers inside "x0,y0,x1,y1"
        c = [float(v) for v in os.environ['TRUNK_CUT'].split(',')]
        for t in list(b.GetTracks()):
            if t.GetNetname() in ('TX_EXT', 'RX_EXT') and t.GetClass() != 'PCB_VIA':
                sx, sy, ex, ey = MM(t.GetStart().x), MM(t.GetStart().y), MM(t.GetEnd().x), MM(t.GetEnd().y)
                L = math.hypot(ex - sx, ey - sy); m = max(1, int(L / 0.01)); runs = []; cur = None
                for k in range(m + 1):
                    x = sx + (ex - sx) * k / m; y = sy + (ey - sy) * k / m
                    if not (c[0] <= x <= c[2] and c[1] <= y <= c[3]):
                        cur = [(x, y), (x, y)] if cur is None else [cur[0], (x, y)]
                    elif cur is not None:
                        runs.append(cur); cur = None
                if cur is not None:
                    runs.append(cur)
                if sum(math.hypot(q1[0] - q0[0], q1[1] - q0[1]) for q0, q1 in runs) > L - 0.02:
                    continue
                for q0, q1 in runs:
                    if math.hypot(q1[0] - q0[0], q1[1] - q0[1]) > 0.15:
                        n_ = pcbnew.PCB_TRACK(b)
                        n_.SetStart(pcbnew.VECTOR2I(IU(q0[0]), IU(q0[1]))); n_.SetEnd(pcbnew.VECTOR2I(IU(q1[0]), IU(q1[1])))
                        n_.SetWidth(t.GetWidth()); n_.SetLayer(t.GetLayer()); n_.SetNet(t.GetNet()); b.Add(n_)
                b.RemoveNative(t)
    if os.environ.get('CUT_IC1'):       # take the trunk off IC1's pads 11 and 12 (a site that does not sit on the trunk)
        ic1 = [f for f in b.GetFootprints() if f.GetReference() == 'IC1'][0]
        for p in ic1.Pads():
            if p.GetNumber() in ('11', '12'):
                halo = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(halo, F, IU(0.1524 + 0.01), IU(0.005), pcbnew.ERROR_OUTSIDE)
                for t in list(b.GetTracks()):
                    if t.GetClass() != 'PCB_VIA' and t.GetLayer() == F and t.GetNetname() in ('TX_EXT', 'RX_EXT'):
                        tp = pcbnew.SHAPE_POLY_SET(); t.TransformShapeToPolygon(tp, F, 0, IU(0.005), pcbnew.ERROR_OUTSIDE)
                        x_ = pcbnew.SHAPE_POLY_SET(halo); x_.BooleanIntersection(tp)
                        if x_.OutlineCount():
                            b.RemoveNative(t)
                p.SetNetCode(0)
    if os.environ.get('WINDOW'):
        w = tuple(float(v) for v in os.environ['WINDOW'].split(','))
    else:
        w = (max(117.0, min(q[0] for q in rects) - 13), max(92.0, min(q[1] for q in rects) - 13),
             min(180.0, max(q[2] for q in rects) + 13), min(152.0, max(q[3] for q in rects) + 13))
    r = Router(b, w, grid=0.025, b_cost=1.2, via_cost=1.5, turn_cost=0.05); r.margin = 0.006
    by = {f.GetReference(): f for f in b.GetFootprints()}
    pad = lambda nm: [p for p in by[nm.split('.')[0]].Pads() if p.GetNumber() == nm.split('.')[1]][0]
    split = True
    for old in ('TX_EXT', 'RX_EXT'):
        for piece in r.pieces(old):
            to29 = any(n.startswith('U29.') for n in piece['pads']); to42 = any(n.startswith('U42.') for n in piece['pads'])
            if to29 and to42 and not os.environ.get('SHARED'):
                split = False; continue
            tgt = old[:3] + ('PRIME' if to29 else 'SEC') if (to29 or to42) else None
            for obj in piece['objs']:
                if tgt:
                    obj.SetNet(net(b, tgt))
                else:
                    b.RemoveNative(obj)
            for n in piece['pads']:
                if tgt:
                    pad(n).SetNet(net(b, tgt))
    moved = sorted(n for n in gone if n and n not in ('TX_EXT', 'RX_EXT') and not n.startswith('unconnected'))
    if os.environ.get('S1_TO'):
        r.prune(['Net-(S1-P)'])
        if 'Net-(S1-P)' not in moved:
            moved.append('Net-(S1-P)')
    r.drop_islands([n for n in moved if n not in POWER])
    return b, r, placed, gone, moved, split


for rot in [int(v) for v in os.environ.get('ROTS', '0,90,180,270').split(',')]:
    for mapping in os.environ.get('MAPS', 'A=PRIME,A=SEC').split(','):
        tag = 'rot%d_%s' % (rot, mapping.replace('=', ''))
        for k in range(ORDERS):
            try:
                b, r, placed, gone, moved, split = build(rot, mapping)
            except AssertionError as e:
                print(tag, 'cannot be built:', str(e)[:80], flush=True); break
            if k == 0:
                print('%s: parts %s' % (tag, {q: (round(v[0], 2), round(v[1], 2), v[2]) for q, v in placed.items()}))
                print('   cut: %s%s' % ({n: round(v, 1) for n, v in gone.items()}, '' if split else '   TRUNK NOT SPLIT'), flush=True)
            if not split:
                break
            jobs = {}
            for n in moved:
                if n in ('SCL', 'SDA_OB') or n not in POWER:
                    jobs['move ' + n] = ('join', n, None)
            for n in ('TX_PRIME', 'RX_PRIME', 'TX_SEC', 'RX_SEC', 'BR_XTAL1', 'BR_XTAL2'):
                if not (os.environ.get('SHARED') and n.endswith('_SEC')):
                    jobs[n] = ('join', n, None)
            if 'SCL' not in moved:
                jobs['SCL'] = ('attach', 'SCL', ['U46.10'])
            if 'SDA_OB' not in moved:
                jobs['SDA_OB'] = ('attach', 'SDA_OB', ['U46.11'])
            jobs['RST'] = ('attach', 'RST', ['U46.2'])
            if os.environ.get('S1_TO'):
                jobs['V:S1.1'] = ('attach', '3V3_AUX', ['S1.1'])
            for p in ('U46.28', 'U46.13', 'U46.5', 'U46.6', 'C64.1'):
                jobs['V:' + p] = ('attach', '3V3_AUX', [p])
            order = list(jobs); random.shuffle(order)
            if k == 0:              # first order: the moved nets first, then signals, then supply
                order.sort(key=lambda j: (0 if j.startswith('move') else 2 if j.startswith('V:') else 1))
            bad = []
            for j in order:
                kind, n, pads = jobs[j]
                try:
                    r.join(n) if kind == 'join' else r.attach(n, pads)
                except (RuntimeError, AssertionError):
                    bad.append(j)
            for p in (('S1.3',) if os.environ.get('S1_TO') else ()) + ('U46.TH', 'U46.12', 'U46.21', 'U46.29', 'U46.7', 'U46.8', 'C64.2', 'XTAL2.2', 'XTAL2.4', 'C62.2', 'C63.2'):
                try:
                    r.attach('GND', [p])
                except (RuntimeError, AssertionError):
                    bad.append('G:' + p)
            power_cut = [n for n in moved if n in POWER]
            b.Save(os.path.join(outdir, '%s_%d.kicad_pcb' % (tag, k)))
            print('   %s order %d: %d of %d jobs failed: %s%s' % (tag, k, len(bad), len(jobs) + 11, ' '.join(bad) or 'none',
                                                               ('; power nets cut and not re-laid: ' + ' '.join(power_cut)) if power_cut else ''), flush=True)
            if not bad:
                break

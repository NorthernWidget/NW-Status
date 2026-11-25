"""Okapi prototype: try the HVQFN32 bridge at its copper-free place in each rotation and each channel mapping.

usage: qfn_trials.py <master Okapi.kicad_pcb> <out dir>

For each of four rotations and two mappings (channel A to the PRIME bus and B to SEC, or the reverse) it places
the part in memory, opens the UART trunk at its bend, gives the two halves their new nets, and routes the four
UART nets, SCL, SDA_OB and RST with router.py. Nothing is written to the project: each trial's board goes to the
out dir, and the table printed at the end says which trials joined every net, with length and vias.
"""
import os, sys, math
import pcbnew
from router import Router, MM, IU, F

LIB = '/home/awickert/Dropbox/NorthernWidget/github/NW-Cold-Silicon/nw-cold-silicon.pretty'
X, Y = 135.50, 106.20
WINDOW = (118.0, 96.0, 172.0, 142.0)
src, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)
GAP = (136.9, 108.9, 139.6, 110.9)        # the trunk's bend and the west end of its horizontal run, opened
results = []


def net(b, name):
    n = b.FindNet(name)
    if n is None:
        n = pcbnew.NETINFO_ITEM(b, name); b.Add(n)
    return n


for rot in (0, 90, 180, 270):
    for mapping in ('A=PRIME', 'A=SEC'):
        b = pcbnew.LoadBoard(src)
        io = pcbnew.PCB_IO_KICAD_SEXPR()
        fp = io.FootprintLoad(LIB, 'MLF32-5X5')
        fp.SetReference('U46'); fp.SetPosition(pcbnew.VECTOR2I(IU(X), IU(Y))); fp.SetOrientationDegrees(rot)
        b.Add(fp)
        a, s = ('PRIME', 'SEC') if mapping == 'A=PRIME' else ('SEC', 'PRIME')
        pinnet = {'32': 'TX_' + a, '1': 'RX_' + a, '22': 'TX_' + s, '23': 'RX_' + s, '10': 'SCL', '11': 'SDA_OB', '2': 'RST'}
        for p in fp.Pads():
            if p.GetNumber() in pinnet:
                p.SetNet(net(b, pinnet[p.GetNumber()]))
        by_ref = {f.GetReference(): f for f in b.GetFootprints()}
        for ref, num, name in (('U29', '4', 'TX_PRIME'), ('U29', '5', 'RX_PRIME'), ('U42', '3', 'TX_SEC'), ('U42', '2', 'RX_SEC')):
            [p for p in by_ref[ref].Pads() if p.GetNumber() == num][0].SetNet(net(b, name))
        # open the trunk: every top-layer piece of the two UART nets inside the gap goes, cut at the gap's edge
        for t in list(b.GetTracks()):
            if t.GetNetname() not in ('TX_EXT', 'RX_EXT') or t.GetClass() == 'PCB_VIA' or t.GetLayer() != F:
                continue
            sx, sy, ex, ey = MM(t.GetStart().x), MM(t.GetStart().y), MM(t.GetEnd().x), MM(t.GetEnd().y)
            L = math.hypot(ex - sx, ey - sy); m = max(1, int(L / 0.01))
            runs = []; cur = None
            for k in range(m + 1):
                x = sx + (ex - sx) * k / m; y = sy + (ey - sy) * k / m
                inside = GAP[0] <= x <= GAP[2] and GAP[1] <= y <= GAP[3]
                if not inside:
                    cur = [(x, y), (x, y)] if cur is None else [cur[0], (x, y)]
                elif cur is not None:
                    runs.append(cur); cur = None
            if cur is not None:
                runs.append(cur)
            if len(runs) == 1 and math.hypot(runs[0][1][0] - runs[0][0][0], runs[0][1][1] - runs[0][0][1]) > L - 0.02:
                continue                                 # untouched
            for (p0, p1) in runs:
                if math.hypot(p1[0] - p0[0], p1[1] - p0[1]) > 0.15:
                    n_ = pcbnew.PCB_TRACK(b)
                    n_.SetStart(pcbnew.VECTOR2I(IU(p0[0]), IU(p0[1]))); n_.SetEnd(pcbnew.VECTOR2I(IU(p1[0]), IU(p1[1])))
                    n_.SetWidth(t.GetWidth()); n_.SetLayer(F); n_.SetNet(t.GetNet()); b.Add(n_)
            b.RemoveNative(t)
        # each half takes the net of the level shifter it reaches; what reaches IC1's pads 11 and 12 is cut off them
        r = Router(b, WINDOW, b_cost=1.4, via_cost=3.0)
        for old, new_p, new_s in (('TX_EXT', 'TX_PRIME', 'TX_SEC'), ('RX_EXT', 'RX_PRIME', 'RX_SEC')):
            for piece in r.pieces(old):
                tgt = None
                # a piece of the old net holds no shifter pad any more (their nets changed): find which shifter it touches
                for obj in piece['objs']:
                    ends = [obj.GetPosition()] if obj.GetClass() == 'PCB_VIA' else [obj.GetStart(), obj.GetEnd()]
                    for ref, num, name in (('U29', '4', 'TX_PRIME'), ('U29', '5', 'RX_PRIME'), ('U42', '3', 'TX_SEC'), ('U42', '2', 'RX_SEC')):
                        pad = [p for p in by_ref[ref].Pads() if p.GetNumber() == num][0]
                        if name in (new_p, new_s) and any(pad.HitTest(e, IU(0.01)) for e in ends):
                            tgt = name
                for obj in piece['objs']:
                    if tgt:
                        obj.SetNet(net(b, tgt))
                    else:
                        b.RemoveNative(obj)
        ic1 = by_ref['IC1']
        for p in ic1.Pads():
            if p.GetNumber() in ('11', '12'):
                halo = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(halo, F, IU(0.1524 + 0.01), IU(0.005), pcbnew.ERROR_OUTSIDE)
                for t in list(b.GetTracks()):
                    if t.GetClass() != 'PCB_VIA' and t.GetLayer() == F and t.GetNetname() in ('TX_SEC', 'RX_SEC', 'TX_PRIME', 'RX_PRIME'):
                        tp = pcbnew.SHAPE_POLY_SET(); t.TransformShapeToPolygon(tp, F, 0, IU(0.005), pcbnew.ERROR_OUTSIDE)
                        x_ = pcbnew.SHAPE_POLY_SET(halo); x_.BooleanIntersection(tp)
                        if x_.OutlineCount():
                            b.RemoveNative(t)
        ok = []; bad = []; length = 0.0; vias = 0
        for name in ('TX_SEC', 'RX_SEC', 'TX_PRIME', 'RX_PRIME', 'SDA_OB', 'SCL', 'RST'):
            try:
                res = r.join(name) if name.startswith(('TX_', 'RX_')) else r.attach(name, ['U46.' + k for k, v in pinnet.items() if v == name])
                for item in res:
                    length += item[-2]; vias += item[-1]
                ok.append(name)
            except RuntimeError:
                bad.append(name)
        tag = 'rot%d_%s' % (rot, mapping.replace('=', ''))
        b.Save(os.path.join(outdir, tag + '.kicad_pcb'))
        results.append((len(bad), vias, round(length, 1), rot, mapping, bad))
        print('rot %3d %-8s joined %d of 7, %5.1f mm, %d vias%s' % (rot, mapping, len(ok), length, vias, ('; no route: ' + ', '.join(bad)) if bad else ''), flush=True)
results.sort()
print('best:', results[0])

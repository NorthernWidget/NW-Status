"""Okapi prototype: the SC16IS752IBS bridge (HVQFN32, Project-Okapi #80) placed on the board.

usage: pcb_bridge_qfn.py place <board.kicad_pcb>    add U46, XTAL2, C62, C63, C64 on the top side
       pcb_bridge_qfn.py cut <board.kicad_pcb>      open the UART trunk and give its halves their nets

Between the two, the footprints are linked to the schematic and their pads given the schematic's nets
(link_paths.py and rename_nets.py --pads, NW-Tests/kicad).

U46 sits clear of all copper at (133.70, 107.30), at 0 degrees: pins 23 and 22 (RXB, TXB) face east, RXB the
northern one as RX_SEC is the northern track of the trunk, and the clock pins face the open area to the west.
Every other part's place clears all existing copper as well. Channel B is laid by planned coordinates
(CHANNEL_B below, mode "channel_b"), since the router written for this (router.py) did not route this board
reliably. The rest is not routed.
"""
import sys, math
import pcbnew
from router import Router, MM, IU, F

LIB = '/home/awickert/Dropbox/NorthernWidget/github/NW-Cold-Silicon/nw-cold-silicon.pretty'
PARTS = {   # reference: (footprint, x, y, rotation, value)
    # 2026-11-25, second placement (Project-Okapi de0191c held the first: (135.50, 106.20) at 270 degrees)
    'U46': ('MLF32-5X5', 133.70, 107.30, 0, 'SC16IS752IBS'),
    'C64': ('C0402', 137.25, 104.90, 90, '0.1uF'),                       # 3.30 mm from VDD pad 28
    'XTAL2': ('CRYSTAL_3.2X2.5_4-SMD', 127.60, 104.25, 0, 'open (#80)'),  # 4.36 mm from the XTAL pads: a placeholder
    'C62': ('C0402', 127.25, 106.30, 0, 'open (#80)'),
    'C63': ('C0402', 126.25, 101.10, 90, 'open (#80)'),
}
GAP = (136.9, 108.9, 139.6, 110.9)     # the trunk's bend and the west end of its horizontal run
SHIFTER = (('U29', '4', 'TX_PRIME'), ('U29', '5', 'RX_PRIME'), ('U42', '3', 'TX_SEC'), ('U42', '2', 'RX_SEC'))
CHANNEL_B = {   # top layer, 0.2 mm, from U46's pins to the west ends of the SEC half at x = 139.6
    'RX_SEC': [(136.1, 106.05), (136.55, 106.05), (137.3, 106.8), (137.3, 107.8), (138.76, 109.26), (139.61, 109.26)],
    'TX_SEC': [(136.1, 106.55), (136.55, 106.55), (136.9, 106.9), (136.9, 108.2), (138.34, 109.64), (139.6, 109.64)],
}
mode, path = sys.argv[1], sys.argv[2]
b = pcbnew.LoadBoard(path)

if mode == 'place':
    io = pcbnew.PCB_IO_KICAD_SEXPR()
    for ref, (name, x, y, rot, value) in PARTS.items():
        assert not [f for f in b.GetFootprints() if f.GetReference() == ref], ref
        fp = io.FootprintLoad(LIB, name)
        fp.SetFPID(pcbnew.LIB_ID('nw-cold-silicon', name))
        fp.SetReference(ref); fp.SetValue(value)
        fp.Reference().SetVisible(False)          # references are hidden on this board
        fp.SetPosition(pcbnew.VECTOR2I(IU(x), IU(y))); fp.SetOrientationDegrees(rot)
        b.Add(fp)
        print('placed', ref, name, 'at (%.2f, %.2f) rot %d' % (x, y, rot))
    b.Save(path)
    sys.exit(0)

if mode == 'channel_b':
    for name, pts in CHANNEL_B.items():
        for p0, p1 in zip(pts, pts[1:]):
            n_ = pcbnew.PCB_TRACK(b)
            n_.SetStart(pcbnew.VECTOR2I(IU(p0[0]), IU(p0[1]))); n_.SetEnd(pcbnew.VECTOR2I(IU(p1[0]), IU(p1[1])))
            n_.SetWidth(IU(0.2)); n_.SetLayer(F); n_.SetNet(b.FindNet(name)); b.Add(n_)
    b.Save(path)
    sys.exit(0)

assert mode == 'cut'
by_ref = {f.GetReference(): f for f in b.GetFootprints()}
gone = {}
for t in list(b.GetTracks()):
    if t.GetNetname() not in ('TX_EXT', 'RX_EXT') or t.GetClass() == 'PCB_VIA' or t.GetLayer() != F:
        continue
    sx, sy, ex, ey = MM(t.GetStart().x), MM(t.GetStart().y), MM(t.GetEnd().x), MM(t.GetEnd().y)
    L = math.hypot(ex - sx, ey - sy); m = max(1, int(L / 0.01))
    runs = []; cur = None
    for k in range(m + 1):
        x = sx + (ex - sx) * k / m; y = sy + (ey - sy) * k / m
        if not (GAP[0] <= x <= GAP[2] and GAP[1] <= y <= GAP[3]):
            cur = [(x, y), (x, y)] if cur is None else [cur[0], (x, y)]
        elif cur is not None:
            runs.append(cur); cur = None
    if cur is not None:
        runs.append(cur)
    kept = sum(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) for p0, p1 in runs)
    if kept > L - 0.02:
        continue
    gone[t.GetNetname()] = round(gone.get(t.GetNetname(), 0.0) + L - kept, 2)
    for (p0, p1) in runs:
        if math.hypot(p1[0] - p0[0], p1[1] - p0[1]) > 0.15:
            n_ = pcbnew.PCB_TRACK(b)
            n_.SetStart(pcbnew.VECTOR2I(IU(p0[0]), IU(p0[1]))); n_.SetEnd(pcbnew.VECTOR2I(IU(p1[0]), IU(p1[1])))
            n_.SetWidth(t.GetWidth()); n_.SetLayer(F); n_.SetNet(t.GetNet()); b.Add(n_)
    b.RemoveNative(t)
print('opened at the bend, mm removed:', gone)
r = Router(b, (118.0, 96.0, 172.0, 142.0))
moved = {}
for old in ('TX_EXT', 'RX_EXT'):
    for piece in r.pieces(old):
        tgt = None
        for obj in piece['objs']:
            ends = [obj.GetPosition()] if obj.GetClass() == 'PCB_VIA' else [obj.GetStart(), obj.GetEnd()]
            for ref, num, name in SHIFTER:
                pad = [p for p in by_ref[ref].Pads() if p.GetNumber() == num][0]
                if name[:2] == old[:2] and any(pad.HitTest(e, IU(0.01)) for e in ends):
                    tgt = name
        for obj in piece['objs']:
            if tgt:
                obj.SetNet(b.FindNet(tgt)); moved[tgt] = moved.get(tgt, 0) + 1
            else:
                b.RemoveNative(obj); moved['removed from ' + old] = moved.get('removed from ' + old, 0) + 1
print('re-netted:', moved)
for p in by_ref['IC1'].Pads():
    if p.GetNumber() in ('11', '12'):
        halo = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(halo, F, IU(0.1524 + 0.01), IU(0.005), pcbnew.ERROR_OUTSIDE)
        for t in list(b.GetTracks()):
            if t.GetClass() != 'PCB_VIA' and t.GetLayer() == F and t.GetNetname() in ('TX_SEC', 'RX_SEC', 'TX_PRIME', 'RX_PRIME'):
                tp = pcbnew.SHAPE_POLY_SET(); t.TransformShapeToPolygon(tp, F, 0, IU(0.005), pcbnew.ERROR_OUTSIDE)
                x_ = pcbnew.SHAPE_POLY_SET(halo); x_.BooleanIntersection(tp)
                if x_.OutlineCount():
                    print('cut from IC1 pad', p.GetNumber(), ':', t.GetNetname(), '%.2f mm' % MM(t.GetLength()))
                    b.RemoveNative(t)
b.Save(path)

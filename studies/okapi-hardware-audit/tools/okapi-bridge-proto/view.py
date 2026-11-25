"""Draw a window of the board's copper for a look: top red, bottom blue, vias green, chosen nets in color.

usage: view.py <board.kicad_pcb> x0 y0 x1 y1 out.png [NET=color ...]
"""
import sys
import pcbnew
from PIL import Image, ImageDraw

path, x0, y0, x1, y1, out = sys.argv[1], *[float(v) for v in sys.argv[2:6]], sys.argv[6]
hi = dict(a.split('=') for a in sys.argv[7:])
S = 40.0
b = pcbnew.LoadBoard(path)
MM = pcbnew.ToMM
im = Image.new('RGB', (int((x1 - x0) * S), int((y1 - y0) * S)), 'white')
d = ImageDraw.Draw(im, 'RGBA')


def P(x, y):
    return ((x - x0) * S, (y - y0) * S)


def poly(item, layer, fill):
    p = pcbnew.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(p, layer, 0, pcbnew.FromMM(0.005), pcbnew.ERROR_INSIDE)
    for k in range(p.OutlineCount()):
        o = p.Outline(k)
        pts = [P(MM(o.CPoint(n).x), MM(o.CPoint(n).y)) for n in range(o.PointCount())]
        if len(pts) >= 3:
            d.polygon(pts, fill=fill)


for t in b.GetTracks():
    if t.GetClass() == 'PCB_VIA':
        continue
    if t.GetLayer() == pcbnew.B_Cu:
        poly(t, pcbnew.B_Cu, hi.get(t.GetNetname(), (60, 90, 255, 110)))
for t in b.GetTracks():
    if t.GetClass() != 'PCB_VIA' and t.GetLayer() == pcbnew.F_Cu:
        poly(t, pcbnew.F_Cu, hi.get(t.GetNetname(), (230, 60, 60, 150)))
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.IsOnLayer(pcbnew.F_Cu):
            poly(p, pcbnew.F_Cu, hi.get(p.GetNetname(), (150, 30, 30, 220)))
    q = fp.GetPosition()
    if x0 < MM(q.x) < x1 and y0 < MM(q.y) < y1:
        d.text(P(MM(q.x), MM(q.y)), fp.GetReference(), fill=(0, 0, 0, 255))
for t in b.GetTracks():
    if t.GetClass() == 'PCB_VIA':
        q = t.GetPosition(); r = MM(t.GetWidth(pcbnew.F_Cu)) / 2
        cx, cy = P(MM(q.x), MM(q.y))
        d.ellipse([cx - r * S, cy - r * S, cx + r * S, cy + r * S], fill=hi.get(t.GetNetname(), (0, 150, 0, 230)))
for gx in range(int(x0) + 1, int(x1) + 1):
    if gx % 5 == 0:
        d.line([P(gx, y0), P(gx, y1)], fill=(0, 0, 0, 40)); d.text(P(gx + 0.1, y0 + 0.1), str(gx), fill=(0, 0, 0, 255))
for gy in range(int(y0) + 1, int(y1) + 1):
    if gy % 5 == 0:
        d.line([P(x0, gy), P(x1, gy)], fill=(0, 0, 0, 40)); d.text(P(x0 + 0.1, gy + 0.1), str(gy), fill=(0, 0, 0, 255))
im.save(out)

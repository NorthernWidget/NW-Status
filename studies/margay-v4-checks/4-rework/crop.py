"""Crop the gerbv render of the 2023 Margay and mark points given in Eagle board mm.
gerbv was run with -D 1500 -O -0.05x-0.05 (inch) -W 2.1x1.3, so px = (x/25.4+0.05)*1500."""
import sys, json, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
DPI=1500
def px(x, y, H, mirror=False):
    return (x/25.4+0.05)*DPI, H-(y/25.4+0.05)*DPI
def crop(src, out, cx, cy, w, h, marks, title, mirror=False, paths=()):
    im = Image.open(src); W, H = im.size
    if mirror:  # bottom side as seen from below: flip left-right
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    def P(x, y):
        X, Y = px(x, y, H)
        return (W - X if mirror else X), Y
    x0, y1 = P(cx - w/2 if not mirror else cx + w/2, cy - h/2)
    x1, y0 = P(cx + w/2 if not mirror else cx - w/2, cy + h/2)
    sub = im.crop((int(x0), int(y0), int(x1), int(y1)))
    fig, ax = plt.subplots(figsize=(7, 7*h/w))
    ax.imshow(sub, extent=(x0, x1, y1, y0))
    for m in marks:
        X, Y = P(m['x'], m['y'])
        ax.plot(X, Y, 'o', ms=m.get('ms', 14), mfc='none', mec=m.get('c', 'red'), mew=2.5)
        ax.annotate(m['label'], (X, Y), xytext=(m.get('dx', 30), m.get('dy', -30)), textcoords='offset points',
                    color='white', fontsize=10, fontweight='bold',
                    bbox=dict(boxstyle='round', fc='black', ec=m.get('c', 'red'), alpha=0.85),
                    arrowprops=dict(arrowstyle='->', color=m.get('c', 'red'), lw=2))
    for pth in paths:
        XY=[P(x,y) for x,y in pth['pts']]
        ax.plot([a for a,b in XY],[b for a,b in XY],'--',color=pth.get('c','cyan'),lw=2.5)
    # 1 mm scale bar
    sx, sy = P(cx - w/2 + 0.5 if not mirror else cx + w/2 - 0.5, cy - h/2 + 0.4)
    ex, _ = P(cx - w/2 + 1.5 if not mirror else cx + w/2 - 1.5, cy - h/2 + 0.4)
    ax.plot([sx, ex], [sy, sy], 'w-', lw=4); ax.text((sx+ex)/2, sy-15, '1 mm', color='white', ha='center', fontsize=9, fontweight='bold')
    ax.set_title(title, fontsize=10); ax.axis('off')
    ax.set_xlim(x0, x1); ax.set_ylim(y1, y0); fig.subplots_adjust(0, 0, 1, 0.93); fig.savefig(out, dpi=130); plt.close(fig)
if __name__ == '__main__':
    spec = json.load(open(sys.argv[1]))
    for c in spec: crop(**c)

"""Where can a TSSOP-28 straddle existing top tracks? Its two pad strips must be clear of parts and top copper;
the body between them may have tracks beneath (not pads of other parts)."""
import sys, math, numpy as np, pcbnew
from scipy import ndimage
b=pcbnew.LoadBoard(sys.argv[1]); MM=pcbnew.ToMM; F=pcbnew.F_Cu
io=pcbnew.PCB_IO_KICAD_SEXPR(); fp=io.FootprintLoad('/home/awickert/Dropbox/NorthernWidget/github/NW-Cold-Silicon/nw-cold-silicon.pretty','TSSOP28')
xs=[];ys=[]
for p in fp.Pads():
    q=p.GetBoundingBox(); xs+= [MM(q.GetLeft()),MM(q.GetRight())]; ys+=[MM(q.GetTop()),MM(q.GetBottom())]
px=sorted(set(round(MM(p.GetPosition().x),3) for p in fp.Pads())); 
padw=MM(fp.Pads()[0].GetBoundingBox().GetWidth()); padh=MM(fp.Pads()[0].GetBoundingBox().GetHeight())
print('TSSOP28 land: pads span x %.2f..%.2f, y %.2f..%.2f; pad %.2f x %.2f; rows at x %s'%(min(xs),max(xs),min(ys),max(ys),padw,padh,px))
W=max(xs)-min(xs); H=max(ys)-min(ys); strip=padw; m=0.2   # margin around each strip
bb=b.GetBoardEdgesBoundingBox(); x0,y0,x1,y1=MM(bb.GetLeft()),MM(bb.GetTop()),MM(bb.GetRight()),MM(bb.GetBottom())
g=0.1; nx=int((x1-x0)/g)+1; ny=int((y1-y0)/g)+1
parts=np.zeros((ny,nx),bool); top=np.zeros((ny,nx),bool); bot=np.zeros((ny,nx),bool)
def box(a,xa,ya,xb,yb):
    i0=max(0,int((min(xa,xb)-x0)/g)); i1=min(nx,int((max(xa,xb)-x0)/g)+1); j0=max(0,int((min(ya,yb)-y0)/g)); j1=min(ny,int((max(ya,yb)-y0)/g)+1)
    a[j0:j1,i0:i1]=True
def seg(a,s,e,w):
    L=math.hypot(e[0]-s[0],e[1]-s[1]); n=max(1,int(L/(g/2)))
    for k in range(n+1):
        x=s[0]+(e[0]-s[0])*k/n; y=s[1]+(e[1]-s[1])*k/n; box(a,x-w/2,y-w/2,x+w/2,y+w/2)
for f in b.GetFootprints():
    q=f.GetBoundingBox(False)
    if f.GetLayer()==F: box(parts,MM(q.GetLeft()),MM(q.GetTop()),MM(q.GetRight()),MM(q.GetBottom()))
    for p in f.Pads():
        if p.HasHole(): qq=p.GetBoundingBox(); box(parts,MM(qq.GetLeft()),MM(qq.GetTop()),MM(qq.GetRight()),MM(qq.GetBottom()))
netpts={}
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA':
        p=t.GetPosition(); w=MM(t.GetWidth(F))
        for a in (top,bot): box(a,MM(p.x)-w/2,MM(p.y)-w/2,MM(p.x)+w/2,MM(p.y)+w/2)
        netpts.setdefault(t.GetNetname(),[]).append((MM(p.x),MM(p.y)))
    else:
        s=(MM(t.GetStart().x),MM(t.GetStart().y)); e=(MM(t.GetEnd().x),MM(t.GetEnd().y))
        seg(top if t.GetLayer()==F else bot,s,e,MM(t.GetWidth()))
        L=math.hypot(e[0]-s[0],e[1]-s[1]); n=max(1,int(L/0.5))
        for k in range(n+1): netpts.setdefault(t.GetNetname(),[]).append((s[0]+(e[0]-s[0])*k/n,s[1]+(e[1]-s[1])*k/n,t.GetLayer()==F))
by={f.GetReference():f for f in b.GetFootprints()}
def pad(ref,num):
    p=[p for p in by[ref].Pads() if p.GetNumber()==num][0].GetPosition(); return (MM(p.x),MM(p.y))
T={'SCL':netpts['SCL'],'SDA':netpts['SDA_OB'],'3V3_AUX':netpts['3V3_AUX'],'RX_EXT':netpts['RX_EXT'],'TX_EXT':netpts['TX_EXT'],'U29':[pad('U29','4')],'U42':[pad('U42','2')]}
near=lambda pts,x,y: min(math.hypot(p[0]-x,p[1]-y) for p in pts)
def summed(a):
    c=np.cumsum(np.cumsum(a.astype(np.int32),0),1); return np.pad(c,((1,0),(1,0)))
def win(c,j0,i0,h,w): return c[j0+h,i0+w]-c[j0,i0+w]-c[j0+h,i0]+c[j0,i0]
cp=summed(parts); ct=summed(top|parts)
for orient,(w,h) in (('rows vertical (0 or 180 deg)',(W,H)),('rows horizontal (90 or 270 deg)',(H,W))):
    kw,kh=int(round((w+2*m)/g)),int(round((h+2*m)/g)); ks=int(round((strip+2*m)/g))
    fit=np.zeros((ny,nx),bool); info={}
    for j in range(10,ny-kh-10):
        for i in range(10,nx-kw-10):
            if win(cp,j,i,kh,kw): continue
            if orient.startswith('rows vertical'):
                if win(ct,j,i,kh,ks) or win(ct,j,i+kw-ks,kh,ks): continue
            else:
                if win(ct,j,i,ks,kw) or win(ct,j+kh-ks,i,ks,kw): continue
            fit[j,i]=True
    lab,n=ndimage.label(fit); print('\n%s: %d places'%(orient,n)); rows=[]
    for k in range(1,n+1):
        jj,ii=np.where(lab==k); best=None
        for j,i in zip(jj[::max(1,len(jj)//60)],ii[::max(1,len(jj)//60)]):
            cx=x0+(i+kw/2)*g; cy=y0+(j+kh/2)*g; d={kk:near(v,cx,cy) for kk,v in T.items()}
            sc=d['SCL']+d['SDA']+min(d['RX_EXT'],d['U29'])+0.3*d['3V3_AUX']
            under=float(top[j:j+kh,i:i+kw].mean())
            if best is None or sc<best[0]: best=(sc,cx,cy,d,under,len(jj))
        rows.append(best)
    for sc,cx,cy,d,under,sz in sorted(rows,key=lambda r:r[0])[:8]:
        print('   center (%.1f, %.1f)  SCL %.1f  SDA %.1f  3V3_AUX %.1f  trunk RX %.1f TX %.1f  U29 %.1f  U42 %.1f mm; tracks under body %.0f%%; slack %d'%(cx,cy,d['SCL'],d['SDA'],d['3V3_AUX'],d['RX_EXT'],d['TX_EXT'],d['U29'],d['U42'],100*under,sz))

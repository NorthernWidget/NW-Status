import sys, math, numpy as np, pcbnew
from scipy import ndimage
b=pcbnew.LoadBoard(sys.argv[1]); MM=pcbnew.ToMM; F=pcbnew.F_Cu; Bk=pcbnew.B_Cu
bb=b.GetBoardEdgesBoundingBox(); x0,y0,x1,y1=MM(bb.GetLeft()),MM(bb.GetTop()),MM(bb.GetRight()),MM(bb.GetBottom())
print('board %.1f..%.1f x %.1f..%.1f mm'%(x0,x1,y0,y1))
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
    r=f.GetBoundingBox(False,False) if hasattr(f,'GetBoundingBox') else None
    for p in f.Pads():
        q=p.GetBoundingBox(); tgt=[]
        if p.IsOnLayer(F): tgt.append(top)
        if p.IsOnLayer(Bk): tgt.append(bot)
        for a in tgt: box(a,MM(q.GetLeft()),MM(q.GetTop()),MM(q.GetRight()),MM(q.GetBottom()))
    cy=f.GetCourtyard(F if f.GetLayer()==F else pcbnew.B_CrtYd)
    q=f.GetBoundingBox(False)
    if f.GetLayer()==F: box(parts,MM(q.GetLeft()),MM(q.GetTop()),MM(q.GetRight()),MM(q.GetBottom()))
    else:
        for p in f.Pads():
            if p.HasHole():
                qq=p.GetBoundingBox(); box(parts,MM(qq.GetLeft()),MM(qq.GetTop()),MM(qq.GetRight()),MM(qq.GetBottom()))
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
        for k in range(n+1): netpts.setdefault(t.GetNetname(),[]).append((s[0]+(e[0]-s[0])*k/n,s[1]+(e[1]-s[1])*k/n))
by={f.GetReference():f for f in b.GetFootprints()}
def pad(ref,num):
    p=[p for p in by[ref].Pads() if p.GetNumber()==num][0].GetPosition(); return (MM(p.x),MM(p.y))
for ref in ('IC1','U29','U42','U41'): q=by[ref].GetPosition(); print(ref,'at (%.1f, %.1f)'%(MM(q.x),MM(q.y)))
targets={'SCL':netpts['SCL'],'SDA_OB':netpts['SDA_OB'],'3V3_AUX':netpts['3V3_AUX'],'U29 uart':[pad('U29','4'),pad('U29','5')],'U42 uart':[pad('U42','2'),pad('U42','3')]}
def near(pts,x,y): return min(math.hypot(px-x,py-y) for px,py in pts)
# inside the board outline
ok_board=np.zeros((ny,nx),bool); box(ok_board,x0+1,y0+1,x1-1,y1-1)
for name,(w,h) in (('QFN 5x5 (6.0 x 6.0 keep-clear)',(6.0,6.0)),('TSSOP-28 (10.2 x 7.4 keep-clear)',(10.2,7.4)),('TSSOP-28 turned (7.4 x 10.2)',(7.4,10.2))):
    kw,kh=int(w/g),int(h/g)
    for label,blocked in (('clear of parts and all top copper',parts|top),('clear of parts; top tracks beneath allowed',parts)):
        free=~blocked & ok_board
        # positions (top-left) where the window is entirely free: via summed-area
        c=np.cumsum(np.cumsum((~free).astype(np.int32),0),1); c=np.pad(c,((1,0),(1,0)))
        tot=c[kh:,kw:]-c[:-kh,kw:]-c[kh:,:-kw]+c[:-kh,:-kw]
        fit=(tot==0); lab,n=ndimage.label(fit)
        print('\n%s, %s: %d separate places'%(name,label,n))
        rows=[]
        for i in range(1,n+1):
            jj,ii=np.where(lab==i)
            best=None
            for j,i_ in zip(jj[::max(1,len(jj)//40)],ii[::max(1,len(jj)//40)]):
                cx=x0+(i_+kw/2)*g; cy=y0+(j+kh/2)*g
                d={k:near(v,cx,cy) for k,v in targets.items()}
                und=float(top[j:j+kh,i_:i_+kw].mean()); bfree=1-float(bot[j:j+kh,i_:i_+kw].mean())
                sc=d['SCL']+d['SDA_OB']+d['U29 uart']+d['U42 uart']+0.5*d['3V3_AUX']
                if best is None or sc<best[0]: best=(sc,cx,cy,d,und,bfree,len(jj))
            rows.append(best)
        rows.sort(key=lambda r:r[0])
        for sc,cx,cy,d,und,bfree,sz in rows[:6]:
            print('   center (%.1f, %.1f)  SCL %.1f  SDA %.1f  3V3_AUX %.1f  U29 %.1f  U42 %.1f mm; top copper beneath %.0f%%; bottom free beneath %.0f%%; slack %d cells'%(cx,cy,d['SCL'],d['SDA_OB'],d['3V3_AUX'],d['U29 uart'],d['U42 uart'],100*und,100*bfree,sz))

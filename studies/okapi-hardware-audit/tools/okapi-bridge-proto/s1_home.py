"""Where can switch S1 go? Its pads and lever zone must be clear of parts; its two locating holes must be clear of
copper on both layers; top copper under its pads is counted as what would have to be re-laid."""
import sys, math, numpy as np, pcbnew
b=pcbnew.LoadBoard(sys.argv[1]); MM=pcbnew.ToMM; F=pcbnew.F_Cu; Bk=pcbnew.B_Cu
s1=[f for f in b.GetFootprints() if f.GetReference()=='S1'][0]; c=s1.GetPosition(); cx,cy=MM(c.x),MM(c.y); print('S1 now at (%.2f, %.2f) rot %.0f'%(cx,cy,s1.GetOrientationDegrees()))
rel_pads=[]; rel_holes=[]
for p in s1.Pads():
    q=p.GetBoundingBox(); r=(MM(q.GetLeft())-cx,MM(q.GetTop())-cy,MM(q.GetRight())-cx,MM(q.GetBottom())-cy)
    (rel_holes if not p.GetNumber() else rel_pads).append(r)
cyd=s1.GetCourtyard(pcbnew.F_CrtYd).BBox(); lever=(MM(cyd.GetLeft())-cx,MM(cyd.GetTop())-cy,MM(cyd.GetRight())-cx,MM(cyd.GetBottom())-cy)
print('lever zone relative:',[round(v,2) for v in lever])
o=pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(o,True)
x0,y0,x1,y1=116.0,96.0,181.0,172.5; g=0.1; nx=int((x1-x0)/g)+1; ny=int((y1-y0)/g)+1
parts=np.zeros((ny,nx),bool); top=np.zeros((ny,nx),bool); bot=np.zeros((ny,nx),bool); out=np.zeros((ny,nx),bool)
for j in range(0,ny,5):
    for i in range(0,nx,5):
        if not o.Contains(pcbnew.VECTOR2I(pcbnew.FromMM(x0+i*g),pcbnew.FromMM(y0+j*g)),-1,pcbnew.FromMM(-1.0) if False else 0): out[j:j+5,i:i+5]=True
def box(a,xa,ya,xb,yb,m=0.0):
    i0=max(0,int((xa-m-x0)/g)); i1=min(nx,int((xb+m-x0)/g)+1); j0=max(0,int((ya-m-y0)/g)); j1=min(ny,int((yb+m-y0)/g)+1)
    if i1>i0 and j1>j0: a[j0:j1,i0:i1]=True
for f in b.GetFootprints():
    if f.GetReference()=='S1': continue
    for p in f.Pads():
        q=p.GetBoundingBox()
        if p.IsOnLayer(F) or p.HasHole(): box(parts,MM(q.GetLeft()),MM(q.GetTop()),MM(q.GetRight()),MM(q.GetBottom()),0.2)
        if p.IsOnLayer(Bk): box(bot,MM(q.GetLeft()),MM(q.GetTop()),MM(q.GetRight()),MM(q.GetBottom()),0.25)
    cyo=f.GetCourtyard(pcbnew.F_CrtYd)
    if f.GetLayer()==F and cyo.OutlineCount():
        q=cyo.BBox(); box(parts,MM(q.GetLeft()),MM(q.GetTop()),MM(q.GetRight()),MM(q.GetBottom()))
own={'Net-(S1-P)'}
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA':
        p=t.GetPosition(); r=MM(t.GetWidth(F))/2
        for a in (top,bot): box(a,MM(p.x)-r,MM(p.y)-r,MM(p.x)+r,MM(p.y)+r,0.2)
    else:
        if t.GetNetname() in own: continue
        s=(MM(t.GetStart().x),MM(t.GetStart().y)); e=(MM(t.GetEnd().x),MM(t.GetEnd().y)); w=MM(t.GetWidth())/2; L=math.hypot(e[0]-s[0],e[1]-s[1]); n=max(1,int(L/0.05))
        a=top if t.GetLayer()==F else bot
        for k in range(n+1):
            x=s[0]+(e[0]-s[0])*k/n; y=s[1]+(e[1]-s[1])*k/n; box(a,x-w,y-w,x+w,y+w,0.15)
def rot(r,k):
    for _ in range(k): r=(-r[3],r[0],-r[1],r[2])      # 90 degrees per step
    return r
def anyin(a,r,x,y):
    i0=int((x+r[0]-x0)/g); i1=int((x+r[2]-x0)/g)+1; j0=int((y+r[1]-y0)/g); j1=int((y+r[3]-y0)/g)+1
    if i0<0 or j0<0 or i1>nx or j1>ny: return 1.0
    return float(a[j0:j1,i0:i1].mean())
pts={}
for t in b.GetTracks():
    if t.GetNetname() in ('3V3_AUX','Net-(S1-P)') and t.GetClass()!='PCB_VIA': pts.setdefault(t.GetNetname(),[]).append((MM(t.GetStart().x),MM(t.GetStart().y)))
res=[]
for k in range(4):
    P=[rot(r,k) for r in rel_pads]; H=[rot(r,k) for r in rel_holes]; Lv=rot(lever,k)
    allr=P+H+[Lv]; ext=(min(r[0] for r in allr),min(r[1] for r in allr),max(r[2] for r in allr),max(r[3] for r in allr))
    y=97.0
    while y<171:
        x=117.0
        while x<180:
            if abs(x-cx)<9 and abs(y-cy)<7: x+=0.5; continue       # not its present place
            if anyin(out,ext,x,y)==0 and anyin(parts,ext,x,y)==0 and all(anyin(top,h,x,y)==0 and anyin(bot,h,x,y)==0 for h in H):
                cu=sum(anyin(top,p,x,y)*(p[2]-p[0])*(p[3]-p[1]) for p in P)
                d=min(math.hypot(px-x,py-y) for px,py in pts['3V3_AUX']); ds=math.hypot(x-cx,y-cy)
                res.append((cu,ds,x,y,k*90,d))
            x+=0.5
        y+=0.5
res.sort(); seen=[]
for cu,ds,x,y,r,d in res:
    if any(abs(x-a)<4 and abs(y-c_)<4 for a,c_ in seen): continue
    seen.append((x,y)); print('S1 at (%.1f, %.1f) turned %d: top copper under its pads %.2f mm2; %.1f mm from its present place; 3V3_AUX %.1f mm away'%(x,y,r,cu,ds,d))
    if len(seen)>=10: break
print('candidates in all:',len(res))

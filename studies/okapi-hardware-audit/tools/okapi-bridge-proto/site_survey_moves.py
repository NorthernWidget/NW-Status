"""What would have to move? For a window that holds the bridge with its crystal and capacitors, list the
places near the I2C bus by how little is in the way: parts whose pads fall inside, and top-track length."""
import sys, math, pcbnew
b=pcbnew.LoadBoard(sys.argv[1]); MM=pcbnew.ToMM; F=pcbnew.F_Cu
pads=[]   # (x0,y0,x1,y1,ref)
for f in b.GetFootprints():
    for p in f.Pads():
        if p.IsOnLayer(F) or p.HasHole():
            q=p.GetBoundingBox(); pads.append((MM(q.GetLeft()),MM(q.GetTop()),MM(q.GetRight()),MM(q.GetBottom()),f.GetReference()))
    cy=f.GetCourtyard(pcbnew.F_CrtYd)
    if f.GetLayer()==F and cy.OutlineCount():
        q=cy.BBox(); pads.append((MM(q.GetLeft()),MM(q.GetTop()),MM(q.GetRight()),MM(q.GetBottom()),f.GetReference()))
segs=[]; pts={}
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA':
        p=t.GetPosition(); segs.append(((MM(p.x),MM(p.y)),(MM(p.x),MM(p.y)),t.GetNetname(),'via'))
    else:
        s=(MM(t.GetStart().x),MM(t.GetStart().y)); e=(MM(t.GetEnd().x),MM(t.GetEnd().y))
        if t.GetLayer()==F: segs.append((s,e,t.GetNetname(),'top'))
    if t.GetNetname() in ('SCL','SDA_OB','3V3_AUX','RX_EXT','TX_EXT'):
        s=t.GetStart(); pts.setdefault(t.GetNetname(),[]).append((MM(s.x),MM(s.y)))
near=lambda n,x,y: min(math.hypot(px-x,py-y) for px,py in pts[n])
BIG={'IC1','U41','U45','U42','U29','S1','S2','BT1','J1','J2','J3','J4','XTAL1','C5','L2','L3','U3','U32','U27','U33','U17','U18','U19','U20','MS1','J9','SD1','RTC1','H1','H2','H3','LOGO1','ISP1'}
out=[]
for (w,h) in ((9.5,6.5),(6.5,9.5),(8.0,8.0)):
    x=117.5
    while x+w<180.5:
        y=98.0
        while y+h<150.0:
            refs=set(r for (a,c,d,e,r) in pads if d>x and a<x+w and e>y and c<y+h)
            if not (refs & BIG):
                cx,cy=x+w/2,y+h/2
                dI=max(near('SCL',cx,cy),near('SDA_OB',cx,cy)); dT=max(near('RX_EXT',cx,cy),near('TX_EXT',cx,cy))
                if dI<14:
                    L={}; nv=0
                    for s,e,n,k in segs:
                        if k=='via':
                            if x<s[0]<x+w and y<s[1]<y+h: nv+=1
                            continue
                        m=max(1,int(math.hypot(e[0]-s[0],e[1]-s[1])/0.25)); c=sum(1 for i in range(m+1) if x<s[0]+(e[0]-s[0])*i/m<x+w and y<s[1]+(e[1]-s[1])*i/m<y+h)
                        if c: L[n]=L.get(n,0)+math.hypot(e[0]-s[0],e[1]-s[1])*c/(m+1)
                    out.append((len(refs)*3+len(L)+nv*0.5,(w,h),(round(cx,1),round(cy,1)),sorted(refs),len(L),round(sum(L.values()),1),nv,round(dI,1),round(dT,1),round(near('3V3_AUX',cx,cy),1)))
            y+=0.5
        x+=0.5
out.sort(key=lambda r:r[0]); seen=[]
for r in out:
    if any(abs(r[2][0]-s[0])<5 and abs(r[2][1]-s[1])<5 for s in seen): continue
    seen.append(r[2])
    print('window %sx%s at %s | parts to move: %s | top nets crossing: %d (%.1f mm), vias %d | to I2C %.1f, trunk %.1f, 3V3_AUX %.1f mm'%(r[1][0],r[1][1],r[2],' '.join(r[3]) or 'none',r[4],r[5],r[6],r[7],r[8],r[9]))
    if len(seen)>=12: break

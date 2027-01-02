# drains lie in the gutter
import collections as _co
B_=[]
for v in S['m'].values():
    for u in v:
        for r in(u.exterior,*u.interiors):
            c=list(r.coords);B_+=[LineString(c[i:i+31]) for i in range(0,len(c)-1,30)]
kT=STRtree(B_);mT=STRtree([u for v in S['m'].values() for u in v]);n=_co.Counter();out=[];GR=STRtree([Point(t[1],t[2]) for t in PT if t[0]=='grate'])
for t in PT:
    if t[0]=='grate':
        p=Point(t[1],t[2]);L=B_[int(kT.nearest(p))];d=L.distance(p);ins=len(mT.query(p,predicate='intersects'))
        if d>.62 or not ins:
            if d>5: n['gone']+=1;continue
            pr=L.project(p);q=L.interpolate(pr);a,b=L.interpolate(max(0,pr-.6)),L.interpolate(min(L.length,pr+.6));dx,dy=b.x-a.x,b.y-a.y;k=math.hypot(dx,dy) or 1;nn=(-dy/k,dx/k)
            z=[Point(q.x+s*.42*nn[0],q.y+s*.42*nn[1]) for s in(1,-1)];z=[u for u in z if len(mT.query(u,predicate='intersects'))]
            if len(z)!=1 or len(GR.query(z[0],predicate='dwithin',distance=2.5))>1: n['gone']+=1;continue
            t=(t[0],round(z[0].x,2),round(z[0].y,2),math.atan2(dy,dx),*t[4:]);n['moved']+=1
    out.append(t)
PT[:]=out;print(dict(n))

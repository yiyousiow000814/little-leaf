# the dropped kerb of a drive lies exactly on the kerb line; where the kerb bends it is moved, made shorter or left out
import numpy as np, shapely, collections as _co
B_=[]
for v in S['m'].values():
    for u in v:
        for r in(u.exterior,*u.interiors):
            c=list(r.coords);B_+=[LineString(c[i:i+31]) for i in range(0,len(c)-1,30)]
kT=STRtree(B_);D=[i for i,t in enumerate(PT) if t[0] in('dropk','dropw')];n=_co.Counter();rm=set();Z=[]
def ks(t,s,w): return [(t[1]+math.cos(t[3])*-1.4*s-math.sin(t[3])*y*s,t[2]+math.sin(t[3])*-1.4*s+math.cos(t[3])*y*s) for y in(-w/2-.7,-w/4,0,w/4,w/2+.7)]
Q=[p for i in D for p in ks(PT[i],PT[i][4],3.4)];dd=kT.query_nearest([Point(p) for p in Q],return_distance=True,all_matches=False)[1].reshape(-1,5)
bad=[k for k in range(len(D)) if dd[k].max()>.22];h=_co.Counter(round(float(min(dd[k].max(),3)),1) for k in range(len(D)));print(len(D),'off',len(bad),sorted(h.items()))
def worst(t): 
    p=[Point(q) for q in ks(t,t[4],3.4)];return max(B_[int(j)].distance(q) for q,j in zip(p,kT.nearest(p)))
for k in bad:
    i=D[k];t=PT[i];c,s=math.cos(t[3]),math.sin(t[3]);kx,ky=t[1]-1.4*t[4]*c,t[2]-1.4*t[4]*s;best=None
    for sc in(1,.8,.62):
        for sh in(0,.4,-.4,.8,-.8,1.2,-1.2,1.7,-1.7):
            p=Point(kx-s*sh,ky+c*sh);L=B_[int(kT.nearest(p))];q=L.interpolate(L.project(p))
            if q.distance(p)>1.2: continue
            pr=L.project(p);a,b=L.interpolate(max(0,pr-1)),L.interpolate(min(L.length,pr+1));dx,dy=b.x-a.x,b.y-a.y;d=math.hypot(dx,dy)
            if d<.5: continue
            nx,ny=-dy/d,dx/d
            if nx*c+ny*s<0: nx,ny=-nx,-ny
            if nx*c+ny*s<.9: continue
            z=t[0],q.x+1.4*sc*nx,q.y+1.4*sc*ny,math.atan2(ny,nx),sc;w=worst(z);cost=w+abs(sh)*.05+(1-sc)*.3
            if w<.16 and (best is None or cost<best[0]): best=(cost,z)
        if best: break
    Z.append([round(t[1],1),round(t[2],1),20])
    if best: PT[i]=(best[1][0],round(best[1][1],2),round(best[1][2],2),best[1][3],best[1][4],*t[5:]);n['moved' if best[1][4]==1 else 'shorter']+=1
    else: rm.add(i);n['gone']+=1
PT[:]=[t for i,t in enumerate(PT) if i not in rm];print(dict(n));json.dump(Z,open('/tmp/bt/z224.json','w'))

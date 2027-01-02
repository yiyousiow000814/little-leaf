exec(open('/tmp/cw/q372.py').read().split("if __name__")[0])
from shapely.strtree import STRtree
from shapely.affinity import rotate,translate
from shapely.geometry import box
b=B[2381];c=b['g'].centroid;print(b)
print([(a['k'],round(a['g'].area),[round(v) for v in a['g'].bounds]) for a in W['areas'] if a['g'].distance(b['g'])<4 and a['g'].area<900],[(p[0],round(float(p[1])),round(float(p[2])),round(float(p[3]),2)) for p in W['pts'] if b['g'].distance(Point(p[1:3]))<12],[(l['k'] if isinstance(l,dict) else l[0]) for l in W['lines'] if (l['g'] if isinstance(l,dict) else l[1]).distance(b['g'])<4] if 0 else '')
ob=STRtree([q['g'] for q in B]);
A=[a for a in W['areas'] if a['k'] not in('grass','meadow','wood','forest','heath','rock','scree','lawnw','hill')];big=STRtree([a['g'] for a in A])
print(Counter(a['k'] for a in A if a['g'].distance(c)<400).most_common(25)) if 'Counter' in globals() else None
rl=[LineString([p[:2] for p in q['线形']]) for q in R];rt=STRtree(rl)
ra=STRtree([LineString(r['l']) if not hasattr(r['l'],'length') else r['l'] for r in W['rails']]) if isinstance(W['rails'][0],dict) else None
out=[]
for i,q in enumerate(R):
    l=rl[i]
    if l.distance(c)>450 or q['种类'] not in('hw','street','lane','rural','main') : continue
    z=lambda s:np.interp(s,np.r_[0,np.cumsum(np.hypot(*np.diff(np.array(q['线形'])[:,:2],axis=0).T))],np.array(q['线形'])[:,2])
    for s in np.arange(16,l.length-16,6):
        if any(g['位置']!='地面' and g['起']-10<s<g['止']+10 for g in q['分段']): continue
        p=l.interpolate(s);u=l.interpolate(s+3);h=math.atan2(u.y-p.y,u.x-p.x)
        for sg in(1,-1):
            d=q['宽']/2+(q['人行道宽'] or 0)+9;C=Point(p.x-math.sin(h)*sg*d,p.y+math.cos(h)*sg*d);f=translate(rotate(box(-13,-8,13,8),h,(0,0),use_radians=True),C.x,C.y)
            if len(ob.query(f.buffer(18),predicate='intersects')): continue
            if any(rl[k].distance(f)<R[k]['宽']/2+(R[k]['人行道宽'] or 0)+.6 for k in rt.query(f.buffer(12)) ): continue
            if ra is not None and len(ra.query(f.buffer(8),predicate='intersects')): continue
            ks=[A[k]['k'] for k in big.query(f,predicate='intersects')]
            zs=[H[int(y//6),int(x//6)] for x in np.linspace(f.bounds[0],f.bounds[2],5) for y in np.linspace(f.bounds[1],f.bounds[3],5)];r=float(z(s));out.append((max(abs(v-r) for v in zs),round(C.x,1),round(C.y,1),round(h,3),sg,round(r,1),i,q.get('名字'),round(C.distance(c)),ks))
import collections
seen=[]
for v in sorted((v for v in out if v[8]<650),key=lambda v:v[0]):
    if all(math.dist(v[1:3],u[1:3])>40 for u in seen): seen.append(v);print(v)
    if len(seen)>14: break

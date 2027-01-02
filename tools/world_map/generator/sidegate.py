"""Gates where a depot track crosses a road on the level. World.pkl, between slices.py and export.py. Lines with worked-out heights already have theirs (levels.py)."""
import pickle,math,sys
from shapely.geometry import *
from shapely.strtree import STRtree
F=sys.argv[1] if len(sys.argv)>1 else '/tmp/h/world.pkl';W=pickle.load(open(F,'rb'));RD=[r for r in W['roads'] if r['c'] not in('ghost','trail','path','track')];T=STRtree([r['l'] for r in RD]);n=0
B=[p[1:3] for p in W['pts'] if p[0] in('barrier','xing')]
for r in W['rails']:
    if 'vz' in r and not r.get('sd'): continue
    for i in T.query(r['l'],predicate='intersects'):
        q=RD[i];X=r['l'].intersection(q['l'])
        for p in getattr(X,'geoms',[X]):
            p=p.centroid
            if any(b.distance(p)<4 for s in(r,q) for k in('br','tn','ov') for b in(s.get(k) or [])) or any(math.dist(b,(p.x,p.y))<11 for b in B): continue
            t=r['l'].project(p);u,v=r['l'].interpolate(max(0,t-4)),r['l'].interpolate(min(r['l'].length,t+4));ra=math.atan2(v.y-u.y,v.x-u.x)
            s=q['l'].project(p);u,v=q['l'].interpolate(max(0,s-4)),q['l'].interpolate(min(q['l'].length,s+4));sn=max(.34,abs(math.sin(ra-math.atan2(v.y-u.y,v.x-u.x))))
            W['pts']+=[('xing',p.x,p.y,ra,max(.5,q['w']/6/sn)),('barrier',p.x,p.y,ra,max(.9,q['w']/6.4))];B.append((p.x,p.y));n+=1;print('gate',r.get('n'),r.get('c'),q['c'],round(p.x),round(p.y))
pickle.dump(W,open(F,'wb'));print('gates on depot sidings',n)

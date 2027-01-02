# the drawn surface of footpaths follows the ways: what later programs lengthened, moved or took away is made good here. run just before export.py
import pickle,collections,shapely,numpy as np
from shapely.geometry import *;from shapely.ops import unary_union
from shapely import STRtree
W=pickle.load(open('/tmp/h/world.pkl','rb'));RD,AR,S=W['roads'],W['areas'],W['surf'];C=collections.Counter();spots=[]
BL,PT,LN=W['blds'],W['pts'],W['lines'];import math
try: exec(open('/tmp/h/plots25.py').read(),globals());plots25();exec(open('/tmp/h/plotwet.py').read(),globals());plotwet();exec(open('/tmp/h/plots26.py').read(),globals());plots26();exec(open('/tmp/h/fencecut.py').read(),globals());fencecut();exec(open('/tmp/h/railwet.py').read(),globals());railwet();railyard();laneyard();S=W['surf'];exec(open('/tmp/h/late27.py').read(),globals());exec(open('/tmp/h/list28.py').read(),globals());exec(open('/tmp/h/list29.py').read(),globals());exec(open('/tmp/h/list31.py').read(),globals());exec(open('/tmp/h/list32.py').read(),globals());exec(open('/tmp/h/list33.py').read(),globals());exec(open('/tmp/h/list34.py').read(),globals());exec(open('/tmp/h/list35.py').read(),globals());exec(open('/tmp/h/list36.py').read(),globals());exec(open('/tmp/h/list37.py').read(),globals());exec(open('/tmp/h/list38.py').read(),globals());exec(open('/tmp/h/list39.py').read(),globals());exec(open('/tmp/h/list40.py').read(),globals());exec(open('/tmp/h/list41.py').read(),globals());exec(open('/tmp/h/list42.py').read(),globals());exec(open('/tmp/h/list43.py').read(),globals());exec(open('/tmp/h/list44.py').read(),globals());exec(open('/tmp/h/list45.py').read(),globals());exec(open('/tmp/h/list46.py').read(),globals());exec(open('/tmp/h/list47.py').read(),globals());exec(open('/tmp/h/list48.py').read(),globals());exec(open('/tmp/h/list49.py').read(),globals());exec(open('/tmp/h/list50.py').read(),globals());exec(open('/tmp/h/list51.py').read(),globals());exec(open('/tmp/h/list53.py').read(),globals());exec(open('/tmp/h/list54.py').read(),globals());exec(open('/tmp/h/list55.py').read(),globals())          # yards for all other houses that still stand bare
except Exception as e: print('plots25 failed',repr(e))
poly=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>.05]
F=[g.buffer(0) for g in S['f']];M=[g for v in S['m'].values() for g in v];ALL=F+M+list(S['w']);T=STRtree(ALL);HA=[a['g'] for a in AR if a['k'] in('court','court_d','plaza','yard','parking','gravelc','deck','asphalt','slab','pier','quay','platform','spot','sandlot','snowlot')];HT=STRtree(HA)
RL=[r for r in RD if r['c'] in('path','ped','alley') and not r.get('us')];new=[]
for r in RL:
    hid=[u.buffer(r['w']/2+.6) for k in('br','tn','ov','oa','un') for u in(r.get(k) or []) if hasattr(u,'length')];g=r['l'].buffer(r['w']/2-.05)
    q=[ALL[int(i)] for i in T.query(r['l'],predicate='dwithin',distance=.2)]+[HA[int(i)] for i in HT.query(r['l'],predicate='dwithin',distance=.2)]
    d=r['l'].difference(unary_union(q+hid).buffer(.15)) if q or hid else r['l']
    for u in getattr(d,'geoms',[d]):
        if u.geom_type!='LineString' or u.length<1.5: continue
        b=u.buffer(r['w']/2)
        if hid: b=b.difference(unary_union(hid))
        b=b.difference(unary_union([x for x in q if x not in F]).buffer(.02)) if q and 0 else b
        new+=poly(b);C['stretches of path that had no surface']+=1;C['metres']+=u.length;spots.append((round(u.centroid.x),round(u.centroid.y),round(u.length)))
LT=STRtree([r['l'] for r in RL]);LW=[r['w'] for r in RL];keep=[]
for g in F:                                              # surface without a way
    i=LT.query(g,predicate='dwithin',distance=2.5)
    if not len(i):
        if g.area<45: keep.append(g)                      # the few slabs from a door to the street have no way of their own
        else: C['surface without a path']+=1;C['its area']+=g.area
        continue
    if g.area>12:
        z=unary_union([RL[int(j)]['l'].buffer(LW[int(j)]/2+4) for j in i]);o=g.difference(z)
        o=[u for u in poly(o) if u.area>14]
        if o: C['pieces without a path']+=len(o);C['area of them']+=sum(u.area for u in o);g=g.difference(unary_union(o).buffer(.05))
    keep+=poly(g)
if new:
    NT=STRtree(new);seen=set();out=[]
    U=unary_union(new);G=poly(U);GT=STRtree(keep);use=set()
    for g in G:
        i=[int(j) for j in GT.query(g,predicate='intersects') if int(j) not in use];use|=set(i);out+=poly(unary_union([g]+[keep[j] for j in i]).buffer(.02).buffer(-.02))
    keep=[g for j,g in enumerate(keep) if j not in use]+out
print('footsync',{k:round(v) for k,v in C.items()},sorted(spots,key=lambda t:-t[2])[:40])
import sys
if 'dry' not in sys.argv: S['f']=keep;pickle.dump(W,open('/tmp/h/world.pkl','wb'))

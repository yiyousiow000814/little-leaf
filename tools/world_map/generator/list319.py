# 贝壳岛: one road surface for the whole island (user, 2026-12-27 22:54): the brown lanes take the light surface of the main street; widths, shapes and junctions stay
from shapely.geometry import box as _bx9
from shapely.ops import unary_union as _uu9
_I9=_bx9(5480,15700,6170,16300);_n9={}
for k in(1,2,4,5):
    v=S['m'][k];z=[g for g in v if g.intersects(_I9)];_n9[k]=len(z);v[:]=[g for g in v if not g.intersects(_I9)];S['m'][3]+=z
z=[g for g in S['m'][3] if g.intersects(_I9)];u=_uu9([g.buffer(.04,join_style=2) for g in z]).buffer(-.04,join_style=2);S['m'][3][:]=[g for g in S['m'][3] if not g.intersects(_I9)]+[g for g in getattr(u,'geoms',[u]) if g.area>.3]
_f9=len(S['fl']);S['fl'][:]=[l for l in S['fl'] if not l.intersects(_I9)]
_b9=len(S['bo']);S['bo'][:]=[l for l in S['bo'] if not l.intersects(_I9)]
for k in('ed',):          # no kerb line runs across the road where two surfaces met
    r=_uu9([g.buffer(-.4) for g in getattr(u,'geoms',[u])]);o=[]
    for l in S[k]:
        if not l.intersects(r): o.append(l);continue
        d=l.difference(r);o+=[q for q in getattr(d,'geoms',[d]) if q.geom_type=='LineString' and q.length>.6]
    S[k][:]=o
print('319 贝壳岛 one surface',_n9,'pieces before',len(z),'after',len(getattr(u,'geoms',[u])),'flat stones',_f9-len(S['fl']),'bands',_b9-len(S['bo']))

# cars that no gate lets out: they stay in the car park near by
import math as _m9
for x,y in((11529,3080),(14432,3235),(8623,6443),(15694,8396)):
    c=[(_m9.dist(p[1:3],(x,y)),k) for k,p in enumerate(PT) if str(p[0])[:3]=='car'];d,k=min(c)
    if d<1.8: PT.pop(k);print('car taken out',x,y)

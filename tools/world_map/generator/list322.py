# 贝壳岛: the mouth corners get the slightly wider curve of the 3D world (surface.md of PR 765, b45da5c5); two scraps of centre line go
import math
from shapely.geometry import Point,Polygon,LineString,box
from shapely.ops import unary_union,linemerge
_P2=[(5705,15901.7),(5712.1,15901.2),(5719.1,15914.9),(5728.2,15915.9),(5833.5,15896.1),(5836,15903.2),(5843,15892.4),(5844.9,15899.8),(5852.5,15896.6),(5861.3,15892.8),(5863.69,15902.48),(5865,15883),(5876,15878.7),(5951,15872.4),(5963.4,15872.3),(5994.8,15875.1),(5996.2,15867.7)]
_i2=max((k for k,g in enumerate(S['m'][3]) if g.intersects(Point(5850,15900).buffer(300))),key=lambda k:S['m'][3][k].area);_U2=_V2=S['m'][3][_i2];_ok=0
_cl={r/10:_U2.buffer(r/10,quad_segs=24).buffer(-r/10,quad_segs=24) for r in range(24,140,2)}
for p in _P2:
    q=Point(p);r=min(_cl,key=lambda r:_cl[r].boundary.distance(q));d=_cl[r].boundary.distance(q);print(p,r,round(d,2))
    if d<.08:
        c=max((u for u in getattr(_cl[r].difference(_U2),'geoms',[_cl[r].difference(_U2)]) if u.geom_type=='Polygon'),key=lambda u:-u.distance(q)*100+u.area)
        if c.distance(q)<.3 and c.area<6: _V2=_V2.union(c.buffer(.005));_ok+=1
_V2=max(getattr(_V2,'geoms',[_V2]),key=lambda g:g.area).buffer(0);_ch=_V2.difference(_U2);_zn=_ch.buffer(.3);S['m'][3][_i2]=_V2
_o=[]
for g in S['w']:
    if g.intersects(_ch): _o+=[u for u in getattr(g.difference(_V2),'geoms',[g.difference(_V2)]) if u.geom_type=='Polygon' and u.area>.05]
    else: _o.append(g)
S['w'][:]=_o
_e=[];_cut=0
for l in S['ed']:
    if l.intersects(_zn) and l.distance(_U2.boundary)<.05: z=l.difference(_zn);_e+=[u for u in getattr(z,'geoms',[z]) if u.geom_type=='LineString' and u.length>.05];_cut+=1
    else: _e.append(l)
_nw=_V2.boundary.intersection(_zn);_nw=linemerge(_nw) if _nw.geom_type=='MultiLineString' else _nw;_e+=[u for u in getattr(_nw,'geoms',[_nw]) if u.geom_type=='LineString' and u.length>.05];S['ed'][:]=_e
_x=len(RD);RD[:]=[r for r in RD if not(r['l'].length<6 and r['l'].distance(Point(5779,15821.2))<1.2)]
print('322 corners',_ok,'of',len(_P2),'ground',round(_ch.area,2),'kerb lines cut',_cut,'scraps of centre line',_x-len(RD))

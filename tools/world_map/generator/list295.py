# the rubbish yard of 贝壳岛 gets a lowered kerb for the hand cart; the step in the pavement beside its cargo pier becomes straight; the lane by the north shore gets room to turn
import shapely
from shapely.geometry import Polygon,LineString,box
from shapely.ops import unary_union
PT.append(('dropk',5802.58,15911.94,-.198,1))
_f=Polygon([(787.6+5000,15811.0),(5787.6,15813.4),(5781,15816.2),(5780.05,15815.4)])
_i=min(range(len(S['w'])),key=lambda i:S['w'][i].distance(_f.centroid)+(0 if S['w'][i].distance(_f)<.5 else 9));_ca=unary_union([m for v in S['m'].values() for m in v if m.distance(_f)<3])
S['w'][_i]=unary_union([S['w'][_i],_f.buffer(.05).difference(_ca)]).buffer(.02).buffer(-.02)
# hammerhead
_b=box(5947.2,15836.4,5956,15840.9)
_k,_j=next((k,j) for k,v in S['m'].items() for j,m in enumerate(v) if m.buffer(.1).contains(shapely.Point(5956.7,15838)))
_o=S['m'][_k][_j];_n=unary_union([_o,_b]);_loc=_b.buffer(3.2);_n=unary_union([_n,_n.buffer(1.8).buffer(-1.8).intersection(_loc)]);_n=_n.difference(_loc).union(_n.intersection(_loc).buffer(-.0));_c=_b.buffer(-1.2).buffer(1.2)
_n=unary_union([_n.difference(_b),_c,_n.intersection(box(5953,15834,5960,15843))]).buffer(.02).buffer(-.02);S['m'][_k][_j]=_n
_i=max(range(len(S['w'])),key=lambda i:S['w'][i].intersection(_loc).area)
S['w'][_i]=unary_union([S['w'][_i],_c.buffer(1.9)]).difference(_n).buffer(.02).buffer(-.02)
_e=[];_z=_b.buffer(1.9)
for q in S['ed']:
    if q.distance(_z)>0: _e.append(q);continue
    d=q.difference(_z);_e+=[u for u in getattr(d,'geoms',[d]) if u.geom_type=='LineString' and u.length>.05]
_x=_n.boundary.intersection(_z);_x=shapely.line_merge(_x) if _x.geom_type=='MultiLineString' else _x
_e+=[u for u in getattr(_x,'geoms',[_x]) if u.geom_type=='LineString' and u.length>.05];S['ed'][:]=_e
print('贝壳岛 yard, pavement, turning place',_k,round(_n.area-_o.area,1))

_v=[p for p in PT if p[0]=='van' and abs(p[1]-5776)<12 and abs(p[2]-15812)<12];n0=len(PT)
PT[:]=[p for p in PT if not(p[0]=='shellheap' and any(math.hypot(p[1]-v[1],p[2]-v[2])<6.2 for v in _v))];print('heaps away from the van',n0-len(PT))

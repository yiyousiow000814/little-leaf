# narrow ways stay level until they have left the pavement, 222 parked cars moved, floor of 枫林中央站
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_n=Counter()
for i,s,t,e in json.load(open('/tmp/h/storeys363.json')): b=BL[i];b['h']=s;b['eave']=e;b['tall']=t;_n[s]+=1
_m=0;_far=[]                                             # parked cars moved off slopes and rails: [kind, x, y, new x, new y, (new angle)]
for _q in json.load(open('/tmp/h/cars363.json')):
    _d,_j=min((math.hypot(_p[1]-_q[1],_p[2]-_q[2]),_j) for _j,_p in enumerate(W['pts']) if _p[0]==_q[0])
    if _d>2.5:_far.append((_q[:3],round(_d,1)));continue
    _p=list(W['pts'][_j]);_p[1],_p[2]=_q[3],_q[4]
    if len(_q)>5:_p[3]=_q[5]
    W['pts'][_j]=tuple(_p);_m+=1
print('cars moved',_m,'not found',_far)
_u=(.9397,.342);_v=(-.342,.9397);_o=(11594.91,2833.26)       # the car park of 铜栗缆车站 : only the level part, the slope behind it stays snow
_at=lambda a,b:(_o[0]+_u[0]*a+_v[0]*b,_o[1]+_u[1]*a+_v[1]*b)
_a=[a for a in W['areas'] if a['k']=='parking' and a['g'].contains(Point(11600,2842)) and a['g'].area<6000];assert len(_a)==1,len(_a)
from shapely.ops import unary_union as _uu
_w=.8;_e=_at(5.2,16.9);_f=_at(8.1,16.9);_mv={(11589.76,2847.35):_e,(11590.47,2847.61):_e,(11590.79,2844.54):_f,(11591.97,2844.96):_f}
for _j,_p in enumerate(W['pts']):                              # one row of four, two places along the low edge
    _k=(_p[1],_p[2])
    if _p[0] not in('bay','baya','car','car2','car_y'):continue
    _q=_mv.get(_k)
    if _q is None and math.dist(_k,(11592.3,2839))<7.5 and abs((_k[0]-_o[0])*_u[0]+(_k[1]-_o[1])*_u[1])<1.5:_b=(_k[0]-_o[0])*_v[0]+(_k[1]-_o[1])*_v[1];_q=_at(_w,round(_b/3)*3)
    if _q:W['pts'][_j]=(_p[0],round(_q[0],2),round(_q[1],2),round(_p[3]+(math.pi/2 if _k in _mv else 0),3),*_p[4:])
_old=_a[0]['g'];_near=[b['g'].buffer(.5) for b in W['blds'] if b['g'].distance(_old)<6]+[a['g'].buffer(.2) for a in W['areas'] if a['k']=='snowlot' and a['g'].distance(_old)<3]
_g=_old.intersection(Polygon([_at(*q) for q in((-9,-20),(15.9,-20),(15.9,30),(-9,30))])).union(Polygon([_at(*q) for q in((-2.2,2),(-2.2,11),(3.2,11),(3.2,19.6),(15.9,19.6),(15.9,2))])).difference(_uu(_near)).buffer(-.8).buffer(.8)
_a[0]['g']=max(getattr(_g,'geoms',[_g]),key=lambda q:q.area)
print('car park of the cable car',round(_old.area),'->',round(_a[0]['g'].area),_g.geom_type)
print('363',dict(_n))

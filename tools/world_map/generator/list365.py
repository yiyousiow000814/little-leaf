# car tower of 炉火街 down to its street
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_n=Counter()
for i,s,t,e in json.load(open('/tmp/h/storeys365.json')): b=BL[i];b['h']=s;b['eave']=e;b['tall']=t;_n[s]+=1
import math,json
from shapely.affinity import rotate as _ro,translate as _tr
_M=json.load(open('/tmp/h/move365.json'));_K={(11458.8,2810.8):'car2',(11558.8,2796.6):'car_g',(14559.7,3084.3):'car',(23361.7,6844.7):'car_g',(12231.1,6729.1):'car_y',(3508.4,10475.8):'car_w'}      # the six list364 took away come back beside a street
_DV=('dvp','dvs','dvf','dvc','dvg','dvh');_n=Counter()
def _under(x,y):return [a for a in W['areas'] if a['k'] in _DV and a['g'].distance(Point(x,y))<.4]
_smp={a['k']:a for a in W['areas'] if a['k'] in _DV}
_carlike=lambda k:k.startswith(('car','bay','van','gtruck','ambul'))
for _q in _M['搬车']:
    (_x,_y),(_u,_v),_h=_q['原来'],_q['新位'],_q['车头角度'];_got=[]
    for _j,_p in enumerate(W['pts']):
        if _carlike(_p[0]) and math.hypot(_p[1]-_x,_p[2]-_y)<.8:
            W['pts'][_j]=(_p[0],_u,_v,round(_h+(math.pi/2 if _p[0].startswith('bay') else 0),3),*_p[4:]);_got.append((_p[0],round(_p[3],2)))
    if (_x,_y) in _K and not any(g[0]==_K[_x,_y] for g in _got):W['pts'].append((_K[_x,_y],_u,_v,_h,1));_got.append((_K[_x,_y],'back'))
    _o=_under(_x,_y);_kind=_o[0]['k'] if _o else 'dvp'
    for a in _o:W['areas'].remove(a);_n['drive']+=1
    _big=any(g[0]=='gtruck' for g in _got);_l,_w=(4.6,1.7) if _big else (2.9,1.55)
    _g=_tr(_ro(Polygon([(-_l,-_w),(_l,-_w),(_l,_w),(-_l,_w)]),_h,origin=(0,0),use_radians=True),_u,_v)
    _a=dict(_smp[_kind]);_a['g']=_g;W['areas'].append(_a);print('moved',_q['地方'],(_x,_y),(_u,_v),_got,_kind,'on house',any(b['g'].intersects(_g) for b in W['blds']))
for _t in _M['空车道不做平台']:
    _o=_under(_t[1],_t[2]);_n['empty drive']+=len(_o)
    if not _o:print('no drive at',_t,[(a['k'],round(a['g'].distance(Point(_t[1],_t[2])),1)) for a in W['areas'] if a['g'].area<200 and a['g'].distance(Point(_t[1],_t[2]))<4])
    for a in _o:W['areas'].remove(a)
_s=_M['滑雪坡路停车场'];(_f,_g)=_s['车 car_g']
for _x,_y in _s['拿掉空车位 bayg']:
    _j=[j for j,p in enumerate(W['pts']) if p[0]=='bayg' and math.hypot(p[1]-_x,p[2]-_y)<.8]
    for j in _j[:1]:W['pts'].pop(j);_n['bay']+=1
for j,p in enumerate(W['pts']):
    if p[0]=='car_g' and math.hypot(p[1]-_f[0],p[2]-_f[1])<.8:W['pts'][j]=(p[0],*_g,*p[3:]);_n['one bay west']+=1
print(dict(_n))
print('365',dict(_n))

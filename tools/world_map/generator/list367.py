# places against a cliff moved, slope round the car park of 雾泉乡 cut back, steps on steep paths
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_n=Counter()
for i,s,t,e in json.load(open('/tmp/h/storeys367.json')): b=BL[i];b['h']=s;b['eave']=e;b['tall']=t;_n[s]+=1
import math,json
from shapely.affinity import rotate as _ro,translate as _tr
_M=json.load(open('/tmp/h/move367.json'));_DV=('dvp','dvs');_n=Counter()
for _q in _M:                                    # three parking places against a cliff go to level ground; the car park of 雾泉乡 stays, the slope round it is cut back (ground367.json)
    (_x,_y),(_u,_v),_h=_q['原来'],_q['新位'],_q['车头角度'];_d=[a for a in W['areas'] if a['k'] in _DV and a['g'].distance(Point(_x,_y))<.6];assert len(_d)==1,_q
    _c=[p for p in W['pts'] if p[0].startswith('car') and math.hypot(p[1]-_x,p[2]-_y)<1.2]
    _r={id(p) for p in W['pts'] if p[0] in('dropk','cport_g','cgate_w2') and _d[0]['g'].distance(Point(p[1],p[2]))<2.2}|{id(p) for p in _c}
    W['pts'][:]=[p for p in W['pts'] if id(p) not in _r];_n['things away']+=len(_r);W['areas'].remove(_d[0])
    _g=_tr(_ro(Polygon([(-2.9,-1.55),(2.9,-1.55),(2.9,1.55),(-2.9,1.55)]),_h,origin=(0,0),use_radians=True),_u,_v)
    if _q['高'] is None:W['pts'].append(('bayg',_u,_v,round(_h+math.pi/2,3),1))
    else:_a=dict(_d[0]);_a['g']=_g;W['areas'].append(_a)
    W['pts'].append((_c[0][0] if _c else 'car',_u,_v,_h,1));_n['moved']+=1
print('367',dict(_n))

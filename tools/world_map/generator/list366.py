# five parking places of 云端城市, wooden stairs of 雪山村庄, steps at two paths
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_n=Counter()
for i,s,t,e in json.load(open('/tmp/h/storeys366.json')): b=BL[i];b['h']=s;b['eave']=e;b['tall']=t;_n[s]+=1
import math,json
from shapely.affinity import rotate as _ro,translate as _tr
_M=json.load(open('/tmp/h/move366.json'));_DV=('dvp','dvs','dvf','dvc','dvg','dvh');_n=Counter()
_sm=next(a for a in W['areas'] if a['k']=='dvp');_col=iter(('car','car_g','car_w'))
for _q in _M:                                    # five homes of 云端城市: a place beside the street, 100 to 318 m on foot
    (_u,_v),_h=_q['新位'],_q['车头角度']
    if _q['现在']:
        _x,_y=_q['现在'];_j=[j for j,p in enumerate(W['pts']) if p[0].startswith('car') and math.hypot(p[1]-_x,p[2]-_y)<.5];assert len(_j)==1,_q
        W['pts'][_j[0]]=(W['pts'][_j[0]][0],_u,_v,_h,*W['pts'][_j[0]][4:]);_o=[a for a in W['areas'] if a['k'] in _DV and a['g'].distance(Point(_x,_y))<.4];assert _o
        for a in _o:W['areas'].remove(a);_n['old place']+=1
    else:W['pts'].append((next(_col),_u,_v,_h,1))
    _a=dict(_sm);_a['g']=_tr(_ro(Polygon([(-2.9,-1.55),(2.9,-1.55),(2.9,1.55),(-2.9,1.55)]),_h,origin=(0,0),use_radians=True),_u,_v);W['areas'].append(_a);_n['place']+=1
# wooden stairs from the station square of 雪山村庄 to 缆车坡; steps at the ends of two paths (ends366.json has the heights)
_st=next(p for p in W['pts'] if p[0]=='stairs');W['pts'].append(('wstair',11575.3,2819.64,.45,1))
for (_x,_y),(_u,_v),_k in(((9058.0,6996.4),(9060.7,6994.5),2),((21828.7,14309.3),(21832.6,14307.1),3)):
    _h=math.atan2(_v-_y,_u-_x)-math.pi/2
    for _i in range(_k):W['pts'].append(('stairs',round(_x+(_u-_x)*(_i+.5)/_k,2),round(_y+(_v-_y)*(_i+.5)/_k,2),round(_h,3),.58,*_st[5:]));_n['steps']+=1
print('366',dict(_n))

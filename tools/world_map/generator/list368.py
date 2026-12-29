# parking of 雪山村庄, wooden stairs of 谷口, crossings and low bridges, storeys of 28 tree houses
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_n=Counter()
for i,s,t,e in json.load(open('/tmp/h/storeys368.json')): b=BL[i];b['h']=s;b['eave']=e;b['tall']=t;_n[s]+=1
import math,json
from shapely.ops import substring
import numpy as _np
from shapely.affinity import rotate as _ro,translate as _tr
from shapely.geometry import box as _bx
_n=Counter();_C='/home/user/little-leaf/docs/design/world/codex/雪山村庄/停车/数字.json';_J='/tmp/h/park368.json'
_K=json.load(open(_J))
def _pick(k,x,y,r=.5):
    c=[p for p in W['pts'] if p[0]==k and math.dist(p[1:3],(x,y))<r];assert len(c)==1,(k,x,y,c);return c[0]
# 雪山村庄: a garage with a terrace on top for two cars, one timber shelter of four bays, everything else beside the houses (design 雪山村庄停车, user 2026-12-29 08:41: okok)
_add=[]
for _k,_x,_y,_u,_v,_a in _K['挪动']:
    _p=_pick(_k,_x,_y);W['pts'].remove(_p);_add.append((_k,_u,_v,_p[3] if _a is None else _a)+tuple(_p[4:]));_n['moved']+=1
for _k,_x,_y in _K['拿掉']: W['pts'].remove(_pick(_k,_x,_y));_n['away']+=1
for _k,_x,_y in _K['拿掉地块']:
    _c=[a for a in W['areas'] if a['k']==_k and a['g'].buffer(.1).contains(Point(_x,_y))];assert len(_c)==1,(_k,_x,_y,len(_c));W['areas'].remove(_c[0]);_n['drives away']+=1
_add+=[('dropk',*q) for q in _K['路缘']]
W['pts'].extend(_add)
W['pts'][:]=[p for p in W['pts'] if not(p[0]=='snowheap' and math.dist(p[1:3],(11478.8,3006.7))<.5)]
W['pts']+=[('tgarage',*_K['露台车库'],1),('wshelt',*_K['车棚'][0],1),('wshelt',*_K['车棚'][1],1),('sflight9',*_K['楼梯'][0],1),('sflight8',*_K['楼梯'][1],1),('sflight8',*_K['楼梯'][2],1)]
W['pts'].append(('wstair',11366.9,2811.3,math.pi/2,1))          # 谷口缆车站: from the station square down to the lower 松灯巷
# bays cut by the pavement: smaller cars that fit; two loading bays: vans
for _k,_x,_y,_t,_u,_v in(('car_g',14452.68,2925.6,'car_v',14452.28,2925.6),('car_g',14460.56,2918.85,'car_v',14460.56,2918.05),('car_g',2167.06,6287.51,'car_v',2167.86,6286.71),('car_g',6632.31,1160.04,'car_v',6632.31,1159.04),('lorry',23787.63,13037.57,'van',23787.63,13037.57),('lorry',23554.83,13117.19,'van',23554.83,13117.19)):
    _p=_pick(_k,_x,_y);W['pts'][W['pts'].index(_p)]=(_t,_u,_v)+tuple(_p[3:]);_n['smaller vehicle']+=1
def _rebuild(r):
    s=_np.asarray(r['vs'],float);k=_np.asarray(r['vk']);e=[0]+[c for c in range(1,len(k)) if k[c]!=k[c-1]]+[len(k)]
    for f_,ks in(('br',(3,4,5)),('tn',(6,7)),('bk',(1,)),('cu',(2,))):
        o=[]
        for u,v in zip(e[:-1],e[1:]):
            if int(k[u]) not in ks: continue
            if o and o[-1][1]==u: o[-1][1]=v
            else: o.append([u,v])
        r[f_]=[q for q in(substring(r['l'],s[max(0,u)],s[min(len(s)-1,v)]) for u,v in o) if q.length>2]
_R={r['n']:r for r in W['rails'] if r.get('n') in('雪山线','海边线','半岛线','旧城货港支线') and not r.get('sd')}
# 雪山线 crosses 滑雪坡路 on the level: the track lies on the ground there, no viaduct over the road
_r=_R['雪山线'];_s=_np.asarray(_r['vs'],float);_a=_r['l'].project(Point(11372,3366));_k=_np.asarray(_r['vk']).copy();_g=_np.asarray(_r['vz'])-_np.asarray(_r['vg']);_m=(_s>_a-19)&(_s<_a+17);_k[_m]=_np.where(_g[_m]>.7,1,0);_r['vk']=_k;_rebuild(_r)
# 海边线 crosses 南线公路 on a bridge of its own, the road runs under both lines
_r=_R['海边线'];_s=_np.asarray(_r['vs'],float);_a=_r['l'].project(Point(8103,8306));_L=_r['l'];_d=17.
_ns=_np.sort(_np.concatenate([_s,[_a-_d,_a+_d]]));_z=_np.interp(_ns,_s,_np.asarray(_r['vz'],float));_vg=_np.interp(_ns,_s,_np.asarray(_r['vg'],float));_k=_np.array([_r['vk'][min(len(_s)-1,int(_np.searchsorted(_s,q)))] for q in _ns])
_k[(_ns>=_a-_d)&(_ns<_a+_d)]=3;_r['vs'],_r['vz'],_r['vg'],_r['vk']=_ns,_z,_vg,_k;_rebuild(_r)
for _q in W['roads']:
    if _q.get('n')=='南线公路' and _q.get('ov') and any(g.distance(Point(8103,8306))<9 for g in _q['ov']):
        for _f in('ov','ovd','ovp'): _q[_f]=[];_n['road bridge away']+=1
# 旧城货港支线 shares the track of 半岛线 for its first 490 metres: same height, then one even fall to the yard road
_r=_R['旧城货港支线'];_b=_R['半岛线'];_s=_np.asarray(_r['vs'],float);_z=_np.asarray(_r['vz'],float).copy();_o=_z.copy();_k=_np.asarray(_r['vk']).copy();_g=_np.asarray(_r['vg'],float).copy();_bs=_np.asarray(_b['vs'],float);_last=0
for _i,_v in enumerate(_s):
    _p=_r['l'].interpolate(_v)
    if _v<560 and _b['l'].distance(_p)<.6:
        _u=_b['l'].project(_p);_z[_i]=_np.interp(_u,_bs,_np.asarray(_b['vz'],float));_g[_i]=_np.interp(_u,_bs,_np.asarray(_b['vg'],float));_k[_i]=_b['vk'][min(len(_bs)-1,int(abs(_bs-_u).argmin()))];_last=_i
_e=int(abs(_s-871).argmin());_z[_last:_e+1]=_np.interp(_s[_last:_e+1],[_s[_last],_s[_e]],[_z[_last],_z[_e]])
for _i in range(_last+1,_e+1):
    _h=_z[_i]-_g[_i];_k[_i]=(4 if _k[_i]==4 else 3) if _h>2.2 else 1 if _h>.6 else 0
_r['vz'],_r['vg'],_r['vk']=_z,_g,_k;_rebuild(_r);print('货港支线',round(float(_s[_last])),'most',round(float(abs(_z-_o).max()),1),'steepest',round(float((abs(_np.diff(_z))/_np.diff(_s)).max()*100),1))
for _p in[p for p in W['pts'] if p[0]=='lantern' and math.dist(p[1:3],(11457.8,3155.1))<.5]: W['pts'][W['pts'].index(_p)]=('lantern',11455.6,3149.3)+tuple(_p[3:])
_S=W['surf'];_z=[g for g in _S['f'] if hasattr(g,'distance') and g.distance(Point(11483,2997.6))<.01];assert len(_z)==1;_S['f'].remove(_z[0]);_q=_z[0].buffer(.4)     # the steep front path of house 1, stairs now
for _f in('ed','mo','fl'):
    _b=[g for g in _S[_f] if hasattr(g,'within') and g.within(_q)]
    for g in _b: _S[_f].remove(g);_n['edges away']+=1
print('w368',dict(_n))
print('368',dict(_n))

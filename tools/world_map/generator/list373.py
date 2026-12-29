# roots of the ancient tree, steps of 云端城市, two path ends of 白鹤城
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_n=Counter()
for i,s,t,e in json.load(open('/tmp/h/storeys373.json')): b=BL[i];b['h']=s;b['eave']=e;b['tall']=t;_n[s]+=1
import math
# 云端城市: the steps between 4850 and 4851 pressed into 4851: to the middle of the gap
_r=W['roads'][1016];_c=list(_r['l'].coords);assert len(_c)==7 and abs(_c[2][0]-14461.6)<.1 and abs(_c[4][0]-14451.8)<.1
_r['l']=LineString([_c[0],(14473.0,3069.9),(14463.6,3064.4),(14455.5,3066.2),(14451.0,3068.7),_c[5],_c[6]]);_n['steps moved']=1
assert _r['l'].buffer(1.5).distance(BL[4851]['g'])>.2 and _r['l'].buffer(1.5).distance(BL[4850]['g'])>.2,(_r['l'].distance(BL[4851]['g']),_r['l'].distance(BL[4850]['g']))
# the ancient tree of 29 Dec: its roots as designed; what now stands inside a root goes
_J=json.load(open('/tmp/h/elder373.json'));W['bt']['rt']=_J['rt'];W['bt']['tu']=_J['tu']
import csv as _csv
_mv={(r['kind'],float(r['原来x']),float(r['原来y'])):(float(r['新x']),float(r['新y'])) for r in _csv.DictReader(open('/tmp/h/elder_moved373.csv',encoding='utf-8-sig'))}
for _i,p in enumerate(W['pts']):
    _k=(p[0],round(p[1],1),round(p[2],1))
    if _k in _mv: W['pts'][_i]=(p[0],*_mv[_k])+tuple(p[3:]);_n['things beside the root']+=1
_H={(k,round(x,1),round(y,1)) for k,x,y in _J['hit']}-set(_mv);_o=[p for p in W['pts'] if (p[0],round(p[1],1),round(p[2],1)) not in _H];_n['things in roots out']=len(W['pts'])-len(_o);_n['asked']=len(_H);W['pts'][:]=_o
# tree house 137 leaves the root behind it
from shapely.affinity import translate as _tl
_b=BL[137];_g0=_b['g'];_dx,_dy=2.89,-5.26;_b['g']=_tl(_g0,_dx,_dy);_b['parts']=[(q[0]+_dx,q[1]+_dy)+tuple(q[2:]) for q in _b['parts']]
if _b.get('door'): _b['door']=(_b['door'][0]+_dx,_b['door'][1]+_dy)
for a in W['areas']:
    if a['k']=='deck' and 240<a['g'].area<270 and a['g'].distance(_g0)<1: a['g']=_tl(a['g'],_dx,_dy);_n['deck']+=1
for _i,p in enumerate(W['pts']):
    if p[0]=='crownring' and abs(p[1]-2660)<.1 and abs(p[2]-3940)<.1: W['pts'][_i]=(p[0],p[1]+_dx,p[2]+_dy)+tuple(p[3:]);_n['crown']+=1
for l in W['lines']:
    if l['k']=='rope' and l['l'].distance(_g0)<4:
        c=list(l['l'].coords);k=min((0,-1),key=lambda q:_g0.distance(Point(c[q])));c[k]=(c[k][0]+_dx,c[k][1]+_dy)+tuple(c[k][2:]);l['l']=LineString(c);_n['ropes']+=1
_l=len(W['lines']);W['lines'][:]=[l for l in W['lines'] if not(l['k']=='rope' and Point(2703.9,3983.9).distance(l['l'])<.5 and l['l'].length<62)];_n['bridge through the root out']=_l-len(W['lines'])
print('373',dict(_n))

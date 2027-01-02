# 贝壳岛 as the user approved it (2026-12-28 02:22): shell pavilion at the pier, conch bell tower, conch lamps, button strings, oyster walls
import json,math
from shapely.geometry import Point,Polygon,LineString,box
from shapely.ops import unary_union
from shapely import affinity as _a0
from collections import Counter
_n0=Counter();_D0=json.load(open('/tmp/h/plan_贝壳岛.json'));_F0={t['名字']:t for t in _D0['街上的造型']};import sys;sys.path.insert(0,'/tmp/h');import newplan
# the old shelter becomes the pavilion (same number, so nothing behind it changes its number)
_g=Polygon(_F0['扇贝候船厅']['边']);_b=BL[13482];assert _b['k']=='canopy';_c=_g.centroid;_e=_F0['扇贝候船厅']['边'];_an=math.atan2(_e[0][1]-_e[1][1],_e[0][0]-_e[1][0]);_b['parts']=[(_c.x+.9,_c.y+.6,6,2.6,_an,'flat','#ee7a5e')];_b['g']=newplan.rect(_b['parts'][0]);_b['n']='扇贝候船厅';_b['deco']=[['p',_e,'扇贝候船厅',10.2,'#ee7a5e']];_b.pop('door',None);_b['door']=None
for q in W['pois']+W['labels']:
    if '候船' in str(q.get('n') or q.get('t') or '') and math.dist((q['x'],q['y']),(5844.5,15788.1))<12: q['x'],q['y']=_c.x,_c.y;_n0['name moved']+=1
W['pois'].append(dict(i='boat',n='扇贝候船厅',x=_c.x,y=_c.y,d='等渡轮的地方。屋顶是一只张开的大扇贝，晚上从里面发光，船上的人远远就认得。',lv=2)) if not _n0['name moved'] else None
PT[:]=[p for p in PT if not(p[0]=='lamp' and math.dist(p[1:3],(5871.4,15782.3))<1)]
_a=_D0['加地'][0];_pg=Polygon(_a['边']).buffer(0);_q=[a for a in AR if a['k']=='quay' and a['g'].intersects(_pg.buffer(1)) and a['g'].area<3000];_hd=unary_union([h for v in [*S['m'].values(),S['w']] for h in v if h.intersects(_pg)]+[a['g'] for a in AR if a['k']=='pier' and a['g'].intersects(_pg)]+[a['g'] for a in AR if a['k']=='water' and a['g'].intersects(_pg)])
_big=unary_union([_pg.difference(_hd).buffer(.05)]+[a['g'].buffer(.05) for a in _q]).buffer(.6,join_style=2).buffer(-.65,join_style=2).difference(_hd);print('quays joined',[round(a['g'].area) for a in _q],round(_big.area))
AR[:]=[a for a in AR if not any(a is q for q in _q) and not(a['k'] in('sandlot','court','walk') and a['g'].intersection(_big).area>.6*a['g'].area)]
for a in AR:
    if a['k'] in('sandlot','court','walk') and a['g'].intersects(_big): a['g']=max(newplan.pp(a['g'].difference(_big)) or [a['g']],key=lambda g:g.area)
S['f'][:]=[u for g in S['f'] for u in([g] if not g.intersects(_big) else newplan.pp(g.difference(_big),.3))]
for u in newplan.pp(_big,3): AR.append({**(_q[0] if _q else dict(k='plaza',pri=2.1)),'g':u,'n':'码头前的石板地'});_n0['square m2']+=round(u.area)
# the tower of the church, the buttons, the needle
for n,t in _F0.items():
    if t.get('房子'): BL[int(t['房子'])].setdefault('deco',[]).append(['p',t['边'],n,t['顶'],t.get('颜色','#fff0d8')]);_n0['figure']+=1
_oy=unary_union([LineString(l['线']) for l in _D0['加线'] if l['种类']=='蚝壳墙']).buffer(.9)
LN[:]=[{**l,'l':u} for l in LN for u in([l['l']] if l['k'] not in('fence','hedge','lowwall') or not l['l'].intersects(_oy) else newplan.ll(l['l'].difference(_oy),.5))]
_rw=unary_union([g for v in [*S['m'].values()] for g in v if g.intersects(_oy)]);_gt=[LineString(l['线']) for l in _D0['加线'] if l['种类']=='蚝壳墙']
for l in _D0['加线']:
    if l['种类']=='蚝壳墙':
        g=LineString(l['线'])
        if g.intersection(_rw).length>.2: _n0['WALL ON THE ROAD m']+=g.intersection(_rw).length
        LN.append(dict(k='oysterwall',l=g,n='蚝壳墙'));_n0['oyster wall m']+=g.length
    else:
        b=BL[2485];b['deco']+=[['l',l['线'],l['种类'],4]]+[['o',[list(e)],'杆',5.2] for e in l['线']];_n0['string']+=1
for t in _D0['加东西']: assert t['种类']=='海螺灯';PT.append(('conchlamp',t['x'],t['y'],0,1));_n0['conch lamp']+=1
print('330',dict(_n0))

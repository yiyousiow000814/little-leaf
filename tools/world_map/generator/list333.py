# 贝壳岛 as the user approved it (2026-12-28 08:29): every house is a whole shell; ferry hall and bell tower are sea snails; strings, buttons, needle and conch lamps go
import json,math,os
from shapely.geometry import Point,Polygon,LineString,box
from shapely.ops import unary_union,nearest_points
from collections import Counter
_n3=Counter();_P3=json.load(open('/tmp/h/plan_贝壳岛_贝壳屋.json'));_K3=json.load(open('/tmp/h/plan_贝壳岛_贝壳形状.json'))
_SK=['#ffeac6','#ffcf9f','#fbf6ea','#ffcbb8'];_door=[]
for h in _P3['改房子']:
    i=h['旧编号'];b=BL[i];g=Polygon(h['边']).buffer(0);s=i*7%11;home=h.get('住几个人');c=_SK[0 if not home or s<6 else 1 if s<8 else 2 if s<10 else 3]
    parts=[];deco=[];sh=_K3[str(i)]
    for j,q in enumerate(sh):                                       # q: kind, centre, angle, w, d, turning right, scale, outline
        o=Polygon(q['边']).buffer(0);m=o.buffer(-.3).buffer(.1);p=o.representative_point() if m.is_empty else o.centroid
        r=max(.8,p.distance(o.exterior)*.96);parts.append((p.x,p.y,2*r,2*r,q['角'],'dome',c))
        deco.append(['p',q['边'],{'s':'海螺屋','t':'高海螺屋','c':'鸟蛤屋','l':'笠螺屋','hall':'大鸟蛤屋'}[q['种']],h['顶'] if j==0 else min(3.1,h['顶']),c,[q['种'],q['x'],q['y'],q['角'],q['w'],q['d'],int(bool(q.get('右'))),q.get('s',1),i%7]])
    b['parts']=parts;b['g']=g;b['plain']=1;b['shell']=1;b['top']=h['顶'];b['h']=1;b['deco']=deco[::-1];b.pop('court',None)
    if h.get('名字'): assert b['n']==h['名字'],(i,b['n'])
    if b.get('design'): b['design']={**{k:v for k,v in b['design'].items() if k in('店','层数','门宽','门离正中往右')},'顶高':h['顶'],'屋顶':'整栋是一只贝壳（%s），奶油白，没有另外的屋顶和墙'%h['贝壳']}
    d=Point(h['门']);e=nearest_points(g.exterior,d)[0];gap=d.distance(e)
    if gap>.25: _door.append((i,round(gap,1),'in' if g.contains(d) else 'out'))
    b['door']=(e.x,e.y);_n3[h['贝壳'][:4]]+=1
_t=next(t for t in _P3['街上的造型'] if '钟楼' in t['名字']);BL[2020]['deco'].append(['p',_t['边'],'海螺钟楼',_t['顶'],_t['颜色'],['tower']])
_t=next(t for t in _P3['街上的造型'] if '候船' in t['名字']);_b=BL[13482];_g=Polygon(_t['边']).buffer(0);_c=_g.centroid
_b['parts']=[(_c.x,_c.y,5.6,5.6,0,'dome',_t['颜色'])];_b['g']=_g;_b['n']='海螺候船厅';_b['plain']=1;_b['shell']=1;_b['top']=_t['顶'];_b['deco']=[['p',_t['边'],'海螺屋',_t['顶'],_t['颜色'],['hall6',5874.4,15784.1]]]
for q in W['pois']+W['labels']:
    for k in('n','t'):
        if q.get(k)=='扇贝候船厅': q[k]='海螺候船厅';q['x'],q['y']=_c.x,_c.y;_n3['name']+=1
        elif q.get(k) and math.dist((q['x'],q['y']),(_c.x,_c.y))<25 and '候船' in str(q[k]): q['x'],q['y']=_c.x,_c.y;q[k]='海螺候船厅';_n3['name']+=1
    if q.get('d') and '扇贝' in q['d']: q['d']='等渡轮的地方。整间是一只大海螺，口朝着船，晚上里面亮着暖光。';_n3['text']+=1
_x=len(PT);PT[:]=[p for p in PT if p[0] not in('conchlamp','sr_grocery','sr_grill','sr_button') and not(p[0]=='shells' and math.dist(p[1:3],(5875,15786.8))<1)];_n3['conch lamps and old roof pieces gone']=_x-len(PT)
_all=unary_union([Polygon(h['边']).buffer(0) for h in _P3['改房子']]+[Polygon(t['边']).buffer(0) for t in _P3['街上的造型']])
for a in list(LN):
    if a['l'].intersects(_all) and a['k'] in('fence','hedge','lowwall','oysterwall','railing','palisade') and a['l'].intersection(_all).length>.2: _n3['LINE '+a['k']]+=1;_n3['at %d %d'%a['l'].intersection(_all).centroid.coords[0]]+=1
for p in PT:
    if 5480<p[1]<6170 and 15720<p[2]<16300 and _all.buffer(.1).contains(Point(p[1],p[2])): _n3['POINT %s %.1f %.1f'%(p[0],p[1],p[2])]+=1
for i,b in enumerate(BL):
    if not b.get('shell') and b['g'].intersects(_all): _n3['HOUSE %d'%i]+=1
print('333',dict(_n3),'doors',_door)

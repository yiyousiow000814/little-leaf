# small faults from the check list: beds, swings and washing lines off hedges and walls, wide gates that open to a neighbour, a fence on the road
import math,shapely
from collections import Counter
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely import affinity as _af
_na=Counter();_FKa={'fence','hedge','lowwall','whitewall','mudwall','wall2'};_isa=box(5480,15700,6170,16300)
_fl=[l['l'] for l in LN if l['k'] in _FKa];_ft=STRtree(_fl);_fw={'hedge':.35};_lk=[l['k'] for l in LN if l['k'] in _FKa];_bg=[b['g'] for b in BL];_bga=STRtree(_bg)
_hda=[g for v in S['m'].values() for g in v]+S['w'];_hta=STRtree(_hda)
_SZ={'flowerbed':(2.9,1.7),'swing':(3.4,2.),'cloth':(3.6,1.),'cloth_w':(3.6,1.),'cloth_t':(3.6,1.),'slide':(3,1.2),'sandpit':(2.2,2.2),'tableset':(1.8,1.8),'bench':(1.7,.6)}
_AT=STRtree([a['g'] for a in AR]);_YK={'garden','court','court_d','jgarden','yard'}
def _bad(q): return any(_fl[int(k)].distance(q)<(.32 if _lk[int(k)]=='hedge' else .08) for k in _ft.query(q,'dwithin',distance=.35)) or any(_bg[int(k)].intersection(q).area>.05 for k in _bga.query(q,predicate='intersects'))
_drop=set()
for k,p in enumerate(PT):
    if p[0] not in _SZ: continue
    c=Point(p[1],p[2])
    if c.intersects(_isa): continue
    w,d=_SZ[p[0]];s=p[4] if len(p)>4 else 1;q0=_af.rotate(box(p[1]-w*s/2,p[2]-d*s/2,p[1]+w*s/2,p[2]+d*s/2),p[3],origin=(p[1],p[2]),use_radians=True)
    if not any(_fl[int(j)].intersects(q0) for j in _ft.query(q0,predicate='intersects')): continue
    ys=[AR[int(j)]['g'] for j in _AT.query(c,predicate='within') if AR[int(j)]['k'] in _YK]
    if not ys: continue
    Y=min(ys,key=lambda g:g.area);ok=None
    for t in(0,math.pi/2):
        for r in(.3,.6,.9,1.2,1.6,2,2.5):
            for a in range(12):
                x,y=p[1]+r*math.cos(a*math.pi/6),p[2]+r*math.sin(a*math.pi/6);q=_af.rotate(box(x-w*s/2,y-d*s/2,x+w*s/2,y+d*s/2),p[3]+t,origin=(x,y),use_radians=True)
                if Y.contains(q) and not _bad(q): ok=(x,y,p[3]+t);break
            if ok: break
        if ok: break
    if ok: PT[k]=(p[0],*ok,*p[4:]);_na['moved '+p[0]]+=1
    else: _drop.add(k);_na['no room '+p[0]]+=1
PT[:]=[p for k,p in enumerate(PT) if k not in _drop]
# fences on the road
_o=[]
for l in LN:
    if l['k'] in _FKa and not l['l'].intersects(_isa):
        c=[_hda[int(j)].buffer(-.15) for j in _hta.query(l['l'],predicate='intersects')];c=[g for g in c if g.intersects(l['l'])]
        if c:
            u=l['l'].difference(unary_union(c))
            if l['l'].length-u.length>.4: _na['fence off a road']+=1;_o+=[{**l,'l':v} for v in getattr(u,'geoms',[u]) if v.geom_type=='LineString' and v.length>.6];continue
    _o.append(l)
LN[:]=_o
_n0=len(PT);PT[:]=[p for p in PT if not(p[0]=='bgate' and any(_hda[int(j)].buffer(-.25).contains(Point(p[1],p[2])) for j in _hta.query(Point(p[1],p[2]),predicate='within')))];_na['small gate off a road']+=_n0-len(PT)
# the gate of four yards that opened to the neighbour: the fence is closed there, the car leaves
for x,y in((8494,7662),(8692,6397),(10142,8710),(9051,7638)):
    q=Point(x,y);c=[(q.distance(Point(p[1:3])),k) for k,p in enumerate(PT) if str(p[0])[:5]=='cgate' and abs(p[1]-x)<7 and abs(p[2]-y)<7]
    if not c: continue
    d,k=min(c);p=PT[k];h=1.75*p[4]+.1;a=p[3];e=[(p[1]-h*math.cos(a),p[2]-h*math.sin(a)),(p[1]+h*math.cos(a),p[2]+h*math.sin(a))];f=min((l for l in LN if l['k'] in _FKa),key=lambda l:l['l'].distance(Point(p[1:3])));LN.append({**f,'l':LineString(e)});PT.pop(k);_na['gate to a neighbour closed']+=1
    c=[(q.distance(Point(p[1:3])),k) for k,p in enumerate(PT) if str(p[0])[:3]=='car'];d,k=min(c)
    if d<6: print('car out',PT[k][:3],round(d,1));PT.pop(k)
    for a_ in AR:
        if a_['k'] in('dvs','dvl','dvc','dvf') and a_['g'].distance(q)<3 and a_['g'].area<60: a_['_x9']=1
AR[:]=[a for a in AR if not a.pop('_x9',None)]
print('320',dict(_na))

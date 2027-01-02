# 贝壳岛: the white salt field becomes 风铃广场 (user, 2026-12-27 23:58): grass, a spiral path of sand and shells, a wind bell pavilion, bells, swing, sand pit, long tables
import json,math,random
from shapely.geometry import Point,Polygon,LineString,box
from shapely.ops import unary_union
_F5=json.load(open('/tmp/h/bells325.geojson'))['features'];_k5=lambda k:[(f['properties'],f['geometry']['coordinates']) for f in _F5 if f['properties']['kind']==k];_q5=Point(5909.2,15916.6)
_sc=min((a for a in AR if a['k']=='saltcrust'),key=lambda a:a['g'].distance(_q5));assert _sc['g'].contains(_q5);_r=_sc['g'].bounds;_c5=box(*_r).centroid
from shapely import affinity as _af5
_bd5=_sc['g']=_af5.translate(_af5.scale(Point(0,0).buffer(1,quad_segs=40),(_r[2]-_r[0])/2,(_r[3]-_r[1])/2),_c5.x,_c5.y).difference(unary_union([g for v in S['m'].values() for g in v if g.distance(_q5)<60]+[g for g in S['w']+S['f'] if g.distance(_q5)<60]))
if _bd5.geom_type!='Polygon': _bd5=_sc['g']=max(_bd5.geoms,key=lambda g:g.area)      # it was always drawn as an ellipse
for a in AR:
    if a is not _sc and a['k']=='park' and a.get('yd') and a['g'].intersection(_bd5).area>1: a['g']=max(getattr(a['g'].difference(_bd5),'geoms',[a['g'].difference(_bd5)]),key=lambda g:g.area)
_pw5=Polygon(_k5('螺旋小路')[0][1][0],_k5('螺旋小路')[0][1][1:]).buffer(0)
for k in('a',): _sc.pop(k,None)
_sc.update(k='park',t='风铃广场',d='傍晚全村人在这里吃长桌饭。风大的时候，九支风铃一支接一支地响。',yd=1)
AR.append(dict(k='shellway',g=_pw5,pri=2.4))
_x=len(PT);PT[:]=[p for p in PT if not(p[0] in('shells','chime') and _bd5.contains(Point(p[1:3])))];print('325 shells and old bell taken',_x-len(PT))
_b5=min((b for b in BL if b['k']=='tower'),key=lambda b:b['g'].distance(_q5));_b5.update(parts=[(5909.2,15916.6,8.8,8.8,0,'thatch' if False else 'cone','#d9b866')],k='kiosk',use='风铃亭',g=_q5.buffer(4.4),plain=0,door=None,dr=None)
_ax=LineString(_k5('小路中线')[0][1]);_near=lambda x,y:_ax.interpolate(_ax.project(Point(x,y)))
for p,c in _k5('风铃柱'): PT.append(('chime',*c,0,1))
for p,c in _k5('沙坑'): PT.append(('sandpit',*c,0,1.15))
for p,c in _k5('秋千'): PT.append(('swing',*c,0,1))
for p,c in _k5('布棚'): PT.append(('feast5',*c,p['角度'],1))
for p,c in _k5('晒贝壳浅盘'): PT.append(('shelltray5',*c,-.05,1))
for i,p in enumerate(PT):
    if p[0]=='palm' and abs(p[1]-5900.3)<.2 and abs(p[2]-15925.1)<.2: PT[i]=('palm',5901.6,15921.6,*p[3:]) if False else ('__',*p[1:])
PT[:]=[p for p in PT if p[0]!='__']
_r5=random.Random(5)
for p,c in _k5('椰子树'): PT.append(('palm',*c,_r5.random()*6,.78+.2*_r5.random()))
# low flowers in loose clumps along the path, never on it
_n5=0;_all5=_pw5.buffer(.35);_kp5=[Point(p[1:3]).buffer(2) for p in PT if p[0] in('chime','sandpit','swing','shelltray5','feast5') and _q5.distance(Point(p[1:3]))<34];s=3
while s<_ax.length-6:
    q=_ax.interpolate(s);v=_ax.interpolate(s+.5);a=math.atan2(v.y-q.y,v.x-q.x)+math.pi/2*_r5.choice((-1,1))
    for _ in range(_r5.choice((1,2,2,3))):
        d=2.3+.5*_r5.random();w=_ax.interpolate(s+_r5.random()*3);c=Point(w.x+math.cos(a)*d,w.y+math.sin(a)*d)
        if _bd5.contains(c) and not _all5.contains(c) and _b5['g'].distance(c)>.8 and not any(k.contains(c) for k in _kp5): PT.append(('blooms',c.x,c.y,a,.42+.2*_r5.random()));_n5+=1
    s+=4+7*_r5.random()
W['labels'].append(dict(t='风铃广场',x=5921,y=15934,c='bay'));print('325 flowers',_n5,'path',round(_pw5.area),'in the ground',round(_pw5.intersection(_bd5).area))

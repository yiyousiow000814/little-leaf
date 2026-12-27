# big buildings of 星川 as designed (user, 2026-12-27 22:16 and 22:33): 星川百货, 末班电影院, 星川水族馆 with its round store, 星川中央站, 纸鸢展厅
import json,math,shapely
from collections import Counter
from shapely.geometry import Point,Polygon,LineString,box
from shapely.ops import unary_union,nearest_points
_n8=Counter();_D8=json.load(open('/tmp/h/big318a.json'))+json.load(open('/tmp/h/big318b.json'))
_pp8=lambda g,a=.3:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>a]
_at={178:('星川百货',(25556,10185)),177:('末班电影院',(25566,10525)),183:('星川水族馆',(24950,10150)),184:(None,(24946,10182)),13310:('星川中央站',(25741,10350)),13336:('纸鸢展厅',(25800,10647))}
_b8={k:min((b for b in BL if b.get('n')==n and (n or b['k']=='ware')),key=lambda b:math.dist(b['parts'][0][:2],p)) for k,(n,p) in _at.items()}
_P8=lambda L:Polygon([q[:2] for q in L]).buffer(0)
_foot={178:_b8[178]['g'],177:_P8(next(o for o in _D8 if o['id']==177)['wall']),183:_P8(next(o for o in _D8 if o['id']==183)['占地']),184:_P8(next(o for o in _D8 if o['id']==184)['占地']),13310:_b8[13310]['g'],13336:_b8[13336]['g']}
_old={k:b['g'] for k,b in _b8.items()}
# the things that stood on the old roofs go; what the design draws itself comes from its own layers
_rf=unary_union([g.buffer(.25) for g in _old.values()]);_kp={'elev','lift','psign','stairs','exit','dropk'}
_hall=_old[13310]
_o=[]
for p in PT:
    if _rf.contains(Point(p[1],p[2])) and not(p[0] in _kp): _n8['thing of an old roof']+=1;continue
    _o.append(p)
PT[:]=_o
# the seven platform roofs are part of the station now
_cn=[(25754.4,10293.3),(25766.2,10293.3),(25783.2,10293.3),(25754.4,10421.4),(25766.2,10421.4),(25783.2,10421.4),(25729.4,10350)]
_x=len(BL);BL[:]=[b for b in BL if not(b['k']=='canopy' and any(math.dist(b['parts'][0][:2],c)<1 for c in _cn))];_n8['platform roofs into the station']=_x-len(BL)
_vlt=box(25750.6,10256,25796.4,10444);PT[:]=[p for p in PT if not(p[0] in('lamp','bench','lamp2') and _vlt.contains(Point(p[1],p[2])))]
def _door(b,x,y,g):
    q=g.exterior.interpolate(g.exterior.project(Point(x,y)));c=g.centroid;e=g.exterior;s=e.project(q);u,v=e.interpolate((s-.3)%e.length),e.interpolate((s+.3)%e.length);a=math.atan2(v.y-u.y,v.x-u.x)+math.pi/2
    if g.contains(Point(q.x+math.cos(a)*.5,q.y+math.sin(a)*.5)): a+=math.pi
    b['door']=(q.x,q.y);b['dr']=(math.atan2(math.sin(a),math.cos(a)),(b.get('dr') or (0,4))[1])
W['big']=[]
for o in _D8:
    k=o['id'];b=_b8[k];f=_foot[k]
    if k in(177,183):
        x0,y0,x1,y1=f.bounds;b['parts']=[((x0+x1)/2,(y0+y1)/2,y1-y0,x1-x0,math.pi/2,'flat',b['parts'][0][6])];b['g']=box(x0,y0,x1,y1)
    if isinstance(o['层数'],int): b['h']=o['层数']
    b['plain']=1;b['design']=dict(店=o['name'] or '水族馆的圆仓',高=o['高'],层数=o['层数'],资料='大型建筑.json')
    if o.get('door'): _door(b,*o['door'][:2],f if k in(177,183) else b['g'])
    b['big']=[{**{q:v for q,v in l.items()},**({'poly':[[round(c[0],2),round(c[1],2)] for c in l['poly']]} if 'poly' in l else {})} for l in o['layers']];_n8['drawn as designed']+=1
_b8[13310]['h']=16
# ground the smaller buildings leave, and paths to the doors as they are now
_BL8=unary_union([b['g'] for b in BL if b['g'].distance(Point(24950,10150))<60]);_hrd=lambda q,r:unary_union([a['g'] for a in AR if a['k'] in('walk','plaza','pkwalk','quay','slab') and a['g'].distance(q)<r]+[g for g in S['w']+S['f'] if g.distance(q)<r])
_paths=[]
def _way(x,y,to=None,w=2.4,skip=None):
    q=Point(x,y);h=_hrd(q,30)
    if skip is not None: h=h.difference(skip)
    n=Point(to) if to else nearest_points(q,h)[1];d=max(q.distance(n),.01);l=LineString([(x-(n.x-x)/d*.6,y-(n.y-y)/d*.6),(n.x+(n.x-x)/d*.4,n.y+(n.y-y)/d*.4)]);_paths.append((l,w));return n
for x0,y0,x1,y1 in((25555,10136,25560,10149.5),(25530,10512,25556,10538)):
    r=box(x0,y0,x1,y1);AR[:]=[a for a in AR if not(a['k']=='pkwalk' and a['g'].intersection(r).area>.6*a['g'].area) or _n8.update(['path to no door']) ]
_sq=_old[183].difference(_foot[183].buffer(-.05));_no=next((a for a in AR if a['k']=='court' and a['g'].distance(Point(24930,10147))<3),None)
AR.append(dict(k='plaza',g=max(_pp8(unary_union([_foot[183].buffer(4.5),_old[183].intersection(box(24920,10110,24975,10134))]).difference(unary_union([g for v in S['m'].values() for g in v if g.distance(Point(24950,10140))<60]+[g for g in S['w']+S['f'] if g.distance(Point(24950,10140))<60]))),key=lambda g:g.area),pri=1.9))
for u in _pp8(_old[177].difference(_foot[177])): AR.append(dict(k='plaza',g=u.buffer(.05),pri=2.05))
d=_b8[13336]['door'];_yd=box(25786,10656.4,25814,10661.6)
PT[:]=[p for p in PT if not(p[0]=='gdoor' and Point(p[1],p[2]).distance(_old[13336])<1)]
for x,y,to in((25800,10656.4,(25800,10665.4)),(25732,10380.1,(25726.5,10380.1))): _way(x,y,to)
for l,w in _paths: AR.append(dict(k='pkwalk',g=l.buffer(w/2,cap_style=2),pri=2.3))
_pool=_P8(next(o for o in _D8 if o['id']==177)['水池']).buffer(.6);PT[:]=[p for p in PT if not _pool.contains(Point(p[1],p[2])) and not(p[0][:3]=='car' and abs(p[1]-25800)<2.2 and 10656<p[2]<10664) and not(p[0]=='billboard' and _pool.distance(Point(p[1],p[2]))<4)]
AR.append(dict(k='plaza',g=_old[178].buffer(.1),pri=2.05))
print('318',dict(_n8),{k:(round(b['door'][0],1),round(b['door'][1],1),round(b['dr'][0],2)) for k,b in _b8.items() if b.get('door')})

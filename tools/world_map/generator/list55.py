# list55.py: a zebra that ends on the slant of a bus bay or on a corner: the kerb is straight as wide as the zebra, the slant begins beside it, the tactile strip lies square
import numpy as np
def _straight55(q):
    ts=[i for i,p in enumerate(PT) if p[0]=='tactile' and math.dist(p[1:3],q)<3];z=[p for p in PT if p[0][:3]=='zeb' and p[0][3:].isdigit() and math.dist(p[1:3],q)<14]
    if not ts or not z: print('nothing at',q);return
    i=min(ts,key=lambda j:math.dist(PT[j][1:3],q));t=PT[i];z=min(z,key=lambda p:math.dist(p[1:3],t[1:3]));a=z[3];d=(math.cos(a),math.sin(a))
    if d[0]*(t[1]-z[1])+d[1]*(t[2]-z[2])<0: d=(-d[0],-d[1])
    u=(-d[1],d[0]);b=Point(q).buffer(30).bounds;O=unary_union([_clip49(g,*b).buffer(.03) for v in S['m'].values() for g in v if g.distance(Point(q))<20]);D=[]
    for e in np.linspace(-2.1,2.1,15):
        l=LineString([(z[1]+u[0]*e,z[2]+u[1]*e),(z[1]+u[0]*e+d[0]*16,z[2]+u[1]*e+d[1]*16)]);h=l.intersection(O);h=[k for k in getattr(h,'geoms',[h]) if k.geom_type=='LineString' and k.distance(Point(l.coords[0]))<.3];D.append(h[0].length if h else 0)
    d0=min(D)
    if d0<1 or max(D)-d0>2.6 or max(D)-d0<.4: print('left',q,round(d0,1),round(max(D),1));return
    P=lambda e,v:(z[1]+u[0]*e+d[0]*v,z[2]+u[1]*e+d[1]*v);Z=Polygon([P(-2.3,d0),P(2.3,d0),P(3.3,max(D)+1.2),P(-3.3,max(D)+1.2)]);r=_resurf49(Polygon(),Z,1)
    n=P(0,d0+.55);j=next(k for k,p in enumerate(PT) if p is t or p==t);PT[j]=(t[0],round(n[0],2),round(n[1],2),round(math.atan2(d[1],d[0])+math.pi/2,4),t[4]);print('kerb straight at',q,round(max(D)-d0,2),r)
for _q in((24230.6,7114.37),(24230.6,7125.77),(24587.6,7125.86),(24587.6,7114.57),(16660.4,11044.7),(16673.8,11038.1),(11569,2828.2),(11575.4,2835.5),(9885.35,976.8),(21806.6,14265.3),(21796.4,14270.3)): _straight55(_q)
# the last three river mouths: a pool that reached out into the sea, two notches in the bank
from shapely.geometry import box as _box55
_m,_e=(10188.3,11420.6),(10172.1,11431.4);_h=math.dist(_m,_e);_t=((_e[0]-_m[0])/_h,(_e[1]-_m[1])/_h);_K=Polygon([(_m[0]+_t[0]*u-_t[1]*v,_m[1]+_t[1]*u+_t[0]*v) for u,v in((3,-40),(60,-40),(60,40),(3,40))])
for a in AR:
    if a['k']=='water' and a['g'].intersects(_K) and a['g'].distance(Point(10172,11420))<12: a['g']=max(_pg(a['g'].difference(_K),.1) or [a['g']],key=lambda g:g.area);print('pool cut at the mouth',round(a['g'].area))
_k=Point(5377,703).buffer(12)
for a in AR:
    if a['k']=='water' and a.get('brook') is not None and a['g'].intersects(_k): _b=a['g'].intersection(_k.buffer(30));a['g']=max(_pg(a['g'].union(_b.buffer(4).buffer(-4).intersection(_k).buffer(.02)),1),key=lambda g:g.area);print('bank smoothed',round(a['g'].area))
# 255: the moonlight path runs straight past the book tree, the stone in its way is gone
for r in W['roads']:
    if r.get('n')=='月光小径' and r['l'].distance(Point(3049,3833.2))<1:
        r['l']=LineString([c for c in r['l'].coords if not(3043<c[0]<3056 and c[1]<3837.2)]);print('path straight')
PT[:]=[p for p in PT if not(math.dist(p[1:3],(3049.4,3836.5))<3.6 and p[0] in('rock','rocks','stone','log','fern','mushroom','bush'))]
# 1378: a band of setts lay beside the zebra; 1374: the car park opens to the track along its whole mouth
_n=len(S['bo']);S['bo'][:]=[g for g in S['bo'] if g.distance(Point(24232.5,13285.4))>1.5];print('bands beside a zebra',_n-len(S['bo']))
AR.append(dict(k='asphalt',g=Polygon([(21712,6757.5),(21721.2,6757.5),(21721.2,6760.6),(21716,6762)])))
_K=Point(3050,3836).buffer(13);_l=next(r['l'] for r in W['roads'] if r.get('n')=='月光小径' and r['l'].distance(Point(3050,3836))<3);_o=[g for g in S['f'] if g.intersects(_K)];S['f'][:]=[g for g in S['f'] if not g.intersects(_K)]+_pg(unary_union([g.difference(_K) for g in _o]+[_l.buffer(1.5).intersection(_K.buffer(.05))]).buffer(.03),1);print('path drawn straight',len(_o))
AR[:]=[a for a in AR if not(a['k']=='water' and a['g'].area<130 and a['g'].distance(Point(10168,11428.5))<2)]

for _l in LN:                                  # the canal ends at the shore, the fresh water fades from there
    if _l['k']=='canal' and _l['l'].distance(Point(10173.2,11429.7))<2: _l['l']=LineString([z for z in _l['l'].coords if z[0]>10199]);print('canal cut at the shore',_l['l'].bounds)

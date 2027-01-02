# small goods quays: none lies over a road any more; lorries stand on paving, logs on the deck, no pebbles or reeds on the stone
import math
from shapely.geometry import Point,Polygon,LineString,box
from shapely.ops import unary_union,linemerge
from shapely.strtree import STRtree
_dk=[a for a in AR if a.get('dk')];_car=[r for r in RD if not r.get('gone') and r['c'] in('lane','street','main','rural')]
for a in _dk:
    for r in _car:
        if r['l'].length<22 or not r['l'].intersects(a['g']): continue
        x=r['l'].intersection(a['g'])
        if x.length<3 or any(b.distance(x)<4 for b in list(r.get('br') or [])): continue
        s=r['l'].project(x.centroid)
        if s<9 or s>r['l'].length-9: continue                       # only where the road runs on at both sides
        z=r['l'].buffer(r['w']/2+(2.1 if any(w.distance(x)<4 for w in S['w']) else .3),cap_style=2);g=a['g'].difference(z);g=max(getattr(g,'geoms',[g]),key=lambda q:q.area)
        print('quay off the road',a.get('t'),r['n'],round(a['g'].area-g.area),round(x.length));a['g']=g
_piers=unary_union([a['g'] for a in _dk])
def mv(near,to=None,rot=None):
    P=Point(near);i=min((i for i,p in enumerate(PT) if p[0] in('van','lorry')),key=lambda i:Point(PT[i][1:3]).distance(P));assert Point(PT[i][1:3]).distance(P)<3,PT[i]
    if to is None: PT.pop(i)
    else: PT[i]=(PT[i][0],*to,rot,*PT[i][4:])
mv((9962.1,754.7),(9957.6,759.0),-.56);mv((3329.9,10379.3),(3340.4,10365.2),-3.0);mv((8506.4,15610.2))
# the last metres to a quay that had no paving
_n=0
for r in _car:
    if r['w']!=5.2 or r['l'].length>16 or r['l'].distance(_piers)>3: continue
    g=r['l'].buffer(2.6,cap_style=2).union(Point(r['l'].coords[0]).buffer(1)).union(Point(r['l'].coords[-1]).buffer(2.4)).difference(_piers);have=unary_union([q for m in S['m'] for q in S['m'][m] if q.distance(g)<3]+[q for q in S['f'] if q.distance(g)<3])
    if g.difference(have).area<6 or have.is_empty: continue
    m,i=min(((m,i) for m in S['m'] for i in range(len(S['m'][m]))),key=lambda t:S['m'][t[0]][t[1]].distance(r['l']))
    if S['m'][m][i].distance(r['l'])>4: print('no lane',r['l'].centroid);continue
    q=unary_union([S['m'][m][i],g]);c=q.intersection(r['l'].buffer(14)).buffer(3).buffer(-3).difference(_piers).difference(unary_union([b['g'].buffer(.3) for b in BL if b['g'].distance(r['l'])<16]+[w for w in S['w'] if w.distance(r['l'])<16]));q=unary_union([q,c]).difference(_piers).buffer(.02);q=max(getattr(q,'geoms',[q]),key=lambda u:u.area);z=r['l'].buffer(7);S['m'][m][i]=q
    o=[]
    for l in S['ed']:
        if l.intersects(z): l=l.difference(z)
        o+=[v for v in getattr(l,'geoms',[l]) if v.length>.4]
    S['ed'][:]=o;e=q.boundary.intersection(z).difference(_piers.buffer(.2));e=linemerge(e) if e.geom_type=='MultiLineString' else e;S['ed']+=[v for v in getattr(e,'geoms',[e]) if v.geom_type=='LineString' and v.length>.4];_n+=1;print('paved to the quay',[round(v) for v in r['l'].centroid.coords[0]],round(g.area))
# things
_pd=_piers.buffer(.6);_hard=unary_union([a['g'] for a in AR if a['k'] in('quay','pier','platform')]);_HT=STRtree([a['g'] for a in AR if a['k'] in('quay','pier','platform')]);n=len(PT);_wp={'reed','cattail','lily','lilies','rush','tuft','reeds'}
PT[:]=[p for p in PT if not(p[0]=='pebbles' and _piers.distance(Point(p[1:3]))<2.6) and not(p[0] in _wp and len(_HT.query(Point(p[1:3]),predicate='within')))];print('plants and pebbles off',n-len(PT));k=0
o=[]
for p in PT:
    if p[0]=='logs' and _piers.contains(Point(p[1:3])):
        d=Point(p[1:3]).distance(_piers.boundary)
        if d<2.2: k+=1;continue
        p=(*p[:4],.62,*p[5:]);k+=1
    o.append(p)
PT[:]=o;print('logs',k)

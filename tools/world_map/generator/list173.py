# from the check of the last version: crossing at 盐田站, places without a way, lone places in the wild, cars on bare grass, drives under houses, leftovers
import json,math,collections
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
_pp=lambda g,m=.05:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>m]
if not any(p[0]=='xing' and math.dist(p[1:3],(8939.45,9987.25))<6 for p in PT): PT+= [('xing',8939.453260026692,9987.254309378563,.9925821590218312,.95),('barrier',8939.453260026692,9987.254309378563,.9925821590218312,.9)]
isd=lambda a:a['k'][:2]=='dv'
BG=[b['g'] for b in BL if b['g'].area>16];BT=STRtree(BG)
D=[a for a in AR if isd(a)];grp=unary_union([a['g'].buffer(.35) for a in D]);out=[];why=collections.Counter()
NAMED=[Point(q) for q in((9098,10669),(25417.5,10757),(25417.5,10764),(26033,9469),(26482,12593))]
Mr=STRtree([r['l'] for r in RD if not r.get('gone') and r['c'] in('hw','main','rural','ramp')])
for g in _pp(grp,.5):
    d=BG[int(BT.query_nearest(g)[0])].distance(g)
    if any(g.distance(q)<1.6 for q in NAMED): out.append(g);why['named']+=1
    elif d>24 and g.area<75: out.append(g);why['alone']+=1
T=STRtree(out);ids={id(a) for a in D if len(T.query(a['g'],predicate='intersects')) and any(out[int(i)].intersection(a['g']).area>.5*a['g'].area for i in T.query(a['g']))}
AR[:]=[a for a in AR if id(a) not in ids];gone=[[round(g.centroid.x,1),round(g.centroid.y,1)] for g in out]
CARK={'car','car2','kei','van','car_w','car_g','car_r','car_y','car_v','cport_w','cport_g','cport_v'}
PT[:]=[p for p in PT if not(p[0] in CARK|{'dropk'} and len(T.query(Point(p[1:3]),predicate='dwithin',distance=1.2)))]
# drives end at the wall
n=0
for a in AR:
    if not isd(a): continue
    h=[BG[int(i)] for i in BT.query(a['g'],predicate='intersects')]
    if not h: continue
    u=a['g'].difference(unary_union(h).buffer(.05))
    if a['g'].area-u.area>.4:
        q=_pp(u,.3)
        if q: a['g']=max(q,key=lambda z:z.area);n+=1
# cars standing on nothing
NAT={'garden','lawn','green','urban','grass_p','meadow','park','pkisle','jgarden','glade','field','farm','orchard','herb','swale','moss','bed','sand','beach','dune','wood','forest','rice','water','tilled','snow','pasture','heath'}
HS=[a['g'] for a in AR if a['k'] not in NAT]+S['w']+S['f']+[g for v in S['m'].values() for g in v]+[r['l'].buffer(r['w']/2) for r in RD if not r.get('gone')]+BG;HT=STRtree(HS);z=[]
for p in PT:
    if p[0] in CARK and not len(HT.query(Point(p[1:3]),predicate='dwithin',distance=.6)): z.append(p)
zi={id(p) for p in z};PT[:]=[p for p in PT if id(p) not in zi]
wk=[a for a in AR if a['k']=='walk' and a['g'].distance(Point(5168,1316))<1 and a['g'].area<100];wi={id(a) for a in wk};AR[:]=[a for a in AR if id(a) not in wi]
q=Point(8351,5619).buffer(4)
print('out',len(out),dict(why),'drives cut at a wall',n,'cars on grass',len(z),[(p[0],round(p[1]),round(p[2])) for p in z][:60],'walk',len(wk))
json.dump(gone,open('/tmp/bt/gone173.json','w'))

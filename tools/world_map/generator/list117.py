# main streets by schools, hospitals, stations and markets: the crossing gets an island as well
import math
from collections import Counter
from shapely.geometry import Point,LineString,box
from shapely.affinity import rotate
from shapely.ops import unary_union,linemerge
from shapely.strtree import STRtree
_ls7=lambda g:[u for u in getattr(linemerge(g) if g.geom_type=='MultiLineString' else g,'geoms',[linemerge(g) if g.geom_type=='MultiLineString' else g]) if u.geom_type=='LineString' and u.length>.3]
R7=[r for r in RD if not r.get('gone') and r['l'].length>5 and r['c'] in('hw','main','rural','street','lane','alley','ramp')];A7=[LineString([c[:2] for c in r['l'].coords]) for r in R7];T7=STRtree(A7)
KEY=('小学','中学','学校','学院','医院','卫生所','诊所','站','市场','市集','图书馆','超市','公园','商场','总站');P7=STRtree([Point(p['x'],p['y']) for p in W['pois'] if any(k in (p.get('n') or '') for k in KEY)]);TR7=STRtree([l['l'] for l in LN if l['k'] in('tram','tram1')]);RL7=STRtree([r['l'] for r in W['rails'] if not r.get('gone')])
BY=STRtree([Point(p[1:3]) for p in PT if p[0] in('bayb','bayg','bayh','car','van','bus','lorry','gtruck','busbox','compact')]);C7=Counter();new=[];kill=set();cut=[]
for p in PT:
    if p[0][:3]!='zeb': continue
    L=int(p[0][3:])*p[4]
    if not 8.4<=L<10.6: continue
    X=Point(p[1:3]);j=int(T7.query_nearest(X)[0]);r,l=R7[j],A7[j]
    if r['c'] not in('main','hw') or r['w']<8.9: continue
    if not len(P7.query(X,predicate='dwithin',distance=130)): C7['no school or station near']+=1;continue
    s=l.project(X)
    if X.distance(l)>1 or s<9 or s>l.length-9: C7['at the end of the street']+=1;continue
    if len(TR7.query(X,predicate='dwithin',distance=7)) or len(RL7.query(X,predicate='dwithin',distance=10)): C7['tram']+=1;continue
    a,b=l.interpolate(s-1.5),l.interpolate(s+1.5);t=math.atan2(b.y-a.y,b.x-a.x);isl=rotate(box(X.x-3.6,X.y-1,X.x+3.6,X.y+1),t,origin=(X.x,X.y),use_radians=True)
    if len(BY.query(isl.buffer(2.6),predicate='intersects')): C7['bays beside it']+=1;continue
    if any(R7[int(k)] is not r and A7[int(k)].distance(isl)<R7[int(k)]['w']/2 for k in T7.query(isl.buffer(6),predicate='intersects')): C7['junction']+=1;continue
    a0,b0=l.interpolate(max(0,s-6)),l.interpolate(min(l.length,s+6))
    if abs(math.sin(math.atan2(X.y-a0.y,X.x-a0.x)-math.atan2(b0.y-X.y,b0.x-X.x)))>.12: C7['bend']+=1;continue
    h=(L-2)/2;m=max(3,round(h));m=max(4,m);n=(-math.sin(t),math.cos(t));kill.add(id(p))
    for k in(1,-1): new.append((f'zeb{m}',X.x+n[0]*k*(L/2-h/2),X.y+n[1]*k*(L/2-h/2),p[3],h/m))
    new.append(('refuge',X.x,X.y,t,1.0));cut.append(isl.buffer(1.4));C7['islands']+=1
PT[:]=[p for p in PT if id(p) not in kill]+new
if cut:
    ct=STRtree(cut);S['mk'][:]=[(t,u) for t,l in S['mk'] for u in (_ls7(l.difference(unary_union([cut[int(i)] for i in ct.query(l,predicate='intersects')]))) if t in('h','m') and len(ct.query(l,predicate='intersects')) else [l])]
print(dict(C7))

# the crossing at the lookout over the canyon leads from the car park to the path on the other side; small mends
import math,numpy as np
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union,linemerge,nearest_points
from shapely.strtree import STRtree
_pg8=lambda g,a=1:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>a]
r=next(r for r in RD if r['n']=='云端公路' and r['l'].distance(Point(15002,6564))<9);l=LineString([c[:2] for c in r['l'].coords]);s=l.project(Point(15002,6564));w=r['w']/2
def of8(s,o): a,b,p=l.interpolate(s-1),l.interpolate(s+1),l.interpolate(s);d=math.dist((a.x,a.y),(b.x,b.y));u=((b.x-a.x)/d,(b.y-a.y)/d);return (p.x-u[1]*o,p.y+u[0]*o)
M8=unary_union([g for v in S['m'].values() for g in v if g.distance(Point(15002,6575))<60]);pk=min((a['g'] for a in AR if a.get('g') is not None and 400<a['g'].area<3000 and a['g'].distance(Point(14983,6582))<4),key=lambda g:g.area);print('goal',round(pk.area));tr=next(q['l'] for q in RD if q['c']=='trail' and q['l'].distance(Point(15020,6604))<2);te=min((Point(tr.coords[0][:2]),Point(tr.coords[-1][:2])),key=lambda p:p.distance(Point(15020,6604)))
sg=1 if Point(of8(s,8)).distance(pk)<Point(of8(s,-8)).distance(pk) else -1;dn=1 if Point(of8(s+20,0)).distance(te)<Point(of8(s,0)).distance(te) else -1;print('car park',round(pk.distance(Point(of8(s,8*sg))),1),'side',sg,'path',round(te.distance(Point(of8(s,-8*sg)))))
def strip(side,goal):
    q=[of8(s-dn*2.6,side*(w+1.2)),of8(s,side*(w+1.2))];x=s
    while True:
        x+=dn*2
        p=Point(of8(x,side*(w+1.2)))
        if (p.distance(goal)<2.4) or abs(x-s)>70: break
        n=Point(of8(x+dn*2,side*(w+1.2)))
        if n.distance(goal)>p.distance(goal): break
        q.append((p.x,p.y))
    e=nearest_points(Point(q[-1]),goal)[1];q.append((e.x,e.y));g=LineString(q).buffer(1.4,cap_style=1,join_style=1).difference(M8);return max(_pg8(g),key=lambda u:u.area)
wa8=next(a for a in AR if a['k']=='walk' and not a.get('t'));N8=[]
for side,goal in((sg,pk),(-sg,te)):
    g=strip(side,goal)
    if goal is pk: g=max(_pg8(g.difference(pk.buffer(.02))),key=lambda u:u.area)
    S['w'].append(g);AR.append({**{k:v for k,v in wa8.items() if k!='g'},'g':g});m=LineString(g.exterior.coords).intersection(M8.buffer(.3));m=linemerge(m) if m.geom_type=='MultiLineString' else m;S['ed'].extend([u for u in getattr(m,'geoms',[m]) if u.geom_type=='LineString' and u.length>.5]);N8.append(g);print('strip',round(g.area),[round(v) for v in g.bounds])
u8=unary_union(N8);PT[:]=[p for p in PT if not(p[0] in('redrock','rock','rocks','acacia','bush','shrub','tuft','oak') and u8.distance(Point(p[1:3]))<1.2)]
t=math.atan2(of8(s+1,0)[1]-of8(s-1,0)[1],of8(s+1,0)[0]-of8(s-1,0)[0])
PT[:]=[p for p in PT if not(p[0]=='tactile' and math.dist(p[1:3],(15002,6564))<11)]+[('tactile',*of8(s,k*(w+.75)),t,1) for k in(1,-1)]
_pw8=[a['g'] for a in AR if a['k']=='pkwalk' and a.get('g') is not None];_pt8=STRtree(_pw8);n=len(PT);PT[:]=[p for p in PT if not(p[0]=='banana' and len(_pt8.query(Point(p[1:3]),predicate='dwithin',distance=1.7)))];print('bananas over paths',n-len(PT))

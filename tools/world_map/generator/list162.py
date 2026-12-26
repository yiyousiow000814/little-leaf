# the pavement round the new rings gets a clean edge; walks inside car parks go straight
import json,math,shapely
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
def ps(g,t='Polygon'): return [q for q in getattr(g,'geoms',[g]) if q.geom_type==t and not q.is_empty]
_C=[x[2] for x in LOG if x[1]=='ring'] if 'LOG' in globals() else json.load(open('/tmp/x/rings.json'));json.dump([list(map(float,c)) for c in _C],open('/tmp/x/rings.json','w'));n_=0
for C in _C:
    z=Point(C).buffer(27);h=unary_union([g for m in S['m'] for g in S['m'][m] if g.distance(z)<3]);L=[g for g in S['w'] if g.intersects(z)]
    if not L: continue
    u=unary_union([g.buffer(.12) for g in L]);inn=u.intersection(z);s=inn.buffer(.7).buffer(-1.45).buffer(.75,quad_segs=8);new=unary_union([u.difference(z.buffer(-.5)),s.intersection(z.buffer(-.4)).buffer(.1),inn.difference(z.buffer(-2.5))]).buffer(.05).difference(h).buffer(-.02)
    ids={id(g) for g in L};S['w'][:]=[g for g in S['w'] if id(g) not in ids]+[p for p in ps(new) if p.area>4];n_+=1
    for a in AR:
        if a['k'] in('deck','court','court_d','gravelc','sandlot','snowlot','yard') and a['g'].distance(Point(C))<14 and 200<a['g'].area<2500:
            g=a['g'].buffer(.8).buffer(-1.6).buffer(.8);g=max(ps(g),key=lambda q:q.area)
            if g.area>.93*a['g'].area: a['g']=g
print('pavement edges made clean',n_)
# walks in car parks that go round a corner for nothing
PKA=[a for a in AR if a['k'] in('parking','asphalt','pkisle','sandp','gravelc')];PG=STRtree([a['g'] for a in PKA]);BY=STRtree([Point(p[1:3]) for p in PT if p[0] in('bay','baya','bayg','bayh','bayb','cbay')]);BG=STRtree([b['g'] for b in BL]);k_=[]
for a in AR:
    if a['k']!='pkwalk' or not 12<a['g'].area<110: continue
    g=a['g'];c=g.centroid
    if sum(PG.geometries[int(i)].intersection(g).area for i in PG.query(g,predicate='intersects'))<.6*g.area: continue
    q=g.convex_hull.area/g.area
    if q<1.28: continue
    r=list(g.exterior.simplify(.8).coords);A,B=max(((p,s) for p in r for s in r),key=lambda t:math.dist(*t));L=LineString([A,B]);w=2.4;n=L.buffer(w/2,cap_style=2).buffer(.3)
    if len(BY.query(L,predicate='dwithin',distance=3.4)) or len(BG.query(n,predicate='intersects')): k_.append(('?',round(c.x),round(c.y)));continue
    a['g']=n;k_.append((round(c.x),round(c.y)));PT[:]=[p for p in PT if not(abs(p[1]-c.x)<20 and abs(p[2]-c.y)<20 and n.buffer(.8).contains(Point(p[1:3])))]
print('car park walks',len(k_),k_[:40]);json.dump([[*(x[-2:]),9] for x in k_],open('/tmp/x/z162.json','w'))

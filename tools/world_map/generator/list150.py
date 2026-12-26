# a knot of paths before the deck in 西湾村, a stub without a goal in 椰影岛
import shapely
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union
def ps(g,t='Polygon'): return [p for p in getattr(g,'geoms',[g]) if p.geom_type==t]
z=Point(3447,10371).buffer(12);k=[g for g in S['f'] if g.intersects(z)]
u=unary_union(k);n=u.union(u.buffer(1.6).buffer(-1.6).intersection(z)).difference(unary_union([a['g'] for a in AR if a['k']=='deck' and a['g'].distance(z)<1]+[b['g'] for b in BL if b['g'].distance(z)<1]))
ids={id(g) for g in k};S['f'][:]=[g for g in S['f'] if id(g) not in ids]+[Polygon(p.exterior,[r for r in p.interiors if Polygon(r).area>6]) for p in ps(n)]
r=RD[120];b=r['l'].buffer(2.2);S['f'][:]=[p for g in S['f'] for p in (ps(g.difference(b)) if g.intersects(b) else [g]) if p.area>.5];r['l']=LineString([(1,1),(2,1)]);r['gone']=1
print('done150')
z=Point(8304.5,5615.5).buffer(3)
S['w'][:]=[p for g in S['w'] for p in (ps(g.difference(g.difference(g.buffer(-.9).buffer(.9)).intersection(z).buffer(.01))) if g.intersects(z) else [g]) if p.area>.2]
for k in('ed','bo'): S[k][:]=[p for g in S[k] for p in (ps(g.difference(Point(8303.6,5615).buffer(1.6)),'LineString') if g.distance(Point(8304,5615))<1.2 else [g]) if p.length>.2]
c=box(26346,9253,26355,9262.3);S['f'][:]=[p for g in S['f'] for p in (ps(g.difference(c)) if g.intersects(c) and g.distance(Point(26352,9257))<2 else [g]) if p.area>.5]      # hook beside the gate of a shrine in 鹿鸣原

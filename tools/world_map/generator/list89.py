# the promenade by 西湾公路 closes up to the road on the bridge
from shapely.geometry import box as _bx89
r=min((r for r in RD if r['n']=='西湾公路'),key=lambda r:r['l'].distance(Point(5870,10926)));w=min((a for a in AR if a['k']=='walk'),key=lambda a:a['g'].distance(Point(5870,10921)))
z=_bx89(5856,10910,5884,10932);l=r['l'].intersection(z.buffer(8));p=l.buffer(r['w']/2+2.5).difference(l.buffer(r['w']/2-.5)).intersection(z)
p=[q for q in getattr(p,'geoms',[p]) if q.distance(w['g'])<1 and q.centroid.y<r['l'].interpolate(r['l'].project(q.centroid)).y];p=unary_union(p);print('strip',round(p.area))
q=p.difference(unary_union([g for g in S['w'] if g.distance(p)<1]).buffer(-.05))
for g in getattr(q,'geoms',[q]):
    if g.area>1.5: S['w'].append(g);print('piece',round(g.area))
for a in AR:
    if a['k']=='water' and a['g'].intersects(p):
        g=a['g'].buffer(0).difference(p.buffer(.05));a['g']=max(getattr(g,'geoms',[g]),key=lambda q:q.area)

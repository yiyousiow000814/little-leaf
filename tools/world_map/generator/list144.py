# scraps of pavement that stand alone at a junction in the country and lead nowhere go
from shapely.geometry import Point
from shapely.ops import unary_union
RDS=[h for m in S['m'] for h in S['m'][m]];n=0
for x,y in((24245,13251),(4267,11467),(18556,7575),(12021,5086),(8355,5596),(10097,8479),(23253,14352),(5199,1261),(9980,5754),(9563,6938),(9143,8749),(9334,9850)):
    P=Point(x,y);i=min(range(len(S['w'])),key=lambda i:S['w'][i].distance(P));g=S['w'][i]
    if g.distance(P)>.5 or g.area>32: print('not found',x,y,round(g.area));continue
    S['w'].pop(i);z=g.buffer(.12);n+=1
    for a in list(AR):
        if a['k']=='walk' and a['g'].intersects(z):
            d=a['g'].difference(z).buffer(-.08).buffer(.08);v=[p for p in getattr(d,'geoms',[d]) if p.geom_type=='Polygon' and p.area>1];j=next(k for k,b in enumerate(AR) if b is a);AR[j:j+1]=[dict(a,g=p) for p in v]
    for k in('bo','mo'): S[k][:]=[v for h in S[k] for v in getattr(h.difference(z),'geoms',[h.difference(z)] ) if v.geom_type=='LineString' and v.length>.3] if any(h.intersects(z) for h in S[k]) else S[k]
    e=unary_union([h for h in RDS if h.distance(g)<.3]).boundary.intersection(g.buffer(.3));S['ed']+=[v for v in getattr(e,'geoms',[e]) if v.geom_type=='LineString' and v.length>.8]
print('scraps off',n)
# where such a scrap filled a bulb of land in the mouth, the corner becomes one clean curve
from shapely.geometry import Polygon
for x,y,R in((9334,9850,16),(9980,5754,12),(9563,6938,18)):
    P=Point(x,y);w=P.buffer(R+8);rd=unary_union([h for h in RDS if h.intersects(w)]);land=w.difference(rd);op=land.buffer(-4.5).buffer(4.5);bad=land.difference(op.buffer(.02)).intersection(P.buffer(R));bad=bad.difference(unary_union([h for h in S['w']+S['f'] if h.intersects(w)]));bad=bad.buffer(-.02).buffer(.02)
    v=[p for p in getattr(bad,'geoms',[bad]) if p.geom_type=='Polygon' and p.distance(P)<13 and p.area>.05]
    if not v: print('clean',x,y);continue
    z=unary_union(v).buffer(.03);best=max(((m,i) for m in S['m'] for i,h in enumerate(S['m'][m]) if h.distance(P)<9),key=lambda q:S['m'][q[0]][q[1]].buffer(.1).intersection(z.buffer(.3)).area);m,i=best;g=S['m'][m][i].union(z).buffer(.04).buffer(-.04);S['m'][m][i]=max(getattr(g,'geoms',[g]),key=lambda q:q.area)
    for k in('ed','bo','mo'): S[k][:]=[u for h in S[k] for u in (getattr(h.difference(z.buffer(.15)),'geoms',[h.difference(z.buffer(.15))]) if h.intersects(z.buffer(.15)) else [h]) if u.geom_type=='LineString' and u.length>.3]
    e=S['m'][m][i].boundary.intersection(z.buffer(.6));S['ed']+=[u for u in getattr(e,'geoms',[e]) if u.geom_type=='LineString' and u.length>.6];print('corner filled',x,y,round(z.area,1))

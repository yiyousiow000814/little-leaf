# scraps of the old pavement beside the new rings go; the two brooks that still jump
import json,numpy as np
from shapely.geometry import Point,LineString
from shapely.ops import unary_union
from shapely.strtree import STRtree
_C=json.load(open('/tmp/x/rings.json'));_g=[]
for C in _C:
    z=Point(C).buffer(30);o=unary_union([g for g in S['w']+S['f']+[g for m in S['m'] for g in S['m'][m]] if g.distance(z)<1])
    for a in list(AR):
        if a['k']=='walk' and a['g'].area<70 and a['g'].intersects(z):
            t=a['g'].buffer(.5).intersection(o).area/a['g'].buffer(.5).area
            _g.append((round(a['g'].centroid.x),round(a['g'].centroid.y),round(a['g'].area),round(t,2)))
            if t<.75: AR.remove(a)
    for l in LN:
        if l['k']=='swale' and l['l'].distance(Point(C))<19:
            d=l['l'].difference(Point(C).buffer(19));d=[q for q in getattr(d,'geoms',[d]) if q.length>6]
            if d: l['l']=max(d,key=lambda q:q.length)
print('walks',_g)
_w=[a for a in AR if a['k']=='water' and a.get('brook')];_t=STRtree([a['g'] for a in _w])
for q in((4329,2989),(11236,2578)):
    q=Point(q);L=min((l['l'] for l in LN if l['k']=='brook'),key=lambda l:l.distance(q));a=min((_w[int(i)] for i in _t.query(L,predicate='intersects')),key=lambda a:a['g'].distance(q));g=a['g'];s=L.project(q)
    r=[(k,round(2*min(L.interpolate(s+k).distance(g.boundary),9) if g.contains(L.interpolate(s+k)) else -1,1)) for k in range(-60,61,6)];print(round(L.length),round(s),r,round(L.distance(q),1),len(_t.query(q.buffer(8),predicate='intersects')))
    n=50;P=unary_union([LineString([L.interpolate(s-48+k),L.interpolate(s-47+k)]).buffer((1.3+1.35*min(1,(k+1)/46))/2,quad_segs=6) for k in range(n) if 0<s-47+k<L.length])
    u=unary_union([g,P]).buffer(.3).buffer(-.3);a['g']=u if u.geom_type=='Polygon' else g;print(u.geom_type,round(g.area),round(u.area))

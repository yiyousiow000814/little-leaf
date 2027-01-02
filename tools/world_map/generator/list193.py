# bumps left on a path where another path once joined are cut off
import json
_r=[r for r in RD if not r.get('gone') and r['l'].length>1.5];_lt=STRtree([r['l'] for r in _r]);_bt=STRtree([r['l'].buffer(r['w']/2+.12) for r in _r]);_ot=STRtree(S['w']+[u for v in S['m'].values() for u in v]+[b['g'] for b in BL]+[a['g'] for a in AR if a['k'] in('yard','court','court_d','plaza','pkwalk','walk','deck','quay','pier','terrace','gravelc','sandlot','schoolyard')]);_z=[]
_et=STRtree([Point(c) for r in _r for c in(r['l'].coords[0],r['l'].coords[-1])])
for i,u in enumerate(S['f']):
    h=[int(j) for j in _bt.query(u,predicate='intersects')]
    if not h: continue
    d=u.difference(unary_union([_bt.geometries[j] for j in h]));rm=[]
    for q in getattr(d,'geoms',[d]):
        if q.geom_type!='Polygon' or not .35<q.area<9 or q.buffer(-.26).is_empty or q.length>19: continue
        n=q.buffer(1.2);ls=[int(j) for j in _lt.query(n.buffer(1.5),predicate='intersects')]
        if len(ls)!=1 or len(_ot.query(n,predicate='intersects')) or len(_et.query(q.buffer(3),predicate='intersects')): continue
        L=_r[ls[0]]['l'];s=L.project(q.centroid);a,b,c=L.interpolate(max(0,s-4)),L.interpolate(s),L.interpolate(min(L.length,s+4));t=abs((b.x-a.x)*(c.y-b.y)-(b.y-a.y)*(c.x-b.x))/max(.1,a.distance(b)*b.distance(c))
        if t>.5: continue
        rm.append(q);p=q.representative_point();_z.append([round(p.x),round(p.y),12])
    if rm:
        g=u.difference(unary_union(rm).buffer(.02));S['f'][i]=max(getattr(g,'geoms',[g]),key=lambda v:v.area)
print('bumps',len(_z),_z[:16]);json.dump(_z,open('/tmp/x/z193.json','w'))

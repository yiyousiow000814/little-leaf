# a way that runs one or two metres past the way it meets ends at the meeting point
from shapely.geometry import Point,LineString
from shapely.ops import substring
from shapely import STRtree
import json
_R=[r for r in RD if not r.get('gone') and r['c'] in('track','path','trail','lane','alley') and r['l'].length>8]
_L=[r['l'] for r in _R];_T=STRtree(_L);out=[]
for i,r in enumerate(_R):
    if r['c'] not in('track','trail') or r['l'].distance(Point(6280,11684))<1: continue
    for e in(0,1):
        l=r['l'];p=Point(l.coords[-e]);
        J=[int(j) for j in _T.query(p.buffer(5)) if j!=i]
        if any(_R[j]['l'].distance(p)<.35 for j in J): continue
        ds=[]
        for j in J:
            x=l.intersection(_R[j]['l'])
            for q in getattr(x,'geoms',[x]):
                if q.geom_type=='Point': ds.append(l.project(q) if e==0 else l.length-l.project(q))
        for j in J:
            for q in (Point(_R[j]['l'].coords[0]),Point(_R[j]['l'].coords[-1])):
                if q.distance(l)<.3: ds.append(l.project(q) if e==0 else l.length-l.project(q))
        ds=[d for d in ds if .35<=d<=3]
        if not ds: continue
        # something at the end that the way serves
        if any(b['g'].distance(p)<2.5 for b in BL) or any(a['g'].distance(p)<.8 and a['k'] in('yard','court','plaza','gravelc','deck','quay','garden','jgarden') for a in AR): continue
        d=max(ds);r['l']=substring(l,d,l.length) if e==0 else substring(l,0,l.length-d);out.append([round(p.x,1),round(p.y,1),round(d,1),r['c']])
print('overshoots',len(out),out[:30]);json.dump(out,open('/tmp/bt/z277.json','w'))

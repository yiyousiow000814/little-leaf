import math,json,shapely
from shapely.geometry import Point,Polygon
from shapely.ops import substring
def _pp(g,a=0): return [q for q in getattr(g,"geoms",[g]) if q.geom_type=="Polygon" and q.area>a]
_R=[r for r in RD if not r.get("gone") and r["l"].length>2];_T=shapely.STRtree([r["l"] for r in _R]);z267b=[]
# bumps: short pieces that stick out beside the path, also near another way
_f=shapely.STRtree(S['f']);_bu=0;z267c=[];_PT=shapely.STRtree([Point(p[1],p[2]) for p in PT]);_DR=shapely.STRtree([a['g'] for a in AR if a['k'] in('dvs','dvg','dvp','plaza','pkwalk','asphalt','deck','pier','platform','step','parking','seat','terrace')]+list(S['w'])+[g for m in S['m'].values() for g in m]);_DO=shapely.STRtree([b['g'] for b in BL])
for r in _R:
    if r['c'] not in('path','alley','trail','ped') or r['l'].length<9 or any(r.get(k) for k in('tn','un')): continue
    l=r['l'];h=r['w']/2;z=substring(l,3,l.length-3)
    if z.length<3: continue
    for i in _f.query(z,'intersects'):
        G=S['f'][i];o=_pp(G.intersection(z.buffer(h+2.2,cap_style=2)).difference(z.buffer(h+.16)),.1)
        for q in o:
            q=q.buffer(-.04).buffer(.05)
            if q.is_empty or q.geom_type!='Polygon' or not .12<q.area<7: continue
            if any(hasattr(v,'distance') and v.distance(q)<2 for k in('br','oa','ov') for v in r.get(k) or []) or any(not hasattr(v,'distance') for k in('oa','ov') for v in r.get(k) or []): continue
            b=q.minimum_rotated_rectangle.exterior.coords;e=sorted((math.dist(b[0],b[1]),math.dist(b[1],b[2])))
            if not(.2<e[0]) or e[1]>8 or z.project(q.centroid)<.5 or z.project(q.centroid)>z.length-.5: continue
            if any(_R[k] is not r and _R[k]['l'].distance(q)<_R[k]['w']/2+1.3 for k in _T.query(q,'dwithin',distance=9)): continue
            if len(_DR.query(q,'dwithin',distance=.25)) or len(_DO.query(q,'dwithin',distance=1.6)) or len(_PT.query(q,'dwithin',distance=.5)): continue
            if S['f'][i].difference(z.buffer(h+2.1,cap_style=2)).distance(q)<.25 or q.distance(Point(r['l'].coords[0]))<4 or q.distance(Point(r['l'].coords[-1]))<4: continue
            ps=_pp(S['f'][i].difference(q.buffer(.03)),.3)
            if not ps or max(v.area for v in ps)<S['f'][i].area-q.area-1.5: continue
            S['f'][i]=max(ps,key=lambda v:v.area);_bu+=1;z267c.append([round(q.centroid.x,1),round(q.centroid.y,1),round(q.area,2)])
print('bumps cut',_bu,sorted(z267c,key=lambda q:-q[2])[:16]);json.dump([z267b,z267c],open('/tmp/bt/z267b.json','w'))

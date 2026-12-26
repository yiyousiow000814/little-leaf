# front paths for homes on step streets that had none
import json,collections,math,shapely
P_=[u for v in S['m'].values() for u in v]+S['w']+S['f']+[a['g'] for a in AR if a['k'] in('walk','pkwalk','step','terrace','plaza','plaza_d','quay','deck')]+[r['l'].buffer(max(.8,r.get('w',2)/2)) for r in RD if not r.get('gone') and r['c'] not in('street','road','ave','lane','rural','hw','ped')]
A_=P_+[a['g'] for a in AR if a['k'][:2]=='dv' or a['k'] in('yard','court','court_d','asphalt','parking','sandlot','snowlot','schoolyard','gravelc','pier','slab','platform')]
T=STRtree(P_);TA=STRtree(A_);bT=STRtree([b['g'] for b in BL]);wl=STRtree([l['l'] for l in LN if l['k'] in('wall','whitewall','lowwall','fence','hedge','picket','bamboo')]);aT=STRtree([a['g'] for a in AR if a['k'] in('water','pond','rice')])
pts=STRtree([Point(t[1],t[2]) for t in PT]);n=0;cutL=[];Z=[];no=[]
for b in BL:
    if b.get('k') not in('house','cloud','chalet','adobe','cabin','stone','machiya','school','temple','gassho','barn','ware','tower') or b['g'].area<45: continue
    if b['g'].geom_type!='Polygon': continue
    if len(TA.query(b['g'],predicate='dwithin',distance=.7)): continue
    D=[Point(b['door'][:2])] if b.get('door') and b['g'].distance(Point(b['door'][:2]))<1.5 else [];best=None
    bd=b['g'].exterior;L=bd.length
    C=D or [bd.interpolate(L*i/40) for i in range(40)]
    for q in C:
        j=T.query_nearest(q)[0];t=shapely.ops.nearest_points(P_[int(j)],q)[0];d=t.distance(q)
        if d<.05 or d>(16 if b.get('k') in('school','temple','gassho','chalet') else 9): continue
        dx,dy=(t.x-q.x)/d,(t.y-q.y)/d;l=LineString([(q.x-dx*.3,q.y-dy*.3),(t.x+dx*.4,t.y+dy*.4)])
        if l.intersection(b['g']).length>1.0 or any(bT.geometries[int(k)] is not b['g'] for k in bT.query(l.buffer(.5),predicate='intersects')) or len(aT.query(l,predicate='intersects')): continue
        c=d+(3 if len(wl.query(l,predicate='intersects')) else 0)
        if best is None or c<best[0]: best=(c,l)
    if not best and D:
        pass
    if not best: c=b['g'].centroid;no.append((b.get('k'),round(c.x),round(c.y)));continue
    l=best[1];(x0,y0),(x1,y1)=l.coords;AR.append(dict(k='dvf',g=l.buffer(.75,cap_style=2),a=round(math.atan2(y1-y0,x1-x0),3),pri=3.31));n+=1;cutL.append(l.buffer(.85,cap_style=2));Z.append([round((x0+x1)/2),round((y0+y1)/2),11])
CU=unary_union(cutL);shapely.prepare(CU);ex=[]
for q in LN:
    if q['k'] in('wall','whitewall','lowwall','fence','hedge','picket','bamboo') and CU.intersects(q['l']):
        z=q['l'].difference(CU);z=[u for u in getattr(z,'geoms',[z]) if u.geom_type=='LineString' and u.length>.6]
        if z: q['l']=z[0];ex+=[dict(q,l=u) for u in z[1:]]
LN.extend(ex);print('gates',len(ex));print('paths',n,'none',len(no),no[:30]);json.dump(Z,open('/tmp/x/z208.json','w'))

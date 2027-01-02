# piers and gangways reach a way on the land; boats lie beside the pontoons
import shapely, shapely.ops, collections as _co
AR.append(dict(k='pier',g=LineString([(16601,5444),(16597.2,5454)]).buffer(1.1,cap_style=2)));AR.append(dict(k='pier',g=LineString([(16601.6,5407),(16594.6,5404.6)]).buffer(1.1,cap_style=2)))
o=[]
for t in PT:
    if t[0]=='boat' and abs(t[1]-16596.86)<.1 and abs(t[2]-5436.43)<.1: continue
    if t[0]=='boat' and abs(t[1]-16603.39)<.1 and abs(t[2]-5410.94)<.1: t=(t[0],16609.2,5411.6,*t[3:])
    if t[0]=='boat' and abs(t[1]-15002)<1 and abs(t[2]-9681)<1: t=(t[0],t[1]+1.5,t[2]+5.2,*t[3:])
    o.append(t)
PT[:]=o
Q=S['w']+S['f']+[u for v in S['m'].values() for u in v]+[a['g'] for a in AR if a['k'] in('walk','plaza','yard','court','court_d','gravelc','asphalt','quay','slab','platform') or a['k'][:3]=='dvf'];qt=STRtree(Q);D=[a['g'] for a in AR if a['k'] in('pier','deck','jetty')];wt=STRtree([a['g'] for a in AR if a['k'] in('water','lake','pond','river')]);bt=STRtree([b['g'] for b in BL]);ct=STRtree([Point(t[1],t[2]) for t in PT if t[0][:3]=='car' or t[0]=='boat'])
RB=STRtree([r['l'].buffer(max(.6,r.get('w',2)/2)) for r in RD if not r.get('gone')])
U=unary_union([g.buffer(.3) for g in D]);n=_co.Counter();Z=[]
# each narrow landing (a pier whose far end stands on land)
wat=unary_union([wt.geometries[int(j)] for j in set(wt.query(unary_union([g.buffer(1) for g in D]),predicate='intersects').tolist())])
for g in [a['g'] for a in AR if a['k']=='pier' and a['g'].geom_type=='Polygon' and a['g'].area<140]:
    r=g.minimum_rotated_rectangle
    if r.geom_type!='Polygon': continue
    c=list(r.exterior.coords)[:4];e=sorted([(math.dist(c[i],c[(i+1)%4]),((c[i][0]+c[(i+1)%4][0])/2,(c[i][1]+c[(i+1)%4][1])/2)) for i in range(4)])[:2]
    if len(qt.query(g.buffer(.25),predicate='intersects')) or len(RB.query(g.buffer(.25),predicate='intersects')): continue
    for w,p in e:
        p=Point(p);j=int(qt.nearest(p));d=Q[j].distance(p)
        if not .3<d<11: continue
        t=shapely.ops.nearest_points(Q[j],p)[0];l=LineString([p,(t.x+(t.x-p.x)/d*.3,t.y+(t.y-p.y)/d*.3)])
        if len(bt.query(l.buffer(.6),predicate='intersects')): n['house']+=1;continue
        if len(wt.query(LineString([l.interpolate(1.2) if l.length>2 else l.interpolate(.5),l.coords[1]]),predicate='intersects')): n['water']+=1;continue
        if sum(1 for h in D if h is not g and h.distance(p)<.6): n['end on a deck']+=1;continue
        if len(ct.query(l,predicate='dwithin',distance=1.6)): n['car']+=1
        AR.append(dict(k='dvf',g=l.buffer(.8,cap_style=2),a=round(math.atan2(l.coords[1][1]-l.coords[0][1],l.coords[1][0]-l.coords[0][0]),3),pri=3.31));n['way']+=1;Z.append([round(p.x),round(p.y),13]);break
print(dict(n));json.dump(Z,open('/tmp/bt/z222.json','w'))

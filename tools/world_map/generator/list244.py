# sharp tips of pavement that stick out into a carriageway are rounded off
import shapely
_T=json.load(open('/tmp/bt/tips244.json'));_mk=[(k,i) for k in S['m'] for i in range(len(S['m'][k]))];_mg=[S['m'][k][i] for k,i in _mk];_mt=STRtree(_mg);_wt=STRtree(S['w']);cut={};n=0;Z=[]
for x,y,_ in _T:
    c=Point(x,y).buffer(2.4);b=c.buffer(3)
    for i in _wt.query(c,predicate='intersects'):
        i=int(i);g=S['w'][i].intersection(b)
        if g.is_empty: continue
        o=g.buffer(-.6).buffer(.6,quad_segs=10);t=g.difference(o.buffer(.01)).intersection(c)
        t=[q for q in getattr(t,'geoms',[t]) if q.geom_type=='Polygon' and .015<q.area<1.2 and q.distance(Point(x,y))<1.3]
        for q in t:
            J=[int(j) for j in _mt.query(q.buffer(.1),predicate='intersects')]
            if not J: continue
            sh=sum(q.boundary.intersection(_mg[j].buffer(.06)).length for j in J)/q.length
            if sh<.55: continue                                                           # a side at the grass stays
            j=max(J,key=lambda j:q.buffer(.2).intersection(_mg[j]).area);S['m'][_mk[j][0]].append(q.buffer(.015,join_style=2));cut.setdefault(i,[]).append(q);Z.append(q);n+=1
for i,q in cut.items():
    d=S['w'][i].difference(unary_union(q).buffer(.01));S['w'][i]=max(getattr(d,'geoms',[d]),key=lambda v:v.area)
    S['w']+=[v for v in getattr(d,'geoms',[]) if v.geom_type=='Polygon' and v.area>.5 and v is not S['w'][i] and not v.equals(S['w'][i])]
_M=[g for v in S['m'].values() for g in v];_mt=STRtree(_M);_et=STRtree(S['ed']);kill={};new=[]
for q in Z:
    z=q.buffer(.25)
    for j in _et.query(z,predicate='intersects'): kill.setdefault(int(j),[]).append(z)
    u=unary_union([shapely.clip_by_rect(_M[int(j)],*z.buffer(3).bounds).buffer(.04,join_style=2) for j in _mt.query(z,predicate='intersects')]).buffer(-.04,join_style=2);l=u.boundary.intersection(z).difference(box(*z.buffer(3).bounds).boundary.buffer(.05));l=shapely.line_merge(l) if l.geom_type=='MultiLineString' else l
    new+=[v for v in getattr(l,'geoms',[l]) if v.geom_type=='LineString' and v.length>.3]
ed=[]
for i,g in enumerate(S['ed']):
    if i in kill: d=g.difference(unary_union(kill[i]));ed+=[u for u in getattr(d,'geoms',[d]) if u.geom_type=='LineString' and u.length>.2]
    else: ed.append(g)
S['ed']=ed+new;print('tips rounded',n,'of',len(_T))

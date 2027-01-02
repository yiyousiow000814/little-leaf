# wedges of road caught in a pavement become pavement
_w=STRtree(S['w']);_wl=list(S['w'])
for x,y in((17126,7934),(3221,7695),(24474,7057),(24607,6494)):
    d=Point(x,y).buffer(9);wi=[int(j) for j in _w.query(d,predicate='intersects')];L=unary_union([_wl[j] for j in wi]);z=L.intersection(d.buffer(6));c=z.buffer(.95,quad_segs=3).buffer(-.95,quad_segs=3).difference(L).intersection(d);T_=[]
    for k in S['m']:
        for i,u in enumerate(S['m'][k]):
            if u.intersects(c): T_.append((k,i))
    q=unary_union([v for v in getattr(c,'geoms',[c]) if v.area>.4 and any(S['m'][k][i].intersection(v).area>.6*v.area for k,i in T_)])
    if q.is_empty: continue
    for k,i in T_:
        g=S['m'][k][i].difference(q);S['m'][k][i]=max(getattr(g,'geoms',[g]),key=lambda u:u.area)
    j=max(wi,key=lambda j:_wl[j].buffer(.1).intersection(q).area);g=unary_union([_wl[j],q.buffer(.04)]);_wl[j]=max(getattr(g,'geoms',[g]),key=lambda u:u.area);z=q.buffer(.25)
    S['ed'][:]=[v for u in S['ed'] for v in ([u] if not u.intersects(z) else [p for p in getattr(u.difference(z),'geoms',[u.difference(z)]) if p.geom_type=='LineString' and p.length>.5])]
    b=unary_union([S['m'][k][i].buffer(.02) for k,i in T_]).boundary.intersection(z);S['ed']+=[p for p in getattr(b,'geoms',[b]) if p.geom_type=='LineString' and p.length>.5];print('wedge',x,y,round(q.area,1))
S['w'][:]=_wl
_t=Polygon([(17121.8,7934.25),(17124.5,7934.65),(17126.9,7935.3),(17126.4,7936.5),(17121.8,7936.5)])
i=min(range(len(S['w'])),key=lambda i:S['w'][i].distance(Point(17128,7933)));_c=S['w'][i].intersection(_t);S['w'][i]=max(getattr(S['w'][i].difference(_t),'geoms',[S['w'][i].difference(_t)]),key=lambda u:u.area)
_k=min(((S['m'][k][j].distance(Point(17124,7937)),k,j) for k in S['m'] for j in range(len(S['m'][k])) if S['m'][k][j].distance(Point(17124,7937))<1));S['m'][_k[1]][_k[2]]=unary_union([S['m'][_k[1]][_k[2]].buffer(.02),_c.buffer(.03)])
z=_t.buffer(.35);S['ed'][:]=[v for u in S['ed'] for v in ([u] if not u.intersects(z) else [p for p in getattr(u.difference(z),'geoms',[u.difference(z)]) if p.geom_type=='LineString' and p.length>.5])]+[LineString([(17121.6,7934.25),(17124.5,7934.65),(17126.9,7935.3)])]

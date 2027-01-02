# thin strips of grass between a road and its pavement become pavement
_M=[u for v in S['m'].values() for u in v]+S['w'];_U=unary_union([u.buffer(.05) for u in _M]);_A=STRtree([b['g'] for b in BL]+S['f']+[a['g'] for a in AR if a['k'] in('water','lake','pond')]);_w=STRtree(S['w']);_wl=list(S['w']);_add={};_n=0;_z9=[]
for g in getattr(_U,'geoms',[_U]):
    c=g.buffer(.65,quad_segs=3).buffer(-.7,quad_segs=3).difference(g)
    for q in getattr(c,'geoms',[c]):
        if q.geom_type!='Polygon' or q.area<.5: continue
        h=[_A.geometries[int(j)] for j in _A.query(q,predicate='intersects')]
        if h: q=q.difference(unary_union(h).buffer(.05))
        if q.area<.5: continue
        i=min((int(j) for j in _w.query(q.buffer(.3),predicate='intersects')),key=lambda j:-_wl[j].buffer(.2).intersection(q.buffer(.1)).area,default=None)
        if i is None: continue
        _add.setdefault(i,[]).append(q.buffer(.12,join_style=2));_n+=1;p=q.representative_point();_z9.append((round(q.area,1),round(p.x),round(p.y),11))
_mu=STRtree([u for v in S['m'].values() for u in v])
for i,qs in _add.items():
    e=unary_union(qs);m=[_mu.geometries[int(j)] for j in _mu.query(e,predicate='intersects')];e=e.difference(unary_union(m)) if m else e
    r=unary_union([_wl[i],e]).buffer(.04).buffer(-.04);_wl[i]=max(getattr(r,'geoms',[r]),key=lambda u:u.area) if r.geom_type!='Polygon' else r
S['w'][:]=_wl;_z9.sort(reverse=True);import json;json.dump([a[1:] for a in _z9[:20]],open('/tmp/x/z189.json','w'));print('strips',_n,_z9[:12])
# edge lines never run through a small ring
_n=0;_mk=[]
for t in S['mk']:
    l=t[1]
    c=[m for m in W['mini'] if l.distance(Point(m[0],m[1]))<m[3]+.6]
    if c:
        d=l.difference(unary_union([Point(m[0],m[1]).buffer(m[2]+1) for m in c]));_n+=1;_mk+=[(t[0],q,*t[2:]) for q in getattr(d,'geoms',[d]) if q.geom_type=='LineString' and q.length>2]
    else: _mk.append(t)
S['mk'][:]=_mk;print('lines cut at rings',_n)
# the side road at 环岛公路 (9630,7078) runs into the road with a proper flare
_o=[u for k in S['m'] for u in S['m'][k] if u.distance(Point(9628,7079))<.1 and 40<u.area<56];_kk=[k for k in S['m'] if any(u is v for u in S['m'][k] for v in _o)]
if _o:
    _f=Polygon([(9624.45,7076.35),(9626.5,7075.9),(9628.6,7074.9),(9630.1,7073.3),(9631,7070.6),(9632.6,7070.4),(9633.4,7088),(9632.3,7088),(9631.6,7085.6),(9630.2,7083.4),(9628,7082.2),(9624.75,7081.85)]);S['m'][_kk[0]]=[u for u in S['m'][_kk[0]] if u is not _o[0]]+[_f]
    _nw=Polygon([(9623.5,7074.0),(9626,7073.6),(9627.6,7072.4),(9628.6,7070.2),(9631,7070),(9631,7070.6),(9630.1,7073.3),(9628.6,7074.9),(9626.5,7075.9),(9623.5,7076.4)]);i=min(range(len(S['w'])),key=lambda i:S['w'][i].distance(Point(9620,7075)));S['w'][i]=unary_union([S['w'][i].difference(_f.buffer(.01)).difference(Polygon([(9626,7073.4),(9630,7073),(9630,7076),(9626,7076)])),_nw]).buffer(.03)
    if S['w'][i].geom_type!='Polygon': S['w'][i]=max(S['w'][i].geoms,key=lambda u:u.area)
    _r=_f.union(_nw).buffer(.4)
    for k_ in('ed',): S[k_][:]=[v for u in S[k_] for v in ([u] if not u.intersects(_r) else [p for p in getattr(u.difference(_r),'geoms',[u.difference(_r)]) if p.geom_type=='LineString' and p.length>.6])]
    S['ed']+=[LineString([(9624.2,7076.4),(9626.5,7075.9),(9628.6,7074.9),(9630.1,7073.3),(9631,7070.6)]),LineString([(9624.75,7081.85),(9628,7082.2),(9630.2,7083.4),(9631.6,7085.6),(9632.3,7088)])]
    for a in AR:
        if a['k']=='walk' and a['g'].distance(Point(9620,7075))<1: a['g']=unary_union([a['g'].difference(_f),_nw]).buffer(.02)
print('mouth',len(_o),_kk)
# old kerb lines of the strips go, only the line between road and pavement stays
_all=unary_union([q for v in _add.values() for q in v]).buffer(.3);_at=STRtree(list(getattr(_all,'geoms',[_all])));_mb=STRtree([u.boundary for v in S['m'].values() for u in v])
_mE=STRtree([a for v in S['m'].values() for u in v for a in [u]]);_o=[];_c=0
for u in S['ed']:
    h=[_at.geometries[int(j)] for j in _at.query(u,predicate='intersects')]
    if not h: _o.append(u);continue
    z=unary_union(h);bd=[_mb.geometries[int(j)].intersection(z.buffer(1)) for j in _mb.query(z,predicate='intersects')];cut=z.difference(unary_union(bd).buffer(.13)) if bd else z;d=u.difference(cut);_c+=1
    _o+=[q for q in getattr(d,'geoms',[d]) if q.geom_type=='LineString' and q.length>.7]
S['ed'][:]=_o;_have=STRtree(S['ed']);_nw=[]
for z in _at.geometries:
    m=[_mE.geometries[int(j)] for j in _mE.query(z,predicate='intersects')]
    if not m: continue
    w=[u for u in S['w'] if u.intersects(z)] if 0 else []
    b=unary_union([x.buffer(.03) for x in m]).boundary.intersection(z);ex=[_have.geometries[int(j)] for j in _have.query(z,predicate='intersects')]
    if ex: b=b.difference(unary_union(ex).buffer(.2))
    _nw+=[q for q in getattr(b,'geoms',[b]) if q.geom_type=='LineString' and q.length>.7]
S['ed']+=_nw;print('kerb lines',_c,len(_nw))

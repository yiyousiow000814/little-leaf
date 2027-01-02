# the parapets of the bridges closed in list94: one line on the outer side of the pavement, as long as the water is wide
_aw95=[a['g'] for a in AR if a['k'] in('water','pond','lake','canal')]+_wa94;_at95=_T48(_aw95);_n95=[]
_new95=[Point(x,y) for x,y,a,c in _n94]
for q in _new95:
    near=[l for l in S['pa'] if l.geom_type=='LineString' and l.distance(q)<3.2]
    wz=[_aw95[int(i)] for i in _at95.query(q,predicate='dwithin',distance=6)]
    if not near or not wz: continue
    old=unary_union(near);z=old.buffer(9)
    U=unary_union([g.buffer(.12) for g in S['w'] if g.distance(old)<9]).buffer(-.12)
    M=unary_union([g for v in S['m'].values() for g in v if g.distance(old)<12])
    E=unary_union([LineString(h.exterior.coords) for h in getattr(U,'geoms',[U]) if h.geom_type=='Polygon']).intersection(z).difference(M.buffer(.8)).intersection(unary_union(wz).buffer(1.5))
    E=linemerge(E) if E.geom_type=='MultiLineString' else E
    C=[e for e in getattr(E,'geoms',[E]) if e.geom_type=='LineString' and e.length>2.2 and e.distance(old)<3.4]
    if not C: print('no edge',round(q.x),round(q.y));continue
    for l in near: S['pa'].remove(l)
    for e in C: S['pa'].append(LineString(e.simplify(.12).coords));_n95.append((round(q.x),round(q.y),round(old.length,1),round(e.length,1)))
print('parapets on the outer side',len(_n95),_n95)

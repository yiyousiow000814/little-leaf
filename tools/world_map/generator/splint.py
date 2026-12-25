# exec'd in export.py once the shore is final: no splinter of water and no needle of ground where a stream comes into the sea or into a river
def _splint():
    global LAND
    P_=lambda g,a=.15:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>a];wa=[a for a in areas if a['k']=='water' and not a['g'].is_empty];wt=STRtree([a['g'] for a in wa]);rt=STRtree(RIVS);n=[0,0,0]
    add=[];cut=[]
    for c in CUTS:
        z=c.buffer(9);W_=unary_union([z.difference(LAND)]+[wa[int(j)]['g'].intersection(z) for j in wt.query(z,predicate='intersects')]+[RIVS[int(j)].intersection(z) for j in rt.query(z,predicate='intersects')]).buffer(.03);inn=z.buffer(-1.5)
        sp=[u for u in P_(W_.difference(W_.buffer(-.9,quad_segs=8).buffer(.94,quad_segs=8))) if u.area<14 and inn.contains(u)]
        f=W_.difference(unary_union(sp)) if sp else W_;nd=[u for u in P_(f.buffer(2.5,quad_segs=8).buffer(-2.5,quad_segs=8).difference(f)) if u.area<14 and inn.contains(u)]
        add+=sp;cut+=nd
        for u in sp:
            for j in wt.query(u,predicate='intersects'): q=wa[int(j)];q['g']=q['g'].difference(u.buffer(.04))
    if add: LAND=unary_union([LAND]+[u.buffer(.05) for u in add]);n[0]=len(add)
    if cut: LAND=LAND.difference(unary_union([u.buffer(.05) for u in cut]));n[1]=len(cut)
    LAND=MultiPolygon([g for g in getattr(LAND,'geoms',[LAND]) if g.geom_type=='Polygon'])
    for i,g in enumerate(RIVS):                           # the small hook where a side river comes in
        nb=[RIVS[int(j)] for j in rt.query(g,predicate='dwithin',distance=1.)]
        if len(nb)<2: continue
        J_=unary_union([g.buffer(12).intersection(q.buffer(12)) for q in nb if q is not g]);o=unary_union([q.intersection(J_) for q in nb]).buffer(.02);d=[u for u in P_(o.buffer(2.6,quad_segs=8).buffer(-2.6,quad_segs=8).difference(o)) if u.area<16 and J_.buffer(-3).contains(u) and u.distance(g)<.1]
        e=[u for u in P_(o.difference(o.buffer(-1.2,quad_segs=8).buffer(1.25,quad_segs=8)),.3) if u.area<16 and J_.buffer(-3).contains(u) and u.intersection(g).area>.6*u.area]
        if d or e: q=unary_union([g]+[u.buffer(.05) for u in d]);RIVS[i]=q.difference(unary_union(e).buffer(.02)) if e else q;n[2]+=len(d)+len(e)
    for a in wa:                                         # and where a brook comes into a river
        if not a.get('brook') or a['g'].is_empty: continue
        for j in rt.query(a['g'],predicate='dwithin',distance=.6):
            r_=RIVS[int(j)];z=a['g'].buffer(7).intersection(r_.buffer(7));o=unary_union([a['g'].intersection(z),r_.intersection(z)]).buffer(.03);inn=z.buffer(-1.)
            d=[u for u in P_(o.buffer(2.6,quad_segs=8).buffer(-2.6,quad_segs=8).difference(o)) if u.area<16 and inn.contains(u)]
            if d: a['g']=unary_union([a['g']]+[u.buffer(.06) for u in d]);n[2]+=len(d)
    print('splinters of water',n[0],'needles of ground',n[1],'hooks at rivers',n[2])
_splint()

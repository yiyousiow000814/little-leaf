"""Streets, houses and parks never stand in the sea: the shore is moved out round them, as one easy headland with a beach. Run by coastnat.py on the finished coast."""
import shapely
from shapely.prepared import prep
ROOM=[];GROW=[]
def headland(L,W,RIVS):
    ps=[];st=list(getattr(L,'geoms',[L]))
    while st:                                            # small pieces, so that every question about the shore is quick
        g=st.pop();a,b,c,d=g.bounds
        if g.is_empty or g.geom_type!='Polygon': st+=[u for u in getattr(g,'geoms',[]) if u.geom_type=='Polygon'];continue
        if len(g.exterior.coords)<120 and not g.interiors or max(c-a,d-b)<60: ps.append(g);continue
        m=(box(a,b,(a+c)/2,d),box((a+c)/2,b,c,d)) if c-a>d-b else (box(a,b,c,(b+d)/2),box(a,(b+d)/2,c,d));st+=[g.intersection(q) for q in m]
    T=STRtree(ps)
    RVT_=STRtree(RIVS);inland=lambda b:unary_union([ps[i].intersection(b) for i in T.query(b,predicate='intersects')]).difference(unary_union([RIVS[i].intersection(b.buffer(1)) for i in RVT_.query(b,predicate='intersects')])).buffer(.01)
    HARD=[a['g'] for a in W['areas'] if a['k'] in('pier','quay','mole','deck','boardwalk','dam','riprap','slab','sandbar','water','canalw','moat')];HT=STRtree(HARD);on=lambda g:unary_union([HARD[i] for i in HT.query(g,predicate='intersects')])
    B=[];log=[];A=[]
    for r in W['roads']:
        if r['c'] not in('main','street','lane') or r.get('ov') or r['c']=='street' and not r.get('n'): continue
        x=r['l'].difference(inland(r['l'].buffer(30)).buffer(.5))
        for k in('br','tn'):
            for g in(r.get(k) or []): x=x.difference(g.buffer(6))
        x=x.difference(on(r['l'].buffer(2)).buffer(3))
        for u in getattr(x,'geoms',[x]):
            if u.geom_type=='LineString' and 2<u.length<(260 if r.get('n') else 60): B.append(u.buffer(r['w']/2+16));log.append(('street',r.get('n'),*[round(v) for v in u.centroid.coords[0]],round(u.length)))
    for b in W['blds']:
        if b['k'] in('funaya','lighthouse','stilt') : continue
        g=b['g'];w=g.difference(inland(g.buffer(5)))
        if g.area<40 or not .03*g.area<w.area or g.difference(on(g)).area<.6*g.area or w.area>.97*g.area and g.distance(inland(g.buffer(40)))>14: continue
        B.append(g.buffer(9 if b['k']=='ware' else 14));log.append((b['k'],b.get('n'),*[round(v) for v in g.centroid.coords[0]],round(w.area)))
    for a in W['areas']:
        if a['k'] not in('park','jgarden','garden','turf','lawn','playground','court','yard','schoolyard','farm','plaza','parking','field','paddy'): continue
        g=a['g'].buffer(0);w=g.difference(inland(g.buffer(5))).difference(on(g))
        if w.area>40 and w.area<.8*g.area: B.append(w.buffer(14));log.append((a['k'],a.get('n'),*[round(v) for v in w.centroid.coords[0]],round(w.area)))
    # room beside the water: a street needs its pavement, a strip of green and the sea wall outside it; a house needs a walk behind it. Where that is missing the land grows (user, 2026-12-24)
    wet=[g for g in RIVS if not g.is_empty];WTR=STRtree(wet)
    wide={i:unary_union([u for u in [g.buffer(-34)] if not u.is_empty]) for i,g in enumerate(wet)}
    def dry(z):
        q=[wet[i] for i in WTR.query(z,predicate='intersects') if wide[i].is_empty or wide[i].distance(z)>26];return z.difference(unary_union(q)) if q else z
    ROOM.clear()
    for r in W['roads']:
        if r['c'] not in('main','street','hw','lane') or r.get('ov') or r['l'].length<25 or r.get('w',4)<3.4: continue
        m=dict(main=15,street=15,hw=9,lane=9)[r['c']]+r['w']/2;l=r['l']
        for k in('br','tn'):
            for g in(r.get(k) or []): l=l.difference(g.buffer(14))
        if l.is_empty: continue
        q=on(l.buffer(m))
        if not q.is_empty: l=l.difference(q.buffer(4))
        for u in getattr(l,'geoms',[l]):
            if u.geom_type!='LineString' or u.length<8: continue
            z=u.buffer(m);lack=dry(z.difference(inland(z.buffer(1))))
            for v in getattr(lack,'geoms',[lack]):
                if v.geom_type!='Polygon' or v.area<5 or v.area>5000 or len(HT.query(v,predicate='dwithin',distance=9)): continue
                near=u.intersection(v.buffer(m*.9));
                if near.is_empty: continue
                B.append(near.buffer(m+1));ROOM.append((r['c'],r.get('n'),*[round(t) for t in v.representative_point().coords[0]],round(v.area)))
    hs=[b['g'] for b in W['blds']];HS=STRtree(hs)
    for b in W['blds']:
        if b['k'] in('funaya','lighthouse','stilt','tent','hut9','reedhut','canopy','arcade','footbridge') or b.get('sea') or b['g'].area<30: continue
        g=b['g'];z=g.buffer(12);lack=dry(z.difference(inland(z.buffer(1))))
        if lack.area<6 or g.difference(on(g)).area<.6*g.area or g.distance(inland(g.buffer(40)))>14 or not on(z).is_empty and lack.difference(on(z).buffer(3)).area<6 or len(HS.query(g,predicate='dwithin',distance=45))<4: continue
        B.append(g.buffer(13));ROOM.append(('house',(b.get('a') or [''])[0],*[round(t) for t in g.centroid.coords[0]],round(lack.area)))
    print('too close to the water, land grown',len(ROOM),ROOM[:400])
    if not B: return L,log
    for z in getattr(unary_union(B),'geoms',[unary_union(B)]):
        box_=z.buffer(90);loc=inland(box_).union(z);s=loc.buffer(34).buffer(-34)              # hollows beside the new ground fill up
        s=s.buffer(-9).buffer(9).union(loc.intersection(z.buffer(-9)))
        add=s.intersection(z.buffer(48)).union(z).buffer(6).buffer(-12).buffer(6)
        nar=[g for g,w in zip(RIVS,[wide.get(i) for i in range(len(RIVS))]) if g.intersects(add) and (w is None or w.is_empty or w.distance(z)>60)]
        if nar: add=add.difference(unary_union(nar))
        A.append(add.buffer(.05))
    GROW.append(unary_union(A));return unary_union([L]+A),log

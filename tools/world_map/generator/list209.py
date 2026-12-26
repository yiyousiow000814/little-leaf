# clean corners and stray edge lines at six spots
import shapely
for x,y,R in((8341,7255,7),(24886,7113,14),(8989,7137,7),(10034,8787,6),(21328,7884,4)):
    D=Point(x,y).buffer(R);M_=[u for v in S['m'].values() for u in v if u.intersects(D.buffer(1))]
    if x==8341:
        for k in S['m']:
            for i,u in enumerate(S['m'][k]):
                if u.intersects(D): z=u.buffer(-.06,join_style=2).buffer(.06,join_style=2).intersection(u);S['m'][k][i]=max(getattr(z,'geoms',[z]),key=lambda g:g.area)
    if x==24886:
        z=unary_union([u.buffer(.02) for u in M_]);c=z.buffer(.35).buffer(-.35).difference(z).intersection(D).buffer(.03);b=max(M_,key=lambda u:u.area)
        lone=[u for u in M_ if u.area<40 and D.contains(u.centroid)]
        for k in S['m']: S['m'][k][:]=[unary_union([u,c]+[l.buffer(.03) for l in lone]).buffer(.02).buffer(-.02) if u is b else u for u in S['m'][k] if not any(u is l for l in lone)]
    M_=[u for v in S['m'].values() for u in v if u.intersects(D.buffer(1))]
    U=unary_union([u.buffer(.05) for u in M_]);H=[Polygon(r) for g in getattr(U,'geoms',[U]) for r in g.interiors]
    fill=[h for h in H if h.intersects(D) and h.area<60 and h.buffer(-1).area<6 and (x==24886 or x==21328)]
    if fill:
        b=max(M_,key=lambda u:u.intersection(D).area);f=unary_union(fill).buffer(.12)
        for k in S['m']:
            for i,u in enumerate(S['m'][k]):
                if u is b: S['m'][k][i]=unary_union([u,f]).buffer(.03).buffer(-.03)
        S['w'][:]=[z for w in S['w'] for z in (getattr(w.difference(f),'geoms',[w.difference(f)]) if w.intersects(f) else [w]) if z.area>.2]
        for a in AR:
            if a['g'].area<120 and f.buffer(.3).contains(a['g']): a['g']=Polygon([(1,1),(1.1,1),(1,1.1)])
    U=unary_union([u.buffer(.05) for v in S['m'].values() for u in v if u.intersects(D.buffer(3))]).buffer(-.05)
    # little hooks: carriageway corners thinner than .8 m become pavement
    q=U.difference(U.buffer(-.4).buffer(.43));q=[z for z in getattr(q,'geoms',[q]) if z.area>.01 and D.contains(z)]
    if q and x not in(24886,21328):
        q_=unary_union(q).buffer(.01)
        for k in S['m']: S['m'][k][:]=[z for u in S['m'][k] for z in (getattr(u.difference(q_),'geoms',[u.difference(q_)]) if u.intersects(q_) else [u]) if z.area>.3]
        U=U.difference(q_)
    else: q_=Point(0,0)
    W_=[i for i,w in enumerate(S['w']) if w.intersects(D)]
    if W_:
        z=unary_union([S['w'][i].buffer(.02) for i in W_]+([q_] if q_.area else []));z=unary_union([z,z.buffer(.5).buffer(-.5).intersection(D).difference(U)]).buffer(-.02)
        S['w'][:]=[w for i,w in enumerate(S['w']) if i not in W_]+[p for p in getattr(z,'geoms',[z]) if p.area>.2]
    for key in('ed','bo'):
        S[key][:]=[z for l in S[key] for z in ((lambda k:[p for p in getattr(k,'geoms',[k]) if p.geom_type=='LineString' and p.length>.3])(l.difference(D)) if l.intersects(D) else [l])]
    e=U.boundary.intersection(D);mo=[l for l in S['mo'] if l.intersects(D)]
    if mo: e=e.difference(unary_union(mo).buffer(.4))
    e=shapely.ops.linemerge(e) if e.geom_type=='MultiLineString' else e;S['ed']+=[p for p in getattr(e,'geoms',[e]) if p.geom_type=='LineString' and p.length>.5]
for k in S['m']: S['m'][k][:]=[p for u in S['m'][k] for p in getattr(u,'geoms',[u]) if p.geom_type=='Polygon' and p.area>.05]

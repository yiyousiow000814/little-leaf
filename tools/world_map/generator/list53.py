# 53: single places of the checking list (1369 to 1383, 1004, 1086) and the same fault elsewhere
_Q53=_c28.Counter()
def _mat53(poly,kind,grow=False):                # one surface inside poly
    for m in S['m']:
        if m==kind and not grow: continue
        o=[];c=[]
        for g in S['m'][m]:
            if g.intersects(poly): c+=_pg(g.intersection(poly),.2);o+=_pg(g.difference(poly),.3)
            else: o.append(g)
        S['m'][m][:]=o
        if not grow: S['m'][kind].extend(g.buffer(.03) for g in c)
    if grow: S['m'][kind].append(poly)
def _open53(poly,kind):                          # a straight opening: road surface, no pavement and no kerb line in it
    _mat53(poly,kind,True)
    for a in AR:
        if a['k'] in('walk','pkisle','grass_p','pkwalk') and a['g'].intersects(poly): a['g']=a['g'].difference(poly)
    AR[:]=[u for a in AR for u in([a] if a['g'].geom_type=='Polygon' else [dict(a,g=g) for g in _pg(a['g'],.4)])]
    S['w'][:]=[u for g in S['w'] for u in(_pg(g.difference(poly),.4) if g.intersects(poly) else [g])]
    P=poly.buffer(.12);S['ed'][:]=[e for l in S['ed'] for e in(_ls48(l.difference(P)) if l.intersects(P) else [l]) if e.length>.3]
def _smooth53(b,r=2.):                           # pavement and road follow even curves
    Z=box(*b);k=max(S['m'],key=lambda m:sum(g.intersection(Z).area for g in S['m'][m]));M=unary_union([g.intersection(Z) for v in S['m'].values() for g in v if g.intersects(Z)]);w=[g for g in S['w'] if g.intersects(Z)];U=unary_union([M.buffer(.05)]+[g.intersection(Z).buffer(.05) for g in w])
    m2=M.buffer(r).buffer(-2*r).buffer(r).union(M.intersection(Z.exterior.buffer(r))).intersection(Z);hb=unary_union([h['g'].buffer(.2) for h in BL if h['g'].intersects(Z)] or [Polygon()]);u2=m2.buffer(2.6).union(U.buffer(r).buffer(-r)).intersection(Z).difference(hb);w2=u2.difference(m2)
    w2=w2.buffer(-.35).buffer(.35)
    for m in S['m']: S['m'][m][:]=[u for g in S['m'][m] for u in(_pg(g.difference(Z),.3) if g.intersects(Z) else [g])]
    S['m'][k].extend(_pg(m2.buffer(.03),.4));S['w'][:]=[u for g in S['w'] for u in(_pg(g.difference(Z),.3) if g.intersects(Z) else [g])]+_pg(w2.buffer(.02),.4)
    wa=next(a for a in AR if a['k']=='walk');o=[]
    for a in AR:
        if a['k']=='walk' and a['g'].intersects(Z): o+=[dict(a,g=u) for u in _pg(a['g'].difference(Z),.3)]
        else: o.append(a)
    AR[:]=o+[dict(wa,g=u) for u in _pg(w2.buffer(.02),.4)];Zi=Z.buffer(-.05);S['ed'][:]=[e for l in S['ed'] for e in(_ls48(l.difference(Z)) if l.intersects(Z) else [l]) if e.length>.3];S['ed'].extend(e for g in _pg(w2,.4) for e in _ls48(LineString(g.exterior.coords).intersection(Zi)) if e.length>.4)
def _spots53():
    # 1375, 1373: ways out of two car parks
    _open53(Polygon([(14210.5,5524.6),(14221,5525.6),(14221,5532),(14210.5,5532.6)]),5)
    _open53(Polygon([(24521.6,13382.9),(24529.6,13382.9),(24529.6,13388.2),(24521.6,13388.2)]),1)
    S['mo'][:]=[l for l in S['mo'] if min(l.distance(Point(q)) for q in((14215,5528),(24527,13385.5)))>5]
    # 1371, 1372: the change of surface lies square across the side road, outside the kerb line of the main road
    _mat53(Polygon([(16873,7981),(16888,7985.5),(16886,8000),(16870,7996)]),5)
    # 1379: the end of the lane by the river is straight, trees stand in the grass
    Z=box(21614.4,12621.4,21622,12648);_open53(Z,2);PT[:]=[p for p in PT if not(p[0]=='sakura' and min(math.dist(p[1:3],q) for q in((21610.9,12642.2),(21606.3,12647.7)))<1)]
    # 1369: an old lighter surface under the small ring
    C=Point(8431,6824).buffer(24);k=max(S['m'],key=lambda m:sum(g.intersection(C).area for g in S['m'][m]));_mat53(C,k)
    # 1381, 1382: bays in back yards that no car can reach
    Q=((25571,9833,9.5),(25080.1,10639.3,1.5),(25032.3,10602.2,1.5));n=len(PT);PT[:]=[p for p in PT if not(p[0] in('bay','bayg','bayh','bayb','van','solcan','evpost','car_v','paypost') and any(math.dist(p[1:3],q[:2])<q[2] for q in Q))];_Q53['bays in back yards']=n-len(PT)
    AR[:]=[a for a in AR if not(a['k'] in('stall_b','asphalt','pkisle') and a['g'].distance(Point(25571,9833))<6 and a['g'].area<120)]
    PT[:]=[p for p in PT if not(p[0] in('psign','blooms') and math.dist(p[1:3],(14214.4,5530.7))<1.2)]
    # 1383
    PT[:]=[p for p in PT if math.dist(p[1:3],(14011.1,3344.6))>1]
    # 1004: two dumps beside the quarry are heaps of stones, the quarry has soft edges
    for a in AR:
        if a['k'].startswith('quarry') and a['g'].area>900 and a['g'].distance(Point(13890,5220))<20: a['g']=a['g'].buffer(5).buffer(-10).buffer(5)
    H=[a for a in AR if a['k']=='quarry' and a['g'].area<600 and a['g'].distance(Point(13830,5275))<60];rg=random.Random(53)
    for a in H:
        b=a['g'].bounds
        for _ in range(int(a['g'].area/9)):
            z=Point(rg.uniform(b[0],b[2]),rg.uniform(b[1],b[3]))
            if a['g'].buffer(-1).contains(z): PT.append((rg.choice(('rock','rocks','stone')),round(z.x,2),round(z.y,2),rg.uniform(0,6),round(rg.uniform(.7,1.6),2)));_Q53['stones on the dumps']+=1
        a['g']=a['g'].buffer(4).buffer(-7).buffer(4);a['k']='gravelc'
    # 1086: the coaster goes the whole way along the quay to its berth
    for l in list(LN)+list(W['seaways']):
        if l['k']=='cargo' and str(l.get('n','')).startswith('半岛') and l['l'].length<200: l['_x']=1
    LN[:]=[l for l in LN if not l.pop('_x',0)];W['seaways'][:]=[l for l in W['seaways'] if not l.pop('_x',0)]
_spots53();print('list53',dict(_Q53))
# old bus yards that became parks: the buses stand in the terminals now
_BP=((9225,7357),(14232,8138),(6065,10910),(24092,6300),(25112,11061),(21151,7723));_n=len(PT);PT[:]=[p for p in PT if not(p[0] in('bus','bay') and any(math.dist(p[1:3],q)<48 for q in _BP))];print('buses and bays taken off the lawns',_n-len(PT))

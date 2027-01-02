# seen on the finished map: yards on the station squares, the bay road's old turning place, a lane with no purpose
_Q40=_c28.Counter()
def _square40():                                              # a square is drawn last, so the bus yard is cut out of it
    Y=[a['g'] for a in AR if a['k']=='asphalt' and a.get('pri',0)>1.9]+[a['g'] for a in AR if a['k']=='platform' and a.get('pri')==2.1]
    T=STRtree(Y)
    for a in AR:
        if a['k'] not in('plaza','plaza_d'): continue
        j=[Y[int(i)] for i in T.query(a['g'],predicate='intersects') if Y[int(i)].intersection(a['g']).area>25]
        if j: a['g']=max(_pg(a['g'].difference(unary_union(j).buffer(.02))),key=lambda g:g.area);_Q40['bus yard cut out of the square']+=1
def _bay40():                                                 # 极光湾: two roads meet in a plain bend
    z=Point(9788,850).buffer(24);R=[r for r in RD if r['l'].distance(Point(9790,850))<30 and r['c'] in('lane','street','rural')]
    r=next((r for r in R if math.dist(r['l'].coords[-1][:2],(9797.4,849.6))<2),None)
    if r is None: _Q40['not found']+=1;return
    C=[c[:2] for c in r['l'].coords][:-2];C[-1]=(9793.6,845.6);r['l']=LineString(C+[(9792.2,848.6),(9793.4,852)])
    o=min((q for q in R if q is not r),key=lambda q:min(math.dist(q['l'].coords[0][:2],(9793,852)),math.dist(q['l'].coords[-1][:2],(9793,852))));D=[c[:2] for c in o['l'].coords];f=math.dist(D[0],(9793,852))<math.dist(D[-1],(9793,852));D=D if f else D[::-1]
    print('bay',[(round(a),round(b)) for a,b in D[:4]]);iq=min(range(len(D)),key=lambda i:math.dist(D[i],(9793,852)));k=[c for c in D[iq+1:] if math.dist(c,(9793,852))>5];print('k',k[:3]);r['l']=LineString(list(r['l'].coords)[:-1]+[(9793.6,853.4)]);o['l']=LineString(([(9793.6,853.4)]+k) if f else ([(9793.6,853.4)]+k)[::-1])
    U=unary_union([q['l'].buffer(q['w']/2,join_style=1) for q in R]).buffer(3).buffer(-3);m=max(S['m'],key=lambda k:sum(g.intersection(z).area for g in S['m'][k]))
    w0=[g for g in S['w'] if g.intersects(z)];W_=_soft40(U.buffer(2.06)).difference(U)
    h=unary_union([b['g'] for b in BL if b['g'].distance(z)<5]) if any(b['g'].distance(z)<5 for b in BL) else Polygon()
    for k in S['m']: S['m'][k][:]=[u for g in S['m'][k] for u in(_pg(g.difference(z),.2) if g.intersects(z) else [g])]
    S['m'][m]+=_pg(U.intersection(z.buffer(.05)));t=[g for g in S['m'][m] if g.distance(z)<.2];i={id(g) for g in t};S['m'][m][:]=[g for g in S['m'][m] if id(g) not in i]+_pg(unary_union([g.buffer(.06) for g in t]).buffer(-.06))
    N=_pg(W_.intersection(z).difference(h),.5);S['w'][:]=[u for g in S['w'] for u in(_pg(g.difference(z),.3) if g.intersects(z) else [g])]+N
    AR[:]=[a for a in AR if not(a['k']=='walk' and a['g'].within(z))]
    for a in list(AR):
        if a['k']=='walk' and a['g'].intersects(z): q_=sorted(_pg(a['g'].difference(z)),key=lambda g:-g.area);a['g']=q_[0];AR.extend(dict(a,g=u) for u in q_[1:])
    AR.extend(dict(k='walk',g=g,pri=3.4) for g in N);S['ed'][:]=[u for g in S['ed'] for u in(_ln(g.difference(z.buffer(.1))) if g.intersects(z) else [g])]
    PT[:]=[(p[0],p[1]+4.6,p[2]-3.,*p[3:]) if p[0]=='lamp' and math.dist(p[1:3],(9790.2,843.2))<1.5 else p for p in PT];_Q40['bend at the bay']+=1
_soft40=lambda g:g
def _stub40():                                                # the lane beside the car park of the valley walk led nowhere
    R=[r for r in RD if r['l'].distance(Point(6325,4590))<60 and r['c'] in('rural','hw','main','street')];K=unary_union([r['l'].buffer(r['w']/2+.3) for r in R]);z=box(6330,4552,6372,4614).difference(K)
    for k in S['m']: S['m'][k][:]=[u for g in S['m'][k] for u in(_pg(g.difference(z),.3) if g.intersects(z) else [g])]
    S['ed'][:]=[u for g in S['ed'] for u in(_ln(g.difference(z)) if g.intersects(z) and g.length<200 else [g])];_Q40['lane to nowhere']+=1
def _cont40():
    B=STRtree([Point(p[1:3]) for p in PT if str(p[0]).startswith('cont_')]);n=len(PT);PT[:]=[p for p in PT if not(p[0] in('round','pine','oak','birch','redmaple','orange_t','sakura','jpine') and len(B.query(Point(p[1:3]),predicate='dwithin',distance=5.5)))];_Q40['tree on containers']+=n-len(PT)
for _f in(_square40,_bay40,_stub40,_cont40):
    try: _f()
    except Exception as _e: import traceback;print('list40',_f.__name__,'failed',traceback.format_exc()[-600:])
print('list40',dict(_Q40))

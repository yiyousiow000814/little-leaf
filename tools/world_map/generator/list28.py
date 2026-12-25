# list 17 of the checker: bridges, stubs, doubled ways (after late27; uses its helpers)
import collections as _c28
_Q28=_c28.Counter()
def _rd28(p,q,tol=1.5,c=None): return next((r for r in RD if (c is None or r['c']==c) and min(math.dist(r['l'].coords[0][:2],p)+math.dist(r['l'].coords[-1][:2],q),math.dist(r['l'].coords[0][:2],q)+math.dist(r['l'].coords[-1][:2],p))<tol*2),None)
def _gone28(r):                                               # keeps its place in the list (the heights go by number), but nothing of it is left to see
    l=r['l'];r['l']=substring(l,0,min(.4,l.length));r['c']='path';r['w']=.3;r['n']='';r['br']=[];r['bt']=[];r['oa']=[];_Q28['stub or double way out']+=1;return l
def _drop28(p,q,c=None):
    r=_rd28(p,q,c=c)
    if r is None: _Q28['not found']+=1;print('list28 no road',p,q);return None
    i=next(i for i,x in enumerate(RD) if x is r);return _gone28(r)
def _clip28(z,keys=('pa','f','w','ed')):
    from shapely import prepared
    zz=z;z=prepared.prep(zz)
    x0,y0,x1,y1=zz.bounds
    def hit(g):
        b=g.bounds;return bool(b) and b[0]<x1 and b[2]>x0 and b[1]<y1 and b[3]>y0 and z.intersects(g)                       # the surface goes with the way
    for k in keys:
        if k in S and isinstance(S[k],list): S[k][:]=[u for g in S[k] for u in((_pg(g.difference(zz),.3) if g.geom_type.endswith('gon') else _ln(g.difference(zz),.5)) if hit(g) else [g])]
    if 'w' in keys or keys==('m',):
        for m,v in S['m'].items(): v[:]=[u for g in v for u in(_pg(g.difference(zz),.3) if hit(g) else [g])]
def _way28(l,w):                                              # the surface of a new piece of path
    g=l.buffer(w/2,cap_style=1);PA=S['f'];t=[u for u in PA if u.distance(g)<.05];U=_pg(unary_union([u.buffer(.03) for u in t]+[g.buffer(.03)]).buffer(-.03));i={id(u) for u in t};PA[:]=[u for u in PA if id(u) not in i]+U
    z=g.buffer(.7);PT[:]=[p for p in PT if not(z.contains(Point(p[1:3])) and str(p[0]).split('_')[0] in _TREES28)]
_TREES28=set('oak birch maple redmaple pine fir willow palm bush shrub tree cherry stone rocks fern reeds olive cypress date bamboo rock'.split())
def _ext28(p,q,pts,c=None):                                   # end p of the road (p,q) goes on through pts
    r=_rd28(p,q,c=c)
    if r is None: _Q28['not found']+=1;print('list28 no road',p,q);return
    C=[tuple(u[:2]) for u in r['l'].coords];C=C if math.dist(C[-1],p)<3 else C[::-1];r['l']=LineString(C+list(pts));r['c'] in('path','ped','alley') and _way28(LineString([C[-1]]+list(pts)),r['w']);_Q28['way led to its goal']+=1
def _wet28():
    st=pickle.load(open('/tmp/h/coast9.pkl','rb'))['RIVS'];return [u for g in st for u in getattr(g,'geoms',[g])]+[u for a in AR if a['k'] in('water','canalw','moat','pool','pond','lake','rice','paddy') for u in getattr(a['g'],'geoms',[a['g']])]
def _bridges28():
    WT=_wet28();T=STRtree(WT);LK=[l['l'] for l in LN if l['k'] in('brook','stream','ditch','canal','channel','swale','drain','gutter')];LT=STRtree(LK or [Point(0,0)]);RL=STRtree([r['l'] for r in W['rails']]);M=[g for v in S['m'].values() for g in v];MT=STRtree(M);land=None
    for r in RD:
        if r['c'] not in('path','trail','alley') or not r.get('br'): continue
        bt=(list(r.get('bt') or [])+[0]*99)[:len(r['br'])];nb=[];nt=[]
        for b,t in zip(r['br'],bt):
            if t in(1,2,3,9) and b.length<14 and not len(T.query(b,predicate='dwithin',distance=.6)) and not len(LT.query(b,predicate='dwithin',distance=1.)) and not len(RL.query(b,predicate='dwithin',distance=3)): _Q28['bridge without water']+=1;continue
            j=MT.query(b,predicate='intersects')
            if len(j) and b.length<30:
                z=unary_union([M[int(i)] for i in j]).buffer(1.9);q=_ln(b.difference(z),1.5);wet=[u for u in q if len(T.query(u,predicate='dwithin',distance=.3))]
                if b.difference(z).length<b.length-.4 and r.get('w',3)<4 and b.length<30: _Q28['bridge off the road']+=1;nb+=wet;nt+=[t]*len(wet);continue
            nb.append(b);nt.append(t)
        if len(nb)!=len(r['br']) or any(a is not b for a,b in zip(nb,r['br'])): r['br']=nb;r['bt']=nt
    cut=[b.buffer(r['w']/2+.3,cap_style=2) for r in RD if r['c'] in('path','alley') for b,t in zip(r.get('br') or [],(list(r.get('bt') or [])+[0]*99)) if t==1]
    w=[]
    for c in cut:
        i=T.query(c,predicate='intersects')
        if len(i): w.append(unary_union([WT[int(k)] for k in i]).intersection(c))
    if w:
        PT_=STRtree(S['f']);C_=_c28.defaultdict(list)
        for c in w:
            for i in PT_.query(c,predicate='intersects'): C_[int(i)].append(c)
        S['f'][:]=[u for i,g in enumerate(S['f']) for u in(_pg(g.difference(unary_union(C_[i])),.2) if i in C_ else [g])]
        _Q28['stepping stones over open water']+=len(w)
def _lilies28():
    WB=[b.buffer(r['w']/2+1.7) for r in RD if r['c'] in('path','trail','alley') for b in r.get('br') or []]+[a['g'].buffer(1.5) for a in AR if a['k'] in('pier','deck','boardwalk')];T=STRtree(WB);n=len(PT)
    PT[:]=[p for p in PT if not(('lil' in str(p[0]) or str(p[0]) in('lotus','lotus2')) and len(T.query(Point(p[1:3]),predicate='intersects')))];_Q28['water lilies on a boardwalk']+=n-len(PT)
def _bits28():                                                # left-over crumbs of another surface inside a junction
    U=[(m,g) for m,v in S['m'].items() for g in v];T=STRtree([g for _,g in U]);R=STRtree([r['l'] for r in RD if r['c'] in('hw','main','street','rural','lane')]);RL=[r['l'] for r in RD if r['c'] in('hw','main','street','rural','lane')];to={}
    for i,(m,g) in enumerate(U):
        if g.area>70: continue
        if sum(RL[int(j)].intersection(g).length for j in R.query(g,predicate='intersects'))>7: continue
        b=_c28.Counter()
        for j in T.query(g,predicate='dwithin',distance=.08):
            if int(j)!=i and U[int(j)][0]!=m: b[U[int(j)][0]]+=g.boundary.intersection(U[int(j)][1].buffer(.12)).length
        if b and b.most_common(1)[0][1]>.25*g.length: to[i]=b.most_common(1)[0][0]
    N={m:[] for m in S['m']};mv=[]
    for i,(m,g) in enumerate(U): (mv.append((to[i],g)) if i in to else N[m].append(g))
    G_=_c28.defaultdict(list)
    for m,g in mv: G_[m].append(g)
    for m,v in G_.items():                                    # join each crumb to the surface round it
        t_=STRtree(N[m]) if N[m] else None;own=_c28.defaultdict(list)
        for g in v:
            j=[int(k) for k in t_.query(g,predicate='dwithin',distance=.1)] if t_ is not None else []
            if j: own[max(j,key=lambda k:N[m][k].area)].append(g)
            else: own[-1].append(g)
        o=[]
        for k,u in enumerate(N[m]): o+=_pg(unary_union([u.buffer(.06)]+[g.buffer(.06) for g in own[k]]).buffer(-.06),.05) if k in own else [u]
        N[m]=o+own.get(-1,[])
    for m in N: S['m'][m][:]=N[m]
    _Q28['crumbs of surface']+=len(mv)
def _strips28():                                              # a band of setts lies where the surface changes, kerb to kerb, or not at all
    U=[(m,g) for m,v in S['m'].items() for g in v];T=STRtree([g for _,g in U]);o=[]
    al=unary_union
    for b in S['bo']:
        c=b.interpolate(.5,normalized=True);x,y=b.coords[0],b.coords[-1];h=math.dist(x,y) or 1;n=((y[0]-x[0])/h,(y[1]-x[1])/h);d=(-n[1],n[0]);nr=[U[int(k)] for k in T.query(c,predicate='dwithin',distance=9)]
        def at(px,py): p=Point(px,py);return next((m for m,g in nr if g.contains(p)),None)
        sd=[_c28.Counter(at(c.x+d[0]*e*f+n[0]*v,c.y+d[1]*e*f+n[1]*v) for f in(.9,1.8,3.) for v in(-1.2,0,1.2)).most_common(1)[0][0] for e in(1,-1)]
        if None in sd: o.append(b);continue
        if sd[0]==sd[1]:                                       # the same on both sides: is the change close by?
            hit=None
            for f in(4.5,-4.5,6.5,-6.5,8.5,-8.5):
                q=at(c.x+d[0]*f,c.y+d[1]*f)
                if q is not None and q!=sd[0]: hit=f;break
            _Q28['band with the same surface on both sides']+=1
            if hit is None: continue
            s=1 if hit>0 else -1;f=0
            while at(c.x+d[0]*f*s,c.y+d[1]*f*s)==sd[0] and f<9: f+=.1
            c=Point(c.x+d[0]*f*s,c.y+d[1]*f*s);_Q28['band put on the change']+=1;_Q28['band with the same surface on both sides']-=1
        loc=unary_union([g for _,g in nr]).buffer(.05).buffer(-.05);X=LineString([(c.x-n[0]*(h/2+6),c.y-n[1]*(h/2+6)),(c.x+n[0]*(h/2+6),c.y+n[1]*(h/2+6))]).intersection(loc);X=next((u for u in getattr(X,'geoms',[X]) if u.geom_type=='LineString' and u.distance(c)<.8),None)
        if X is None or X.length<2: _Q28['band off the road']+=1;continue
        if X.length>19: o.append(b);continue
        if abs(X.length-h)>.5: _Q28['band from kerb to kerb']+=1
        o.append(LineString([X.interpolate(.12),X.interpolate(X.length-.12)]))
    k=[]
    for b in o:                                                # never two bands on one spot
        if any(b.distance(q)<2.2 and b.interpolate(.5,normalized=True).distance(q.interpolate(.5,normalized=True))<3.5 for q in k[-400:]): _Q28['second band']+=1;continue
        k.append(b)
    S['bo'][:]=k
def _single28():
    _drop28((3040,3870),(3040,3835.2),'path');_clip28(LineString([(3040,3866),(3040,3839)]).buffer(1.9),('f','pa'))
    _clip28(LineString([(5158.4,1505.4),(5162,1493)]).buffer(4.6,cap_style=2),('ed','bo','mo','pa'));_drop28((5158.1,1506.3),(5161.2,1495.6),'path');_drop28((5161.2,1495.6),(5158.1,1506.3),'lane');_clip28(LineString([(5158.1,1506.3),(5162,1493)]).buffer(4.2,cap_style=2),('pa','w'))
    _drop28((10258.4,8735.8),(10267,8746.6),'path');_clip28(LineString([(10261,8739),(10267,8746.6)]).buffer(2.4),('f','pa'))
    _ext28((10082.4,10808.9),(10077.2,10835.2),[(10084.5,10805),(10086.5,10800.5)],'track');_ext28((6183.7,8955.7),(6166.1,8973.3),[(6189.8,8949.4)],'track')
    _ext28((11352,9484),(11275.1,9480.6),[(11359,9483.4),(11367,9486.5),(11372,9493),(11370.2,9499.6)],'path');_ext28((16353.7,12270.6),(16489.5,12320.4),[(16347,12270.4)],'alley')
    r=_rd28((9591.3,7364),(9625.2,7364),c='path')             # the yard road runs out to the big road
    if r: 
        r['c']='lane';r['w']=5.6;x=9625.2;g=Polygon([(9588,7361.2),(9612.5,7361.2),(9616.6,7359.8),(9619.3,7356),(9621,7356),(9621,7372),(9619.3,7372),(9616.6,7368.2),(9612.5,7366.8),(9588,7366.8)]);_clip28(g.buffer(.3),('f','pa'));m=next((m for m,v in S['m'].items() if any(u.contains(Point(9560,7360.6)) for u in v)),None)
        if m is not None: t=[u for u in S['m'][m] if u.distance(g)<.2];o=[u for k,v in S['m'].items() if k!=m for u in v if u.distance(g)<.2];g2=g.difference(unary_union(o)) if o else g;U=_pg(unary_union([u.buffer(.03) for u in t]+[g2.buffer(.03)]).buffer(-.03));i={id(u) for u in t};S['m'][m][:]=[u for u in S['m'][m] if id(u) not in i]+U;_Q28['yard road joined']+=1
        LN[:]=[q for l in LN for q in([l] if l['k'] not in _WALLS+('swale',) or not l['l'].intersects(g.buffer(1)) else [dict(l,l=u) for u in _ln(l['l'].difference(g.buffer(1)),1.5)])];PT[:]=[p for p in PT if not g.buffer(1).contains(Point(p[1:3])) or str(p[0]).startswith('zeb')]
    a=next((r for r in RD if r.get('n')=='湖边木道' and r['l'].distance(Point(5778,5541))<1 and r['l'].length<60),None)   # the boardwalk ran round a house on the water
    if a:
        r=next((r for r in RD if r is not a and r['c']=='path' and r['l'].distance(Point(a['l'].coords[0][:2]))<1.5 and r['l'].distance(Point(5757,5526))<6),None);
        if r:
            C=[p[:2] for p in r['l'].coords];C=C if C[0][0]<C[-1][0] else C[::-1];l=LineString(C);k=l.project(Point(5756,5525.5));n=[(5761,5532.5),(5769,5538.5),(5778,5541)];gone=unary_union([substring(l,k+1,l.length),a['l']])
            _clip28(gone.buffer(1.9),('f','pa'));h=substring(l,0,k);r['l']=LineString(list(h.coords)+n);z=gone.buffer(2);q=[(b,t) for b,t in zip(r.get('br') or [],(list(r.get('bt') or [])+[0]*99)) if b.intersection(z).length<b.length*.5];r['br']=[b for b,_ in q];r['bt']=[t for _,t in q];_gone28(a);_way28(LineString([h.coords[-1]]+n),3.);_Q28['boardwalk past the house']+=1
    A=_rd28((22062.7,6246.5),(21780,6030));B=_rd28((22089.3,6311.1),(21780,6030))
    if A and B:
        C=[p[:2] for p in B['l'].coords];C=C if math.dist(C[-1],(21780,6030))<2 else C[::-1];i=next((i for i in range(len(C)-1,-1,-1) if A['l'].distance(Point(C[i]))>16),None)
        if i: q=A['l'].interpolate(A['l'].project(Point(C[i]))-14 if A['l'].project(Point(C[i]))>A['l'].length/2 else A['l'].project(Point(C[i]))+14);gone=substring(B['l'],*sorted((B['l'].project(Point(C[i])),B['l'].project(Point(21780,6030)))));_clip28(gone.buffer(1.4).difference(A['l'].buffer(1.3)),('f','pa'));B['l']=LineString(C[:i+1]+[(q.x,q.y)]);_way28(LineString([C[i],(q.x,q.y)]),1.8);_Q28['double way ended']+=1
    A=next((r for r in RD if r.get('n')=='四条四巷' and r['l'].distance(Point(24690,6563))<8),None);B=_rd28((24600.8,6561.6),(24720.8,6561.2))
    if A and B:
        k=_ln(B['l'].difference(A['l'].buffer(7.5)),4);k=max(k,key=lambda u:u.length) if k else None
        if k is not None: gone=B['l'].difference(k.buffer(.1));_clip28(gone.buffer(2.2).difference(A['l'].buffer(2.2)),('f','pa'));e=min((k.coords[0],k.coords[-1]),key=lambda u:A['l'].distance(Point(u)));q=A['l'].interpolate(A['l'].project(Point(e)));C=[u[:2] for u in k.coords];C=C if C[-1]==e[:2] else C[::-1];B['l']=LineString(C+[(q.x,q.y)]);_way28(LineString([C[-1],(q.x,q.y)]),3.);_Q28['double way ended']+=1
    _l=_drop28((26117.1,6889.2),(26134.5,6875.6),'alley')
    if _l is not None: _clip28(_l.buffer(2),('f','pa'))
    r=_rd28((13830.4,10710.3),(13800.7,10654.2),c='alley');t=_rd28((13816.1,10627.6),(13830.4,10710.3),c='track')
    if r and t: C=[p[:2] for p in r['l'].coords];C=C if C[0][1]<C[-1][1] else C[::-1];C=[p for p in C if p[1]<10669];y=next(t['l'].interpolate(s) for s in range(0,90) if t['l'].interpolate(s).y>10677) if t['l'].coords[0][1]<t['l'].coords[-1][1] else Point(13819.3,10677);_clip28(r['l'].buffer(1.9).intersection(Point(13822,10693).buffer(26)).difference(Point(13808,10668).buffer(3)),('f','pa'));r['l']=LineString(C+[(y.x,y.y)]);r['br']=[];r['bt']=[];_way28(LineString([C[-1],(y.x,y.y)]),3.);_Q28['two bridges made one']+=1
    r=_rd28((8806,7209.8),(8724.3,7246.1))
    if r: C=[p[:2] for p in r['l'].coords];C=C if C[0][0]>C[-1][0] else C[::-1];C=[p for p in C if p[0]>8745];n=[(8743,7255.5),(8739.4,7265)];_clip28(r['l'].buffer(1.6).intersection(Point(8733,7250).buffer(11)),('f','pa'));r['l']=LineString(C+n);r['br']=[];r['bt']=[];_way28(LineString([C[-1]]+n),2.4);_Q28['two bridges made one']+=1
    M=unary_union([g for v in list(S['m'].values())+[S['w']] for g in v if g.distance(Point(8330,7770))<45])
    for r in RD:                                              # the boardwalk stops at the road
        if r.get('n')=='芦苇栈道' and r['l'].distance(Point(8330,7768))<30:
            q=_ln(r['l'].difference(M.buffer(-.4)),4)
            if q: r['l']=max(q,key=lambda u:u.length);r['br']=[u for b in r.get('br') or [] for u in _ln(b.difference(M),1)];_Q28['boardwalk ends at the road']+=1
    _clip28(M,('f','pa'));t=next((r for r in RD if r.get('n')=='湖边小路' and r['l'].distance(Point(8727,7248))<2),None)
    if t: q=_ln(t['l'].intersection(Point(8733,7250).buffer(12)).difference(unary_union([b.buffer(.5) for b in t.get('br') or []]+[Point(0,0).buffer(1)])),1);[_way28(u,t['w']) for u in q]
    _nozeb(10988,10696,3);_nozeb(20852,12714,3)
    for a in AR:
        if a['k']=='pkwalk' and a['g'].distance(Point(5825,8941))<4 and a['g'].area<200: a['g']=unary_union([a['g'],LineString([(5824,8938),(5819.5,8930),(5818.6,8921.5)]).buffer(1.)]);_Q28['park path to the pond']+=1;break
def _rails28():                                               # a railway crosses even a small brook on a bridge
    G=[u for a in AR if a['k'] in('water','canalw') for u in getattr(a['g'],'geoms',[a['g']])];T=STRtree(G)
    for r in W['rails']:
        l=r['l'];ex=[u.buffer(3) for k in('br','tn') for u in r.get(k) or []];d=l.difference(unary_union(ex)) if ex else l;X=[]
        for i in T.query(d,predicate='intersects'):
            for q in _ln(d.intersection(G[int(i)]),1.2):
                if q.length<60: a,b=sorted((l.project(Point(q.coords[0])),l.project(Point(q.coords[-1]))));X.append([max(0,a-4.5),min(l.length,b+4.5)])
        if not X: continue
        X.sort();O=[X[0]]
        for a,b in X[1:]:
            if a-O[-1][1]<10: O[-1][1]=max(b,O[-1][1])
            else: O.append([a,b])
        N=[substring(l,a,b) for a,b in O];r['br']=sorted(list(r.get('br') or [])+N,key=lambda u:l.project(u.interpolate(.5,normalized=True)));z=unary_union([u.buffer(1) for u in N]);_Q28['rail bridge over a brook']+=len(N);print('rail over brook',[[round(v) for v in u.centroid.coords[0]] for u in N])
        for k in('cu','bk'):
            if r.get(k): r[k]=[u for g in r[k] for u in(_ln(g.difference(z),9) if g.intersects(z) else [g])]
for _f in(_rails28,_bridges28,_lilies28,_single28,_bits28,_strips28):
    _t0=__import__('time').time()
    try: _f()
    except Exception as _e: import traceback;print('list28 failed',_f.__name__,traceback.format_exc()[-500:])
    print(_f.__name__,round(__import__('time').time()-_t0,1),flush=True)
print('list28',dict(_Q28))

# the through road keeps one paving across a junction: no tongue of the side road's surface reaches into it
_Q36=_c28.Counter()
def _tongue36(dry=False):
    U=[(m,g) for m,v in S['m'].items() for g in v];T=STRtree([g for _,g in U]);out=[];CL=dict(hw=4,main=4,rural=3,street=2)
    def mat(q):
        j=T.query(q,predicate='within');return U[int(j[0])][0] if len(j) else None
    for r in RD:
        if r['c'] not in CL or r.get('hwy') or r['l'].length<20: continue
        l=r['l'];w=r['w']/2-.15;j=T.query(l.buffer(w,cap_style=2),predicate='intersects')
        if len({U[int(i)][0] for i in j})<2: continue
        for i in j:
            m,g=U[int(i)];ov=g.intersection(l.buffer(w,cap_style=2))
            for u in _pg(ov,1.2):
                if u.area>90: continue
                P=[l.project(Point(c)) for c in u.exterior.coords];a,b=min(P),max(P)
                if b-a>16 or a<4 or b>l.length-4: continue
                A,B=mat(l.interpolate(a-2.5)),mat(l.interpolate(b+2.5))
                if A is None or A!=B or A==m: continue
                out.append((A,m,int(i),u))
    print('tongues',len(out),[(round(u.centroid.x),round(u.centroid.y),round(u.area),m,A) for A,m,i,u in out][:60])
    if dry: return out
    D=_c28.defaultdict(list);N=_c28.defaultdict(list)
    for A,m,i,u in out: D[i].append(u);N[A].append(u)
    X=_c28.defaultdict(list)
    for i,(m,g) in enumerate(U):
        if i in D: X[m]+=_pg(g.difference(unary_union(D[i]).buffer(.02)),.6)
        else: X[m].append(g)
    for A,us in N.items():
        V=unary_union(us);t=[g for g in X[A] if g.distance(V)<.1];k={id(g) for g in t};X[A]=[g for g in X[A] if id(g) not in k]+_pg(unary_union([g.buffer(.04) for g in t]+[u.buffer(.04) for u in us]).buffer(-.04))
    for m in list(S['m']): S['m'][m][:]=X[m]
    _Q36['tongue in the through road']+=len(out)
    BO=unary_union([u.buffer(1.2) for *_,u in out]) if out else None
    if BO is not None:
        z=[g for g in _pg(BO)];ZT=STRtree(z)
        n=len(S['bo']);S['bo'][:]=[b for b in S['bo'] if not any(z[int(i)].intersection(b).length>.6*b.length for i in ZT.query(b,predicate='intersects'))];_Q36['band of the tongue']+=n-len(S['bo'])
def _crumb36():                                               # crumbs of another surface, and stubs that hang on one road only, take the surface of the road they lie in
    for turn in range(2):
        U=[(m,g) for m,v in S['m'].items() for g in v];T=STRtree([g for _,g in U]);to={};n=0
        for i,(m,g) in enumerate(U):
            if g.area>75: continue
            nb=[(U[int(j)][1].buffer(.1).intersection(g.boundary).length,int(j)) for j in T.query(g,predicate='dwithin',distance=.1) if int(j)!=i and U[int(j)][1].area>g.area]
            nb=[z for z in nb if z[0]>.3]
            if not nb: continue
            per=g.length;ln,j=max(nb);M_={U[k][0] for _,k in nb}
            if g.area<=8 or (m not in M_ and ln>.42*per and not any(z[0]>.1*per for z in nb if z[1]!=j)):
                to[i]=j;n+=U[j][0]!=m
        def root(i):
            c=0
            while i in to and c<30: i=to[i];c+=1
            return i
        G=_c28.defaultdict(list)
        for i in to: G[root(i)].append(i)
        X=_c28.defaultdict(list)
        for i,(m,g) in enumerate(U):
            if i in to: continue
            X[m]+=_pg(unary_union([g.buffer(.05)]+[U[k][1].buffer(.05) for k in G[i]]).buffer(-.05),.2) if i in G else [g]
        for m in list(S['m']): S['m'][m][:]=X[m]
        _Q36['crumbs']+=len(to);_Q36['crumbs of another surface']+=n
def _bands36():                                               # a band with one paving round it goes; a loose bit of a band goes
    U=[(m,g) for m,v in S['m'].items() for g in v];T=STRtree([g for _,g in U]);out=set()
    for i,b in enumerate(S['bo']):
        if b.length>16: continue
        l=b.interpolate(.5,normalized=True);c=b.coords;h=math.dist(c[0][:2],c[-1][:2]) or 1;t=((c[-1][0]-c[0][0])/h,(c[-1][1]-c[0][1])/h);q=[Point(l.x-t[1]*e,l.y+t[0]*e) for e in(1.3,-1.3)];m=[]
        for p in q: j=T.query(p,predicate='within');m.append(U[int(j[0])][0] if len(j) else None)
        if m[0]==m[1]: out.add(i)
    S['bo'][:]=[b for i,b in enumerate(S['bo']) if i not in out];_Q36['band with one paving']+=len(out)
for _f in(_crumb36,_bands36):
    try: _f()
    except Exception as _e: import traceback;print('list36 failed',traceback.format_exc()[-600:])
try: _tongue36()
except Exception as _e: import traceback;print('list36 failed',traceback.format_exc()[-600:])
print('list36',dict(_Q36))

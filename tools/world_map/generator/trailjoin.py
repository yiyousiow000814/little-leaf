# where footways meet and end: no two ways side by side to the same place, one kind of way per stretch, room beside a house corner, a clean edge where a way enters a yard, and a way to every station and sight. exec'd in joints.py after straighten.py
_jn=collections.Counter();_jlog=[];_FT=('path','trail','track','steps','alley');_jh=[b['g'] for b in BL if b['k'] not in('arcade','canopy','footbridge')];_jht=STRtree(_jh)
_live=lambda:[r for r in RD if r['c']!='ghost' and r['l'].length>.5]
# 1. two footways between the same two places
F_=[r for r in RD if r['c'] in _FT and r['l'].length>15];T_=STRtree([r['l'] for r in F_]);_gone=set()
for i,r in enumerate(F_):
    if i in _gone: continue
    for j in T_.query(r['l'],predicate='dwithin',distance=14):
        o=F_[j]
        if j<=i or j in _gone or i in _gone: continue
        a,b=(r,o) if r['l'].length<=o['l'].length else (o,r)
        if a['l'].length>b['l'].length*1.05+5: continue
        A=[Point(c) for c in(a['l'].coords[0],a['l'].coords[-1])]
        if max(b['l'].distance(p) for p in A)>13 or max(b['l'].distance(a['l'].interpolate(t,normalized=True)) for t in(.15,.3,.5,.7,.85))>13 or a['l'].length<b['l'].length*.55: continue
        if a['l'].length<18 : continue
        # the one that ends free of a house stays; its loose end reaches the other's goal
        k,x=(o,i) if (not r.get('n') and o.get('n')) or (bool(r.get('n'))==bool(o.get('n')) and sum(1 for c in(r['l'].coords[0],r['l'].coords[-1]) if len(_jht.query(Point(c),predicate='intersects')))>sum(1 for c in(o['l'].coords[0],o['l'].coords[-1]) if len(_jht.query(Point(c),predicate='intersects')))) else (r,j)
        _gone.add(x);_jn['second way to the same place gone']+=1;_jlog.append(('double way',F_[x]['c'],F_[x].get('n'),*[round(v) for v in F_[x]['l'].centroid.coords[0]],round(F_[x]['l'].length)))
_gx={id(F_[i]) for i in _gone};RD[:]=[r for r in RD if id(r) not in _gx]
# 2. a short stub that carries on where another way stops is the same way
V_=_live();E_=collections.defaultdict(list)
for i,r in enumerate(V_):
    for e in(0,-1): E_[tuple(round(v/1.5) for v in r['l'].coords[e])].append((i,e))
def _at(p):
    k=tuple(round(v/1.5) for v in p);return {q for a in(-1,0,1) for b in(-1,0,1) for q in E_.get((k[0]+a,k[1]+b),()) if math.dist(V_[q[0]]['l'].coords[q[1]],p)<1.6}
_vt=STRtree([r['l'] for r in V_])
for i,r in enumerate(V_):
    if r['c'] not in('path','trail','track') or r['l'].length>45: continue
    for e in(0,-1):
        q=[z for z in _at(r['l'].coords[e]) if z[0]!=i]
        if len(q)!=1 or len(_vt.query(Point(r['l'].coords[e]),predicate='dwithin',distance=1.6))>2: continue
        o=V_[q[0][0]]
        if o['c'] in _FT and o['c']!=r['c'] and o['l'].length>r['l'].length: _jn['stub made like the way it carries on']+=1;_jlog.append(('stub',r['c'],o['c'],*[round(v) for v in r['l'].coords[e]]));r['c']=o['c'];r['w']=o['w'];break
# 3. room beside a house corner, for ways that only pass
for r in V_:
    if r['c'] not in('path','trail','track','lane') or r['l'].length<8 or r.get('tn'): continue
    w=r['w']/2;l=r['l'];hit=False
    for i in _jht.query(l,predicate='dwithin',distance=w+.7):
        h=_jh[i];d=l.distance(h);q=shapely.shortest_line(l,h);s=l.project(Point(q.coords[0]))
        if d>=w+.7 or s<w+5 or s>l.length-w-5 or d<.05: continue
        u=np.array(q.coords[0])-np.array(q.coords[-1]);m=np.hypot(*u);u=u/max(m,.01)*(w+1.1-d);n=max(6,int(l.length/2.5));P=np.array([l.interpolate(k/n,normalized=True).coords[0] for k in range(n+1)]);S=np.linspace(0,l.length,n+1);f=np.exp(-((S-s)/7.)**2)*np.clip(np.minimum(S,l.length-S)/5,0,1);P2=P+u*f[:,None];g=LineString(P2).simplify(.1)
        if any(_jh[j].distance(g)<min(w+.3,_jh[j].distance(l)) for j in _jht.query(g,predicate='dwithin',distance=w+.3)): continue
        l=g;hit=True
    if hit: r['l']=l;_jn['moved away from a house corner']+=1;_jlog.append(('corner',r['c'],*[round(v) for v in l.centroid.coords[0]]))
# 4. a way stops at the edge of the yard it leads to, and does not lie on it
_yk=('gravelc','gravel','deck','court','court_d','plaza','plaza_d','yard','boardwalk','sandlot','platform','slab','terrace','snowlot','jdeck');_yg=[a['g'] for a in AR if a['k'] in _yk and a['g'].area<20000];_yt9=STRtree(_yg);_ends=[Point(r['l'].coords[e]) for r in V_ for e in(0,-1)];_et=STRtree(_ends);V_=_live();_vt=STRtree([r['l'] for r in V_])
for r in V_:
    if r['c'] not in _FT or r['l'].length<6: continue
    for e in(0,-1):
        p=Point(r['l'].coords[e]);q=[i for i in _yt9.query(p,predicate='intersects') if _yg[i].boundary.distance(p)>.6]
        if not q or len(_vt.query(p,predicate='dwithin',distance=2.2))>1: continue
        y=max((_yg[i] for i in q),key=lambda g:g.area);x=r['l'].difference(y);x=max((u for u in getattr(x,'geoms',[x]) if u.geom_type=='LineString'),key=lambda u:u.length,default=None)
        if x is None or x.length<4 or x.length<r['l'].length*.35: continue
        # another way still hangs on the part that lies inside
        if any(V_[j] is not r and V_[j]['l'].distance(r['l'].difference(x.buffer(.5)))<1.5 for j in _vt.query(r['l'],predicate='dwithin',distance=1.5)): continue
        g=x if e==0 else x;r['l']=g;_jn['way stops at the edge of the yard']+=1
# 5. a way to every station, pier and sight
def _reach(goals,why,R=420):
    V=_live();n=len(V);L=[r['l'] for r in V];T=STRtree(L);P=list(range(n))
    def f(i):
        while P[i]!=i: P[i]=P[P[i]];i=P[i]
        return i
    Y=[a['g'] for a in AR if a['k'] in SOLID and a['g'].area<60000];YT=STRtree(Y)
    for i,l in enumerate(L):
        for j in T.query(l,predicate='dwithin',distance=2.4):
            if j>i: P[f(i)]=f(int(j))
    for y in Y:
        q=T.query(y,predicate='dwithin',distance=2.)
        for a in q[1:]: P[f(int(a))]=f(int(q[0]))
    size=collections.Counter()
    for i in range(n): size[f(i)]+=L[i].length
    good={k for k,v in size.items() if v>1500};G=[i for i in range(n) if f(i) in good and V[i]['c'] not in('hw','ramp') or f(i) in good and V[i]['c']=='hw' and not V[i].get('hwy')];GT=STRtree([L[i] for i in G]);o=[]
    for name,x,y in goals:
        p=Point(x,y);yard=[Y[i] for i in YT.query(p,predicate='dwithin',distance=4)];h=[_jh[i] for i in _jht.query(p,predicate='dwithin',distance=6)];S=unary_union([p.buffer(3)]+yard+h);d=min((L[G[i]].distance(S) for i in GT.query(S,predicate='dwithin',distance=16) if L[G[i]].distance(S)<V[G[i]]['w']/2+(7.5 if V[G[i]]['c'] in('main','street') else 4)),default=None)
        if d is not None: continue
        o.append((name,x,y,S,G,GT,L))
    return o
_want=[(p['n'],p['x'],p['y']) for p in W['pois'] if p.get('i') not in('drop','wave','leaf9') and math.dist((p['x'],p['y']),(8300,2500))>700]
_first=_reach(_want,'');_jn['sights and stations without a way']=len(_first);_still=[]
for name,x,y,S,G,GT,L in _first:
    c=sorted(((L[G[i]].distance(S),G[i]) for i in GT.query(S,predicate='dwithin',distance=420)),key=lambda v:v[0])[:9];done=0
    for d,i in c:
        a,b=shapely.shortest_line(S,L[i]).coords
        l=route(a,b,3,m=70)
        if l is None or l.length>d*2.6+40: l=route(a,b,2,m=110,G=1.5)
        if (l is None or l.length>d*3+60) and d<60:
            l=LineString([a,b]) if d>.6 else None
            if l is None or any(_jh[k].intersection(l.buffer(1)).area>.4 and _jh[k].distance(Point(a))>.5 for k in _jht.query(l.buffer(1),predicate='intersects')) or len(_BWT.query(l.buffer(1),predicate='intersects')): l=None
        if l is None: continue
        x_=l.difference(S.buffer(-.4));l=max((u for u in getattr(x_,'geoms',[x_]) if u.geom_type=='LineString'),key=lambda u:u.length,default=l);r=way('trail' if any(q['l'] is L[i] and q['c']=='trail' for q in RD) else 'path',l);r['w']=3.;_jn['way built to it']+=1;_jlog.append(('new way',name,round(x),round(y),round(l.length)));done=1;break
    if not done: _still.append((name,round(x),round(y),round(c[0][0]) if c else None))
# 6. fences: none runs into a house or leaves a crumb behind it
_fo=[]
for l in LN:
    if l['k'] in('fence','lowwall','whitewall','stonewall','hedge','wall2','mudwall','adobewall') and not l['l'].is_empty:
        q=[_jh[i] for i in _jht.query(l['l'],predicate='intersects')]
        x=l['l'].difference(unary_union(q).buffer(.12)) if q else l['l'];ps=[u for u in getattr(x,'geoms',[x]) if u.geom_type=='LineString']
        if q: _jn['fence that ran into a house']+=1
        for u in ps:
            if u.length<3.2 and l['l'].length>u.length+.5: _jn['crumb of a fence gone']+=1;continue
            _fo.append({**l,'l':u})
        continue
    _fo.append(l)
LN[:]=_fo
print('ways that meet and end',dict(_jn));print('still without a way',len(_still),_still);json.dump(dict(log=_jlog,still=_still),open('/tmp/h/trailjoin.json','w'),ensure_ascii=False)

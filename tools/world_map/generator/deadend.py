# streets that stop a stone's throw from the next street although the way round is long, and field tracks that end at a hedge: both go on to the next way. exec'd in joints.py after linkup.py (needs route, way, _net, _clear, _open)
import heapq
_dk=collections.Counter();_dlog=[]
def _graph():
    V=[r for r in RD if r['c'] not in('ghost','steps','trail') and r['l'].length>.5 and not r.get('hwy')];L=[r['l'] for r in V];T=STRtree(L);S=[{0.,l.length} for l in L];K=[]
    for i,l in enumerate(L):
        for e in(0,-1):
            p=Point(l.coords[e]);s=0. if e==0 else l.length
            for j in T.query(p,predicate='dwithin',distance=2.6):
                if j!=i: u=round(L[j].project(p),1);S[j].add(u);K.append(((i,s),(int(j),u)))
    A=collections.defaultdict(list)
    for i,s in enumerate(S):
        s=sorted(s)
        for a,b in zip(s,s[1:]): A[(i,a)].append((b-a,(i,b)));A[(i,b)].append((b-a,(i,a)))
    for a,b in K: A[a].append((0.,b));A[b].append((0.,a))
    return V,L,T,S,A
def _walk_(A,a,lim):
    D={a:0.};q=[(0.,a)]
    while q:
        d,n=heapq.heappop(q)
        if d>D.get(n,9e9) or d>lim: continue
        for w,m in A[n]:
            if d+w<D.get(m,9e9): D[m]=d+w;heapq.heappush(q,(d+w,m))
    return D
for _rnd in(0,1):
    V,L,T,S,A=_graph();E=[]
    for i,r in enumerate(V):
        if r['c'] not in('lane','street','rural','track') or r.get('tn') or r['l'].length<14: continue
        for e in(0,-1):
            p=Point(L[i].coords[e])
            if sum(1 for j in T.query(p,predicate='dwithin',distance=2.6) if j!=i)==0: E.append((i,e,p))
    for i,e,p in E:
        r=V[i];tk=r['c']=='track';far=165 if tk else 95;l=L[i];n=l.length;a,b=(l.interpolate(min(7,n*.6)),p) if e==0 else (l.interpolate(max(0,n-7)),p);d0=math.atan2(b.y-a.y,b.x-a.x);D=_walk_(A,(i,0. if e==0 else n),900.);c=[]
        for j in T.query(p,predicate='dwithin',distance=far):
            o=V[j]
            if j==i or o['c'] in('ramp','ped','alley') or o['c']=='path' and not tk or o.get('tn'): continue
            z=shapely.shortest_line(p,L[j]);q=z.coords[-1];u=L[j].project(Point(q));t=abs((math.atan2(q[1]-p.y,q[0]-p.x)-d0+math.pi)%math.tau-math.pi)
            if t>(1.5 if tk else 1.25) or z.length<3: continue
            nd=min((D[(j,s)]+abs(s-u) for s in S[j] if (j,s) in D),default=2000.)
            if nd<(z.length*2.6+60 if tk else z.length*3.2+110): continue
            c.append((z.length*(1+.25*t)*(1.35 if o['c']=='path' else 1),j,q,z.length))
        for w_,j,q,d in sorted(c)[:4]:
            w=min(r['w'],4.6);g=LineString([p,((p.x+q[0])/2,(p.y+q[1])/2),q]) if d<24 else None
            if g is None or not _clear(g,w): g=route((p.x,p.y),q,min(w,4),m=45)
            if g is None or g.length>d*1.55+14: continue
            if any(k['l'].crosses(g) for k in(V[m] for m in T.query(g,predicate='intersects')) if k is not r and k is not V[j] and k['c'] in('hw','main')): continue
            if any(a_['g'].intersection(g).length>6 for a_ in AR if a_['k'] in('garden','jgarden','court','court_d','yard','plaza','schoolyard','parking') and a_['g'].intersects(g)): continue
            x=way(r['c'],g,r.get('n'));x['w']=r['w'];_open((p.x,p.y),w);_open(q,w);_dk[('field track' if tk else 'street')+' carried on']+=1;_dlog.append((r['c'],r.get('n'),round(p.x),round(p.y),round(g.length)));break
        else: _dk['stays, '+r['c']]+=1
print('dead ends',dict(_dk),_dlog);json.dump(_dlog,open('/tmp/h/deadend.json','w'),ensure_ascii=False)

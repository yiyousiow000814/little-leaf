# seventh round: a way on for people from the end of a street, paths between the ponds of a water works
_n7=collections.Counter();_l7=[]
@fix(93)
def _():
    V=[r for r in RD if r['c'] in CAR+('path','ped','alley','trail') and not r.get('hwy') and r['c']!='ramp' and r['l'].length>5];L=[r['l'] for r in V];T=STRtree(L);G=[b['g'].buffer(1.9) for b in BL]+[a['g'].buffer(.6) for a in AR if a['k'] in('water','canalw','moat','pool','paddy','paddyw','paddyg','court','court_d','asphalt','gravelc','schoolyard','veg','garden','jgarden','leachpond2','pit','quarry','parking','platform')]+WG;GT=STRtree(G);RT=STRtree([q['l'] for q in W['rails']])
    J=collections.defaultdict(list);key=lambda p:(round(p[0]/3),round(p[1]/3))
    def near(p,q,lim):                                    # is there already a way of this length?
        import heapq
        S=[(0.,int(i),L[i].project(Point(p))) for i in T.query(Point(p),predicate='dwithin',distance=2.5)];D={};H=list(S);heapq.heapify(H);Q=Point(q)
        while H:
            d,i,s=heapq.heappop(H)
            if d>lim: return False
            if D.get((i,round(s/6)),9e9)<=d: continue
            D[(i,round(s/6))]=d
            if L[i].distance(Q)<2.5 and d+abs(L[i].project(Q)-s)<lim: return True
            for j in T.query(L[i],predicate='dwithin',distance=2.5):
                if j!=i:
                    a=shapely.shortest_line(L[i],L[j]).coords;t=L[i].project(Point(a[0]));heapq.heappush(H,(d+abs(t-s)+1,int(j),L[j].project(Point(a[1]))))
        return False
    for i,r in enumerate(list(V)):
        if r['c'] not in('street','lane') or r['l'].length<35: continue
        for e in(0,-1):
            p=r['l'].coords[e];P=Point(p)
            if len(T.query(P,predicate='dwithin',distance=4))>1: continue
            best=None
            for j in T.query(P,predicate='dwithin',distance=95):
                if j==i or V[j].get('tn') or V[j].get('br'): continue
                q=shapely.shortest_line(P,L[j]).coords[1];l=LineString([p,q]);d=l.length
                if d<14 or best and d>best[0]: continue
                b=l.buffer(1.7)
                if len(GT.query(b,predicate='intersects')) or len(RT.query(l,predicate='dwithin',distance=6)): continue
                best=(d,q,l)
            if best and not near(p,best[1],best[0]*3+60):
                a,q=p,best[1];d=best[0];nx,ny=-(q[1]-a[1])/d,(q[0]-a[0])/d;m=((a[0]+q[0])/2+nx*d*.06,(a[1]+q[1])/2+ny*d*.06);rd('path',[a,m,q],None,3.);nopt(LineString([a,m,q]).buffer(2.2),('lamp',));_n7['a path on from the end of a street']+=1;_l7.append((round(p[0]),round(p[1]),round(d)))
@fix(62)
def _():
    P=Point(25835,10379);C=[]
    for r in RD:
        if r['c'] in CAR+('path','ped','trail') and not r.get('hwy') and not r.get('tn') and not r.get('br') and 5<r['l'].distance(P)<420:
            for t in np.arange(0,r['l'].length,9):
                q=r['l'].interpolate(t)
                if q.distance(P)<420: C.append((q.distance(P),q))
    C.sort(key=lambda v:v[0]);B=STRtree([b['g'].buffer(2.2) for b in BL]+WG);RT=STRtree([q['l'] for q in W['rails']])
    q=next(q for d,q in C if not len(RT.query(LineString([P,q]),predicate='intersects')) and all(B.geometries[k].contains(P) or B.geometries[k].distance(P)<3 for k in B.query(LineString([P,q]),predicate='intersects')))
    l=LineString([(25829,10379),(25835,10379),(q.x,q.y)]);print('east exit',round(l.length));rd('path',l,'中央站东口小路',3.2);nopt(l.buffer(2.4))
@fix(79)
def _():
    G=[a for a in AR if a['k']=='leachpond2'];B=STRtree([b['g'] for b in BL]);n=0
    for a in G:
        g=a['g'];i=B.query_nearest(g,all_matches=False);h=BL[int(i[0] if hasattr(i,'__len__') else i)]['g']
        if h.distance(g)>38: continue
        w=min((b['g'] for b in AR if b['k']=='water' and 120<b['g'].area<1600 and b['g'].distance(g)<70),key=lambda u:u.distance(g),default=None);R1=g.buffer(1.9)
        def way7(u,v):
            s=shapely.shortest_line(u,v)
            if s.length>1.5: ar('pkwalk',s.buffer(.9,cap_style=2),pri=2.4)
        ar('pkwalk',R1.difference(g.buffer(.5)),pri=2.3);way7(h,g)
        if w is not None: way7(g,w)
        c=min((r for r in RD if r['c'] in CAR+FOOT and not r.get('tn')),key=lambda r:r['l'].distance(h));d=c['l'].distance(h)
        if 3<d<170:
            q=shapely.shortest_line(h,c['l'])
            if not any(k!=h and k.intersects(q.buffer(1.5)) for k in(B.geometries[j] for j in B.query(q.buffer(1.5)))) and not any(z.intersects(q) for z in(g,w) if z is not None): rd('path',q,None,3.);n+=1
    _n7['way to the ponds']=n
print('sitefix7',len(_fx),dict(_n7),_l7[:60],flush=True)

exec(open('/tmp/h/marksite.py').read())   # town gates and petrol stations
exec(open('/tmp/h/sitefix8.py').read())

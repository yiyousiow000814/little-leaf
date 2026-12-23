# tea country: garden blocks laid over the slope, hedges that follow the contour lines, pickers' paths between the blocks
from shapely.ops import voronoi_diagram
import heapq
from skimage import measure as _ms
_HT=ndi.gaussian_filter(H,2.6);road_index();TEA=[]
def _sq(P,l,m=5): return [u for u in getattr(P,'geoms',[P]) if u.geom_type=='Polygon' and u.area>l]
def tea(cx,cy,rx,ry,seed,cell=92,smin=.045,smax=.62):
    r=rng_(seed);Z0=Polygon([(cx+rx*(1+.16*math.sin(3*t+seed)+.10*math.sin(5*t+1))*math.cos(t),cy+ry*(1+.14*math.sin(2*t+seed)+.10*math.sin(4*t))*math.sin(t)) for t in np.linspace(0,6.283,80)[:-1]])
    ob=unary_union([b['g'].buffer(9) for b in blds if b['g'].distance(Z0)<20]+[q['l'].buffer(q['w']/2+2.6) for q in roads if q['l'].intersects(Z0)]+[q['l'].buffer(9) for q in rails if q['l'].intersects(Z0)]+[a['g'].buffer(3) for a in areas if a['k'] not in('urban',) and a['g'].intersects(Z0)]+[g for g in RES if g.intersects(Z0)]+[WATER.intersection(Z0.buffer(60)).buffer(14)]+[p.hull.buffer(16) for p in PL.values()])
    P=[Point(cx-rx*1.3+i*cell+r.uniform(-.38,.38)*cell,cy-ry*1.3+j*cell*.8+r.uniform(-.34,.34)*cell) for i in range(int(rx*2.6/cell)+1) for j in range(int(ry*2.6/cell/.8)+1)]
    cells=[];edge=[]
    for v in voronoi_diagram(MultiPoint(P)).geoms:
        c=v.centroid
        if not Z0.contains(c) or not LP.contains(c) or _des0(c.x,c.y)>.5: continue
        s=np.mean([slp(c.x+a,c.y+b) for a in(-25,0,25) for b in(-25,0,25)])
        if smin<s<smax: cells.append((v,s,c,r.random()<.045));edge.append(v.exterior)
    # pickers' paths: from the road to a few far corners, sharing their way, drawn as soft bends
    from shapely.ops import linemerge
    adj=defaultdict(set)
    for v,_,_,_ in cells:
        co=[tuple(round(z) for z in q) for q in v.exterior.coords]
        for p,q in zip(co,co[1:]):
            l=LineString([p,q]) if p!=q else None
            if l is None or l.intersects(_bu(l)) or not LP.contains(l) or WP.intersects(l) or max(slp(*p),slp(*q))>.75: continue
            adj[p].add(q);adj[q].add(p)
    own=[q['l'] for q in roads if q['l'].intersects(Z0.buffer(60)) and q['c'] in('hw','rural','lane','street')];ot=STRtree(own);dn=lambda a:min(own[i].distance(Point(a)) for i in ot.query_nearest(Point(a)))
    D={};prev={};h_=[];nn=sorted(adj,key=dn)[:4]
    for a in nn: D[a]=dn(a)*2;heapq.heappush(h_,(D[a],a))
    while h_:
        d,a=heapq.heappop(h_)
        if d>D[a]: continue
        for b in adj[a]:
            e=d+math.dist(a,b)*(1+3*abs(hz(*a)-hz(*b))/max(9,math.dist(a,b)))
            if e<D.get(b,1e12): D[b]=e;prev[b]=a;heapq.heappush(h_,(e,b))
    far=[];seen=set(nn)
    for a in sorted(D,key=lambda a:-hz(*a)*.5-D[a]*.05):
        if len(far)<(16 if rx>500 else 8) and all(math.dist(a,b)>max(rx,ry)*.30 for b in far): far.append(a)
    sg=set()
    for a in far:
        while a in prev: seen.add(a);sg.add(tuple(sorted((a,prev[a]))));a=prev[a]
        seen.add(a)
    m=linemerge([LineString(e) for e in sg]);k=0;PT=[]
    for a in nn:
        if any(a in e for e in sg): i=ot.query_nearest(Point(a))[0];p=own[i].interpolate(own[i].project(Point(a)));PT.append(([(p.x,p.y),a]))
    for u in getattr(m,'geoms',[m]): PT.append(list(u.coords))
    for co in PT:
        for _ in range(3): co=[co[0]]+[(p[0]*w+q[0]*(1-w),p[1]*w+q[1]*(1-w)) for p,q in zip(co,co[1:]) for w in(.75,.25)]+[co[-1]] if len(co)>2 else co
        l=LineString(co);up=abs(hz(*co[0])-hz(*co[-1]))/max(1,l.length)
        if l.length<8 or l.intersects(_bu(l)): continue
        roads.append(dict(c='steps' if up>.2 else 'path',n=None,l=l,w=2.4 if up>.2 else 2.2,isl=2,br=[],tn=[]));k+=1;PT[k-1:k]=[co]
    pb=unary_union([LineString(c).buffer(2.6) for c in PT]);n=0;L=0
    body=unary_union([v.buffer(.6) for v,_,_,gap in cells if not gap]).buffer(14).buffer(-30).buffer(16).intersection(Z0.buffer(-20).buffer(20)).difference(ob).difference(pb).intersection(LAND.buffer(-40))
    body=[g for g in _sq(body.buffer(-1.5).buffer(1.5),1200)]
    for g in body: area('teab',g.simplify(.5));TEA.append(g);n+=1
    bt_=STRtree(body)
    for v,s,c,gap in cells:
        if gap:                             # left to the trees
            for _ in range(int(v.area/85)):
                q=(r.gauss(c.x,cell*.26),r.gauss(c.y,cell*.24))
                if v.contains(Point(q)) and not any(body[i].buffer(2).contains(Point(q)) for i in bt_.query(Point(q))): pt(r.choice(('round','round','pine')),*q,0,r.uniform(.7,1.3))
        gi=unary_union([body[i].intersection(v) for i in bt_.query(v)]).buffer(0)
        if gi.is_empty: continue
        gi=unary_union([gi,gi.buffer(.3).intersection(v)]);cut=unary_union([body[i].buffer(-1.7) for i in bt_.query(v)]);gi=gi.intersection(cut)
        x0,y0,x1,y1=v.bounds;S=3.;X,Y_=np.meshgrid(np.arange(x0-6,x1+9,S),np.arange(y0-6,y1+9,S));h=ndi.map_coordinates(_HT,[Y_/6-.5,X/6-.5],order=3)
        gr=float(np.mean(np.hypot(*np.gradient(h,S))));dz=.15*2**round(math.log2(max(.1,gr*4.6)/.15))      # doubling steps, so a row carries on into the next garden
        for z in np.arange(math.floor(h.min()/dz)*dz,h.max(),dz):
            for q in _ms.find_contours(h,z+.011):
                if len(q)<3: continue
                l=LineString([(x0-6+b*S,y0-6+a*S) for a,b in q]).intersection(gi)
                for u in getattr(l,'geoms',[l]):
                    if u.geom_type=='LineString' and u.length>4: lines.append(dict(k='tea',l=u.simplify(.35)));L+=u.length
        for _ in range(int(v.area/3200)+1):
            q=(r.uniform(x0,x1),r.uniform(y0,y1))
            if gi.contains(Point(q)): pt('round',*q,0,r.uniform(.8,1.25))
    # open pavilions where paths meet, with big shade trees
    H_=sorted((a for a in seen if 1),key=lambda a:hz(*a),reverse=True);ps=[]
    for a in H_:
        if len(ps)<5 and all(math.dist(a,b)>max(rx,ry)*.42 for b in ps):
            q=off(*a,0,7,-6);g_=Point(q).buffer(5)
            if hits_road(g_) or any(b['g'].intersects(g_) for b in blds if math.dist(b['parts'][0][:2],q)<40): continue
            ps.append(a);bld([(*q,6.5,6.5,.4,'hip','#8a5f3f')],'cabin')['use']='采茶人歇脚的茶棚';pt('round',q[0]+7,q[1]-5,0,1.5);pt('bench',q[0]-1,q[1]+5)
    _drop=[a for a in ps]
    print('tea gardens',n,'hedges km',round(L/1000),'paths',k,'pavilions',len(ps));return ps
def _bu(l):
    i=[blds[j]['g'].buffer(2) for j in _tb.query(l.buffer(5))];return unary_union(i) if i else Polygon()
_des0=lambda x,y:float(Z['des'][int(y/6),int(x/6)]);_tb=STRtree([b['g'] for b in blds]);_h=hc['茶坡']
_pv=tea(_h[0]+200,_h[1]-40,800,690,4);_c=SK(10620,12390);_ps=tea(_c[0],_c[1],420,330,7,cell=80)
if _pv: poi('leaf','望茶亭',_pv[0][0]+7,_pv[0][1]-6,'整片茶山最高的茶棚，清明前后每天天没亮就有人上来。',1);pois[-1]['set']=1

# exec'd in aftercare.py: a park for everybody where the ground between the houses belongs to nobody, each with a plan of its own
import random as _rg
def _hw9(g): return any(True for _ in ())
BL9=list(BL);SFU=[u for v in S['m'].values() for q in v for u in poly(q)]+[u for u in S['w'] if not u.is_empty];SFT=STRtree(SFU);B9=STRtree([b['g'] for b in BL]);GAT=[]
def way_out(p,g,w=2.1,most=34):                          # from the edge of the garden to the nearest street, between two houses
    best=None
    for i in SFT.query(p,predicate='dwithin',distance=most):
        q=shapely.shortest_line(p,SFU[i]);d=q.length
        if d<.3: return Point(p)
        if best is not None and d>=best[0]: continue
        z=LineString([q.coords[0],q.coords[1]]);
        if any(BL9[j]['g'].distance(z)<w/2+.5 for j in B9.query(z,predicate='dwithin',distance=w)) or any(l.distance(z)<3 for l in WL): continue
        best=(d,z)
    if best is None: return None
    z=best[1];strip=z.buffer(w/2,cap_style=3);OPEN.append(strip);new.append(dict(k='pkwalk',g=strip,pri=2.35));return Point(z.coords[1])
OPEN=[]
def path(co,w,g,ob):
    l=co if hasattr(co,'buffer') else LineString(co)
    for u in poly(l.buffer(w/2,cap_style=2,join_style=1).intersection(g.buffer(.3)).difference(ob)):
        if u.area>2: new.append(dict(k='pkwalk',g=u,pri=2.3))
    return l
def green(a,g,G,L,D,t,c,tree,ob,town):
    R=_rg.Random(int(c.x)*7+int(c.y));inn=g.buffer(-1.4).difference(ob.buffer(1));A=g.area;kind='ring' if A>2500 else R.choice(['ring','cross','play','wander','flowers','grove']) if A>1000 else R.choice(['cross','play','wander','flowers','grove'])
    a['k']='park';a['t']={'ring':'绕圈的小公园','cross':'四条路的小公园','play':'孩子们的草地','wander':'弯路小公园','flowers':'看花的小公园','grove':'大树下的草地'}[kind];a.pop('yd',None)
    a['d']={'ring':'早上有人绕着走十圈，走到第八圈就开始数不清。','cross':'四条路通到四条街。赶时间的人从这里穿过去，不赶时间的人在中间坐下。','play':'草地谁都可以踩。秋千从来不生锈，因为没有停过。','wander':'路故意修得弯，走起来比看起来远。','flowers':'花是整条街一起选的，每年吵一次。','grove':'夏天这里比屋里凉，午饭后每张长椅都有人睡着。'}[kind]
    P=lambda x,y:G(x,y);wood=[];paths=[]
    ends=[P(-L,0),P(L,0),P(0,-D),P(0,D)];b=g.exterior;ex=[]
    for e in ends:
        q=b.interpolate(b.project(Point(e)));o=way_out(q,g)
        if o is not None: ex.append(q)
    if not ex:
        for s in np.linspace(0,1,24)[:-1]:
            q=b.interpolate(s,normalized=True);o=way_out(q,g)
            if o is not None: ex.append(q);break
    if kind=='ring':
        z=inn.buffer(-min(5.5,D*.35));z=max(poly(z),key=lambda u:u.area,default=None)
        if z is not None and z.area>60:
            z=z.buffer(-3).buffer(6).buffer(-3) if z.buffer(-3).area>30 else z;z=max(poly(z),key=lambda u:u.area);r=LineString(z.exterior.coords);paths.append(path(r,2.2,g,ob))
            for q in ex: k=r.interpolate(r.project(q));paths.append(path([(q.x,q.y),(k.x,k.y)],2.2,g,ob))
        else: kind='cross'
        if kind=='ring' and A>2500:                       # a large one: a round place in the middle, ways across, swings, sand and flowers
            mid0=inn.representative_point() if not inn.contains(Point(c.x,c.y).buffer(9)) else Point(c.x,c.y);new.append(dict(k='pkwalk',g=mid0.buffer(7).intersection(inn),pri=2.32));PT.append(('round',mid0.x,mid0.y,1,1.3));wood.append(mid0.buffer(8))
            for k in range(6): w=t+k*math.pi/3;PT.append(('bench',mid0.x+math.cos(w)*5.6,mid0.y+math.sin(w)*5.6,w+math.pi/2,.9))
            for k in range(12): w=t+.26+k*math.pi/6;PT.append((('blooms','flowerbed')[k%2],mid0.x+math.cos(w)*9,mid0.y+math.sin(w)*9,w+math.pi/2,.9))
            for k in range(4):
                w=t+.5+k*math.pi/2;far=LineString([(mid0.x,mid0.y),(mid0.x+math.cos(w)*400,mid0.y+math.sin(w)*400)]).intersection(r)
                if not far.is_empty: q=min((Point(p) for p in shapely.get_coordinates(far)),key=lambda p:p.distance(mid0));paths.append(path([(mid0.x,mid0.y),((mid0.x+q.x)/2+math.sin(w)*5,(mid0.y+q.y)/2-math.cos(w)*5),(q.x,q.y)],2.2,g,ob))
            sp=[Point(G(x*L,y*D)) for x in np.linspace(-.7,.7,15) for y in(-.45,-.2,.2,.45)];sp=[q for q in sp if inn.contains(q.buffer(12)) and mid0.distance(q)>24 and all(l.distance(q)>9 for l in paths)];sp=sorted(sp,key=lambda q:-q.distance(mid0))
            if sp:
                q=sp[0];new.append(dict(k='playground',g=q.buffer(8.5,quad_segs=5),pri=2.2));wood.append(q.buffer(9.5))
                for k,(x,y) in zip(('swing','sandpit','swing','bench','bench','table'),((-3.6,-2.6),(3.2,2.6),(3.4,-3),(-6.6,2.4),(-4.5,5.2),(0,5.8))): PT.append((k,q.x+math.cos(t)*x-math.sin(t)*y,q.y+math.sin(t)*x+math.cos(t)*y,t,1.))
                f=[p for p in sp if p.distance(q)>45]
                if f:
                    q=f[0];pit=affinity.rotate(box(q.x-14,q.y-9,q.x+14,q.y+9),t,origin=q,use_radians=True)
                    if inn.contains(pit) and all(l.distance(pit)>1 for l in paths): new.append(dict(k='lawn',g=pit,pri=2.2));wood.append(pit.buffer(1.5));LN.append(dict(k='fence',l=LineString(pit.buffer(.6,join_style=2).exterior.coords[1:])))
    if kind!='ring':
        mid=Point(P(R.uniform(-.12,.12)*L,R.uniform(-.1,.1)*D));mid=mid if inn.contains(mid) else inn.representative_point()
        for n,q in enumerate(ex):
            d=mid.distance(q)
            if kind=='wander' and d>12:
                nx,ny=-(mid.y-q.y)/d,(mid.x-q.x)/d;s=(1 if n%2 else -1)*d*.13;pts=[(q.x+(mid.x-q.x)*f+nx*s*math.sin(f*2*math.pi),q.y+(mid.y-q.y)*f+ny*s*math.sin(f*2*math.pi)) for f in np.linspace(0,1,13)]
            else: pts=[(q.x,q.y),(mid.x,mid.y)]
            paths.append(path(pts,2.2,g,ob))
        pl=min(4.2,max(2.4,D*.28))
        if kind in('cross','flowers','wander') and inn.contains(mid.buffer(pl)):
            new.append(dict(k='pkwalk',g=mid.buffer(pl),pri=2.32));PT.append(({'cross':'round','flowers':'flowerbed','wander':'table'}[kind],mid.x,mid.y,t,1.05 if kind=='cross' else .9))
            for k in range(4): w=t+math.pi/4+k*math.pi/2;PT.append(('bench',mid.x+math.cos(w)*(pl-.7),mid.y+math.sin(w)*(pl-.7),w+math.pi/2,.85))
        elif kind=='play':
            for (x,y),k in zip(((.3,.35),(-.35,-.35),(.35,-.4)),('swing','sandpit','bench')):
                q=Point(P(x*L,y*D))
                if inn.contains(q.buffer(2.2)) and all(l.distance(q)>2.6 for l in paths): PT.append((k,q.x,q.y,t,1.));wood.append(q.buffer(2.5))
    busy=unary_union([l.buffer(1.7) for l in paths]+wood+[mid.buffer(pl)] if kind!='ring' else [l.buffer(1.7) for l in paths]) if paths or wood else Point(c.x,c.y).buffer(.1)
    n=int(A/(75 if kind=='grove' else 150));placed=[];x0,y0,x1,y1=g.bounds
    for _ in range(n*14):
        if len(placed)>=n: break
        q=Point(R.uniform(x0,x1),R.uniform(y0,y1));edge=g.exterior.distance(q)
        if kind!='grove' and edge>6.5 and R.random()<.8: continue          # trees keep to the edge, the middle is lawn
        if not inn.contains(q) or busy.distance(q)<1.6 or any(q.distance(o)<(5.2 if kind=='grove' else 6) for o in placed): continue
        placed.append(q);PT.append((R.choice([tree,'round','round'] if tree!='orange_t' else ['round','round','sakura' if town in('樱花小镇','长桥镇') else 'round']),q.x,q.y,R.uniform(0,6),R.uniform(.7,1.05)))
    if kind=='flowers':
        for l in paths:
            for s in np.arange(4,l.length-3,4.5):
                p,q=l.interpolate(s),l.interpolate(s+.5);w=math.atan2(q.y-p.y,q.x-p.x)
                for e in(1,-1):
                    o=Point(p.x-math.sin(w)*2.3*e,p.y+math.cos(w)*2.3*e)
                    if inn.contains(o) and mid.distance(o)>pl+1: PT.append((('blooms','flowerbed')[int(s)%2],o.x,o.y,w,.8))
    for l in paths:
        for s in np.arange(6,l.length-2,15):
            p,q=l.interpolate(s),l.interpolate(s+.5);w=math.atan2(q.y-p.y,q.x-p.x);o=Point(p.x-math.sin(w)*1.8,p.y+math.cos(w)*1.8)
            if inn.contains(o) and (kind=='ring' or mid.distance(o)>pl+1.5): PT.append(('bench',o.x,o.y,w,.85))
    C['green: '+kind]+=1
def fenced(a,g,G,L,D,t,c):                                # let by the town: hedge all round, one gate with a notice board, every plot with a number post
    b=g.exterior;best=None
    for e in(G(-L,0),G(L,0),G(0,-D),G(0,D)):
        q=b.interpolate(b.project(Point(e)))
        if way_out(q,g) is not None: best=q;break
    a['t']='出租菜园';a['d']='镇上把地分成小块租出去，门口的木牌写着几号地是谁的。没有租的人可以进来看，不可以摘。'
    cutg=best.buffer(1.7) if best is not None else Point(c.x,c.y).buffer(.01)
    for u in line(LineString(g.buffer(-.15).exterior.coords).difference(cutg)): LN.append(dict(k='fence',l=u))
    if best is not None: PT.append(('board',best.x+math.cos(t+1)*2.4,best.y+math.sin(t+1)*2.4,t,.9))
    C['let garden']+=1
def after_open():                                         # the ways to the street go through hedges and back yards, never over them
    if not OPEN: return
    Z=unary_union(OPEN).buffer(.4)
    for l in list(LN):
        if l['k'] in('hedge','fence','lowwall','stonewall') and l['l'].intersects(Z): q=[u for u in line(l['l'].difference(Z)) if u.length>1.5];LN.remove(l);LN.extend({**l,'l':u} for u in q)
    PT[:]=[p for p in PT if p[0] in('lamp','gaslamp','tactile') or p[0].startswith('zeb') or not Z.contains(Point(p[1],p[2]))]
    for x in AR:
        if x['k'] in('garden','jgarden','yard','court','lawn') and x['g'].area<900 and x['g'].intersects(Z): u=max(poly(x['g'].difference(Z)),key=lambda u:u.area,default=None);x['g']=u if u is not None else x['g']

# 东望港 bay: rafts that follow the current, a working shore; reefs round the southern islands (exec'd in facil.py after port.py)
_br9=rng_(97);_z=box(16240,5520,16760,6010);_co9=unary_union([g.exterior for g in getattr(LAND,'geoms',[LAND])]).intersection(_z.buffer(200));_wt=_z.difference(LAND.buffer(2))
_RF=[];_RL9=Point(0,0)
_wt=_wt.difference(LAND.buffer(13));_rv9=rng_(97)
for _ in range(2600):                          # short strings that lie along the nearest shore, where land shelters them on most sides
    if len(_RF)>=44: break
    x_,y_=_rv9.uniform(16240,16760),_rv9.uniform(5520,6010);P_=Point(x_,y_)
    if not _wt.contains(P_) or math.dist((x_,y_),(16315,5717))<64 or LAND.distance(P_)>58 or sum(LAND.intersects(LineString([(x_,y_),off(x_,y_,a,150,0)])) for a in np.arange(0,6.2,.785))<5: continue
    e=_co9.interpolate(_co9.project(P_));t=math.atan2(e.y-y_,e.x-x_)+math.pi/2+_rv9.uniform(-.12,.12);n=_rv9.choice((3,4,4,5,6));bn=_rv9.uniform(-.0022,.0022)
    q=[(*off(x_,y_,t,(i-(n-1)/2)*14.4,bn*((i-(n-1)/2)*14.4)**2),t+2*bn*(i-(n-1)/2)*14.4) for i in range(n)];LL=LineString([c[:2] for c in q])
    if not _wt.contains(LL.buffer(1)) or LL.distance(_RL9)<27: continue
    _RL9=_RL9.union(LL)
    for j,c in enumerate(q): pt('raft' if (j+len(_RF))%6 else 'raft_w',*c[:2],c[2]+_rv9.uniform(-.04,.04),_rv9.uniform(.9,1.02));_RF.append(c)
    L=[off(*q[0],-11,0)]+[c[:2] for c in q]+[off(*q[-1],11,0)];lines.append(dict(k='rope2',l=LineString(L)));[pt('buoy',*p,0,.8) for p in(L[0],L[-1])]
print('rafts',len(_RF))
if _RF:
    cx,cy=off(*_RF[1],0,14)
    for c in(_RF[2],_RF[len(_RF)//2],_RF[-3]): pt('raftboat',*off(*c,0,9.5),c[2],.62);pt('person',*off(*c,3,0),0,1)
    # the oyster shed on the village side of the lagoon
    H9=hc['东望港'];best=None
    for i in range(0,int(_co9.length),6):
        p=_co9.interpolate(i) if _co9.geom_type=='LineString' else None
        if p is None: break
    cand=[(g.interpolate(d),g,d) for g in getattr(_co9,'geoms',[_co9]) for d in range(0,int(g.length),8)]
    for p,g,d in cand:
        f_=g.interpolate(min(g.length,d+4));t=math.atan2(f_.y-p.y,f_.x-p.x)
        for sd in(1,-1):
            c=off(p.x,p.y,t,0,sd*24);r_=rect(*c,58,30,t);m_=min(math.dist((p.x,p.y),z[:2]) for z in _RF)
            if m_>70 or not landb(-3).contains(r_) or hits_road(r_) or OCC.hit(r_) or slp(*c)>.3 or any(z.intersects(r_) for z in RES): continue
            sc=math.dist(c,H9)+m_
            if best is None or sc<best[0]: best=(sc,c,t if sd<0 else t+math.pi,(p.x,p.y))
    if best:
        _,c,t,sh_=best;s=_frame(*c,t,58,30);area('shingle',affinity.rotate(rect(*c,56,28,t),0),a=t,pri=2);RES.append(rect(*c,58,30,t))
        s.bl([(-6,-4,24,9,'gable','#5f93ab'),(9,-1,6,8,'gable','#7fa9bb')],'开蚝和称蚝的棚子','开蚝棚',1,'ware');s.ps('tableset',[(-14,4.6,0),(-4,4.8,.1)]);s.ps('fishbox',[(-20,1,0),(-20,4,.1),(4,5,.2),(7,5.4,0)]);s.ps('shellheap',[(18,-6,0),(22,-2,1),(17,2,2)],z=1.5);s.ps('taps',[(12,7,0)],z=.8);s.ps('net',[(-22,-8,0)],z=.6);s.pt('hull',22,9,.4,.6)
        area('pier',Polygon([s(-2,11),s(2,11),s(2,44),s(-2,44)]),a=t+1.57);area('pier',rect(*s(0,45),16,4,t),a=t);s.ps('raftboat',[(12,38,1.5)],z=.6);s.ps('rowboat',[(-6,30,1.6),(-6.4,38,1.5)]);s.ps('lamp',[(5,45)]);s.pt('fishbox',-4,45)
        s.tag(('开蚝棚',-6,-4),('蚝壳堆',19,-2),('小码头',0,45));wayto(*s(-6,-14),900,3)
    poi('shell','东望蚝湾',cx,cy,'三面有沙洲挡风，水又浅又静。蚝排顺着潮水排，中间留一条船道，好让采蚝的小船进出。',1)
    # what grows in still shallow water, and what the tide leaves
    for i in range(420):
        q=(_br9.uniform(16240,16760),_br9.uniform(5520,6010));d=LAND.distance(Point(q))
        if 5<d<22 and math.sin(q[0]*.021)+math.cos(q[1]*.027)>.1 and all(math.dist(q,c[:2])>13 for c in _RF): area('seagrass',affinity.translate(ell(0,0,_br9.uniform(5,11),_br9.uniform(3,7),14,_br9.uniform(0,3),.22,i),*q),pri=.15)
    for g in getattr(_co9,'geoms',[_co9]):
        d=6
        while d<g.length:
            p=g.interpolate(d);u=math.sin(d*.013+g.length)+.6*math.sin(d*.041);k=('rocks' if u>.75 else 'reeds' if u<-.7 else 'drift' if _br9.random()<.16 else 'shells' if _br9.random()<.25 else None)
            if k and not hits_road(p.buffer(4)) and not any(z.contains(p) for z in RES[-6:]): a=_br9.uniform(0,6);pt(k,p.x+3*math.cos(a),p.y+3*math.sin(a),a,_br9.uniform(.7,1.5))
            if u>1.25 and _br9.random()<.3: area('tidepool',affinity.translate(ell(0,0,_br9.uniform(1.6,3.4),_br9.uniform(1.1,2.2),10,_br9.uniform(0,3),.2,int(d)),p.x,p.y),pri=2)
            d+=_br9.uniform(5,11)
road_index()
# ---- reefs: they lie under the water in broken belts, 45 to 75 m from the beach, and leave gaps for the boats
pts[:]=[p for p in pts if p[0]!='coral'];_fy=[l['l'] for l in lines if l['k']=='ferry'];_nr=0;_RG=[]
_isl=[(g,n) for n,c in(('热带岛屿',(PL['热带岛屿'].x,PL['热带岛屿'].y)),('椰影岛',hc['椰影岛']),('贝壳岛',hc['贝壳岛'])) for g in[min(getattr(LAND,'geoms',[LAND]),key=lambda g:g.distance(Point(c)))]]
_pa=unary_union([a['g'].buffer(12) for a in areas if a['k'] in('pier','deck','sandbar','mole')]+[PL['热带岛屿'] and Point(*PL['热带岛屿'].ferry).buffer(110)])
for g,n in _isl:
    for ring,(o,ph) in enumerate(((47,.3),(66,2.1))):
        e=max(getattr(g.buffer(o),'geoms',[g.buffer(o)]),key=lambda u:u.area).exterior;d=0
        while d<e.length:
            u=math.sin(d/63+ph)+.7*math.sin(d/151+ph*2)
            if u<.42: d+=9;continue
            p=e.interpolate(d);f_=e.interpolate((d+3)%e.length);t=math.atan2(f_.y-p.y,f_.x-p.x);w=_br9.uniform(9,16);h_=_br9.uniform(6,14)*min(1.2,u+.1);c=off(p.x,p.y,t,0,_br9.uniform(-5,5))
            G=affinity.translate(ell(0,0,w,h_,18,t,.24,int(d)+ring*7),*c)
            if not G.intersects(_pa) and not LAND.intersects(G):
                _RG.append(G.buffer(0));_nr+=1
                for _ in range(int(w*h_/14)):
                    a_,r_=_br9.uniform(0,6.28),math.sqrt(_br9.random())*.86;x_,y_=off(*c,t,w*r_*math.cos(a_),h_*r_*math.sin(a_));pt(_br9.choices(('coral_a','coral_b','coral_c','coral_d'),(4,3,2,3))[0],x_,y_,_br9.uniform(0,6.28),_br9.uniform(.55,1.5))
            d+=w*1.35
_RG=unary_union(_RG).buffer(2.5).buffer(-2.5)
for i,g in enumerate(getattr(_RG,'geoms',[_RG])): area('reef',Polygon(g.exterior),pri=.2)
print('reef patches',_nr,'belts',len(getattr(_RG,'geoms',[_RG])))
# dune plants on the bare sandbanks of the bay
for g in getattr(LAND,'geoms',[LAND]):
    if g.area<60000 and g.intersects(_z):
        for _ in range(int(g.area/95)):
            a,b,c,d=g.bounds;q=(_br9.uniform(a,c),_br9.uniform(b,d))
            if g.buffer(-9).contains(Point(q)) and math.sin(q[0]*.09)+math.sin(q[1]*.07+1)>-.1: pt('dune',*q,_br9.uniform(0,6),_br9.uniform(.7,1.6))
# the ferries lie at their quays
_Q=PL['热带岛屿'];pts[:]=[p for p in pts if not(p[0]=='boat' and math.dist(p[1:3],_Q.ferry)<40)];pt('ferryboat_s',_Q.ferry[0]-3,_Q.ferry[1]+1.5,0,1.1);_Q=PL['樱花小镇'];pts[:]=[p for p in pts if not(p[0]=='boat' and math.dist(p[1:3],_Q.ferry)<26)];pt('ferryboat_s',_Q.ferry[0],_Q.ferry[1]+.4,0,1)

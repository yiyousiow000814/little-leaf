# every pier and small quay drawn by what it is for: its own plan, material, depth, gear and boats. One deck per dock, corners in one piece. exec'd in joints.py after tidy.py, before seaways.py
# local axes of a dock: u out to sea from the shore line, v to the right. arms: (points, width). things: (sprite, u, v, turn, size). boats: (sprite, arm, distance along the arm, side, 0 alongside / 1 bow in, rope)
_float=lambda a:a['k']=='pier' and (6900<a['g'].centroid.x<7230 and 15170<a['g'].centroid.y<15400 or 5570<a['g'].centroid.x<5920 and 5470<a['g'].centroid.y<5590)
PINE,GREY,TAR,RED,STONE,CONC,BAMBOO,PONT,CORAL,SLIP,STEEL=range(11);_hz=json.load(open('/tmp/h/sz.json'));HARB=[];BERTH=[];_hn=collections.Counter()
_hw=[a['g'] for a in AR if a['k'] in('water','lake','moat')];_hwt=STRtree(_hw)
def drywl(g):
    L=_landin(g);w=[_hw[i] for i in _hwt.query(g,predicate='intersects')];return L.difference(unary_union(w)) if w else L
_od=[a for a in AR if a['k'] in('pier','quay') and not _float(a)];_BOATS={'boat','rowboat','sailer','raftboat','ferryboat','ferryboat_s','lifeboat','trawler','coaster','barge','logbarge','fireboat','punt','lighter'}
_GEAR={'crate','net','lamp','bollard','fishbox','ladder','crane','winch','barrel','basket','hoist','bench','anchor','buoy','flag','signpost','quaystep','st_fish','bin','rack','stall'}
def D(root,aim,mat,arms,n,d,things=(),boats=(),roofs=(),old=30,berth=None,lamps=1,way_='path',extra=(),shore=None):
    """root: a point near the old landing; aim: the direction out to sea"""
    a=math.atan2(aim[1]-root[1],aim[0]-root[0]);c,s=math.cos(a),math.sin(a);L=drywl(Point(root).buffer(220));o=0
    # the shore line on the axis: the last point of land going out
    st=[(root[0]+c*t,root[1]+s*t) for t in np.arange(-70,71,1.)];w_=[i for i,q in enumerate(st) if L.contains(Point(q))]
    if shore is not None: o=shore
    elif w_:
        near=[i for i in w_ if not(i+1 in w_) and i<len(st)-1];o=st and (min(near,key=lambda i:abs(i-70)) if near else 70)-70
    O=(root[0]+c*o,root[1]+s*o);f=lambda u,v:(O[0]+c*u-s*v,O[1]+s*u+c*v)
    # the old one goes
    cand=[x for x in AR if x['k'] in('pier','quay') and not _float(x) and not x.get('dk') and x['g'].area<2400 and x['g'].distance(Point(root))<200];ol=[x for x in cand if x['g'].distance(Point(root))<old]
    while 1:                                             # with everything that hangs together with it
        m_=[x for x in cand if not any(x is y for y in ol) and any(x['g'].distance(y['g'])<1.5 and old>13 for y in ol)]
        if not m_: break
        ol+=m_
    if ol:
        g=unary_union([x['g'] for x in ol]);ids={id(x) for x in ol};AR[:]=[x for x in AR if id(x) not in ids];g2=g.buffer(2.2);g3=g.buffer(22);bb=g.buffer(.1);_hn['old pieces gone']+=len(ol)
        kill=lambda p:(p[0] in _GEAR and g2.contains(Point(p[1:3]))) or (p[0] in _BOATS and g3.contains(Point(p[1:3])))
        n0=len(PT);PT[:]=[p for p in PT if not kill(p)];_hn['old things gone']+=n0-len(PT)
        BL[:]=[b for b in BL if not(b['g'].intersection(bb).area>.55*b['g'].area and not b.get('n'))]
    geo=[]
    for p,w in arms: geo.append(LineString([f(*q) for q in p]).buffer(w/2,cap_style=2,join_style=2))
    for e in extra: geo.append(Polygon([f(*q) for q in e]))
    G=unary_union(geo).buffer(.03).buffer(-.03);G=max(getattr(G,'geoms',[G]),key=lambda q:q.area)
    m0=mat if isinstance(mat,int) else mat[0];ar=[[w,*[z for q in p for z in f(*q)]] for p,w in arms]
    AR.append(dict(k='pier',g=G,a=a+math.pi/2,dk=[m0,(len(HARB)*7)%5,ar,round(a,3)],t=n,d=d));_ai=len(AR)-1;put=[]
    for r in roofs:
        u,v,w,h,rf,co=r[:6];t=a+(r[6] if len(r)>6 else 0);b_=affinity.translate(affinity.rotate(box(-w/2,-h/2,w/2,h/2),t,origin=(0,0),use_radians=True),*f(u,v))
        BL.append({**{k:v_ for k,v_ in next(b for b in BL if b['k']=='shed').items() if k not in('n','use')},'parts':[(*f(u,v),w,h,t,rf,co)],'k':'canopy','n':None,'a':None,'h':1,'g':b_,'door':None,'who':None});put.append(b_)
    def pt(k,x,y,t=0,z=1): PT.append((k,x,y,t,z))
    for q in things:
        k,u,v=q[:3];t=(q[3] if len(q)>3 else 0);z=q[4] if len(q)>4 else 1;pt(k,*f(u,v),a+t,z)
    B=[G];ed=G.exterior;cle=[]
    for b in boats:
        k,i,sa0,side=b[:4];nose=b[4] if len(b)>4 else 0;z=b[5] if len(b)>5 else 1.;p,w=arms[i];l=LineString([f(*q) for q in p]);BLN,BB=float(_hz[k][0])*z,float(_hz[k][1])*z;ok=False
        for sh_ in (0,2,-2,4,-4,6,-6,9,-9,12,-12,16,-16,20,24):
            sa=sa0+sh_
            if not 0<=sa<=l.length+(6 if sh_>0 else .1): continue
            for sd_ in(side,):
                e=l.interpolate(min(sa,l.length-.1));t=dirat_(l,min(sa,l.length-.1));N=(-math.sin(t)*sd_,math.cos(t)*sd_);hd=t if not nose else math.atan2(N[1],N[0])+math.pi;off=w/2+(BB/2+.75 if not nose else BLN/2+1.1);ex=max(0,sa-l.length)
                for k_ in range(6):
                    x,y=e.x+N[0]*off+math.cos(t)*ex,e.y+N[1]*off+math.sin(t)*ex;h=affinity.translate(affinity.rotate(box(-BLN/2,-BB/2,BLN/2,BB/2),hd,origin=(0,0),use_radians=True),x,y)
                    if h.distance(G)>.25 and all(h.distance(q)>.8 for q in B[1:]) and drywl(h.buffer(4)).intersection(h).area<.01*h.area: ok=True;break
                    off+=.7
                if ok: break
            if ok: break
        if not ok: print('  no berth',n,b[:4]);_hn['berth left out']+=1;continue
        B.append(h);pt(k,x,y,hd,z);_hn['boats at a berth']+=1
        for q in((.42,-.42) if not nose else (.45,)):                      # mooring lines to bollards on the edge
            bx,by=x+math.cos(hd)*BLN*q,y+math.sin(hd)*BLN*q;e_=ed.interpolate(ed.project(Point(bx+math.cos(hd)*(1.6 if q>0 else -1.6)*(not nose),by+math.sin(hd)*(1.6 if q>0 else -1.6)*(not nose))));v=(e_.x-bx,e_.y-by);m=math.hypot(*v) or 1
            if m<9: LN.append(dict(k='moorl',l=LineString([(bx,by),(e_.x+v[0]/m*.5,e_.y+v[1]/m*.5)])));cle.append((e_.x+v[0]/m*.5,e_.y+v[1]/m*.5))
        if berth==k or k in('ferryboat_s','ferryboat') and berth is None: BERTH.append(('ferry',x,y,n))
        if k in('coaster','barge','logbarge','lighter','trawler') and berth=='cargo': BERTH.append(('cargo',x,y,n))
    done=[]
    for q in cle:
        if all(math.dist(q,z)>1 for z in done): pt('bollard',*q,0,.8 if m0 in(PINE,GREY,TAR,RED,BAMBOO,PONT) else 1.15);done.append(q)
    tk=lambda x,y,r:any(math.dist((x,y),z)<r for z in done) or any(b.distance(Point(x,y))<.7 for b in put)
    # what every dock needs: ladders into the water, a lifebuoy, light
    L2=drywl(G.buffer(3));n_=max(4,int(ed.length/1.5));wet=[]
    for i in range(n_):
        p=ed.interpolate(i/n_,normalized=True)
        if not L2.buffer(2).contains(p): wet.append((p,i/n_))
    if m0 not in(SLIP,) and wet:
        for j,(p,i) in enumerate(wet[len(wet)//5::max(6,int(24/1.5))]):
            q=ed.interpolate((i+.4/ed.length)%1,normalized=True);t=math.atan2(q.y-p.y,q.x-p.x)
            if not tk(p.x,p.y,1.6) and all(b.distance(p)>1.2 or b is G for b in B): pt('ladder',p.x,p.y,t,.7);done.append((p.x,p.y));_hn['ladders']+=1
    inn=G.buffer(-.55);inn=max(getattr(inn,'geoms',[inn]),key=lambda q:q.area)
    if lamps and not inn.is_empty:
        rg=inn.exterior;m=max(2,int(rg.length/(44 if lamps==1 else 26)))
        for i in range(m):
            p=rg.interpolate((i+.35)/m,normalized=True)
            if not tk(p.x,p.y,1.3): pt('lamp',p.x,p.y,0,.9);done.append((p.x,p.y));_hn['lamps']+=1
    if wet and not inn.is_empty:
        p=wet[len(wet)//2][0];q=inn.exterior.interpolate(inn.exterior.project(p));k_=0
        while tk(q.x,q.y,1.2) and k_<9: k_+=1;q=inn.exterior.interpolate(inn.exterior.project(q)+1.4)
        pt('lifering',q.x,q.y,0,1);_hn['lifebuoys']+=1
    # the way from the road
    e=Point(f(*arms[0][0][0]));rs=[r for r in RD if r['c'] not in('ghost','hw','ramp') and r['l'].distance(e)<120 and len(r['l'].coords)>1]
    if rs:
        r=min(rs,key=lambda r:r['l'].distance(G));dg=r['l'].distance(G)
        if dg>.4:
            z=r['l'].interpolate(r['l'].project(e));q=f(arms[0][0][0][0]+1.5,arms[0][0][0][1]);u=route(q,(z.x,z.y),3.2,m=40) if z.distance(Point(q))>10 else None
            l=u if u is not None else LineString([q,(z.x,z.y)])
            if l.length>1: w=way(way_,l);w['w']=max(3.2,min(arms[0][1],5.2)) if way_!='path' else min(3.4,max(3,arms[0][1]-.6));_hn['linked to a road']+=1
    pl=[]
    if m0 not in(STONE,CONC,CORAL,SLIP):
        st_=9 if m0==PONT else 6.5 if m0==STEEL else 4;in_=G.buffer(-.4);dl=L2.buffer(.3);shapely.prepare(dl);shapely.prepare(in_)
        for p,w in arms:
            for q0,q1 in zip(p,p[1:]):
                l_=math.dist(q0,q1);uu,vv=(q1[0]-q0[0])/l_,(q1[1]-q0[1])/l_;m=max(1,round(l_/st_))
                for j in range(m+1):
                    for sd in(-1,1):
                        z=f(q0[0]+uu*l_*j/m-vv*(w/2+.12)*sd,q0[1]+vv*l_*j/m+uu*(w/2+.12)*sd);z_=Point(z)
                        if not in_.contains(z_) and not dl.contains(z_) and all(math.dist(z,y)>1.3 for y in pl): pl.append(z)
        _hn['piles']+=len(pl)
    AR[_ai]['dk'].append([v for z in pl for v in z])
    HARB.append(dict(名=n,做什么=d,x=round(O[0],1),y=round(O[1],1),材料=['松木板','旧灰木板','涂焦油的木板','红木板','石块','混凝土','竹排','浮筒','珊瑚石','下水斜坡','钢架'][m0],面积=round(G.area),船=[b[0] for b in boats],桩='木桩' if m0 in(0,1,2,3) else '竹桩' if m0==6 else '导向钢管' if m0==7 else '钢管桩' if m0==10 else '实心'));_hn['docks']+=1
    return f
def dirat_(l,s): a,b=l.interpolate(max(0,s-1.5)),l.interpolate(min(l.length,s+1.5));return math.atan2(b.y-a.y,b.x-a.x)
H=math.pi/2
# ===== 海边小镇: four docks with four trades
D((6508,11448),(6496,11556),PINE,[([(-16,0),(78,0),(90,40)],5.4),([(40,2.7),(40,13)],15),([(58,-2.7),(58,-10),(84,-10)],2.6)],'鱼市长码头','清早卸鱼，白天卖票上船。中段宽出来的一块是卖烤鱼的地方，末端转弯的里侧水最静，渡轮停在那里。',
  [('stall',37,8,H),('stall',37,12,H),('fishtable',44,8,H),('fishbox',45,12.6,0),('bench',30,-1.9,0),('bench',52,1.9,0),('potstack',72,-1.5,0),('ropecoil',76,1.4),('ropecoil',12,-1.8),('flag',90,41,0),('fishscale',36,2.4),('bench',86,22,1.28),('rack2',2,-1.6,0)],
  [('trawler',0,24,-1),('boat',0,14,1,0,.8),('ferryboat_s',0,104,1),('rowboat',2,12,-1),('rowboat',2,19,-1),('dinghy',2,26,-1),('boat',0,66,1,0,.9)],[(79,1.2,6,4.6,'hip','#5f8fa6')],old=26)
D((6414,11442),(6378,11504),GREY,[([(-12,0),(22,0),(34,7),(56,7),(66,-1)],2.9),([(20,-1.5),(20,-5.5)],5),([(46,8.4),(46,13)],6),([(66,-1),(70,-4)],7)],'钓鱼人的弯桥','没有船停，只给人钓鱼。弯来弯去是故意的，每个弯里的鱼不一样，每个位子都有人坐了二十年。',
  [('rodrow',20,-7,-H),('bench',21.6,-4.2,0),('rodrow',46,15.4,H),('bench',44,12,0),('basket',48,11),('rodrow',72,-6,0),('basket',69,-2),('bin',30,3.4)],[('rowboat',0,14,1)],[(46.4,11,3.2,2.6,'gable','#b99a5e')],old=22)
D((6691,11554),(6628,11593),TAR,[([(-14,0),(52,0)],6.4),([(52,-15),(52,15)],8),([(20,3.2),(20,9)],7)],'冰鱼码头','渔船靠在横头两边，鱼箱上滑轨，三分钟就进冰柜。木头涂过焦油，踩上去有点粘。',
  [('hoist',51,-9,H),('hoist',51,9,-H),('fishbox',44,-1.8,0),('fishbox',40,-1.8,0),('fishbox',46,2,0),('fishtable',20,6,0),('icebox',30,-1.4,0),('handcart',26,1.4,.2),('winch',-6,2),('net',4,-1,0,.6),('potstack',54,0,H),('ropecoil',49,13),('barrel',49,-13)],
  [('trawler',1,7,-1),('trawler',1,23,-1),('boat',0,30,-1,0,.9),('trawler',1,15,1)],[(7,1.4,9,3,'gable','#5f7f93')],old=22)
D((6773,11639),(6728,11683),CONC,[([(-16,0),(34,0)],9),([(34,-14),(34,26)],10)],'海边小货码头','防波堤里最安静的一角。鱼罐头、麦子和压好的垃圾在这里上下船，地上的黄线是手推车走的路。',
  [('crane',30,10,0,.8),('palletrow',12,-2.6,0),('palletrow',18,-2.6,0),('crate',4,2.6),('crate',5.4,2.8),('crate',4.8,1.4),('handcart',22,2,.3),('barrel',38,-12),('barrel',37,-11),('psign',-10,4)],[('coaster',1,21,-1),('boat',0,18,1,0,.8)],[(3,-2.4,8,3.6,'gable','#8aa0aa')],old=24,berth='cargo',way_='lane')
# ===== 樱花码头, 星川, 灯河港
D((21573,11856),(21573,11800),RED,[([(-22,0),(30,0)],6),([(30,-22),(30,22)],7.4),([(12,-3),(12,-13),(22,-13)],3)],'樱花码头','下船第一眼就是花。横头两边一边停渡轮，一边停赏花船，中间留给人慢慢走。',
  [('lantern',2,-2.3),('lantern',2,2.3),('lantern',14,2.3),('lantern',24,-2.3),('lantern',24,2.3),('bench',28,-14,H),('bench',28,14,H),('planter',28,-19),('planter',28,19),('ropecoil',33,-20),('psign',-12,2.4)],[('ferryboat_s',1,12,-1),('yakata',1,34,-1),('punt',2,14,-1),('punt',2,14,1)],[(28.6,5,9,4.4,'hip','#6f7d86',H)],old=34,way_='lane')
D((24886,10387),(24794,10390),STEEL,[([(-20,0),(60,0)],6),([(60,-28),(60,-8),(66,0),(60,8),(60,34)],7),([(34,3),(34,16)],9)],'星川水上巴士站','钢架上铺木条，晚上脚边一排蓝灯。中间圆出去的地方看得到全城的灯倒在水里。',
  [('bench',59,-20,H),('bench',59,-14,H),('bench',59,20,H),('bench',59,26,H),('planter',34,14),('cafeset',33,8),('cafeset',36,11),('cafeset',32,12),('psign',4,2.6),('planter',12,-2.4),('planter',22,-2.4),('flag',66,0)],[('ferryboat_s',1,14,-1),('waterbus',1,54,-1),('waterbus',0,30,-1)],[(61.6,-3,7,5,'flat','#c9d6da',H),(-6,0,9,5,'flat','#c9d6da')],old=60,lamps=2)
D((23495,12887),(23463,12813),STONE,[([(-14,0),(40,0)],12),([(40,-20),(40,24)],11)],'灯河港修船码头','船在这里换板子、刷油漆。旧石头缝里嵌着各种颜色的漆，数得出一百年来流行过什么颜色。',
  [('crane',38,14,0,.9),('sawhorse',10,-2,.2),('sawhorse',16,-2.4,0),('paintpots',12,3.4),('barrel',4,-4.4),('barrel',5,-4),('lumber',24,-3,0),('winch',36,-14),('anchor',22,3.4,.5),('ropecoil',34,20)],[('coaster',1,22,-1),('trawler',0,18,1),('boat',0,22,-1,0,.9)],[(12,0,16,9,'gable','#8f5f4a')],old=30,berth='cargo',way_='lane')
D((23836,12852),(23822,12773),TAR,[([(-12,0),(70,0)],5.6),([(20,-2.8),(20,-15)],3),([(38,-2.8),(38,-15)],3),([(56,-2.8),(56,-15)],3),([(29,2.8),(29,15)],3),([(47,2.8),(47,15)],3)],'灯船泊位','照夜灯的船一人一格，灯在白天收起来擦。最外面那一格一直空着，留给还没回来的船。',
  [('lantern',8,2),('lantern',29,1.8),('lantern',47,1.8),('lantern',68,0),('net',12,-1,0,.6),('ropecoil',36,1.6),('potstack',52,1.4),('fishbox',62,-1.4,0),('bench',66,1.6,0)],[('trawler',1,7,1),('trawler',2,7,1),('trawler',3,7,-1),('boat',4,7,1,0,.85),('boat',5,7,1,0,.85),('rowboat',4,7,-1)],old=30)
D((23689,12830),(23676,12760),STONE,[([(-10,0),(52,0)],10),([(52,-9),(60,6),(60,22)],8),([(20,-5),(20,-13),(46,-13)],3.4)],'灯河港渡轮码头','往东的船都从这里开。石阶一共十一级，涨潮的时候只看得见三级。',
  [('quaystep',30,-7,-H,.8),('bench',12,3.4,0),('bench',24,3.4,0),('bench',36,3.4,0),('lantern',50,-6),('lantern',62,20),('planter',4,-3.4),('psign',-4,3.6),('ropecoil',55,-4),('bin',44,3.6)],[('ferryboat_s',2,24,-1),('ferryboat_s',0,38,1),('boat',1,24,-1,0,.8)],[(14,-1.6,14,4.6,'hip','#6f7d86'),(44,-1,7,4.4,'hip','#6f7d86')],old=40,way_='lane')
# ===== 小港和村子
D((3393,10362),(3396,10285),PINE,[([(-10,0),(56,0),(74,-14)],4.2),([(22,2.1),(22,14)],3.2),([(44,2.1),(44,12)],3.2),([(56,0),(62,8)],7)],'西湾村长栈桥','新船下水以后先停这里泡三天，看看哪里漏水。桥板是造船剩下的，长短不一。',
  [('lumber',4,-1,0),('ropecoil',20,-1.3),('paintpots',48,-1),('potstack',61,6),('anchor',34,1,.3,.7),('bench',12,1.4,0),('net',66,-7.6,-.7,.6)],[('boat',1,7,1),('boat',2,6,1,0,.9),('sailer',0,30,-1),('rowboat',1,6,-1),('sailer',0,46,-1)],old=24)
D((2071,8525),(2091,8493),GREY,[([(-6,0),(24,0)],3.4),([(24,-3.4),(24,9)],5)],'石滩采石花的小码头','退潮时整个露出来，涨潮时只剩一条线。石花菜先在木架上滴水，再挑上岸。',
  [('rack2',23,6,H),('basket',10,1),('basket',11,-.8),('basket',24,-1.6),('ropecoil',18,1.1)],[('boat',0,14,1,0,.8),('dinghy',1,4,-1),('rowboat',0,12,-1)],old=16,lamps=0)
D((5055,1264),(4988,1277),TAR,[([(-10,0),(62,0)],5.4),([(16,-2.7),(16,-20)],3.4),([(34,-2.7),(34,-22)],3.4),([(50,-2.7),(50,-16)],3.4),([(26,2.7),(26,19)],3.4),([(46,2.7),(46,22),(54,22)],3.4)],'北角渔船码头','冬天木板上会结冰，所以每块板都刻了浅沟。最靠里的一格留给老船，它们出不了海，只是喜欢被浪摇。',
  [('potstack',6,1.6),('potstack',10,1.6),('fishtable',22,-1.4,0),('fishbox',28,-1.6,0),('hoist',56,0,0,.9),('icebox',40,1.4),('net',0,-1.2,0,.6),('ropecoil',34,-20),('ropecoil',46,1.6),('lantern',61,2),('barrel',14,-1.8)],
  [('trawler',1,9,1),('trawler',1,9,-1),('trawler',2,10,1),('boat',3,7,1),('trawler',4,8,-1),('boat',5,10,1),('trawler',0,54,1),('dinghy',4,14,1)],old=26,lamps=2)
D((9893,771),(9879,751),STONE,[([(-6,0),(9,0)],5),([(9,-5),(15,4)],7)],'极光湾冰阶','短短一截石头，四面都做成斜的，冰推过来会自己滑上去，不会把码头挤坏。',[('lantern',15,5),('ropecoil',10,-4),('winch',-3,1.4)],[('dinghy',0,8,1),('boat',1,6,-1,0,.8)],old=14)
D((15631,8589),(15668,8637),CORAL,[([(-8,0),(16,0)],12),([(16,3),(50,3)],4.6),([(50,-8),(50,14)],6)],'盐船码头','盐袋从岸上的滑板溜下来，直接落进船舱。白的不是漆，是洒出来的盐。',
  [('saltsack',2,-3),('saltsack',8,-3),('saltsack',14,3.6),('chute',18,-2,0),('handcart',24,3.4,.2),('hoist',49,9,0,.8),('saltsack',50,-5),('basket',36,4.4)],[('lighter',2,11,-1),('punt',1,20,1),('punt',1,28,1),('boat',1,16,-1,0,.8)],[(4,2.6,8,4,'flat','#e2d3b0')],old=22)
D((8588,15585),(8574,15518),BAMBOO,[([(-8,0),(30,0),(40,10),(62,10)],3.6),([(62,3),(62,18)],6),([(34,4),(34,-7)],3)],'椰影竹码头','竹子每三年换一次，全村一起换，换完吃一顿椰子饭。',[('coconuts',4,1),('coconuts',61,15),('bench',50,8.8,0),('ropecoil',58,11),('lantern',0,1.4),('lantern',64,10),('hammock',48,14)],[('ferryboat_s',1,8,-1),('outrig',0,18,1),('outrig',2,6,-1),('rowboat',0,24,-1)],[(61.4,8,5,5,'thatch','#c9a45c')],old=20)
D((5840,15791),(5884,15734),CORAL,[([(-8,0),(24,0)],7),([(24,0),(56,0)],4),([(56,-5),(64,-9),(72,-4),(72,4),(64,9),(56,5)],3.4)],'贝壳码头','末端是一个圆圈，中间围着一小块水。孩子在里面学游泳，大人在圈上坐成一排。',[('bench',10,2.6,0),('bench',18,2.6,0),('basket',4,-2.4),('basket',5.4,-2.6),('shellheap',12,-2.6),('ropecoil',54,1),('lantern',24,0),('swimrope',64,0)],[('ferryboat_s',1,14,1),('outrig',1,16,-1),('dinghy',0,22,1)],[(3,1.8,5,3.2,'thatch','#c9a45c')],old=22)
D((4167,11691),(4111,11682),RED,[([(-8,0),(28,0)],4),([(28,0),(48,-12)],3.4),([(28,0),(50,10)],3.4),([(28,0),(29,.1)],9)],'南角三叉码头','左边停打鱼的，右边停钓鱼的，吵起来的时候就到中间说清楚。',[('fishtable',27,2.6,0),('potstack',40,-7.4,-.54),('potstack',44,-9.8,-.54),('rodrow',52,11,.4),('bench',42,6.6,.42),('fishbox',14,-1.2,0),('net',4,1,0,.5),('ropecoil',25,-2)],[('trawler',1,14,-1),('boat',1,14,1),('boat',2,14,1,0,.8),('rowboat',2,15,-1),('dinghy',0,16,1)],old=20)
D((20476,13509),(20416,13542),GREY,[([(-8,0),(20,0),(20,-12),(44,-12),(44,2),(62,2)],3.8),([(32,-13.9),(32,-20)],8)],'潮见折桥','走的人要拐四个弯。老人说坏运气只会走直线，追不上来。',[('seaweed',32,-19,H),('seaweed',10,1.2,0),('basket',22,-7),('bench',44,-5,0),('lantern',20,1),('lantern',44,-13),('lantern',62,2.6),('ropecoil',58,1)],[('ferryboat_s',0,82,1),('punt',0,40,-1),('boat',0,12,1,0,.8),('punt',0,8,-1)],[(33,-17.6,4.6,4,'gable','#7a6a58')],old=20)
D((13957,10760),(13893,10798),PINE,[([(-8,0),(66,0)],4.4),([(30,-2.2),(24,-20)],3.2),([(48,-2.2),(42,-22)],3.2),([(66,-9),(66,9)],6)],'长滩鱼骨码头','斜着伸出去的两根手指，是照着潮水的方向摆的，船不用转弯就能靠。',[('fishbox',20,1.2,0),('fishtable',38,-1,0),('hoist',65,-6,0,.8),('net',2,-.8,0,.6),('potstack',56,1.2),('bench',12,1.4,0),('ropecoil',30,1.6),('lantern',67,7)],[('ferryboat_s',0,48,1),('trawler',1,11,1),('trawler',2,12,1),('boat',1,11,-1,0,.8),('boat',3,10,-1,0,.9)],[(8,-.9,6,2.4,'gable','#8a5f4a')],old=22)
D((16695,10741),(16753,10709),RED,[([(-8,0),(34,0)],4),([(34,0),(40,0)],11),([(40,0),(62,-6)],3.4)],'鹭湾观鸟码头','木头平台四面都有挡板，板上留了一排小洞。鹭鸟在对面吃饭，不喜欢被人盯着。',[('bench',36,-3.6,0),('bench',36,3.6,0),('telescope',41,3),('telescope',41,-3.4),('psign',28,1.4),('ropecoil',58,-4),('planter',2,1.2)],[('ferryboat_s',2,14,1),('punt',0,18,1),('punt',0,18,-1)],[(37,0,4.6,6,'thatch','#a57c55')],old=20,berth=None)
D((21310,8221),(21305,8291),PINE,[([(-8,0),(48,0)],4.6),([(48,-14),(48,14)],6.4),([(18,2.3),(18,20)],3.6),([(32,-2.3),(32,-18)],3.4)],'风渡帆船码头','船帆在这里量尺寸，也在这里第一次吃到风。横头总有一张帆铺着，等人来缝最后一针。',[('sailcloth',46.6,-8,H),('sailcloth',8,.4,0,.7),('mast',26,1.4,0),('ropecoil',44,2),('ropecoil',30,-1.4),('winch',47,10),('flag',51,0),('bench',12,-1.6,0)],[('ferryboat_s',1,14,-1),('sailer',2,9,1),('sailer',2,9,-1),('sailer',3,9,1),('sailer',3,9,-1),('boat',0,24,-1,0,.7)],old=30)
D((6755,15278),(6735,15400),CORAL,[([(-10,0),(30,0)],7),([(30,0),(62,6),(96,0),(104,0)],4.8),([(108,-22),(108,22)],8),([(60,8),(56,22)],4)],'椰风码头','岸边一段是珊瑚石，往外变成木板，再往外是横头。热带岛屿的客人和椰子从同一条桥上走过去，方向相反。',[('coconuts',20,2),('coconuts',24,2.2),('hammock',56,20),('stall',12,-2,0),('stall',18,-2,0),('bench',80,2.6,0),('lantern',30,2.8),('lantern',30,-2.8),('ropecoil',106,-18),('planter',106,16),('basket',100,1.4)],[('ferryboat_s',2,12,-1),('ferryboat_s',2,34,-1),('outrig',0,66,-1),('outrig',3,8,1),('boat',2,38,1)],[(107,0,11,5.4,'thatch','#c9a45c',H),(56.5,19.6,4,4,'thatch','#c9a45c')],old=40)
D((16366,5516),(16373,5546),PINE,[([(-6,0),(12,0)],3.6),([(12,-6),(28,-6)],2.8),([(12,6),(28,6)],2.8),([(12,-7.4),(12,7.4)],3.4)],'东望港小船坞','U 字形的小码头，中间夹着一艘船，坐在两边就能同时修左舷和右舷。',[('sawhorse',8,.6,0,.8),('paintpots',11,-3),('ropecoil',12,5),('lantern',4,1.3)],[('raftboat',2,10,1,0,.9),('rowboat',1,8,-1),('boat',1,11,1,0,.7)],old=18)
D((4536,12100),(4533,12135),STONE,[([(-8,0),(20,0),(28,6)],4.4)],'南角灯塔补给阶','只有送灯油的船停。靠墙的铁环磨得发亮，那是一百年来同一条绳子磨出来的。',[('barrel',6,-1.4),('barrel',7,-1.2),('crate',8.4,1.4),('winch',14,1.2),('quaystep',22,-1.4,-.8,.55)],[('boat',0,16,-1,0,.8),('dinghy',0,18,1)],old=14)
D((1289,10920),(1314,10913),GREY,[([(-14,0),(18,0)],3.6),([(18,-4),(18,8)],4.4)],'守望岛登岸桥','一个星期一班船。桥头挂着一块小黑板，写着下次船来的日子，后面画一个笑脸或者一朵云。',[('psign',-8,1.4),('crate',12,1.2),('bench',17,5.6,H),('ropecoil',18,-2.8)],[('ferryboat_s',1,6,-1),('rowboat',0,24,1)],old=16)
D((8610,7296),(8624,7297),GREY,[([(-4,0),(9,0)],2.6),([(9,-9),(9,9)],2.6)],'公园划船桥','一排小船按颜色停，红的最慢，黄的会往左偏。',[('oars',0,1),('psign',-2,-.9),('lifejk',3,-.9)],[('rowboat',1,2.4,-1,1),('rowboat',1,5.4,-1,1),('rowboat',1,12.6,-1,1),('rowboat',1,15.6,-1,1),('swanboat',1,9,-1,1)],[(-1,0,3,2.6,'gable','#5f8f6a')],old=9,lamps=0)
# ===== 海上救援点: short, plain, everything within reach
D((19658,7884),(19653,7931),STEEL,[([(-10,0),(32,0)],4),([(32,-7),(32,7)],5)],'验风救援泊位','桥面是镂空的钢网，浪打上来直接漏下去。',[('winch',28,1.2),('ropecoil',31,-5),('lifejk',4,1.2)],[('lifeboat',1,7,-1),('dinghy',0,24,1)],old=14)
D((20279,7696),(20321,7733),CONC,[([(-12,0),(34,0)],8),([(34,-20),(34,18)],9),([(12,-4),(12,-16)],7)],'救援总站码头','三种船三个位置：小艇十秒就能放下水，消防船一直开着机，大船停在横头。',[('hoist',12,-13,-H),('winch',30,-14),('crate',4,2.6),('crate',5.3,2.6),('ropecoil',31,12),('stretcher',22,2.6),('lifejk',18,-3),('flag',37,17)],[('fireboat',1,19,-1),('lifeboat',0,24,1),('lifeboat',2,8,1),('dinghy',2,9,-1)],[(24,-2,8,3,'flat','#d9e0df')],old=18)
D((20715,8921),(20675,8942),STONE,[([(-10,0),(18,0),(26,8),(36,8)],5)],'守潮弯堤','用本地黑石头砌的，弯过去的那一截自己挡住浪。',[('winch',14,1.4),('lantern',36,9.6),('ropecoil',30,6.6)],[('lifeboat',0,38,1),('dinghy',0,16,1)],old=14)
D((20394,10066),(20335,10077),STEEL,[([(-10,0),(50,0)],6.6),([(26,-3.3),(26,-22)],7),([(50,-9),(50,9)],7)],'桥工厂码头','修桥的零件从这里装船。钢梁太长，只能斜着放。',[('crane',26,-14,-H,.8),('beamstack',10,1.4,.05),('beamstack',36,-1.2,0),('crate',44,1.8),('barrel',46,-2),('winch',49,6)],[('barge',0,32,1),('lifeboat',2,8,-1)],old=16,way_='lane')
D((20273,11172),(20235,11165),GREY,[([(-10,0),(24,0)],3.4),([(24,-3),(30,-3)],6)],'熄灯屿靠岸桥','没有人住，只有海鸥收过路费。',[('ropecoil',26,-1),('lifejk',2,1)],[('dinghy',0,20,1)],old=14,lamps=0)
D((26190,8003),(26157,8027),PONT,[([(-10,0),(8,0)],4),([(8,0),(34,0)],4.6),([(34,-8),(34,8)],5)],'东桥浮码头','海鸥桥下潮差大，所以整个码头会跟着水升降，走上去像踩在面包上。',[('winch',31,1.4),('ropecoil',34,-6),('lifejk',10,1.6)],[('lifeboat',2,8,-1),('dinghy',1,14,1)],old=14)
D((24767,12978),(24800,12954),CONC,[([(-10,0),(16,0)],6),([(16,3),(34,3)],3.6)],'南桥救援泊位','左半边是斜坡，小艇可以整艘拖上来过夜。',[('winch',-6,-1.6),('bollard',14,2),('lifejk',4,2)],[('lifeboat',1,10,1),('dinghy',1,8,-1)],old=14)
D((23061,9858),(23018,9891),RED,[([(-10,0),(24,0)],3.4),([(24,0),(34,0)],10),([(34,3),(44,3)],3)],'海心木台','为了看海心灯塔建的。八个角的平台，每个角对着一座镇。',[('telescope',32,-3.4),('bench',27,3.6,0),('bench',27,-3.6,0)],[('boat',2,6,1,0,.7),('punt',0,18,1)],old=14)
D((27701,8293),(27676,8284),STONE,[([(-8,0),(14,0)],4)],'东望灯脚','一块大石头凿平了顶，旁边打了三个铁环。',[('ropecoil',10,1)],[('dinghy',0,16,1)],old=12,lamps=0)
D((19222,5604),(19193,5616),CONC,[([(-8,0),(8,0)],5),([(8,-5),(22,-5)],3.4),([(8,-6.7),(8,2.5)],4)],'海缆房码头','海底电缆从平台下面钻出来，旁边的盖子不要坐，会麻。',[('cablereel',2,1),('cablereel',5,1),('winch',8,1.4)],[('boat',1,8,1,0,.85)],old=12)
D((7559,16847),(7576,16804),BAMBOO,[([(-8,0),(20,0),(32,-10)],3),([(32,-10),(36,-13)],7)],'海龟湾竹桥','晚上不点灯，因为小海龟会把灯当成月亮。',[('psign',-4,1),('ropecoil',34,-13),('basket',18,.8)],[('outrig',0,14,1),('punt',0,28,-1)],old=14,lamps=0)
# ===== 村子的小货码头: each cargo has its own way of being lifted
def C(root,aim,mat,arms,n,d,**k): return D(root,aim,mat,arms,n,d,berth='cargo',way_='lane',old=12,**k)
C((5034,1350),(5010,1339),STONE,[([(-15,0),(14,0)],14),([(14,-7),(14,16)],9)],'北角渔港小货码头','冰一块一块滑下来，鱼一箱一箱吊上去。石头台阶在朝南的一边，北风吹不到。',things=[('crane',10,8,0,.7),('icebox',2,-4),('icebox',5,-4),('fishbox',-4,4,0),('fishbox',-8,4,0),('quaystep',6,-8.4,-H,.8),('handcart',-2,-2,.2)],boats=[('coaster',1,12,-1)])
C((16505,5546),(16530,5555),CONC,[([(-14,0),(11,0)],17),([(11,-14),(11,14)],8)],'东望港小货码头','地上画了格子，格子里写着每户人家的名字，货到了自己来认。',things=[('crane',9,-7,0,.7),('palletrow',-4,-5,0),('palletrow',2,-5,0),('crate',-6,4),('crate',-4.6,4.2),('crate',-5.2,5.4),('handcart',-10,6,.5),('psign',-12,-7)],boats=[('coaster',1,14,-1),('rowboat',0,16,1)])
C((9957,748),(9947,723),TAR,[([(-14,0),(16,0)],8),([(16,-8),(16,12)],7)],'极光湾小货码头','木桩外面包了铁皮，冬天冰块漂过来会叮叮当当。',things=[('hoist',15,7,0,1),('crate',2,2),('crate',3.4,2.2),('barrel',-4,-2.6),('barrel',-3,-2.8),('barrel',-3.6,-1.8),('sledge',-9,1.4)],boats=[('trawler',1,10,-1)],roofs=[(-2,1.6,8,3.6,'gable','#7a5a48')])
C((3326,10372),(3306,10354),PINE,[([(-14,0),(14,0)],12),([(14,3),(24,3)],6)],'西湾村小货码头','造船的长木头从水上漂来，在这里用绞盘拖上岸，所以木板中间有一道凹槽。',things=[('winch',-10,0,0,1.4),('logs2',-2,-3,0),('logs2',5,-3,0),('hoist',21,4,0,.9),('ropecoil',12,4),('lumber',0,3.6,0)],boats=[('lighter',0,20,1),('rafted',0,18,-1)])
C((2054,8479),(2081,8477),STONE,[([(-14,0),(8,0)],16),([(8,-4),(20,-4)],8)],'石滩小货码头','本地片石一片一片竖着砌，浪越打越紧。石花冻装在陶罐里，罐子要人抱着上船。',things=[('jars',-4,4),('jars',-1,4),('jars',2,4),('hoist',18,-5,0,.8),('handcart',-8,-3,.2),('rack2',-6,-5.4,0)],boats=[('lighter',1,8,-1),('boat',1,6,1,0,.7)])
C((13854,10712),(13849,10738),CONC,[([(-14,0),(18,0)],8),([(18,-20),(18,-11)],6),([(18,11),(18,20)],6),([(18,-20),(18,20)],2.6)],'长滩村小货码头','两头各有一个水泥墩，中间一条窄桥连着。油罐船只碰墩子，不碰人走的地方。',things=[('pipearm',16,0,0),('barrel',4,2.6),('barrel',5,2.4),('barrel',4.4,1.4),('psign',-4,3),('ropecoil',18,-14)],boats=[('coaster',3,20,-1)])
C((15675,9599),(15677,9574),CORAL,[([(-14,0),(15,0)],13),([(4,6.5),(4,14)],9)],'青榄村小货码头','榄油桶从斜板滚下来，推的人要跟着跑。墙角有一棵榄树，建码头的时候没人舍得砍。',things=[('barrelrow',-4,-3,0),('barrelrow',2,-3,0),('hoist',12,2,0,.9),('jars',3,10),('jars',5,11),('olivepot',-11,4),('handcart',-6,3,.4)],boats=[('lighter',0,20,-1),('sailer',1,5,1)])
C((15597,13088),(15572,13090),TAR,[([(-14,0),(12,0)],9),([(12,-10),(22,0),(12,10)],7)],'南灯村小货码头','尖尖的船头形状，浪从两边分开。灯油怕晒，所以棚子比码头还大。',things=[('barrelrow',-3,0,0),('barrelrow',3,0,0),('hoist',16,0,0,.8),('lantern',22,2),('ropecoil',10,8)],boats=[('logbarge',1,8,-1),('dinghy',0,16,1)],roofs=[(-1,0,13,7,'gable','#6f7d86')])
C((20392,13396),(20373,13412),BAMBOO,[([(-14,0),(16,0)],11),([(16,-12),(16,8)],7)],'潮见村小货码头','海菜一捆一捆晒到能折断才准上船，所以码头一半的地方是晒架。',things=[('seaweed',-6,-3,0),('seaweed',0,-3,0),('seaweed',6,-3,0),('seaweed',-3,3,0),('hoist',15,-7,0,.8),('basket',10,3.6),('basket',11,2.8)],boats=[('coaster',1,10,-1),('punt',0,18,1)])
C((21177,8198),(21159,8215),RED,[([(-14,0),(20,0)],9),([(8,4.5),(8,16)],6)],'风渡村小货码头','一卷一卷的帆布怕湿，棚顶的下雨声全村都听得到。',things=[('sailrolls',-5,2,0),('sailrolls',1,2,0),('hoist',17,1,0,.9),('mast',4,-3,0),('ropecoil',8,13),('ropecoil',12,3)],boats=[('lighter',0,24,-1),('sailer',1,6,1)],roofs=[(-3,2,14,4.4,'gable','#a5684a')])
C((21766,14606),(21763,14631),BAMBOO,[([(-14,0),(8,0)],10),([(8,-14),(8,14)],8),([(8,-14),(18,-18)],5)],'竹里村小货码头','竹子不用船装，自己就是船。扎成排，撑的人站在上面，一路唱到对岸。',things=[('bamboopile',-6,-2,0),('bamboopile',1,-2,0),('bamboopile',-4,3,0),('winch',-10,2),('ropecoil',7,9),('lantern',9,-12)],boats=[('rafted',1,18,-1),('logbarge',1,20,1)])
C((24435,14349),(24455,14365),STONE,[([(-14,0),(10,0)],10),([(10,-9),(16,0),(10,9)],7)],'东角村小货码头','花要赶早上的船，所以灯比别处多一盏。地上永远有几片花瓣。',things=[('flowerbox',-6,-3),('flowerbox',-3,-3),('flowerbox',0,-3),('flowerbox',3,-3),('flowerbox',-6,3),('hoist',13,2,0,.8),('handcart',4,2.6,.3)],boats=[('lighter',1,8,-1)],lamps=2)
C((4175,11816),(4149,11806),CONC,[([(-14,0),(6,0)],13),([(6,-6),(20,-6)],6),([(6,5),(16,5)],3.4)],'南角小货码头','一长一短两条腿。长的装鱼丸，短的给来买鱼丸的人停船。',things=[('icebox',-4,-4),('icebox',-1,-4),('palletrow',2,-4,0),('hoist',17,-7,0,.8),('handcart',-8,2,.2),('stall',-6,4,0)],boats=[('coaster',1,10,-1,0,.8),('dinghy',2,5,1),('rowboat',2,5,-1)])
C((8503,15603),(8484,15584),CORAL,[([(-14,0),(4,0)],12),([(4,0),(24,0)],6),([(24,-7),(24,7)],7)],'椰影岛小货码头','椰干装在麻袋里，一袋刚好是一个人抱得动的重量，抱不动的人就管数数。',things=[('sacks',-6,-3),('sacks',-3,-3),('sacks',0,-3),('coconuts',-7,3),('coconuts',-4,3.4),('hoist',23,3,0,.8),('handcart',8,1,.1)],boats=[('lighter',2,7,-1),('outrig',1,10,1)],roofs=[(-5,-3,10,4.4,'thatch','#c9a45c')])
C((5776,15815),(5771,15789),PINE,[([(-14,0),(10,0)],8),([(10,-10),(10,0),(22,8)],6)],'贝壳岛小货码头','贝壳按大小倒进三个木槽，最小的那一槽拿去做扣子。',things=[('shellheap',-6,-2),('shellheap',-2,-2),('shellheap',2,-2,0,.7),('basket',5,2),('basket',6,2.6),('hoist',16,4,.6,.8),('ropecoil',10,-8)],boats=[('lighter',1,16,1),('outrig',1,5,-1)])
# ===== 旧城港的手指码头: six fingers, six users
for y_,x_,L_,a in((10292,11111,50,('渡轮栈桥',CONC,5.6,'大船停南面，水上巴士停北面，中间的棚子从早到晚有人在找票。',[('bench',12,-2,0),('bench',20,-2,0),('psign',3,2),('planter',40,2)],[('ferryboat',0,26,1),('waterbus',0,24,-1)],[(24,1,18,3,'flat','#c9d6da')])),
  (10346,11111,46,('工作船栈桥',PINE,4.6,'拖船、消防船和捞垃圾的小船停在一起，谁先被叫到谁先走。',[('winch',4,1),('ropecoil',16,1.4),('lifejk',24,-1.4),('barrel',30,1.4),('net',38,0,0,.5)],[('tug',0,14,1),('fireboat',0,36,1),('boat',0,16,-1),('dinghy',0,30,-1),('boat',0,38,-1,0,.8)],[(9,0,5,3,'gable','#5f7f93')])),
  (10504,11111,54,('拖网船栈桥',TAR,4.4,'拖网船回来的时候，海鸥比人先到。',[('net',10,0,0,.7),('net',22,0,0,.7),('potstack',34,1),('fishbox',44,-1,0),('hoist',50,0,0,.9)],[('trawler',0,14,1),('trawler',0,30,1),('trawler',0,46,1),('trawler',0,20,-1),('trawler',0,38,-1)],[])),
  (10532,11111,42,('卸鱼栈桥',STONE,5,'石板中间有一条浅沟，水一冲，鱼鳞就全部回海里。',[('fishtable',10,1,0),('fishtable',18,1,0),('icebox',28,-1),('handcart',34,1,.2),('fishbox',24,1.4,0)],[('trawler',0,30,1),('boat',0,14,1),('boat',0,24,-1)],[(14,.6,12,3.4,'gable','#8f5f4a')])),
  (10562,11111,58,('帆船会栈桥',RED,3.6,'绳子一律顺时针盘，新会员第一个月只学这个。',[('ropecoil',10,1),('ropecoil',20,1),('ropecoil',30,1),('ropecoil',40,1),('flag',57,0),('bench',50,-1,0)],[('sailer',0,12,1),('sailer',0,24,1),('sailer',0,36,1),('sailer',0,48,1),('sailer',0,14,-1),('sailer',0,26,-1),('sailer',0,42,-1)],[])),
  (10590,11111,36,('加油栈桥',CONC,4.2,'两支油枪，一支给船，一支给忘了加油的车。',[('fuelsign',4,1.4,H),('pump',20,0,0,.6),('barrel',30,1),('lifejk',10,-1.4)],[('boat',0,22,1),('tug',0,24,-1)],[(20,0,8,3.6,'flat','#e0c26a')])),
  ): D((x_,y_),(x_+60,y_),a[1],[([(-3,0),(L_,0)],a[2])],'旧城港'+a[0],a[3],a[4],a[5],a[6],old=13,shore=0)
# ===== rivers and lakes
D((9015,7477),(9015,7496),GREY,[([(-6,0),(3,0)],3),([(3,-22),(3,22)],3.2)],'河岸洗衣码头','三级木阶一直伸到水里，早上洗衣服，下午坐着看船。',[('basket',2,-14),('basket',2.6,-12.6),('bench',2,8,H),('bench',2,14,H),('lantern',2,0)],[('punt',1,10,-1),('rowboat',1,32,-1),('punt',1,36,-1)],old=14,lamps=0,shore=0)
_dn=next((a for a in AR if a.get('n')=='晒网场'),None)            # the drying ground: nets hang on racks in rows square to the sea wind, a lane between them, menders sit in the corner
if _dn is not None:
    g=_dn['g'];mr=g.minimum_rotated_rectangle.exterior.coords;t=max(((math.dist(p,q),math.atan2(q[1]-p[1],q[0]-p[0])) for p,q in zip(mr,mr[1:])))[1];c=g.centroid;_dn['k']='sandlot';_bz=[b['g'].buffer(1) for b in BL if b['g'].distance(g)<2];n_=0
    PT[:]=[p for p in PT if p[0]=='lamp' or not g.contains(Point(p[1:3]))]
    for i in range(-5,6):
        for j in range(-3,4):
            x,y=c.x+math.cos(t)*i*11.4-math.sin(t)*j*6.2,c.y+math.sin(t)*i*11.4+math.cos(t)*j*6.2;h=affinity.translate(affinity.rotate(box(-4.8,-1.8,4.8,1.8),t,origin=(0,0),use_radians=True),x,y)
            if j==0 or not g.buffer(-1.2).contains(h) or any(b.intersects(h) for b in _bz): continue
            n_+=1;PT.append(('netrack',x,y,t,1) if n_%5 else ('net',x,y,t,1))
    for u,v,k,a in((-9,0,'bench',0),(-6,.5,'ropecoil',0),(5,0,'bench',0),(8,.4,'basket',0),(12,0,'potstack',0)): PT.append((k,c.x+math.cos(t)*u-math.sin(t)*v,c.y+math.sin(t)*u+math.cos(t)*v,t+a,1))
    print('net racks',n_)
W['harbour']=HARB;json.dump(dict(说明='每个码头按用途单独设计。面积是平方米。木码头每 4 米一根桩，靠船一侧有系船柱、梯子和救生圈。',码头=HARB),open('/tmp/h/harbour.json','w'),ensure_ascii=False,indent=1);W['berths']=BERTH
print('HARBOUR',dict(_hn));print('left as they were',[(a['k'],[round(v) for v in a['g'].centroid.coords[0]],round(a['g'].area)) for a in AR if a['k'] in('pier','quay') and not _float(a) and not a.get('dk')])

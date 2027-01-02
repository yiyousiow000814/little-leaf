# no two yards alike: every farm is laid out anew for what it grows and where it stands; other yards that were copies of one another (threshing floors, stores, kilns) get their own arrangement. exec'd in joints.py after movers.py -> farmyards.json
import random as _r7
_fy=collections.Counter();_fylog=[];_YK=('yard','court_d','court','gravelc','sandlot','snowlot','gravel');_NB=('arcade','canopy','footbridge')
_yb=STRtree([b['g'].centroid for b in BL]);_bl0=list(BL);_rl7=[r for r in RD if r['c']!='ghost' and not r.get('tn')];_rt7=STRtree([r['l'] for r in _rl7]);_ft7=STRtree([a['g'] for a in AR if a['k'] in FIELD+('park','garden','jgarden') ]);_wt7=STRtree(WG);_kill=set();_pts7=STRtree([Point(p[1],p[2]) for p in PT]);_pk7=set();_newb=[];_newp=[]
def _frame(g):
    q=list(g.minimum_rotated_rectangle.exterior.coords);e=max(range(2),key=lambda i:math.dist(q[i],q[i+1]));return math.atan2(q[e+1][1]-q[e][1],q[e+1][0]-q[e][0])
def _rr(x,y,w,d,a): c,s=math.cos(a),math.sin(a);return Polygon([(x+u*w/2*c-v*d/2*s,y+u*w/2*s+v*d/2*c) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))])
def _shape(Y,R,ends):
    """the same ground with corners of its own: some cut round, some bevelled, a lobe where there is room; never where a way comes in"""
    g=Y.buffer(0);c=[p for p in g.simplify(1.2).exterior.coords[:-1]];keep=unary_union([Point(e).buffer(5) for e in ends]) if ends else Polygon()
    for p in c:
        r=R.uniform(2,9);z=Point(p).buffer(r)
        if z.intersects(keep): continue
        k=R.random()
        if k<.4: g=g.difference(z).union(g.intersection(z).buffer(-r*.42).buffer(r*.4))
        elif k<.7: i=c.index(p);a,b=c[i-1],c[(i+1)%len(c)];f=lambda q:(p[0]+(q[0]-p[0])*min(.45,r/max(1,math.dist(p,q))),p[1]+(q[1]-p[1])*min(.45,r/max(1,math.dist(p,q))));g=g.difference(Polygon([p,f(a),f(b)]))
    hard=[_rl7[i]['l'].buffer(_rl7[i]['w']/2+1) for i in _rt7.query(Y,predicate='dwithin',distance=20)]+[_ft7.geometries[i] for i in _ft7.query(Y,predicate='dwithin',distance=14) if _ft7.geometries[i].intersection(Y).area<20]+[WG[i].buffer(3) for i in _wt7.query(Y,predicate='dwithin',distance=14)]+[_bl0[i]['g'].buffer(2) for i in _yb.query(Y,predicate='dwithin',distance=30) if not Y.buffer(1).contains(_bl0[i]['g'].centroid)]
    for _ in range(R.choice((0,1,1,2))):
        q=Y.exterior.interpolate(R.random(),normalized=True);z=Point(q).buffer(R.uniform(5,8))
        z=z.difference(unary_union(hard)) if hard else z
        if z.area>50 and SEA.contains(z): g=g.union(z)
    g=g.buffer(-1.4).buffer(2.4,quad_segs=5).buffer(-1.);g=g.difference(unary_union(hard).intersection(g.buffer(1)).difference(Y)) if hard else g
    return max(poly(g),key=lambda u:u.area) if poly(g) else Y
def _lay(g,items,R,ends,t0):
    """each house along an edge or square to it, a way kept free from every entrance to the middle"""
    C=g.representative_point() if not g.contains(g.centroid) else g.centroid;ways=unary_union([LineString([e,(C.x,C.y)]).buffer(1.9) for e in ends]+[C.buffer(3.4)]);out=[];put=[];E=list(g.simplify(1.5).exterior.coords)
    ed=[(math.dist(a,b),a,b) for a,b in zip(E,E[1:]) if math.dist(a,b)>6]
    for w,d,it in items:
        best=None
        for q in range(70):
            if R.random()<.75 and ed:
                L,a,b=R.choices(ed,[e[0] for e in ed])[0];f=R.uniform(.1,.9);t=math.atan2(b[1]-a[1],b[0]-a[0]);m=(a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f);tt=t+(math.pi/2 if R.random()<.35 else 0);h=(d if tt==t else w)/2+1.2;n=(-math.sin(t),math.cos(t));s=1 if g.contains(Point(m[0]+n[0]*h,m[1]+n[1]*h)) else -1;x,y=m[0]+n[0]*h*s,m[1]+n[1]*h*s
            else:
                x0,y0,x1,y1=g.bounds;x,y=R.uniform(x0,x1),R.uniform(y0,y1);tt=t0+R.choice((0,math.pi/2))+R.uniform(-.12,.12)
            z=_rr(x,y,w,d,tt)
            if not g.buffer(-.7).contains(z) or z.intersects(ways) or any(z.distance(o)<2.6 for o in put): continue
            v=R.random()+z.distance(C)*.02
            if best is None or v>best[0]: best=(v,x,y,tt,z)
            if best and q>34: break
        if best: put.append(best[4]);out.append((best[1],best[2],best[3],it,w,d))
        else: _fy['building without room']+=1
    return out,put,ways
def _ends(Y): 
    o=[]
    for i in _rt7.query(Y,predicate='dwithin',distance=3):
        l=_rl7[i]['l']
        for e in(l.coords[0],l.coords[-1]):
            if Point(e).distance(Y)<3: o.append(e);break
        else: q=shapely.shortest_line(l,Y.centroid).coords[0];o.append(q)
    return o
def _clearout(Y):
    for i in _yb.query(Y.buffer(1),predicate='intersects'): _kill.add(id(_bl0[i]))
    for i in _pts7.query(Y.buffer(.5),predicate='intersects'):
        if PT[i][0] not in('hedge','zebra') and not PT[i][0].startswith('bs_'): _pk7.add(int(i))
def _things(g,put,ways,names,R,n):
    x0,y0,x1,y1=g.bounds;o=[];gi=g.buffer(-1)
    for k in names[:n]:
        for _ in range(16):
            P=Point(R.uniform(x0,x1),R.uniform(y0,y1))
            if gi.contains(P) and all(z.distance(P)>1.5 for z in put) and P.distance(ways)>.5 and all(math.dist((P.x,P.y),q)>2.6 for q in o): o.append((P.x,P.y));_newp.append((k,P.x,P.y,R.uniform(-.6,.6),R.uniform(.85,1.1) if k not in TREES else R.uniform(.6,1.1)));break
# ---- farms
_WALL={'n':['#a5563c','#8a5a3a','#7a6a4a','#b0593f','#94623c','#6f6a55','#a8783f','#5f7a68'],'e':['#4f555c','#5b4a42','#6b625a','#5a4d45','#70604f','#485560'],'t':['#c9a45c','#b98a4e','#d2b06a'],'d':['#d8bd8a','#cfa974','#e2cfa8']}
def _zone(x,y): return 'e' if x>20500 else 't' if y>14000 else 'd' if 12800<x<16800 and 6800<y<9300 else 'n'
_OUT={'wheat':[((13,20),(8,11),'gable','barn','大谷仓，门高得能开进拖车'),((6,7.5),(6,7.5),'round','silo','粮仓'),((9,13),(6,8),'gable','barn','牛棚和草料'),((8,14),(5,6),'flat','canopy','停拖车和犁的棚'),((6,8),(5,7),'gable','shed','磨面的小屋'),((5,7),(4,5),'gable','shed','农具房'),((5,6),(5,6),'round','silo','留种子的小粮仓')],
'veg':[((12,18),(5,7),'glass','greenhouse','暖房，冬天也有青菜'),((9,13),(6,8),'flat','canopy','洗菜和装箱的棚'),((5,7),(4,5),'grassroof','shed','存土豆和萝卜的地窖'),((8,12),(6,9),'gable','barn','放菜车和木箱的屋子'),((6,8),(4,5),'glass','greenhouse','育苗的小暖房'),((5,7),(4,5),'gable','shed','农具房'),((9,12),(5,6),'gable','barn','腌菜坊')],
'orch':[((11,15),(8,10),'gable','barn','存果子的凉屋，墙特别厚'),((8,10),(6,8),'gable','shed','榨果汁的房子'),((9,14),(5,6),'flat','canopy','挑果子、装木箱的棚'),((5,7),(4,5),'gable','shed','梯子和剪刀的小屋'),((6,7),(5,6),'hip','shed','熬果酱的厨房'),((5,6),(5,6),'grassroof','shed','酿果酒的地窖')]}
_THG={'wheat':['hay','tiller','cart','hay','barrow','well','hay','trough','hen','bale_y','barrel','dog','cloth','rack'],'veg':['crate','barrow','basket','well','crate','compost','cart','watertank','tray','bench','hen','cloth','pot','dog'],'orch':['crate','ladder','hive','basket','hive','barrel','crate','cart','well','bench','dog','cloth','table','swing']}
_SAY=['门口挂着三把旧镰刀','院子里的狗不叫，只会带路','每年第一筐收成放在路口，谁都可以拿','屋檐下养着一窝燕子，不准关窗','老奶奶记得每一年的雨','烟囱修过四次，还是歪的','孩子在墙上量身高，也给羊量','晚上会留一盏灯给走夜路的人','水井的盖子是一扇旧船门','两兄弟，一个管地，一个管账，从不吵架','门牌是用错了字的那块，后来舍不得换','后窗正好看得见火车，时间都是这样对的','屋里的钟快十分钟，全家都知道','冬天会把一间房借给做工的人','院子里的树是搬来那天种的','每个星期天煮一大锅汤，锅从邻居那里借来就没还','粮价写在门板上，三十年只改过两次','女儿在城里读书，信都贴在谷仓里','拖车叫小灰，谁借都要先跟它说一声','外墙一年刷一次，颜色由最小的孩子选','猫比人多','爷爷做的风向标指的是饭点','从来不锁门，因为钥匙早就丢了','门前的石头是从地里一块一块捡出来的']
_pl=collections.Counter();_yds=[a for a in AR if a['k'] in _YK];_yt7=STRtree([a['g'] for a in _yds]);_did=set()
for b in _bl0:
    u=str(b.get('use') or '');kind={'种麦子的人家':'wheat','种菜的人家':'veg','种果树的人家':'orch'}.get(u)
    if not kind: continue
    c=b['g'].centroid;q=[int(i) for i in _yt7.query(c,predicate='dwithin',distance=2) if 350<_yds[i]['g'].area<1500]
    if not q or q[0] in _did: continue
    A=_yds[q[0]];_did.add(q[0]);Y=A['g'];R=_r7.Random(int(c.x)*31+int(c.y)*7);zn=_zone(c.x,c.y);E=_ends(Y);t0=_frame(Y);_clearout(Y);g=_shape(Y,R,E);A['g']=g
    cols=_WALL[zn];hc=R.choice(cols);w,d=R.uniform(10,14.5),R.uniform(7,9);rf='thatch' if zn=='t' and R.random()<.6 else 'flat' if zn=='d' else R.choice(('gable','gable','hip'));ls=_OUT[kind][:];R.shuffle(ls);need=[ls.pop(next(i for i,z in enumerate(ls) if z[3] in('barn','greenhouse')))];ls=need+ls[:R.choice((1,2,2,3))]
    it=[(w,d,('house',rf,hc,'adobe' if zn=='d' else 'house',u+'，'+_SAY[_pl['say']%len(_SAY)]))];_pl['say']+=1
    for (a0,a1),(b0,b1),rf2,k2,use in ls:
        a_=R.uniform(a0,a1);b_=a_ if rf2=='round' else R.uniform(b0,b1);it.append((a_,b_,('out','flat' if zn=='d' and rf2=='gable' else rf2,'#cfe3e2' if rf2=='glass' else '#c9b48a' if rf2=='flat' else R.choice(cols+['#8b8f88'] if rf2!='round' else ['#b9bdb6','#c4b48e','#a5a9a4']),k2,use)))
    o,put,ways=_lay(g,it,R,E,t0)
    if not o or o[0][3][0]!='house': _fy['farm kept small']+=1
    for x,y,t,(role,rf2,col,k2,use),w2,d2 in o:
        parts=[(x,y,w2,d2,t,rf2,col)]
        if role=='house' and rf2!='flat':
            m=R.choice((0,1,2,3));c_,s_=math.cos(t),math.sin(t)
            if m:
                sd=R.choice((-1,1));e_=R.choice((-1,1));ww,wd=R.uniform(4.4,6),R.uniform(4,6);ou=(0 if m==3 else e_*(w2/2-ww/2));z=_rr(x+ou*c_-sd*(d2/2+wd/2-.6)*s_,y+ou*s_+sd*(d2/2+wd/2-.6)*c_,ww,wd,t)
                if g.contains(z) and not z.intersects(ways) and not any(z.distance(p)<1.8 for p in put[1:]): cc=z.centroid;parts.append((cc.x,cc.y,ww,wd,t+(math.pi/2 if rf2=='gable' else 0) if 0 else t,rf2,col));put.append(z)
        _newb.append(dict(k=k2,g=unary_union([_rr(*p[:5]) for p in parts]),parts=parts,n=None,a=None,h=1,use=use))
    # a plot for the kitchen, then things that show the work
    for _ in range(12):
        x0,y0,x1,y1=g.bounds;z=_rr(R.uniform(x0,x1),R.uniform(y0,y1),R.uniform(6,10),R.uniform(4,6),t0)
        if g.buffer(-.8).contains(z) and not z.intersects(ways) and not any(z.distance(p)<1.2 for p in put): AR.append(dict(k='veg',g=z,a=t0,pri=2.1));put.append(z);break
    nm=_THG[kind][:];R.shuffle(nm);tr={'e':'redmaple','t':'palm','d':'palm','n':'round'}[zn];_things(g,put,ways,[tr,'orange_t' if kind=='orch' else tr]+nm,R,R.randint(7,11));_fy['farm laid out anew: '+kind]+=1;_fylog.append((round(c.x),round(c.y),kind,len(o)))
# ---- other yards that are copies of one another
_sig=collections.defaultdict(list)
for j,A in enumerate(_yds):
    if j in _did or not 250<A['g'].area<5200: continue
    q=[_bl0[i] for i in _yb.query(A['g'],predicate='intersects') if id(_bl0[i]) not in _kill]
    if not 1<=len(q)<=5 or any(b.get('a') or b['k'] in('station','school','hospital','temple','machiya','shop_b','public') for b in q): continue
    if len(_yt7.query(A['g'].centroid,predicate='intersects'))>1: continue
    _sig[(A['k'],round(A['g'].area/60),tuple(sorted((b['k'],round(b['parts'][0][2]),round(b['parts'][0][3])) for b in q)))].append((A,q))
for s,v in _sig.items():
    if len(v)<2: continue
    for m,(A,q) in enumerate(v):
        Y=A['g'];c=Y.centroid;R=_r7.Random(int(c.x)*13+int(c.y)*3+m);E=_ends(Y);t0=_frame(Y);pi=[int(i) for i in _pts7.query(Y,predicate='intersects') if PT[i][0] not in('hedge','zebra')];names=[PT[i][0] for i in pi]
        if any(b['n'] for b in q) or m==0: _fy['copy left as the first of its kind']+=m==0;
        if m==0: continue
        for try_ in range(7):                             # other corners, other sizes, at last the same ground with tighter houses
            g=_shape(Y,R,E) if try_<5 else Y;it=[];h_=1-.03*try_
            for b in sorted(q,key=lambda b:-b['g'].area):
                f=R.uniform(.86,1.08)*h_;w,d=b['parts'][0][2]*f,b['parts'][0][3]*(R.uniform(.88,1.08)*h_ if b['parts'][0][5]!='round' else f);it.append((w,d,b))
            o,put,ways=_lay(g,it,R,E,t0)
            if len(o)==len(it): break
        if len(o)<len(it):
            for b in q: p=b['parts'][0];b['parts']=[(*p[:6],R.choice(_WALL[_zone(p[0],p[1])]) if p[5] not in('round','glass') else p[6])]+list(b['parts'][1:])
            _fy['copy kept in place, other colours and things']+=1;continue
        A['g']=g
        for x,y,t,b,w,d in o:
            p=b['parts'][0];col=R.choice(_WALL[_zone(x,y)]) if p[5] not in('round','glass') and R.random()<.7 else p[6];old=b['g'].centroid;b['parts']=[(x,y,w,d,t,p[5],col)];b['g']=_rr(x,y,w,d,t)
            if b.get('n'):
                for z in W['pois']:
                    if z['n']==b['n']: z['x'],z['y']=x,y
        _pk7.update(pi);_things(g,put,ways,names,R,60);_fy['copied yard given its own plan']+=1
BL[:]=[b for b in BL if id(b) not in _kill]+_newb;PT[:]=[p for i,p in enumerate(PT) if i not in _pk7]+_newp
json.dump(_fylog,open('/tmp/h/farmyards.json','w'));print('farmyards',dict(_fy),flush=True)

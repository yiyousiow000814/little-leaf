# the lines added in the fourth round (exec'd in build.py): 横贯线 and 外环线 on the big island, the sea bridge, the loop and the coast branch of 眠风.
q_=18                                         # rast() reads this; the loop above uses the name for something else
def _res(p,d=12): l=LineString(p);return np.array([l.interpolate(i/max(1,int(l.length/d)),normalized=True).coords[0] for i in range(max(1,int(l.length/d))+1)])
def _addline(n,co,sig=5,lock=(),**k):
    c=_res(co);g=ndi.gaussian_filter1d(c,sig,axis=0,mode='nearest');g[0],g[-1]=c[0],c[-1]
    for a,b in lock:                             # on the first or last metres the branch lies exactly on the line it leaves, then eases away: a real switch
        L,m=b,len(g);idx=range(m) if a==0 else range(m-1,-1,-1)
        for q,i in enumerate(idx):
            w=np.clip(1-(q-10)/9,0,1);w=w*w*(3-2*w)
            if w<=0: break
            z=L.interpolate(L.project(Point(g[i])));g[i]=g[i]*(1-w)+np.array([z.x,z.y])*w
    r=dict(l=LineString(g),w=4,n=n,isl=1,**k);structures(r,45,13,7)
    _hs=[Point(q[0],q[1]).buffer(190) for q in STAT]
    sea=r['l'].difference(LAND.buffer(-14));sea=[u for u in getattr(sea,'geoms',[sea]) if u.length>40];su=unary_union(sea).buffer(20) if sea else Point(0,0);r['br']=[u for u in r['br'] if not u.intersects(su) and not any(u.intersects(h_) for h_ in _hs)]+sea;r['tn']=[u for u in r['tn'] if not u.intersects(su) and not any(u.intersects(h_) for h_ in _hs)]
    rails.append(r);print('rail',n,round(r['l'].length),'bridges',[round(u.length) for u in r['br']],'tunnels',[round(u.length) for u in r['tn']]);return r['l']
from shapely.ops import substring as _sst
STAT=[p.st for p in PL.values() if getattr(p,'st',None)]+list(STJ.values())+[SK(11560-1090,12190-70)]
def _on(l,s,d,L=230): return [l.interpolate(min(l.length,max(0,s+d*t))).coords[0] for t in range(0,L+1,12)]          # along l from s in direction d
def _leg(pts): return list(route(pts,Hs,Cl,.02,2500,7,.25).coords)
_rl=lambda n:next(r['l'] for r in rails if r['n']==n and r.get('isl'))
def _rad(P,k=5):                              # radius at every point of an evenly spaced line
    R=np.full(len(P),1e9);a,b,c=P[:-2*k],P[k:-k],P[2*k:];A=np.abs((b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]))/2
    R[k:-k]=np.hypot(*(b-a).T)*np.hypot(*(c-b).T)*np.hypot(*(c-a).T)/np.maximum(4*A,1e-6);return R
_SAX=[(*p.st,{'雾泉乡':90,'鹿鸣原':110,'千层湾':80,'樱花小镇':130,'灯河港':95,'白鹤城':120,'雪山村庄':130}.get(n,215)) for n,p in PL.items() if getattr(p,'st',None)]+[(*SK(11560-1090,12190-70),math.pi/2,75)]
def track(n,pts,Rm=300,lock=(),st=(),add=1,free=0):
    """a railway drawn the way engineers do it: through the given points, straight at the stations, no curve tighter than Rm"""
    P=[]
    for q in pts: P+=(list(q) if isinstance(q,list) else [q])
    raw=[q for q in pts];co=[];cur=[]
    dense=[isinstance(q,list) for q in pts];ctl=[]
    for q,dn in zip(pts,dense): ctl+=[tuple(v) for v in (q[::6]+[q[-1]] if dn and len(q)>6 else q)] if dn else [tuple(q)]
    g=_res(smooth(ctl,10),12);keep=np.zeros(len(g))
    ax=[z for z in _SAX if min(math.dist(z[:2],c_) for c_ in g[::4])<60]
    def pin(g):
        k=np.zeros(len(g))
        for x,y,a,L in ax:
            u=(g[:,0]-x)*math.cos(a)+(g[:,1]-y)*math.sin(a);v=-(g[:,0]-x)*math.sin(a)+(g[:,1]-y)*math.cos(a);w=(np.abs(u)<L)*(np.abs(v)<120);g=g-np.outer(v*w,(-math.sin(a),math.cos(a)));k=np.maximum(k,(np.abs(u)<L)*(np.abs(v)<120))
        m=len(g)
        for e,l in lock:
            I=np.arange(m) if e==0 else np.arange(m-1,-1,-1)
            for q,i in enumerate(I[:11]):
                w=1.;z=l.interpolate(l.project(Point(g[i])));g[i]=g[i]*(1-w)+np.array([z.x,z.y])*w;k[i]=max(k[i],w)
        return g,k
    from scipy.sparse import diags,eye;from scipy.sparse.linalg import spsolve
    g,k=pin(g);m=len(g);al=np.ones(m);D2=diags([1.,-2.,1.],[0,1,2],shape=(m-2,m));D3=diags([-1.,3.,-3.,1.],[0,1,2,3],shape=(m-3,m));K_=(D2.T@D2*30+D3.T@D3*400).tocsr();g0=g.copy()
    for it in range(60):                      # a steel ruler bent through the points: stiff where a curve is still too tight, held fast at the stations and switches
        fz=k>.5;A=diags(np.where(fz,1e7,al))+K_;g=np.stack([spsolve(A.tocsc(),np.where(fz,1e7,al)*g0[:,c]) for c in(0,1)],1)
        R=_rad(g);bad=R<Rm
        if not bad.any(): break
        al=np.where(ndi.binary_dilation(bad,iterations=8+it//5),np.maximum(al*.7,3e-6),al)
    r=dict(l=LineString(g),w=4,n=n,isl=1);structures(r,45,13,7);_hs=[Point(q[0],q[1]).buffer(190) for q in STAT]
    sea=r['l'].difference(LAND.buffer(-14));sea=[u for u in getattr(sea,'geoms',[sea]) if u.length>40];su=unary_union(sea).buffer(20) if sea else Point(0,0)
    f=lambda L_:[u for u in L_ if not u.intersects(su) and not any(u.intersects(h_) for h_ in _hs)];r['br'],r['tn']=f(r['br'])+sea,f(r['tn'])
    if add: rails.append(r)
    R=_rad(g);i=int(R.argmin());wt=r['l'].intersection(WATER);print('track',n,round(r['l'].length),'min R',round(R[i]),[round(v) for v in g[i]],'steps',it,'in water',[round(u.length) for u in getattr(wt,'geoms',[wt]) if u.length>90],'tn',[round(u.length) for u in r['tn']]);return r
def retrack(n,pts,Rm):
    o=next(r for r in rails if r['n']==n and r.get('isl'));r=track(n,[_on(o['l'],0,1,330)]+pts,Rm,[(0,o['l'])],add=0);o.update(l=r['l'],br=r['br'],tn=r['tn']);return o['l']
h=hc;ST9={n:p.st for n,p in PL.items() if getattr(p,'st',None)}
fx,fy,_=ST9['森林小镇'];wx,wy,_=ST9['沙漠绿洲'];sx,sy,sa=ST9['海边小镇'];ox,oy,oa=ST9['欧洲旧城区'];mx,my,_=ST9['雪山村庄']
A9=lambda n,*u:[(ST9[n][0]+math.cos(ST9[n][2])*d,ST9[n][1]+math.sin(ST9[n][2])*d) for d in u]
_snow=retrack('雪山线',[(9335,5850),(9520,5480),(9850,5100),(10300,4780),(10800,4560),(11180,4300),(mx,3850)]+A9('雪山村庄',-230,-100,0,60) if ST9['雪山村庄'][2]<0 else [(9335,5850),(9520,5480),(9850,5100),(10300,4780),(10800,4560),(11180,4300),(mx,3850),(mx,my+230),(mx,my+100),(mx,my),(mx,my-60)],220)
_sea=retrack('海边线',[_leg([(8500,8180),(6700,8800),(6100,10000)])]+A9('海边小镇',-420,-230,-100,0,60),300)
_old=_rl('旧城线')
# 横贯线
H1=track('横贯线',A9('森林小镇',90,0,-100,-230)+[(4080,7400),_leg([(4330,7330),(5084,7830),(6200,7450),(8100,8290)])]+[_on(_sea,560,-1)],300,[(1,_sea)])['l']
H2=track('横贯线',[_on(_snow,120,1),(9420,5880),(9760,5760),_leg([(10300,5980),(11050,6430),(12420,7000),(13500,7960)])]+A9('沙漠绿洲',-230,-100,0,110,230)+[(15100,8080),(15700,7880),(16300,7760),(16887,7706),(17600,7670),(18406,7630),(18900,7665),(19300,7740),(19700,7770),(20100,7690),(20500,7590),(20800,7560),(21040,7560),(21290,7560)],300,[(0,_snow)])['l'];H3=H2
# 北岸线
N1=track('北岸线',[_on(_snow,150,1),(9180,5800),_leg([(8800,5480),(7749,5190),(5890,6000),(5080,5300),(4940,4300)]),(4830,3640),(4520,3260),(4200,2900),(3900,2640),(3560,2400),(3420,2160),(3620,1980),(4150,2030),(4700,2010),(5040,1830),(5200,1540),(5218,1400),(5176,1180)],220,[(0,_snow)])['l']
# 南环线 and 半岛线: through 旧城 and out over the river
e0=_sea.length-60-470
K1=track('南环线',A9('森林小镇',-90,0,100,230)+[(3850,8250),_leg([(3730,8700),(4130,10250),(5400,10250)]),(5760,10080)]+[_on(_sea,e0,1)],200,[(0,H1),(1,_sea)])['l']
K2=track('南环线',[_on(_sea,e0+230,-1),(6230,9900),_leg([(6560,9800),(8800,10150)])]+A9('欧洲旧城区',-400,-230,0,100,230)+[(10450,9635),(10700,9480),(10850,9200),_leg([(10980,8950),(13300,8300)])]+A9('沙漠绿洲',-420,-230,-100,0),200,[(0,_sea),(1,H2)])['l']
_old=retrack('旧城线',[(9355,8600),(9350,9200),(9350,9600),(9420,9850)]+A9('欧洲旧城区',-230,-100,0),160) if 0 else _old
k0=K2.project(Point(10330,9680))
M1=track('半岛线',[_on(K2,k0-115,1),_leg([(10950,9500),(12700,8760),(14950,9680),(16350,10900),(16300,12550)]),(16205,12700),(16160,12790)],250,[(0,K2)])['l']
# 眠风: one line past every town
LOOP9=[(21290,7560),(21400,7560),(21510,7560),(21640,7560),(21753,7513),(21800,7400),(21779,7320),(21720,7220),(21660,7135),(21639,7055),(21686,6942),(21799,6895),(21879,6916),(21975,6971),(22090,7070),(22220,7112),(22370,7140),(22500,7132),(22620,7108),(22760,7092),(22900,7085),(23000,7081),(23090,7078),(23290,7070),(23600,7080),(23900,7120),(24200,7180),(24420,7204),(24600,7206),(24820,7206),(25040,7206),(25260,7206),(25500,7220),(25740,7290),(25930,7450),(26020,7700),(26035,8000),(26020,8400),(26010,8700),(26003,8950),(26000,9150),(26000,9310),(26000,9460),(25975,9640),(25890,9840),(25800,10010),(25762,10170),(25760,10350),(25760,10530),(25775,10700),(25850,10930),(25990,11180),(26130,11420),(26240,11650),(26285,11850),(26290,12030),(26290,12200),(26240,12420),(26080,12640),(25830,12800),(25500,12880),(25100,12890),(24850,12900),(24620,12980),(24500,13130),(24470,13260),(24470,13360),(24460,13520),(24370,13660),(24220,13780),(24080,13920),(23950,14090),(23800,14190),(23600,14200),(23400,14250),(23226,14316),(23088,14389),(22950,14462),(22750,14510),(22450,14490),(22150,14400),(21900,14240),(21740,14040),(21735,13800),(21790,13560),(21830,13360),(21765,13195),(21600,13106),(21410,13106),(21200,13106),(20950,13115),(20760,13155),(20580,13150),(20440,13070),(20365,12960),(20360,12830),(20410,12700),(20508,12560),(20508,12490),(20508,12400),(20505,12250),(20480,12050),(20440,11850),(20395,11600),(20352,11380),(20345,11150),(20375,10900),(20440,10650),(20515,10380),(20560,10000),(20590,9650),(20680,9300),(20750,8930),(20770,8600),(20770,8300),(20775,8050),(20810,7850),(20910,7670),(21060,7570),(21180,7560),(21290,7560)]
LP9=track('眠风环线',LOOP9,150)['l']
exec(open('/tmp/h/vert.py').read());rail_heights()
# village halts: a straight enough piece of the line nearest the village
HALT={}
def halt(n,L,v,d='',side=None,plat=1,col='#a5563c',near=700,at=None):
    hx,hy=h[v];s=L.project(Point(hx,hy));b=None
    if at: s=L.project(Point(at));hx,hy=at if False else (hx,hy)
    for t in range(*((-160,161,20) if at else (-700,701,20))):
        u=s+t
        if not 120<u<L.length-120: continue
        p,q,r=[L.interpolate(u+k) for k in(-46,0,46)];off_=LineString([p.coords[0],r.coords[0]]).distance(q);X=[g for z in rails if z.get('isl') for g in(z.get('tn') or []) if g.distance(q)<60];_z9=next(z for z in rails if z['l'] is L);_i9=int(round(u/L.length*(len(_z9['vz'])-1)));_d9=abs(_z9['vz'][_i9]-hz(q.x,q.y))+(20 if _z9['vk'][_i9] in(4,5) else 0)
        if X or abs(hz(p.x,p.y)-hz(r.x,r.y))>9 or min((z['l'].distance(q) for z in roads if z['c'] not in('ghost','trail')),default=99)<38: continue
        c=abs(t)/(200 if at else 420)+off_*1.4+(0 if at else q.distance(Point(hx,hy))/500)+_d9/1.6
        if b is None or c<b[0]: b=(c,q,math.atan2(r.y-p.y,r.x-p.x))
    if at and b is None: u=L.project(Point(at));p,q,r=[L.interpolate(u+k) for k in(-46,0,46)];b=(0,q,math.atan2(r.y-p.y,r.x-p.x))
    if b is None: print('NO HALT',n);return
    q,a=b[1],b[2];sd=side or (1 if (-(hx-q.x)*math.sin(a)+(hy-q.y)*math.cos(a))>0 else -1);P=Place(n,q.x/9,q.y/9);station(P,n,0,0,a,70,sd,'gable',col,plat,d,16);HALT[n]=(q.x,q.y,a);STAT.append((q.x,q.y,a));STJ[n]=(q.x,q.y,a)
    t=off(q.x,q.y,a,0,sd*36);z=min((z for z in roads if z['c'] in('hw','rural','street','lane') and z['l'].distance(Point(t))<900),key=lambda z:z['l'].distance(Point(t)),default=None)
    if z: k=z['l'].interpolate(z['l'].project(Point(t)));l=route([t,(k.x,k.y)],Hq,Cr,.085,420,2.6,.3) if k.distance(Point(t))>60 else LineString([t,(k.x,k.y)]);roads.append(dict(c='rural',n=None,l=l,w=4.6,isl=1))
    print('halt',n,round(q.x),round(q.y),round(q.distance(Point(hx,hy))))
halt('半山驿站',H1,'半山驿','站长也卖热豆汤。');halt('落羽站',H1,'落羽村','站台边上有鹅，火车来的时候会排队让开。');halt('东岔口站',H2,'东岔口','三条公路和一条铁路都在这里碰头。');halt('风沙站',H2,'风沙驿','风大的日子，站名牌要先擦一擦才看得见。')
halt('西湾站',K1,'西湾村','出站走下坡就是海。');halt('盐田站',K2,'盐田村','站台上看得见一格一格的盐田。',at=(9080,10050));halt('渡口站',K2,'渡口村','下车沿着河走一段，就到渡船的码头。',at=(10880,9170));halt('风草站',H3,'风草村','四面都是草，站台是唯一挡风的地方。')
halt('海门站',H3,'海门村','过海以前的最后一站。',plat=2)
halt('桥头站',N1,'桥头村','出站走一条田边小路，十来分钟到村口的古桥。');halt('湖尾站',N1,'湖尾村','下车走到湖边十分钟，走得慢的人十五分钟。');halt('北角站',N1,'北角渔港','每天最早的一班车，前两节装的是鱼。',col='#5f7f93',at=(5172,1290))
halt('青榄站',M1,'青榄村','站前晒着一排排青榄。',col='#8a9a5c');halt('鹭湾站',M1,'鹭湾村','听见鹭鸶叫，就是快到站了。',col='#6f93a0');halt('南灯站',M1,'南灯村','铁路到这里为止，再往前只有灯塔。',at=(16245,12636),plat=2,col='#c0704f')
h.setdefault('雪笠村',(PL['雪笠村'].x,PL['雪笠村'].y) if '雪笠村' in PL else (21900,6330));halt('雪笠站',LP9,'雪笠村','贴着雪山脚的小站，观光列车在这里停十二分钟，大家都下车看山。',col='#6f7d86',at=(21930,6946))
exec(open('/tmp/h/depot.py').read())

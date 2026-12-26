# the islets the trains cross: watching the line and getting a stopped train off the sea. Nobody lives here (exec'd in polish12.py)
SEAP=[];_LAY=[]                                          # posts for the rescue table (seabridge.py); points that must lie at rail height (terrain.py)
class Rl:                                                # a frame that follows the track: u along it, v to its right
    def __init__(f,n,x,y): f.r=min((r for r in rails if r['n']==n),key=lambda r:r['l'].distance(Point(x,y)));f.l=f.r['l'];f.s0=f.l.project(Point(x,y))
    def an(f,u=0): a,b=f.l.interpolate(f.s0+u-3),f.l.interpolate(f.s0+u+3);return math.atan2(b.y-a.y,b.x-a.x)
    def __call__(f,u,v): p=f.l.interpolate(f.s0+u);t=f.an(u);return p.x-math.sin(t)*v,p.y+math.cos(t)*v
    def par(f,u0,u1,v): return LineString([f(u,v(u) if callable(v) else v) for u in np.linspace(u0,u1,max(3,int(abs(u1-u0)/4)))])
    def z(f,u): return float(np.interp(f.s0+u,f.r['vs'],f.r['vz']))
def refuge(s,f,u0,u1,sd,name='避险站台',roof=.5):         # a platform where a train that can still roll stops, and everybody gets off dry
    g=f.par(u0,u1,sd*5.6).buffer(2.6,cap_style=2);areas.append(dict(k='platform',g=g,a=f.an((u0+u1)/2),pri=3.2));s.keep.append(g.buffer(2));_LAY.extend([(*f(u,sd*v),f.z(u)-.4,3.) for u in np.arange(u0,u1+1,4) for v in(5,9)])
    m=(u0+u1)/2;L=(u1-u0)*roof;n=max(1,round(L/14))
    for i in range(n): u=m-L/2+(i+.5)*L/n;p=f(u,sd*6.4);blds.append(dict(parts=[(p[0],p[1],L/n+.2,3,f.an(u),'flat','#7f949b')],k='canopy',n=None,a=None,h=1,g=_r12(p[0],p[1],L/n,3,f.an(u)),use='避险站台的雨棚，下面有长椅、饮水和毯子箱',public=1))
    for u in np.arange(u0+4,u1-2,17): pts.append(('lamp',*f(u,sd*7.8),0,1))
    for u in(u0+7,u1-7): pts.append(('sospole',*f(u,sd*7.2),f.an(u),1))
    q=f(m,sd*13);labels.append(dict(c='part',t=name,x=q[0],y=q[1]));return f(m,sd*9.5)
def siding(s,f,u0,u1,sd,v,cars):                         # leaves the running line on its tangent; the rescue engine always stands ready on it
    e=62;h=lambda u:sd*v*(lambda t:t*t*(3-2*t))(min(1,max(0,(u-u0)/e)));l=f.par(u0,u1,h);rails.append(dict(l=l,w=3.4,n=None,sd=1,br=[],tn=[],dep='救援'))
    s.keep.append(l.buffer(4.5));_LAY.extend([(*f(u,h(u)),f.z(u)-.6,2.6) for u in np.arange(u0,u1+1,4)]);t=f.an(u1);pts.append(('bollard',*f(u1+1.5,sd*v),t,1));u=u1-11
    g=f.par(u0+e*.8,u1+3,sd*v).buffer(4.2,cap_style=2);areas.append(dict(k='gravelc',g=g,a=t,pri=.8))
    for k in cars: pts.append((k,*f(u,sd*v),f.an(u),1));u-=17.5
    return f(u1-20,sd*(v+4))
_o=lambda s,p:(p[0]-s.x,p[1]-s.y)
def mast(s,u,v,q=None): s.pt('cctv',u,v,s.r.uniform(0,6),1.3,q)
def kit(s,q,*ks):                                        # what stands beside a hut
    for i,k in enumerate(ks): s.pt(k,q[0]*0+(8+i*3.6),(-3,2,5)[i%3],0,1,q) if q else 0
# ---- 验风屿: before the first bridge every train is looked at while it runs past
s=isle(19694,7782,'验风屿');f=Rl('横贯线',19705,7770);p=refuge(s,f,-62,50,1,roof=.4);d=s.dock(1.9,40,3.4,'lifeboat',head=8)
a=s.b(*_o(s,f(-86,22)),18,9,'flat','#5f7f8f','四面墙的屏幕，看风速、车轮温度和前面三座桥。两个人一班，下班就坐火车回去','验风监控站',h=2,k='ware',a=f.an(-80),ell=(6,6,-5,'#e9dfcb'));b=s.b(*_o(s,f(4,26)),20,9,'gable','#a98b5f','装得下一整列车的人，有炉子、热水和三天的干粮','验风避险屋',k='ware',a=f.an(0))
for u in(-104,86): pts.append(('detframe',*f(u,0),f.an(u),1));pts.append(('cctv',*f(u+5,-6),.4,1.2))
s.way(d,door(b,8,0),p);s.way(door(b,8,0),door(a,8,0));s.pt('windsock',-15,-2,0,1.5,a);mast(s,-13,5,a);[s.pt('solar',-6+i*4,9,0,1,a) for i in range(4)];s.pt('watertank',14,0,0,1,b);s.pt('box' if 0 else 'crate',13,4,0,1,b);s.pt('board',-12,6,0,1,b);q=f(86,14);labels.append(dict(c='part',t='车轮检查门',x=q[0],y=q[1]))
s.poi('wind','验风监控站','风速过二十米，海上的火车一律先停在岸边。每列车从检查门下面开过，哪个车轮太热，这里先知道。',a);s.poi('hut','验风避险屋','平时锁着，钥匙就挂在门边的玻璃盒里。墙上写着：先喝水，再点名，然后等我们。',b,0);SEAP.append(dict(n='验风屿',at=(s.x,s.y),dock=s.dt,manned='两人一班',boats=1,loco=None))
# ---- 桥救屿: the head post, between the two lines
s=isle(20236,7641,'桥救屿');f=Rl('横贯线',20244,7652);p=refuge(s,f,-66,34,1,roof=.45);w=siding(s,f,-96,84,-1,11,('rescueloco','cranecar'))
d=s.dock(.9,48,4.4,'lifeboat',head=8);dn,dt=s.dn,s.dt;[pts.append((k,dt[0]-dn[0]*z_-dn[1]*o_,dt[1]-dn[1]*z_+dn[0]*o_,math.atan2(dn[1],dn[0]),1)) for k,z_,o_ in(('fireboat',14,-6.4),)]
a=s.b(*_o(s,f(-40,24)),22,11,'flat','#46707f','九座海桥的画面都接到这里，还有一条直通两边车站的电话','海上铁路监控中心',k='ware',h=2,a=f.an(-40),ell=(6,8,0,'#dfe6e4'));b=s.b(*_o(s,f(34,34)),18,11,'gable','#c0574a','一艘救人，一艘救火，门一开就能下水','海上救援总站',k='ware',h=2,ell=(6,8,0,'#f0ece2'));c=s.b(*_o(s,f(-4,30)),20,9,'gable','#d9a55c','三百条毯子，一口大锅，还有给小孩的蜡笔','桥救避险屋',k='ware',a=f.an(0))
q=s.put(-58,22,17,17,sm=.5);s.pt('helipad',0,0,0,1,q) if q else 0;s.way(d,door(b,8,0),door(c,7,0),door(a,8,0),q);s.way(door(c,7,0),p);mast(s,-15,-2,a);s.pt('radar',0,-1,0,1,a);s.pt('flag',13,5,0,1,b);s.pt('solar',0,9,0,1,a);s.pt('solar',4,9,0,1,a);s.pt('watertank',13,2,0,1,c);s.pt('buoy',12,7,0,1,b);s.pt('beacon',0,-10,0,1,q) if q else 0
labels.append(dict(c='part',t='救援机车',x=w[0],y=w[1]-7));s.poi('eye','海上铁路监控中心','一整面墙的画面，日夜都有人看。火车在海上停住超过一分钟，这里的灯就会变红，不用等司机打电话。',a,2);s.poi('fire','海上救援总站','接到红灯，船先出发，救援机车跟着上桥。能拖就拖回屿上，拖不动就让旁边那条轨道的车来接人，最后才用船。',b)
s.poi('train','救援机车','烧油的，停电也能跑。旁边挂着一节吊车，钥匙从来不拔。',w,0);SEAP.append(dict(n='桥救屿',at=(s.x,s.y),dock=s.dt,manned='日夜都有人',boats=2,loco=('横贯线',f.s0+60)))
# ---- 守潮屿: nobody there; the light and the eyes are worked from 桥救屿
s=isle(20800,8929,'守潮屿');f=Rl('眠风环线',20775,8890);p=refuge(s,f,-56,48,-1 if s.x>f(0,0)[0] and f(0,9)[0]<f(0,0)[0] else 1,roof=.4);d=s.dock(3.2,40,3,None)
a=s.b(*_o(s,(p[0]+26,p[1]-36)),7,7,'cone','#c96f4f','灯由监控中心遥控，也看着桥墩有没有被船碰到','航道信号塔',k='lighthouse',h=6);b=s.b(*_o(s,(p[0]+22,p[1]+8)),15,8,'gable','#6f8f9a','没有人看守，门推得开，里面有灯、水、毯子和电话','守潮避险屋',k='ware')
s.way(door(b,7),p);s.way(door(b,7),door(a,7));xy=(s.dk[0],s.dk[1]);s.way(xy,(f(26,-9) if f(26,-9)[0]<f(26,0)[0] else f(26,9)),(f(26,9) if f(26,-9)[0]<f(26,0)[0] else f(26,-9)),door(b,7));mast(s,8,0,a);[s.pt('solar',11+i*4,-2,0,1,b) for i in range(3)];s.pt('watertank',-10,2,0,1,b);s.pt('stake_r',-16,24,0,1.6,free=1,q=s.dk);s.pt('stake_g',-26,-22,0,1.6,free=1,q=s.dk);s.many(('round','pine'),14,20,0,60)
s.poi('light','航道信号塔','货轮比桥墩间的空隙窄不了多少。绿灯亮一刻钟，只让一艘过。桥墩上有感应器，碰一下，火车马上停。',a);s.poi('hut','守潮避险屋','没有人住。每个星期有人坐船来换水、试电话，走之前在墙上签一个名。',b,0);SEAP.append(dict(n='守潮屿',at=(s.x,s.y),dock=s.dt,manned='无人，监控中心遥控',boats=0,loco=None))
# ---- 桥工屿: whatever breaks on the bridges is mended from here
s=isle(20553,9991,'桥工屿');f=Rl('眠风环线',20558,9960);sd=1 if f(0,9)[0]<f(0,0)[0] else -1;p=refuge(s,f,-60,60,sd,roof=.45);w=siding(s,f,-150,90,-sd,12,('rescueloco','cranecar','flatcar'))
d=s.dock(2.7,52,5,'barge',head=10);dn,dt=s.dn,s.dt;pts.append(('lifeboat',dt[0]-dn[0]*12+dn[1]*6.6,dt[1]-dn[1]*12-dn[0]*6.6,math.atan2(dn[1],dn[0]),1))
a=s.b(-64,96,30,13,'gable','#8a5a4a','锯轨、打螺丝、调油漆，全在这里','桥工厂',k='factory',h=2,ell=(9,9,0,'#a39a8c'));b=s.b(-72,56,16,9,'flat','#c8bfae','墙上挂着安全带、头灯和九座桥的图纸','抢修值班室',k='ware');c=s.b(*_o(s,(p[0]-20,p[1]+4)),20,9,'gable','#d9a55c','等车修好的人在这里喝热汤','桥工避险屋',k='ware')
g=s.put(-44,140,34,20);s.box('yard',g,34,20);s.pt('gantry',0,0,0,.8,g);[s.pt('logs',-12+i*6,6,1.57,.9,g) for i in range(3)];s.way(d,door(a,10),door(b,8),door(c,8),p);s.way(door(a,10),g);s.pt('crane_b',10,-6,.4,1,g);s.pt('chimney',19,-3,0,1,a);s.pt('watertank',13,0,0,1,c);mast(s,-12,-3,b);[s.pt('solar',-6+i*4,-8,0,1,b) for i in range(3)]
e=s.put(76,-30,14,14);areas.append(dict(k='court',g=Point(e).buffer(8),a=0));s.pt('stele',0,0,0,1.5,e);s.pt('bench',0,6,0,1,e)
s.poi('hammer','桥工厂','桥从这一头漆到那一头要六年，漆完又要从头开始。每个人的红色都不太一样，所以走近看，桥是花的。',a);s.poi('fire','抢修值班室','四个人一班，坐早班车来，坐晚班车回去。断了一根轨，两个小时能换好。',b);s.poi('stone','换班石','每个退休的桥工都把自己的扳手埋在石头下面。',e,0);labels.append(dict(c='part',t='抢修列车',x=w[0]+(12 if sd>0 else -12),y=w[1]));SEAP.append(dict(n='桥工屿',at=(s.x,s.y),dock=s.dt,manned='日夜都有人',boats=1,loco=('眠风环线',f.s0+60)))
# ---- 熄灯屿: nobody there but three thousand birds
s=isle(20422,11150,'熄灯屿');f=Rl('眠风环线',20368,11130);sd=1 if f(0,9)[0]<f(0,0)[0] else -1;p=refuge(s,f,-52,52,sd,roof=.35);d=s.dock(3.0,34,2.6,None);a=s.b(*_o(s,(p[0]-22,p[1]+4)),14,8,'gable','#6f8a63','没有人看守，晚上只亮红灯，不吵醒鸟','熄灯避险屋',k='ware')
s.way(d,door(a,7),p);mast(s,-11,2,a);[s.pt('solar',-4+i*4,-8,0,1,a) for i in range(3)];s.pt('watertank',11,1,0,1,a);s.many(('egret',),26,60,20,95,(.8,1.1));s.many(('egret',),8,-10,-60,60);q=s.put(34,60,6,6);s.pt('cctv',0,0,1,1,q) if q else 0
s.poi('feather','熄灯屿的鸟','三千只鹭鸟在这里过夜。最后两班火车经过时会把车厢灯关掉，窗外就全是白色的影子。',(s.x+50,s.y+10));s.poi('hut','熄灯避险屋','没有人住。镜头一只看铁轨，一只看鸟，监控中心的人都说自己看的是铁轨。',a,0);SEAP.append(dict(n='熄灯屿',at=(s.x,s.y),dock=s.dt,manned='无人，监控中心遥控',boats=0,loco=None))
# ---- 捕蟹屿: beside the north-eastern bridge
s=isle(26228,7986,'捕蟹屿');d=s.dock(2.7,34,3,'lifeboat',head=5);a=s.b(-14,-2,12,8,'gable','#c0574a','两个人一班，看着旁边那座桥','东桥救援点',k='ware',sm=.6);s.way(d,door(a,7));mast(s,-2,-9,a);s.pt('solar',8,-3,0,1,a);s.pt('solar',8,0,0,1,a);[s.pt('pot',8+i%3*2.2,4+i//3*2.2,0,1,a) for i in range(5)];s.pt('buoy',-9,3,0,1,a);s.pt('radar',0,0,0,.8,a)
s.poi('fire','东桥救援点','桥就在一百多米外，小艇两分钟能到桥下。没事的时候也放几个蟹笼。',a);SEAP.append(dict(n='捕蟹屿',at=(s.x,s.y),dock=s.dt,manned='两人一班',boats=1,loco=None))
# ---- the south-eastern bridge has no islet: a post on the shore at its western end
s=isle(24712,12936,None,0);s.x,s.y=24650.,12936.;_z0=Point(s.x,s.y);s.name='南桥头';s.keep+=[b_['g'].buffer(3) for b_ in blds if b_['g'].distance(_z0)<400]+[r_['l'].buffer(r_['w']/2+2) for r_ in roads if r_['l'].distance(_z0)<400]+[a_['g'] for a_ in areas if a_['k'] in('water','quay','pier','yard','pool') and a_['g'].distance(_z0)<400]
def jetty(s,x,y,L,w,boat):
    ex=s.g.exterior;m0=ex.project(Point(x,y));best=None
    for k in range(-40,41):
        m=m0+k*8;c=ex.interpolate(m%ex.length);A,B=ex.interpolate((m-14)%ex.length),ex.interpolate((m+14)%ex.length);nx,ny=B.y-A.y,A.x-B.x;l=math.hypot(nx,ny);nx,ny=nx/l,ny/l
        if s.g.contains(Point(c.x+nx*6,c.y+ny*6)): nx,ny=-nx,-ny
        g=LineString([(c.x-nx*9,c.y-ny*9),(c.x+nx*L,c.y+ny*L)])
        if s.rail.distance(g)<34 or any(q.distance(g)<6 for q in s.keep) or s.g.distance(Point(c.x+nx*L,c.y+ny*L))<L*.7 or _sl12(c.x-nx*20,c.y-ny*20)>.3: continue
        v=abs(k)
        if best is None or v<best[0]: best=(v,c,nx,ny,g)
    if not best: print('no jetty',s.name);return None
    _,c,nx,ny,g=best;a=math.atan2(ny,nx);areas.append(dict(k='pier',g=g.buffer(w/2,cap_style=2),a=a));pts.append((boat,c.x+nx*(L-8)-ny*(w/2+3),c.y+ny*(L-8)+nx*(w/2+3),a,1));s.dk=(c.x-nx*9,c.y-ny*9);s.dt=(c.x+nx*L,c.y+ny*L);s.keep.append(Point(s.dk).buffer(4));return s.dk
f=Rl('眠风环线',24712,12936);d=jetty(s,24712,12990,36,3,'lifeboat')
if d:
    s.x,s.y=d;a=s.b(-14,-14,14,8,'gable','#c0574a','两个人一班，桥两头的镜头都接到桌上','南桥救援点',k='ware');s.way(d,door(a,7));mast(s,9,-4,a);s.pt('solar',-9,-3,0,1,a);s.pt('solar',-9,0,0,1,a);s.pt('flag',9,4,0,1,a);s.poi('fire','南桥救援点','这座桥旁边没有屿，救援艇就停在桥头。大风天两个人轮流站在外面听，铁轨唱歌的声音不对就按红灯。',a);SEAP.append(dict(n='南桥头',at=a,dock=s.dt,manned='两人一班',boats=1,loco=None))
    q=min((r_['l'].interpolate(r_['l'].project(Point(a))) for r_ in roads if r_['c'] in('rural','lane','street','hw','main') and r_['l'].distance(Point(a))<900 and not r_.get('isl')==2),key=lambda q:q.distance(Point(a)),default=None);print('south post',a,'road',q and round(q.distance(Point(a))))
json.dump(_LAY,open('/tmp/h/sea_lay.json','w'));print('sea posts',[(p['n'],p['boats'],p['loco'] and round(p['loco'][1])) for p in SEAP])

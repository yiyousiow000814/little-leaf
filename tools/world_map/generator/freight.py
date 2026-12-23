# goods yards beside the lines and the two cargo ports (exec'd at the end of newrails.py). In every one something else is carried
def _spur(n,pts,G=.03,R_=150,lock=()): return track(n,pts,R_,lock)
def _fr(x,y,a): return lambda u,v:off(x,y,a,u,v)
def _stack(Fq,a,u0,v0,nu,nv,seed,du=13.2,dv=3.1,gap=1.5):
    q=rng_(seed)
    for i in range(nu):
        for j in range(nv):
            if q.random()<.13: continue
            pt('cont_'+q.choice('brgyw')+(q.choice(('','','2'))),*Fq(u0+i*du,v0+j*dv+(j//4)*gap*2),a+(math.pi if q.random()<.5 else 0),1)
FREIGHT9={}
# ---- 旧城货港: on the cape east of the old harbour, a rail spur down from 半岛线, a long quay to the open bay
_s=M1.project(Point(11080,9480));SP1=_spur('旧城货港支线',[_on(M1,_s-115,1),(11420,9560),(11590,9700),(11690,9860),(11738,9990),(11742,10080),(11742,10190)],lock=[(0,M1)])['l']
C9=Polygon([(11702,9992),(11760,9988),(11860,10040),(11960,10060),(12050,10030),(12066,10090),(12040,10160),(12020,10206),(11702,10206)]).buffer(3).buffer(-3);area('asphalt',C9,a=0,pri=.6);RES.append(C9.buffer(4));OCC.add(C9);Q9_=box(11700,10198,12026,10212);area('quay',Q9_,a=0);area('quay',box(11694,10010,11706,10206),a=0)
Fq=_fr(0,0,0)
for i,x in enumerate((11736,11748.5,11754)): q_l=[(11738.6,9992),(x,10024 if x>11742 else 10016)]+[(x,y) for y in range(10040,10190,10)];rails.append(dict(l=LineString(smooth(q_l,4)),w=3.4,n=None,sd=1,br=[],tn=[],dep='旧城货港'));pt('bollard',x,10191,1.57)
for x,y0,n,k in((11736,10060,7,('fw_c','fw_c','fw_b')),(11748.5,10070,6,('fw_c','fw_o')),(11754,10090,4,('fw_t','fw_t'))): [pt(k[i%len(k)],x,y0+i*15.4,1.57,1) for i in range(n)]
pt('gantry',11745,10120,0,1);pt('gantry',11745,10170,0,1)
for i,x in enumerate((11800,11862,11930)): pt('stscrane',x,10203,1.5708,1)
_stack(Fq,0,11778,10096,8,8,71);_stack(Fq,0,11778,10134,8,8,72);_stack(Fq,0,11902,10096,7,8,73);_stack(Fq,0,11902,10134,6,8,74)
[pt(k,x,y,r,1) for k,x,y,r in(('reach',11888,10110,1.57),('reach',11888,10150,-1.57),('lorry',11820,10175,0),('lorry',11850,10178,0),('lorry',11965,10175,3.14),('lorry',11790,10082,3.14),('forklift',12010,10150,.4),('forklift',11995,10080,2))]
bld([(11985,10072,42,22,-.12,'gable','#8b9ba3')],'ware','旧城货港')['use']='怕雨的货放在这里：面粉、茶叶、布和书';bld([(11830,10056,34,16,.42,'gable','#a9705a')],'ware')['use']='等船的货在这里过磅和贴标签';bld([(11770,10008,14,9,.1,'flat','#e9e4d6')],'house',None,None,2)['use']='港务室，墙上有一张今天所有船的位置'
[pt('bollard',x,10210.5) for x in range(11716,12024,18)];[pt('lamp',x,y,0,1.6) for x in(11770,11886,12000) for y in(10090,10172)];[pt('tyres',x,10213,0,.5) for x in range(11724,12020,36)]
pt('cargoship',11840,10226,3.14,1);pt('bulker',11683,10110,1.57,1);pt('tug',11995,10222,.3,1);pt('tug',11676,10190,1.2,.9)
roads.append(dict(c='rural',n=None,l=LineString(smooth([(11812,9966),(11806,9990),(11800,10030),(11792,10075)],5)),w=6.5,isl=1));lines.append(dict(k='fence',l=LineString([(11706,9990),(11758,9986),(11796,10006)])));lines.append(dict(k='fence',l=LineString([(11812,10014),(11860,10038),(11960,10058),(12050,10028),(12068,10090),(12044,10160)])))
poi('box','旧城货港',11860,10120,'两座岛之间的大货都从这里走。旧港留给渡轮和渔船，大船改停这边的深水岸。',2);[labels.append(dict(c='part',t=t,x=x,y=y)) for t,x,y in(('集装箱堆场',11830,10122),('货运铁路',11745,10040),('雨天货仓',11985,10056),('港务室',11770,9996),('货轮泊位',11860,10240),('散货泊位',11664,10110))]
STJ['旧城货港']=(11745,10100,1.57);FREIGHT9['旧城货港']=(11840,10226)
# ---- 灯河货港: brick sheds and barges, the smaller of the two
a_=-.19;Fq=_fr(24290,12812,a_)
SP2=_spur('灯河货港支线',[_on(LP9,LP9.project(Point(24470,13255)),-1,150),(24440,13010),(24380,12935),(24290,12890)]+[Fq(u,58) for u in(-40,-90,-140)],lock=[(0,LP9)],R_=95)['l']
g9=Polygon([Fq(u,v) for u,v in((-160,2),(140,2),(146,60),(96,96),(-20,84),(-156,78))]);area('asphalt',g9,a=a_,pri=.6);RES.append(g9.buffer(4));OCC.add(g9);area('quay',Polygon([Fq(u,v) for u,v in((-162,-8),(144,-8),(144,7),(-162,7))]),a=a_)
for v in(63.5,69): rails.append(dict(l=LineString(smooth([Fq(-10,58),Fq(-34,58+(v-58)*.6),Fq(-52,v),Fq(-90,v),Fq(-150,v)],4)),w=3.4,n=None,sd=1,br=[],tn=[],dep='灯河货港'))
for v,n,k in((58,5,('fw_c','fw_b')),(63.5,5,('fw_b','fw_o')),(69,3,('fw_l','fw_l'))): [pt(k[i%2],*Fq(-66-i*15.4,v),a_,1) for i in range(n)]
for u,w_,c in((-118,46,'#a9583f'),(-62,40,'#b4654a')): bld([(*Fq(u,38),w_,20,a_,'gable',c)],'ware')['use']='厚砖墙的老货仓，夏天里面最凉'
bld([(*Fq(96,46),40,24,a_,'flat','#dfe8ec')],'ware','灯河冷库')['use']='鱼、樱花饼和冰都住在这里';bld([(*Fq(30,66),18,10,a_,'hip','#6f8a94')],'house',None,None,2)['use']='调度室。窗口看得见每一条驳船'
_stack(Fq,a_,-14,18,7,5,81);[pt('stscrane',*Fq(u,3),a_-1.5708,.82) for u in(-70,40)];pt('portcrane',*Fq(-128,4),a_-1.57,1.1);pt('reach',*Fq(-26,34),a_+.2,1);[pt('lorry',*Fq(u,48),a_+r,1) for u,r in((24,0),(58,3.14))];[pt('crate',*Fq(u,20),a_) for u in(-140,-134,-92)];[pt('barrel',*Fq(u,23),a_) for u in(-104,-101,-99)]
[pt('bollard',*Fq(u,-6)) for u in range(-150,140,20)];[pt('lamp',*Fq(u,30),0,1.5) for u in(-150,-88,-20,60,130)]
pt('cargoship',*Fq(24,-22),a_,.86);pt('barge',*Fq(-112,-15),a_,1);pt('barge',*Fq(-104,-26),a_,1);pt('tug',*Fq(-60,-20),a_+.3,.9)
roads.append(dict(c='rural',n=None,l=LineString(smooth([Fq(74,70),Fq(84,120),(24350,13060),(24290,13180),(24235,13280)],5)),w=6,isl=1));lines.append(dict(k='fence',l=LineString([Fq(-160,80),Fq(-20,87),Fq(64,95)])));lines.append(dict(k='fence',l=LineString([Fq(90,98),Fq(100,97),Fq(149,60),Fq(147,8)])))
poi('box','灯河货港',*Fq(-10,40),'从初晴运来的面粉、盐和木头在这里卸，眠风的茶、纸和灯在这里装。',2);[labels.append(dict(c='part',t=t,x=Fq(u,v)[0],y=Fq(u,v)[1])) for t,u,v in(('老砖货仓',-90,38),('冷库',96,46),('驳船泊位',-108,-32),('货轮泊位',30,-34),('调度室',30,76))]
FREIGHT9['灯河货港']=Fq(24,-22)
# ---- goods yards by the line
def goods(n,L_,xy,k,L,wag,d,col,use,R=900,stack=0,sm=.16,ex=30):
    c=depot(n,L_,xy,k,L,R=R,d=d,col=col,sm=sm,goods=(wag,use,stack),cars=3);return c
goods('小叶东货场',H2,(9900,5850),4,170,('fw_b','fw_o','fw_c'),'麦子、面粉和水果在这里装车。收成的季节，灯亮到半夜。','#b0704f','麦子和面粉的货仓',R=1500,stack=1)
goods('森林木材场',H1,(4700,7600),3,150,('fw_l','fw_l','fw_b'),'倒下来的老树和间伐的小树才会送来。每根都写着它原来站的地方。','#7a5b42','锯木和晾木头的棚子',R=2200,stack=2)
goods('绿洲货场',H3,(14900,8180),3,140,('fw_t','fw_b','fw_o'),'盐、椰枣和红石。运盐的车厢总是白的。','#d8bd8a','椰枣和盐的凉仓',R=1500,stack=0)
goods('长桥货场',LP9,(20800,7700),4,150,('fw_c','fw_b','fw_c'),'过海的货列先停在这里检查，再开进眠风。','#7d8b94','过海货物的检查棚',R=1200,stack=1)
goods('枫林货场',LP9,(25400,7215),3,140,('fw_b','fw_o'),'纸、织布和柿子。秋天多加一班柿子车。','#6a4f45','纸和布的仓库',R=1100,stack=0)
goods('北角冷库',N1,(5150,1560),2,110,('fw_r','fw_r'),'清早的鱼装进冰车，天亮以前就到小叶镇。','#5f93ab','存鱼和冰的冷库',R=1500,stack=0,sm=.24)
rail_heights()

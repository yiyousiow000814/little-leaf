# lone houses in open country. Every one is somebody's home: who lives there and what from decides the house, the yard and the things around it. None is used twice.
_hr=rng_(1207);HOME=[];HOMES={}
class _Site:
    def __init__(s,x,y,th,n): s.x,s.y,s.a,s.n=x,y,th,n;s.g=[]
    def __call__(s,u,v): return off(s.x,s.y,s.a,u,v)
    def b(s,u,v,w,d,r=0,rf='gable',col='#c96f4f',k='house',use='',h=1,name=None,wing=()):
        P=[(*s(u,v),w,d,s.a+r,rf,col)]+[(*s(*(lambda q:(u+q[0],v+q[1]))(off(0,0,r,a,b))),w2,d2,s.a+r,rf2,c2 or col) for a,b,w2,d2,rf2,c2 in wing]
        q=bld(P,k,name,None,h);q['use']=use;q['lone']=1;s.g.append(q['g']);return q
    def p(s,k,u,v,r=0,z=1): pt(k,*s(u,v),s.a+r,z)
    def ps(s,k,L,r=0,z=1): [s.p(k,u,v,r,z) for u,v in L]
    def ar(s,k,g,**kw):
        g=Polygon(g) if isinstance(g,list) else g;g=affinity.translate(affinity.rotate(g,math.degrees(s.a),origin=(0,0)),s.x,s.y);s.g.append(g);kw.setdefault('a',s.a);return area(k,g,**kw)
    def el(s,k,u,v,rx,ry,sd=1,w=.1,n=18,rot=0,**kw): return s.ar(k,affinity.translate(ell(0,0,rx,ry,n,rot,w,sd),u,v),**kw)
    def rc(s,k,u,v,wd,dp,r=0,**kw): kw['a']=s.a+r;return s.ar(k,rect(u,v,wd,dp,r),**kw)
    def ln(s,k,L,sm=0): lines.append(dict(k=k,l=LineString(smooth([s(*q) for q in L],5) if sm else [s(*q) for q in L])))
    def ring(s,k,u,v,rx,ry,gap=.5,sd=3,w=.07): e=ell(u,v,rx,ry,26,0,w,sd).exterior;s.ln(k,[e.interpolate(t).coords[0] for t in np.linspace(gap*4,e.length-gap*4,34)])
    def herd(s,k,u,v,su,sv,n,z=1): [s.p(k,u+_hr.uniform(-su,su),v+_hr.uniform(-sv,sv),_hr.uniform(0,6),z) for _ in range(n)]
R_,W_c=PALS['red'],PALS['wood'];ST='#b9b2a4'
def home(name,where,r=32,ent=(0,-20)):
    def d(f): HOMES[name]=dict(f=f,w=where,r=r,e=ent);return f
    return d
# ---- wetland
@home('割芦苇的人家','marsh',34,(-4,-20))
def _(s):
    s.ar('deck',[(-14,-8),(10,-8),(10,-2),(17,-2),(17,9),(-14,9)]);s.b(-3,1,14,9,0,'thatch','#c0a062','cabin','架在木桩上的家，涨水也不怕',wing=((8.5,1.5,6,6,'thatch','#b0915a'),));s.rc('deck',-4,-13,2.4,12)
    [s.p('reedstack',-22+i*8,17+(i%2)*3,.1*i,1.1) for i in range(5)];s.ln('fence',[(-26,12),(22,13)]);s.ps('rack',[(24,-6),(24,2)],1.57,1.1);s.p('boat',20,14,.5,.7);s.p('linen',4,-5,0,.8)
@home('养鸭人家','marsh',36,(0,-22))
def _(s):
    s.el('water',4,16,21,12,7,.18);s.b(-15,-8,9,8,.12,'hip','#8f9aa0','cabin','养鸭人的木屋');s.b(-4,-12,5,4,.1,'gable','#a57c55','shed','放鸭蛋的小间');s.b(20,2,8,4,.5,'gable','#7a5b42','shed','鸭寮');s.b(-20,12,7,4,1.2,'gable','#8b6a4b','shed','鸭寮')
    s.herd('duck',4,16,15,7,16);s.herd('duck',12,2,8,3,6);s.ring('fence',3,11,30,22,.6,5);s.p('basket',-9,-6);s.p('trough',8,1,.2,.8);s.p('plank',-8,9,.3)
# ---- meadows and farmland edges
@home('养蜂人的家','meadow',34,(-14,-20))
def _(s):
    s.b(-14,-6,8,7,.2,'hip','#d2a24c','house','养蜂人的家',wing=((0,6,4.5,6,'hip','#d2a24c'),));s.el('meadow',8,4,20,17,4,.15)
    [s.p('hive',2+7.5*math.cos(t)*(1+i%2*.7),3+6*math.sin(t)*(1+i%2*.7),t) for i,t in enumerate(np.arange(0,6.2,.42))];s.ps('flowerbed',[(20,-6),(22,8),(10,17),(-3,15)],.3,1.1);s.b(-17,10,5,5,0,'cone','#b9b2a4','shed','摇蜜的圆棚');s.ps('round',[(-24,-3),(-22,4)],0,1.3);s.p('bench',-7,-9,.2)
@home('做奶酪的人家','meadow',42,(-18,-24))
def _(s):
    s.b(-18,-8,11,9,0,'gable','#efe6d2','house','一家四口的住处');s.b(2,-10,26,9,0,'gable','#b0593f','barn','牛棚',wing=((9,8,8,8,'gable','#b0593f'),));s.b(-16,8,9,6,.1,'flat',ST,'ware','存奶酪的凉窖')
    s.el('pasture',6,18,34,15,9,.12);s.ring('fence',6,18,34,15,.5,9,.12);s.herd('cow',6,18,24,9,9);s.p('trough',-4,6,.1);s.ps('churn',[(-10,-3),(-8.6,-3),(-7.2,-3)]);s.p('hay',20,3,.3)
@home('养马的人','meadow',46,(20,-26))
def _(s):
    s.ar('sandlot',ell(-10,8,20,14,28,0,0,1));s.ring('fence',-10,8,20,14,.2,1,0);s.b(20,-10,10,8,0,'hip','#9a5a44','house','驯马人的家');s.b(18,10,8,26,0,'gable','#7a5b42','barn','马厩');s.herd('horse',-10,8,11,7,3);s.ps('hay',[(28,3),(28,8)],1.57,.9);s.p('trough',10,-2,1.5);s.p('cart',7,-13,.4)
    s.ps('round',[(30,-14),(33,-8),(31,24)],0,1.2)
@home('种花的老夫妻','meadow',36,(0,-20))
def _(s):
    s.b(0,-8,10,8,0,'gable','#e7d9c0','house','花农的家',wing=((-7,1,5,6,'glass','#bfe0e4'),));[s.b(-17+i*9,9,6,17,0,'glass','#bfe0e4','greenhouse','暖房') for i in range(2)];[s.rc('flower',10+i*6,9,4.6,18,1.57,t='洋桔梗',d='剪下来，隔天早上送到小叶镇的花店。') for i in range(3)];s.ps('planter',[(-6,-14),(6,-14)]);s.p('barrow',5,-1,.8);s.ln('fence',[(-24,21),(29,21),(29,-4)])
@home('养鹅的人','meadow',32,(-10,-18))
def _(s):
    s.b(-10,-5,12,6,.3,'thatch','#c9a45c','cabin','养鹅人的草顶屋');s.el('water',12,6,7,5,3,.16);s.herd('goose',6,8,14,9,14);s.ps('coop',[(-14,9),(-8,12)],.5);s.ln('fence',[(-22,17),(-4,20),(16,18),(24,8),(24,-6),(12,-12),(0,-11)],1);s.p('round',-22,-8,0,1.6);s.p('well',2,-8)
@home('熬果酱的人','meadow',38,(6,-22))
def _(s):
    s.b(4,-10,13,8,0,'gable','#c96f4f','house','楼下熬果酱，楼上住人',2);s.p('awning',4,-15);s.p('board',12,-15,.2);[s.p('round',-22+i*7+(j%2)*3,3+j*6.5,0,.8+(i*j%3)*.14) for i in range(6) for j in range(4)];s.ps('crate',[(14,-6),(15.5,-6),(15,-4.4)]);s.p('ladder',-8,8,.6);s.b(20,2,6,6,.2,'gable','#8b6a4b','shed','放果子的棚')
@home('编柳条的人','brook',34,(0,-18))
def _(s):
    s.b(-8,-7,9,11,.15,'gable','#8f7a5c','cabin','编篮子的人住这里',wing=((7,2,7,4,'flat','#c9b48c'),));s.ps('basket',[(2,-3),(4,-2),(3,0),(5.5,-.5)],0,1.3);[s.p('round',-18+i*6,14+2*math.sin(i),0,.75) for i in range(7)];[s.p('reedstack',12,-8+i*7,.2,.7) for i in range(3)];s.el('garden',-20,-2,6,9,5,.12);s.p('bench',-1,-12,0)
@home('陶匠','meadow',36,(10,-20))
def _(s):
    s.ar('court_d',[(-16,-14),(16,-16),(18,8),(4,13),(-15,9)]);s.b(8,-7,10,8,0,'gable','#d8bd8a','house','陶匠的家');s.b(-9,-5,8,15,0,'gable','#b5895e','ware','拉坯的工坊');s.b(6,17,9,9,0,'dome','#b0633f','kiln','柴窑');s.p('chimney',12,17);[s.p('pot',-1+i*2.2,3+j*2.2,0,.9-.15*j) for i in range(5) for j in range(3)];s.ps('logs',[(16,12),(17,16)],.3);s.p('barrow',0,-3,1)
@home('兽医','meadow',38,(0,-22))
def _(s):
    s.b(0,-9,17,8,0,'hip','#e4e0d2','house','楼上住人，楼下给牲口看病',2);s.p('board',-7,-16);[(s.ln('fence',[(-20+i*13,2),(-9+i*13,2),(-9+i*13,14),(-20+i*13,14),(-20+i*13,2)]),s.herd(k,-14.5+i*13,8,3,3,n)) for i,(k,n) in enumerate((('sheep',3),('horse',1),('goose',4)))];s.p('ambulance',14,-14,.1,.9);s.p('trough',-14,16);s.ps('round',[(-22,-8),(24,0)],0,1.4)
@home('打铁的人','roadside',30,(0,-14))
def _(s):
    s.ar('yard',[(-14,-12),(13,-12),(15,4),(6,9),(-14,8)]);s.b(-6,0,12,9,0,'gable','#6f7d86','ware','打铁铺，也修犁和车轮');s.p('chimney',-10,2);s.b(9,2,7,9,0,'gable','#a86a55','house','铁匠的家');s.ps('tyre',[(-13,-8),(-12,-7)]);s.p('cart',2,-8,.5);s.ps('barrel',[(-1,-6),(0,-8)]);s.p('logs',-16,6,1.5)
@home('路边的茶摊','roadside',26,(0,-12))
def _(s):
    s.ar('court_d',ell(0,-2,13,9,14,0,.08,8));s.b(0,4,9,5,0,'thatch','#c9a45c','hut','卖茶和煎饼，天黑就收');s.ps('tableset',[(-8,-4),(7,-5),(-1,-7)],.2);s.ps('umbrella',[(-8,-5),(7,-6)]);s.p('board',4,-11);s.ps('round',[(-13,5),(12,7)],0,1.7);s.p('bike',-4,-11)
@home('过夜的小旅店','roadside',34,(-6,-18))
def _(s):
    s.ar('yard',[(-15,-17),(4,-17),(4,-3),(-15,-3)]);s.b(-6,3,22,10,0,'hip','#a9553f','house','六间房，厨房整夜有热汤',2,wing=((7,-10,9,10,'hip','#a9553f'),));s.p('lantern',-14,-15);s.p('lantern',4,-18);s.p('cart',-11,-9,.2);s.p('car2',-2,-13,1.5);s.b(17,14,8,12,0,'gable','#7a5b42','barn','停车和拴马的棚');s.el('garden',-10,16,13,6,3,.12);s.p('linen',-6,14)
@home('织布的人','meadow',34,(4,-18))
def _(s):
    s.b(4,-7,8,15,1.57,'gable','#b9a9c4','house','织布人的家，织机在朝南的那间');s.ps('cloth',[(-10,5),(-10,9)],0);s.ps('cloth_w',[(4,6),(4,10)],0);s.p('loom',-7,-9,.1);s.el('pasture',20,8,9,12,7,.1);s.herd('sheep',20,8,5,7,4);s.ring('fence',20,8,9,12,.4,7,.1);s.p('round',-15,-7,0,1.8);s.ps('pot',[(-3,2),(-1,2)])
# ---- woods
@home('木匠','wood',36,(-6,-20))
def _(s):
    s.ar('yard',[(-22,-16),(14,-15),(20,-2),(12,14),(-18,12)]);s.b(-10,2,18,9,0,'gable','#93744f','ware','木匠的工坊');s.b(12,-6,8,9,0,'gable','#6f8a5a','cabin','木匠的家');[s.p('logs',-16+i*6,-11,0,1.1) for i in range(4)];s.ps('ladder',[(2,8),(4,8)]);s.p('table',8,6);s.ps('crate',[(-21,4),(-21,6)]);s.p('cart',8,-13,.1)
@home('守林人','wood',28,(0,-16))
def _(s):
    s.b(0,-2,9,8,.78,'gable','#5f7a4a','cabin','守林人的木屋',2);s.p('dog',7,-7,.4);s.p('logs',-9,3,1.5);s.p('logs',-9,-3,1.5,.8);s.p('fire',5,8);s.ps('stump',[(2,9),(8,9)]);s.p('flag',-6,-9);s.b(-10,11,5,4,.3,'gable','#7a5b42','shed','放工具的小间')
@home('种蘑菇的人','wood',32,(-8,-18))
def _(s):
    s.b(-9,-6,10,7,-.25,'gable','#7a5b42','cabin','种蘑菇的人家',wing=((-1,6,6,5,'gable','#8b6a4b'),));[s.p('mushlog',2+i*6,-4+j*6,.2,1) for i in range(4) for j in range(4)];s.ps('tray',[(-6,9),(-1,11)]);s.el('mossbed',11,5,16,14,4,.14);s.ps('basket',[(-1,-6),(-2,-8)])
@home('烧炭人','wood',32,(8,-18))
def _(s):
    s.b(9,-6,8,6,.3,'gable','#8f877a','cabin','烧炭人的石屋');[(s.el('quarry',-10+i*13,7+i%2*3,6,5.5,i+2,.1),s.b(-10+i*13,7+i%2*3,7,7,0,'dome',c,'kiln','炭窑')) for i,c in enumerate(('#6a5a4a','#83705a','#5a4d42'))];s.p('steam',-10,7);[s.p('logs',-16+i*6,-9,.05*i) for i in range(3)];s.p('cart',0,-3,.3)
@home('画画的人','wood',30,(0,-18))
def _(s):
    s.b(0,-2,9,9,0,'flat','#e9e2d2','house','画室，朝北有一整面窗',2,wing=((8,3,8,6,'glass','#bfe0e4'),));s.el('deck',-8,8,7,5,2,.05,24);s.p('tableset',-8,8,.4);s.p('umbrella',-11,6);s.ps('sakura',[(-13,-5),(12,-9)],0,1.2);s.p('board',4,10,.5);s.el('garden',11,-7,6,4,6,.15)
@home('熬枫糖的人','maple',34,(6,-18))
def _(s):
    s.b(8,-5,11,8,0,'gable','#8b6a4b','cabin','熬枫糖的人家');s.b(-7,-3,9,7,.2,'gable','#a57c55','ware','熬糖的棚');s.p('steam',-7,-3);[s.p('barrel',-16+i*2.6,5+(i%3)*2.4,0,.8) for i in range(8)];s.ps('logs',[(-14,-9),(-14,-5)],.1);s.p('barrow',2,3,.8);s.ps('bench',[(14,4),(17,4)])
# ---- slopes
@home('牧羊人的石屋','hill',40,(-16,-18))
def _(s):
    s.b(-16,-6,11,6,.1,'gable','#a8a193','cabin','牧羊人的石屋');s.el('pasture',6,6,24,18,8,.16);s.ln('wall2',[tuple(q) for q in ell(6,6,25,19,28,0,.13,8).exterior.coords[2:-2]]);s.herd('sheep',6,6,15,10,15);s.b(10,-6,9,5,.2,'gable','#8f877a','barn','下雨时羊躲在这里');s.p('dog',-8,-3,.5);s.p('well',-22,3)
@home('看星星的老人','hill',28,(0,-16))
def _(s):
    s.b(-6,-2,9,7,.4,'hip','#5a6b86','house','退休的星象老师住在这里');s.b(7,3,8,8,0,'dome','#c3ccd1','tower','自己搭的观星台',2);s.el('deck',7,3,7.5,7.5,1,.0,24);s.p('bench',2,-8,.3);s.ps('pine',[(-15,3),(-13,8)],0,1.1);s.p('chime',-1,5)
@home('种草药的人','hill',32,(0,-18))
def _(s):
    s.b(0,-8,8,8,0,'thatch','#a89a6a','cabin','种草药的人家');[s.ar('herb',affinity.translate(ell(0,0,3.6,2.6,12,0,.12,i),13*math.cos(t),7+9*math.sin(t)),t='草药',d='晒干以后送去小叶镇和沙漠的诊所。') for i,t in enumerate(np.arange(0,6.2,.9))];s.p('well',0,7);s.ps('rack',[(-15,-9),(-15,-5)],0,.9);s.p('planter',7,-12);s.ps('hedge',[(-20+i*2.6,20) for i in range(15)],0,.7)
@home('凿石头的人','hill',34,(10,-18))
def _(s):
    s.el('quarry',-10,6,15,11,5,.16);s.el('quarry2',-12,7,8,6,3,.2);s.b(10,-6,9,8,0,'flat','#c6bfb0','house','石匠的家，墙是自己凿的',wing=((0,7,6,5,'flat','#b9b2a4'),));s.ps('stone',[(-2,-6),(1,-8),(-5,-9),(17,4),(19,7)],.4,1.2);s.p('stele',4,-12);s.p('crane',-17,-6,.6,.5);s.p('cart',2,4,.6)
@home('做风铃的人','hill',28,(-2,-16))
def _(s):
    s.b(-3,-3,7,7,0,'cone','#7fa0a8','house','做风铃的人住在这间圆屋');[s.p('chime',12*math.cos(t),4+8*math.sin(t)) for t in np.arange(-.6,3.6,.6)];s.b(9,-6,6,5,.3,'gable','#8b6a4b','shed','烧玻璃的小间');s.ln('rope2',[(-12,6),(-4,12),(6,12),(13,5)]);s.p('round',-13,-6,0,1.7)
@home('养山羊的人','high',34,(8,-18))
def _(s):
    s.b(8,-7,10,7,0,'gable','#d6cfc0','chalet','养山羊的人家',2);s.b(-8,-6,12,6,.1,'gable','#7a5b42','barn','羊棚，冬天和住处连着');s.herd('sheep',-4,9,15,6,9);s.ln('fence',[(-20,0),(-20,17),(14,18),(16,1)]);s.p('hay',-2,0,.2);s.p('logs',16,-6,1.5);s.ps('pine',[(20,8),(-24,-9),(22,-12)],0,1.2)
@home('养雪橇狗的人','snow',32,(-8,-18))
def _(s):
    s.b(-9,-6,10,9,0,'gable','#a9553f','chalet','赶雪橇的人家',2);[(s.b(6+i*6,4+j*8,3,3,0,'gable','#8b6a4b','shed','狗屋'),s.p('dog',6+i*6,7+j*8,i+j)) for i in range(3) for j in range(2)];s.ps('sled',[(4,-9),(9,-9)],.1,1.1);s.p('logs',-17,2,1.5);s.ps('pine',[(-20,-10),(-22,8),(26,-4)],0,1.3)
# ---- by the sea
@home('退休的船长','coast',36,(-10,-18))
def _(s):
    s.b(-11,-5,10,9,0,'hip','#5f93ab','house','老船长的家，阁楼能看见海',2);s.p('hull',10,4,.4,.75);s.p('flag',-2,-10);s.p('net',-12,9,.2,.9);s.ps('barrel',[(-4,3),(-2.6,4.4)]);s.p('ladder',12,-4,.5);s.ln('fence',[(-20,-13),(-20,14),(4,17)])
@home('补渔网的人','coast',30,(0,-16))
def _(s):
    s.b(-8,-4,12,6,.2,'gable','#87b3bf','cabin','补网人的家');s.ps('net',[(8,2),(9,8),(-4,9)],.2);s.ps('rack',[(18,-4),(18,2)],1.5);s.p('boat',-16,12,1.1,.8);s.p('bench',1,-1);s.ps('pebbles',[(-15,-9),(3,-9)]);s.el('sandlot',4,4,17,9,6,.12)
@home('晒鱼干的人家','coast',32,(6,-18))
def _(s):
    s.b(9,-7,9,7,0,'gable','#e7e2d3','house','晒鱼干的人家');[s.p('rack',-16+i*6,-3+j*7,0,1.05) for i in range(4) for j in range(3)];s.el('shingle',-7,4,16,13,7,.12);s.b(12,8,7,10,.1,'gable','#8b6a4b','shed','熏鱼的棚');s.p('steam',12,8);s.ps('egret',[(-20,14),(-15,17)],.4)
@home('捡漂流木的人','coast',28,(0,-14))
def _(s):
    s.b(-2,-3,8,6,-.3,'flat','#b8a88c','cabin','用漂流木搭的屋子',wing=((5,3,5,4,'flat','#9c8b70'),));s.ps('drift',[(9,2),(10,6),(-10,7),(-12,-6)],.5,1.2);s.p('shells',3,8);s.p('fire',-3,9);s.p('chime',4,-7);s.p('boat',14,-6,1.9,.6)
# ---- desert edge
@home('养骆驼的人','dry',38,(-10,-20))
def _(s):
    s.ar('court_d',[(-20,-16),(4,-16),(4,2),(-20,2)]);s.b(-13,-2,13,8,0,'flat','#dcc093','adobe','赶骆驼的人家',wing=((9,-6,5,12,'flat','#d8bd8a'),));s.b(-18,-13,4,4,0,'dome','#f0e2c2','adobe','烤饼的炉子');s.ln('adobewall',[(-20,-9),(-20,-16),(-13,-16)]);s.herd('camel',14,8,9,6,6);s.ln('fence',[(4,1),(4,18),(26,18),(26,-2),(4,-2)]);s.p('well',-8,9);s.ps('palm',[(-24,4),(0,8),(-26,-6)],0,1)
@home('找水的人','dry',28,(0,-16))
def _(s):
    s.b(0,-3,8,8,0,'dome','#e6d2a8','adobe','看井的人住在这里',wing=((7,1,6,5,'flat','#d8bd8a'),));s.p('well',-8,5,0,1.5);s.p('pondpump',-14,6);s.el('court_d',-9,5,10,6,4,.1);s.ps('pot',[(-3,6),(-2,8),(-1,6)]);s.ps('palm',[(-17,0),(-13,12),(10,9)],0,1)
def _winding(p,a,e,th,rnd):
    """a lane that leaves the road squarely, wanders a little and arrives at the gate"""
    d=math.dist(p,e);best=None
    for t in range(14):
        k1,k2=rnd.uniform(.25,.5)*d,rnd.uniform(.25,.45)*d;sx=rnd.uniform(-.55,.55);q1=(p[0]+math.cos(a+sx)*k1,p[1]+math.sin(a+sx)*k1);q2=(e[0]+math.cos(th-math.pi/2+rnd.uniform(-.5,.5))*k2,e[1]+math.sin(th-math.pi/2)*k2)
        l=LineString([((1-u)**3*p[0]+3*(1-u)**2*u*q1[0]+3*(1-u)*u*u*q2[0]+u**3*e[0],(1-u)**3*p[1]+3*(1-u)**2*u*q1[1]+3*(1-u)*u*u*q2[1]+u**3*e[1]) for u in np.linspace(0,1,max(8,int(d/6)))])
        bad=WATER.intersection(l).length*3+(sum(g.intersection(l.buffer(1)).area for g in _bk9)+sum(b['g'].intersection(l.buffer(2)).area for b in blds if math.dist(b['parts'][0][:2],e)<d+40) if t<13 else 0)+max(0,slp(*l.interpolate(.5,normalized=True).coords[0])-.25)*50
        if best is None or bad<best[0]: best=(bad,l)
        if bad<.5: break
    return best[1]

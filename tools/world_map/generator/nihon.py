# the towns of the southern island 眠风 (exec'd at the end of places.py). Each has its own plan, its own roofs and one thing you remember it by.
PALS.update(kyo=['#5a5f66','#666b70','#6e665f','#55595f','#746c66','#60656d'],neo=['#aeb6bb','#c4c1b6','#9aa5ad','#b9aea2','#8d99a3','#cfcabd','#a7a0a8'],brick=['#a9583f','#b4654a','#9c4f3a','#bb7353'],gas=['#7f9a92','#b5936e','#8d8f9c','#a8745c','#c2a98a','#6f8a94'],buke=['#4f555b','#5c6167','#666260','#50565e'],nami=['#5d6d78','#6b757a','#7a6a5d','#56656f','#86776a'],yu=['#6a4a3f','#7a5547','#5b5550','#84604c'],kaya=['#a08a5a','#94804f','#ac9666'])
ST.update(
 kyo=S((6.5,10),(14,20),(0,.25),(.6,1.1),(7,14),'kyo',row=1,L=.6,k='machiya',lot='court',tk='redmaple',trees=(0,1),shed=.12,skip=.02,h=1),
 kyol=S((8,13),(11,15),(.4,2.5),(1.4,2.6),(8,15),'kyo','hip',L=.65,U=.3,k='machiya',lot='jgarden',tk='redmaple',trees=(1,2),shed=.25,h=1),
 neoT=S((20,32),(20,29),(1,4),(2.2,3.4),(0,0),'neo','flat',k='tower_b',skip=.02,h=16),
 neoM=S((12,22),(15,23),(.2,1.4),(1.2,2),(0,0),'neo','flat',k='tower_b',skip=.03,h=8),
 neoS=S((8,14),(11,16),(.3,2),(.8,1.6),(0,0),'neo',('flat','flat','gable'),k='shop_b',skip=.05,h=3),
 neoH=S((9,13),(9,12),(1.5,4.5),(2,3.4),(4,8),'neo',('hip','gable','flat'),L=.35,k='house',lot='garden',tk='round',trees=(0,1),shed=.15,h=2),
 gas=S((9,15),(12,17),(0,.5),(.6,1.3),(3,6),'gas',('hip','gable'),row=1,L=.3,k='stone',lot='court',tk='round',trees=(0,1),shed=.1,h=2),
 gaso=S((9,14),(9,12),(3,8),(2.5,5),(6,12),'gas',('hip','gable'),L=.5,k='house',lot='garden',tk='round',trees=(1,2),shed=.35,h=1),
 buke=S((14,20),(10,14),(5,10),(6,9),(10,17),'buke','hip',L=.8,U=.45,k='machiya',lot='jgarden',tk='pine',trees=(1,3),shed=.6),
 joka=S((7,11),(13,18),(0,.4),(.7,1.3),(6,11),'buke',('gable','hip'),row=1,L=.55,k='machiya',lot='court',tk='pine',trees=(0,1),shed=.15),
 yu=S((10,16),(11,15),(1,4),(1.5,3),(3,8),'yu','hip',L=.6,U=.2,k='machiya',lot='jgarden',tk='redmaple',trees=(0,1),shed=.2,h=2),
 nami=S((8,12),(9,12),(1.5,5),(1.6,3),(5,9),'nami',('gable','hip'),L=.35,k='house',lot='yard',tk='round',trees=(0,1),shed=.4))
_JR=[LineString(p) for p,_ in WAT['rl']][8:];JRIV={n:LineString(WAT['rl'][i][0]) for n,i in WAT['jriv'].items()}
exec(open('/tmp/h/turn.py').read())
def PJ(n,x,y): p=PL[n]=Place(n,x/9,y/9);p.jp=1;return p
def alongriv(n,p0,p1,o):
    """points (map metres) beside a river, o metres to its left/right, between the places nearest p0 and p1"""
    from shapely.ops import substring
    l=JRIV[n];a,b=l.project(Point(p0)),l.project(Point(p1));s=substring(l,min(a,b),max(a,b));n_=max(3,int(s.length/16));out=[]
    for i in range(n_+1):
        d=i/n_*s.length;q=s.interpolate(d);u=s.interpolate(max(0,d-5));v=s.interpolate(min(s.length,d+5));t=math.atan2(v.y-u.y,v.x-u.x);out.append((q.x-math.sin(t)*o,q.y+math.cos(t)*o))
    out=np.array(out);g=ndi.gaussian_filter1d(out,1.6,axis=0,mode='nearest');return [tuple(z) for z in g]
def loc(P,p): return [(a-P.x,b-P.y) for a,b in p]
def lot(P,k,x,y,w,d,a=0,pad=2,**kw): g=P.area(k,rect(x,y,w,d,a),a=a,**kw);RES.append(affinity.translate(rect(x,y,w+2*pad,d+2*pad,a),P.x,P.y));return g
def res(P,g): RES.append(affinity.translate(g,P.x,P.y))
def ring(P,k,p,closed=True,gate=None):
    l=LineString(P.w(list(p)+([p[0]] if closed else [])))
    if gate: l=l.difference(Point(P.x+gate[0],P.y+gate[1]).buffer(gate[2]))
    for u in getattr(l,'geoms',[l]): lines.append(dict(k=k,l=u))
def rail2(l,st=1): rails.append(dict(l=LineString(l),w=3.4,n=None,sd=1,br=[],tn=[]))
STJ={}      # name -> (x,y,angle)
def bigstation(P,name,x,y,a,L,col,d,side=-1,roof='#c9d3d6'):
    """interchange: the through line plus three more tracks, two island platforms, a side platform, a hall across the tracks and a square with bus bays"""
    X,Y=P.x+x,P.y+y;f=lambda u,v:off(X,Y,a,u,v*-side);STJ[name]=(X,Y,a)
    for v in(12.4,17.0,29.4): rail2(smooth([f(-L/2-150,0),f(-L/2-95,v*.25),f(-L/2-42,v*.86),f(-L/2-14,v),f(-L/4,v),f(0,v),f(L/4,v),f(L/2+14,v),f(L/2+42,v*.86),f(L/2+95,v*.25),f(L/2+150,0)],6))
    for v,w in((-5.6,5.4),(6.2,8.2),(23.2,8.2)):
        q=rect(*f(0,v),L,w,a);area('platform',q,a=a);OCC.add(q)
        for u in np.arange(-L/2+10,L/2-6,16): pt('lamp',*f(u,v))
        for u in np.arange(-L/2+18,L/2-10,32): pt('bench',*f(u,v+1.2),a)
        for s_ in(-1,1): bld([(*f(s_*L*.27,v),L*.36,w-1.4,a,'gable','#8f9ba2')],'canopy',None,None,1,add=False)
    bld([(*f(0,11.5),26,58,a,'flat',roof),(*f(0,11.5),12,50,a,'glass','#bcd9dc')],'station',None,None,3,add=False)
    bld([(*f(0,-19),78,17,a,'hip' if P.n!='星川' else 'flat',col),(*f(0,-20.5),24,24,a,'hip' if P.n!='星川' else 'flat',col)],'station',name,None,3)
    sq=rect(*f(0,-47),128,34,a);area('plaza',sq,a=a);RES.append(sq.buffer(2));RES.append(rect(*f(0,12),L+34,50,a));P.sq=f(0,-47);P.sqa=a
    for i in range(5): area('asphalt',rect(*f(-48+i*13,-50),4.2,15,a),a=a);pt('bus',*f(-48+i*13,-50),a+1.5708,1)
    area('asphalt',rect(*f(40,-50),30,13,a),a=a);[pt('car' if i%2 else 'car2',*f(29+i*7,-50),a+1.57,1) for i in range(4)]
    for u in(-58,20,60): pt('flowerbed',*f(u,-36),a)
    pt('clockpole',*f(4,-38),a);poi('train',name,*f(0,-20),d,2)
def stop_(P,name,x,y,a,L,side,roof,col,plat,d,w=26): station(P,name,x,y,a,L,side,roof,col,plat,d,w);STJ[name]=(P.x+x,P.y+y,a)
_jr=rng_(2026)
# ================================================================== 枫林城: the old capital. A chessboard of narrow houses, the palace, the river, the wooden stage on the hill
P=PJ('枫林城',24880,6650);P.gate('W',-820,-20);P.gate('E',470,262);P.gate('S',-520,600);P.gate('N',-280,-560)
EWn=['一条','二条','三条','四条','五条','六条','七条'];EWy=[-460,-300,-160,-20,120,260,400]
Rw=loc(P,alongriv('枫川',(24700,6130),(25060,7170),30));Re=loc(P,alongriv('枫川',(24700,6130),(25060,7170),-30))
def _at(R,y): i=min(range(len(R)),key=lambda i:abs(R[i][1]-y));return R[i][0]
P.road('street','枫川东岸',Rw,k=3);P.road('street','枫川西岸',Re,k=3)
for n,y in zip(EWn,EWy):
    main_=n in('四条','七条');x1=_at(Rw,y)-1
    if n=='二条':
        P.road('street','二条',[(-760,y),(-524,y)],False);P.road('street','二条',[(-276,y),(x1,y)],False)
    else: P.road('main' if main_ else 'street',n,[(-760,y),(-400,y+(0 if y!=-20 else 1)),(x1,y)],False)
    if y in(-160,-20,120,262,260,400): P.road('main' if main_ else 'street',n+'东',[(x1,y),(_at(Re,y),y),(330 if y>-100 else 250,y+(2 if y<200 else 0))],False)
for x,n,c in((-760,'西城根','street'),(-640,'织布街','lane'),(-520,'河沿','street'),(-280,'寺前街','street'),(-160,'锦街','lane')): P.road(c,n,[(x,-460),(x+1,0),(x,470 if x!=-760 else 400)],False)
P.road('main','中轴大路',[(-400,-160),(-400,470)],False,w=11)
for x,n in((250,'花见小路'),(330,'东山道')): P.road('lane' if x<300 else 'street',n,[(x,-160 if x<300 else -20),(x+4,120),(x,400)],False)
P.road('lane','白川弄',[(_at(Re,-90),-90),(160,-86),(250,-92)]);P.road('lane','豆腐弄',[(_at(Re,50),50),(200,54),(250,50)]);P.road('lane','酒藏弄',[(250,190),(300,194),(330,190)])
P.road('street','望枫坡',[(330,-20),(420,-40),(520,-52),(600,-96),(676,-120),(742,-168)]);P.road('lane','二年坡',[(520,-52),(560,-6),(566,70),(500,130),(420,160),(333,150)])
P.road('main',None,[(330,262),(400,262),(470,262)],False);P.road('main',None,[(-760,-20),(-820,-20)],False);P.road('street',None,[(-280,-460),(-280,-560)],False);P.road('main',None,[(-520,470),(-520,600)],False)
P.road('main','枫林大街',[(-760,400),(-700,470),(-520,470),(-400,470),(-280,470),(-160,470),(_at(Rw,470)-1,470)],False)
# palace
lot(P,'gravelc',-400,-310,228,288,0,3);ring(P,'whitewall',[(-512,-452),(-288,-452),(-288,-168),(-512,-168)],gate=(-400,-168,9));ring(P,'whitewall',[(-470,-400),(-330,-400),(-330,-232),(-470,-232)],gate=(-400,-232,7))
P.b(-400,-360,52,28,0,'hip','#565b60',kind='temple',name='枫林旧宫',hgt=4);P.b(-400,-388,30,14,0,'hip','#565b60',kind='temple',hgt=2);[P.b(-400+s*46,-352,12,44,0,'hip','#5f646a',kind='temple',hgt=2) for s in(-1,1)];P.b(-400,-168,18,8,0,'hip','#565b60',kind='temple',hgt=3)['use']='南门，只有节日才开';P.b(-400,-232,14,6,0,'hip','#5f646a',kind='temple',hgt=2)
P.area('raked',rect(-400,-300,96,58,0),a=0);[P.pt(k,x,y,0,z) for k,x,y,z in(('sakura',-430,-326,1.4),('orange_t',-370,-326,1.2),('toro',-420,-262,1.2),('toro',-380,-262,1.2))]
g=P.area('water',blob([(-322,-420),(-300,-430),(-294,-380),(-302,-330),(-296,-280),(-312,-250),(-320,-300),(-316,-360)]));P.area('jgarden',rect(-307,-335,30,220,0));areas[-1],areas[-2]=areas[-2],areas[-1];[P.pt('redmaple',-326+_jr.uniform(0,34),-440+i*17,0,_jr.uniform(.8,1.3)) for i in range(12)];P.line('bridge',[(-326,-340),(-296,-336)])
P.poi('temple','枫林旧宫',-400,-360,'从前住着一位只在秋天写信的女王。现在院子里的白砂，每天清晨由值班的人耙平。',2)
row('ginkgo',P.w([(-516,-458),(-284,-458)]),13,_jr,0,(.9,1.2));row('ginkgo',P.w([(-398,-150),(-398,460)]),15,_jr,8.2,(.8,1));row('ginkgo',P.w([(-398,-150),(-398,460)]),15,_jr,-8.2,(.8,1))
# temple with the pagoda
lot(P,'gravelc',-582,330,108,124,0,2);ring(P,'whitewall',[(-634,270),(-530,270),(-530,390),(-634,390)],gate=(-582,390,7));P.pt('pagoda',-606,356,0,1.5);P.b(-606,356,13,13,0,'flat','#6e665f',kind='temple',name='五层塔',hgt=9);P.b(-576,300,34,20,0,'hip','#565b60',kind='temple',name='晚钟寺',hgt=3);P.b(-546,300,10,16,0,'hip','#666b70',kind='temple');P.area('water',ell(-556,354,13,18,24,0,.12,3));P.pt('toro',-576,322);P.poi('temple','晚钟寺五层塔',-606,356,'塔不高，可是全城的人都用它认方向。傍晚的钟敲一百零八下，敲钟的人总说自己数错了。',2)
# maple garden by the river
g=blob([(-140,150),(-60,140),(_at(Rw,190)-10,160),(_at(Rw,230)-10,236),(-60,250),(-146,244)]);res(P,g)
P.area('jgarden',g);P.area('water',blob([(-112,190),(-84,176),(-52,186),(-30,204),(-56,222),(-92,218)]));P.b(-70,164,13,10,.1,'hip','#7a5547',kind='temple')['use']='茶室';[P.pt('redmaple',*q,0,_jr.uniform(.8,1.4)) for q in((-130,160),(-126,232),(-100,168),(-20,176),(-14,226),(-60,240),(-88,238),(-40,170),(-120,206))];P.line('bridge',[(-88,214),(-84,180)]);P.poi('leaf','染秋庭',-76,204,'水池边一圈枫树，十一月晚上点灯，树在水里再红一次。',2)
# market arcade
P.road('lane','锦街市场',[(-280,50),(-160,52),(_at(Rw,50),50)],False,w=5)
for x in range(-268,-10,26): bld([(P.x+x+12,P.y+51,24,7,0.01,'glass','#e3d5a8')],'arcade',None,None,1,add=False)
P.poi('basket','锦街市场',-190,50,'一条盖着玻璃顶的长巷，腌菜、豆腐、鱼干和刀具，一百二十步走完。',2)
# the stage temple on the eastern hill
_t=(800,-196);lot(P,'gravelc',800,-200,104,74,-.35,2);P.b(790,-206,40,26,-.35,'hip','#5a4a40',kind='temple',name='望枫台',hgt=4);P.area('deck',rect(*off(790,-206,-.35,0,22),38,16,-.35),a=-.35);P.b(*off(790,-206,-.35,38,-8),12,12,-.35,'hip','#7a5547',kind='temple');P.pt('pagoda',*off(790,-206,-.35,40,16),-.35,1);P.b(*off(790,-206,-.35,40,16),9,9,-.35,'flat','#a34b3a',kind='temple',hgt=6);P.b(748,-172,12,7,.95,'hip','#a34b3a',kind='temple',hgt=2)
[P.pt('redmaple',800+_jr.uniform(-80,90),-190+_jr.uniform(-80,100),0,_jr.uniform(.8,1.5)) for _ in range(0)];P.poi('temple','望枫台',790,-206,'整座木台没有用一根钉子。从这里看得见全城的屋顶和远处的白绒山。',2);P.pt('fall',*off(790,-206,-.35,-30,30),0,.7);P.poi('drop','三愿泉',*off(790,-206,-.35,-30,34),'水分成三股，只能喝一口，喝之前要想好。')
P.pt('torii',250,-172,0,1.1);lot(P,'gravelc',250,-206,50,56,0,2);P.b(250,-214,20,14,0,'hip','#a34b3a',kind='temple',name='白川小祠',hgt=2);[P.pt('toro',250+s*8,-190+i*9) for s in(-1,1) for i in range(2)];P.poi('temple','白川小祠',250,-214,'艺人登台之前会来这里试一声嗓子。')
for l_,o_,k in((Rw,-7,'redmaple'),(Re,7,'redmaple')): row(k,P.w(l_),12,_jr,o_,(.8,1.2),.8)
row('lantern',P.w([(250,-150),(252,118)]),11,_jr,2.8,(.9,1),.1);row('lantern',P.w([(_at(Re,-90)+6,-90),(160,-86),(246,-92)]),10,_jr,2.6,(.9,1),.1)
bigstation(P,'枫林中央站',-60,556,0,190,'#565b60','眠风最大的车站。环岛线和山线在这里换车，去小叶镇的车也从这里过。',side=-1)
P.st=(P.x-60,P.y+556,0);P.area('plaza',rect(-60,484,128,21,0),a=0);res(P,rect(-60,484,130,22,0));[P.pt(k_,x_,484,0,1) for k_,x_ in(('redmaple',-116),('flowerbed',-96),('bench',-84),('bench',-36),('flowerbed',-24),('redmaple',-4))]
for i,(y) in enumerate((-460,-300,-160,-20,120,260,400)): pass
for r in roads[-60:]:
    n=r['n'] or ''
    if r.get('town') or r.get('isl') or Point(P.x,P.y).distance(r['l'])>900: continue
    if n in('望枫坡','二年坡'): fr(r,ST['kyol'])
    elif n and n not in('枫林大街',) : fr(r,ST['kyo'])
P.label('上城',-600,-380);P.label('织屋一带',-680,120);P.label('锦坊',-210,120);P.label('花见小路一带',200,30);P.label('东山',560,120)
P.hull=affinity.translate(blob([(-800,-500),(-300,-560),(60,-520),(300,-240),(700,-260),(860,-160),(620,140),(420,440),(200,600),(-200,620),(-560,600),(-810,460)]),P.x,P.y)
# ================================================================== 星川: the city that does not switch off its lights
P=PJ('星川',25470,10450);_turn0(P,90);P.gate('E',700,60);P.gate('W',-760,60);P.gate('N',230,-420)
_ew=[(-230,'高架下','street'),(-130,'贩卖机巷','lane'),(-40,'二街','street'),(60,'银河大街','main'),(160,'四街','street'),(262,'电气街','street'),(366,'仓前坊','street'),(470,'海滨大道','main')]
_ns=[(-650,'西一番','street'),(-540,'西二番','lane'),(-430,'塔下街','street'),(-320,'剧场街','street'),(-210,'胶片巷','lane'),(-100,'星川大街','main'),(20,'唱片行街','street'),(130,'深夜食堂街','lane'),(230,'河端街','street')]
for y,n,c in _ew: P.road(c,n,[(-650,y),(-100,y),(230,y)],False,**({'w':13} if n=='银河大街' else {}))
for x,n,c in _ns: P.road(c,n,[(x,-230),(x,60),(x,470)],False,**({'w':13} if n=='星川大街' else {}))
P.road('main',None,[(230,60),(320,60),(440,58),(560,60),(700,60)],False);P.road('main',None,[(-650,60),(-760,60)],False);P.road('street',None,[(230,-230),(230,-420)],False)
for x,n in((460,'东一番'),(560,'东二番'),(660,'东三番')): P.road('lane',n,[(x+(0),-150),(x,60),(x,330)],False)
for y,n in((-150,'学园前'),(-50,'东二街'),(160,'东四街'),(250,'球场前'),(330,'东六街')): P.road('lane',n,[(460,y),(660,y)],False)
P.area('scramble',rect(-100,60,34,34,0),a=0);poi_=P.poi;P.poi('star','星川十字路口',-100,60,'绿灯亮的时候，四个方向的人一起走过来，从来没有谁撞到谁。',2)
g=lot(P,'park',-375,212,96,86,0,1);P.pt('skytower',-375,206,0,1.25);P.b(-375,206,30,30,0,'flat','#c9542f',kind='tower',name='星空塔',hgt=26);P.poi('star','星空塔',-375,206,'红白两色的高塔，晴天从小叶镇的屋顶上也看得见塔顶的灯。塔的影子每天扫过整座城，像一根很慢的时针。',2);[P.pt('round',-375+44*math.cos(a),212+38*math.sin(a),0,1) for a in np.arange(.2,6.2,.42)]
g=lot(P,'plaza',75,-88,96,60,0,1);P.b(75,-96,60,30,0,'flat','#8d99a3',kind='tower_b',name='末班电影院',hgt=5);P.pt('billboard',75,-78,0,1.6);P.poi('star','末班电影院',75,-96,'最后一场总是演到末班车开走以后，散场的人一起等第一班车。',2)
P.b(-265,-86,72,60,0,'flat','#c4c1b6',kind='tower_b',name='星川百货',hgt=9);P.pt('ferris',-265,-86,0,.5);res(P,rect(-265,-86,78,66,0));P.poi('cart','星川百货',-265,-86,'楼顶有一座很小的摩天轮，票价三十年没有变。',2)
# harbour front
_sy=min((y for y in range(480,900,4) if not LAND.contains(Point(P.x-100,P.y+y))),default=700);HB=_sy
P.area('quay',Polygon([(-420,_sy-44),(200,_sy-44),(200,_sy+4),(-420,_sy+4)])) if 0 else None
P.road('main','星川大街',[(-100,470),(-100,_sy-34)],False,w=13);P.road('street','海滨步道',[(-420,_sy-60),(-260,_sy-40),(-100,_sy-34),(60,_sy-40),(180,_sy-60)])
lot(P,'park',-300,(470+_sy-50)/2,150,_sy-60-478-14,0,1) if _sy>560 else None
P.area('pier',rect(-60,_sy+34,7,92,0));P.area('pier',rect(-60,_sy+78,74,9,0));P.poi('ferry','星川码头',-60,_sy+60,'往旧城港和热带岛屿的船从这里开。',2);P.ferry=(P.x-60,P.y+_sy+92)
_fy=(482+_sy-50)/2+6;P.pt('ferris',40,_fy,0,1.5);P.b(40,_fy,10,34,0,'flat','#aeb6bb',kind='ware')['use']='摩天轮的乘坐口';res(P,rect(40,_fy,66,52,0));P.poi('star','海边的摩天轮',40,_fy,'转一圈十五分钟，正好够说完一件一直没说的事。',2);P.area('plaza',rect(38,_fy+2,104,46,0),a=0);P.b(4,_fy+6,13,13,0,'cone','#d98a8f',kind='shop',hgt=1)['use']='旋转木马，马都有名字';P.b(76,_fy-6,16,9,.1,'gable','#e0b04a',kind='shop')['use']='打靶和捞金鱼';P.b(78,_fy+12,9,7,-.1,'hip','#5b9fbd',kind='shop')['use']='刨冰店';[P.pt(k_,x_,_fy+y_,0,1) for k_,x_,y_ in(('st_sweet',18,20),('st_hot',28,20),('st_bloom',56,20),('st_fruit',64,20),('bench',10,-12),('bench',66,2),('lamp',-10,-16),('lamp',86,-16),('lamp',86,20),('lamp',-10,20),('spinner',56,-14),('fountain',22,-10))];res(P,rect(38,_fy+2,108,50,0));P.road('path',None,[(-93,_fy+8),(-60,_fy+2),(-15,_fy+4)])
for i_ in range(34):
    a_=i_*2.39996;d_=math.sqrt((i_+3)/37);q_=(-300+72*d_*math.cos(a_),_fy+(_sy-560)*.5*d_*math.sin(a_))
    if abs(q_[0]+290)<44 and abs(q_[1]-_fy)<24: continue
    P.pt(('round','ginkgo','pine')[i_%3],*q_,0,.8+.05*((i_*7)%8))
P.area('water',blob([(-364,_fy+30),(-340,_fy+20),(-322,_fy+30),(-332,_fy+44),(-356,_fy+46)]));P.road('path',None,[(-226,_fy+34),(-262,_fy+28),(-300,_fy+30),(-318,_fy+14),(-344,_fy+8),(-352,_fy-24),(-300,_fy-30),(-240,_fy-28),(-226,_fy-20)])
P.b(-300,_fy,52,30,.1,'round' if 0 else 'flat','#7fb0bd',kind='ware',name='星川水族馆',hgt=3);P.b(-268,_fy+4,24,24,0,'dome','#9fd0da',kind='ware',hgt=2);P.poi('fish','星川水族馆',-300,_fy,'最大的水槽里只有一条鱼，它不大，只是喜欢宽敞。',2)
bigstation(P,'星川中央站',-100,-290,0,210,'#8d99a3','高架站台，楼下是商店街。环岛线在这里换路面电车。',side=1)
P.st=(P.x-100,P.y-290,0)
for r in roads[-40:]:
    n=r['n'] or ''
    if r.get('isl') or r['l'].distance(Point(P.x,P.y))>900 or not n: continue
    m=r['l'].centroid
    if n in('星川大街','银河大街') : fr(r,ST['neoT'])
    elif n in('剧场街','唱片行街','二街','四街','电气街','塔下街','高架下'): fr(r,ST['neoM'])
    elif n in('贩卖机巷','胶片巷','深夜食堂街','河端街','仓前坊','海滨大道'): fr(r,ST['neoS'])
    else: fr(r,ST['neoH'])
P.label('十字路口一带',-60,20) if 0 else None;P.label('电气街一带',-200,310);P.label('塔下',-480,220);P.label('学园',560,-90);P.label('海滨',-180,430)
P.hull=affinity.translate(blob([(-740,-260),(-300,-350),(240,-360),(700,-220),(740,360),(400,430),(240,_sy-30),(-440,_sy-30),(-720,480)]),P.x,P.y)
_turn1(P)
# ================================================================== 灯河港: a canal with stone warehouses and gas lamps
P=PJ('灯河港',24000,13300);_o=(-280,-190);_a=-.30;K=lambda u,v:off(_o[0],_o[1],_a,u,v);KW=lambda p:[K(*q) for q in p]
P.gate('E',*K(400,300));P.gate('S',*K(-60,520))
def _shore(u):
    for v in range(-20,-420,-4):
        x,y=K(u,v)
        if not LAND.contains(Point(P.x+x,P.y+y)): return v
    return -420
_cl=[(-430,_shore(-430)+0),(-400,-60),(-350,-10),(-260,0),(-120,-4),(20,4),(150,-2),(250,-14),(300,-60),(318,_shore(318))];_cw=LineString(P.w(KW(smooth(_cl,8))));_x7=_cw.intersection(unary_union(_JR));_rv=min((_cw.project(Point(c)) for u in getattr(_x7,'geoms',[_x7]) for c in u.coords),default=_cw.length);print('canal',round(_rv),round(_cw.length))
from shapely.ops import substring as _ss7
_cw=_ss7(_cw,0,min(_cw.length,_rv+4));_m0=_cw.interpolate(0);_m1=_cw.interpolate(30);_t7=math.atan2(_m0.y-_m1.y,_m0.x-_m1.x)
CAN=unary_union([_cw.buffer(12.5,cap_style=2),Polygon([off(_m0.x,_m0.y,_t7,u,-(12.5+9*max(0,(u+34)/54)**2)) for u in range(-40,21,4)]+[off(_m0.x,_m0.y,_t7,u,12.5+9*max(0,(u+34)/54)**2) for u in range(20,-41,-4)])]).buffer(1).buffer(-1);CANL=LineString([off(_m0.x,_m0.y,_t7,u,0) for u in(-60,22)]);area('canalw',CAN,cl=LineString(list(_cw.coords)[::-1][:-1]+[off(_m0.x,_m0.y,_t7,u,0) for u in(0,30,60)]));RES.append(CAN.buffer(2))
P.road('street','灯河步道',KW([(-340,26),(-260,19),(-120,15),(20,23),(150,17),(244,8)]),k=5);P.road('street','仓库路',KW([(-330,-40),(-250,-22),(-120,-26),(20,-18),(150,-24),(240,-36)]),k=5)
P.road('street','码头路',KW([(-10,-20),(-6,-74),(16,-150),(52,_shore(60)+34),(60,_shore(60)+3)]))
for v,n,c in((92,'玻璃街','street'),(170,'八音盒街','main'),(250,'汽笛街','street'),(330,'坡上街','lane'),(410,'见港路','lane')): P.road(c,n,KW([(-330,v+6),(-120,v),(100,v+4),(330,v-2)]),k=5)
for u,n,c,v1 in((-330,'西仓坡','lane',410),(-230,'鱼板坡','lane',410),(-120,'洋灯坡','street',410),(-10,'船见坡','main',520),(110,'砖瓦坡','street',410),(220,'税关坡','lane',410),(330,'东坡','lane',330)): P.road(c,n,KW([(u,22),(u+4,170),(u,v1)]),False)
P.road('main',None,KW([(-10,520),(-60,520)]),False);P.road('main',None,KW([(330,168),(372,230),(400,300)]))
for u in(-230,-10,150): P.road('street' if u==-10 else 'lane',None,KW([(u,24),(u,-22)]),False)
_jr2=rng_(31)
for i,u in enumerate(np.arange(-300,232,31)):           # stone and brick warehouses, gable to the water, no two alike
    if any(abs(u-q)<17 for q in(-230,-10,150)): continue
    d=_jr2.uniform(26,38);w=_jr2.uniform(20,27);n=_jr2.choice((1,1,2));c=_jr2.choice(PALS['brick']+['#8f8a80','#a19a8c','#7d8790'])
    x,y=K(u,-32-3.2-d/2);b=P.b(x,y,w,d,_a,'gable',c,kind='ware',hgt=2+n%2);b['use']=['玻璃工坊','八音盒的展厅','啤酒仓库','旧船具店','海产仓库','音乐厅','制冰厂','空着，留给夏天的展览'][i%8]
    pt('hoist',*P.w([K(u,-34)])[0],_a) if i%3==0 else None
for u in range(-330,236,17): P.pt('gaslamp',*K(u,13.6 if u<-60 else 16.5),0)
for u in(-280,-170,-60,60,200): P.pt('punt',*K(u,3),_a+.05,1.1)
P.poi('boat','灯河',*K(-60,0),'天黑以前点灯的人会划船过来，一盏一盏把煤气灯点亮。',2);P.poi('gear','八音盒馆',*K(-175,-52),'一万个八音盒，每一个都只记得一首歌。',2)
P.b(*K(-60,140),22,26,_a,'hip','#6f8a94',kind='stone',name='旧海关',hgt=4);P.b(*K(-60,140),9,9,_a,'dome','#5f8f86',kind='tower',hgt=6);res(P,rect(*K(-60,140),28,30,_a));P.poi('clock','旧海关钟楼',*K(-60,140),'钟快了七分钟，没有船因此误点，因为大家都算进去了。')
for u in(-150,60,190):      # finger quays on the sea side
    s_=_shore(u);x,y=K(u,s_-34);P.area('quay',rect(x,y,15,84,_a),a=_a);P.pt('portcrane',*K(u,s_-40),_a-1.57,.9) if u!=60 else None;P.pt('coaster' if u==-150 else 'trawler',*K(u+15,s_-44),_a+1.57,.8);[P.pt('bollard',*K(u-6,s_-10-i*18)) for i in range(4)]
P.poi('ferry','灯河港码头',*K(60,_shore(60)-44),'货船和渔船靠在这里，每天有一班船去海边小镇。',2);P.ferry=(P.x+K(60,_shore(60)-88)[0],P.y+K(60,_shore(60)-88)[1])
stop_(P,'灯河港站',470,60,math.pi/2,110,1,'hip','#6f8a94',2,'出站往海的方向走，坡一直向下。环岛线和山线在这里分开。',34);P.st=(P.x+470,P.y+60,math.pi/2);P.road('street','站前坡',[(442,64),(380,66),(300,24),(238,-2),(190,-22)])
for r in roads[-24:]:
    n=r['n'] or ''
    if n in('坡上街','见港路','西仓坡','鱼板坡','税关坡','东坡'): fr(r,ST['gaso'])
    elif n and n!='仓库路': fr(r,ST['gas'])
P.label('仓库一带',*K(-90,-66));P.label('坡上',*K(60,370));P.hull=affinity.translate(Polygon(smooth([K(-400,-70),K(-350,430),K(-40,540),K(380,440),K(410,60),K(300,-90),K(0,-130)],6,True)),P.x,P.y)
# ================================================================== 白鹤城: castle town. Two moats, the white keep on its hill, crooked streets that make an enemy lose his way
P=PJ('白鹤城',25760,11950);C_=(-180,-140);P.gate('E',650,190);P.gate('N',170,-470);P.gate('S',160,560)
def octo(cx,cy,rx,ry,n=2.6,k=36,w=0,s=0):
    r=rng_(s);return Polygon([(cx+rx*(1+r.uniform(-w,w))*math.copysign(abs(math.cos(t))**(2/n),math.cos(t)),cy+ry*(1+r.uniform(-w,w))*math.copysign(abs(math.sin(t))**(2/n),math.sin(t))) for t in np.linspace(0,2*math.pi,k,endpoint=False)]).buffer(-9).buffer(18).buffer(-9).simplify(.4)
h1=octo(*C_,118,102,3,40,.03,3);m1=octo(*C_,142,126,3,40,.02,4).difference(h1);h2=octo(C_[0]+6,C_[1]+8,232,208,4,48,.02,5);m2=octo(C_[0]+6,C_[1]+8,260,236,4,48,.015,6).difference(h2)
br1=unary_union([rect(C_[0]+10,C_[1]+114,9,40,0),rect(C_[0]-130,C_[1]+6,40,7,0)]);br2=unary_union([rect(C_[0]+100,C_[1]+230,10,44,0),rect(C_[0]+252,C_[1]-60,46,9,0),rect(C_[0]-90,C_[1]-216,8,44,0)])
for g,b in((m1,br1),(m2,br2)):
    q=g.difference(b)
    for u in getattr(q,'geoms',[q]): P.area('moat',u);res(P,u.buffer(2))
P.area('jgarden',h1.buffer(-3));res(P,h1.buffer(1));P.area('gravelc',octo(C_[0],C_[1]-8,56,46,3,30));ring(P,'stonewall',list(h1.buffer(-1.5).simplify(1).exterior.coords)[:-1]);ring(P,'whitewall',list(octo(C_[0],C_[1]-8,60,50,3,30).exterior.coords)[:-1],gate=(C_[0]+20,C_[1]+42,8))
P.b(C_[0],C_[1]-12,30,26,.06,'flat','#f3f1ea',kind='temple',name='白鹤楼',hgt=12);P.pt('keep',C_[0],C_[1]-12,.06,1.35);P.b(C_[0]+32,C_[1]-6,14,14,.06,'hip','#f3f1ea' if 0 else '#5c6167',kind='temple',hgt=5);P.b(C_[0]+22,C_[1]+20,26,7,.06,'hip','#5c6167',kind='temple',hgt=2);P.b(C_[0]-34,C_[1]+14,9,22,.06,'hip','#5c6167',kind='temple',hgt=3)
for a_ in(.62,2.45,3.85,5.5): q_=(C_[0]+57*math.cos(a_),C_[1]-8+46*math.sin(a_));P.b(*q_,9,9,.06,'hip','#5c6167',kind='temple',hgt=4)['use']='角楼，从前用来看远处的烟'
for i_ in range(46):
    a_=i_*2.39996;d_=.70+.24*((i_*7)%10)/10;q_=(C_[0]+118*d_*math.cos(a_),C_[1]+102*d_*math.sin(a_))
    if abs(q_[0]-C_[0]-20)<17 and q_[1]>C_[1]: continue
    P.pt('sakura' if i_%3==0 else 'pine' if i_%3==1 else 'round',*q_,0,.8+.06*((i_*5)%9))
P.b(C_[0]-84,C_[1]-30,20,10,1.4,'hip','#5c6167',kind='temple',hgt=2)['use']='米仓，墙有一米厚';P.b(C_[0]+82,C_[1]-34,18,9,-1.35,'hip','#5c6167',kind='temple',hgt=2)['use']='兵器库，现在放祭典的鼓';P.pt('well',C_[0]-30,C_[1]+30);[P.pt('bench',C_[0]+88+i_*2,C_[1]+20+i_*9,1.5) for i_ in range(3)]
P.poi('gate','白鹤城',C_[0],C_[1]-12,'白墙的高楼，屋脊两头是一对金色的鹤。冬天真的鹤回来，会先绕着它飞一圈。',2)
P.road('street','登城道',[(C_[0]+100,C_[1]+262),(C_[0]+100,C_[1]+196),(C_[0]+30,C_[1]+176),(C_[0]+10,C_[1]+136),(C_[0]+10,C_[1]+96),(C_[0]+40,C_[1]+66),(C_[0]+18,C_[1]+36)]);P.road('street','正门大街',[(C_[0]+284,C_[1]-60),(C_[0]+222,C_[1]-60),(C_[0]+190,C_[1]+60),(C_[0]+100,C_[1]+196)])
P.road('lane','内河路',[(C_[0]-90,C_[1]-246),(C_[0]-90,C_[1]-190),(C_[0]-180,C_[1]-120),(C_[0]-190,C_[1]+40),(C_[0]-120,C_[1]+160),(C_[0]+30,C_[1]+176)])
for x,y in((C_[0]+100,C_[1]+204),(C_[0]+216,C_[1]-60),(C_[0]-90,C_[1]-196)): P.b(x+(0),y,16 if x!=C_[0]+216 else 8,8 if x!=C_[0]+216 else 16,0,'hip','#50565e',kind='temple',hgt=3)['use']='城门，天黑关一半';res(P,rect(x,y,18,18,0))
g=octo(C_[0]+165,C_[1]+110,30,54,2.4,24);P.area('park',g);res(P,g);[P.pt('pine',C_[0]+150+_jr.uniform(-10,40),C_[1]+80+i*9,0,_jr.uniform(1,1.5)) for i in range(7)]
_mb=[(300,-300,'老宅坡'),(300,160,'')]
P.road('main','城前大街',[(104,-200),(150,-196),(150,-60),(212,-56),(212,90),(120,96),(-80,100),(-80,124)],True,k=2);P.road('main','白鹤站前',[(212,60),(330,62),(330,86),(440,88),(498,86)],False)
for p,n,c in(([(330,62),(330,-120),(260,-124),(260,-240),(170,-300)],'锻冶坊','street'),([(330,86),(332,230),(240,236),(238,330),(100,336)],'酒家坊','street'),([(120,96),(122,210),(30,214),(30,330),(-90,334)],'盐屋坊','street'),([(212,90),(214,160),(240,236)],'曲角','lane'),([(-80,124),(-84,240),(-90,334)],'米藏坊','lane'),([(30,214),(-84,216)],'染物坊','lane'),([(240,236),(122,232)],'木桶坊','lane'),([(100,336),(104,440),(160,560)],'南口街','main'),([(150,-60),(260,-62),(330,-60)],'弓坊','lane'),([(330,0),(420,-6),(440,-80),(420,-180),(330,-184)],'寺前街','street'),([(332,230),(430,230),(440,160),(440,88)],'茶馆坊','lane')): P.road(c,n,p,False)
for p,n in(([(170,-300),(40,-410),(-120,-420),(-280,-420),(-440,-360)],'老宅大街'),([(-440,-360),(-476,-200),(-480,-40),(-440,120)],'松影路'),([(-440,120),(-300,140),(-180,122),(-80,124)],'梅屋敷路'),([(170,-300),(170,-470)],None),([(-300,140),(-306,260),(-200,300),(-90,334)],'竹垣路')): P.road('street' if n!='竹垣路' else 'lane',n,p,k=4)
for r in roads[-24:]:
    n=r['n'] or ''
    if r['l'].distance(Point(P.x,P.y))>700: continue
    if n in('老宅大街','松影路','梅屋敷路','竹垣路'): fr(r,ST['buke'])
    elif n and n not in('登城道','正门大街','内河路'): fr(r,ST['joka'])
for i,(x,y,w,d) in enumerate(((468,-150,40,44),(470,-100,38,40),(466,-40,42,44))):       # a row of temples
    lot(P,'gravelc',x,y,w,d,0,1);P.b(x+4,y-4,18,14,0,'hip','#565b60',kind='temple',name=('鹤寿寺','猫石寺','雨音寺')[i],hgt=2);P.pt('toro',x-10,y+6);P.pt('pine',x-12,y-12,0,1.2);P.poi('temple',('鹤寿寺','猫石寺','雨音寺')[i],x+4,y-4,('屋檐下挂着一千只纸鹤，颜色褪得最浅的那只最老。','门口的石头像一只睡着的猫，老人说它换过姿势。','屋檐下有一只倒扣的水缸，雨滴下去像琴。')[i])
lot(P,'jgarden',-566,-300,104,84,0,2);P.area('water',blob([(-600,-316),(-586,-304),(-570,-318),(-540,-332),(-548,-306),(-524,-290),(-552,-286),(-560,-268),(-572,-286),(-596,-290)]));P.b(-532,-270,14,11,0,'hip','#5c6167',kind='machiya')['use']='可以喝茶的水亭';[P.pt('pine',-606+i*15,-336,0,_jr.uniform(.9,1.4)) for i in range(6)];P.poi('leaf','鹤影园',-566,-304,'从前城主的花园。池子的形状是一只张开翅膀的鹤，要从高楼上才看得出来。',2)
stop_(P,'白鹤城站',530,80,math.pi/2,120,1,'hip','#50565e',2,'站台上就看得见高楼。环岛线和去灯河港的电车都停。',34);P.st=(P.x+530,P.y+80,math.pi/2)
P.label('老宅区',-330,-390);P.label('工匠坊',180,200);P.label('寺前街一带',400,-120);P.hull=affinity.translate(blob([(-500,-380),(-200,-450),(180,-440),(460,-220),(520,160),(420,300),(150,480),(-140,380),(-460,180)]),P.x,P.y)
# ================================================================== 雾泉乡: inns on both sides of a hot stream
P=PJ('雾泉乡',23050,6950);P.gate('W',-330,170);P.gate('E',330,-150)
A0,A1=(23420,6850),(22720,7050);N1=loc(P,alongriv('雾川',A0,A1,17));N2=loc(P,alongriv('雾川',A0,A1,-17))
P.road('street','温泉坡',N1,k=3);P.road('lane','石板路口',N2,k=3)
_jy=rng_(77)
def inns(pts_,sd,seed):
    l=LineString(P.w(pts_));s=16;j=0;R=rng_(seed)
    while s<l.length-24:
        w=R.uniform(22,34);q=l.interpolate(s+w/2);u=l.interpolate(s+w/2+4);t=math.atan2(u.y-q.y,u.x-q.x);d=R.uniform(12,16);o=sd*(3.4+d/2);x,y=off(q.x,q.y,t,0,o);c=R.choice(PALS['yu'])
        g=rect(x,y,w,d+4,t)
        if any(abs(l.project(Point(b))-(s+w/2))<w/2+5 for b in YB) or not LP.contains(g) or slp(x,y)>.62: s+=9;continue
        pr=[(x,y,w,d,t,'hip',c)];z=R.random()
        if z<.7: pr.append((*off(x,y,t,R.choice((-1,1))*(w/2-5),sd*(d/2+5)),9,14,t,'hip',c))
        if z<.3: pr.append((*off(x,y,t,0,sd*(d/2+6)),8,12,t,'gable',c))
        b=bld(pr,'machiya',None,None,R.choice((3,3,4)));b['use']=R.choice(('温泉旅馆，三层木楼','老旅馆，走廊会响','旅馆，宽袍可以穿出门','旅馆，窗下就是河'))
        bx=off(x,y,t,(w/2+7)*R.choice((-1,1)),sd*(d/2+4));G=ell(*bx,5,3.6,16,t,.15,j)
        if slp(*bx)<.6 and not OCC.hit(G.buffer(1)) and j%2==0: area('hotspring',G);OCC.add(G.buffer(2));pt('steam',*bx,0,.8);area('jgarden',Point(bx).buffer(8.5));areas[-1],areas[-2]=areas[-2],areas[-1]
        pt('lantern',*off(q.x,q.y,t,-w/2,sd*2.4));j+=1;s+=w+R.uniform(4,11)
YB=[]
for t_,n in((.2,'汤桥'),(.5,'红栏桥'),(.78,None)):
    a=P.w([N1[int(t_*(len(N1)-1))]])[0];l2=LineString(P.w(N2));b=l2.interpolate(l2.project(Point(a)));YB+=[a,(b.x,b.y)];roads.append(dict(c='path',n=n,l=LineString([a,(b.x,b.y)]),w=3.4))
    if n=='红栏桥': RB=((a[0]+b.x)/2,(a[1]+b.y)/2)
m=N1[int(.36*(len(N1)-1))];sd=1;_c=off(m[0],m[1],0,-4,34);YH=_c;lot(P,'plaza',*_c,56,36,-.15,2);P.area('hotspring',rect(*_c,26,11,-.15));[P.line('fence',[off(*_c,-.15,-14+i*4.6,-7),off(*_c,-.15,-14+i*4.6,7)]) for i in range(7)];[P.pt('steam',*off(*_c,-.15,a,b),0,1.2) for a,b in((-8,0),(2,-2),(9,2))];P.pt('lamp',*off(*_c,-.15,-24,-14));P.poi('steam','泉田',*_c,'泉水从地下涌出来的时候太烫，要先流过七道木槽。全村的热水都从这里分出去。',2);YB.append(P.w([m])[0])
inns(N1,1,5);inns(N2,-1,6);poi('drop','红栏桥',*RB,'下雪的晚上，桥是整条河上唯一有颜色的东西。',2)
P.road('street','雾坡',[N1[0],(400,-128),(330,-150)] if N1[0][0]>330 else [N1[0],(330,-150)]);P.road('street',None,[N1[-1],(-330,170)]) 
P.road('steps','药草石阶',[N2[int(.55*len(N2))],(N2[int(.55*len(N2))][0]+10,N2[int(.55*len(N2))][1]-46),(N2[int(.55*len(N2))][0]-6,N2[int(.55*len(N2))][1]-92)],False);_q=(N2[int(.55*len(N2))][0]-6,N2[int(.55*len(N2))][1]-108);lot(P,'gravelc',*_q,40,28,0,1);P.b(*_q,18,13,0,'hip','#5a4a40',kind='temple',name='药草堂',hgt=2);P.pt('toro',_q[0]-10,_q[1]+10);P.pt('toro',_q[0]+10,_q[1]+10);P.poi('temple','药草堂',*_q,'泡完温泉的人会来这里还一双木屐。')
P.hull=affinity.translate(Polygon(smooth([(420,-190),(380,-40),(120,90),(-320,190),(-350,60),(-120,-140),(200,-110)],6,True)),P.x,P.y);P.label('上汤',250,-20);P.label('下汤',-210,30)
stop_(P,'雾泉站',40,128,-.04,84,-1,'hip','#6a4a3f',1,'下车就闻得到温泉的味道，站台上有一个泡脚的池子。',20);P.st=(P.x+40,P.y+128,-.04)
_n5=min((LineString(q_) for q_ in(N1,N2)),key=lambda l_:l_.distance(Point(40,120)));_p5=_n5.interpolate(_n5.project(Point(30,100)));P.road('lane','青石坡',[(34,106),(22,90),(_p5.x,_p5.y)]);P.road('lane',None,[(22,90),(-30,92),(-66,98)])
lot(P,'schoolyard',-96,92,44,30,-.03,2);P.b(-102,84,26,10,-.03,'hip','#7a5547',kind='school',name='雾泉分校')['use']='两间教室，暖气就是温泉水';P.b(-83,87,8,14,-.03,'hip','#7a5547',kind='school');P.pt('swing',-110,99);P.pt('sandpit',-100,100);P.area('hotspring',rect(-84,100,8,3.4,-.03));P.pt('steam',-84,100,0,.6);P.pt('bell',-90,97);P.poi('school','雾泉分校',-102,84,'体育课以后，全班一起泡脚。')
# ================================================================== 雪笠村: steep thatched houses, all facing the same way
P=PJ('雪笠村',21900,6330);P.gate('N',-120,-300);P.gate('S',150,300)
P.road('street','雪笠道',[(-120,-300),(-90,-180),(-40,-90),(-20,20),(40,120),(120,200),(150,300)]);w1=P.road('lane','水车弄',[(-90,-180),(-180,-110),(-190,20),(-110,110),(40,120)]);w2=P.road('lane','萱场弄',[(-40,-90),(80,-130),(180,-60),(170,60),(40,120)]);w3=P.road('path',None,[(-20,20),(80,0),(172,10)]);w4=P.road('path',None,[(-190,20),(-100,10),(-20,20)])
_gs=rng_(14);_GB=[]
_uses=['尖顶草屋，一楼住人，阁楼养蚕','尖顶草屋，冬天在屋里织布','尖顶草屋，留宿走不了的旅人','尖顶草屋，做木碗的人家','尖顶草屋，三代人住在一起','尖顶草屋，炉子一年没有灭过']
for _ in range(1500):
    x,y=_gs.uniform(-250,250),_gs.uniform(-250,250);w=_gs.uniform(11,14);d=_gs.uniform(17,25);g=affinity.translate(rect(x,y,w+3,d+4,.12),P.x,P.y);c=Point(P.x+x,P.y+y)
    dr=min(r['l'].distance(c) for r in roads[-5:])
    if len(_GB)>=44: break
    if dr<12 or dr>62 or slp(c.x,c.y)>.3 or WP.intersects(g) or any(q.distance(g)<11 for q in _GB) or any(r['l'].distance(g)<3.5 for r in roads[-5:]): continue
    b=bld([(c.x,c.y,w,d,.12,'gassho',_gs.choice(PALS['kaya']))],'gassho',None,None,3);b['use']=_gs.choice(_uses);_GB.append(g)
    if _gs.random()<.6: q=off(c.x,c.y,.12,w/2+5,_gs.uniform(-5,5));bld([(*q,5,6,.12,'gassho',PALS['kaya'][1])],'shed') if not any(z.distance(Point(q))<5 for z in _GB[:-1]) else None
    pt('logs',*off(c.x,c.y,.12,-w/2-2.6,2),.12+1.57,.8);pt('snowheap',*off(c.x,c.y,.12,w/2+2.2,-6),0,_gs.uniform(.7,1.2))
P.b(-150,-180,20,15,.12,'gassho','#94804f',kind='gassho',name='雪笠小祠',hgt=3);P.pt('torii',-128,-168,1.2,.9);P.poi('temple','雪笠小祠',-150,-180,'每年冬天给神像换一顶新的草笠。');P.area('deck',rect(-210,-210,20,12,.6),a=.6);P.poi('eye','雪见台',-210,-210,'晚上家家点灯，从这里看下去像一窝发光的蘑菇。',2)
P.hull=affinity.translate(ell(0,0,265,265),P.x,P.y)
# ================================================================== 鹿鸣原: deer lawns, the great hall and the old cedar shrine
P=PJ('鹿鸣原',26470,9250);P.gate('W',-420,210);P.gate('E',330,170);P.gate('S',60,400)
P.road('main','三条街',[(-420,210),(-300,212),(-180,206),(-60,190)]);P.road('street','林荫步道',[(-60,190),(-20,60),(0,-40)],w=9);P.road('street','鹿之道',[(-60,190),(80,176),(200,180),(330,170)]);P.road('lane','饼屋弄',[(-300,212),(-296,300),(-180,306),(-176,206)],False);P.road('lane','笔墨弄',[(-240,209),(-238,303)],False);P.road('street','站前路',[(-440,60),(-404,66),(-392,130),(-386,211)]);P.road('street',None,[(-60,190),(-60,270),(0,330),(60,400)]);P.road('lane','若草路',[(-300,212),(-330,100),(-300,-40),(-180,-120)])
lot(P,'gravelc',0,-150,190,190,0,2);[P.b(x,y,w,d,0,'hip','#565b60',kind='temple',hgt=2) for x,y,w,d in((-92,-150,6,186),(92,-150,6,186),(0,-242,186,6),(-52,-58,78,6),(52,-58,78,6))];P.b(0,-58,24,13,0,'hip','#50565e',kind='temple',hgt=5)['use']='南大门，两边各站着一位木头守卫'
P.b(0,-176,58,48,0,'hip','#4f555b',kind='temple',name='鹿鸣大殿',hgt=9);P.pt('roofcrown',0,-176,0,2.5);P.area('raked',rect(0,-110,40,60,0),a=0);P.pt('toro',0,-128,0,2.2);[P.pt('toro',s*24,-78-i*14) for s in(-1,1) for i in range(4)];P.poi('temple','鹿鸣大殿',0,-176,'岛上最大的木头房子。柱子底下有一个洞，小孩钻得过去，大人只能把手伸进去。',2)
lot(P,'gravelc',-150,-10,52,46,0,1);P.pt('pagoda',-150,-14,0,1.35);P.b(-150,-14,12,12,0,'flat','#6e665f',kind='temple',name='鹿影塔',hgt=8);P.area('water',blob([(-150,60),(-110,50),(-86,74),(-100,104),(-144,108),(-172,84)]));res(P,ell(-130,80,48,34));P.poi('temple','鹿影塔',-150,-14,'塔和它在池子里的影子之间，常常站着一只鹿。')
for g in(blob([(20,40),(120,20),(230,40),(260,130),(150,160),(30,150),(0,100)]),blob([(130,-200),(250,-220),(320,-120),(300,-10),(160,-10),(126,-100)]),blob([(-270,-30),(-190,-60),(-200,20),(-230,110),(-290,90)])): P.area('turfgrass',g);res(P,g);[P.pt('deer',*(lambda q:(q.x-P.x,q.y-P.y))(next(Point(P.x+_jr.uniform(-290,330),P.y+_jr.uniform(-220,170)) for _ in iter(int,1) if 0) if 0 else affinity.translate(g,P.x,P.y).representative_point())) for _ in range(0)];[(P.pt('deer',x,y,_jr.uniform(0,6),_jr.uniform(.8,1.1)) if g.buffer(-4).contains(Point(x,y)) else None) for x,y in((_jr.uniform(g.bounds[0],g.bounds[2]),_jr.uniform(g.bounds[1],g.bounds[3])) for _ in range(26))]
P.poi('leaf','鹿之草地',140,90,'鹿会点头。你也点头，它才肯吃你手里的饼。',2)
P.road('path','灯笼步道',[(200,180),(260,-10),(330,-130),(400,-240)]);_v=(410,-262);lot(P,'gravelc',*_v,60,44,-.3,1);P.b(*_v,22,14,-.3,'hip','#a34b3a',kind='temple',name='春杉小祠',hgt=3);P.b(*off(*_v,-.3,22,0),8,18,-.3,'hip','#a34b3a',kind='temple');P.pt('torii',330,-128,.5,1.4);row('toro',P.w([(262,-14),(330,-130),(398,-236)]),8,_jr,3.4,(.9,1.1),.2);row('toro',P.w([(262,-14),(330,-130),(398,-236)]),8,_jr,-3.4,(.9,1.1),.2);P.poi('temple','春杉小祠',*_v,'路两边的石灯笼有三千盏，每一盏的样子都不同，一年只点两个晚上。',2)
stop_(P,'鹿鸣原站',-470,60,math.pi/2,104,-1,'hip','#a34b3a',2,'站长室门口的牌子写着：鹿优先。',26);P.st=(P.x-470,P.y+60,math.pi/2)
for r in roads[-12:]:
    if r['n'] in('三条街','饼屋弄','笔墨弄','站前路'): fr(r,ST['kyo'])
P.label('鹿坊',-240,250);P.hull=affinity.translate(blob([(-400,120),(-320,-160),(-100,-260),(300,-260),(440,-300),(360,120),(120,380),(-160,390),(-400,300)]),P.x,P.y)
# ================================================================== 千层湾: boathouses with their feet in the sea, and a hillside of small paddies above them
P=PJ('千层湾',23000,14560);_turn0(P,55);P.gate('N',-20,-330);P.gate('S',-140,360)
from shapely.ops import substring as _ss9
_co=min((g.exterior for g in LAND.geoms),key=lambda l:l.distance(Point(P.x,P.y)));_ip=LineString(LAND.buffer(-46).simplify(3).geoms[0].exterior.coords) if 0 else None
_a0,_a1=_co.project(Point(P.x+420,P.y-230)),_co.project(Point(P.x-20,P.y+360));_s0,_s1=min(_a0,_a1),max(_a0,_a1);FS=_ss9(_co,_s0,_s1) if _s1-_s0<_co.length/2 else LineString(list(_ss9(_co,_s1,_co.length).coords)+list(_ss9(_co,0,_s0).coords)[1:])
_n=int(FS.length/14);_fp=np.array([FS.interpolate(i/_n,normalized=True).coords[0] for i in range(_n+1)]);_fs=ndi.gaussian_filter1d(_fp,2.2,axis=0,mode='nearest');_FL=LineString(_fs)
def _in(l,d):
    o=[]
    for i in range(0,int(l.length),14):
        q=l.interpolate(i);u=l.interpolate(max(0,i-6));v=l.interpolate(min(l.length,i+6));t=math.atan2(v.y-u.y,v.x-u.x)
        for s in(1,-1):
            z=(q.x-math.sin(t)*d*s,q.y+math.cos(t)*d*s)
            if LAND.contains(Point(z)): o.append(z);break
    return ndi.gaussian_filter1d(np.array(o),2.4,axis=0,mode='nearest')
_rd=[tuple(v) for v in _in(_FL,34)];_rd=_rd if _rd[0][1]<_rd[-1][1] else _rd[::-1];rm=P.road('street','舟屋街',loc(P,_rd),k=2);FY=[]
_fr=rng_(8);s=6
while s<_FL.length-8:                 # the ground floor is a slip, the family lives above it
    w=_fr.uniform(7.5,10.5);q=_FL.interpolate(s+w/2);u=_FL.interpolate(s+w/2-4);v=_FL.interpolate(s+w/2+4);t=math.atan2(v.y-u.y,v.x-u.x);sg=1 if LAND.contains(Point(q.x-math.sin(t)*20,q.y+math.cos(t)*20)) else -1
    if _fr.random()<.86:
        d=_fr.uniform(15,19);x,y=off(q.x,q.y,t,0,sg*(d/2-7.5));b=bld([(x,y,w,d,t,'gable',_fr.choice(PALS['nami']))],'funaya',None,None,2);b['use']=_fr.choice(('舟屋，楼下停船，楼上住人','舟屋，窗户打开就能钓鱼','舟屋，现在租给来住几天的人','舟屋，晒着一排鱿鱼'));FY.append((x,y))
        if _fr.random()<.6: pt('rowboat',*off(q.x,q.y,t,_fr.uniform(-1,1),-sg*_fr.uniform(13,17)),t+1.57,1)
    s+=w+_fr.uniform(.8,3.4)
fr(rm,ST['nami'])
P.road('street',None,[(-20,-330),(loc(P,_rd)[len(_rd)//2][0]-46,-150),loc(P,_rd)[len(_rd)//2]]);P.road('lane','梯田路',[(-22,-318),(-110,-262),(-260,-190),(-380,-140),(-420,-20),(-330,70),(-200,110),(loc(P,_rd)[-4][0],loc(P,_rd)[-4][1])]);P.road('street',None,[loc(P,_rd)[-1],(-110,370),(-140,360)] if 0 else [loc(P,_rd)[-1],(-140,360)])
P.poi('boat','舟屋',FY[len(FY)//3][0]-P.x,FY[len(FY)//3][1]-P.y,'一楼是船的家，二楼是人的家。涨潮的晚上，两家人都听得见水声。',2);P.ferry=None
P.hull=affinity.translate(Polygon(smooth([(-60,-300),(120,-240),(380,-260),(120,40),(0,300),(-150,340),(-220,120),(-160,-60)],6,True)),P.x,P.y)
stop_(P,'千层湾站',-90,-170,-1.45,84,1,'gable','#5d6d78',1,'站台的一边是梯田，一边是海。',18);P.st=(P.x-90,P.y-170,-1.45);_r6=next(r_ for r_ in roads[::-1] if r_['c']=='street' and abs(r_['l'].coords[0][0]-P.x+20)<1);_q6=_r6['l'].interpolate(_r6['l'].project(Point(P.x-60,P.y-160)));P.road('lane',None,[(-64,-166),(_q6.x-P.x,_q6.y-P.y)])
_turn1(P)
JPN=('枫林城','星川','灯河港','白鹤城','雾泉乡','雪笠村','鹿鸣原','千层湾')
exec(open('/tmp/h/hub.py').read())

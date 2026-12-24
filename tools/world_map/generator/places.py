# Nine hand-planned places. Local metres around each centre: +x east, +y south.
from wl import *
FR=[]   # (road, style, seed, name) processed after the island roads exist
def fr(r,sty,**k): FR.append((r,sty,k))
def S(w,d,gap,setb,back,pal,roof='gable',**k): return dict(w=w,d=d,gap=gap,setb=setb,back=back,pal=pal,roof=roof,**k)
ST=dict(
 snow=S((10,15),(9,12),(4,11),(2,5),(5,11),'snow',L=.35,k='chalet',lot='snowlot',tk='pine',shed=.45),
 snowc=S((10,14),(10,13),(.6,3),(1,2),(4,8),'snow',L=.3,k='chalet',lot='snowlot',tk='pine',trees=(0,1)),
 cloud=S((9,13),(9,12),(3,8),(2,4),(4,9),'cloud',('dome','cone','hip','hip'),k='cloud',lot='terrace',tk='cloudtree',trees=(0,1),shed=0),
 machi=S((7,10),(13,18),(0,.3),(.8,1.4),(6,12),'sak',row=1,L=.55,k='machiya',lot='court',tk='sakura',trees=(0,1),shed=.15,skip=.04),
 sak=S((11,16),(9,12),(3,7),(3,6),(8,15),'sak','hip',L=.6,U=.25,k='machiya',lot='jgarden',tk='sakura',trees=(1,3),shed=.35),
 wood=S((9,14),(8,11),(6,16),(4,9),(8,16),'wood',L=.35,k='cabin',lot='garden',tk='round',trees=(1,3),shed=.6),
 woodc=S((10,15),(10,13),(1.5,5),(1.5,3),(5,10),'wood',L=.35,k='cabin',lot='yard',tk='round',trees=(0,1),shed=.4),
 sea=S((6.5,9.5),(9,12),(0,.4),(1,2),(4,8),'sea',row=1,L=.3,k='house',lot='court',tk='round',trees=(0,1),shed=.2),
 seao=S((9,13),(9,11),(2,7),(2,5),(6,11),'sea',L=.3,k='house',lot='garden',tk='round',shed=.35),
 old=S((8,14),(11,15),(0,0),(.2,.5),(0,0),'mix',('gable','gable','hip'),row=1,k='stone',skip=.02,h=3),
 oldo=S((11,16),(10,13),(1,6),(2,4),(6,12),'mix',('gable','hip'),L=.4,k='stone',lot='garden',tk='round',shed=.3,h=2),
 port=S((14,24),(12,18),(2,6),(1.5,3),(0,0),'mix',('gable','hip'),k='stone',h=2),
 des=S((9,14),(9,14),(0,2.5),(.6,2),(5,10),'des','flat',L=.6,U=.4,k='adobe',lot='court_d',tk='palm',trees=(0,1),shed=0),
 isl=S((8,11),(7,10),(6,14),(3,7),(6,12),'isl',('hip','thatch','thatch'),L=.15,k='hut',lot='sandlot',tk='palm',trees=(1,3),shed=.3),
 ham=S((10,15),(8,11),(5,16),(3,8),(9,18),'red',L=.45,k='house',lot='garden',tk='round',trees=(1,3),shed=.55),
 hamc=S((10,14),(9,12),(1.5,6),(2,4),(6,12),'red',L=.4,k='house',lot='garden',tk='round',shed=.4),
 ind=S((26,44),(18,28),(6,16),(4,7),(0,0),'ind',k='ware'))
PL={}
R_=rng_(77)
# ------------------------------------------------------------------ 雪山村庄
P=PL['雪山村庄']=Place('雪山村庄',1240,335);c='#b7664e'
P.gate('S',300,640);P.gate('N',300,-300)
main=P.road('main','炉火街',[(300,640),(312,480),(286,350),(300,220),(277,90),(284,-32),(312,-140),(300,-300)])
a=P.road('street','站前坡',[(294,262),(262,268),(238,282)])
co=P.road('lane','热可可巷',[(277,90),(222,78),(196,10),(206,-60),(240,-84),(292,-70)])
xy=P.road('street','雪檐巷',[(300,220),(362,214),(408,140),(400,30),(372,-60),(306,-120)])
yl=P.road('lane','羊栏路',[(286,350),(350,372),(404,300),(396,240),(362,214)])
cc=P.road('street','缆车坡',[(312,-140),(370,-150),(420,-190)])
sd_=P.road('lane','松灯巷',[(300,-280),(236,-262),(204,-200),(212,-120),(240,-84)])
xm=P.road('lane','铜勺巷',[(277,90),(340,80),(403,70)])
P.road('steps','观谷石阶',[(196,10),(160,0),(128,14)],False);P.area('deck',rect(118,16,22,14,.2))
pz=P.area('plaza',[(262,-58),(268,-66),(316,-60),(318,-8),(300,-4),(262,-10)],n='铜栗广场');RES.append(pz['g'])
P.b(334,-34,22,17,1.57,'gable','#a9553f',kind='chalet',name='炉边旅馆',hgt=3);P.b(334,-15,12,10,0,'gable','#a9553f',kind='chalet')
P.poi('bed','炉边旅馆',334,-32,'村里最大的壁炉在这里，末班车之后还亮着灯。',2)
P.b(247,-34,15,12,1.57,'gable','#7a5b42',kind='chalet',name='热可可铺');P.poi('cup','热可可铺',247,-34,'铜锅煮的热可可。')
P.pt('fountain',303,-30,0,.9);P.pt('fire',276,-22);P.pt('fire',304,-46)
for x,y in [(270,-18),(270,-50),(309,-14),(310,-54)]: P.pt('lamp',x,y)
for x,y in [(282,-20),(272,-28),(300,-52),(309,-40)]: P.pt('bench',x,y,.6)
P.b(256,-300,12,24,.1,'gable','#8f9aa0',kind='chapel',name='铃铛小教堂');P.b(255,-316,8,8,.1,'cone','#7f8d98',kind='tower',hgt=3);P.poi('bell','铃铛小教堂',256,-304,'下大雪的晚上会敲铃，给晚归的人指路。')
station(P,'铜栗车站',212,300,math.pi/2,120,-1,'gable','#b7664e',1,'末班车没有人下车。')
P.st=(P.x+212,P.y+300,math.pi/2)
P.area('yard',rect(446,-206,44,30,.35));P.b(446,-206,24,15,.35,'gable','#8f6f5a',kind='chalet',name='铜栗缆车站',hgt=2);RES.append(affinity.translate(rect(446,-206,46,32,.35),P.x,P.y));P.poi('cable','铜栗缆车站',446,-206,'往观星台和云端城市。',2);P.cable=(P.x+456,P.y+-210)
P.area('ice',blob([(330,120),(352,108),(378,116),(384,140),(366,158),(338,152)]),n='镜面冰场');RES.append(affinity.translate(ell(357,133,33,28),P.x,P.y));P.poi('skate','镜面冰场',357,133);P.b(326,150,8,6,1.3,'gable','#5f93ab',kind='chalet')['use']='租冰鞋，也卖热栗子';[P.pt('bench',x,y,r) for x,y,r in((324,134,1.6),(352,164,0),(390,128,1.5))];[P.pt('lamp',x,y) for x,y in((328,112),(386,112),(388,150),(340,162))];P.pt('fire',394,142,0,.7)
P.area('piste',blob([(380,-250),(404,-240),(436,-262),(478,-330),(540,-398),(592,-478),(604,-556),(582,-582),(556,-566),(540,-500),(498,-436),(446,-372),(406,-300)],5));P.line('lift',[(432,-252),(596,-548)],n='tow');[P.pt('sled',x,y,2.1+i*.1) for i,(x,y) in enumerate(((548,-440),(470,-350),(520,-404),(420,-276)))];P.b(396,-228,10,7,.5,'gable','#b7664e',kind='chalet')['use']='借雪橇的小屋';P.poi('ski','雪橇坡',470,-370)
P.road('trail','山脊步道',[(300,-300),(330,-360),(420,-430),(520,-500),(580,-570)])
P.b(372,330,20,12,.4,'gable','#8b6a4b',kind='barn',name='羊栏');P.area('pasture',[(368,280),(392,262),(388,300),(372,318),(352,312)]);P.poi('sheep','羊栏',372,330)
for i in range(7): P.pt('sheep',R_.uniform(366,382),R_.uniform(285,305),R_.uniform(0,6))
P.b(420,330,26,13,1.2,'gable','#7a5b42',kind='barn',name='柴火场');P.area('yard',rect(425,350,40,22,1.2));[P.pt('logs',418+i*5,352+i*3,1.2) for i in range(4)]
P.b(180,-10,12,9,1.4,'gable','#c0704f',kind='chalet',name='栗子面包炉');P.poi('bread','栗子面包炉',180,-10)
row('lamp',main['l'],34,R_,4.6,(1,1),.1);row('pine',P.w([(262,-90),(262,-66)]),7,R_)
for r,s_ in((main,'snowc'),(a,'snowc'),(co,'snowc'),(xy,'snow'),(yl,'snow'),(cc,'snowc'),(sd_,'snow'),(xm,'snow')): fr(r,ST[s_])
P.label('上坡',365,20);P.label('松灯一带',225,-190);P.hull=affinity.translate(blob([(180,640),(170,300),(160,0),(180,-280),(300,-330),(470,-250),(450,0),(440,380),(360,640)]),P.x,P.y)
# ------------------------------------------------------------------ 云端城市
P=PL['云端城市']=Place('云端城市',1575,345,60,20);C=(0,0)
P.gate('S',-40,470)
bell=P.road('main','风铃大道',[(-40,470),(-10,380),(-30,250),(-6,130),(0,48)])
rg=[]
for i,(rr,n) in enumerate([(125,'下环'),(215,'中环'),(305,'上环')]):
    p=[off(0,0,0,rr*(1+.05*math.sin(3*t+i))*math.cos(t),rr*.95*(1+.04*math.cos(2*t+i))*math.sin(t)) for t in np.linspace(0,2*math.pi,33)];p[-1]=p[0]
    rg.append(P.road('street' if i<2 else 'lane',n,p,k=3))
sp=[]
for i,t in enumerate([-2.62,-1.75,-.75,.12,1.0,2.35]):
    e=335 if i!=0 else 300;sp.append(P.road('steps' if i%2 else 'lane',['望云阶','北风阶','星图阶','日出阶','纸鸢阶','流云阶'][i],[(44*math.cos(t),42*math.sin(t)),(170*math.cos(t+.05),165*math.sin(t+.05)),(e*math.cos(t),.95*e*math.sin(t))]))
pz=P.area('plaza',ell(0,0,46,44),n='云心广场');P.area('water',ell(0,0,15,15));RES.append(pz['g'])
P.b(0,0,13,13,0,'cone','#6d7fb8',kind='tower',name='风铃塔',hgt=8);P.poi('bell','风铃塔',0,0,'塔上挂着一千只风铃，没有风的时候也有一只会响。',2)
for t in np.arange(0,6.28,.785): P.pt('lamp',34*math.cos(t),34*math.sin(t));P.pt('chime',40*math.cos(t+.4),38*math.sin(t+.4))
sky=P.road('path','天边栈道',[(-262,-140),(-330,-120),(-400,-90),(-470,-70),(-520,-60)],w=5,deck=1)
P.area('deck',ell(-548,-58,34,28),n='世界边缘');P.poi('star','世界边缘',-548,-58,'从这里看得见世界的边缘。',2);[P.pt('bench',-548+20*math.cos(t),-58+16*math.sin(t),t+1.57) for t in(2.2,3.1,4)]
P.area('deck',ell(-440,60,24,18));P.road('path',None,[(-300,60),(-360,80),(-424,64)],w=4,deck=1);P.b(-440,60,10,10,0,'dome','#e4dff2',kind='cloud',name='云上茶亭');P.poi('cup','云上茶亭',-440,60)
P.b(-268,-196,26,16,.7,'gable','#8fa3cf',kind='cloud',name='云端缆车站',hgt=2);P.poi('cable','云端缆车站',-268,-196,'往观星台和铜栗村。',2);P.cable=(P.x-278,P.y-202);P.road('street','缆车坪',[(-262,-140),(-250,-172)],False);RES.append(affinity.translate(rect(-268,-196,38,28,.7),P.x,P.y))
for x,y,n,i in [(258,-60,'星象学院','school'),(150,-250,'悬空花园','leaf'),(-150,245,'纸鸢坪','kite'),(255,130,'倒流泉','drop')]: P.poi(i,n,x,y,'',2 if i=='school' else 1)
P.b(258,-60,24,24,0,'dome','#7f93cc',kind='cloud',name='星象学院',hgt=4);P.b(258,-33,11,11,0,'cone','#a9b8dc',kind='tower',hgt=5);P.b(258,-87,11,11,0,'cone','#a9b8dc',kind='tower',hgt=5);RES.append(affinity.translate(ell(258,-60,24,42),P.x,P.y))
P.area('garden',ell(150,-250,30,22));P.area('water',ell(150,-250,9,7));RES.append(affinity.translate(ell(150,-250,31,23),P.x,P.y))
P.area('park',ell(-150,245,38,26));RES.append(affinity.translate(ell(-150,245,39,27),P.x,P.y));[P.pt('kite',-150+a,245+b,a) for a,b in((-14,-6),(8,4),(16,-10))]
P.area('water',ell(255,130,15,11));RES.append(affinity.translate(ell(255,130,17,13),P.x,P.y))
for t in np.arange(.3,6.2,.55): P.pt('cloudtree',46*math.cos(t)*1.35,60*math.sin(t),0,.8)
for i in range(6):
    t=[-2.2,-1.3,-.3,.55,1.7,2.8][i];x,y=172*math.cos(t),164*math.sin(t);P.b(x,y,15,15,0,'cone' if i%2 else 'dome',PALS['cloud'][i%6],kind='tower',hgt=6)
    t2=t+.22;x2,y2=262*math.cos(t2),250*math.sin(t2);P.b(x2,y2,12,12,0,'cone','#8fa3cf',kind='tower',hgt=6);P.line('bridge',[(x,y),(x2,y2)])
for r in rg+sp+[bell]: fr(r,ST['cloud'])
R3=rng_(5)
for _ in range(26):
    x,y=R3.uniform(-900,-560),R3.uniform(-420,420);area('cloud',affinity.translate(unary_union([ell(R3.uniform(-60,60),R3.uniform(-16,16),R3.uniform(26,60),R3.uniform(16,30)) for _ in range(5)]),P.x+x,P.y+y))
P.hull=affinity.translate(ell(0,0,345,335),P.x,P.y);P.label('上环',0,-300);P.label('下环',0,-100)
# ------------------------------------------------------------------ 樱花小镇
P=PL['樱花小镇']=Place('樱花小镇',(11560+SX)/9,(12190+SY)/9)
P.gate('S',-440,680);P.gate('W',-700,90);P.gate('N',290,-215)
av=P.road('main','花见大道',[(-220,486),(-222,330),(-218,150),(-224,20),(-222,-66)])
xi=P.road('main','西大路',[(-440,680),(-436,480),(-442,300),(-438,150),(-442,20)])
riv=P.road('street','河畔小路',[(-700,90),(-600,30),(-442,20),(-330,-14),(-224,20),(-100,38),(20,52)])
ew=[P.road('street' if i in(0,2) else 'lane',n,[(-442,y),(-330,y+3),(-220,y),(-100,y-2),(30 if y<300 else -20,y+4)]) for i,(y,n) in enumerate([(105,'茶屋街'),(180,'和果子巷'),(262,'庭院街'),(345,'纸伞巷'),(425,'站前横街')])]
ns=[P.road('lane',n,[(x,40 if x>-300 else 0),(x+3,180),(x-2,300),(x,425)]) for x,n in [(-330,'抹茶巷'),(-100,'灯笼巷'),(20,'东桥巷')]]
wn=P.road('lane','西竹巷',[(-442,180),(-560,190),(-640,260),(-560,340),(-442,345)]);wn2=P.road('lane',None,[(-560,190),(-556,265),(-560,340)])
nb=P.road('street','庭院路',[(-222,-66),(-170,-118),(-60,-122),(60,-132),(170,-168),(290,-215)])
P.road('street','渡船坡',[(-10,-124),(-16,-230),(-20,-335)])
_yc=min(y for y in range(-900,-300,4) if LAND.contains(Point(P.x-20,P.y+y)));P.road('street',None,[(-20,-335),(-20,_yc+14)],False);P.area('pier',rect(-20,_yc-16,6,64,0));P.area('pier',rect(-20,_yc-46,34,8,0));P.pt('boat',4,_yc-40,1.57,1.5);P.poi('ferry','樱花码头',-20,_yc-8,'不想坐火车的人，可以从旧城港坐船过来。',2);P.ferry=(P.x-20,P.y+_yc-54)
tm=P.road('steps','花瓣石阶',[(-150,-120),(-156,-170),(-150,-218)],False)
station(P,'樱花车站',-150,520,0,130,-1,'hip','#5f6b75',2,'眠风环线和海岸支线在这里换车。');P.st=(P.x-150,P.y+520,0)
station(P,'茶山站',-1090,-70,math.pi/2,80,-1,'hip','#5f6b75',1,'站台外面就是茶田。',18)
P.area('court',rect(-150,-262,96,70,0),n='落花寺');RES.append(affinity.translate(rect(-150,-262,100,76,0),P.x,P.y))
P.b(-150,-276,34,20,0,'hip','#5f6b75',kind='temple',name='落花寺',hgt=2);P.b(-116,-262,10,22,0,'hip','#6f7d86',kind='temple');P.b(-184,-262,10,22,0,'hip','#6f7d86',kind='temple');P.b(-150,-232,14,6,0,'gable','#8a5f63',kind='temple');P.b(-184,-288,9,9,0,'cone','#7b5a5a',kind='tower',hgt=5);P.poi('temple','落花寺',-150,-270,'庭院里的花瓣，总是比花早一天落下。',2)
for x,y in[(-130,-245),(-170,-248),(-128,-290),(-168,-296)]: P.pt('sakura',x,y,0,1.1)
g=P.area('park',[(-90,195),(8,195),(8,250),(-90,248)],n='花见庭');P.area('water',blob([(-70,215),(-46,206),(-24,214),(-20,230),(-44,238),(-66,232)]));RES.append(g['g']);P.poi('tree','花见庭',-45,222,'',2);P.b(-10,222,9,9,0,'hip','#8a5f63',kind='temple');P.line('fence',[(-90,195),(8,195),(8,250),(-90,248),(-90,195)])
for i in range(13): P.pt('sakura',R_.choice((R_.uniform(-86,-74),R_.uniform(-16,4))),R_.uniform(199,246),0,1)
for x,y,w,d,a,n,ic in [(-250,86,16,14,0,'抹茶铺','cup'),(-192,163,17,14,0,'花瓣点心铺','cake'),(-300,325,15,13,0,'纸伞铺','umbrella'),(-128,406,18,13,0,'便当铺','bowl')]: P.b(x,y,w,d,a,'hip','#8a5f63',kind='machiya',name=n);P.poi(ic,n,x,y)
RES.append(P.area('plaza',[(-262,440),(-178,440),(-170,486),(-262,486)],n='站前广场')['g']);P.pt('fountain',-240,462);[P.pt('sakura',x,447,0,.9) for x in(-256,-186)]
for i in range(7): P.area('tea',P_:=Polygon([(60+i*3,-190-i*15),(150,-215-i*13),(220,-262-i*10),(222,-270-i*10),(150,-224-i*13),(60+i*3,-199-i*15)]))
P.poi('leaf','茶坡梯田',150,-262)
for l,o_ in((riv['l'],4.6),(riv['l'],-4.6),(av['l'],5.2),(av['l'],-5.2),(nb['l'],4.4)): row('sakura',l,13,R_,o_,(.9,1.25),1)
row('lantern',ew[0]['l'],15,R_,3.4,(1,1),.1);row('lantern',ns[1]['l'],15,R_,-2.4,(1,1),.1);row('lamp',av['l'],30,R_,3.9,(1,1),.1)
for r in ew: fr(r,ST['machi'])
for r in(av,xi): fr(r,ST['machi'])
for r in ns+[riv]: fr(r,ST['machi'])
for r in(wn,wn2,nb): fr(r,ST['sak'])
P.area('urban',Polygon([(-470,0),(-330,-30),(-220,0),(50,36),(50,440),(-470,460)]));P.label('茶屋一带',-160,140);P.label('西竹里',-560,265);P.label('北岸',-20,-150);P.hull=affinity.translate(blob([(-460,560),(-660,270),(-640,0),(-300,-60),(-260,-320),(0,-320),(300,-260),(280,-150),(40,0),(60,480),(-60,580)]),P.x,P.y)
# ------------------------------------------------------------------ 森林小镇
P=PL['森林小镇']=Place('森林小镇',390,850)
P.gate('E',420,-30);P.gate('S',20,640);P.gate('N',-500,-330)
mn=P.road('main','年轮大街',[(420,-30),(330,-14),(230,4),(120,30),(0,24),(-60,20)])
sm=P.road('main','南木路',[(-60,20),(-70,140),(-30,300),(0,460),(20,640)]);nw=P.road('main','老林路',[(-60,20),(-160,-60),(-260,-170),(-390,-250),(-500,-330)])
sw=P.road('street','锯木街',[(-260,-340),(-190,-280),(-70,-190),(50,-100),(120,30),(190,150),(230,280)])
hn=P.road('street','蜂蜜街',[(-60,20),(-190,40),(-330,20),(-430,60)]);cp=P.road('street','木匠街',[(-160,-60),(-90,-100),(50,-100)])
r1=P.road('lane','刨花巷',[(-190,40),(-200,130),(-160,220),(-46,240)]);r2=P.road('lane','榫头巷',[(-70,140),(40,130),(150,110)]);r3=P.road('lane','松果巷',[(-330,20),(-340,-80),(-260,-170)]);r4=P.road('lane','苔石巷',[(-30,300),(80,290),(170,230),(200,170)]);r5=P.road('lane','蜂房巷',[(-330,20),(-360,130),(-300,230),(-160,220)]);r6=P.road('lane','炭窑巷',[(-190,-280),(-240,-230),(-260,-170)])
pz=P.area('plaza',ell(-60,20,36,32),n='年轮广场');RES.append(pz['g']);P.pt('stump',-60,20,0,1.6);[P.pt('bench',-60+20*math.cos(t),20+17*math.sin(t),t+1.57) for t in np.arange(.4,6.2,1.05)]
P.poi('ring','年轮广场',-60,20,'广场中间是老树桩，数来数去都少一圈年轮。',2)
P.area('yard',blob([(118,-120),(160,-86),(190,-20),(176,-4),(140,-14),(96,-84)]),n='伐木场');RES.append(P_:=affinity.translate(blob([(118,-124),(164,-88),(192,-20),(176,-2),(138,-12),(92,-84)]),P.x,P.y))
for i in range(9): P.pt('logs',124+i%3*13+i//3*9,-96+i//3*25+i%3*5,.8,1.2)
P.b(160,-52,28,14,1.05,'gable','#7a5b42',kind='barn',name='水力锯木厂',hgt=2);P.poi('saw','水力锯木厂',160,-52,'',2);P.b(218,-92,8,3,.9,'flat','#6b4f35',kind='wheel');P.pt('crane',140,-70)
for x,y,w,d,a,n,ic,l in [(-38,-26,20,14,0,'榉木木匠行','hammer',2),(-122,54,15,13,.1,'蜂蜜卷铺','bread',2),(4,56,24,15,0,'木家具展馆','chair',1),(-244,-124,16,12,.8,'林务所','leaf',1)]: P.b(x,y,w,d,a,'gable','#a57c55',kind='cabin',name=n,hgt=2);P.poi(ic,n,x,y,'',l)
g=P.area('meadow',blob([(-460,110),(-400,90),(-390,150),(-430,200),(-480,170)]),n='蜂房园');RES.append(g['g']);[P.pt('hive',-450+i%4*13,128+i//4*17) for i in range(12)];P.poi('bee','蜂房园',-436,142)
P.area('yard',ell(-405,-130,24,18));[P.b(-415+i*20,-132,9,9,0,'dome','#8f8a7b',kind='kiln') for i in range(2)];P.poi('fire','炭窑',-405,-132);RES.append(affinity.translate(ell(-405,-130,26,20),P.x,P.y))
for r in(mn,sm,nw,sw,hn,cp): fr(r,ST['woodc'])
for r in(r1,r2,r3,r4,r5,r6): fr(r,ST['wood'])
P.label('河口工坊',120,-60) if 0 else P.label('蜂房一带',-300,110);P.label('锯木河岸',10,-150);P.hull=affinity.translate(blob([(-350,-330),(-180,-330),(100,-130),(250,10),(260,290),(20,420),(-300,280),(-470,160),(-420,-60)]),P.x,P.y)
hub2(P,'森林车站',478,196,math.pi/2,120,1,'横贯线和南环线都从这里出发。站台的柱子是整根的树干，下雨天有木头的味道。','wood',2);P.st=(P.x+478,P.y+196,math.pi/2);P.road('street','站前路',[(446,196),(420,150),(404,60),(420,-30)])
# ------------------------------------------------------------------ 海边小镇
P=PL['海边小镇']=Place('海边小镇',730,1235)
P.gate('N',-250,-420);P.gate('W',-650,-190);P.gate('E',400,215)
qy=P.road('main','码头路',[(-500,8),(-400,50),(-305,116),(-232,172),(-194,244),(-112,318),(0,294),(86,362),(170,478),(286,566),(330,660)])
bk=P.road('street','贝壳街',[(-560,-110),(-420,-60),(-262,44),(-150,170),(-20,216),(104,280),(216,392),(330,520)])
up=P.road('main','灯光街',[(-650,-190),(-500,-180),(-360,-140),(-240,-60),(-110,60),(20,110),(150,190),(262,262),(400,215)])
no=P.road('main','北坡路',[(-250,-420),(-300,-320),(-330,-230),(-360,-140)])
xs=[P.road(c_,n,p) for c_,n,p in [('street','潮汐巷',[(-360,-140),(-410,-60),(-400,50)]),('lane','渔网巷',[(-240,-60),(-262,44),(-305,116)]),('steps','海星石阶',[(-110,60),(-150,170),(-194,244)]),('street','鱼市坡',[(20,110),(-20,216),(-60,310)]),('lane','盐罐巷',[(85,150),(104,280),(86,362)]),('steps','灯塔石阶',[(150,190),(160,330),(170,478)]),('lane','帆布巷',[(262,262),(270,400),(250,540)]),('lane','船木巷',[(-500,-180),(-490,-84),(-500,8)]),('lane',None,[(-175,0),(-196,90),(-232,172)]),('lane',None,[(-50,85),(-85,195),(-112,318)])]]
hub2(P,'海边车站',-420,-262,1.45,110,1,'山海线的尽头。南环线的车也在这里停，车头换到另一边再开走，刚好够买一杯冰。','sea',2);P.st=(P.x-420,P.y-262,1.45);P.road('street','站前路',[(-446,-262),(-466,-220),(-452,-172)])
def pier(p,w=5): P.area('pier',LineString(p).buffer(w/2,cap_style=2))
for p,w in [([(-60,312),(-70,440)],7),([(-70,436),(-10,446)],6),([(-150,316),(-190,390)],5),([(130,432),(60,480)],6),([(214,512),(160,570)],5)]: pier(p,w)
P.area('mole',LineString([(280,600),(190,640),(90,610),(30,560)]).buffer(6));P.b(30,560,8,8,0,'cone','#c96f4f',kind='tower',name='防波堤灯',hgt=4)
for x,y,r in [(-84,360,1.6),(-54,372,1.5),(-86,402,1.6),(-56,415,1.6),(-40,456,0),(-15,435,0),(-176,335,.9),(-192,360,.9),(108,466,.6),(78,452,.6),(170,540,.7),(200,545,.7),(-10,500,.3),(110,560,2)]: P.pt('boat',x,y,r,R_.uniform(.8,1.3))
P.b(-84,287,32,14,.2,'gable','#5f93ab',kind='market',name='鱼市场',hgt=1);P.poi('fish','鱼市场',-84,287,'早上六点开，海鲜当天卖完。',2)
P.b(24,277,18,13,.6,'gable','#c96f4f',kind='house',name='海鲜食堂',hgt=2);P.poi('bowl','海鲜食堂',24,277);P.b(-316,96,12,10,.75,'gable','#e7e2d3',name='贝壳铺');P.poi('shell','贝壳铺',-316,96,'每一枚贝壳都写着捡到的日期。',2);P.b(-452,20,14,10,.3,'hip','#87b3bf',name='潮汐表小屋');P.poi('tide','潮汐表小屋',-452,20,'门口的黑板每天写着涨潮和退潮的时间。')
for i in range(7): P.area('step',rect(-250+i*-2.6+0,236+i*7.5,26-i*1.6,5.6,.5),i=i)
P.poi('star','退潮台阶',-262,262,'只有退潮的时候，才看得见往下走的台阶。',2)
P.b(-306,566,9,9,0,'cone','#c96f4f',kind='tower',name='小潮灯塔',hgt=6);P.b(-294,580,9,7,.4,'gable','#e7e2d3');P.poi('light','小潮灯塔',-306,566)
[P.pt('umbrella',-196+i*15,284+i*11,.6) for i in range(5)]
pz=P.area('plaza',[(-10,308),(26,318),(50,350),(20,340),(-30,322)],n='晒网场');RES.append(pz['g'].buffer(.5));P.poi('fish','晒网场',12,329,'渔网洗好以后都铺在这里晒，走路要绕着边走。',1);
row('lamp',qy['l'],26,R_,-4.4,(1,1),.1)
for r in(bk,up): fr(r,ST['sea'])
fr(qy,ST['sea'],sides=(-1,));[P.pt('crate',x,y) for x,y in((-52,306),(-44,308),(-58,300),(-160,300),(110,412))];[P.pt('rack',x,y,a) for x,y,a in((-250,205,.9),(-236,222,.9),(150,470,.8))]
for r in xs: fr(r,ST['sea'])
fr(no,ST['seao'])
P.label('旧渔村',-440,-20);P.label('鱼市一带',-20,160);P.label('灯光坡',170,250);P.hull=affinity.translate(blob([(-600,-200),(-330,-240),(-60,20),(300,200),(360,620),(260,560),(0,290),(-120,320),(-420,40),(-570,20)]),P.x,P.y)
# ------------------------------------------------------------------ 欧洲旧城区
P=PL['欧洲旧城区']=Place('欧洲旧城区',1175,1130);cx,cy=-450,40
P.gate('N',-620,-400);P.gate('W',-960,80);P.gate('E',640,-260)
wall=Polygon(smooth([off(cx,cy,0,(318+R_.uniform(-14,14))*math.cos(t),(292+R_.uniform(-12,12))*math.sin(t)) for t in np.arange(0,6.28,.449)][:14],4,True)).buffer(0)
sq_=Polygon([(cx-52,cy-34),(cx+8,cy-44),(cx+54,cy-24),(cx+48,cy+30),(cx-8,cy+42),(cx-50,cy+28)])
pz=P.area('plaza',sq_,n='大钟广场');RES.append(pz['g'])
SPK=[(-math.pi+.12,'西门大街','main'),(-2.35,'学者街','lane'),(-1.9,'北门大街','main'),(-1.05,'钟匠街','lane'),(-.35,'铜壶街','street'),(.05,'东门大街','main'),(.8,'石砖街','lane'),(1.55,'修道院街','street'),(2.35,'酒桶街','lane')]
S_=[]
for t,n,cl in SPK:
    q=[(cx+44*math.cos(t),cy+36*math.sin(t)),(cx+170*math.cos(t+.07),cy+155*math.sin(t+.07)),(cx+340*math.cos(t),cy+312*math.sin(t))];l=LineString(smooth(q,8))
    if cl!='main': l=l.intersection(wall.buffer(-9))
    S_.append(P.road(cl,n,list(l.coords),False))
G_=[]
for i,(r0,n) in enumerate([(98,'内环街'),(172,'中环街'),(246,'外环街')]):
    p=[(cx+r0*(1+.05*math.sin(2*t+i))*math.cos(t),cy+r0*.92*(1+.05*math.cos(3*t+i))*math.sin(t)) for t in np.linspace(0,6.2832,41)];p[-1]=p[0];G_.append(P.road('street' if i==1 else 'lane',n,p,k=2))
wl_=P.road('lane','城墙根',list(wall.buffer(-9).exterior.coords),False,w=3)
gts=[p for t,_,cl in SPK if cl=='main' for p in [(cx+318*math.cos(t),cy+292*math.sin(t))]]
WLg=wall.exterior
for r in roads[-14:]:
    if r['c']=='main': WLg=WLg.difference(affinity.translate(r['l'],-P.x,-P.y).buffer(7))
for u in getattr(WLg,'geoms',[WLg]):
    lines.append(dict(k='wall',l=affinity.translate(u,P.x,P.y)));RES.append(affinity.translate(u.buffer(4),P.x,P.y))
    for e in(u.coords[0],u.coords[-1]): P.b(*e,9,9,0,'cone','#7f8d98',kind='tower',hgt=4)
for d in np.arange(30,wall.exterior.length,95):
    q=wall.exterior.interpolate(d)
    if all(math.dist((q.x,q.y),g)>28 for g in gts): P.b(q.x,q.y,10,10,0,'cone','#7f8d98',kind='tower',hgt=4)
P.area('urban',wall);P.area('urban',blob([(190,-120),(330,-110),(450,-10),(480,160),(480,390),(400,520),(340,300),(250,60)]));P.b(cx-2,cy-8,15,15,.1,'cone','#4f6f78',kind='tower',name='大钟楼',hgt=9);P.poi('clock','大钟楼',cx-2,cy-8,'大钟有时候会敲第十三下。',2)
P.pt('fountain',cx+28,cy+8,0,1.4);[P.pt('stall',cx-34+i*13,cy+20-i*2,.05*i) for i in range(5)]
cath=P.area('court',rect(cx-6,cy-126,42,50,.05));RES.append(cath['g'])
P.b(cx-6,cy-127,17,42,.05,'gable','#7f8d98',kind='chapel',name='旧城大教堂',hgt=4);P.b(cx-5,cy-130,36,12,.05,'gable','#7f8d98',kind='chapel',hgt=4);P.b(cx-13,cy-107,8,8,.05,'cone','#5f7480',kind='tower',hgt=6);P.b(cx+2,cy-106,8,8,.05,'cone','#5f7480',kind='tower',hgt=6);P.poi('church','旧城大教堂',cx-6,cy-138,'',2)
P.poi('cup','铜壶咖啡馆',cx+76,cy-22,'只用铜壶煮咖啡，不卖拿铁。',2);P.poi('clock','钟匠作坊',cx+74,cy-112);P.poi('book','旧城图书馆',cx-120,cy-60);P.poi('home','修道院',cx+56,cy+200)
g=P.area('garden',rect(cx+56,cy+206,60,38,.02),n='修道院花园');RES.append(g['g']);P.b(cx+56,cy+190,60,9,.02,'gable','#a86a55',kind='chapel');P.b(cx+30,cy+208,9,38,.02,'gable','#a86a55',kind='chapel');P.pt('fountain',cx+62,cy+210)
# slope, bridge, lower town
ea=P.road('main','下坡道',[(cx+340*math.cos(.05),cy+312*math.sin(.05)),(-70,20),(-40,-60),(-60,-150),(-32,-188),(-14,-125),(16,-66),(44,-42)]);P.road('main','大石桥',[(44,-42),(176,-54)],False);P.road('main','大石桥',[(176,-54),(210,-50)],False)
P.road('steps','一百零八级',[(-78,28),(-40,60),(10,84),(56,96)],False);P.road('street','西岸路',[(44,-42),(56,96),(110,240),(180,420),(200,560),(190,700)])
E1=P.road('main','港口大街',[(210,-50),(330,-120),(480,-220),(640,-260)]);E2=P.road('street','水手街',[(120,-260),(190,-140),(210,-50),(262,90),(330,250),(372,400),(380,520)])
E3=P.road('main','船坞路',[(330,-120),(420,-20),(456,110),(476,260),(470,400),(420,520),(380,520)]);E4=[P.road('lane',n,p) for n,p in[('铁锚巷',[(236,10),(330,-10),(430,0)]),('绳索巷',[(262,90),(350,86),(452,96)]),('木桶巷',[(296,170),(380,168),(464,170)]),('灯油巷',[(330,250),(400,252),(476,260)]),('海雾巷',[(356,330),(410,332),(474,336)])]];E5=P.road('lane','桅杆巷',[(330,-10),(350,86),(380,168),(400,252),(410,332),(420,430)])
E3b=[P.road('street',n,p) for n,p in(('渡轮坡',[(466,172),(534,176)]),('卸鱼坡',[(474,336),(532,338)]))];P.ferry=(P.x+790,P.y+345)
hub2(P,'旧城车站',-700,-330,-.35,140,1,'三条线在这里交会：旧城线、南环线、半岛线。玻璃拱顶比城墙年轻，比车站里所有人都老。','old',3);P.st=(P.x-700,P.y-330,-.35);P.road('main','车站大街',[(-620,-400),(-600,-330),(-590,-280),(cx+340*math.cos(-1.9),cy+312*math.sin(-1.9))]);P.road('street',None,[(-691,-297),(-650,-302),(-598,-322)])
W1=P.road('main','西郊路',[(cx+340*math.cos(-math.pi+.12),cy+312*math.sin(-math.pi+.12)),(-860,20),(-960,80)]);W2=P.road('street','葡萄园路',[(-860,20),(-850,160),(-790,280),(-690,360),(-560,400),(-420,410)]);W3=P.road('street',None,[(-860,20),(-820,-120),(-760,-240),(-650,-302)]);W4=P.road('lane',None,[(-790,280),(-880,320),(-960,400)]);W5=P.road('lane',None,[(-690,360),(-700,460),(-640,540)])
P.poi('grape','葡萄园',-470,490)
for r in S_: fr(r,ST['old'])
for r in G_+[wl_]: fr(r,ST['old'])
fr(ea,ST['oldo'])
for r in(E1,E2,E3): fr(r,ST['old'] if r is not E3 else ST['port'])
for r in E4+[E5]: fr(r,ST['old'])
for r in(W1,W2,W3,W4,W5): fr(r,ST['oldo'])
row('round',W1['l'],16,R_,5.5,(.8,1),.5);row('lamp',ea['l'],28,R_,4.6,(1,1),.1);row('lamp',E1['l'],28,R_,4.6,(1,1),.1)
P.label('上城',cx-120,cy+80);P.label('下城港区',385,40);P.label('西郊',-840,130);P.hull=affinity.translate(unary_union([wall.buffer(30),blob([(180,-250),(640,-280),(510,100),(500,420),(380,560),(270,120)]),blob([(-880,-60),(-650,-320),(-600,380),(-900,330)])]),P.x,P.y);P.wall=wall
# ------------------------------------------------------------------ 沙漠绿洲
P=PL['沙漠绿洲']=Place('沙漠绿洲',1572,840)
P.gate('W',-640,190);P.gate('N',20,-560);P.gate('S',-170,600)
ld=affinity.translate(LAKES.intersection(box(P.x-400,P.y-500,P.x+300,P.y+100)),-P.x,-P.y);ld=max(getattr(ld,'geoms',[ld]),key=lambda g:g.area);_ring=ld.convex_hull.buffer(-20).buffer(46).simplify(2);_ne=lambda x,y:(lambda q:(q.x,q.y))(_ring.exterior.interpolate(_ring.exterior.project(Point(x,y))))
rr=P.road('street','环湖路',list(_ring.exterior.coords),k=4)
sp=P.road('main','香料大街',[(-640,190),(-460,150),(-330,120),(-190,96),(-80,84),(40,96),(120,60)]);sg=P.road('main','驼队路',[(-90,84),(-110,200),(-150,330),(-150,450),(-170,600)]);ng=P.road('main','北门路',[_ne(70,-380),(100,-430),(60,-490),(20,-560)])
j=P.road('street',None,[_ne(-84,40),(-80,84)],False);j2=P.road('street',None,[(120,60),(148,0),(135,-60),_ne(110,-110)])
sk=P.road('alley','地毯市集',[(-190,96),(-214,180),(-190,270),(-150,330)],w=5)
D_=Polygon([(-330,120),(-190,96),(-80,84),(-110,200),(-150,330),(-150,450),(-300,420),(-370,280)]);E_=Polygon([(-80,84),(40,96),(120,60),(170,150),(120,300),(-10,420),(-150,450),(-150,330),(-110,200)])
WL=blob([(-400,90),(-240,40),(-60,40),(150,30),(200,150),(150,320),(0,450),(-150,476),(-320,450),(-400,290)],8)
ins=[]
KO=affinity.translate(unary_union([rect(-60,300,56,52,.2),rect(74,126,36,32,0),Polygon([(-64,104),(-12,110),(-8,150),(-62,156),(-84,130)])]),P.x,P.y)
for D in(D_,E_):
    D=affinity.translate(D,P.x,P.y)
    for b in blocks(D,[sk,sg,sp]): ins+=infill(b,3400,rng_(12),'alley',mind=24,jit=.16,ko=KO)
wg=WL.exterior
for r in(sp,sg,j,j2,rr): wg=wg.difference(affinity.translate(r['l'],-P.x,-P.y).buffer(8))
for u in getattr(wg,'geoms',[wg]):
    if u.length<20: continue
    lines.append(dict(k='adobewall',l=affinity.translate(u,P.x,P.y)));RES.append(affinity.translate(u.buffer(3.5),P.x,P.y))
    for e in(u.coords[0],u.coords[-1]): P.b(*e,8,8,.2,'flat','#c99f6b',kind='tower',hgt=3)
g=P.area('plaza_d',[(-64,104),(-12,110),(-8,150),(-62,156),(-84,130)],n='双月井广场');RES.append(g['g']);P.pt('well',-40,130,0,1.5);P.poi('moon','双月井',-40,130,'井里有两个月亮，天上只有一个。',2);[P.pt('palm',x,y,0,.9) for x,y in((-58,112),(-18,118),(-60,148),(-16,146))]
for x,y,w,d,a,n,ic,l in [(-250,84,20,15,-.15,'香料铺','spice',2),(-228,222,13,15,.1,'地毯铺','rug',1),(14,66,18,16,.05,'薄荷茶馆','cup',1)]: P.b(x,y,w,d,a,'flat','#e6d2a8',kind='adobe',name=n);P.poi(ic,n,x,y,'',l)
q=P.area('court_d',rect(-60,300,50,46,.2),n='驼队客栈');RES.append(affinity.translate(rect(-60,300,54,50,.2),P.x,P.y));[P.b(*off(-60,300,.2,u,v),w,d,.2,'flat','#d8bd8a',kind='adobe',name='驼队客栈' if i==0 else None,hgt=2) for i,(u,v,w,d) in enumerate([(0,-19,50,8),(0,19,50,8),(-21,0,8,30),(21,0,8,30)])];[P.pt('camel',-60+x,300+y,x) for x,y in((-6,-4),(4,5),(8,-6),(-3,8))];P.poi('bed','驼队客栈',-60,300,'',2)
P_=affinity.translate(rect(74,126,34,30,0),P.x,P.y);P.b(70,130,16,16,0,'dome','#6aa0a8',kind='temple',name='蓝顶集会堂',hgt=3);RES.append(P_);P.b(86,118,5,5,0,'cone','#e6d2a8',kind='tower',hgt=6);P.poi('dome','蓝顶集会堂',70,130)
row('stall',sk['l'],8,R_,3.6,(1,1),.2);row('stall',sk['l'],8,R_,-3.6,(1,1),.2,7)
for i in range(150):
    t=R_.uniform(0,6.28);d=R_.uniform(6,20);q=ld.buffer(d).exterior.interpolate(R_.random(),normalized=True);P.pt('palm',q.x,q.y,0,R_.uniform(.8,1.3))
# date gardens: the main ditch leaves the inner bend of the spring and every plot lies on a side ditch
_a=math.atan2(810.8-817.9,1561.9-1568.1);_cx,_cy=P.w([(0,0)])[0];_m=((1563.2*9-P.x),(812.4*9-P.y));_rb=_ring.exterior.buffer(9);_lap=_ring.difference(ld.buffer(9));_nb=ng['l'].buffer(22) if 0 else affinity.translate(ng['l'],-P.x,-P.y).buffer(22)
_ax=lambda u,v:off(_m[0],_m[1],_a,u,v);_far=unary_union([rect(*_ax(262,0),500,392,_a)]);_zone=unary_union([_lap,_far]).difference(unary_union([_rb,_nb,ld.buffer(9)]))
P.area('oasis',unary_union(_zone).buffer(3));_dn=0
P.area('water',LineString([_ax(-122,0),_ax(508,0)]).buffer(1.5));P.road('path','水渠小径',[_ax(-95,4.4),_ax(120,4.4),_ax(300,4.4),_ax(508,4.4)],False);P.road('path',None,[_ax(300,-196),_ax(300,196)],False)
for i in range(14):
    u0=-86+i*42.5
    for sd in(-1,1):
        P.area('water',LineString([_ax(u0,sd*1.4),_ax(u0,sd*192)]).buffer(.7,cap_style=2).intersection(_zone.buffer(1)))
        for jj in range(3):
            v0=8+jj*62;g=rect(*_ax(u0+21.2,sd*(v0+29.5)),38.5,58,_a).intersection(_zone)
            for q in getattr(g,'geoms',[g]):
                if q.geom_type=='Polygon' and q.area>260: P.area(['date1','date2','date1','date3','date2','date1','veg'][(i*2+jj*3+(sd>0))%7],q,a=_a);_dn+=1;RES.append(affinity.translate(q,P.x,P.y))
RES.append(affinity.translate(_zone.buffer(2),P.x,P.y));P.poi('palm','椰枣园',*_ax(212,60),'泉水顺着水渠流进来。高处是椰枣，树荫下种石榴、蔬菜和大麦。',2);P.pt('well',*_ax(296,14),0,1);print('oasis plots',_dn)
_s=ld.exterior.interpolate(ld.exterior.project(Point(-30,60)));P.area('deck',rect(_s.x,_s.y-6,7,26,0));P.pt('boat',_s.x+9,_s.y-14,1.4,.8)
for r in(sp,sg,j,j2): fr(r,ST['des'])
fr(sk,{**ST['des'],'setb':(2.6,3)});fr(rr,{**ST['des'],'skip':.5,'gap':(6,30)})
for r in ins: fr(r,ST['des'])
hub2(P,'绿洲车站',80,640,0,130,-1,'横贯线和南环线在这里换车。站台上拉着布遮太阳，水是免费的。','des',3);P.st=(P.x+80,P.y+640,0);P.road('street','站前路',[(80,608),(0,600),(-90,596),(-168,592)])
P.label('市集里',-270,220);P.label('井边里',40,220);P.hull=affinity.translate(WL.buffer(12),P.x,P.y)
# ------------------------------------------------------------------ 热带岛屿
P=PL['热带岛屿']=Place('热带岛屿',1650+TX/9,1248+TY/9)
mn=P.road('main','椰风路',[(-420,60),(-300,110),(-190,220),(-90,268),(0,226),(50,140),(120,96),(230,104),(330,140),(420,110),(520,160)])
rg=P.road('lane','环岛路',[(-420,60),(-600,60),(-690,-60),(-640,-260),(-480,-400),(-300,-520),(-100,-560),(60,-580),(200,-440),(400,-430),(600,-300),(740,-160),(760,60),(700,220),(600,300),(500,310),(470,220),(420,110)])
l1=P.road('lane','贝风巷',[(-190,220),(-240,140),(-200,40),(-90,30),(20,60),(50,140)]);l2=P.road('lane','藤编巷',[(-90,268),(-100,150),(-90,30)]);l3=P.road('lane','椰子巷',[(120,96),(130,10),(40,-60),(-90,30)]);l6=P.road('lane',None,[(130,10),(240,-40),(280,-200),(200,-440)]);l7=P.road('lane',None,[(-90,30),(-120,-160),(-100,-380),(-100,-560)])
P.area('pier',LineString(smooth([(-90,280),(-94,324),(-86,366),(-96,410)],6)).buffer(3.6,cap_style=2));P.area('pier',rect(-96,412,40,10,0));P.poi('ferry','椰风码头',-96,400,'往旧城港的渡轮。',2);P.ferry=(P.x-96,P.y+420);P.pt('boat',-70,430,0,1.8)
P.poi('home','水上屋',262,250,'栈桥顺着海湾弯过去，每一栋小屋都有自己下水的梯子。',2)
for x,y,w,d,a,n,ic,l in [(-20,196,14,12,-.6,'椰子铺','palm',1),(-62,190,15,12,.2,'藤编工坊','basket',2),(90,66,20,14,.1,'海风食堂','bowl',1)]: P.b(x,y,w,d,a,'thatch','#c9a45c',kind='hut',name=n);P.poi(ic,n,x,y,'',l)
_g=Polygon([(-92,247),(-86,212),(-44,204),(-6,207),(16,206),(12,214),(-6,227),(-45,248),(-80,262)]).difference(LineString(smooth([(-190,220),(-90,268),(0,226),(50,140)],12)).buffer(4.4)).difference(LineString([(-90,268),(-100,150)]).buffer(3));_g=max(getattr(_g,'geoms',[_g]),key=lambda u:u.area).buffer(-1.5).buffer(1.5)
g=P.area('plaza_d',_g,n='晚风坪');RES.append(g['g'].buffer(1));_c=_g.representative_point();P.pt('round',-58,232,0,2.3);[P.pt('bench',-58+7*math.cos(a),232+6*math.sin(a),a+1.57) for a in(.3,1.9,3.5,5.1)];P.b(-28,221,7,7,.3,'thatch','#d9b56e',kind='hut',name='晚风坪的凉亭');P.pt('well',-76,226,0,.9);[P.pt('stall',x,y,-.4,.9) for x,y in((-42,213),(-8,215))];P.pt('fire',-42,234,0,.8);P.pt('lantern',-70,244,0,1);P.pt('lantern',-22,231,0,1);P.poi('home','晚风坪',-58,232,'村里的人傍晚都聚在这棵大树下，谁煮多了就端过来一起吃。',2)
for i in range(4):
    for j in range(3): P.area('palmgrove',rect(-20+i*74-j*8,-330+j*66,66,58,.08),a=.08)
P.poi('palm','椰子园',110,-280)
R4=rng_(3)
co=affinity.translate(LAND.intersection(box(P.x-900,P.y-800,P.x+1000,P.y+560)),-P.x,-P.y);co=max(co.geoms,key=lambda g:g.area) if hasattr(co,'geoms') else co
for _ in range(420):
    q=co.buffer(-R4.uniform(8,30)).exterior.interpolate(R4.random(),normalized=True) if _%6==0 else None
    if q is not None: base=q
    P.pt('palm',base.x+R4.uniform(-16,16),base.y+R4.uniform(-16,16),0,R4.uniform(.8,1.3)) if co.buffer(-5).contains(Point(base.x,base.y)) else None
for r in(mn,l1,l2,l3): fr(r,ST['isl'])
fr(l6,{**ST['isl'],'skip':.7});fr(rg,{**ST['isl'],'skip':.9,'gap':(20,60)})
P.label('椰风村',-150,110);P.hull=affinity.translate(blob([(-330,60),(-220,-20),(0,-80),(240,30),(470,120),(330,190),(60,200),(-90,300),(-260,240)]),P.x,P.y)
# ------------------------------------------------------------------ 精灵森林
exec(open('/tmp/h/elf.py').read())
exec(open('/tmp/h/nihon.py').read())

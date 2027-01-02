# markets and eating places, each laid out for what it sells (exec'd in facil.py after services.py)
def _frame(x,y,a,w,d):
    s=Sch.__new__(Sch);s.ok=True;s.x,s.y,s.a,s.w,s.d=x,y,a,w,d;return s
def _clearpts(ks,g): pts[:]=[p for p in pts if not (p[0] in ks and g.contains(Point(p[1],p[2])))]
def goods(s,ic,n,d,a,b): s.poi(ic,n,d,a,b,0)
# ---- 早市集: rows that follow the ground, a way in from 匠人巷 and one from 早市街
s=_frame(9071,6988,.9954,46,34);u_=lambda a,b:s(a,b)
_clearpts(('stall',),Polygon([u_(-26,20),u_(26,20),u_(26,-20),u_(-26,-20)]))
_yd=Polygon([s(*q) for q in((-22,17),(22,17),(22,-17),(15.5,-17),(15.5,-31),(-9,-31),(-9,-17),(-22,-17))]);areas[:]=[a for a in areas if not (a['k']=='court' and a['g'].distance(Point(9071,6988))<1 and a['g'].area<1700)]
blds[:]=[b for b in blds if not (b['k']=='shed' and b['g'].intersects(_yd))];area('plaza',_yd,a=s.a,n='早市集');RES.append(_yd)
for a_,b_ in(((9126.5,6955),(9112,6961.5)),): roads.append(dict(c='lane',n='早市弄',l=LineString(smooth([(9127,6956),(9113,6961.5),(9103,6968),s(3,-29)],6)),w=4.6,isl=1,br=[],tn=[],town=1))
roads.append(dict(c='lane',n=None,l=LineString([s(0,23),s(0,15)]),w=6,isl=1,br=[],tn=[],town=1));road_index()
R9=[('veg',-17,12.6,3.14),('veg',-11.6,12.6,3.14),('fruit',-6,12.8,3.14),('fruit',6.4,12.8,3.14),('pickle',12,12.6,3.14),('junk',17.2,12.4,3.14),
    ('veg',-15.6,3.6,0),('fruit',-9.6,3.6,0),('bloom',-4.2,3.4,0),('bloom',4.4,3.4,0),('bread',9,3.4,0),('bread',13.4,3.4,0),
    ('fish',-15.6,-.8,3.14),('fish',-10.4,-.8,3.14),('fish',-5,-.8,3.14),('cloth',4.8,-.8,3.14),('junk',10.4,-.8,3.14),('sweet',15.2,-.8,3.14),
    ('fish',-17.4,-11,0),('pickle',-12.4,-11.4,0),('hot',12.6,-15,-.0),('hot',-5.4,-26.6,0),('sweet',0,-27,0),('hot',5.4,-26.6,0),('hot',11.4,-25,.5)]
for k,a,b,r in R9: s.pt('st_'+k,a,b,r+_fr.uniform(-.04,.04),_fr.uniform(.93,1.06))
s.ps('tableset',[(-4,-19,.2),(1.4,-20.4,1),(6.4,-18.6,.5),(1,-15.4,.1)]);s.ps('taps',[(-20,-14.6,1.57)],z=.8);s.ps('bin',[(-7.6,-29),(20.4,-15)]);s.ps('cart',[(-19.4,15,.2),(19.6,8,1.4)]);s.ps('barrow',[(-20.6,8,1.2),(8,-10,.3)]);s.pt('fountain',1,-9.6,0,.62)
[s.pt('crate',a,b,r,.62) for a,b,r in((-13.8,15.2,.1),(-12.4,15.5,.5),(-8.6,15.4,.1),(3.4,14.9,.2),(9.4,15.4,.1),(-12.7,1.3,.1),(-7,1.2,.3),(7,1.3,.2),(-13,-3.2,.1),(-7.8,-3.3,.4),(18.8,-1.6,.2),(-19.8,-12.4,.1),(8.6,-28.4,.3))];s.ps('basket',[(-3.4,14.8),(14.6,15),(2,2.6),(-1.8,2.4)],z=.7);s.ps('barrel',[(-20.4,-1),(-20.4,-3)],z=.7);s.ps('lamp',[(-21,16),(21,16),(-21,-16),(14.6,-30)]);s.pt('board',4.4,16.2,0);s.ps('bench',[(-3,-10,1.57),(5,-10,1.57)])
s.tag(('蔬菜',-14.4,9.4),('水果',6.4,9.6),('花',0,.9),('面包',11.2,6.6),('鱼',-10.4,-4.4),('布和旧东西',8,-4.6),('热食',1.4,-23.6),('洗手台',-17.6,-15.4),('早市弄',4,-33.5) if 0 else ('杂货',17.2,15.4))
goods(s,'leaf','葱伯的菜','葱伯天没亮就来摆摊，每一把菜都先抖掉露水。',-17,12.6);goods(s,'fish','鱼婶的鱼','鱼婶自己从不吃鱼，最小的那几条要留给大橘。',-15.6,-.8);goods(s,'bread','麦香的面包','第一条面包一定烤焦，不卖，麦香自己吃掉。',9,3.4);goods(s,'cup','桂圆的糖水','甜度看你的脸色决定。',0,-27);goods(s,'flower','青芽的花','买花以前，要先回答花喜欢晒太阳还是喜欢阴天。',-4.2,3.4)
for p_ in pois:
    if p_['n']=='早市集': p_['x'],p_['y']=s(0,8);p_['d']='天亮到中午。菜和水果靠匠人巷，鱼在中间那排，热食在早市弄口。'
# ---- 周末集市: on weekdays an empty field with stall places painted on it
def weekend(x,y,a):
    s=_frame(x,y,a,86,48)
    for i in range(7):
        for b in(-19,19): 
            if abs(i-3)>0: s.pt('pitchmark',-36+i*12,b,0)
    s.ps('trestles',[(-38,-8,1.57),(-38,-2,1.57)]);s.pt('goal',-26,2,3.14,.8);s.pt('goal',28,2,0,.8);s.box('turf',1,2,54,24);s.pt('st_junk',36,-19,0);s.pt('board',4,-22);s.ps('bench',[(-10,16.4),(8,16.4)]);s.pt('hopscotch',34,4,1.57);s.ps('bin',[(40,20),(40,18.4)]);s.ps('lamp',[(-40,-21),(40,-21)]);s.tag(('摊位的记号',-24,-22.4),('平日的球场',1,8),('收起来的摊架',-34,3))
# ---- 岔口集: people from three roads, so three arms of stalls round the fountain
for p_ in list(pois):
    if p_['n']=='岔口集':
        V_=VL['东岔口'];s=_frame(p_['x'],p_['y'],V_['th'],92,44);_clearpts(('stall','crate','cart'),Polygon([s(-47,-24),s(47,-24),s(47,36),s(-47,36)]));f=next(((p[1],p[2]) for p in pts if p[0]=='fountain' and math.dist(p[1:3],(p_['x'],p_['y']))<30),(p_['x'],p_['y']));s.x,s.y=f
        for i,(k,a,b,r) in enumerate([('spice',-34,-12,0),('cloth',-27,-12.4,0),('lamp',-20.6,-12,0),('veg',-33,12,3.14),('fruit',-26.4,12.2,3.14),('hot',-19.6,12,3.14),('fish',21,-12,0),('pickle',27,-12.4,0),('junk',33,-12,0),('bread',20.6,12,3.14),('bloom',26,12.3,3.14),('junk',32.4,12,3.14)]): s.pt('st_'+k,a,b,r+_fr.uniform(-.06,.06))
        s.ps('cart',[(-40,-6,1.2),(-41,3,1.9),(40,5,.4),(39,-4,-.3)]);s.ps('camel',[(-42,-13,.6)]);s.ps('horse',[(42,12,2)]);s.ps('bench',[(-7,0,1.57),(7,0,1.57)]);[s.pt('crate',a,b,_fr.uniform(0,1),.8) for a,b in((-14,-14),(-12.6,-15),(14,14),(37,-14),(36,15))];s.ps('tableset',[(-13,8),(12,-8)]);s.pt('signpost',0,-13,0,1.6);s.tag(('沙漠来的香料',-27,-16),('平原的菜和水果',-26,16),('海边来的鱼和盐',27,-16),('交换旧东西',32,16))
# ---- 地毯市集: carpets on the ground, spices and lamps under cloth
_dz=PL['沙漠绿洲'];_n8=0
for i,p in enumerate(pts):
    if p[0]=='stall' and math.dist(p[1:3],(_dz.x,_dz.y))<900: 
        k=('rug','st_spice','rug_b','rug_g','st_lamp','rug','st_cloth','rug_b','st_spice','rug_g','rug','st_pickle')[_n8%12];_n8+=1;pts[i]=(k,*p[1:4],p[4]*(_fr.uniform(.9,1.15)))
for i,p in enumerate(pts):
    if p[0]=='stall': _n8+=1;pts[i]=('st_'+('fish','fruit','hot','cloth','sweet','veg','lamp','junk')[_n8%8],*p[1:])
# ================================================================ places to eat
s=_pl('森林小镇',('南木路',.35),40,34,'yard')
if s.ok:
    s.bl([(-8,9,18,11,'gable','#93744f'),(6,11,12,7,'gable','#7a5b42')],'大锅在窗子后面','树荫食堂',2,'cabin');s.pt('round',5,-3,0,4.4);s.ar('deck',ell(5,-3,9,8,20,0,0,1));[s.pt('tableset',5+6.4*math.cos(t),-3+5.6*math.sin(t),t) for t in(.3,1.5,2.7,3.9,5.1)];s.ps('logs',[(16,10,1.57)],z=.6);s.pt('fire',-12,-4);s.ps('stump',[(-14.6,-4),(-12,-7),(-9.4,-4)],z=.7);s.tag(('围着树的长桌',5,-3));s.poi('bowl','树荫食堂','伐木的人中午都在这里吃，蘑菇炖饭装得很满。',-7,9,1)
s=_pl('渡口村',(40,60),32,28,'yard')
if s.ok:
    s.bl([(-3,7,20,9,'gable','#c0704f'),(-10,1,6,8,'gable','#c0704f')],'烟囱冒烟就是开着','河鲜小馆',2,'house');s.ar('deck',rect(4,-2,16,8,0));s.ps('table',[(0,-2,.1),(5,-3,.6),(9.6,-1,.2)]);s.ps('net',[(12,8,1.5)],z=.6);s.ps('barrel',[(-13,-5),(-11.4,-6)]);s.pt('boat',-7,-9,.1,.6);s.pt('lantern',11,-5);s.poi('bowl','河鲜小馆','坐船的人看见烟囱冒烟，就知道还有位子。',-3,7,1)
s=_pl('北角渔港',(0,30),34,26,'yard')
if s.ok:
    s.bl([(0,6,28,7,'gable','#87b3bf')],'一条长桌坐二十个人','渔港食堂',1,'house');s.ar('step',rect(0,0,28,4,0));s.ps('tableset',[(-10,-.4),(-4,-.4),(2,-.4),(8,-.4)],z=.9);s.ps('rack',[(-12,-8),(-7,-8)]);s.pt('fire',10,-7);s.ps('crate',[(13,-2),(14.4,-3)]);s.pt('lamp',0,-9,0,1.4);s.tag(('晾鱼干',-9.6,-6));s.poi('bowl','渔港食堂','凌晨四点开门，出海前先喝一碗鱼粥。',0,6,1)
s=_pl('桥头村',(30,30),30,28,'lawn')
if s.ok:
    s.bl([(-5,6,10,12,'hip','#a9553f')],'中间一口大铁锅','鱼锅小馆',1,'house');s.bl([(6,5,9,9,'hip','#b99a72')],'没有墙的小亭',k='shed');s.ps('tableset',[(-7,-5,.4),(0,-6,-.2)]);s.pt('pot',8,-4,0,1);s.ps('flowerbed',[(12,-7,1.3)]);s.tr('round',(-13,-3),(13,11),z=1.6);s.way([(0,-13),(-3,-7),(-5,-1)],1.8);s.poi('bowl','鱼锅小馆','一锅给四个人吃，一个人来就跟别人拼。',-5,6,1)
s=_pl('贝壳岛',(60,30),32,28,'sandlot')
if s.ok:
    s.bl([(0,6,10,10,'cone','#c9a45c')],'圆顶下面是吧台','烤鱼小馆',1,'hut');[s.pt('table',9*math.cos(t),4+9.5*math.sin(t),t,.95) for t in(3.4,4.1,4.75,5.4,6.05)];s.pt('fire',-11,-8);s.ps('drift',[(-13,-5,.5),(-8,-10.4,.1)],z=.6);s.ps('lantern',[(-5,-9),(5,-9)]);s.ps('palm',[(-13,9),(13,10),(12,-9)],z=1.2);s.tag(('烤鱼的火堆',-10.6,-5.6));s.poi('bowl','烤鱼小馆','今天捕到什么，就烤什么。',0,6,1)

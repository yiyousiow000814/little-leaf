# schools: every one drawn on its own (exec'd in facil.py). Local metres: a along the street, b away from it, the street is at -d/2.
class Sch(F):
    def bl(s,parts,use,n=None,h=1,k='school',col=None,rf='gable'):
        if not s.ok: return
        P=[(*s(q[0],q[1]),q[2],q[3],s.a+(q[6] if len(q)>6 else 0),q[4] if len(q)>4 and q[4] else rf,q[5] if len(q)>5 and q[5] else col) for q in parts]
        b=bld(P,k,n,None,h);b['use']=use;b['public']=1;return b
    def tag(s,*T):
        for t,a,b in T:
            if s.ok: x,y=s(a,b);labels.append(dict(c='part',t=t,x=x,y=y))
    def box(s,k,a,b,wd_,dp_,**kw): kw.setdefault('pri',3);F.box(s,k,a,b,wd_,dp_,**kw)
    def ar(s,k,g,**kw): kw.setdefault('pri',3);F.ar(s,k,g,**kw)
    def pt(s,k,a,b,r=0,z=1): F.pt(s,k,a,b,r,z*(.62 if z<3 else .42) if k=='round' else z)
    def tr(s,k,*ps,z=1.): [s.pt(k,a,b,0,z*_fr.uniform(.8,1.15)) for a,b in ps]
    def ps(s,k,L,r=0,z=1):
        for q in L: s.pt(k,q[0],q[1],q[2] if len(q)>2 else r,z)
    def ln(s,k,L,sm=0):
        if s.ok: lines.append(dict(k=k,l=LineString(smooth([s(*q) for q in L],5) if sm else [s(*q) for q in L])))
    def way(s,L,w=2,c='path',sm=1):
        if s.ok: roads.append(dict(c=c,n=None,l=LineString(smooth([s(*q) for q in L],6) if sm and len(L)>2 else [s(*q) for q in L]),w=w,isl=2,fp=1,br=[],tn=[],**({'town':1} if s.x<9400 and s.x>8000 and 6300<s.y<7800 else {})))
    def edge(s,kind='fence',m=-.7,gates=((0,'S',7),),L=None):       # a boundary with openings; gates = (position, side, width)
        if not s.ok: return
        w,d=s.w/2+m,s.d/2+m;g=LineString([*L,L[0]] if L else [(-w,-d),(w,-d),(w,d),(-w,d),(-w,-d)])
        for q in gates:
            c={'S':(q[0],-d),'N':(q[0],d),'W':(-w,q[0]),'E':(w,q[0])}[q[1]] if isinstance(q[1],str) else (q[0],q[1]);g=g.difference(Point(c).buffer(q[2]/2))
        for l in getattr(g,'geoms',[g]):
            if l.length<1: continue
            if kind=='hedge': [s.pt('hedge',*l.interpolate(t).coords[0],0,_fr.uniform(.58,.8)) for t in np.arange(0,l.length+.1,2.7)]
            else: s.ln(kind,list(l.coords))
    def oval(s,k,a,b,rx,ry,p=1,**kw): s.ar(k,affinity.translate(box(-rx+ry*p,-.01,rx-ry*p,.01).buffer(ry,quad_segs=10) if p else ell(0,0,rx,ry,24,0,0),a,b),a=s.a,**kw)
    def bikes(s,a,b,n,r=0): [s.pt('bike',a+(i*.95 if not r else 0),b+(i*.95 if r else 0),1.57-r) for i in range(n)]
    def name(s,n,d,a=0,b=0,lv=2): s.poi('school',n,d,a,b,lv)
_school=lambda n,at,w,d,ground,**k: Sch(n,at,w,d,ground,**k)
# ---- 小叶镇: a proper campus between 学堂坡 and the running track
def sch_town():
    s=Sch.__new__(Sch);s.ok=True;s.x,s.y,s.a=8600.,7000.,.8;s.w,s.d=84,60;red='#a9553f';bl='#6189ab'
    C=[(8583,6958.5),(8640,7016),(8602,7053),(8574,7036.5),(8556,7034.5),(8527,7034.5),(8519,7033),(8507,6931.5),(8524,6936),(8540,6950),(8555,6962.5),(8570,6963)]
    g=Polygon(C);areas[:]=[a for a in areas if not (a['k']=='yard' and a['g'].distance(Point(8590,7010))<1 and a['g'].area<6000)]
    blds[:]=[b for b in blds if not (b['n']=='学校' or (b['g'].intersects(g.buffer(-1.5)) and not b['a'] and b['g'].area<230))]
    for r in list(roads):
        if r['c'] in('lane','path') and r['l'].distance(Point(8554,7013))<4: 
            l=r['l'].difference(g.buffer(1));l=max(getattr(l,'geoms',[l]),key=lambda z:z.length);r['l']=l if l.length>8 else r['l']
    roads[:]=[r for r in roads if not (r['c']=='path' and r['l'].length<4 and g.contains(r['l']))]
    area('lawn',g);uv=lambda q:((q[0]-s.x)*math.cos(s.a)+(q[1]-s.y)*math.sin(s.a),-(q[0]-s.x)*math.sin(s.a)+(q[1]-s.y)*math.cos(s.a))
    s.edge('hedge',gates=((-24,-18,9),(*uv((8552,7034.6)),6),(*uv((8512,6972)),6)),L=[uv(q) for q in C])
    s.box('court',-24,-6,34,22);s.box('court',12,5.5,34,19);s.way([(-24,-26),(-24,-14)],6,'path',0)
    s.bl([(16,-11.5,46,11),(35.5,8,10,38),(20,21.5,30,10)],'教室、教师办公室和食堂','学校',3,col=bl);s.bl([(-6,-11.5,5,5,'cone','#c96f4f')],'楼梯间和钟',None,4)
    s.bl([(-52,30,24,16,'gable','#a86a55')],'体育馆，下雨天在里面上体育课',None,2);s.bl([(-31,20,13,11,'hip','#8f9aa0'),(-31,12.5,5,6,'gable','#8f9aa0')],'图书馆，放学后开到六点',None,2)
    s.bl([(-34.5,-15,4,3.4,'hip','#b0705a')],'门卫室',k='shed');s.bl([(-40,-3,3.4,15,'flat','#9db4bd')],'单车棚',k='canopy');s.bikes(-40.6,-9,13,1)
    s.pt('gatepost',-24,-18);s.pt('flag',-24,-1);s.pt('bell',-15,-14);s.pt('board',-13,-3,1.57);s.pt('clockf',-6,-11.5)
    s.pt('round',-24,5,0,3.2);s.ps('bench',[(-28.4,5,1.57),(-19.6,5,1.57)]);s.pt('round',14,6,0,2.6);s.pt('round',24,2,0,2);s.ps('bench',[(9.6,6,1.57),(18.4,6,1.57),(14,10.4)]);s.pt('hopscotch',2,0)
    s.ps('flowerbed',[(-13,3,.2),(-14,8,1.2),(3,12.5)]);s.pt('taps',-2,-3.6,0);s.box('sandlot',14,34,24,9);s.pt('swing',7,35);s.pt('slide',15,32.5,.2);s.pt('seesaw',21,36,.6);s.pt('sandpit',22.5,32.6,0,.8)
    [s.box('veg',-14+i*5,33,3.8,8,t='学生的菜园',d='每班一块地，收成的那天全校一起吃菜汤。') for i in range(3)];s.pt('barrow',-18,31,.6);s.bl([(-19,36,3,3,'gable','#8b6a4b')],'工具房',k='shed');s.pt('taps',-10,25.5,0,.8)
    s.way([(-24,4),(-40,13),(-52,16),(-68,26),(-81,43)],3.2);s.way([(-24,4),(-20,17),(-19,29),(-2,29),(12,29.2)],2.2);a,b=uv((8552,7037));s.way([(a,b),(-14,38.6),(-19,29)],2.2);s.way([(-31,9.6),(-28,4),(-24,4)],2);s.way([(-52,16),(-52,21.5)],3,'path',0)
    s.bl([(-70,37,5,9,'gable','#8b6a4b',1.0)],'体育器材室',k='shed');[s.pt('bench',*uv((8517+i*.35,6985+i*5)),1.45-s.a) for i in range(6)];[s.pt('hedge' if 0 else 'round',*uv(q),0,z) for q,z in(((8516,6945),2.2),((8527,6952),1.6),((8525,7022),2.3),((8540,7026),1.8),((8583,7030),1.7),((8606,7043),1.9))]
    s.tag(('教学楼',16,-11.5),('食堂',18,21.5),('体育馆',-52,30),('图书馆',-31,20),('单车棚',-40,-6),('菜园',-9,33),('游戏角',14,34),('侧门',a+1,b-2.5),('钟',-15,-10.6))
    for p_ in pois:
        if p_['n']=='学校': p_['x'],p_['y']=s(30,-8);p_['d']='全镇的孩子都在这里上学。敲钟的不是机器，是当天值日的学生。'
    RES.append(g);road_index()
sch_town()
# ---- 新芽幼儿园: three small houses in three colours, one winding trike path
s=_school('小叶镇',(9060,6500),48,40,'lawn',evict=6,R=330)
if s.ok:
    s.bl([(-13,11,12,11,'hip','#d9654f')],'小班','新芽幼儿园',1);s.bl([(1,13,12,11,'hip','#e2b34a')],'中班');s.bl([(15,11,12,11,'hip','#5f9a8a')],'大班');s.bl([(-6,12.5,4,5,'flat','#cfc8ba'),(8,12.5,4,5,'flat','#cfc8ba')],'走廊')
    s.way([(0,-17),(-6,-12),(-15,-9),(-17,-1),(-9,3),(0,-3),(9,-9),(17,-6),(16,2),(8,4),(0,-3),(0,-17)],2.2);s.ps('trike',[(-14,-8,1),(12,-7,.3),(-4,.6,2)]);s.pt('sandpit',-10,-4);s.pt('slide',10,-2,.6,.8);s.pt('tyres',0,3.8);s.pt('coop',20,-14,0,.8);s.ps('hen',[(17.5,-13),(17,-15),(16,-13.4)]);s.ps('planter',[(-20,-14),(-16.4,-14)]);s.pt('swing',-20,2,1.57,.8);s.pt('mats',0,6.6,0,.6);s.pt('gatepost',0,-19)
    s.edge('fence',gates=((0,'S',6),));s.tr('round',(-20,16),(21,17),(20,3),z=1.4);s.tag(('小班',-13,11),('中班',1,13),('大班',15,11),('鸡舍',20,-11.8));s.name('新芽幼儿园','学校在坡西，幼儿园在新苗里，早上两边都很热闹。',1,9)
# ---- 雪松小学: one very big steep roof, so the snow slides off, and an ice rink for a playground
s=_school('雪山村庄',('雪檐巷',.35),52,40,'snowlot',sm=.36)
if s.ok:
    s.bl([(-6,9,30,15,'gable','#8f5b46'),(-6,3,9,16,'gable','#8f5b46')],'教室都在一个大屋顶下，雪会自己滑下来','雪松小学',3);s.bl([(14,11,9,8,'gable','#7a4d3b')],'锅炉房和烘手套的房间');s.pt('chimney',14,11,0,.8)
    s.oval('ice',13,-8,10,6.5,0);s.ps('bench',[(2,-8,1.57),(13,-15.4)]);s.pt('skirack',-14,-1);s.pt('skirack',2.5,-1);s.ps('sled',[(-20,-6,.7),(-22,-2,1)]);s.ar('piste',blob([(-25,-18),(-14,-17),(-13,-8),(-17,-4),(-25,-4)]));s.pt('ladder',-23,-15,.6);s.ps('logs',[(22,10,1.57)],z=.7);s.pt('bell',-6,-8);s.way([(-1,-19),(-3,-12),(-6,-5.5)],2.4,'path')
    s.tr('pine',(-23,6),(-24,13),(-22,17),(23,-17),(24,2),(8,18),z=1.2);s.edge('wall2',gates=((0,'S',7),));s.tag(('冰场',13,-8),('雪橇坡',-19,-11),('锅炉房',14,14));s.name('雪松小学','雪太大的日子，全班改到炉边旅馆上课。',-6,10)
# ---- 纸鸢小学: a round hall with classrooms like petals; balls on strings, a net along the edge
s=_school('云端城市',('流云阶',.62),48,40,'terrace',sm=.6)
if s.ok:
    for i,t in enumerate((3.35,4.2-.0,5.05,5.95)): u,v=-6+13*math.cos(t+3.14),6+12*math.sin(t+3.14);s.bl([(u,v,9,9,'dome',('#b7c3ea','#c9b8e4','#a8cbe0','#c3d3f0')[i])],'教室')
    s.bl([(-6,3,14,14,'dome','#7f92c9')],'圆厅，升起风筝就是上课','纸鸢小学',2);s.ps('tball',[(12,-9),(19,-3),(11,1)]);s.pt('windsock',21,-16);s.ps('kite',[(17,9,.4),(3,-14,2)]);s.ln('rope',[(-23.4,19.4),(23.4,19.4)]);s.ln('rope',[(23.4,19.4),(23.4,-19)]);[s.pt('lamp',23.4,y) for y in(-12,-2,8,18)]
    s.pt('swing',17,14,0,.8);s.tr('cloudtree',(-19,-14),(-20,-4),z=1);s.ps('planter',[(-15,-15),(-11,-15)]);s.pt('bench',-6,-7);s.pt('gatepost',0,-19);s.way([(0,-18),(-4,-10),(-6,-4)],2.2);s.edge('fence',gates=((0,'S',7),(0,19.3,47),(23.3,0,40)));s.tag(('圆厅',-6,3),('绳球场',15,-5),('护网',18,18.2));s.name('纸鸢小学','操场外面就是云，所以球都系着绳子。',-6,2)
# ---- 樱花小学: a Japanese small-town primary
s=_school('樱花小镇',('西竹巷',.35),84,66,'schoolyard',R=330)
if s.ok:
    tl='#5f6b75';s.bl([(-8,20,52,11,'hip',tl),(-29,8,10,26,'hip',tl),(-8,14.5,9,9,'gable','#6f7d86')],'教室、教师办公室和换鞋的玄关','樱花小学',2);s.pt('clockf',-8,11.6);s.bl([(27,14,18,24,'gable','#6f5a62')],'体育馆，也用来开毕业典礼',None,2);s.bl([(18.3,20,4,3.4,'flat','#a9a294')],'走廊',k='school')
    s.oval('run',4,-10,26,13.5);s.oval('sandlot',4,-10,20.5,8);s.pt('goal',-13,-10,3.14,.9);s.pt('goal',21,-10,0,.9);s.pt('taps',-20,1.5,1.57);s.box('pool',33,-9,9,18);s.box('step',33,-9,12.4,21.4);s.bl([(33,3,8,3,'flat','#cfc8ba')],'更衣室',k='shed')
    s.box('sandlot',-32,-15,13,22);s.pt('swing',-32,-22);s.pt('slide',-31,-15,.1);s.pt('sandpit',-32,-8.6,0,.9);s.pt('tyres',-36,-15,1.57);s.box('veg',-36,28,9,6,t='牵牛花和小番茄',d='一年级种牵牛花，二年级种小番茄。');s.pt('coop',-26,29,0,.9);s.bl([(-39,16,3,12,'flat','#9db4bd')],'单车棚',k='canopy');s.bikes(-39.6,11.4,10,1)
    s.pt('flag',5,10.5);s.pt('gatepost',0,-32);s.way([(0,-32),(-1,-27),(-24,-25.5),(-23,-2),(-14,6),(-8,9)],3);[s.pt('sakura',a,b,0,_fr.uniform(1.4,1.9)) for a,b in((-6,-30),(6,-30),(-14,-29.5),(14,-29.6),(23,-29.6),(-24,-30),(38,28),(-20,3))];s.ps('planter',[(-3,26.6),(-12,26.6)])
    areas[-1:]=areas[-1:];s.edge('hedge',gates=((0,'S',8),));s.tag(('教学楼',-18,20),('玄关',-8,8.4),('体育馆',27,14),('泳池',33,-9),('跑道',4,-10),('兔子屋',-26,26.6),('洗手台',-16.4,1.5));s.name('樱花小学','开学那天，全校一起扫花瓣。',-3,20)
# ---- 年轮小学: the building is a ring round one old tree
s=_school('森林小镇',('松果巷',.4),60,48,'lawn')
if s.ok:
    R=13.2;P=[(-8+R*math.cos(t),3+R*math.sin(t),12.4,7.4,'gable','#8b6a4b',t+1.5708) for t in [i*math.pi/4+math.pi/8 for i in range(8)] if abs(t-math.pi*1.625)>.05];s.oval('sandlot',-8,3,10,10,0);s.bl(P,'教室围着老树，一圈一个年级','年轮小学',1);s.pt('round',-8,3,0,4.6);[s.pt('stump',-8+6.4*math.cos(t),3+6.4*math.sin(t),t,.6) for t in np.arange(0,6.2,.52)]
    s.bl([(20,11,14,10,'gable','#a57c55'),(20,4.5,14,4,'flat','#b99a72')],'木工棚，课桌都在这里做',k='barn');s.ps('sawhorse',[(14,0,.3),(18,-1.4,.1)]);s.pt('desks',24,-3,.1,.9);s.pt('logs',27,17,1.57,.6);s.pt('tyres',2,-19);s.pt('swing',19,-13,.3);s.pt('ladder',11,-14,.4);s.pt('mushlog',-24,-14,.6);s.bikes(-26,-20,6);s.pt('bell',5,-9)
    s.way([(0,-23),(-1,-14),(-3,-10),(-6,-5)],2.6);s.way([(-1,-14),(9,-8),(17,-2)],2);s.tr('round',(-25,16),(-26,-4),(27,-19),(5,20),(26,-9),z=2);s.edge('wall2',gates=((0,'S',7),));s.tag(('老树',-8,3),('木工棚',20,11),('学生做的课桌',24,.2));s.name('年轮小学','课桌是学生自己跟木匠一起做的。',-8,16)
# ---- 海风小学: a long bent building with its back to the sea wind
s=_school('海边小镇',('北坡路',.45),70,50,'schoolyard')
if s.ok:
    s.bl([(-20,16,26,10,'gable','#5f93ab',.18),(3,18.4,26,10,'gable','#5f93ab'),(25,15.5,24,10,'gable','#5f93ab',-.24)],'三段教室背着海风排成一道弯','海风小学',2);s.bl([(-31,3,6,6,'hip','#e7e2d3')],'看天气的小塔',None,3);s.pt('windsock',-31,-3)
    s.box('sandcourt',8,-7,38,20);s.pt('goal',-11,-7,3.14,.9);s.pt('goal',27,-7,0,.9);s.pt('boat',-22,-7,.7,1.1);s.pt('ladder',-25,-9.5,.7);s.box('sandlot',-22,-7,14,16);s.pt('swing',-22,-17.5,0,.9);s.pt('taps',6,6.5);s.ps('barrel',[(29,-18),(31,-18)]);s.pt('kite',18,-21,.5)
    s.bikes(8,-22,8);s.pt('flag',-6,-19);s.pt('gatepost',0,-24);s.way([(0,-24),(-12.6,-14),(-12.6,4),(0,10.5),(3,12)],2.6);s.pt('barrow',29,6,.5);s.tag(('重画的球场',8,-7),('上岸的旧船',-22,-2.4),('测风塔',-31,7.4));s.edge('lowwall',gates=((0,'S',8),(0,24.3,69)));s.tr('round',(32,-3),(-32,-20),z=1.3);s.name('海风小学','操场的线每年台风过后都要重画。',3,18)
# ---- 旧城中学: a closed inner court, a gate with a clock that runs two minutes late
s=_school('欧洲旧城区',('西郊路',.4),84,62,'court',R=330)
if s.ok:
    c='#a86a55';s.bl([(-23,-22,32,10,'hip',c),(17,-22,32,10,'hip',c),(28,0,10,54,'hip',c),(-34,0,10,54,'hip',c),(-3,22,72,10,'hip',c)],'教室围着内院，走廊的地板会响','旧城中学',3);s.bl([(-3,-22,9,11,'hip','#7f6a5f')],'校门和校钟，从门洞下面走进去',None,5);s.pt('clockf',-3,-24)
    s.box('lawn',-3,0,46,30);s.way([(-3,-27),(-3,14)],3,'path',0);s.way([(-26,0),(20,0)],3,'path',0);s.pt('fountain',-3,0,0,.8);[s.pt('round',a,b,0,1.9) for a,b in((-17,-8),(-17,8),(11,-8),(11,8))];s.ps('bench',[(-8,3.4),(2,3.4),(-8,-3.4),(2,-3.4)]);s.ps('flowerbed',[(-12,2,1.57),(6,2,1.57)])
    s.pt('ballcourt',37.4,-13,1.57,.9);s.bl([(38,14,7,16,'gable','#7f8d98')],'实验室',k='school');s.bikes(-32,-29,14);s.ps('lamp',[(-9,-29),(3,-29)]);s.pt('board',8,-28.6);s.tag(('内院',-3,6),('慢两分钟的钟',-3,-18),('球场',37.4,-13),('实验室',38,14));s.name('旧城中学','校钟比大钟楼慢两分钟，没有人去调。',-3,22)
# ---- 井边学堂: thick walls, a small shaded court, a well in the middle
s=_school('沙漠绿洲',('环湖路',.22),54,44,'court_d')
if s.ok:
    c='#e6d2a8';s.bl([(-10,14.5,34,8,'flat',c),(-10,-9.5,20,8,'flat',c),(-23,2.5,8,16,'flat','#dcc394'),(3,2.5,8,16,'flat','#dcc394')],'土墙很厚的教室，窗子都朝着内院','井边学堂',1);s.bl([(3,14.5,7,7,'dome','#6aa99b')],'书房',None,2);s.box('sandlot',-10,2.5,18,16);s.pt('well',-10,2.5);s.pt('cloth',-10,-2.6,0,1.3);s.pt('cloth',-10,7.6,0,1.3);s.ps('palm',[(-16,8),(-4.4,-2)],z=.9);s.ps('mats',[(-16,-1),(-4,6)],z=.7)
    s.pt('stele',11,-8);s.pt('camel',22,-15,2);s.pt('trough',22,-11.6,.2);s.pt('swing',20,2);s.ps('pot',[(9,-3),(10.6,-4),(9.4,-5.6)],z=.6);s.ln('ditch',[(26,12),(12,12),(12,20)]);s.ps('palm',[(16,16),(22,16),(25,8),(12,-17)],z=1.1);s.pt('desks',18,9.4,0,.8);s.way([(0,-21),(1,-16),(4,-9),(6.4,-8)],2.2);s.edge('mudwall',gates=((0,'S',7),));s.tag(('遮阳的内院',-10,-6),('傍晚的露天课桌',18,6.4),('书房',3,14.5));s.name('井边学堂','中午太热，所以早上和傍晚上课。',-10,14)
# ---- 椰子树小学: four open pavilions on stilts, joined by a boardwalk
s=_school('热带岛屿',('环岛路',.3),56,44,'sandlot')
if s.ok:
    Q=[(-17,9,.15),(-4,14,0),(10,13,-.12),(20,3,-.5)];s.ar('deck',LineString([(-17,2),(-4,6.6),(9,5.6),(14,0)]).buffer(1.5,cap_style=2))
    [s.bl([(a,b,10,9,'thatch',('#c9a45c','#d9b56e','#c39a52','#cfae66')[i],r)],('一二年级','三四年级','五六年级','图书角和厨房')[i]+'，墙只有半面','椰子树小学' if i==1 else None) for i,(a,b,r) in enumerate(Q)];[s.ar('deck',affinity.rotate(rect(a,b,12,11,0),math.degrees(r))) for a,b,r in Q]
    s.ps('desks',[(-19,.5,.2)],z=.7);s.pt('swing',-20,-12,.3);s.pt('boat',13,-15,.2,.8);s.pt('net',21,-14,.2,.7);s.pt('hoop',2,-8,1.57);s.ps('coral',[(-6,-17)],z=.5);s.pt('bell',-2,1);s.pt('seesaw',-9,-6,.4);s.pt('taps',22,-5,1.3,.7);s.way([(0,-21),(-2,-10),(-3,0),(-4,6)],2.2);s.ps('palm',[(-25,2),(-24,17),(4,20),(25,14),(-14,-17),(8,-4),(26,-8)],z=1.2);s.edge('fence',gates=((0,'S',8),(20,'N',14)));s.tag(('半墙教室',-17,9),('图书角',20,3),('木栈道',3,4.4));s.name('椰子树小学','墙只有半面，风可以穿过教室。',-4,14)
# ================================================================ the villages: one or two rooms, each in its own way
s=_school('麦丘',(40,80),48,38,'lawn')
if s.ok:
    s.bl([(-8,9,24,12,'gable','#b0593f')],'旧麦仓改的教室，天花板很高','麦丘小学',2);s.bl([(8,9,7,7,'dome','#c3ccd1')],'圆仓改的图书室',None,3);s.box('turf',4,-7,30,15);s.pt('goal',-11,-7,3.14,.7);s.pt('goal',19,-7,0,.7);s.ps('hay',[(-19,-12),(-21,-9),(-19.6,-7)]);s.bikes(12,16,12);s.pt('flag',-20,2);s.way([(-14,-18),(-15,-6),(-12,3)],2);s.way([(0,-18.4),(-14,-17)],2);s.tr('round',(-21,14),(20,8),z=1.8);s.edge('fence',gates=((0,'S',6),));s.tag(('圆仓图书室',8,9),('草地球场',4,-7));s.name('麦丘小学','南麦村的孩子也来这里上学，骑车十五分钟。',-8,9,1)
s=_school('东岔口',(-60,60),48,42,'schoolyard')
if s.ok:
    s.bl([(0+9*math.cos(t),6+9*math.sin(t),18,8,'gable','#b0705a',t) for t in(1.57,3.66,5.76)],'三条走廊朝着三条路','岔口小学',1);s.bl([(0,6,6,6,'hip','#8f9aa0')],'中间的小厅',None,2);s.pt('signpost',0,-11,0,1.6);s.pt('swing',-15,13);s.pt('slide',15,12,.4);s.pt('hopscotch',-16,-13);s.pt('car2',18,-17);s.bikes(-20,-18,5);s.way([(0,-20),(0,-9),(0,0)],2.6);s.tr('round',(-20,3),(20,2),(-9,18),z=1.5);s.edge('hedge',gates=((0,'S',7),));s.tag(('三岔的教室',0,16));s.name('岔口小学','三条路上的孩子都来这里读书。',0,5,1)
s=_school('北角渔港',(-60,60),44,32,'yard')
if s.ok:
    s.bl([(-3,8,30,7.5,'gable','#5f93ab')],'一排矮教室，窗子很小，风吹不进来','北角小学',1);s.bl([(14,5,6,5,'gable','#7f8d98')],'放煤和雨衣的小屋',k='shed');s.ln('lowwall',[(-21,15),(21,15),(21,-2)]);s.pt('net',-13,-4,.2,.8);s.pt('boat',9,-8,.2,.7);s.pt('windsock',-19,-12);s.pt('goal',19,-6,0,.6);s.ps('barrel',[(-20,4),(-20,6)]);s.way([(0,-15),(-2,-5),(-3,4)],2);s.tag(('挡风墙',2,13.2),('练习补网的地方',-13,-7.4));s.name('北角小学','北边的风很大，跳绳要两个人站在墙后面跳。',-3,8,1)
s=_school('茶坡',(40,40),36,30,'yard')
if s.ok:
    s.bl([(-7,6,14,9,'hip','#8f9a6a')],'唯一的一间教室','茶坡教学点',1);s.bl([(8,7,7,7,'hip','#a57c55')],'下雨时吃午饭的亭子',k='shed');[s.ln('tea',[(-15,-5-i*2.6),(-3,-4-i*2.6)]) for i in range(3)];s.ps('tray',[(7,-3),(11,-4)],z=.8);s.pt('swing',12,-10,0,.8);s.ps('basket',[(-2,-1),(4,0)]);s.way([(0,-14),(2,-5),(1,2),(-3,2)],1.8);s.tr('round',(-15,13),(15,13),z=1.4);s.edge('fence',gates=((0,'S',6),));s.tag(('学生的茶树',-9,-7),('晒茶',9,-6));s.name('茶坡教学点','采茶季放两个星期的假。',-7,6,1)
s=_school('桥头村',(-60,50),46,34,'lawn')
if s.ok:
    s.bl([(-10,8,18,9,'gable','#a86a55'),(-10,1,8,9,'gable','#a86a55')],'两间教室和一个有屋顶的门廊','桥头小学',2);s.ps('boat',[(12,10,.1),(12,5,.1),(12,0,.1)],z=.7);s.ln('fence',[(6,13),(6,-3)]);s.ps('board',[(-19,-6,1.57)]);s.pt('swing',10,-10);s.pt('seesaw',-14,-10,.3);s.way([(0,-16),(-5,-9),(-10,-4)],2);s.tr('round',(-20,13),(20,-13),(1,13),z=1.7);s.edge('fence',gates=((0,'S',6),(5,'E',9)));s.tag(('学生的小船',12,13.6));s.name('桥头小学','湖尾村的孩子坐小船来。',-10,9,1)
s=_school('红岩村',(-50,60),44,34,'court_d')
if s.ok:
    s.bl([(-9,9,14,9,'flat','#d8a878'),(1,6,9,11,'flat','#c99464'),(-15,3,6,6,'flat','#e0b98c')],'跟着山坡一层一层叠起来的教室','红岩小学',1);s.bl([(14,8,6,6,'dome','#a8623f')],'学生的小窑',k='kiln');s.pt('chimney',14,8,0,.5);[s.pt('pot',9+i*1.7,-1+(j*1.6),0,.4) for i in range(6) for j in range(2)];s.ps('table',[(12,-5),(16,-5.6)]);s.pt('swing',-13,-9);s.pt('redrock',18,-12,0,.7);s.way([(0,-16),(-2,-6),(-1,0)],2);s.edge('mudwall',gates=((0,'S',7),));s.tag(('小窑',14,12.4),('晾杯子的架子',13,-2.8));s.name('红岩小学','每个学生都有一只自己捏的杯子。',-9,9,1)
s=_school('椰影岛',(40,50),34,28,'sandlot')
if s.ok:
    s.bl([(-3,5,12,12,'cone','#c9a45c')],'两个年级，一间圆教室','椰影小学',1);s.ps('mats',[(9,3)],z=.8);s.pt('swing',10,-7,.2,.8);s.pt('drift',-11,-6,.4);s.ps('shells',[(-8,-9),(-12,-2)]);s.way([(0,-13),(-1,-6),(-3,-1)],1.8);s.ps('palm',[(-13,8),(-11,2),(5,12),(14,9),(14,-3)],z=1.1);s.tag(('树下的席子',9,6.4));s.name('椰影小学','两个年级，一间教室。',-3,5,1)
s=_school('落羽村',(50,60),48,36,'meadow')
if s.ok:
    s.bl([(-6,10,30,8,'gable','#7f6a5f')],'一条长长的木屋','落羽小学',1);s.bl([(-6,4.8,30,2.8,'glass','#cfe6e2')],'看鸟的玻璃走廊',k='greenhouse');s.pt('round',10,-6,0,4);s.ps('feeder',[(1,-6),(4,-12),(17,-9),(16,-1)]);s.ps('bench',[(5,-2,.6),(13,-11.4,.3)]);s.pt('swing',-15,-8);s.pt('board',-4,-14);s.way([(0,-17),(-4,-9),(-10,0),(-10,3)],2);s.tr('round',(-21,14),(21,13),(17,9),z=1.7);s.edge('wall2',gates=((0,'S',6),));s.tag(('鸟喜欢的老树',10,-6),('看鸟的走廊',-6,2.4));s.name('落羽小学','操场上的羽毛，每人每年可以捡一根。',-6,10,1)
s=_school('盐湾',(-40,50),32,26,'court_d')
if s.ok:
    s.bl([(-6,5,11,9,'flat','#efe6d2')],'一间刷白的教室','盐湾教学点',1);s.pt('cloth_w',6,3,0,1.1);s.pt('cloth_w',6,6,0,1.1);s.pt('desks',6,4.6,0,.7);s.ps('saltheap',[(12,-7),(10,-9)],z=.4);s.pt('trough',-11,-5,.2);s.pt('seesaw',-5,-7,.3);s.way([(0,-12),(-2,-4),(-5,1)],1.8);s.edge('mudwall',gates=((0,'S',6),));s.tag(('布棚下的课桌',6,8));s.name('盐湾教学点','下午的课都搬到布棚下面上。',-6,5,1)

# ---- 石板小学, inside the old town: no room for a yard, so the yard is on the roof
s=_school('欧洲旧城区',('中环街',.4),27,19,None,evict=5,R=200,gap=.8)
if s.ok:
    s.bl([(0,0,26,17,'flat','#c9b79c')],'一楼二楼是教室，屋顶是操场','石板小学',3);s.pt('ballcourt',2.5,1.4,0,.98);s.ln('fence',[(-12.4,-8),(12.4,-8),(12.4,8),(-12.4,8),(-12.4,-8)]);s.bl([(-9.6,4,4.4,6,'hip','#a9553f')],'上屋顶的楼梯间',None,4);s.pt('taps',-9.6,-3,1.57,.6);s.pt('awning_b',0,-9);s.bikes(-10,-9.6,2);s.tag(('屋顶操场',2.5,1.4));s.name('石板小学','操场在屋顶上。',-9,-6)

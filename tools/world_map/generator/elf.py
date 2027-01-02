# 精灵森林: the pool under the roots, the houses in the trees, and what the elves live from (exec'd in places.py)
exec(open('/tmp/h/roots.py').read())
P=PL['精灵森林']=Place('精灵森林',330,430)
P.gate('E',420,60);P.gate('N',-330,-300);P.gate('S',380,400);ELF_SKIP=[16,17,21];ELF_=[(i,q) for i,q in enumerate(tree_roots(P.x,P.y)) if i not in ELF_SKIP]
_main=unary_union([root_poly(q) for i,q in ELF_ if i%5==0]);_thin=unary_union([root_poly(q) for i,q in ELF_ if i%5]);_er=rng_(1207)
P.area('glade',blob([(-110,-20),(-60,-90),(40,-100),(110,-40),(104,50),(30,100),(-70,86)]),n='古树空地')
RES.append(Point(P.x,P.y).buffer(60));P.poi('tree','古树',0,0,'树冠铺开将近三公里，整座村子都在它下面。',3)
for i in range(12): t=i*math.pi/6+.13;P.pt('stone',86*math.cos(t),82*math.sin(t),t)
P.poi('stone','石圈',0,86)
# ---- 萤光池: a natural pool between two great roots, fed by a spring on the slope, draining to the brook in the west
_pool=blob([(24,128),(44,113),(66,119),(84,131),(100,124),(122,137),(139,156),(152,176),(147,193),(128,203),(116,218),(94,214),(78,226),(56,222),(40,232),(16,226),(4,212),(16,186),(23,160)],5)
P.area('glowpool',_pool,n='萤光池');POOL=affinity.translate(_pool,P.x,P.y);RES.append(POOL.buffer(7));P.poi('drop','萤光池',76,172,'池水晚上会发光。泉水从东边的坡上来，再从树根底下流走。',2)
P.line('rill',[(236,186),(214,196),(196,186),(176,190),(148,184)],True);P.line('rill',[(18,222),(-8,236),(-34,232),(-62,240),(-96,234),(-128,238),(-160,226),(-196,222),(-244,214)],True)
P.area('water',blob([(230,180),(238,178),(243,185),(238,192),(230,191)],4));P.poi('drop','树根泉',236,185,'精灵们喝的水都从这里打。');[P.pt('stone',236+9*math.cos(a),185+8*math.sin(a),a,.6) for a in(.2,1.3,2.5,4.6,5.6)];P.pt('barrel',246,190,0,.7)
for a,b in (((22,146),(52,158)),((14,170),(47,181)),((88,122),(92,142)),((118,134),(112,150)),((143,160),(126,166)),((8,194),(40,206)),((60,112),(64,128)),((-2,212),(28,217))):   # rootlets that drink from the pool
    m=((a[0]+b[0])/2+_er.uniform(-4,4),(a[1]+b[1])/2+_er.uniform(-4,4));P.line('rootlet',[a,m,b,(b[0]+_er.uniform(-3,3),b[1]+_er.uniform(1,4))],True)
_e=_pool.exterior
for i in range(17): q=_e.interpolate(i/17+_er.uniform(-.02,.02),normalized=True);c=_pool.representative_point();f=_er.uniform(.05,.10);P.pt('reeds',q.x+(76-q.x)*f,q.y+(172-q.y)*f,0,_er.uniform(.9,1.6)) if i not in(5,9) else None
for x,y,z in((58,140,1.3),(66,147,1),(118,176,1.4),(110,184,1),(126,184,1.1),(48,204,1.3),(58,211,1),(92,204,.9),(40,190,.9),(100,146,1)): P.pt('lily',x,y,_er.uniform(0,6),z);P.pt('lily',x+_er.uniform(-5,5),y+_er.uniform(-4,4),_er.uniform(0,6),z*.7)
for x,y in((46,134),(92,156),(124,160),(70,190),(30,212),(104,210),(140,190),(60,232),(10,170),(150,150),(86,112)): P.pt('firefly',x,y,_er.uniform(0,6),_er.uniform(.9,1.4))
for a in(.9,.13,.34,.62): q=_e.interpolate(a,normalized=True);P.pt('glowshroom',76+(q.x-76)*1.1,172+(q.y-172)*1.12)
P.area('deck',rect(92,223,15,7,.12),a=.12);P.pt('bench',88,226.5,.12);P.pt('bench',97,227.4,.12);P.pt('leaflamp',84,222);P.pt('leaflamp',101,221);P.pt('duck',74,204,.5);P.pt('duck',80,200,1)
# ---- paths: along the shore, and over the roots by wooden steps
w1=P.road('path','月光小径',[(420,60),(352,36),(304,4),(262,-28),(200,-33),(140,-28),(96,-32),(60,-36)]);w2=P.road('path',None,[(70,0),(48,52),(0,72),(-52,50),(-72,0),(-50,-52),(0,-72),(50,-52),(70,0)]);w3=P.road('path','苔径',[(-72,0),(-160,-40),(-220,-160),(-330,-300)])
w4=P.road('path','萤火小径',[(0,72),(-5,104),(-9,150),(-6,196),(-2,246),(28,249),(62,240),(92,234),(122,230),(160,243),(230,284),(300,338),(380,400)])
w5=P.road('path',None,[(-160,-40),(-228,60),(-200,176),(-120,196),(-60,178),(-8,160)]);w6=P.road('path',None,[(50,-52),(110,-150),(40,-230),(-90,-210),(-220,-160)])
w7=P.road('path','沿池小路',[(140,234),(158,212),(164,186),(158,164),(144,144),(118,122),(92,108),(66,86),(40,57)])
w8=P.road('path',None,[(110,-150),(170,-150),(236,-104),(262,-28)]);w9=P.road('path',None,[(-228,60),(-300,40),(-330,-30),(-280,-110),(-212,-140)]);w10=P.road('path',None,[(352,36),(330,84),(306,120),(270,170),(236,200),(220,262),(230,284)])
_ew=[w1,w2,w3,w4,w5,w6,w7,w8,w9,w10];_wl=unary_union([r['l'] for r in _ew]);_big=unary_union([root_poly(q) for i,q in ELF_ if i%5==0 or q[0][2]>9])
ELFBR=[(r,_big) for r in _ew]
# ---- a free spot near (x,y): clear of roots, water, paths and neighbours
_tk=[affinity.translate(ell(0,0,68,64),P.x,P.y),POOL.buffer(5)]+[l['l'].buffer(4) for l in lines if l['k']=='rill'];th=[];TH={}
for l_ in lines:
    if l_['k']=='rill': g_=l_['l'].difference(POOL.buffer(-.6));l_['l']=max(getattr(g_,'geoms',[g_]),key=lambda g:g.length)
def _sp(x,y,r,root=1.,path=2.2):
    for d in range(0,140,5):
        for a in np.arange(0,6.28,.5 if d<30 else .25):
            g=Point(P.x+x+d*math.cos(a),P.y+y+d*math.sin(a)).buffer(r)
            if _wl.distance(g)>path and not any(g.intersects(t) for t in _tk) and g.intersection(_main).area<.02*g.area*root and g.intersection(_thin).area<.12*g.area: _tk.append(g.buffer(1.5));RES.append(g);return g.centroid.x-P.x,g.centroid.y-P.y
        
    print('elf: no room',x,y,r);return x,y
_tc=['#7f9d5a','#a5905a','#6f8f7a','#9a7f9f','#b08a4f','#5f8a6a']
def treehouse(x,y,name=None,use=None,w=11,wing=None,h=3,who=None):
    a=_er.uniform(0,6.28);P.area('deck',ell(x,y,w*.5+3.6,w*.5+3.6,18));c=_er.choice(_tc);X,Y_=P.x+x,P.y+y;pr=[(X,Y_,w,w,a,'cone',c)]
    for i in range(wing if wing is not None else _er.choice((0,0,1,1,2))): q=off(X,Y_,a+i*2.2,w*.55,0);pr.append((*q,w*.55,w*.55,a,'cone',_er.choice(_tc)))
    b=bld(pr,'tree_house',name,None,h);b['use']=use or '精灵的树屋';
    if who: b['who']=who
    P.pt('crownring',x,y,_er.uniform(0,6),w/11.);q=off(x,y,a+3.6,w*.5+4.2,0);P.pt('ladder',*q,a+3.6+1.57,1.3);P.pt('leaflamp',*off(x,y,a+1.1,w*.5+3,0));th.append((x,y));return b
for i,(x,y,n) in enumerate([(150,-60,'灯草屋'),(205,-110,'织叶屋'),(170,-180,None),(60,-170,'听雨屋'),(-20,-150,None),(-130,-140,'种子阁'),(-238,-112,None),(-256,-30,None),(-260,120,'蘑菇屋'),(-130,110,None),(170,120,'星苔屋'),(230,90,None),(250,-30,None),(-60,-230,None),(-160,-210,None),(200,-230,None),(-310,70,None),(-180,-20,None),(110,-90,None),(330,-70,None),(-110,150,None),(-40,120,None),(150,270,None),(60,290,None),(-60,290,None),(320,200,None)]):
    q=_sp(x,y,9.5);treehouse(*q,n,who=['夜蕨'] if (x,y)==(-256,-30) else None);TH[n or i]=q
P.poi('home','种子阁',*TH['种子阁'],'每年挑一颗最好的种子收在这里。树上的屋子之间用吊桥相连。');P.poi('thread','织叶屋',*TH['织叶屋'],'把叶脉织成布，再做成披肩和斗篷。')
q=off(*TH['织叶屋'],1.9,13,0);P.pt('loom',*q,.3)
# ---- reading and learning
s=_sp(-180,30,17);treehouse(*s,'听叶学堂','学堂',15,2,4);q=_sp(s[0]+4,s[1]+34,12);P.area('mossbed',ell(*q,11,9.5,20,0,.06,3));P.pt('board',q[0],q[1]-8.6,0,1.2);[P.pt('stump',q[0]+r*math.cos(t),q[1]-4+r*math.sin(t),0,.26) for r in(5,8.4) for t in np.linspace(.35,2.8,4 if r==5 else 6)]
P.poi('school','听叶学堂',*s,'孩子们坐在树桩上课，学认叶子、听水声和夜里走路。',2)
s=_sp(118,-28,17);b=treehouse(*s,'叶书阁','藏书处',14,2,5);P.poi('book','叶书阁',*s,'字写在压平的叶子上，一串一串挂着读。有一格书架总是空的，没有人愿意说原因。',2);[P.pt('bookleaf',*off(*s,t,12.5,0),t+1.57) for t in(.4,1.5,2.6,4.1)];P.pt('tableset',*off(*s,5.2,14,0),.4,.8)
# ---- exchange, kitchen, healer, mender
s=_sp(-92,128,20);P.area('mossbed',ell(*s,19,15,24,0,.07,7));C=['cloth','cloth_w','basket','pot','barrel','rug']
for i in range(8): t=i*.785+.3;q=(s[0]+13*math.cos(t),s[1]+10*math.sin(t));P.pt('stall' if i%4==0 else ['basket','tray','pot','basket','crate','barrel'][i%6],*q,t+1.57,.8)
P.pt('stump',*s,0,.5);P.pt('signpost',s[0]+17,s[1]+3,.2);P.pt('leaflamp',s[0]-15,s[1]-7);P.pt('leaflamp',s[0]+13,s[1]-10);P.poi('market','换物坪',*s,'不用钱。蘑菇换香草，故事换故事，每逢新月最热闹。',2)
for _i in range(9):                           # little blankets in a ring, each with something to swap
    _t=_i*.698+.3;_x,_y=s[0]+13.5*math.cos(_t),s[1]+10*math.sin(_t);P.pt('linen',_x,_y,_t+1.57,.8);P.pt(('basket','mushroom','fern','planter','basket','flowerbed')[_i%6],s[0]+10.2*math.cos(_t+.12),s[1]+7.2*math.sin(_t+.12),_t,.7)
s=_sp(-150,150,15);P.area('mossbed',ell(*s,14,11,22,0,.06,9));P.pt('fire',*s,0,1.5);P.pt('fire',s[0]+5,s[1]+3);[P.pt('tableset',s[0]+a,s[1]+c,r_,1.1) for a,c,r_ in((-9,-4,1.3),(9,-5,-1),(-7,7,.5),(8,8,-.4))];P.pt('logs',s[0]-1,s[1]-10,.1,.6);P.poi('bowl','大锅灶',*s,'全村一起吃晚饭。烤蕨菜、蘑菇汤和坚果饼，剩下的留给夜里走路的人。')
s=_sp(-70,-190,12);treehouse(*s,'苔药屋','看病抓药的树屋',12,1);P.poi('cross','苔药屋',*s,'用苔、树皮和花给人看病。');P.pt('planter',*off(*s,1.2,13,0),.4)
s=_sp(120,-215,12);treehouse(*s,'补物屋','修补东西的树屋',11,1);P.poi('hammer','补物屋',*s,'鞋、弓、碗和吊桥，坏了都送来这里补。这里很少有新东西。');P.pt('logs',*off(*s,2,13,0),.2,.5)
# ---- food from the forest: nothing is ploughed, nothing stands in rows
def bed(x,y,rx,ry,kind,n,ic,d,put,cnt,gap=3.2,seed=1,lv=1):
    s=_sp(x,y,max(rx,ry)*.82,3);g=ell(*s,rx,ry,24,_er.uniform(0,3),.13,seed);P.area(kind,g);RES.append(affinity.translate(g,P.x,P.y));ps=[];x0,y0,x1,y1=g.bounds
    for _ in range(cnt*30):
        if len(ps)>=cnt: break
        a=(_er.uniform(x0,x1),_er.uniform(y0,y1))
        if g.buffer(-1).contains(Point(a)) and all(math.dist(a,b)>gap for b in ps) and not _main.contains(Point(P.x+a[0],P.y+a[1])): ps.append(a);P.pt(put[len(ps)%len(put)],*a,_er.uniform(0,6),_er.uniform(.8,1.25))
    P.poi(ic,n,*s,d,lv);return s
bed(292,80,34,22,'fern','蕨菜坡','leaf','只采卷着的嫩芽，每一丛都要留下一半。',['fern'],95,2.9,2)
bed(-345,20,28,20,'fern','西蕨坡','leaf','',['fern'],60,3,6)
s=bed(-318,-70,25,19,'mossbed','蘑菇圃','tree','倒下的木头不搬走，留在阴处长蘑菇。',['mushlog','mushroom','mushroom'],40,3.7,3);[P.pt('basket',s[0]+a,s[1]+c,0) for a,c in((20,14),(23,11))]
s=bed(70,-255,23,17,'herb','香草园','leaf','薄荷、百里香和迷迭香混着长，没有一株剪得整整齐齐。',['flowerbed','fern','planter','flowerbed'],26,5,4);P.pt('bench',s[0]+18,s[1]+12,.5)
s=bed(-60,-300,44,27,'glade','坚果林','apple','榛子、核桃和野苹果。落到地上的才捡。',['round','basket','round','round','ladder','round'],30,8.5,5)
s=bed(268,-88,22,14,'herb','蜂巢坡','bee','蜂蜜一年只收一次。',['hive','flowerbed','flowerbed'],20,4.6,8)
s=bed(330,150,26,17,'herb','野茶丛','cup','叶子晒干了泡清茶。',['hedge'],30,4.2,9)
s=_sp(-205,108,12);P.area('mossbed',ell(*s,11,10,20,0,.08,4));P.pt('coop',s[0]-4,s[1]-4,.2,1.2);[P.pt('hen',s[0]+_er.uniform(-7,8),s[1]+_er.uniform(-1,8),_er.uniform(0,6),1.1) for _ in range(11)];P.poi('sheep','林鸡窝',*s,'林鸡白天自己出去找虫吃，天黑前回来。')
# ---- rope bridges: every house reaches its neighbours
_ed=[];_in={0}
while len(_in)<len(th):
    d,i,j=min((math.dist(th[i],th[j]),i,j) for i in _in for j in range(len(th)) if j not in _in);_in.add(j);_ed.append((i,j))
for i in range(len(th)):
    for j in range(i): 
        if math.dist(th[i],th[j])<62 and (i,j) not in _ed and (j,i) not in _ed and _er.random()<.4: _ed.append((i,j))
for i,j in _ed:
    a,b=th[i],th[j];d=math.dist(a,b)
    if d>118 or LineString([a,b]).distance(Point(0,0))<50: continue
    f=8.6/d;P.line('rope',[(a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f),(a[0]+(b[0]-a[0])*(1-f),a[1]+(b[1]-a[1])*(1-f))])
for _ in range(230):
    r=_er.choice(_ew)['l'];q=r.interpolate(_er.random(),normalized=True);pt('glow',q.x+_er.uniform(-14,14),q.y+_er.uniform(-14,14),_er.random(),_er.uniform(.6,1.4))
for _ in range(60): t=_er.uniform(0,6.28);P.pt('glow',_er.uniform(66,100)*math.cos(t),_er.uniform(66,90)*math.sin(t),_er.random(),1)
P.hull=affinity.translate(ell(0,0,375,325),P.x,P.y);print('tree houses',len(th))

# wild places worth the walk: each has one thing you come for, a way in, somewhere to sit (exec'd in build2.py after ponds.py)
_sg=rng_(733)
def trackto(L,c='path',w=2.2,n=None,sm=1): 
    l=LineString(smooth(L,7) if sm and len(L)>2 else L);roads.append(dict(c=c,n=n,l=l,w=w,isl=2,br=[],tn=[],fp=1));return l
def onroad(x,y,ks=('hw','rural','street','lane')): return min((r['l'].interpolate(r['l'].project(Point(x,y))) for r in roads if r['c'] in ks),key=lambda z:z.distance(Point(x,y)))
def clear9(g,ak=('water','meadow'),pk=('lily','reeds','duck','egret','goose','round')):
    areas[:]=[a for a in areas if not(a['k'] in ak and a['g'].intersects(g) and not a.get('brook') and a['g'].area<9000)];pts[:]=[p for p in pts if not(p[0] in pk and g.contains(Point(p[1],p[2])))]
def parking(x,y,a,n,ks=('car','car2','van')):
    area('asphalt',rect(x,y,n*3+3,11,a),a=a,pri=3);[pt('bay',*off(x,y,a,(i-(n-1)/2)*3,-1.5),a,1) for i in range(n)];[pt(ks[i%3],*off(x,y,a,(i-(n-1)/2)*3,-1.5),a+1.57,1) for i in range(n) if _sg.random()<.62];pt('board',*off(x,y,a,n*1.5+3,4),a);RES.append(rect(x,y,n*3+5,13,a))
# ================================================================ 芦苇滩: one water, many arms, and a walk of planks through the reeds
Z1=Polygon([(4170,9560),(4330,9470),(4420,9500),(4455,9560),(4448,9600),(4470,9680),(4440,9760),(4330,9770),(4200,9690)]);clear9(Z1)
CH=[([(4205,9606),(4240,9590),(4268,9600),(4300,9583),(4330,9560),(4362,9546)],(7,13,6,9,15)),([(4218,9612),(4232,9648),(4268,9668),(4296,9702),(4340,9706)],(8,5,9,14)),([(4378,9548),(4412,9566),(4418,9600),(4442,9622)],(12,6,9)),([(4414,9604),(4396,9640),(4404,9668),(4384,9694)],(6,5,10)),([(4300,9584),(4312,9622),(4346,9640),(4398,9640)],(5,8,5)),([(4268,9668),(4250,9702),(4222,9716)],(5,7)),([(4384,9694),(4424,9716),(4446,9742)],(9,5))]
import wl as _w3
W1=[]
for P,W in CH:
    l=LineString(smooth(P,9));n=len(l.coords);ws=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(W)),W);W1.append(_w3._band(np.array(l.coords),ws))
W1+=[wavy(Polygon(smooth(q,6,True)),7,50,i) for i,q in enumerate((((4186,9598),(4206,9584),(4236,9588),(4244,9606),(4222,9622),(4196,9618)),((4344,9530),(4372,9520),(4404,9530),(4400,9556),(4370,9562),(4348,9550)),((4326,9694),(4356,9676),(4404,9678),(4418,9700),(4390,9724),(4344,9722)),((4204,9704),(4226,9698),(4238,9716),(4220,9732),(4202,9722))))]
W1=unary_union([g.buffer(0) for g in W1]).buffer(3).buffer(-3);isl9=[wavy(ell(x,y,rx,ry,14,r),3,24,i) for i,(x,y,rx,ry,r) in enumerate(((4370,9540,8,4.5,.3),(4374,9702,13,6,.1),(4300,9594,1,1,0)))]
W1=W1.difference(unary_union(isl9[:2]))
for g in getattr(W1,'geoms',[W1]): area('water',g)
rb=wavy(Polygon(smooth([(4178,9584),(4250,9548),(4330,9502),(4410,9506),(4446,9560),(4446,9602),(4462,9680),(4430,9752),(4330,9756),(4208,9742),(4184,9660)],7,True)),16,90,4);area('reedbed',rb,pri=1.2,t='芦苇',d='冬天割，晒干了铺屋顶。春天会从割过的茬子里再长出来。');[area('reedbed',g,pri=5) for g in isl9[:2]]
q=onroad(4386,9450);p0=(q.x+18,q.y+13);parking(p0[0]-26,p0[1]+9,-.5,5);trackto([(q.x,q.y),(p0[0]-8,p0[1]+2)],'path',4,sm=0)
BW=[(p0[0]-2,p0[1]+6),(4384,9494),(4350,9510),(4316,9528),(4286,9560),(4262,9584),(4256,9620),(4286,9644),(4318,9660),(4340,9684),(4372,9664),(4406,9650),(4430,9606),(4424,9566),(4412,9524),(4384,9494)]
bw=LineString(smooth(BW,7));area('boardwalk',bw.buffer(1.15,cap_style=2));area('boardwalk',LineString([(4340,9684),(4338,9700)]).buffer(1.5,cap_style=2));area('boardwalk',rect(4338,9703,14,4,0))
bld([(4262,9572,6.4,6.4,.5,'hip','#8b6a4b')],'tower','观鸟塔',None,4)['use']='四层木梯，楼上有一架谁都可以用的望远镜';area('boardwalk',rect(4262,9572,11,11,.5));pt('bench',4300,9546,-.6);pt('bench',4344,9668,.7);area('boardwalk',rect(4427,9586,7,8,1.4));pt('bench',4427,9586,1.4)
[pt('rowboat',x,y,r,1) for x,y,r in((4330,9707,.1),(4346,9708,-.1),(4338,9709,1.5))];pt('punt',4378,9688,.4,1)
for i in range(36):                                          # the birds stand where it is shallow
    a=_sg.uniform(0,W1.length);p=W1.boundary.interpolate(a);k=_sg.choice(('egret','egret','duck','duck','goose','crane_b'));pt(k,p.x+_sg.uniform(-5,5),p.y+_sg.uniform(-5,5),_sg.uniform(0,6),1)
for cx,cy in((4364,9700),(4214,9600)): [pt('duck',cx+_sg.uniform(-14,14),cy+_sg.uniform(-7,7),_sg.uniform(0,6),1) for _ in range(9)]
area('reedcut',wavy(Polygon(smooth([(4452,9660),(4486,9652),(4500,9690),(4470,9712),(4448,9696)],6,True)),5,40,2),pri=1.6);[pt('reedstack',4462+i*9,9668+j*12+i*2,.2,.8) for i in range(4) for j in range(3) if (i+j)%4!=3];pt('person',4474,9698,1);pt('cart',4492,9700,.6)
poi('feather','芦苇滩观鸟塔',4262,9572,'候鸟春天和秋天在这里停两个星期。塔上有本子，谁看见什么鸟就写一行，最早的一行是三十年前的。',1)
for t,x,y in(('木栈道',4300,9652),('小船停靠处',4338,9716),('割过的芦苇',4474,9682),('候鸟停的浅水',4366,9712),('野鸭洲',4370,9540)): tag9(t,x,y,2.4)
RES.append(rb.buffer(2));RES.append(bw.buffer(4))
# ================================================================ 红叶林: down in the valley the leaves are darkest
q=onroad(6330,4582);parking(6352,4556,.72,7);trackto([(q.x,q.y),(6342,4566),(6350,4560)],'path',5)
bk=min((l for l in lines if l['k']=='brook'),key=lambda l:l['l'].distance(Point(6303,4309)))['l'];B9=lambda y,dx:(lambda e:(e[0]+dx,e[1]))(min((bk.interpolate(s).coords[0] for s in np.arange(0,bk.length,3)),key=lambda c:abs(c[1]-y)))
mp=trackto([(6362,4550),(6378,4520),(6388,4488),B9(4440,-34),B9(4392,-32),B9(4340,-28),B9(4306,-24),B9(4300,-10)],n='红叶溪谷步道');m2=trackto(n='红叶溪谷步道',L=[B9(4300,-10),B9(4298,12),(6336,4282),(6340,4252),B9(4222,30),B9(4200,22)]);m3=trackto(n='红叶溪谷步道',L=[(6340,4252),(6386,4262),(6420,4290),(6436,4330),(6424,4376),B9(4404,30),B9(4412,12),B9(4420,-12),B9(4432,-33)])
glade=wavy(ell(6346,4246,25,17,16,.4),6,34,6);area('leafbed',glade,pri=1.5,t='落叶坪',d='十月底，叶子厚到听不见自己的脚步声。');[pt('bench',6346+24*math.cos(a),4246+15*math.sin(a),a+1.57) for a in(.6,2.4,4.4)];pt('redmaple',6346,4246,0,2.1)
fx,fy=B9(4180,0);area('water',wavy(ell(fx,fy+6,11,8,14,.2),3,20,3));pt('fall',fx,fy-5,1.57,2.6);[pt('rocks',fx+a,fy+b,a,1.3) for a,b in((-11,-4),(11,-3),(-8,-10),(8,-11),(12,8))]
area('deck',rect(6444,4322,13,9,.4),a=.4,pri=3);pt('bench',6446,4324,.4);pt('bench',6441,4319,.4);trackto([(6436,4330),(6442,4325)])
tx_,ty_=6404,4452;area('court_d',rect(tx_,ty_,24,18,-.5),a=-.5,pri=3);bld([(tx_,ty_-2,13,9,-.5,'thatch','#8b6a4b')],'cabin','林中茶屋',None,2)['use']='只在有落叶的时候开门';[pt('tableset',tx_+a,ty_+b,a) for a,b in((-8,6),(0,8),(8,3))];pt('fire',tx_-10,ty_-3,0,.6);trackto(n='茶屋小路',L=[(tx_-9,ty_+3),B9(4448,-34)])
for r in roads:                                  # the old trail now starts where the new walk ends, instead of crossing the brook a second time
    if r['c']=='trail' and r['l'].distance(Point(6358,4196))<12 and r['l'].distance(Point(6201,4500))<6:
        e_=m2.coords[-1];r['l']=LineString([e_]+[c for c in r['l'].coords if c[1]<e_[1]-22])
for l in(mp,m2,m3):
    for s in np.arange(4,l.length-3,9): p=l.interpolate(s);a=_sg.uniform(0,6.28);pt('leaves',p.x+math.cos(a)*3.4,p.y+math.sin(a)*3.4,a,_sg.uniform(.8,1.7))
poi('leaf','红叶溪谷',B9(4306,0)[0],4306,'外圈是金色的，越往溪谷里走越红。红桥下面的水流得慢，叶子会在那里转一圈才走。',1);RES+=[glade,rect(tx_,ty_,28,22,-.5)]
for t,x,y in(('红桥',B9(4300,16)[0],4296),('落叶坪',6346,4236),('红叶瀑布',fx,fy-10),('望谷台',6444,4316),('林中茶屋',tx_,ty_-4),('停车处',6352,4552)): tag9(t,x,y,2)
# ================================================================ 石楠坡: a drove road between dry walls, and stones that face the wind
hx,hy=11290,9470;q=onroad(hx-140,hy-60)
st=[(hx+34*math.cos(a),hy+22*math.sin(a),a) for a in np.linspace(3.3,6.1,7)]
[pt('menhir',x,y,a,1.1+.25*math.sin(i*2)) for i,(x,y,a) in enumerate(st)];area('heathturf',wavy(ell(hx,hy,40,27,18),6,50,8),pri=1.3);pt('bench',hx-6,hy+6,.3);pt('chime',hx+2,hy-4,0,1.6)
try: _l=list(route([(q.x,q.y),(hx-14,hy+14)],Hq,Ct,.14,60,1.,1).coords)[1:-1]
except Exception as e: print('heath road',e);_l=[]
hp=trackto([(q.x,q.y)]+_l[::4]+[(hx-14,hy+14)],'path',2.6,'牧羊道');print('heath path',round(hp.length))
for sd in(-1,1):
    for s0 in np.arange(20,hp.length-40,64):
        s1=min(hp.length-30,s0+_sg.uniform(34,56));S=[]
        for s in np.arange(s0,s1,5): p=hp.interpolate(s);z=hp.interpolate(s+2);t=math.atan2(z.y-p.y,z.x-p.x);S.append((p.x-math.sin(t)*sd*5.5,p.y+math.cos(t)*sd*5.5))
        if len(S)>2 and LineString(S).distance(WATER)>5 and not any(LineString(S).intersects(l['l']) for l in lines if l['k'] in('brook','stream','canal','drain')) and not any(LineString(S).intersects(r['l']) for r in roads): lines.append(dict(k='lowwall',l=LineString(S)))
fd=Point(hx+66,hy+34);lines.append(dict(k='lowwall',l=LineString([(fd.x+13*math.cos(a),fd.y+10*math.sin(a)) for a in np.linspace(.35,6.0,20)])));[pt('sheep',fd.x+_sg.uniform(-8,8),fd.y+_sg.uniform(-5,5),_sg.uniform(0,6)) for _ in range(8)];[pt('sheep',hx+_sg.uniform(-90,90),hy+_sg.uniform(40,80),_sg.uniform(0,6)) for _ in range(12)];pt('hive',hx-52,hy-20);pt('hive',hx-48,hy-23,.4);pt('hive',hx-55,hy-25,.2)
poi('stone','听风石',hx,hy-6,'七块石头朝着海立着，每块都有一个洞。风从哪边来，响的就是哪一块。牧羊人靠它决定要不要收羊。',1);RES.append(Point(hx,hy).buffer(44))
for t,x,y in(('石头羊圈',fd.x,fd.y-13),('干石墙',hp.interpolate(hp.length*.5).x,hp.interpolate(hp.length*.5).y-8)): tag9(t,x,y,2.4)
# ================================================================ 野花坡: bands of colour, and a mown path that takes its time
fx9,fy9=9062,5776;R9_=[]
for i,(k,o) in enumerate((('flw_r',-78),('flw_b',-46),('flw_y',-14),('flw_w',16),('flw_p',46),('flw_r',76))):
    P=[(fx9+u,fy9+o+16*math.sin(u/52+i*.35)+.12*u) for u in range(-154,155,14)];w=15;g=Polygon([(x,y-w*(1.05+.25*math.sin(x/19+i))) for x,y in P]+[(x,y+w*(1.05+.25*math.sin(x/23+i*2))) for x,y in P][::-1]).buffer(0).intersection(wavy(ell(fx9,fy9,124,92,22),12,70,1))
    for u in getattr(g,'geoms',[g]): area(k,u,pri=1.1,t='野花',d='罂粟、矢车菊、毛茛、雏菊和鼠尾草，风把种子吹到哪里就开在哪里。')
sp=[(fx9+(13+a*5.4)*1.22*math.cos(a+.6),fy9+(13+a*5.4)*.86*math.sin(a+.6)) for a in np.arange(0,14.7,.3)]
ml=LineString(smooth(sp,4));area('mown',ml.buffer(1.6),pri=1.8);area('mown',ell(fx9+10,fy9+6,15,11,16),pri=1.8);pt('round',fx9+12,fy9+4,0,1.9);pt('swing',fx9+3,fy9+10,.2);pt('rug_r' if 0 else 'rug',fx9+18,fy9+12,.4);pt('kite',fx9+42,fy9-40,.4);[pt('bench',*sp[i],.5) for i in(9,18)]
q=onroad(fx9+60,fy9+90);e9=ml.coords[-1]
try: _l=list(route([(q.x,q.y),e9],Hq,Ct,.14,60,1.,1).coords)[1:-1]
except Exception as e: _l=[]
b9=trackto([(q.x,q.y)]+_l[::4]+[e9],'path',2.2,'野花小路');print('flower path',round(b9.length))
poi('flower','野花坡的转圈路',fx9+10,fy9+2,'割草的人每年春天割一条转圈的小路。直走三分钟就到中间，转着走要二十分钟，没有人直走。',1);RES.append(ell(fx9,fy9,126,94,22))
# ================================================================ 白桦林: letterboxes nailed to the trees
bx,by=5088,9150;q=onroad(bx,by+40);g=wavy(ell(bx,by,24,18,16),5,36,4);area('ferny',g.buffer(10),pri=1.1);area('mown',g,pri=1.3);trackto([(q.x,q.y),(q.x+6,q.y-16),(bx+4,by+16),(bx,by+4)],n='信箱小路')
_t9=[(bx+(26+5*math.sin(i*2.7))*math.cos(i*.37),by+(20+4*math.sin(i*1.9))*math.sin(i*.37)) for i in range(17)]
for i,(x,y) in enumerate(_t9):
    if abs(x-bx)<7 and y>by: continue
    pt('birch',x,y,0,_sg.uniform(.85,1.2));pt('letterbox',x+(bx-x)*.09,y+(by-y)*.09+1.6,math.atan2(by-y,bx-x),1)
bld([(bx-8,by-5,5.5,4.5,.3,'gable','#b8b2a2')],'cabin','林中邮亭',None,1)['use']='桌上有纸和铅笔，墙上没有钟';pt('bench',bx+8,by-3,.4);pt('table',bx+2,by-4,.2)
poi('mail','信箱林',bx,by,'树上钉着四十多个旧信箱。可以把信写给还没认识的人，也可以打开一个，看看有没有写给你的。',1);RES.append(g.buffer(12))
# ---- where the tea ends and the heath begins: a dry wall along the last row, with gaps to walk through
_tea=unary_union([a['g'].buffer(5) for a in areas if a['k'] in('tea','teab') and math.dist(a['g'].centroid.coords[0],(11300,9000))<1300]).buffer(6).buffer(-6);_nw=0
_hz=Polygon([(11304+756*math.cos(t),9468+450*math.sin(t)) for t in np.arange(0,6.28,.1)]).buffer(60);_bl9=unary_union([r['l'].buffer(r['w']/2+4) for r in roads if r['l'].distance(_tea)<30]+[l['l'].buffer(6) for l in lines if l['k'] in('brook','stream','canal','drain','rill') and l['l'].distance(_tea)<30]+[b['g'].buffer(4) for b in blds if b['g'].distance(_tea)<30]+[a['g'].buffer(2) for a in areas if a['k'] in('court','court_d','yard','water') and a['g'].distance(_tea)<30])
for g in getattr(_tea,'geoms',[_tea]):
    e=LineString(g.exterior.coords).intersection(_hz)
    e=e.difference(_bl9) if not e.is_empty else e
    for u in getattr(e,'geoms',[e]):
        if u.geom_type!='LineString' or u.length<30: continue
        for s in np.arange(0,u.length-12,58): lines.append(dict(k='lowwall',l=_ss(u,s,min(u.length,s+53)).simplify(.6)));_nw+=1
        for s in np.arange(8,u.length-6,21): p=u.interpolate(s);_sg.random()<.5 and pt('hedge',p.x+_sg.uniform(-2,2),p.y+_sg.uniform(2,4),_sg.uniform(0,3),_sg.uniform(.7,1.2))
print('tea walls',_nw);road_index()

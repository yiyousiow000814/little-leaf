# what lies behind the street fronts: every block of the southern towns is cut into plots that somebody uses (exec'd after facil2.py)
_bk=rng_(6006);from shapely.ops import polygonize as _pz
def _cutp(P,a,f):                                 # split P across direction a
    c=P.centroid;R=affinity.rotate(P,-math.degrees(a),origin=c);x0,y0,x1,y1=R.bounds;x=x0+(x1-x0)*f
    o=[];[o.extend(_g9(affinity.rotate(R.intersection(q),math.degrees(a),origin=c))) for q in(box(x0-1,y0-1,x,y1+1),box(x,y0-1,x1+1,y1+1))];return o
def _g9(g): return [u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>6]
def _axis(P):
    m=list(P.minimum_rotated_rectangle.exterior.coords);a,b=math.dist(m[0],m[1]),math.dist(m[1],m[2]);p,q=(m[0],m[1]) if a>=b else (m[1],m[2]);return math.atan2(q[1]-p[1],q[0]-p[0]),max(a,b),min(a,b)
def _plots(P,tgt,o):
    a,l,s=_axis(P)
    if P.area<tgt*_bk.uniform(.75,1.7) and l<s*3.4 or P.area<110: o.append((P,a,l,s));return
    for u in _cutp(P,a+_bk.uniform(-.05,.05),_bk.uniform(.36,.64)): _plots(u,tgt,o)
class Plot:
    def __init__(s,P,a,l,w): c=P.representative_point() if not P.contains(P.centroid) else P.centroid;s.P=P;s.a=a;s.l=l;s.w=w;s.x,s.y=c.x,c.y;s.I=P.buffer(-1);s.t=[]
    def at(s,u,v): return off(s.x,s.y,s.a,u*s.l,v*s.w)
    def pt(s,k,u,v,r=0,z=1,m=.9):
        q=s.at(u,v)
        if s.P.buffer(-m).contains(Point(q)) and not any(g.contains(Point(q)) for g in s.t): pt(k,*q,s.a+r,z);return 1
    def many(s,ks,n,z=(.7,1.1),m=1.2):
        for _ in range(n): s.pt(_bk.choice(ks),_bk.uniform(-.46,.46),_bk.uniform(-.46,.46),_bk.uniform(0,6.2),_bk.uniform(*z),m)
    def b(s,u,v,w,d,rf,col,k,use,h=1,r=0,tries=9):
        for i in range(tries):
            f=1-.05*i;q=s.at(u*(1-.1*i),v*(1-.1*i));g=rect(*q,w*f,d*f,s.a+r)
            if s.I.contains(g) and not any(t.intersects(g) for t in s.t) and not hits_road(g):
                B=bld([(*q,w*f,d*f,s.a+r,rf,col)],k,None,None,h);B['use']=use;s.t.append(g.buffer(.7));return B
    def g(s,k,m=.35,**kw): u=s.P.buffer(-m,join_style=2);u=max(_g9(u),key=lambda z:z.area,default=None);return area(k,u,a=s.a,**kw) if u is not None else None
    def rim(s,k,m=.3,gap=3.4):
        u=max(_g9(s.P.buffer(-m,join_style=2)),key=lambda z:z.area,default=None)
        if u is None: return
        l=u.exterior;d=_bk.uniform(0,l.length);l=LineString(l.coords).difference(l.interpolate(d).buffer(gap/2))
        for z in getattr(l,'geoms',[l]):
            if z.length>1.5: lines.append(dict(k=k,l=z))
KU=['#5a5f66','#666b70','#6e665f'];NE=PALS['neo'];U_=_bk.uniform
def p_garden(p):
    p.g('jgarden');p.many(['redmaple','pine','round','pottedtree'],int(p.P.area/70)+1,(.55,1));p.pt('toro',U_(-.2,.2),U_(-.2,.2),0,.8);p.many(['stone'],2,(.5,.9))
    if p.P.area>260 and _bk.random()<.5: w=ell(*p.at(U_(-.15,.15),0),p.l*.14,p.w*.17,16,p.a,.12,_bk.randrange(999)); (area('water',w,s=0),p.t.append(w)) if p.I.contains(w) else 0
    if _bk.random()<.3: p.b(.3,.25,5,4.4,'hip','#7a5547','machiya','院子里的小茶室')
def p_kura(p): p.g('court');p.b(U_(-.15,.15),U_(-.1,.1),U_(6,8),U_(8,11),'gable','#59606a','ware',_bk.choice(('白墙土仓，放着一家人的旧东西','土仓，冬天放味噌和酱油','土仓改成的小书房')),2,1.57*_bk.randrange(2));p.many(['crate','barrel','pottedtree'],3,(.7,1))
def p_roji(p):
    p.g('court');n=2 if p.P.area>330 else 1
    for i in range(n): p.b((i-.5*(n-1))*.5,U_(-.08,.08),min(p.l/n-3,U_(8,11)),min(p.w-3,U_(9,13)),'gable',_bk.choice(KU),'machiya',_bk.choice(('后巷里的住家，门口种着牵牛花','后巷住家，一位裁缝','后巷住家，屋檐下挂着风铃','后巷住家，养了两只猫')),1)
    p.many(['pottedtree','bike','well','bench'],3,(.7,1))
def p_veg(p): p.g('garden');p.many(['greens'],int(p.P.area/42),(.7,1));p.b(.34,.3,3.4,2.8,'gable','#8b7d68','shed','工具棚');p.many(['orange_t','round'],1,(.6,.8))
def p_bamboo(p): p.g('jgarden');p.many(['bamboo_t'],int(p.P.area/14),(.7,1.1))
def p_shrine(p): p.g('gravelc');p.b(0,-.12,4.6,4,'hip','#a34b3a','temple',_bk.choice(('街坊供的石狐狸，每个月初一换一次水','小小的石像亭，围着红布')),1);p.pt('torii',0,.3,0,.55);p.many(['toro','round','redmaple'],3,(.6,1))
def p_play(p): p.g('park');[p.pt(k,u,v,0,.9) for k,u,v in _bk.sample((('swing',-.25,0),('slide',.2,.1),('sandpit',0,-.2),('bench',.3,-.3),('seesaw',-.1,.28),('spinner',.05,.05)),4)];p.many(['round','sakura'],4,(.6,.9))
def p_park(p):
    p.g('asphalt',.2);nx=int((p.l-3)//2.8)
    for sd in((-1,1) if p.w>16 else(1,)):
        for i in range(nx):
            u=(i-(nx-1)/2)*2.8/p.l;v=sd*(p.w/2-3.2)/p.w
            if p.pt('bay',u,v,0 if sd>0 else 3.1416,1,2.6) and _bk.random()<.68: p.pt(_bk.choice(('car','car2','car','van')),u,v,1.5708*_bk.choice((-1,1)),.92,2.4)
def p_flat(p):
    p.g('court');h=_bk.choice((3,4,5,6,8,11));B=p.b(0,0,min(p.l-4,U_(16,30)),min(p.w-4,U_(10,14)),'flat',_bk.choice(NE),'tower_b',_bk.choice(('公寓，每层八户','公寓，一楼是洗衣房','公寓，顶楼晒满被子','单身宿舍，厨房共用','公寓，电梯里贴着寻猫启事')),h)
    if B: x,y,w,d,a=B['parts'][0][:5];pt('roofgear',*off(x,y,a,w*.28,0),a,.8);pt('watertank',*off(x,y,a,-w*.3,0),0,.85)
    p.many(['bike','round','flowerbed','bike'],5,(.7,1))
def p_shopb(p):
    p.g('court');n=1+(p.P.area>420)
    for i in range(n): p.b((i-.5*(n-1))*.5,U_(-.1,.1),min(p.l/n-3,U_(9,15)),min(p.w-3,U_(9,14)),'flat',_bk.choice(NE),'shop_b',_bk.choice(('楼上是录音室','三层小楼，每层一家只有八个座位的店','模型店和修表摊','棋牌室，老人从早坐到晚','漫画旧书店','舞蹈教室','小型剧场，只有四十个座位','汤面研究所，其实只有一个人')),_bk.choice((2,3,4)))
    p.many(['vending','crate','bin','bike'],4,(.8,1))
def p_pocket(p): p.g('park');p.many(['ginkgo','round'],int(p.P.area/55)+1,(.6,.95));p.many(['bench','flowerbed','vending'],3,(.8,1));p.pt('fountain',0,0,0,.6) if p.P.area>300 else 0
def p_bikes(p): p.g('court');[p.pt('bike',(-.42+i*.95/p.l),v,1.57,1) for v in(-.22,.22) for i in range(int(p.l*.84/.95))]
def p_ball(p): p.g('asphalt');p.pt('ballcourt',0,0,0,min(1,p.l/17,p.w/10)) if p.l>14 and p.w>9 else p.many(['bike'],4)
def p_yard(p): p.g('yard');p.b(.2,.1,U_(5,8),U_(4,6),'gable',_bk.choice(PALS['gas']),'shed',_bk.choice(('玻璃工的小窑','修船工具','木工房','腌鱼的小棚')));p.many(['cloth','barrel','crate','net','pottedtree','orange_t'],4,(.7,1))
def p_gard(p): p.g('garden');p.many(['round','orange_t','blooms','flowerbed'],int(p.P.area/60)+1,(.6,.9));p.pt('cloth',.1,.1,0,.9);p.b(.32,-.28,3.6,3,'gable','#8f8a80','shed','工具棚')
def p_glass(p): p.g('court');p.b(-.1,0,min(p.l-4,16),min(p.w-4,11),'gable','#a9583f','ware',_bk.choice(('玻璃吹制工坊，炉子日夜不熄','啤酒酿造间','帆布和缆绳的工坊','印刷间，还用着铅字')),2);p.many(['crate','barrel','barrow'],3,(.8,1))
def p_brew(p): p.g('court');p.b(-.08,0,min(p.l-4,18),min(p.w-4,12),'gable','#5c6167','ware',_bk.choice(('酒藏，冬天的凌晨最忙','味噌藏，木桶比人高','锻刀的工坊，现在打菜刀','纸伞工坊','蜡烛铺的后间')),2);p.many(['barrel','barrel','crate','pottedtree'],5,(.8,1.1))
MIXB={'枫林城':(300,((p_garden,28),(p_kura,18),(p_roji,30),(p_veg,12),(p_bamboo,4),(p_shrine,4),(p_play,3),(p_brew,5))),'星川':(520,((p_flat,30),(p_shopb,24),(p_park,16),(p_pocket,11),(p_bikes,6),(p_ball,4),(p_play,4),(p_shrine,2))),'灯河港':(300,((p_gard,30),(p_yard,26),(p_glass,14),(p_veg,12),(p_play,4),(p_pocket,5))),'白鹤城':(320,((p_garden,28),(p_brew,16),(p_kura,16),(p_roji,20),(p_veg,12),(p_bamboo,5),(p_shrine,3))),'鹿鸣原':(260,((p_garden,30),(p_roji,28),(p_kura,18),(p_veg,20),(p_shrine,4)))}
road_index();_alk=0
for n,(tg,mix_) in MIXB.items():
    P=PL[n];Z9=Point(P.x,P.y).buffer(1050);rr=[r for r in roads if r['c'] in('street','main','lane','hw','rural','path','steps') and r['l'].intersects(Z9)]
    B9=[g for g in _pz(unary_union([r['l'] for r in rr if r['c'] in('street','main','lane','hw')])) if 1500<g.area<60000 and Z9.contains(g)];nb=np_=0
    for g in B9:                                   # a back lane through the deep blocks, where it disturbs the fewest houses
        if WATER.intersection(g).area>.06*g.area: continue
        near=[b for b in blds if b['g'].intersects(g)];F=g.buffer(-3).difference(unary_union([b['g'].buffer(1) for b in near]+[a['g'].buffer(.4) for a in areas if a['k']!='urban' and a['g'].intersects(g)]+[q for q in RES if q.intersects(g)]))
        big=max(_g9(F.buffer(-6).buffer(6)),key=lambda z:z.area,default=None)
        if big is None or big.area<2600 or not near: continue
        a,l,s=_axis(big);c=big.centroid;best=None
        for da in(0,1.5708):
            for o in np.arange(-s*.35,s*.36,3):
                q=off(c.x,c.y,a+da,0,o);L=LineString([off(*q,a+da,-400,0),off(*q,a+da,400,0)]).intersection(g);L=min(getattr(L,'geoms',[L]),key=lambda z:z.distance(Point(q)))
                if L.geom_type!='LineString' or L.length<40: continue
                h=[b for b in near if b['g'].intersects(L.buffer(2.1))]
                if any(b['n'] or b.get('who') or b.get('public') for b in h) or any(x.intersects(L.buffer(1.6)) for x in RES if x.intersects(g)): continue
                w=(len(h)*3+abs(o)*.03+(1.5 if da else 0))
                if best is None or w<best[0]: best=(w,L,h)
        if best is None or len(best[2])>4: continue
        for b in best[2]:                          # the houses in the way go, with their plots
            i=next(i for i,z in enumerate(blds) if z is b);del blds[i]
            areas[:]=[z for z in areas if not (z['k'] in('court','jgarden','garden','yard') and z['g'].area<900 and z['g'].distance(b['g'])<.6 and z['g'].intersects(best[1].buffer(2)))]
        c=list(best[1].coords);m=best[1];co=[m.interpolate(t,normalized=True) for t in np.linspace(0,1,7)];w_=[0,.4,1.1,-.5,-1,.3,0];t=math.atan2(c[-1][1]-c[0][1],c[-1][0]-c[0][0]);roads.append(dict(c='lane',n=None,l=LineString(smooth([off(p.x,p.y,t,0,v) for p,v in zip(co,w_)],5)),w=2.8,isl=2,fp=1,br=[],tn=[]));_alk+=1
    road_index();T1=STRtree([b['g'] for b in blds]);A1=[a for a in areas if a['k']!='urban' and a['g'].intersects(Z9)];T2=STRtree([a['g'] for a in A1]);R1=[r['l'].buffer(r['w']/2+.9) for r in roads if r['l'].intersects(Z9)];T3_=STRtree(R1);RS=[q for q in RES if q.intersects(Z9)]
    HL=P.hull if n!='鹿鸣原' else None
    for g in B9:
        if WATER.intersection(g).area>.06*g.area: continue
        F=g.difference(unary_union([blds[i]['g'].buffer(.9,join_style=2) for i in T1.query(g)]+[A1[i]['g'].buffer(.3) for i in T2.query(g)]+[R1[i] for i in T3_.query(g)]+[q for q in RS if q.intersects(g)]))
        F=F.buffer(-2.6,join_style=2).buffer(2.6,join_style=2)
        for u in _g9(F):
            if u.area<90: continue
            if n in('白鹤城','枫林城') and u.area>9000: continue
            o=[];_plots(u.simplify(.3),tg*(1.6 if n=='星川' and _bk.random()<.3 else 1),o);nb+=1
            for q in o:
                p=Plot(*q)
                if p.P.area<45 or p.w<4: continue
                f=_bk.choices([m for m,_ in mix_],[w for _,w in mix_])[0]
                if f is p_flat and (p.w<15 or p.l<20): f=p_shopb if p.w>11 else p_pocket
                if f in(p_park,p_glass,p_brew) and p.w<11: f=mix_[0][0] if n!='星川' else p_bikes
                if f is p_shopb and p.w<11: f=p_pocket
                f(p);np_+=1
                if f in(p_garden,p_shrine): p.rim('whitewall' if _bk.random()<.45 else 'fence')
                elif f in(p_veg,p_gard,p_kura,p_roji,p_yard,p_play,p_ball,p_brew): p.rim(_bk.choice(('fence','fence','lowwall')))
    print('backs',n,len(B9),'blocks',np_,'plots')
print('back lanes',_alk)

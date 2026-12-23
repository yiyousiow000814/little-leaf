# what each village lives from: its yards, ponds, kilns, racks and boats (exec'd in build2.py after the lanes, before the houses)
road_index();_vr=rng_(610);VRES=len(RES)
def wayto(x,y,r=420,w=2.6):                  # short way from a yard to the nearest street
    p=Point(x,y);q=min((g['l'].interpolate(g['l'].project(p)) for g in roads if g['c'] in('hw','rural','lane','street')),key=lambda z:z.distance(p));d=q.distance(p)
    if d<4: return
    l=LineString([(q.x,q.y),(x,y)])
    if WP.intersects(l) or d>90:
        try: l=route([(q.x,q.y),(x,y)],Hq,Ct,.12,60,1.,1);l=LineString([(q.x,q.y)]+list(l.coords)[1:-1]+[(x,y)])
        except Exception: pass
    if d<r and LAND.contains(l): roads.append(dict(c='path',n=None,l=l,w=w,isl=2,br=[],tn=[]))
class Y:
    """a free plot near (u,v) of village n; call it to turn plot metres into map metres"""
    def __init__(s,n,u,v,w,d,kind=None,R=260,sm=.3,a=None,way=1,shape=None,side=None,pad=3):
        V=VL[n];f=V['flip'];X,Y_=V['loc'](u,f*v);s.ok=False;s.a=V['th'] if a is None else a
        for R,sm in((R,sm),(max(R*1.8,220),sm+.14)):
          if s.ok: break
          c=sorted(((X+i*8,Y_+j*8) for i in range(-int(R)//8,int(R)//8+1) for j in range(-int(R)//8,int(R)//8+1)),key=lambda q:math.dist(q,(X,Y_)))
          for q in c:
            if math.dist(q,(X,Y_))>R: break
            if slp(*q)>sm or not LP.contains(Point(q)): continue
            g=rect(*q,w+2*pad,d+2*pad,s.a)
            if blocked(g,sm) or OCC.hit(g): continue
            s.ok=True;s.x,s.y=q;break
        if not s.ok: print('NO ROOM',n,u,v,w,d);s.x,s.y=-9e3,-9e3;return
        s.w,s.d=w,d;s.g=rect(s.x,s.y,w,d,s.a) if shape is None else affinity.translate(shape,s.x,s.y);RES.append(g)
        if kind: area(kind,s.g,a=s.a)
        if way: 
            e=min(((s(a_,b_)) for a_,b_ in((0,-d/2),(0,d/2),(-w/2,0),(w/2,0))),key=lambda q:min(g['l'].distance(Point(q)) for g in roads if g['c'] in('hw','rural','lane','street')));wayto(*e)
        road_index()
    def __call__(s,a,b): return off(s.x,s.y,s.a,a,b)
    def pt(s,k,a,b,r=0,z=1): 
        if s.ok: pt(k,*s(a,b),s.a+r,z)
    def grid(s,k,nx,ny,dx,dy,r=0,z=1,j=0,x0=0,y0=0): [s.pt(k,x0+(i-(nx-1)/2)*dx+_vr.uniform(-j,j),y0+(q-(ny-1)/2)*dy+_vr.uniform(-j,j),r,z*_vr.uniform(1-j*.1,1+j*.1)) for i in range(nx) for q in range(ny)]
    def b(s,a,b,w,d,roof='gable',col='#a57c55',k='barn',use=None,n=None,r=0,h=1):
        if s.ok: q=bld([(*s(a,b),w,d,s.a+r,roof,col)],k,n,None,h);use and q.__setitem__('use',use);return q
    def ar(s,k,g,**kw):
        if s.ok: area(k,affinity.translate(affinity.rotate(g,math.degrees(s.a),origin=(0,0)),s.x,s.y),**kw)
    def box(s,k,a,b,wd_,dp_,**kw):
        if s.ok: area(k,rect(*s(a,b),wd_,dp_,s.a),a=s.a,**kw)
    def fence(s,m=0,k='fence',gate=1):
        if s.ok: w,d=s.w/2+m,s.d/2+m;lines.append(dict(k=k,l=LineString([s(-4,-d),s(-w,-d),s(-w,d),s(w,d),s(w,-d),s(4,-d)])))
    def poi(s,ic,n,d='',a=0,b=0,lv=1): s.ok and poi(ic,n,*s(a,b),d,lv)
def pond(n,u,v,rx,ry,seed=1,**k): 
    y=Y(n,u,v,rx*2,ry*2,None,shape=None,sm=k.pop('sm',.24),way=0,**k);y.ar('water',ell(0,0,rx,ry,18,0,.09,seed));return y
def seaside(n):                              # frame at the harbour: b>0 is out at sea
    x,y,ux,uy=VL[n]['sea'];t=math.atan2(uy,ux)-math.pi/2
    def f(a,b): return off(x,y,t,a,b)
    f.a=t;f.wet=lambda a,b,r=8: not landb(4).intersects(Point(f(a,b)).buffer(r));f.dry=lambda a,b,r=8: LP.contains(Point(f(a,b)).buffer(r));return f
def shore(n,k,step,back,z=1,r0=0,lo=-260,hi=260,j=1): # a row of things along the beach
    c=0;x,y,ux,uy=VL[n]['sea'];b=min((g for g in coast_),key=lambda g:g.distance(Point(x,y)));s0=b.project(Point(x,y));s=lo
    while s<hi:
        e=b.interpolate((s0+s)%b.length);g=b.interpolate((s0+s+4)%b.length);t=math.atan2(g.y-e.y,g.x-e.x)
        for sd in(1,-1):
            q=(e.x-math.sin(t)*sd*back,e.y+math.cos(t)*sd*back)
            if landb(-6).contains(Point(q)) and not blocked(Point(q).buffer(3),.6): pt(k,*q,t+r0,z*_vr.uniform(1-.15*j,1+.15*j));c+=1;break
        s+=step*_vr.uniform(1-.3*j,1+.3*j)
    return c
coast_=[g.exterior for g in LAND.geoms];_cl=lambda *c:[_vr.choice(c)]
# ---- 麦丘: windmill on a round green, threshing floors, the communal granary
v=Y('麦丘',0,66,76,52,'park',R=70,way=0);v.b(0,-2,11,11,'cone','#e9e0cc','house','磨面的风车',None,h=4);v.pt('windmill',0,-2,0,2);v.grid('round',2,2,60,38,0,1.1);v.pt('well',22,12);v.pt('bench',12,8);v.pt('bench',-14,8)
for i,(u,w_) in enumerate(((-190,-60),(170,-70),(150,150))):
    v=Y('麦丘',u,w_,58,40,'court_d');v.ar('fallow' if 0 else 'spot',ell(0,0,13,13));v.grid('hay',5,1,8,1,0,1,1,0,-14);v.b(-20,12,14,9,'gable','#a57c55','barn','谷仓');v.b(20,12,8,8,'cone','#a9b2b5','silo','粮仓',h=2);v.pt('barrow',6,10,.5)
# ---- 半山驿: inn yards and stables behind the street, horse paddocks
for i,u in enumerate((-110,10,120)):
    v=Y('半山驿',u,-46,50,42,'yard',R=90);c=['#8b6a4b','#93744f','#7a5b42'][i];v.b(-19,0,9,38,'gable',c,'barn','马厩');v.b(4,15,34,9,'gable',c,'cabin','客栈');v.b(19,-4,9,26,'gable',c,'barn','马厩');v.pt('well',0,-4);v.grid('horse',3,1,7,0,1.2,1,1,0,-13);v.pt('cart',-8,4,.4);v.pt('hay',9,2)
for u,w_ in((-150,130),(20,130)):
    v=Y('半山驿',u,w_,110,64,'pasture');v.fence();v.grid('horse',4,2,24,26,.8,1,8);v.pt('trough',-40,-20);v.b(40,-22,12,8,'gable','#7a5b42','barn','马棚')
# ---- 渡口村: a cable ferry between two landings, fishing nets, warehouses by the water
_L=VL['渡口村'];_q=WATER.boundary;_p=min((g.interpolate(g.project(Point(_L['x'],_L['y']))) for g in _q.geoms),key=lambda z:z.distance(Point(_L['x'],_L['y'])));_d=math.dist((_p.x,_p.y),(_L['x'],_L['y']));_u=((_p.x-_L['x'])/_d,(_p.y-_L['y'])/_d)
k=10
while WP.contains(Point(_p.x+_u[0]*k,_p.y+_u[1]*k)) and k<200: k+=2
_e=(_p.x+_u[0]*k,_p.y+_u[1]*k);_t=math.atan2(_u[1],_u[0]);area('pier',rect(*off(_p.x,_p.y,_t,4,0),12,8,_t));area('pier',rect(*off(*_e,_t,-4,0),12,8,_t));lines.append(dict(k='rope2',l=LineString([off(_p.x,_p.y,_t,-2,3),off(*_e,_t,2,3)])));pt('raftboat',*off(_p.x,_p.y,_t,k*.45,0),_t)
_x=off(*_e,_t,26,0);bld([(*off(*_e,_t,22,12),11,8,_t,'gable','#c0704f')],'house')['use']='对岸的候船屋';wayto(*off(*_e,_t,3,0),700,3)
for i,(u,w_) in enumerate(((-90,34),(10,40),(100,36))): v=Y('渡口村',u,w_,30,18,'yard',R=120);v.b(-5,0,15,11,'gable','#a86a55','ware','货栈');v.pt('crate',8,-3);v.pt('barrel',11,2);v.pt('net',7,5)
# ---- 东岔口: the market square in the fork
v=Y('东岔口',0,34,92,44,'plaza',R=60,way=0);[v.pt('stall',-34+i*11.5,-11+j*20,0,1.2) for i in range(7) for j in range(2) if(i,j)not in((3,0),(3,1))];v.pt('fountain',0,-1);v.pt('cart',-40,2,1);v.pt('cart',39,1,.2);v.grid('crate',6,1,9,1,0,1,1,0,3);v.poi('market','岔口集',"三条路上的人都在这里换东西，每逢五号最热闹。",0,-6)
v=Y('东岔口',100,-60,64,46,'yard');v.b(-20,-10,20,16,'hip','#b0705a','house','车马店');v.grid('cart',4,2,9,11,1.57,1,0,12,4);v.pt('horse',-6,12);v.pt('horse',-12,14)
v=Y('东岔口',-130,20,50,34,'yard');v.b(0,-6,30,14,'gable','#8f9aa0','ware','集货仓');v.grid('crate',6,1,5,0,0,1,1,0,9)
# ---- 风沙驿: a walled caravan court, camel lines, rows of trees against the sand
v=Y('风沙驿',0,50,74,56,'court_d',R=80,way=1,a=VL['风沙驿']['th'])
for a_,b_,w_,d_ in((0,-24,70,8),(0,24,70,8),(-32,0,8,40),(32,0,8,40)): v.b(a_,b_,w_ if abs(a_)<1 else w_,d_,'flat','#d8bd8a','adobe','驼队客栈的房间')
v.pt('well',0,0);v.grid('camel',4,2,9,16,0,1.1,1);v.grid('palm',2,2,40,22,0,.9);v.pt('fire',10,2)
for i in range(3): v=Y('风沙驿',-150+i*150,-70-i*8,110,9,None,way=0,sm=.4);v.grid('round',14,2,7.6,5,0,.9,.8)
v=Y('风沙驿',140,60,46,34,'court_d');v.grid('tent',3,2,13,14,0,1.4,1);v.grid('camel',4,1,9,1,1,1,1,0,0)
# ---- 南麦村: great barns round a pond, straw stacks
v=pond('南麦村',-60,70,30,19,3);v.grid('goose',5,2,8,8,0,1,3)
for i,(u,w_) in enumerate(((-60,130),(80,-70),(-90,-60),(100,150))):
    v=Y('南麦村',u,w_,66,46,'court_d');v.b(-18,-8,26,15,'gable',['#a9553f','#8f4a36'][i%2],'barn','大谷仓',h=2);v.b(14,-12,9,9,'cone','#a9b2b5','silo','粮仓',h=2);v.b(25,-12,9,9,'cone','#a9b2b5','silo','粮仓',h=2);v.grid('hay',6,2,7,7,0,1,1,8,12);v.pt('cart',-20,12,.2)
# ---- 盐田村: sea-water pans on the shore, salt heaps
_h=hc['盐田村'];_b=min(coast_,key=lambda g:g.distance(Point(_h)));_best=None
for i in range(0,int(_b.length),40):
    e=_b.interpolate(i);dd=math.dist((e.x,e.y),_h)
    if dd>2300: continue
    g=_b.interpolate((i+20)%_b.length);t=math.atan2(g.y-e.y,g.x-e.x)
    for sd in(1,-1):
        c=off(e.x,e.y,t,0,sd*112);R_g=rect(*c,330,170,t);qs=[off(*c,t,a,b) for a in(-150,-75,0,75,150) for b in(-70,0,70)]
        if not LP.contains(R_g.buffer(-8)) or WP.intersects(R_g) or any(r['l'].intersects(R_g) for r in roads+rails) or any(p.hull.intersects(R_g) for p in PL.values()): continue
        sc=dd/2300+max(slp(*q) for q in qs)*4+abs(max(hz(*q) for q in qs))/40
        if _best is None or sc<_best[0]: _best=(sc,c,t,sd)
if _best:
    _,c,t,sd=_best;RES.append(rect(*c,350,190,t));SALT=(c,t);print('salt pans at',[round(z/9) for z in c],round(_best[0],2))
#cut     for i in range(9):
#cut         for j in range(5):
#cut             if (i,j)==(4,2): continue
#cut             q=off(*c,t,(i-4)*35,(j-2)*31);area('saltpan' if (i+j)%4 else 'saltcrust',rect(*q,32,28,t),a=t)
#cut             if (i+j)%2==0: [pt('saltheap',*off(*q,t,-11+u*7,8),0,_vr.uniform(.8,1.2)) for u in range(4)]
#cut     area('water',rect(*off(*c,t,0,-sd*83),318,4,t));q=off(*c,t,0,0);bld([(*q,20,13,t,'gable','#e7e2d3')],'ware')['use']='收盐的棚子';pt('barrow',*off(*q,t,14,6),1);poi('salt','盐田',*off(*c,t,0,14),'海水晒干以后留下一层白盐，要用木耙慢慢推成堆。',2)
#cut     for i in range(3): pt('windmill',*off(*c,t,(-140,-52,84)[i],sd*(82,85,81)[i]),(.2,.7,1.1)[i],(1.1,.9,1.2)[i])
#cut     wayto(*off(*c,t,0,sd*79),2600,3.6)
v=Y('盐田村',110,50,56,34,'court');v.b(-14,-6,20,13,'gable','#e7e2d3','ware','存盐的仓');v.grid('saltheap',4,2,7,8,0,1.2,1,13,6)
# ---- 西湾村: slipways with hulls on them, timber
x,y,_,_=VL['西湾村']['sea'];_b=min(coast_,key=lambda g:g.distance(Point(x,y)));_s=_b.project(Point(x,y));k=0
for d in sorted(range(-420,421,14),key=abs):
    e=_b.interpolate((_s+d)%_b.length);g=_b.interpolate((_s+d+16)%_b.length);h_=_b.interpolate((_s+d-16)%_b.length);t=math.atan2(g.y-h_.y,g.x-h_.x)
    for sd in(1,-1):
        q=off(e.x,e.y,t,0,-sd*22);w_=off(e.x,e.y,t,0,sd*14);R_g=rect(*q,20,50,t)
        if k<5 and LAND.contains(Point(q)) and not LAND.contains(Point(w_)) and not blocked(rect(*off(e.x,e.y,t,0,-sd*30),20,38,t),.5) and not OCC.hit(R_g) and not any(a_['k']=='pier' and a_['g'].distance(R_g)<9 for a_ in areas):
            area('deck',rect(*off(e.x,e.y,t,0,-sd*18),12,62,t),a=t);pt('hull',*off(e.x,e.y,t,0,-sd*26),t-sd*1.57+3.1416,[1.4,1.05,1.25,.85,1.15][k]);RES.append(R_g.buffer(4));k+=1;break
print('slipways',k)
for u in(-80,40): v=Y('西湾村',u,70,46,30,'yard');v.b(-10,-5,22,14,'gable','#5f93ab','ware','造船的棚子');v.pt('logs',14,-6);v.pt('logs',14,4);v.pt('barrel',4,8);v.pt('barrel',7,9)
# ---- 石滩: a shingle beach, driftwood, shell middens, rock pools
print('pebbles',shore('石滩','pebbles',7,9,1.2,lo=-420,hi=420),shore('石滩','pebbles',9,18,1,lo=-420,hi=420),shore('石滩','drift',55,16,1,lo=-400,hi=400))
f=seaside('石滩')
for i in range(16): 
    a,b=_vr.uniform(-260,260),_vr.uniform(4,34)
    if f.wet(a,b,4): pt('stone',*f(a,b),_vr.uniform(0,6),_vr.uniform(.8,1.9))
v=Y('石滩',90,-40,34,24,'shingle');v.grid('shells',4,2,7,8,0,1.2,1);v.b(0,-8,9,6,'gable','#87b3bf','shed','挑贝壳的棚子')
# ---- 北角渔港: a breakwater round the fleet, fish market, nets and racks
f=seaside('北角渔港');_m=[f(-150,8),f(-150,70),f(-110,128),(f(-20,150)),f(60,140)]
if all(not LAND.contains(Point(q)) for q in _m[2:]): area('mole',LineString(smooth(_m,8)).buffer(4.5));pt('lamp',*_m[-1],0,2);bld([(*_m[-1],5,5,0,'cone','#c0453a')],'tower',None,None,3)['use']='港口的灯'
for i in range(5):
    for j in range(3):
        q=(-96+i*34+_vr.uniform(-10,10),52+j*24+_vr.uniform(-7,7));
        if _vr.random()<.2: continue
        if f.wet(*q,9): pt('boat',*f(*q),f.a+_vr.uniform(-.3,.3)+(j%2)*3.1,_vr.uniform(1.1,1.7))
v=Y('北角渔港',0,-40,60,34,'court',R=160);v.b(0,-6,40,14,'gable','#5f93ab','ware','鱼市大棚');v.grid('crate',8,1,5.5,0,0,1,1,0,8);v.pt('barrel',-24,8)
for u in(-150,130): v=Y('北角渔港',u,-50,48,30,'shingle');v.grid('net',4,2,11,13,0,1.2,1)
# ---- 雾松哨: a stockade with a tall watch-tower, log stacks, a beacon
v=Y('雾松哨',0,58,46,40,'yard',R=60,way=0);v.fence(2,'wall2');v.b(0,-4,10,10,'hip','#7a5b42','tower','高瞭望塔',h=6);v.pt('fire',12,9,0,1.4);v.pt('bench',8,14);v.pt('logs',-13,10);v.pt('flag',5,-12)
v=Y('雾松哨',110,60,54,30,'yard');v.grid('logs',4,2,11,12);v.b(20,-9,10,8,'gable','#8b6a4b','cabin','护林人的工具房')
v=Y('雾松哨',-120,50,30,24,'yard');v.b(0,0,12,9,'gable','#6f8a5a','cabin','敲钟的小屋');v.pt('glow',9,7)
# ---- 极光湾: glass domes for looking up, a warm pool, ice fishing jetty
v=Y('极光湾',-40,-70,120,60,None,R=300);v.ar('saltcrust',ell(0,0,62,31,26,0,.12,4));[v.b(-46+i*18.5,-12+(i%2)*20,9,9,'dome','#bfe0e4','cabin','看极光的玻璃圆屋') for i in range(6)];v.grid('lamp',7,1,18,0,0,1,0,0,2)
v=Y('极光湾',60,-50,40,30,None,R=300);v.ar('hotspring',ell(0,0,12,8,18,.3,.08,2));v.pt('steam',-3,0);v.pt('steam',5,2);v.b(0,-12,14,7,'gable','#f1f5f7','cabin','更衣的小屋')
v=Y('极光湾',-150,-40,44,30,'court');v.grid('sled',3,2,10,9,.3);v.b(-12,8,14,8,'gable','#dfe8ee','cabin','雪橇棚');v.grid('dog',4,1,5,0,0,1,1,8,9)
# ---- 桥头村: orchards, bee-hives, cider press
v=Y('桥头村',10,-46,56,36,'yard',R=150);v.b(-12,-4,22,13,'gable','#a9553f','ware','榨苹果汁的作坊');v.grid('barrel',5,3,3.6,4,0,1,0,13,2);v.pt('cart',12,-11,.3)
for u,w_ in((-120,40),(120,60)):
    v=Y('桥头村',u,w_,80,56,'meadow');v.grid('hive',6,3,11,12,0,1.1,1);v.pt('round',34,-20);v.pt('round',-34,20);v.poi('leaf','蜂箱园','果树开花的时候，蜂蜜是淡黄色的。') if u<0 else None
# ---- 红岩村: long kilns climbing the slope, clay pits, pots drying in the sun
for i,(u,w_) in enumerate(((-150,-60),(-30,-80),(90,-70))):
    v=Y('红岩村',u,w_,62,34,'court_d',sm=.45);[v.b(-22+j*9,-7,9.6,7,'round' if 0 else 'dome','#a9553f','kiln','顺坡而上的龙窑',h=1) for j in range(5)];v.pt('chimney',24,-7);v.grid('pot',9,3,5.5,4.2,0,1,.6,0,8)
v=Y('红岩村',160,40,70,48,None,sm=.45);[v.ar('quarry2' if j%2 else 'quarry',ell(j*2,0,30-j*8,20-j*5,22,.2,.08,j)) for j in range(3)];v.pt('barrow',10,6);v.b(27,-18,9,7,'flat','#d8bd8a','shed','挖陶土的棚子')
# ---- 东望港: lamp-oil tanks, a cliff stair, oyster rafts in the sheltered lagoon
v=Y('东望港',-20,60,60,36,'court',R=280);[v.b(-20+j*13,-6,10,10,'round' if 0 else 'cone','#8f9aa0','silo','存灯油的罐子',h=2) for j in range(3)];v.b(20,-6,14,11,'gable','#5f93ab','ware','装灯油的作坊');v.grid('barrel',9,2,4,4,0,1,.4,0,9)

# ---- 盐湾: sailing boats that trade along the desert, a loading place, salt flats
f=seaside('盐湾')
for i in range(7):
    q=(-90+i*30+_vr.uniform(-9,9),60+_vr.uniform(0,58))
    if f.wet(*q,10): pt('dhow',*f(*q),f.a+.5+_vr.uniform(-.2,.2),1.3)
v=Y('盐湾',-60,-50,66,40,'court_d',R=240);v.grid('camel',5,2,10,12,.2,1.1,1.5,-6,-4);v.grid('crate',6,1,5,0,0,1,1,0,14);v.b(24,-8,12,16,'flat','#d8bd8a','ware','骆驼卸货的仓')
#cut v=Y('盐湾',80,-60,130,80,None,R=420,sm=.25);v.ar('saltcrust',ell(0,0,60,34,26,.2,.14,5));v.ar('water',ell(-12,4,17,9,20,.4,.2,6));v.ar('water',ell(20,-6,9,5,16,.1,.2,8));[v.pt('saltheap',28+i*5,12-i*2) for i in range(4)];v.poi('salt','干盐滩','雨后会积一层很浅的水，能照见整片天。')
# ---- 松林牧场: dairy, milking yard, hay, paddocks come from land_use.py
v=Y('松林牧场',90,30,84,54,'yard');v.b(-18,-10,40,16,'gable','#a9553f','barn','挤奶的大牛棚',h=2);v.b(20,-14,10,10,'cone','#a9b2b5','silo','青贮塔',h=3);v.b(26,8,16,12,'gable','#e7e2d3','ware','做奶酪的房子');v.grid('cow',5,2,9,8,.4,1,2,-14,12);v.grid('churn',5,1,2.6,0,0,1,0,24,-2)
v=Y('松林牧场',-70,40,60,40,'yard');v.b(-12,-6,26,13,'gable','#8b6a4b','barn','羊舍');v.grid('sheep',7,3,6,6,0,1,2,8,10);v.pt('hay',20,-10);v.pt('hay',24,-7)
# ---- 湖尾村: houses on stilts over the water, reed boats, reed bundles drying
_h=hc['湖尾村'];_w=min((g for g in WATER.boundary.geoms),key=lambda g:g.distance(Point(_h)));_s=_w.project(Point(_h));_c=0;_st=[]
for s in range(-420,421,15):
    e=_w.interpolate((_s+s)%_w.length);g=_w.interpolate((_s+s+5)%_w.length);t=math.atan2(g.y-e.y,g.x-e.x)
    for sd in(1,-1):
        q=off(e.x,e.y,t,0,sd*9)
        if WP.contains(Point(q).buffer(7)) and not hits_road(Point(q).buffer(12)) and _c<14 and LP.contains(Point(off(e.x,e.y,t,0,-sd*8))):
            if _c and _vr.random()<.22: break                     # gaps where the reeds come through
            w_,d_=_vr.choice(((8,7),(10,8),(12,8),(7,7)));o_=_vr.uniform(4,15);t2=t+_vr.uniform(-.28,.28);c_=off(e.x,e.y,t,_vr.uniform(-4,4),sd*(o_+5))
            if not WP.contains(rect(*c_,w_+6,d_+7,t2)) or any(math.dist(c_,z)<17 for z in _st): break
            area('deck',rect(*off(*c_,t2,_vr.uniform(-1.5,1.5),sd*2),w_+4.5,d_+5,t2),a=t2);b=bld([(*c_,w_,d_,t2,'thatch',_vr.choice(('#a57c55','#b99a5e','#8b6a4b')))],'cabin');b['use']='水上的木屋';area('pier',LineString([off(e.x,e.y,t,0,-sd*4),off(*c_,t2,0,-sd*d_*.4)]).buffer(.9,cap_style=2))
            if _vr.random()<.6: pt('boat',*off(*c_,t2,(w_/2+4.5)*_vr.choice((-1,1)),sd*3),t2+1.57+_vr.uniform(-.3,.3),_vr.uniform(.45,.75))
            if _vr.random()<.4: pt('net',*off(*c_,t2,0,sd*(d_/2+3)),t2,.55)
            if _st and 17<=math.dist(c_,_st[-1])<27 and _vr.random()<.6: area('pier',LineString([c_,_st[-1]]).buffer(.8,cap_style=2))
            _st.append(c_);_c+=1;break
print('stilt houses',_c)
for u in(-60,90): v=Y('湖尾村',u,40,46,26,'yard');v.grid('reedstack',6,2,7,10,0,1,.8);v.b(-18,-8,8,7,'gable','#6f8a5a','shed','编芦席的棚子') if u<0 else None
# ---- 雪口驿: plough garage, grit heaps, snow fences by the pass
v=Y('雪口驿',-60,46,86,48,'court');v.b(-14,-12,48,14,'gable','#c0453a','ware','停雪犁车的车库');v.grid('plow',4,1,12,0,1.57,1,0,-14,4);v.grid('saltheap',3,1,10,0,0,2.2,1,26,12);v.b(30,-12,12,10,'hip','#8f9aa0','house','路况值班室');v.pt('flag',36,-2)
v=Y('雪口驿',40,60,54,36,'yard');v.b(0,-6,24,14,'gable','#7a5b42','cabin','等雪停的旅店');v.pt('fire',-12,10);v.pt('bench',-7,10);v.pt('bench',-17,10);v.grid('logs',2,1,12,0,0,.8,0,14,11)
for i in range(4): v=Y('雪口驿',-190+i*110,120+i%2*20,70,4,None,way=0,sm=.6);v.ok and lines.append(dict(k='fence',l=LineString([v(-34,0),v(34,0)])))
# ---- 椰影岛: planted palms in rows, copra drying floors, husk heaps
for u,w_ in((-130,150),(0,170),(130,150)): v=Y('椰影岛',u,w_,104,84,'palmgrove',sm=.35)
for u in(-70,60): v=Y('椰影岛',u,40,50,32,'sandlot');[v.box('copra',-15+j*15,-2,12,20) for j in range(3)];v.grid('husk',4,1,9,0,0,1,1,0,13)
v=Y('椰影岛',0,-20,56,14,None,R=120,sm=.4);v.grid('umbrella',6,1,9,0,0,1,.6)
# ---- 贝壳岛: the chapel on a white court with a shell spiral, coral garden, seaweed huts
v=Y('贝壳岛',30,30,58,48,'saltcrust',R=120);[v.pt('shells',(3+i*.52)*math.cos(i*.5),(3+i*.52)*.86*math.sin(i*.5),i,.7) for i in range(36)];v.b(0,0,4,4,'cone','#f0ead9','tower','风铃亭');v.pt('chime',4,4)
f=seaside('贝壳岛');_c=0
for i in range(90):
    q=(_vr.uniform(-330,330),_vr.uniform(30,150))
    if f.wet(*q,12) and _c<46: pt('coral',*f(*q),_vr.uniform(0,6),_vr.uniform(.8,1.7));_c+=1
print('coral',_c,shore('贝壳岛','shells',14,10,1,lo=-900,hi=900))
# ---- 南角: fields of racks where squid and fish dry in the wind
for u,w_ in((-20,-60),(-150,-50),(90,-60),(60,110)): v=Y('南角',u,w_,64,36,'shingle',R=300);v.grid('rack',6,4,9.5,8,0,1.2,.3)
v=Y('南角',-60,60,34,24,'court');v.b(0,-3,20,12,'gable','#c96f4f','ware','熏鱼的房子');v.pt('chimney',7,-3,0,.7);v.pt('barrel',-8,8);v.pt('barrel',-4,8)
# ---- 落羽村: goose ponds, down-washing yard, long drying lofts
for i,(u,w_,a_,b_) in enumerate(((0,62,44,26),(-90,190,30,20),(170,140,34,22))):
    v=pond('落羽村',u,w_,a_,b_,5+i,R=200);[v.pt('goose',_vr.uniform(-a_*.8,a_*.8),_vr.uniform(-b_*.7,b_*.7),_vr.uniform(0,6)) for _ in range(12)]
    v.ok and [pt('goose',*v(math.cos(t)*(a_+6),math.sin(t)*(b_+5)),t) for t in np.arange(0,6.2,.5)]
v=Y('落羽村',60,-50,64,40,'yard');v.b(-10,-9,38,11,'gable','#c96f4f','ware','晾羽毛的长屋',h=2);v.grid('cloth_w',4,2,13,8,0,1,0,0,8);v.pt('well',26,-8)
# ---- 苔径口: moss garden, tree nursery, mushroom logs
v=Y('苔径口',-40,-60,86,60,'park',R=240);[v.ar('moss',ell(-24+i*16,(-1)**i*10,13,9,18,i,.13,i)) for i in range(4)];v.grid('stone',4,1,18,0,.4,.6,3);v.b(30,20,9,8,'hip','#6f8a5a','cabin','看苔藓的小亭');v.poi('leaf','苔庭','下过雨以后颜色最深，要脱了鞋才能走。',0,0)
v=Y('苔径口',80,60,78,52,'yard');[v.box('nursery',-24+i*24,0,20,44) for i in range(3)]
v=Y('苔径口',10,-110,50,30,'yard');v.grid('mushlog',5,3,9,8.5);v.b(18,-10,9,7,'gable','#7a5b42','shed','采蘑菇的棚子')
# ---- 潮见村: laver nets on poles in the shallows, tide-watching decks
f=seaside('潮见村');_c=0
for i in range(-9,10):
    for j in range(7):
        q=(i*24+(6 if i>0 else -6),44+j*11)
        if f.wet(*q,9) and abs(i)>1: pt('kelp',*f(*q),f.a,1);_c+=1
print('laver nets',_c)
for u in(-90,60): v=Y('潮见村',u,20,40,22,'court');v.grid('kelprack',5,2,7,8);v.b(0,-9,18,4,'flat','#6f7d86','shed','晒海苔的架子棚')
v=Y('潮见村',10,-70,40,22,'deck',R=200,sm=.4);v.grid('bench',4,1,8,0,0,1.2);v.pt('lantern',-18,-8);v.pt('lantern',18,-8);v.poi('eye','望潮台','大潮的日子，全村人都会来这里坐着。')
# ---- 染井村: dye vats, coloured cloth on long lines, washing in the stream
v=Y('染井村',0,30,72,42,'court',R=150);[v.ar(['dye1','dye2','dye3','dye4'][(i+j)%4],affinity.translate(ell(0,0,3.6,3.6,18),-27+i*9,-12+j*9.5)) for i in range(4) for j in range(3)];v.b(20,-8,24,14,'hip','#5f6b75','ware','染布的作坊');v.pt('well',10,10)
for i,(u,w_) in enumerate(((-110,30),(90,40),(-40,-60),(120,-60))): v=Y('染井村',u,w_,58,40,'park',R=260);[v.pt('cloth',-19+a*12.6,-14+b*9.4,0,1.1) for a in range(4) for b in range(4)]
v=Y('染井村',-60,110,96,13,None,R=320,sm=.24,way=0);DYE=v;v.poi('ribbon','漂布溪','刚漂好的布会顺着水慢慢展开。')
# ---- 茶坡: withering floors, the tea house beside them, trays of leaf in the sun, drying loft
for i,(u,w_) in enumerate(((-20,44),(90,40),(-120,-40))):
    v=Y('茶坡',u,w_,54,34,'court',R=260,sm=.36);v.grid('tray',8,4,5,5,0,1,.3,-6,3);v.b(21,-8,10,14,'gable','#a9553f','ware',['炒茶的灶房','收青叶的屋子','阴干茶叶的阁楼'][i],h=1+i//2);v.pt('basket',22,4);v.pt('basket',24,6);i==0 and v.poi('leaf','晒青场','刚采的叶子先在竹匾上晒一会儿，再送进制茶所。',-6,3)
for (x,y) in((10680,12470),): pass
# ==== the villages of the new land
# ---- 风草村: shearing yard, long folds, a hay barn on stone feet
v=Y('风草村',-40,40,72,48,'yard');v.b(-16,-12,34,13,'gable','#8f6a4a','barn','剪羊毛的长棚',h=2);v.b(24,-6,12,22,'gable','#b99a6a','barn','堆羊毛的仓');v.fence(1);v.grid('sheep',6,3,7,6,0,1.1,2,-8,11);v.pt('trough',24,14)
v=Y('风草村',120,-60,110,70,'pasture');v.fence();v.grid('sheep',6,3,16,18,.8,1.1,7);v.pt('trough',-40,-26);v.b(42,-24,13,8,'gable','#7a5b42','barn','夜里关羊的棚')
v=Y('风草村',-150,-70,46,34,'yard');v.grid('hay',5,2,7,8,0,1,1,0,6);v.b(0,-10,20,9,'gable','#93744f','barn','石脚草仓')
# ---- 海门村: a bridge crew's yard, a terrace that looks at the crossing
v=Y('海门村',120,30,70,44,'court');v.b(-18,-10,26,14,'gable','#7f8f99','ware','修桥队的工具房',h=2);v.b(16,-12,16,10,'flat','#c7b08a','ware','存枕木和螺栓的棚子');v.grid('logs',3,1,13,0,0,.9,0,-4,10);v.pt('crane_b',26,8);v.pt('barrel',-28,10);v.pt('barrel',-25,12)
v=Y('海门村',-90,-60,54,26,'deck',R=260,sm=.4);v.grid('bench',4,1,10,0,0,1.1);v.pt('flag',-24,-9);v.poi('eye','数车台','晴天看得见对岸的雪顶。孩子们在栏杆上刻了火车的班次。')
# ---- 青榄村: the press yard with stone mills, jars, drying mats
v=Y('青榄村',-30,46,64,46,'court_d',R=160);v.b(-14,-12,30,15,'gable','#c98f6a','ware','石磨榨油的作坊',h=2);v.b(20,-10,12,20,'gable','#d8b98c','ware','放油缸的凉屋');v.grid('pot',7,2,5,5,0,1.3,.4,-8,10);v.pt('stone',-24,6,0,1.4);v.pt('cart',22,12,.4)
v=Y('青榄村',110,60,50,32,'court_d');v.grid('mats',4,2,10,10);v.b(-14,-10,14,7,'gable','#c98f6a','shed','挑叶子的棚子');v.pt('basket',14,-9);v.pt('basket',17,-8)
v=Y('青榄村',-140,40,44,30,'park');v.pt('greattree' if 0 else 'round',0,0,0,2.4);v.grid('bench',2,2,16,12,0);v.poi('leaf','千岁榄树','树干空了，里面坐得下六个孩子，每年还是结果。')
# ---- 长滩村: nets on poles behind the beach, a smoke house, boats pulled up
v=Y('长滩村',-90,40,60,30,'shingle',R=220);v.grid('net',5,2,11,13,0,1.2,1);v.pt('barrel',26,-10)
v=Y('长滩村',70,60,52,34,'court',R=240);v.b(-10,-8,24,12,'gable','#b7664e','ware','熏鱼的长屋');v.pt('chimney',-4,-8,0,.8);v.grid('rack',4,1,9,0,0,1.1,0,2,10);v.pt('crate',18,-8);v.pt('crate',20,-6)
print('long beach',shore('长滩村','boat',38,15,.9,1.57,lo=-330,hi=330),shore('长滩村','drift',90,20,1,lo=-500,hi=500),shore('长滩村','umbrella',60,17,.9,lo=300,hi=560))
# ---- 鹭湾村: hides among the reeds, a feeding pool
v=pond('鹭湾村',-90,-50,38,22,17,R=260);[v.pt('egret',_vr.uniform(-28,28),_vr.uniform(-15,15),_vr.uniform(0,6)) for _ in range(9)];[v.pt('reeds',math.cos(t)*36,math.sin(t)*20,t) for t in np.arange(0,6.2,.42)]
v=Y('鹭湾村',80,-50,40,26,'yard',R=220);v.b(-6,-5,18,9,'gable','#6f8a7a','cabin','给受伤的鸟养伤的屋子');v.grid('coop',3,1,8,0,0,1,0,2,8);v.pt('trough',14,-4)
f=seaside('鹭湾村');_c=0
for i in range(60):
    q=(_vr.uniform(-260,260),_vr.uniform(4,26))
    if f.wet(*q,3): pt('reeds' if i%4 else 'egret',*f(*q),_vr.uniform(0,6),_vr.uniform(.9,1.5));_c+=1
print('heron bay',_c)
# ---- 南灯村: lens workshop, fig drying, white walls
v=Y('南灯村',40,-46,48,32,'court');v.b(-8,-6,20,13,'gable','#f3ead6','ware','磨镜片的作坊',h=2);v.pt('glow',12,-6);v.pt('bench',10,8);v.pt('crate',-20,8)
v=Y('南灯村',-120,50,56,34,'yard');v.grid('tray',8,3,5.4,6,0,1,.3,0,4);v.b(0,-12,16,7,'gable','#d9b48a','shed','晒无花果的棚子')
# ---- 风渡村: rope yard and boats laid up for painting
v=Y('风渡村',-60,-40,60,22,'yard',R=240);v.b(-4,-5,44,7,'gable','#6a6660','ware','搓缆绳的长廊');v.pt('barrel',22,5);v.pt('barrel',24,7);v.pt('net',-20,6)
v=Y('风渡村',70,60,52,30,'court');[v.pt('hull',-15+j*15,2,1.57,[.8,.6,.95][j]) for j in range(3)];v.b(18,-10,12,8,'hip','#5a5f66','shed','油漆房')
# ---- 枫脚村: persimmons under long eaves, charcoal kilns
v=Y('枫脚村',-30,46,50,34,'court');v.b(0,-9,40,9,'gable','#7a5547','barn','挂柿子的长檐',h=2);v.grid('tray',7,2,6,6,0,1,.3,0,7)
v=Y('枫脚村',120,-56,48,34,'yard',sm=.4);[v.b(-14+j*13,-6+j%2*5,9,9,'dome','#8a7a6c','kiln','烧炭的土窑') for j in range(3)];v.grid('logs',3,1,13,0,0,.8,1,0,11);v.pt('steam',-12,-12)
# ---- 麦笛村: a round threshing floor with a bandstand, straw figures
v=Y('麦笛村',-20,-56,64,56,'yard',R=200);v.ar('court_d',ell(0,2,23,20,26));v.b(0,2,9,9,'cone','#b7a06a','cabin','收麦那晚吹笛子的小台');[v.pt('hay',27*math.cos(t),2+24*math.sin(t),t) for t in np.arange(0,6.2,.7)];v.poi('note','麦笛场','收麦的最后一晚，全村吹同一支短曲，吹到月亮出来。')
v=Y('麦笛村',130,60,58,40,'court_d');v.b(-14,-8,24,13,'gable','#a57c55','barn','麦仓',h=2);v.b(12,-9,9,9,'cone','#a9b2b5','silo','粮仓',h=2);v.pt('wagon',10,10,.3);v.pt('barrow',-10,10)
# ---- 杉下村: cooperage, seasoning stacks
v=Y('杉下村',20,-46,60,36,'yard');v.b(-14,-7,24,13,'gable','#8b6a4b','ware','箍木桶的作坊');v.grid('barrel',6,3,4,4,0,1.1,.2,14,2);v.grid('logs',2,1,12,0,0,.9,0,-16,11)
v=Y('杉下村',-110,60,50,34,'nursery');v.b(18,-10,9,7,'gable','#6f8a5a','shed','育杉苗的棚子');v.pt('well',18,8)
# ---- 竹里村: split bamboo leaning to dry, a grove court
v=Y('竹里村',20,-46,54,36,'court');v.b(-10,-8,22,11,'hip','#6f7d5f','ware','劈竹子的作坊');v.grid('ricerack',4,1,9,0,1.57,1,0,0,9);v.pt('basket',14,-8);v.pt('basket',16,-6);v.pt('basket',13,-5)
v=Y('竹里村',-120,40,56,44,'park',R=260);v.grid('bamboo_t',7,5,7.4,8,0,1,2.6);v.poi('leaf','听竹亭','风大的日子，坐在这里像坐在海边。');v.b(0,0,7,7,'hip','#5f6b55','cabin','听竹亭')
# ---- 东角村: plum mats and jars, a small sea wall with benches
v=Y('东角村',60,46,56,34,'court');v.grid('mats',5,2,9,9,0,1,0,-4,4);v.b(4,-11,30,7,'gable','#7f6a63','ware','存梅子缸的屋子');v.grid('pot',4,1,4,0,0,1.2,.2,18,-4)
v=Y('东角村',-120,-50,46,24,'deck',R=260,sm=.4);v.grid('bench',3,1,12,0);v.pt('stele',-19,0);v.poi('eye','东角望海台','全岛最早看见太阳的地方。')
VN_=len(RES)-VRES;road_index();print('village yards',len(RES)-VRES)

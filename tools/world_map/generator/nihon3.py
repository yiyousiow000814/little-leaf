# last touches on 眠风 once every house stands: signs and roofs of the neon city, bamboo by the walls, snow, racks and pots (exec'd from final.py)
_n3=rng_(4141);_P=PL['星川'];_bT=STRtree([b['g'] for b in blds]);_cS=0
def _near(P,b,r): c=b['parts'][0];return math.dist((P.x,P.y),c[:2])<r
for r in [r for r in roads if r['n'] in('星川大街','银河大街','剧场街','唱片行街','深夜食堂街','贩卖机巷','胶片巷','电气街','二街','四街') and r['l'].distance(Point(_P.x,_P.y))<700]:
    l=r['l'];big=r['w']>9;st=11 if big else 8.5
    for sd in(-1,1):
        d=6
        while d<l.length-5:
            p=l.interpolate(d);q=l.interpolate(d+1);t=math.atan2(q.y-p.y,q.x-p.x);o=r['w']/2+(3.2 if big else 1.3);x,y=off(p.x,p.y,t,0,sd*o);D=math.dist((x,y),(_P.x-60,_P.y-100));d+=st*_n3.uniform(.8,1.5)
            if D>420 or _n3.random()<D/620: continue
            f=off(p.x,p.y,t,0,sd*(o+4));k_=[i for i in _bT.query(Point(f)) if blds[i]['g'].contains(Point(f))]
            if not k_ or min(z['l'].distance(Point(x,y))-z['w']/2 for z in roads if z is not r and z['l'].distance(Point(x,y))<14 or z is roads[0])<1: continue
            pt('neon_'+_n3.choice('abcde'),x,y,t+1.5708 if _n3.random()<.8 else t,_n3.uniform(.75,1.25));_cS+=1
for b in blds:
    if b['k'] not in('tower_b','shop_b') or b['n']: continue
    x,y,w,d,a,rf,_=b['parts'][0]
    if rf!='flat': continue
    A_=w*d;D=math.dist((x,y),(_P.x-60,_P.y-100))
    if b['h']>12 and _n3.random()<.22: pt('helipad',x,y,a,min(1,min(w,d)/15));continue
    if A_>420 and _n3.random()<.3: pt('roofgarden',*off(x,y,a,-w*.18,d*.1),a,_n3.uniform(.9,1.3))
    if A_>150: pt('roofgear',*off(x,y,a,w*.2,-d*.22),a+_n3.choice((0,1.5708)),_n3.uniform(.8,1.15))
    if _n3.random()<.45: pt('watertank',*off(x,y,a,-w*.25,-d*.26),0,_n3.uniform(.8,1.1))
    if D<260 and A_>300 and _n3.random()<.34: pt('billboard',*off(x,y,a,0,d*.5*_n3.choice((-1,1))),a,_n3.uniform(.8,1.1))
    if b['k']=='shop_b' and _n3.random()<.3: pt('ac' if 0 else 'pottedtree',*off(x,y,a,w*.3,d*.3))
print('neon signs',_cS)
# samurai gardens behind clay walls, pots on the steps of the merchants
_P=PL['白鹤城'];_c=0
for a in [a for a in areas if a['k']=='jgarden' and a.get('a') is not None and math.dist(a['g'].centroid.coords[0],(_P.x,_P.y))<620 and 250<a['g'].area<900]:
    g=a['g'].buffer(-.6)
    if g.geom_type!='Polygon' or any(r['l'].buffer(r['w']/2).intersects(g) for r in roads if r['l'].distance(g)<4): continue
    l=LineString(g.exterior.coords);near=min((r for r in roads if r['c'] in('street','lane','main')),key=lambda r:r['l'].distance(g));q=near['l'].interpolate(near['l'].project(g.centroid));e=l.interpolate(l.project(q))
    if near['l'].distance(g)>16: continue
    u=l.difference(e.buffer(2.6));u=[z for z in getattr(u,'geoms',[u]) if z.length>1.5];[lines.append(dict(k='whitewall',l=z)) for z in u];_c+=1
print('walled gardens',_c)
for n,k_,m in(('枫林城','pottedtree',.35),('白鹤城','pottedtree',.25),('灯河港','pottedtree',.2),('雾泉乡','lantern',.5)):
    P=PL[n]
    for b in blds:
        if b.get('door') and _near(P,b,900) and _n3.random()<m:
            x,y=b['door'];p=b['parts'][0];t=math.atan2(y-p[1],x-p[0]);pt(k_,*off(x,y,t,.3,_n3.choice((-1,1))*2.1),0,_n3.uniform(.7,1.1))

# the court of the great hall: one straight stone way, lanterns, old pines, deer; no path round the building
P=PL['鹿鸣原'];_q=rect(P.x,P.y-150,188,196,0)
roads[:]=[r for r in roads if r['n'] or r['l'].intersection(_q).length<12]
area('plaza',rect(P.x,P.y-104,9,84,0),a=0);area('plaza',rect(P.x,P.y-144,70,8,0),a=0)
for s_ in(-1,1):
    for i in range(6): pt('toro',P.x+s_*8.5,P.y-72-i*11,0,.95)
    for i,(u,v,k,z) in enumerate(((56,-90,'pine',1.5),(70,-120,'pine',1.2),(62,-206,'redmaple',1.4),(76,-176,'pine',1.3),(44,-222,'redmaple',1.1),(80,-226,'round',1.2),(34,-76,'round',1))): pt(k,P.x+s_*u,P.y+v+s_*4,0,z)
    pt('bench',P.x+s_*42,P.y-108,0)
bld([(P.x-66,P.y-150,9,9,0,'hip','#565b60')],'temple',None,None,3)['use']='钟楼，钟声能传到海边';bld([(P.x+68,P.y-150,14,9,0,'hip','#666b70')],'temple',None,None,1)['use']='写经的小屋'
for x,y,a in((-20,-118,1),(24,-96,3),(40,-140,5),(-48,-86,2),(16,-70,4)): pt('deer',P.x+x,P.y+y,a,1)
_rr9=[(r,r['l'].buffer(r['w']/2-.2)) for r in roads if r['c'] in('main','street','lane') and r['n'] not in('锦街市场',) and r['n']!='锦街'];_rt9=STRtree([g for _,g in _rr9]);_dz=set()
for b in blds:
    if b['n'] or b.get('who') or b['k'] in('arcade','station','canopy','footbridge','temple') or not any(math.dist(b['parts'][0][:2],(PL[q].x,PL[q].y))<1000 for q in JPN): continue
    if sum(_rr9[i][1].intersection(b['g']).area for i in _rt9.query(b['g']))>5: _dz.add(id(b))
blds[:]=[b for b in blds if id(b) not in _dz];print('houses off the street',len(_dz))
for a_,b_,y_ in(('四条','四条东',12580),('七条','七条东',13000)):
    A=next(r for r in roads if r['n']==a_);B=next(r for r in roads if r['n']==b_);xe=A['l'].coords[-1][0];B['l']=LineString([(xe,A['l'].coords[-1][1]),tuple(B['l'].coords[-1])]);B['br']=[];B['bt']=[]
_n4=len(pts)
_ln4=[r['l'].buffer(r['w']/2-.3) for r in roads if r['n'] in('四条','四条东','七条','七条东','三条','三条东','二条','二条河沿')];pts[:]=[p for p in pts if not(p[0] in('redmaple','ginkgo') and any(g.contains(Point(p[1],p[2])) for g in _ln4))];print('trees off 条 streets',_n4-len(pts))

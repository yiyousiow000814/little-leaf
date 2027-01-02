# ================================================================== hamlets
def near_roads(x,y,r): 
    c=Point(x,y);return [q for q in roads if q.get('isl') and q['c'] in('hw','rural') and q['l'].distance(c)<r]
def dry(l,hw=4,smax=.42,sea=True):
    """keep the part of a lane that stays on buildable ground"""
    n=max(2,int(l.length/6));P=[l.interpolate(i/n,normalized=True) for i in range(n+1)];o=[]
    for p in P:
        if WP.intersects(p.buffer(hw+3)) or not LP.contains(p) or slp(p.x,p.y)>smax: break
        o.append(p)
    return LineString([(p.x,p.y) for p in o]) if len(o)>2 else None
LM={'风草村':('剪毛棚','home','五月剪羊毛，整个村子飘着白絮。'),'海门村':('望桥茶亭','cup','坐在这里数过海的火车，一天有几十趟。'),'青榄村':('榨油坊','leaf','十月榨第一遍油，全村都来蘸面包。'),'长滩村':('补网公会','anchor','墙上挂着每一条船的名字，回来的挂正面。'),'鹭湾村':('观鸟小屋','eye','门上有一条缝，刚好够一个人往外看。'),'南灯村':('灯油铺','tower','灯塔早就用电了，铺子还是每天开门。'),
'风渡村':('渡口茶房','ferry','等船的人把名字写在木牌上，船来了老板会喊。'),'枫脚村':('柿饼铺','leaf','秋天屋檐下挂满柿子，像一排小灯笼。'),'麦笛村':('麦笛作坊','note','用麦秆做笛子，只能吹一个夏天。'),'杉下村':('箍桶坊','gear','不用一根钉子，做出来的桶可以用三代人。'),'竹里村':('竹编坊','basket','篮子、灯罩、椅子，全是后山的竹子。'),'东角村':('晒盐梅的院子','home','六月收梅子，晒三天三夜。'),
'潮见村':('渔市小栈','fish','涨潮的时候，能看见水里的木门。'),'染井村':('染布坊','ribbon','布在溪水里漂过，再挂到樱花树下晾干。'),'麦丘':('石磨坊','gear','磨好的面粉每天早上送到小叶镇。'),'半山驿':('驿站','bed','走西线公路的人都在这里歇脚。'),'渡口村':('老渡口','ferry','桥修好以后，渡船还是每天开。'),'东岔口':('岔口茶棚','cup',''),'风沙驿':('风信站','wind',''),'南麦村':('谷仓会堂','home',''),'盐田村':('盐仓','salt','晒好的盐按年份存放。'),'西湾村':('船坞','anchor',''),'石滩':('潮音小铺','shell',''),'北角渔港':('渔获市场','fish',''),'雾松哨':('瞭望哨','tower',''),'极光湾':('极光小屋','star','冬天晚上能看见极光。'),'茶坡':('制茶所','leaf',''),'松林牧场':('牛奶棚','milk','十来户人家自己做面包和奶酪，星期六一起去东岔口买东西。'),'桥头村':('桥头茶亭','cup',''),'红岩村':('陶窑','pot',''),'东望港':('灯油仓','lamp',''),'盐湾':('湾口小庙','bell',''),'松林牧场':('牛奶棚','milk','咖啡馆用的牛奶来自这里。'),'湖尾村':('船屋','boat',''),'雪口驿':('除雪站','snow',''),'椰影岛':('椰干场','palm',''),'贝壳岛':('贝壳小教堂','bell',''),'南角':('鱼干架','fish',''),'落羽村':('羽毛工坊','feather',''),'苔径口':('林务小站','leaf','')}
HF=[];VL={};DOCK={}
def _loc(L,s0,u,v):
    s=min(max(s0+u,0),L.length);a,b=L.interpolate(max(0,s-22)),L.interpolate(min(L.length,s+22));q=L.interpolate(s);t=math.atan2(b.y-a.y,b.x-a.x);return off(q.x,q.y,t,s0+u-s,v)
exec(open('/tmp/h/layouts.py').read())
for hi,(n,_,_,kd,pal) in enumerate(HAM):
    x,y=hc[n];r_=rng_(500+hi);R=near_roads(x,y,170)
    if R:
        q=min((z['l'].interpolate(z['l'].project(Point(x,y))) for z in R if z['c']=='hw' or not any(w['c']=='hw' for w in R)),key=lambda q:q.distance(Point(x,y)));x,y=hc[n]=(q.x,q.y);R=near_roads(x,y,45)
    if not R:
        b=max(((sum(d.length for d in q if d),[d for d in q if d]) for q in [[dry(LineString([(x+s*k*14*math.cos(a+k*.03),y+s*k*14*math.sin(a+k*.03)) for k in range(22)])) for s in(1,-1)] for a in np.arange(0,3.1,.3)]),key=lambda z:z[0])[1]
        co=[c for c in reversed(b[0].coords)]+list(b[1].coords)[1:] if len(b)>1 else list(b[0].coords)
        roads.append(dict(c='rural',n=None,l=LineString(smooth(co[::3]+[co[-1]],4)),w=4.5,isl=1,br=[],tn=[]));R=[roads[-1]]
    main_=max(R,key=lambda q:q['l'].intersection(Point(x,y).buffer(220)).length);L=main_['l'];s0=L.project(Point(x,y));A=L.interpolate(max(0,s0-25));B_=L.interpolate(min(L.length,s0+25));th=math.atan2(B_.y-A.y,B_.x-A.x)
    sty={**ST['ham'],'pal':pal};stc={**ST['hamc'],'pal':pal}
    if pal=='des': sty={**ST['des'],'gap':(3,12),'skip':.15};stc=ST['des']
    if pal=='isl': sty=stc=ST['isl']
    if pal=='snow': sty=ST['snow'];stc=ST['snowc']
    if pal=='wood': sty=ST['wood'];stc=ST['woodc']
    if pal=='sea': sty=ST['seao'];stc={**ST['sea'],'gap':(0,2)}
    if pal=='sak': sty=ST['sak'];stc={**ST['machi'],'gap':(1,5)}
    def loc(u,v):
        s=min(max(s0+u,0),L.length);a,b=L.interpolate(max(0,s-22)),L.interpolate(min(L.length,s+22));q=L.interpolate(s);t=math.atan2(b.y-a.y,b.x-a.x);return off(q.x,q.y,t,s0+u-s,v)
    new=[]
    def lane(p,c='lane',**k):
        l=dry(LineString(smooth([loc(*q) for q in p],7)))
        if l is None or l.length<40: return None
        for o in [z['l'] for z in roads if z.get('ham') or z.get('isl')]:     # end at the first street it meets
            if o.distance(l)<1:
                X=l.intersection(o.buffer(.5));d=[l.project(Point(c)) for g in getattr(X,'geoms',[X]) if not g.is_empty for c in g.coords];d=[v for v in d if v>26]
                if d: l=LineString([l.interpolate(v) for v in np.arange(0,min(d),5)]+[l.interpolate(min(d))])
        if l.length<40: return None
        q=road(c,None,list(l.coords),False,ham=1,**k);new.append(q);return q
    flip=r_.choice((-1,1));SP=LAY.get(n)
    def okn(sd): return sum(LP.contains(Point(q)) and not WP.contains(Point(q)) and slp(*q)<.3 for q in[loc(u,sd*v) for u in range(-150,151,30) for v in(30,60,90,120,160)])
    if okn(-flip)>okn(flip)+4: flip=-flip
    if n=='渡口村': flip=min((1,-1),key=lambda s:WATER.distance(Point(loc(0,s*60))))
    if SP.get('sty'): sty={**sty,**SP['sty']};stc={**stc,**SP['sty']}
    for p_ in SP['l']: lane([(u,flip*v) for u,v in p_])
    VL[n]=dict(loc=(lambda L,s0:lambda u,v:_loc(L,s0,u,v))(L,s0),th=th,flip=flip,x=x,y=y,L=L,sty=sty)
    # landmark + centre
    nm,ic,ds=LM[n];cu=loc(0,-flip*26)
    if n in GREEN:
        g=affinity.rotate(affinity.translate(ell(0,0,25,15,24,0,.08,hi),*loc(34,-flip*24)),math.degrees(th));area('park' if pal!='des' else 'plaza_d',g);RES.append(g)
        q=loc(34,-flip*24);pt('well',*q,0,1.1) if hi%2 else pt('fountain',*q);[pt('round' if pal not in('des',) else 'palm',q[0]+a*11,q[1]+b*7,0,.8) for a,b in((-1,-1),(1,1),(1,-1),(-1,1))];pt('bench',q[0]+5,q[1]+5,.5)
    placed=False
    road_index()
    for D in range(18,80,4):
        for u in (-24,-46,-70,24,60,90):
            for sd in(-flip,flip):
                q=loc(u,sd*D);G2=rect(*q,20,13,th)
                if not placed and not blocked(G2.buffer(2),.45) and not OCC.hit(G2.buffer(1)):
                    rf='flat' if pal=='des' else 'thatch' if pal=='isl' else 'gable';pc=[(*q,19,12,th,rf,r_.choice(PALS[pal]))]
                    if ic in('bell','tower','star','wind','snow'): pc.append((*off(*q,th,-7,0),8,8,th,'cone','#7f8d98'))
                    else: pc.append((*off(*q,th,5,sd*8),9,8,th,rf,pc[0][6]))
                    bld(pc,'house',nm,None,2);poi(ic,nm,*q,ds,1);placed=True
    if not placed: print('no landmark spot',n);
    if kd in('harbour','ferry') or n in('湖尾村',):
        W_=LAND.exterior if LAND.geom_type=='Polygon' else None
        bd=unary_union([g.exterior for g in LAND.geoms]) if kd=='harbour' else WATER.boundary
        q=bd.interpolate(bd.project(Point(x,y))) if bd.geom_type=='LineString' else min((g.interpolate(g.project(Point(x,y))) for g in bd.geoms),key=lambda z:z.distance(Point(x,y)))
        ds_=q.distance(Point(x,y))
        if ds_<420:
            ux,uy=(q.x-x)/ds_,(q.y-y)/ds_;h0=(x+ux*(ds_-13),y+uy*(ds_-13));p0=min((z['l'].interpolate(z['l'].project(Point(h0))) for z in R),key=lambda z:z.distance(Point(h0)));rd_=road('street','码头小路',[(p0.x,p0.y),((p0.x+h0[0])/2+uy*6,(p0.y+h0[1])/2-ux*6),h0],True,w=5,ham=1);new.append(rd_)
            for sgn in(-1,1):
                P_=[]
                for d in range(0,150,12):
                    g=bd if bd.geom_type=='LineString' else min(bd.geoms,key=lambda z:z.distance(q));t=(g.project(q)+sgn*d)%g.length;e=g.interpolate(t);b=g.interpolate((t+5)%g.length);a=g.interpolate((t-5)%g.length);nx,ny=-(b.y-a.y),(b.x-a.x);m=math.hypot(nx,ny) or 1
                    nx/=m;ny/=m
                    if WP.contains(Point(e.x+nx*8,e.y+ny*8)) or not LAND.contains(Point(e.x+nx*8,e.y+ny*8)): nx,ny=-nx,-ny
                    P_.append((e.x+nx*13,e.y+ny*13))
                P_=ndi.gaussian_filter1d(np.array(P_),1.6,axis=0,mode='nearest');P_[0]=h0;l=dry(LineString(P_),1,.5)
                if l is not None and l.length>50: new.append(road('lane',None,list(l.coords),True,k=3,ham=1))
            DOCK[n]=(h0,ux,uy,kd)
            VL[n]['sea']=(q.x,q.y,ux,uy)
            if n in(): [pt('rack',*off(*h0,math.atan2(uy,ux),-18-i*7,30),math.atan2(uy,ux)) for i in range(4)]
    seg=L.intersection(Point(x,y).buffer(SP.get('r',185)))
    for u in getattr(seg,'geoms',[seg]):
        if u.geom_type=='LineString' and u.length>30 and SP.get('main',1): HF.append((u,main_['w']/2+1,stc if u.distance(Point(x,y))<30 else sty,n))
    for q in R:
        if q is not main_:
            seg=q['l'].intersection(Point(x,y).buffer(140))
            for u in getattr(seg,'geoms',[seg]):
                if u.geom_type=='LineString' and u.length>30: HF.append((u,q['w']/2+1,sty,n))
    for q in new: HF.append((q['l'],q['w']/2,sty,n))
    labels.append(dict(t=n,x=x,y=y,c='ham'));PL_=affinity.translate(ell(0,0,190,190),x,y)
exec(open('/tmp/h/docks.py').read())
exec(open('/tmp/h/villages.py').read())
exec(open('/tmp/h/mills.py').read())
exec(open('/tmp/h/snap.py').read())
_snap('facil',globals())
exec(open('/tmp/h/facil.py').read())
# ================================================================== scenes at points of interest
coast=[g.exterior for g in LAND.geoms]
def headland(x,y,ins=16):
    p=Point(x,y);q=min((g.interpolate(g.project(p)) for g in coast),key=lambda z:z.distance(p));b=None
    for a in np.arange(0,6.28,.2):
        for d in(ins,ins+8,ins+16):
            z=(q.x+d*math.cos(a),q.y+d*math.sin(a))
            if LAND.contains(Point(z).buffer(ins*.8)) and not WP.intersects(Point(z).buffer(9)):
                s_=slp(*z);b=min(b,(s_,z)) if b else (s_,z)
    return b[1] if b else (q.x,q.y)
def yardroad(x,y,r=600,c='trail'):
    p=Point(x,y);q=min((g['l'].interpolate(g['l'].project(p)) for g in roads if g['c'] in('hw','rural','trail','lane','street') and not g.get('town')),key=lambda z:z.distance(p))
    if 12<q.distance(p)<r:
        try: l=route([(q.x,q.y),(x,y)],Hq,Ct,.15,60,1.,1);l=LineString([(q.x,q.y)]+list(l.coords)[1:-1]+[(x,y)])
        except Exception: l=LineString([(q.x,q.y),(x,y)])
        if LAND.contains(l): roads.append(dict(c=c,n=None,l=l,w=RW[c] if c!='rural' else 4.5,isl=2,br=[],tn=[]))
LT={'旧城灯塔':('#f0ead9','#c0453a',6),'东岬灯塔':('#c0453a','#e7e2d3',7),'南角灯塔':('#5f93ab','#c96f4f',7),'花岬灯塔':('#f4dfe6','#6f7d86',8),'南灯灯塔':('#f3ead6','#4f7f8f',7),'北角灯塔':('#4f7a5c','#8b6a4b',9),'守望岛灯塔':('#e2b34a','#c96f4f',10)};LX={}
def light(n,ux,uy,d='',r=600):
    x,y=headland(ux*9,uy*9);c1,c2,w=LT[n];p=min((g.interpolate(g.project(Point(x,y))) for g in coast),key=lambda z:z.distance(Point(x,y)));t=math.atan2(p.y-y,p.x-x)-math.pi/2;LX[n]=(x,y,t)
    bld([(x,y,w,w,0,'cone',c1)],'lighthouse',n,None,8);poi('light',n,x,y,d,1);RES.append(Point(x,y).buffer(26));f=lambda a,b:off(x,y,t,a,b)
    def hs(a,b,w_,d_,col=c2,u='守灯人的家',k='house',rf='gable'): bld([(*f(a,b),w_,d_,t,rf,col)],k)['use']=u;RES.append(rect(*f(a,b),w_+6,d_+6,t))
    if n=='旧城灯塔': area('court',rect(*f(0,-7),34,28,t),a=t);hs(-9,-14,14,7);hs(10,-14,8,8,'#8f9aa0','雾笛房','ware','flat');lines.append(dict(k='wall',l=LineString([f(-17,7),f(17,7)])));[pt('bench',*f(a,3),t) for a in(-11,11)]
    if n=='东岬灯塔': area('park',blob([f(a,b) for a,b in((-30,-34),(20,-38),(26,-8),(8,9),(-12,8),(-32,-12))]));hs(-18,-18,13,9);hs(-6,-28,7,6,'#8b6a4b','羊棚','barn');[pt('sheep',*f(_a,_b),_a) for _a,_b in((4,-26),(9,-20),(13,-28),(16,-16),(2,-17))];lines.append(dict(k='fence',l=LineString([f(-2,-12),f(24,-10),f(20,-36),f(-1,-34)])));pt('flag',*f(-10,2))
    if n=='南角灯塔': area('deck',rect(*f(0,-2),16,16,t),a=t);hs(-22,-14,11,8);[pt('rack',*f(18+i*7,-14),t+1.57) for i in range(4)];area('pier',LineString([f(0,6),f(0,46)]).buffer(1.6,cap_style=2));[pt('boat',*f(6*s_,26+i*12),t+1.57,.7) for i,s_ in enumerate((1,-1))];pt('net',*f(24,-25),t)
    if n=='花岬灯塔': area('jgarden',Point(x,y).buffer(19));[pt('sakura',x+25*math.cos(a),y+25*math.sin(a),0,1.2) for a in np.arange(0,6.2,.52)];hs(-13,-31,12,8,'#6f7d86',rf='hip');[pt('bench',*f(a,8),t) for a in(-9,0,9)];[pt('lantern',*f(a,-14),0) for a in(-6,6)]
    if n=='南灯灯塔': area('plaza',blob([f(a,b) for a,b in((-16,-18),(14,-20),(20,2),(6,10),(-14,8))]));hs(14,-26,15,8,'#4f7f8f');hs(-20,-22,8,11,'#c98f6a','存灯芯和旧镜片的屋子','ware');[pt('flowerbed',*f(a,-12),t) for a in(-10,10)];pt('telescope' if 0 else 'bench',*f(0,6),t);lines.append(dict(k='wall',l=LineString([f(-18,9),f(4,12),f(22,4)])))
    if n=='北角灯塔': area('yard',rect(*f(-4,-9),40,26,t),a=t);hs(-14,-13,16,10,'#7a5b42');hs(8,-15,8,6,'#8b6a4b','敲雾钟的棚子','shed');[pt('logs',*f(17,-15+i*6),t) for i in range(3)];pt('chime',*f(8,-7),0,2);[lines.append(dict(k='fence',l=LineString([f(-26-i*5,-24),f(-26-i*5,6)]))) for i in range(3)]
    if n=='守望岛灯塔':
        area('court',Point(x,y).buffer(11));hs(-20,-16,13,9);hs(-34,-14,8,7,'#8b6a4b','柴房','shed');hs(18,-22,9,8,'#e7e2d3','等船的小屋');area('nursery',rect(*f(-24,-32),26,14,t),a=t);[pt('sheep',*f(30+i*5,-30-i%3*5),i) for i in range(6)];area('pier',LineString([f(12,4),f(12,52)]).buffer(1.8,cap_style=2));pt('boat',*f(18,44),t+1.57,1.1)
        isl=min((g for g in LAND.geoms),key=lambda g:g.distance(Point(x,y)));q=isl.buffer(-75).simplify(5);q=max(getattr(q,'geoms',[q]),key=lambda g:g.area).exterior;l=LineString(smooth(list(q.coords)[:-1:max(1,len(q.coords)//18)],6,True));roads.append(dict(c='trail',n='环岛小路',l=LineString(list(l.coords)+[l.coords[0]]),w=1.8,isl=2,br=[],tn=[]));yardroad(x,y,900);return
    yardroad(x,y,r)
for a in [('旧城灯塔',1155,1283,'',2200),('东岬灯塔',1868,470),('南角灯塔',505,1352),('花岬灯塔',2715,1590),('南灯灯塔',1800,1480),('北角灯塔',655,96),('守望岛灯塔',118,1205,'每天有一班船从海边小镇过来。')]: light(*a)
def spot(ux,uy,r=160): return good(ux*9,uy*9,r,20)
def freespot(x0,y0,w,h,R,ang=0,slope=.16):
    bl=[b['g'] for b in blds]+[r['l'].buffer(r['w']/2+3) for r in roads if r['c']!='trail']+[r['l'].buffer(8) for r in rails]+[a['g'] for a in areas if a['k'] not in('wheat','veg','green','flower','orch','paddy')];T=STRtree(bl)
    for q in sorted(((x0+i*12,y0+j*12) for i in range(-R//12,R//12+1) for j in range(-R//12,R//12+1)),key=lambda q:math.dist(q,(x0,y0))):
        g=rect(*q,w,h,ang)
        if math.dist(q,(x0,y0))<R and LP.contains(g) and not WP.intersects(g.buffer(8)) and slp(*q)<slope and not any(bl[i].intersects(g) for i in T.query(g)): return q
    raise SystemExit(f'no free spot near {x0},{y0}')
def clearfields(g):
    for a in areas:
        if a.get('fd') and a['g'].intersects(g):
            d=a['g'].difference(g.buffer(5,join_style=2));a['g']=max(getattr(d,'geoms',[d]),key=lambda u:u.area) if not d.is_empty else d
    areas[:]=[a for a in areas if a['g'].area>0 and not(a.get('fd') and a['g'].area<500)]
def townlane(x,y,c='lane',w=5):
    p=Point(x,y);q=min((g['l'].interpolate(g['l'].project(p)) for g in roads if g['c'] in('street','main','lane')),key=lambda z:z.distance(p));roads.append(dict(c=c,n=None,l=LineString([(q.x,q.y),(x,y)]),w=w,town=1,br=[],tn=[]));clearfields(roads[-1]['l'].buffer(4))
def scene(n,ic,x,y,d='',lv=1,access='trail',rr=900): poi(ic,n,x,y,d,lv);RES.append(Point(x,y).buffer(26));yardroad(x,y,rr,access)
x,y=spot(1390,262);bld([(x,y,18,18,0,'dome','#8fa3cf')],'cloud','观星台',None,4);bld([(x+18,y+4,16,9,.2,'gable','#6d7fb8')],'cloud');scene('观星台','star',x,y,'缆车的中间站，晴天的晚上开放。',2);OBS=(x-20,y-8);bld([(OBS[0],OBS[1],15,10,.3,'gable','#8f6f5a')],'chalet','观星台缆车站',None,2)
cab=[PL['雪山村庄'].cable,OBS,PL['云端城市'].cable];lines.append(dict(k='cable',l=LineString(cab)))
x,y=spot(1612,248);scene('白顶峰','peak',x,y,'岛上最高的地方之一。',2,rr=1);pt('flag',x,y);bld([(x+12,y+9,9,7,.3,'gable','#8b6a4b')],'chalet','避难小屋')
exec(open('/tmp/h/resort.py').read())
x,y=spot(1555,585);[area('quarry' if i%2==0 else 'quarry2',affinity.translate(ell(i*3,-i*2,78-i*13,54-i*9,30,.3,.10,3),x,y)) for i in range(5)];bld([(x+100,y+16,26,14,.3,'gable','#8d9aa2')],'ware','旧矿山');bld([(x+92,y+38,12,9,.3,'gable','#a39588')],'ware');pt('crane',x+48,y+24,.5,1.2);[area('quarry',affinity.translate(ell(0,0,r_,r_*.7,14,a_,.16,i),x+u_,y+v_)) for i,(u_,v_,r_,a_) in enumerate([(-96,18,17,.4),(-82,44,13,1),(-60,62,15,.2),(-104,-12,11,.7)])];rails.append(dict(l=LineString(smooth([(x+86,y+20),(x+62,y+22),(x+36,y+20),(x+6,y+30),(x-30,y+26),(x-58,y+34),(x-80,y+36)],8)),w=3,n=None,sd=1,br=[],tn=[]));scene('旧矿山','pick',x+100,y+16,'已经停工很久了，轨道还在。',1,'rural')
x,y=spot(1290,455);y+=30
for i,(a,b,r0) in enumerate([(-20,-10,11),(8,-22,8),(22,4,13),(-6,18,9),(-38,14,7)]): area('hotspring',affinity.translate(ell(0,0,r0,r0*.75,20,.3,.1,i),x+a,y+b));pt('steam',x+a,y+b)
bld([(x-10,y+48,26,12,.1,'hip','#6f7d86'),(x-28,y+40,10,20,.1,'hip','#6f7d86')],'house','温泉旅馆',None,2);area('deck',affinity.translate(ell(-2,34,30,5,18),x,y));[pt('lantern',x+a,y+b,0,1) for a,b in((-30,30),(-14,28),(6,27),(22,30),(-44,2),(38,-14))];[pt('stone',x+a,y+b,a,.5) for a,b in((-34,-22),(22,-34),(42,12),(-52,20))];pt('bench',x-6,y+30,0);pt('bench',x+14,y+31,0);scene('温泉谷','steam',x,y,'泉水从雪山下面流出来，一年四季都是热的。',2,'rural')
x,y=spot(1448,650);area('deck',affinity.translate(ell(0,0,14,10),x,y));area('court_d',affinity.translate(ell(26,14,16,11,20,.4,.08,3),x,y));[pt('stall',x+20+i*8,y+18,.3) for i in range(2)];[pt('bench',x-8+i*8,y-7,0) for i in range(3)];pt('flag',x+13,y-4);[pt('redrock',x+a,y+b,a,s_) for a,b,s_ in((-34,-30,1.6),(-52,-18,2.1),(-20,-46,1.2),(14,-40,1.8),(42,-34,1.3),(-70,-44,1.5),(60,-52,2.2),(-6,-66,1.6),(30,-74,1.1))];scene('红岩观景台','eye',x,y,'傍晚的时候整个峡谷都是红的。')
x,y=freespot(9490,7560,90,74,420,0);clearfields(rect(x,y+6,90,74));area('yard',rect(x,y+8,84,62));bld([(x,y,34,16,.1,'gable','#a9553f')],'ware','砖窑');[bld([(x-24+i*16,y+24,11,11,0,'dome','#b95f45')],'kiln') for i in range(3)];pt('chimney',x+20,y);poi('factory','砖窑',x,y,'烧好的砖从东货场上火车。',1);RES.append(rect(x,y+8,88,66));townlane(x+30,y+20)
x,y=freespot(hc['落羽村'][0]+60,hc['落羽村'][1]+420,460,270,900,slope=.2);x+=14;y+=36;bld([(x,y,18,11,.3,'gable','#c96f4f'),(*off(x,y,.3,-6,9),8,9,.3,'gable','#c96f4f')],'house','果园谷合作社');scene('果园谷','apple',x,y,'',1,'rural')
ORV=(x,y);bld([(x+26,y+6,9,16,.3,'gable','#a57c55')],'ware')['use']='挑苹果装箱的棚子'
x,y=freespot(8860,7600,92,54,420,.1);clearfields(rect(x,y,92,54,.1));area('sandlot',rect(x,y,86,48,.1),a=.1);weekend(x,y,.1);poi('market','周末集市',x,y,'周末才有人来摆摊。平日是一块空地，孩子会来踢球。',2);RES.append(rect(x,y,90,52,.1));townlane(x,y+(24 if y<7600 else -24))
x,y=spot(1420,850)
MILLS=[(x+a,y+b) for a,b in((-150,-14),(-104,-34),(-58,-8),(-14,-30),(34,-12),(80,-36),(128,-16),(170,-40),(-82,-84),(-26,-92),(40,-88),(104,-98))]
for i,(a,b) in enumerate(MILLS): pt(('windmill','windmill_b','windmill')[i%3],a,b,.3+R_.uniform(-.2,.2),(1.5,1.15,1.3,1.7)[i%4]);RES.append(Point(a,b).buffer(26))
roads.append(dict(c='path',n=None,l=LineString(smooth([(x-168,y+18),(x-104,y+4),(x-50,y+26),(x+4,y+10),(x+50,y+24),(x+110,y+16),(x+182,y-2)],6)),w=2.4,isl=2,br=[],tn=[]));y+=22
bld([(x+18,y+34,15,10,.2,'gable','#d8bd8a')],'house','磨坊主的家');bld([(x+38,y+38,11,14,.2,'gable','#a57c55')],'barn');lines.append(dict(k='fence',l=LineString([(x+4,y+26),(x+2,y+54),(x+52,y+58),(x+54,y+28)])));pt('hay',x+30,y+50);scene('风车坡','wind',x,y,'',1,'rural')
x,y=spot(1362+SX/9,1330+SY/9,120);bld([(x,y-8,18,13,0,'hip','#5f6b75')],'temple','眠风小堂',None,2);bld([(x-20,y+4,9,14,0,'hip','#6f7d86')],'temple');area('court',rect(x,y+2,62,46,0));SHR=(x,y);RES.append(rect(x,y+2,66,50,0));poi('temple','眠风小堂',x,y-8,'从这里看得见整片内海。四月的时候山坡全是粉的。',2)
_q=SK(12716,12262);_st=LineString(smooth([(x,y+24),(x+60,y+90),(x+170,y+130),(x+290,y+190),_q],10));roads.append(dict(c='trail',n='千树樱石阶',l=_st,w=3,isl=2,br=[],tn=[]));[(lambda p,q_:pt('torii',p.x,p.y,math.atan2(q_.y-p.y,q_.x-p.x)+math.pi/2,1))(_st.interpolate(d),_st.interpolate(d+2)) for d in(16,int(_st.length)-26)]
for d in range(8,int(_st.length)-8,11):
    p=_st.interpolate(d);[pt('sakura',p.x+R_.uniform(-3,3),p.y+s_*R_.uniform(8,13),0,R_.uniform(.9,1.3)) for s_ in(-1,1)]
_c=min((g for g in coast),key=lambda g:g.distance(Point(SK(11700,13200))));q=_c.interpolate(_c.project(Point(SK(11760,13260))));pt('torii',q.x,q.y+52,0,3.2);poi('gate','潮门',q.x,q.y+52,'一扇立在浅水里的旧木门，没有墙，也没有锁。退潮的时候可以走到它下面。',2);pois[-1]['set']=1;labels.append(dict(t='浅葱滨',x=q.x+190,y=q.y-45,c='dist'));yardroad(q.x-20,q.y-30,700)
x,y=SK(10680,12410);bld([(x,y,18,12,.1,'hip','#8a5f63')],'machiya','制茶小屋',None,1);poi('leaf','茶山',x,y,'春天采第一批茶叶，剩下的留给店里做抹茶。',1);yardroad(x,y,500)
x,y=spot(455,560);area('glade',affinity.translate(ell(0,0,26,20,20,0,.1),x,y));pt('stele',x,y,0,1.5);scene('无字石碑','stone',x,y,'碑上一个字也没有。')
for (a,b) in [(PL['海边小镇'].x-60,PL['海边小镇'].y+440)]: SEA0=(a,b)
def ferry(n,p): lines.append(dict(k='ferry',l=LineString(smooth(p,10)),n=n))
A=PL['欧洲旧城区'].ferry;B=PL['热带岛屿'].ferry;_S=PL['樱花小镇'].ferry;_hs=PL['星川'].ferry;_dh=PL['灯河港'].ferry
def _pier(n): h0,ux,uy,_k=DOCK[n];return (h0[0]+ux*62,h0[1]+uy*62)
for n,p in(('旧城区 — 热带岛屿',[A,B]),('海边小镇 — 热带岛屿',[SEA0,B]),('椰影岛线',[B,_pier('椰影岛')]),('贝壳岛线',[B,_pier('贝壳岛')]),('守望岛线',[SEA0,(118*9+240,1205*9+100)]),('旧城区 — 樱花小镇',[A,_S]),('长滩村 — 潮见村',[_pier('长滩村'),_pier('潮见村')]),
 ('鹭湾村 — 风渡村',[_pier('鹭湾村'),_pier('风渡村')]),('内海线 风渡村 — 星川',[_pier('风渡村'),_hs]),('内海线 星川 — 灯河港',[_hs,_dh]),('内海线 灯河港 — 风渡村',[_dh,_pier('风渡村')])): ferry(n,[p[0],((p[0][0]+p[1][0])/2,(p[0][1]+p[1][1])/2),p[1]])
from skimage.graph import route_through_array
_sd=Z['sd'][::5,::5];_co=np.where(_sd<6,4000.,1+np.clip(90-_sd,0,90)/12)       # ferries keep to open water
for l in lines:
    if l['k']!='ferry': continue
    a,b=l['l'].coords[0],l['l'].coords[-1];p,_=route_through_array(_co,(int(a[1]/30),int(a[0]/30)),(int(b[1]/30),int(b[0]/30)),fully_connected=True,geometric=True)
    c=np.array([(x*30+15,y*30+15) for y,x in p],float)
    if len(c)>12:
        g_=ndi.gaussian_filter1d(c,3,axis=0,mode='nearest');g_[0],g_[-1]=a,b;l['l']=LineString(smooth([tuple(v) for v in g_[::6]]+[b],6)).simplify(2);print('ferry',l.get('n'),'over land',round(l['l'].intersection(LAND).length))
for l in lines:                                      # the way out of 旧城港 leads from the berth through the gap in the breakwater
    if l['k']=='ferry' and math.dist(l['l'].coords[0],PL['欧洲旧城区'].ferry)<2: l['l']=LineString(smooth(PL['欧洲旧城区'].lead,8)+list(l['l'].coords))
_hw=[r['l'] for r in roads if r['c']=='hw']            # a country road that leaves a highway and comes straight back adds nothing
roads[:]=[r for r in roads if not(r['c']=='rural' and not r.get('ham') and r['l'].length<700 and any(h.distance(Point(r['l'].coords[0]))<12 and h.distance(Point(r['l'].coords[-1]))<12 for h in _hw))]
_live=[r for r in roads if r['c'] in('hw','rural')]     # drop village lanes that hang on nothing
_rest=[r for r in roads if r.get('ham')]
while True:
    _ok=[r for r in _rest if any(r['l'].distance(q['l'])<9 for q in _live)]
    if not _ok: break
    _live+=_ok;_i={id(r) for r in _ok};_rest=[r for r in _rest if id(r) not in _i]
_i={id(r) for r in _rest};print('loose lanes',len(_rest));_lr={id(r['l']) for r in _rest};HF[:]=[f for f in HF if id(f[0]) not in _lr];roads[:]=[r for r in roads if id(r) not in _i]
_hr=unary_union([r['l'].buffer(r['w']/2+3) for r in roads if r['c'] in('hw','rural')])
for a in areas:
    if a['k'] in('tea','orch','piste') and a['g'].intersects(_hr): a['g']=max(getattr(a['g'].difference(_hr),'geoms',[a['g'].difference(_hr)]),key=lambda g:g.area)
print('scenes',len(blds),round(time.time()-t0))
exec(open('/tmp/h/brooks.py').read())
# ================================================================== houses along every street
RES+=[a['g'].buffer(1.5) for a in areas if a['k'] in('pier','hotspring','orch','palmgrove','tea','vine')];road_index()
from collections import defaultdict
stat=defaultdict(int)
order=sorted(FR,key=lambda f:{'main':0,'street':1}.get(f[0]['c'],2))
for i,(r,sty,k) in enumerate(order):
    stat['places']+=front(r['l'],r['w']/2+(.9 if sty.get('row') else .5),sty,rng_(1000+i),r['n'])
for i,(l,hw,sty,n) in enumerate(HF): stat[n]+=front(l,hw,sty,rng_(3000+i),n)
print(dict(stat))
for n in('旧城图书馆','钟匠作坊','铜壶咖啡馆'):       # shops that live in a terrace house
    p=next(q for q in pois if q['n']==n);b=min((b for b in blds if b['a'] and not b['n']),key=lambda b:math.dist((p['x'],p['y']),b['parts'][0][:2]));b['n']=n;p['x'],p['y']=b['parts'][0][:2]
# lone houses, each with its own people (homestead.py)
fr_=rng_(88);nf=0;allh=unary_union([p.hull.buffer(120) for p in PL.values()]+[Point(p).buffer(250) for p in hc.values()]+[TB]);aph=prep(allh)
DES=Z['des'];tr_=[];exec(open('/tmp/h/homestead.py').read());exec(open('/tmp/h/homes.py').read())
# ================================================================== farmland
road_index()
cut=unary_union([r['l'].buffer(r['w']/2+4) for r in roads if r.get('isl')]+[r['l'].buffer(8) for r in rails if r.get('isl')]);ct=STRtree(list(cut.geoms) if hasattr(cut,'geoms') else [cut]);cg=list(cut.geoms) if hasattr(cut,'geoms') else [cut]
_kr=[r for r in roads if r['c'] in('hw','main','street','lane','rural')];_kt=STRtree([r['l'] for r in _kr]);_kb=STRtree([b['g'] for b in blds]);_kn=0     # let side lanes run into the street they stop just short of
for r in _kr:
    if r['c'] not in('lane','street'): continue
    for e in(0,-1):
        p=Point(r['l'].coords[e]);c=[(_kr[i]['l'].distance(p),_kr[i]) for i in _kt.query(p.buffer(26)) if _kr[i] is not r]
        if not c or min(d for d,_ in c)<1.5: continue
        d,o=min(c,key=lambda z:z[0]);
        if d>24: continue
        q=o['l'].interpolate(o['l'].project(p));s=LineString([p,q])
        if any(blds[i]['g'].intersects(s.buffer(r['w']*.4)) for i in _kb.query(s.buffer(4))): continue
        co=list(r['l'].coords);co.insert(0,(q.x,q.y)) if e==0 else co.append((q.x,q.y));r['l']=LineString(co);_kn+=1
print('lanes joined',_kn)
_snap('late',globals())
exec(open('/tmp/h/facil2.py').read())
exec(open('/tmp/h/shops260.py').read())
exec(open('/tmp/h/backs.py').read())
exec(open('/tmp/h/hill.py').read())
exec(open('/tmp/h/audit.py').read())
exec(open('/tmp/h/tea.py').read())
exec(open('/tmp/h/scenic.py').read())
exec(open('/tmp/h/fields.py').read())
exec(open('/tmp/h/runnels.py').read())
exec(open('/tmp/h/land_use.py').read())
exec(open('/tmp/h/wild.py').read())
_sb=unary_union([b['g'].buffer(5) for b in blds if math.dist(b['parts'][0][:2],hc['盐田村'])<600]+[r['l'].buffer(r['w']/2+3) for r in roads if r['l'].distance(Point(hc['盐田村']))<500]);areas[:]=[a for a in areas if not(a['k']=='saltpan' and a['g'].intersects(_sb))]
print('blds',len(blds),'roads',len(roads),round(time.time()-t0))
exec(open('/tmp/h/leafpark.py').read())
exec(open('/tmp/h/ponds.py').read())
exec(open('/tmp/h/sights.py').read())
exec(open('/tmp/h/clearways.py').read())
exec(open('/tmp/h/final.py').read())
_snap('net',globals())
exec(open('/tmp/h/polish9.py').read())
exec(open('/tmp/h/polish10.py').read())
exec(open('/tmp/h/polish11.py').read())
exec(open('/tmp/h/weave.py').read())
_snap('civ',globals())
exec(open('/tmp/h/civic.py').read())
exec(open('/tmp/h/polish12.py').read())
exec(open('/tmp/h/cargo.py').read())
exec(open('/tmp/h/net.py').read())
exec(open('/tmp/h/levels.py').read())
exec(open('/tmp/h/seabridge.py').read())
exec(open('/tmp/h/rounds.py').read())
exec(open('/tmp/h/people9.py').read())
tg=STRtree([r['l'].buffer(r['w']/2+1.2) for r in roads if r['c'] not in('ghost',)]+[b['g'].buffer(.6) for b in blds]+[r['l'].buffer(4) for r in rails]);tq=tg.geometries;n0=len(pts)
pts[:]=[p for p in pts if p[0] not in('round','palm','pine','cloudtree','glow') or p[4]==.75 or not any(tq[i].contains(Point(p[1],p[2])) for i in tg.query(Point(p[1],p[2])))];print('trees dropped',n0-len(pts))
L_=lambda t,x,y,c,rot=0,z=30: labels.append(dict(t=t,x=x*9,y=y*9,c=c,rot=rot,z=z))
for n,p in PL.items(): labels.append(dict(t=n,x=p.hull.centroid.x,y=p.hull.centroid.y,c='place',r=round(p.hull.centroid.y-p.hull.bounds[1]),r2=round(max(p.hull.bounds[2]-p.hull.bounds[0],p.hull.bounds[3]-p.hull.bounds[1])*.62)))
labels.append(dict(t='小叶镇',x=OX+930,y=OY+720,c='town'))
for t,x,y,rt in [('南 海',600,1455,0),('西 海',75,420,-70),('东 海',2130,640,0),('南 洋',1950,1720,0),('眠 风 水 道',2170,1040,0),('内 海',2560,1130,0),('北 海',300,60,0),('旧城湾',1330,1255,0)]: L_(t,x,y,'sea',rt)
for t,x,y,rt in [('白顶山脉',1100,195,4),('东脊',1690,560,62),('红岩峡谷',1470,700,-18),('麦浪平原',620,905,-12),('南坡丘陵',880,1090,0),('东部草原',1270,650,-6),('大沙丘',1650,700,8),('精灵森林',330,500,0) if 0 else ('旧林',260,560,0)]: L_(t,x,y,'land',rt)
for t,x,y in [('镜湖',637,565),('云影湖',1008,440),('圆木湖',468,950),('月牙泉',1575.5,825.5)]: L_(t,x,y,'water')
for x,y,n in [(1330,630,'早市'),(1090,460,'匠人坊'),(1140,850,'灯火里'),(1320,860,'河岸里'),(560,640,'坡西'),(640,870,'公园里'),(1040,140,'新苗里'),(1100,1350,'南岸'),(1610,820,'东货场'),(960,650,'老街')]: labels.append(dict(t=n,x=x+OX,y=y+OY,c='dist'))
pickle.dump(dict(roads=roads,rails=rails,blds=blds,areas=areas,pts=pts,lines=lines,pois=pois,labels=labels,bt=BT,rivers=[p for p,w in WAT['rl']]),open('/tmp/h/world.pkl','wb'))

import subprocess;print(subprocess.run(['python3','/tmp/h/touch.py'],capture_output=True,text=True).stdout)
import shutil as _sh17;_sh17.copy('/tmp/h/world.pkl','/tmp/h/world_pre.pkl')
_j17=subprocess.run(['python3','/tmp/h/joints.py'],capture_output=True,text=True);print(_j17.stdout,_j17.stderr[-1500:])

# exec'd at the end of sitefix8.py
_n9=collections.Counter()
@fix(471)
def _():                                                  # the old cistern can be reached on foot
    P=Point(9762,10560);z=min((a for a in AR if a['g'].geom_type=='Polygon' and 1200<a['g'].area<9000 and a['g'].distance(P)<6),key=lambda a:a['g'].area);joinup(z['g'],c='path',w=3.2,limit=220,n='水宫小路')
@fix(572)
def _():                                                  # the two lane ends that stop short of one another
    E=[(r,e,Point(r['l'].coords[e])) for r in RD if r['c'] in CAR and r['l'].distance(Point(5730,15930))<120 for e in(0,-1)]
    E=[q for q in E if not any(o is not q[0] and o['l'].distance(q[2])<4 for o in RD if o['l'].distance(q[2])<9)]
    if len(E)<2: print('  only',len(E));return
    d,i,j=min((E[i][2].distance(E[j][2]),i,j) for i in range(len(E)) for j in range(i) if E[i][0] is not E[j][0]);a,b=E[i][2],E[j][2];l=LineString([a,b])
    if d<110:
        for h in [h for h in BL if h['g'].distance(l)<3.4 and h['g'].area<90]: BL.remove(h)
        rd('lane',l,None,min(E[i][0]['w'],E[j][0]['w']))
@fix(483)
def _():                                                  # ways that leave a road and come back to the same road a few steps on, with nothing on them
    CR=[r for r in RD if r['c'] in CAR or r['c']=='rural'];T=STRtree([r['l'] for r in CR]);X=STRtree([p for p in [Point(p['x'],p['y']) for p in W['pois']]]);B=STRtree([b['g'] for b in BL]);oth=[r for r in RD if r['c'] in('path','track')];O=STRtree([r['l'] for r in oth])
    for i,r in enumerate(oth):
        l=r['l'];a,b=Point(l.coords[0]),Point(l.coords[-1])
        if r.get('n') or not 14<l.length<190 or a.distance(b)>70: continue
        A={int(k) for k in T.query(a.buffer(5),predicate='intersects')};C={int(k) for k in T.query(b.buffer(5),predicate='intersects')}
        if not A&C or l.length<1.25*a.distance(b): continue
        if len(X.query(l.buffer(14),predicate='intersects')) or len(B.query(l.buffer(7),predicate='intersects')) or any(j!=i for j in O.query(l.buffer(2),predicate='intersects')): continue
        RD.remove(r);_n9['pointless loop']+=1;_n9.setdefault('at',[]) if 0 else None;print('  loop gone',round(l.centroid.x),round(l.centroid.y),round(l.length))
@fix(1256)
def _():                                                  # no lane of houses runs over a railway: it ends at a fence on either side, unless there is a crossing with gates
    gates=[Point(p[1],p[2]) for p in PT if p[0] in('barrier','xing','boom')];RL=[q for q in W['rails'] if not q.get('tn')];T=STRtree([q['l'] for q in RL])
    for r in list(RD):
        if r['c'] not in('lane','alley','path','walk') or r.get('hwy'): continue
        for j in T.query(r['l'],predicate='intersects'):
            q=RL[j]
            x=r['l'].intersection(q['l']);x=x.centroid
            if any(b.distance(x)<8 for k in('ov','br','tn') for b in(q.get(k) or []) if hasattr(b,'distance')): continue
            if r['l'].length>400 or r['c']!='lane' or not r.get('n') or '巷' not in r['n']: continue
            y=r['l'].difference(q['l'].buffer(7.5));y=sorted((u for u in getattr(y,'geoms',[y]) if u.length>14),key=lambda u:-u.length)
            if not y: continue
            r['l']=y[0];_n9['lane stops at the railway']+=1;print('  lane stops at railway',r['n'],round(x.x),round(x.y))
            for u in y[1:]: n={k:v for k,v in r.items() if k!='l'};n['l']=u;RD.append(n)
            break
@fix(72)
def _():
    b=next(b for b in BL if b.get('n')=='枫林变电站');z=min((a for a in AR if a['k']=='gravelc' and a['g'].distance(b['g'])<6),key=lambda a:a['g'].area)['g'];rl=min((q['l'] for q in W['rails']),key=lambda l:l.distance(b['g']));c=b['g'].centroid;h=[p for p in PT if 0];best=None
    for x in np.arange(z.bounds[0],z.bounds[2],2):
        for y in np.arange(z.bounds[1],z.bounds[3],2):
            g=affinity.translate(b['g'],x-c.x,y-c.y)
            if z.buffer(-1).contains(g):
                d=rl.distance(g)
                if best is None or d>best[0]: best=(d,x-c.x,y-c.y,g)
    if best and best[0]>rl.distance(b['g'])+3: b['g']=best[3];b['parts']=[(p[0]+best[1],p[1]+best[2],*p[2:]) for p in b['parts']];nopt(best[3].buffer(.6));[p.update(x=best[3].centroid.x,y=best[3].centroid.y) for p in W['pois'] if p['n']=='枫林变电站']
    z0=[a for a in AR if a['k'] in('gravelc','yard','step','court') and a['g'].area<250 and a['g'].distance(c)<7 and a['g'].distance(rl)<9];[AR.remove(a) for a in z0]
@fix(451)
def _(): LN[:]=[l for l in LN if not(l['k'] in('canal','ditch') and l['l'].length<75 and l['l'].distance(Point(26118,9786))<12)]
@fix(1015)
def _(): RD[:]=[r for r in RD if not(r['c']=='lane' and not r.get('n') and 100<r['l'].length<200 and r['l'].distance(Point(8175,6229))<8)]
@fix(1250)
def _(): z=[a for a in AR if a['k'] in('veg','palmgrove','orch') and 1200<a['g'].area<2400 and min(a['g'].distance(Point(14475,7978)),a['g'].distance(Point(14658,8333)))<6];[nopt(a['g'].buffer(3)) for a in z];AR[:]=[a for a in AR if a not in z]
@fix(1251)
def _():                                                  # by the oasis station the bicycles stand on trodden earth under palms
    z=next(a for a in AR if a.get('t')=='绿洲巴士场旧址');z.update(k='court_d',t='绿洲车站单车场',d='骆驼也停过这里，收一样的钱。');PT[:]=[((('palm',)+tuple(p[1:])) if p[0] in('round','redmaple','orange_t','bush','sakura') and z['g'].buffer(3).contains(Point(p[1],p[2])) else p) for p in PT]
@fix(756)
def _(): PT[:]=[p for p in PT if not(p[0].startswith('cont_') and math.dist(p[1:3],(20812,7722))<16)]
@fix(1163)
def _():                                                  # no tree stands in the water
    w=[a['g'].buffer(1.2) for a in AR if a['k'] in('water','moat','canalw') and a['g'].area>150]+[g.buffer(1.) for g in C9['RIVS']];T=STRtree(w);K={'round','sakura','pine','redmaple','orange_t','ginkgo','bush','bench','lamp','table','flowerbed','blooms','palm','toro','pottedtree'};q=[i for i,p in enumerate(PT) if p[0] in K];hit=T.query(shapely.points([(PT[i][1],PT[i][2]) for i in q]),predicate='intersects')[0];bad={q[int(i)] for i in hit}
    PT[:]=[p for i,p in enumerate(PT) if i not in bad];_n9['trees taken out of the water']=len(bad)
    P=Point(25400,11760);import random as _r9;_r9.seed(5)          # and the cherry trees by the moat stand loosely, not in rows
    for i,p in enumerate(PT):
        if p[0] in('sakura','redmaple') and P.distance(Point(p[1],p[2]))<130 and not any(b['g'].distance(Point(p[1],p[2]))<6 for b in BL if b['g'].distance(P)<150): PT[i]=(p[0],p[1]+_r9.uniform(-4,4),p[2]+_r9.uniform(-4,4),p[3],p[4]*_r9.uniform(.75,1.15))
@fix(804)
def _():                                                  # between two tea terraces, where no path runs any more, the bare dark slope shows: the terrace ground closes over it
    RDL=[r['l'] for r in RD];RT=STRtree(RDL);U=unary_union([a['g'] for a in AR if a['k']=='teab']);U=U.simplify(.4);n=U.buffer(8,quad_segs=2).buffer(-8,quad_segs=2).difference(U);HA=[a['g'] for a in AR if a['k'] not in('teab','meadow','urban','green','pasture','longgrass','knoll','heath') and a['g'].area<60000];HT=STRtree(HA)
    for u in poly(n):
        if u.area<60: continue
        o=[RDL[i].buffer(3.2) for i in RT.query(u,predicate='intersects')]+[HA[i].buffer(1) for i in HT.query(u,predicate='intersects')]
        for v in poly(u.difference(unary_union(o)) if o else u):
            if v.area>60: ar('teab',v.buffer(.6));_n9['gaps between terraces closed']+=1
@fix(758)
def _(): LN[:]=[l for l in LN if not(l['k'] in('drain','ditch') and l['l'].length<130 and l['l'].distance(Point(20560,7418))<9)]
@fix(5001)
def _():                                                  # every working yard shows its own work, so that no two in a village look alike
    J=[((7588,8568),'秋天的打谷场',['roller','hay','hay','hay','hay','person'],'石磙一圈一圈碾，驴子比人先知道什么时候该收工。','ring'),((7303,8761),'麦秆场',['stump','hay','barrow','hay','hay','hay'],'麦秆扎成捆，码成一面墙，孩子在里面挖隧道。','rows'),((7203,8576),'磨坊前的场子',['sacks','cart','sacks','sacks','barrel','sacks'],'等磨的麦子排队，袋子上写着谁家的。','rows'),
     ((5800,8968),'晒玉米的场子',['tray','tray','tray','tray','tray','barrow'],'玉米摊成一格一格，每两个钟头翻一次。','rows'),((5629,8812),'修农具的场子',['plow','trestles','cart','logs','barrel','plow'],'犁坏了就拖来这里，修好了自己走不回去。','edge'),((5841,8795),'草垛场',['hay','hay','hay','feeder','hay','hay'],'草垛要堆得圆，不圆的会被隔壁笑一个冬天。','ring'),((5717,9018),'选种的场子',['table','jars','sacks','table','basket','sacks'],'最好的一把麦子留到明年，装在贴了年份的罐子里。','rows'),
     ((5150,7472),'换马的院子',['horse','trough','hay','horse','hay','trough'],'长途马车在这里换马，马的名字写在门上。','edge'),((5058,7555),'修车轮的院子',['cart','stump','cart','logs','barrel','cart'],'坏掉的车轮靠墙排着，最老的一个有人每年上油。','edge'),((4945,7603),'装货的院子',['crate','sacks','cart','crate','crate','sacks'],'上山的盐，下山的木炭，都在这里过秤。','rows'),
     ((10120,8563),'晒绳子的院子',['ropecoil','rack','ropecoil','ropecoil'],'新搓的绳子要晒三天，才不会记得自己打过的结。','edge'),((10115,8681),'补船桨的院子',['oars','sawhorse','lumber','oars'],'桨断在哪一段河，桨柄上就刻哪一段的名字。','edge'),((10100,8743),'渡口的货棚',['crate','sacks','barrel','crate'],'过河的东西先等天气，再等船。','edge'),
     ((20543,13352),'晒海苔的院子',['basket','table'],'海苔要趁早晨的太阳，中午就老了。','edge'),((20604,13491),'分拣海苔的院子',['jars','table','crate','basket'],'最黑最亮的那几张留给病人。','edge'),((11519,8438),'炒茶场',['fire','basket','tray','basket'],'铁锅烧到手背觉得烫，就可以下茶了。','edge'),((11302,8453),'晒茶梗的场子',['tray','basket','tray','sacks'],'茶梗晒干塞枕头，全村都睡得很好。','edge'),
     ((3465,10433),'翻新木船的空地',['lumber','paintpots','trestles','boat'],'船底朝天晾着，猫住在下面。','edge'),((3345,10457),'补帆的空地',['sailrolls','sailcloth','table','ropecoil'],'帆太大，只能在外面补。风一来大家一起坐上去。','edge')]
    for (x,y),t,kit,d,how in J:
        P=Point(x,y);z=min((a for a in AR if a['k'] in('yard','court','court_d','gravelc','step') and a['g'].geom_type=='Polygon' and a['g'].area>300),key=lambda a:a['g'].distance(P)*10+a['g'].centroid.distance(P))
        if z['g'].distance(P)>12: print('   no yard at',x,y);continue
        z['t'],z['d']=t,d;g=z['g'].buffer(-2.4);m=list(g.minimum_rotated_rectangle.exterior.coords);a=math.atan2(m[1][1]-m[0][1],m[1][0]-m[0][0]);c=g.centroid;own=[b['g'].buffer(1.6) for b in BL if b['g'].distance(z['g'])<4]+[r['l'].buffer(r['w']/2+1) for r in RD if r['l'].distance(z['g'])<2];S=[]
        if how=='ring': R=min(math.dist(m[0],m[1]),math.dist(m[1],m[2]))*.33;S=[(c.x+R*math.cos(q*math.pi/5),c.y+R*math.sin(q*math.pi/5),q*math.pi/5) for q in range(10)]+[(c.x,c.y,0)]
        elif how=='rows': S=[(c.x+math.cos(a)*u*4.6-math.sin(a)*v*4.4,c.y+math.sin(a)*u*4.6+math.cos(a)*v*4.4,a) for u in range(-3,4) for v in(-1,0,1)]
        else: S=[(q.x,q.y,a) for q in(g.exterior.interpolate(i/11,normalized=True) for i in range(11))]
        PT[:]=[p for p in PT if not(p[0] in('hay','pitchmark','barrel','cart') and z['g'].contains(Point(p[1],p[2])))];n=0
        for i,(u,v,b) in enumerate(S):
            if g.buffer(.3).contains(Point(u,v)) and not any(o.contains(Point(u,v)) for o in own): pt(kit[(0 if how=='ring' and i==10 else 1+i%(len(kit)-1))] if how=='ring' else kit[i%len(kit)],u,v,b,.95);n+=1
        _n9['yards with their own work']+=1
    for x,y in((5085,7303),(4960,7408)):                 # the pastures of the post horses get a rail fence and horses
        z=min((a for a in AR if 4000<a['g'].area<12000 and a['g'].distance(Point(x,y))<5),key=lambda a:a['g'].area,default=None)
        if z is None: continue
        z['t'],z['d']='驿马的草地','跑累的马在这里歇三天，第四天自己走到门口。';e=LineString(z['g'].exterior.coords);RR=[r['l'].buffer(3.2) for r in RD if r['l'].distance(z['g'])<3];e=e.difference(unary_union(RR)) if RR else e;[LN.append(dict(k='fence',l=u)) for u in getattr(e,'geoms',[e]) if u.length>4]
        c=z['g'].centroid;[pt(('horse','horse','round','horse','trough','hay')[i%6],c.x+math.cos(i*2.4)*(6+i*2.3),c.y+math.sin(i*2.4)*(6+i*1.7),i*1.3) for i in range(12) if z['g'].buffer(-4).contains(Point(c.x+math.cos(i*2.4)*(6+i*2.3),c.y+math.sin(i*2.4)*(6+i*1.7)))]
print('sitefix9',len(_fx),dict(_n9),flush=True)
exec(open('/tmp/h/ancient.py').read())

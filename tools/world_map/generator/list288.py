# second half of list287 (same run): what stood round the old houses gives way or moves along with the new rows
DV={'dve','dvg','dvf','dvc','dvb','dvl','dvs','dvp','dvd'};ROOFK={'roofgear','watertank','roofsun','roofgarden','solar','chimney','steam','helipad','solarrow'}
_new=[u for q in _newb for u in q[1]];_by=dict(_newb)
_take=lambda g:[t for t in ([_done[int(j)] for j in _uu.query(g,'intersects')]+[_strip[int(j)] for j in _ST.query(g,'intersects')])]
# 1. drives of the rebuilt houses: parking is found elsewhere (homefix), the ground becomes yard
_RT2=shapely.STRtree([_OLD[i] for i in _rows]);_ri=list(_rows);dd=[]
_keepH=shapely.STRtree([g for j,g in enumerate(_OLD) if j not in _rows])
for n,a in enumerate(AR):
    if a['k'] not in DV: continue
    t=_take(a['g']);cov=sum(z.intersection(a['g']).area for z in t)
    if cov>.12*a['g'].area or (len(_RT2.query(a['g'],'dwithin',distance=1.2)) and not len(_keepH.query(a['g'],'dwithin',distance=1.2))): dd.append(n)
_DG=[AR[n]['g'] for n in dd];_DT=shapely.STRtree(_DG);_freed=[]
for i,U in _newb:
    now=unary_union([u['g'].buffer(.01,join_style=2) for u in U]+[s_ for s_ in _take(_OLD[i].buffer(1))]);_freed+=[(q,i) for q in _pp(_OLD[i].difference(now),.4)]
# 2. yards give way to the rows, take in the freed ground behind them
cutn=0
for n,a in enumerate(AR):
    if a['k'] in DV or a['k'] in('water','river','lake','pond','canal','sea','urban','park') : continue
    if a['g'].area>20000: continue
    t=_take(a['g'])
    if not t: continue
    g=a['g'].difference(unary_union([z.buffer(.02,join_style=2) for z in t]));P=sorted(_pp(g.buffer(-.15,join_style=2).buffer(.15,join_style=2),1.2),key=lambda q:-q.area);cutn+=1
    if P:
        a['g']=P[0]
        for q in P[1:]:
            if q.area>3: _freed.append((q,None))
    else: a['g']=Polygon([(0,0),(.01,0),(0,.01)])
_DG2=[]
for q in _DG:
    t=_take(q)+[_OLD[int(j)] for j in _BT.query(q,'intersects') if int(j) not in _rows]
    _DG2+=_pp(q.difference(unary_union(t)) if t else q,1.)
for n in sorted(dd,reverse=True): del AR[n]
_yi=[n for n,a in enumerate(AR) if a.get('yd') and a['k'] not in('park','quay') and a['g'].area>1];_YT=shapely.STRtree([AR[n]['g'] for n in _yi]);_Y={};_left=[]
for q,i in _freed+[(q,None) for q in _DG2]:
    best=max(((q.buffer(1.2).intersection(AR[_yi[int(j)]]['g']).area,_yi[int(j)]) for j in _YT.query(q,'dwithin',distance=1.)),default=(0,None))
    if best[0]>.3: _Y.setdefault(best[1],[]).append(q)
    elif q.area>5: _left.append((q,i))
_solid=lambda g:unary_union(_take(g)+[_OLD[int(j)] for j in _BT.query(g,'intersects') if int(j) not in _rows]+[S['w'][int(j)] for j in _WT.query(g,'intersects')]+[_MM[int(j)] for j in _MT.query(g,'intersects')])
for n,L in _Y.items():
    g=unary_union([AR[n]['g']]+[q.buffer(.05,join_style=2) for q in L]).buffer(.55,join_style=2).buffer(-.55,join_style=2);g=g.difference(_solid(g)).buffer(-.12,join_style=2).buffer(.12,join_style=2);P=sorted(_pp(g,.5),key=lambda q:-q.area)
    if P: AR[n]['g']=P[0]
_LU=_pp(unary_union([q.buffer(.4,join_style=2) for q,_ in _left]).buffer(-.35,join_style=2),9);_ci=0
for q in _LU:
    q=q.difference(_solid(q));ov=[AR[_yi[int(j)]]['g'] for j in _YT.query(q,'intersects')];q=q.difference(unary_union(ov)) if ov else q
    for z in _pp(q.buffer(-.4).buffer(.4),9):
        j=int(_BT.nearest(z.centroid));AR.append(dict(k='court',g=z,yd=1,a=BL[j]['parts'][0][4],t='店后面的小院',d='堆箱子和放单车的地方。',pri=1.95));_ci+=1
print('drives gone',len(dd),'yards cut',cutn,'grown',len(_Y),'new courts',_ci)
# 3. path surfaces, walls and hedges
fc=0;_nf=[]
for f in S['f']:
    t=_take(f)
    if not t: _nf.append(f);continue
    P=_pp(f.difference(unary_union([z.buffer(.03,join_style=2) for z in t])),2.5 if f.area<40 else .8);fc+=1
    _nf+=[p for p in P if p.area>9 or len(_keepH.query(p,'dwithin',distance=.4))]
S['f'][:]=_nf;lc=0;_nl=[]
for l in LN:
    if l['k'] not in('hedge','fence','lowwall','wall','stonewall','bamboo','picket','adobewall','whitewall','mudwall','wall2'): _nl.append(l);continue
    t=_take(l['l'])
    if not t: _nl.append(l);continue
    r=l['l'].difference(unary_union([z.buffer(.3,join_style=2) for z in t]));lc+=1
    for q in getattr(r,'geoms',[r]):
        if q.geom_type=='LineString' and q.length>1.6: _nl.append(dict(l,l=q))
LN[:]=_nl
# 4. things
GONE={'gdoor','dropk'};KEEPS={'lamp','bin','tactile','signal','walksig','bs_pole','busbox','grate','hydrant','letterbox','signpost','mapboard','yield','giveway','noentry','oneway','stopline','neon_a','neon_b','neon_c','neon_d','neon_e'};CARS={'car','car2','car_r','car_w','car_g','car_v','car_y','van','cport_v','cport_w','cport_g','bay','bayg','baya','bayb','bayh','solcan'};TREES={'round','sakura','redmaple','maple','ginkgo','birch','palm','pine','jpine','olive','orange_t','tree','cloudtree','bush','banana'}
_OT=shapely.STRtree([_OLD[i] for i in _rows]);out=[];pc=Counter()
for p in PT:
    c=Point(p[1],p[2]);u=_uu.query(c,'dwithin',distance=1.9);st=len(_ST.query(c,'dwithin',distance=.3));dv=_DT.query(c,'dwithin',distance=.9)
    old=len(_OT.query(c,'intersects'))
    if not len(u) and not st and not len(dv) and not old: out.append(p);continue
    inside=any(_done[int(j)].contains(c) for j in u);near=min([_done[int(j)].distance(c) for j in u] or [9])
    if p[0] in GONE and (len(dv) or inside or st or near<2.2): pc['gone']+=1;continue
    if p[0] in CARS and len(dv): pc['cars']+=1;continue
    if p[0] in ROOFK or p[0].startswith('neonw'):
        if inside and p[0] in('chimney','roofgear','steam') and any(_done[int(j)].buffer(-1).contains(c) for j in u): out.append(p)
        else: pc['roof']+=1
        continue
    if old and not inside and not st and p[0] not in TREES: pc['roof']+=1;continue
    if inside: pc['inside']+=1;continue
    if st and p[0] not in KEEPS: pc['on pavement']+=1;continue
    if p[0] in CARS and near<1.9 and not len(_MT.query(c,'intersects')): pc['cars']+=1;continue
    if p[0] in TREES and near<1.7: pc['tree']+=1;continue
    out.append(p)
PT[:]=out
# kerbs lowered for a drive that is gone
_dk=[n for n,p in enumerate(PT) if p[0]=='dropk' and len(_DT.query(Point(p[1],p[2]),'dwithin',distance=6)) and not any(a['k'] in DV and a['g'].distance(Point(p[1],p[2]))<4 for a in (AR[int(j)] for j in []))]
_dv2=shapely.STRtree([a['g'] for a in AR if a['k'] in DV or a['k'] in('yard','pyard','parking')])
_dk=[n for n in _dk if not len(_dv2.query(Point(PT[n][1],PT[n][2]),'dwithin',distance=4.5))]
for n in reversed(_dk): del PT[n]
# 5. awnings and what the shops put outside
G=lambda *a:list(a);EAT=[('cafeset',-1,.2,.88),('cafeset',1,.2,.88)];VEG=[('basket',-1,-.3,.9),('basket',-1,.6,.9),('crate',1,.1,.8),('sacks',1,1.2,.5)]
GD={'餐厅':EAT,'咖啡馆':EAT,'面包店':[('cafeset',-1,.3,.85),('board',1,.4,.5)],'茶馆':[('tableset',-1,.3,.68),('planter',1,.3,.8)],'小吃铺':[('tableset',-1,.3,.68),('tableset',1,.3,.68)],'拉面店':[('board',-1,.3,.5),('bench',1,.5,.8)],'面馆':[('board',-1,.3,.5),('bench',1,.5,.8)],'热汤店':[('tableset',1,.3,.68)],'冰淇淋店':[('umbrella',-1,.5,.5),('bench',1,.5,.8)],'点心铺':[('st_sweet',-1,.4,.62),('board',1,.3,.5)],'花店':[('flowerbox',-1,0,.95),('pottedtree',1,0,.8),('basket',1,1,.9),('planter',1,-.95,.8)],'杂货店':VEG,'便利店':[('vending',-1,.4,.9)],'水果铺':[('st_fruit',-1,.4,.62),('basket',1,0,.9),('crate',1,1,.8)],'椰枣铺':[('st_fruit',-1,.4,.62),('sacks',1,.4,.55)],'香料铺':[('st_spice',-1,.4,.62),('sacks',1,.4,.55)],'布店':[('st_cloth',-1,.4,.62)],'服装店':[('st_cloth',1,.4,.62)],'地毯铺':[('rug',-1,.3,.7),('rug_b',1,.4,.7)],'陶器铺':[('jars',-1,.3,.85),('pot',1,0,.9),('pot',1,1,.7)],'铜器铺':[('jars',1,.3,.85)],'木匠铺':[('trestles',-1,.6,.5),('stump',1,.5,.25)],'木屐铺':[('bench',1,.5,.8)],'鱼铺':[('fishbox',-1,.4,.6),('barrel',1,.2,.8)],'渔具店':[('barrel',-1,.2,.8),('ropecoil',1,.4,.8)],'船具店':[('anchor',-1,.4,.6),('ropecoil',1,.4,.8)],'旧书店':[('table',-1,.4,.55),('bench',1,.6,.75)],'书店':[('table',-1,.4,.55)],'药铺':[('planter',-1,.2,.8)],'酱油铺':[('jars',-1,.3,.9),('barrel',1,.2,.8)],'修理铺':[('bike',-1,.4,.9),('tyre',1,.2,.8)],'蘑菇铺':VEG[:3],'伞铺':[('umbrella',1,.6,.45)]}
SO=[[('planter',-1,.3,.8),('planter',1,.3,.8)],[('board',1,.5,.5)],[('pottedtree',-1,.3,.7)],[('bench',1,.6,.8)]];_PK=shapely.STRtree([Point(p[1],p[2]) for p in PT]);aw=gd=0
for i,U in _newb:
    for u in U:
        p=u['parts'][0];rng=_seed(u);f,g=_lf(p[0],p[1],p[4]);w,d=p[2],p[3];FV=-d/2
        near=[PT[int(j)] for j in _PK.query(u['g'],'dwithin',distance=5)];gap=lambda x,y,r:all(math.hypot(q[1]-x,q[2]-y)>r for q in near if q[0] not in('grate','tactile'))
        if rng.random()<.72:
            kd,W0=('awl',5.) if w>6 else ('aws',3.5);sc=min(1.15,(w-.7)/W0)
            if kd=='aws' and w<4: sc=min(sc,.9)
            x,y=g(0,FV+.06);PT.append((f'{kd}_{rng.randrange(8)}',x,y,p[4]+math.pi,sc));aw+=1
        L=GD.get(u['use']) or (rng.choice(SO) if rng.random()<.45 else None)
        if not L or u['use'] not in('餐厅','花店','咖啡馆','水果铺') and rng.random()<.25: continue
        du=f(*u['door'])[0]
        for kd,sd,off,sc in L:
            UU=du+sd*(1.75+off);V=FV-(1.35 if kd not in('board','bench') else 1.1);x,y=g(UU,V)
            if not -w/2+.5<UU<w/2-.5 or not gap(x,y,1.7) or not len(_WT.query(Point(x,y),'dwithin',distance=.1)) and not len(_ST.query(Point(x,y),'dwithin',distance=.1)): continue
            PT.append((kd,x,y,p[4],sc));gd+=1
# shops that stay in their old house, and the rows built before, get an awning where the front reaches the pavement
_WT3=shapely.STRtree(S['w']);_PK=shapely.STRtree([Point(p[1],p[2]) for p in PT]);aw2=0;_nms=set(sum(USE.values(),[]))|{'店铺','餐厅','楼下店铺，楼上住家','手工作坊'};_zz={t:unary_union([c,m]) for t,(c,m) in _Z.items()};[shapely.prepare(z) for z in _zz.values()]
for i,b in enumerate(BL):
    if i in _rows or b.get('use') not in _nms or not b.get('door') or b['parts'][0][5] in('cone','round','dome') or not any(z.contains(b['g'].centroid) for z in _zz.values()): continue
    rng=_seed(b);x,y=b['door']
    if rng.random()<.3: continue
    for p in b['parts']:
        f,g=_lf(p[0],p[1],p[4]);u,v=f(x,y);D=[abs(v+p[3]/2),abs(v-p[3]/2),abs(u+p[2]/2),abs(u-p[2]/2)];s_=min(range(4),key=lambda t:D[t])
        if D[s_]>.6 or not(abs(u)<=p[2]/2+.6 and abs(v)<=p[3]/2+.6): continue
        W_=p[2] if s_<2 else p[3];off=p[3]/2 if s_<2 else p[2]/2;t_=u if s_<2 else v;kd,W0=('awl',5.) if W_>6 else ('aws',3.5);t_=max(-W_/2+W0/2+.3,min(W_/2-W0/2-.3,t_))
        if W_<W0+.6: continue
        q={0:(t_,-off+.06),1:(t_,off-.06),2:(-off+.06,t_),3:(off-.06,t_)}[s_];o={0:(t_,-off-1.),1:(t_,off+1.),2:(-off-1.,t_),3:(off+1.,t_)}[s_];P=Point(g(*o))
        if not len(_WT3.query(P,'dwithin',distance=1.6)) or len(_MT.query(P,'dwithin',distance=.5)) or any(int(j)!=i and _OLD[int(j)].distance(P)<.9 for j in _BT.query(P,'dwithin',distance=1)) or any(PT[int(j)][0] in TREES or PT[int(j)][0] in('lamp','bs_town') or PT[int(j)][0].startswith(('aw','cport')) for j in _PK.query(P,'dwithin',distance=2.2)): break
        PT.append((f'{kd}_{rng.randrange(8)}',*g(*q),p[4]+{0:math.pi,1:0,2:math.pi/2,3:-math.pi/2}[s_],1.));aw2+=1;break
print('awnings on old shops',aw2)
print('path pieces',fc,'walls cut',lc,'things',dict(pc),'kerbs',len(_dk),'awnings',aw,'goods',gd)
for i in sorted(_rows,reverse=True): del BL[i]
BL.extend(_new)
for b in BL:
    for k in('a','n','use','town'): b.setdefault(k,None)

# where people cross a road: zebras over the whole width and square to it, islands in wide roads, traffic lights at the big crossings, foot bridges. Traffic keeps left, as in the game. exec'd in joints.py after parks.py
_zb=[p for p in PT if p[0]=='zebra'];PT[:]=[p for p in PT if p[0] not in('signal',) and not(p[0]=='zebra' and p[4]>=.6)]
Z=[];XREC=[];CX=[];_wu=STRtree([g for g in poly(WKU)]) if not hasattr(WKU,'geoms') else STRtree(list(WKU.geoms));_wp=_wu.geometries;CAPS={}
_xh=[b['g'] for b in BL if b['k'] not in('arcade','canopy')];_xt=STRtree(_xh);_rlx=[r['l'] for r in W['rails']];_rlt=STRtree(_rlx)
def onwalk(x,y,d=1.1): return len(_wu.query(Point(x,y),predicate='dwithin',distance=d))>0
def across(r,s):
    """the carriageway cut square across at s: centre, half width on both sides"""
    l=r['l'];p=l.interpolate(s);t=dirat(l,s);n=(-math.sin(t),math.cos(t));R=r['w']/2+5;c=LineString([(p.x-n[0]*R,p.y-n[1]*R),(p.x+n[0]*R,p.y+n[1]*R)])
    g=_uu([UP[i].intersection(c) for i in UT.query(c,predicate='intersects')]);g=[u for u in getattr(g,'geoms',[g]) if u.geom_type=='LineString' and u.distance(p)<.3]
    if not g: return None
    u=max(g,key=lambda u:u.length);return u.interpolate(.5,normalized=True),u.length,t,n
_uez=STRtree(ED)
def zebra(r,s,why,step=0,near=15,need=True):
    l=r['l']
    for k in range(14):                                  # away from the rounded corner until the road has its own width over the whole length of the stripes
        q=s+step*k*.9
        if not 3<q<l.length-3: return None
        a=across(r,q)
        if a is None: return None
        if a[1]>r['w']+1.3: continue
        v=[across(r,q+d) for d in(-1.7,1.7) if 1<q+d<l.length-1]
        if all(z and abs(z[1]-a[1])<.3 and z[0].distance(l)<abs(a[0].distance(l))+.25 for z in v) and all(min((ED[i].distance(Point(a[0].x+a[3][0]*a[1]/2*j,a[0].y+a[3][1]*a[1]/2*j)) for i in _uez.query(Point(a[0].x+a[3][0]*a[1]/2*j,a[0].y+a[3][1]*a[1]/2*j).buffer(.7))),default=9)<.6 for j in(1,-1)): break
    else: return None
    p,w,t,n=a
    if any(math.dist((p.x,p.y),(q_['x'],q_['y']))<q_['半径']+6 for q_ in W.get('rbt') or []): return None     # nobody walks over a ring: people cross the roads that lead to it
    if any(math.dist((p.x,p.y),z[:2])<near for z in Z): return None
    bz=bridged(r)
    if bz is not None and bz.contains(p) or w<4: return None
    e=[(p.x+n[0]*(w/2+1.2)*k,p.y+n[1]*(w/2+1.2)*k) for k in(1,-1)];ok=[onwalk(*z) for z in e]
    if need and not any(ok): return None
    if any(len(_xt.query(Point(z),predicate='dwithin',distance=.55)) for z in e): NT['zebra would end at a wall, left out']+=1;return None
    if len(_rlt.query(p.buffer(7),predicate='intersects')) : return None
    Z.append((p.x,p.y));isl=w>=11
    if isl:
        for k in(1,-1):
            h=(w-1.9)/2;m=round(h);CX.append((f'zeb{max(4,min(16,m))}',p.x+n[0]*k*(w/2-h/2),p.y+n[1]*k*(w/2-h/2),t+math.pi/2,h/max(4,min(16,m))))
        CX.append(('refuge',p.x,p.y,t,1));NT['island in the road']+=1
    else: m=max(4,min(16,round(w)));CX.append((f'zeb{m}',p.x,p.y,t+math.pi/2,w/m))
    for z,o in zip(e,ok):
        if o: CX.append(('tactile',p.x+(z[0]-p.x)*(w/2+.75)/(w/2+1.2),p.y+(z[1]-p.y)*(w/2+.75)/(w/2+1.2),t,1))
    XREC.append(dict(x=round(p.x,1),y=round(p.y,1),路=r['n'] or '',宽=round(w,1),安全岛=isl,为什么=why));NT['zebra']+=1;return p,w,t,n,q,e,ok
RT=STRtree([r['l'] for r in RD]);_rid={id(r):i for i,r in enumerate(RD)}
# ---- lights first: the junctions where the big roads of the four big towns meet
BIG=[]
for n_,x_,y_,R_ in(('小叶镇',8900,7000,1000),('旧城区',9930,10000,1000),('枫林城',24620,6700,1050),('星川',25500,10400,1150),('灯河港',23900,13350,700),('白鹤城',25900,11950,600)): BIG.append((n_,x_,y_,R_))
def arms(p,ks,mx):
    o=[]
    for k in ks:
        r=RN[k];l=r['l'];s=l.project(p)
        for d in(1,-1):
            L=l.length-s if d>0 else s
            if L>26: o.append((r,s,d,mx))
    return o
SIGN=[]
for p,mx,ks in sorted(NDC,key=lambda z:-z[1]):
    tn=next((b[0] for b in BIG if math.dist(b[1:3],(p.x,p.y))<b[3]),None);A=arms(p,ks,mx)
    big={id(a[0]) for a in A if a[0]['c'] in('main','hw')};rich=[a for a in A if a[0]['c'] in('main','hw','street') and a[0]['w']>=6.6]
    if not tn or len(rich)<3 or len(big)<1 or (len(big)<2 and mx<11.5) or tn in('灯河港','白鹤城') and len(big)<2 or any(math.dist((p.x,p.y),z[:2])<150 for z in SIGN) or sum(math.dist((p.x,p.y),z[:2])<1200 for z in SIGN)>=9: continue
    got=[]
    for r,s,d,m in rich:
        z=zebra(r,s+d*(m/2+3.6),'红绿灯路口',d,7)
        if z: got.append((r,d,z))
    if len(got)<3:
        NT['junction too tight for lights']+=1
        if len(got)<2: continue
    SIGN.append((p.x,p.y,tn,len(got)));dirs=[]
    for r,d,(q,w,t,n,s,e,ok) in got:
        h=(math.cos(t)*-d,math.sin(t)*-d);lf=(h[1],-h[0]);sx,sy=q.x-h[0]*2.9,q.y-h[1]*2.9                 # h: towards the crossing; lf: its left
        CX.append(('stopline',sx+lf[0]*w/4,sy+lf[1]*w/4,t+math.pi/2,(w/2-.5)/4));a=(sx+lf[0]*(w/2+.8),sy+lf[1]*(w/2+.8));CX.append(('signal',*a,0,1))
        for k,(z,o_) in enumerate(zip(e,ok)):
            if o_ : CX.append(('walksig',z[0]+math.cos(t)*2.*(1 if k else 1)*d,z[1]+math.sin(t)*2.*d,0,1))
        dirs.append(dict(路=r['n'] or '支路',从=round(math.degrees(math.atan2(-h[1],-h[0])))%360,宽=round(w,1)))
    ax=[z for z in dirs];g0=ax[0]['从'];pa=[z for z in ax if min(abs(z['从']-g0)%180,180-abs(z['从']-g0)%180)<45];pb=[z for z in ax if z not in pa]
    SIGN[-1]=(*SIGN[-1],dict(x=round(p.x,1),y=round(p.y,1),城=tn,灯号=[dict(绿灯=[z['路'] for z in pa],秒=38),dict(绿灯=[z['路'] for z in pb],秒=26)],黄灯秒=3,全红秒=2,行人='车停的那一边亮行人绿灯，最后 8 秒闪',巴士='巴士在 80 米内时，绿灯最多多留 8 秒',各方向=dirs));NT['crossing with lights']+=1
# ---- arms of the other town crossings
for i,r in enumerate(RD):
    if r['c'] not in('main','street') or not r.get('sw'): continue
    for e in(0,-1):
        p=Point(r['l'].coords[e]);o=[RD[j] for j in RT.query(p.buffer(1)) if j!=i and RD[j]['c'] in('main','street','hw') and RD[j]['l'].distance(p)<1]
        if not o or r['l'].length<30: continue
        w=max(q['w'] for q in o);am=sum(1 if min(q['l'].project(p),q['l'].length-q['l'].project(p))<2 else 2 for q in o)
        if am>=2: s=w/2+3.6;zebra(r,s if e==0 else r['l'].length-s,'路口',1 if e==0 else -1)
# ---- every other mouth in a town: people walk straight on along the pavement, on all sides of the crossing
for p,mx,ks in sorted(NDC,key=lambda z:-z[1]):
    A=arms(p,ks,mx);big_=[a for a in A if a[0]['c'] in('main','street')]
    if not big_ or len(A)<3 or not onwalk(p.x,p.y,mx/2+6): continue
    for r,s,d,m in A:
        if r['c'] in('hw','ramp') or not r.get('sw') or r['w']<4.2 or any(math.dist((p.x,p.y),z[:2])<20 for z in SIGN): continue
        zebra(r,s+d*(m/2+3.6),'路口',d,8)
# ---- in front of schools, markets, clinics, stations; at bus stops; where a foot path crosses
_car=[r for r in RD if r['c'] in('main','street','hw') or (r['c'] in('rural','lane') and r.get('sw') and r['w']>=6)];_crt=STRtree([r['l'] for r in _car])
def frontz(x,y,why,R,far,off=0):
    j=_crt.query_nearest(Point(x,y),max_distance=R)
    if not len(j): return
    r=_car[int(j[0])];s=r['l'].project(Point(x,y))
    if any(math.dist((x,y),z[:2])<far for z in Z): return
    for d in(0,8,-8,16,-16,26,-26):
        if any(math.dist((r['l'].interpolate(max(0,min(r['l'].length,s+off+d))).x,r['l'].interpolate(max(0,min(r['l'].length,s+off+d))).y),z[:2])<45 for z in SIGN): continue
        if zebra(r,s+off+d,why,1 if d>=0 else -1,far*.6): return
for b in BL:
    c=b['g'].centroid;u=(b.get('n') or '')+(b.get('use') or '')
    if b['k']=='school' or any(z in u for z in('学校','小学','中学','学堂','幼儿')): frontz(c.x,c.y,'学校门口',95,75)
    elif any(z in u for z in('市场','早市','超市','医院','诊所','图书馆','百货','邮局','面包','餐馆','食堂','杂货','药铺','药房','幼儿园','消防','市政','剧场','电影院','博物馆','澡堂','旅馆')): frontz(c.x,c.y,'店和医院门口',60,60)
    elif b['k']=='station' and b.get('n'): frontz(c.x,c.y,'车站门口',90,60)
for p in list(PT):
    if p[0]=='bs_pole': frontz(p[1],p[2],'巴士站',12,60,9)
for i,r in enumerate(RD):
    if r['c'] not in('path','ped','alley','steps','trail'): continue
    for j in RT.query(r['l'],predicate='intersects'):
        o=RD[j]
        if o['c'] not in('main','street','hw') and not(o['c']=='rural' and o.get('sw')): continue
        x=r['l'].intersection(o['l']);x=x if x.geom_type=='Point' else x.centroid
        if x.is_empty: continue
        s=r['l'].project(x);bz=bridged(r)
        if bz is not None and bz.contains(x): continue
        if any(math.dist((x.x,x.y),z[:2])<48 for z in SIGN): continue
        if 6<s<r['l'].length-6 or o['c'] in('main','street'): zebra(o,o['l'].project(x),'步道过马路',1,need=o['c']!='hw')
for a in AR:                                             # parks, squares, car parks and quays: at their side of the road
    if a['k'] in('park','plaza','parking','quay','schoolyard','pier') and a['g'].area>300:
        j=_crt.query_nearest(a['g'],max_distance=16)
        if len(j): q=shapely.shortest_line(_car[int(j[0])]['l'],a['g']).coords[-1];frontz(*q,dict(park='公园门口',plaza='广场边',parking='停车场出口',schoolyard='学校门口').get(a['k'],'码头边'),20,55)
for r in _car:                                           # nobody walks more than about a hundred metres along a street to find a crossing
    if r['c']=='hw' or not r.get('sw') or r['l'].length<90: continue
    l=r['l'];on=sorted([0]+[l.project(Point(z)) for z in Z if l.distance(Point(z))<2]+[l.length])
    for a_,b_ in zip(on,on[1:]):
        n_=int((b_-a_)//105)
        for i in range(n_):
            s_=a_+(b_-a_)*(i+1)/(n_+1);q=l.interpolate(s_)
            if len(_xt.query(q,predicate='dwithin',distance=26))>=2: zebra(r,s_,'长街中段',1,42) or zebra(r,s_-9,'长街中段',-1,42)
# two zebras that lead from the same pavement to the same pavement, close to each other, do the same thing: one of them goes. With a side street between them they lead to different corners and both stay
_rank={'学校门口':0,'车站门口':1,'巴士站':2,'店和医院门口':3,'路口':4,'公园门口':5,'广场边':6,'码头边':6,'停车场出口':7,'步道过马路':5,'长街中段':8};_n3=[(p,mx) for p,mx,ks in NDC if len(arms(p,ks,mx))+sum(min(RN[k]['l'].project(p),RN[k]['l'].length-RN[k]['l'].project(p))<=26 for k in ks)>=3];_n3t=STRtree([p for p,_ in _n3])
for r in W.pop('ringz',[]):                              # where a pavement ends at a roundabout one crosses to the other side of the road
    for z in W['rbt']:
        C_=Point(z['x'],z['y'])
        for e in(0,-1):
            if abs(C_.distance(Point(r['l'].coords[e]))-z['半径'])<4 and r['l'].length>40: zebra(r,15 if e==0 else r['l'].length-15,'人行道到圆环为止',step=2)
_go=set();_xp=[Point(z['x'],z['y']) for z in XREC];_xpt=STRtree(_xp)
def _dirz(p):
    j=_crt.query_nearest(p,max_distance=3)
    if not len(j): return None
    r=_car[int(j[0])];return r,r['l'].project(p),dirat(r['l'],r['l'].project(p))
_dz=[_dirz(p) for p in _xp]
for i in sorted(range(len(XREC)),key=lambda i:_rank.get(XREC[i]['为什么'],5)):
    if i in _go or _dz[i] is None: continue
    for j in _xpt.query(_xp[i],predicate='dwithin',distance=60):
        if j==i or j in _go or _dz[j] is None or _rank.get(XREC[j]['为什么'],5)<_rank.get(XREC[i]['为什么'],5): continue
        r,s,t=_dz[i];q,u,v=_dz[j]
        if q is not r and not(r.get('n') and r.get('n')==q.get('n')): continue
        if q is r: way=substring(r['l'],min(s,u),max(s,u))
        else:
            if abs(math.sin(t-v))>.5: continue
            way=LineString([_xp[i],_xp[j]])
        if way.length>64 or any(_n3[k][0].distance(way)<_n3[k][1]/2+1 and min(_n3[k][0].distance(_xp[i]),_n3[k][0].distance(_xp[j]))>2 and way.project(_n3[k][0]) not in(0,way.length) for k in _n3t.query(way,predicate='dwithin',distance=9)): continue
        _go.add(int(j));NT['second zebra to the same pavement taken out']+=1
if _go:
    _k=lambda p:int(_xpt.query_nearest(Point(p[1],p[2]))[0]);CX[:]=[p for p in CX if not((p[0].startswith('zeb') or p[0] in('tactile','refuge')) and _k(p) in _go and math.dist(p[1:3],(XREC[_k(p)]['x'],XREC[_k(p)]['y']))<XREC[_k(p)]['宽']/2+5)]
    print('zebras to the same place taken out',len(_go),[(XREC[i]['路'],XREC[i]['x'],XREC[i]['y'],XREC[i]['为什么']) for i in sorted(_go)][:60]);XREC[:]=[z for i,z in enumerate(XREC) if i not in _go]
for z_ in XREC:                                          # at schools the road rises to the height of the pavement; on busy wide streets there is a light
    if z_['为什么']=='学校门口': z_['抬高']=True;NT['raised crossing at a school']+=1
for i_ in range(len(CX)):
    pass
_sc=[z_ for z_ in XREC if z_['为什么']=='学校门口'];_add=[]
for z_ in _sc:
    k_=next((p for p in CX if p[0].startswith('zeb') and math.dist(p[1:3],(z_['x'],z_['y']))<z_['宽']*.4),None)
    if k_: _add.append(('rtable',z_['x'],z_['y'],k_[3],z_['宽']/8))
CX[:0]=_add
for z_ in XREC:
    if z_['为什么'] in('店和医院门口','车站门口','长街中段','公园门口') and z_['宽']>=9.5 and not any(math.dist((z_['x'],z_['y']),q[:2])<130 for q in SIGN):
        r=min((RD[j] for j in RT.query(Point(z_['x'],z_['y']),predicate='dwithin',distance=2)),key=lambda q:q['l'].distance(Point(z_['x'],z_['y'])),default=None)
        if r is None or r['c']!='main': continue
        a=across(r,r['l'].project(Point(z_['x'],z_['y'])))
        if a is None: continue
        q,w,t,n=a;z_['红绿灯']=True;NT['crossing with its own light']+=1
        for d in(1,-1):
            h=(math.cos(t)*-d,math.sin(t)*-d);lf=(h[1],-h[0]);sx,sy=q.x-h[0]*3.1,q.y-h[1]*3.1;CX.append(('stopline',sx+lf[0]*w/4,sy+lf[1]*w/4,t+math.pi/2,(w/2-.5)/4));CX.append(('signal',sx+lf[0]*(w/2+.8),sy+lf[1]*(w/2+.8),0,1))
            CX.append(('walksig',q.x+n[0]*d*(w/2+.9)+math.cos(t)*2*d,q.y+n[1]*d*(w/2+.9)+math.sin(t)*2*d,0,1))
# ---- foot bridges over the roads that are too wide or too fast to walk across
FBR=[];_nds=[(p.x,p.y,mx) for p,mx,_ in NDC];_lt=STRtree([l['l'] for l in LN]);_wt=STRtree([a['g'] for a in AR if a['k'] in('water','lake')])
FBN=[('雪口天桥',5133,1275),('东望天桥',16419,5422),('麦丘天桥',10739,6873),('湖口天桥',7396,8590),('西湾天桥',3413,10490),('岔口天桥',15057,6884),('镜湖天桥',7744,5005),('半岛天桥',14984,9752),('滨海天桥',9068,10661),('东岬天桥',18540,7385),('星川大街天桥',25560,10350),('电车街天桥',25410,11000),('站前街天桥',8371,7098),('旧城口天桥',10102,8654)]
for nm,x,y in FBN:
    best=None
    for r in RD:
        if r['c'] not in('hw','main') or r['w']<8.6 or r['l'].distance(Point(x,y))>90: continue
        l=r['l'];s0=l.project(Point(x,y))
        for d in range(-160,161,8):
            s=s0+d
            if not 24<s<l.length-24: continue
            a=across(r,s)
            if a is None or a[1]>r['w']+1: continue
            p,w,t,n=a;v=w/2+3.0
            if any(math.dist((p.x,p.y),z[:2])<z[2]/2+17 for z in _nds) or any(math.dist((p.x,p.y),z[:2])<26 for z in Z) or len(_rlt.query(p.buffer(16),predicate='intersects')): continue
            bz=bridged(r)
            if bz is not None and bz.buffer(8).contains(p): continue
            wk=sum(onwalk(p.x+n[0]*k*(w/2+1.4),p.y+n[1]*k*(w/2+1.4)) for k in(1,-1))
            for su in(1,-1):
                ux,uy=math.cos(t)*su,math.sin(t)*su;Fb=lambda u,v:(p.x+ux*u+n[0]*v,p.y+uy*u+n[1]*v)
                foot_=[Polygon([Fb(-4.6,k*(w/2+.2)),Fb(13.5,k*(w/2+.2)),Fb(13.5,k*(w/2+6.6)),Fb(-4.6,k*(w/2+6.6))]) for k in(1,-1)]
                if W.get('hwy') is not None and any(W['hwy']['l'].distance(g)<19 for g in foot_): continue       # its foot never stands on the motorway
                if any(len(_xt.query(g,predicate='intersects')) or len(_wt.query(g,predicate='intersects')) or len(UT.query(g.buffer(-.4),predicate='intersects')) for g in foot_): continue
                q=abs(d)-60*wk
                if best is None or q<best[0]: best=(q,r,p,w,t,n,su,wk)
    if best is None: print('no room for the foot bridge',nm);continue
    _,r,p,w,t,n,su,wk=best;ux,uy=math.cos(t)*su,math.sin(t)*su;Fb=lambda u,v:(p.x+ux*u+n[0]*v,p.y+uy*u+n[1]*v);pads=[]
    for k in(1,-1):
        g=Polygon([Fb(-4.4,k*(w/2+.02)),Fb(13.2,k*(w/2+.02)),Fb(13.2,k*(w/2+6.2)),Fb(-4.4,k*(w/2+6.2))]);pads.append(g);AR.append(dict(k='pkwalk',g=g.difference(_uu([_wp[i] for i in _wu.query(g,predicate='intersects')]).buffer(.02)),pri=3.35))
        CX.append(('fbstair',*Fb(7.1,k*(w/2+4.7)),math.atan2(uy,ux),1));CX.append(('fblift',*Fb(-2.8,k*(w/2+4.7)),t,1))
        if not onwalk(*Fb(0,k*(w/2+1.4))): r_=min((zz for zz in (_wu.query_nearest(Point(Fb(0,k*(w/2+1.4))),max_distance=120),) if len(zz)),default=None,key=lambda zz:0);NT['foot bridge end without a pavement']+=1
    dk=Polygon([Fb(-1.6,-(w/2+6)),Fb(1.6,-(w/2+6)),Fb(1.6,w/2+6),Fb(-1.6,w/2+6)]);c=dk.centroid;ang=math.atan2(n[1],n[0])
    BL.append(dict(parts=[(c.x,c.y,w+12,3.2,ang,'flat','#dfe3e2' if '星川' not in nm else '#c9d6da')],k='footbridge',n=nm,a=None,h=2,g=dk,use='过马路的天桥。走上去要三十二级，也有电梯。桥底离路面 5.2 米，巴士和货车都过得去',public=1));FBR.append(dict(名=nm,x=round(p.x,1),y=round(p.y,1),过哪条路=r['n'] or '',路宽=round(w,1),桥长=round(w+12,1),桥宽=3.2,桥底净高=5.2,上下='两边各一座楼梯、一部电梯',pads=pads));NT['foot bridge over a road']+=1
_pd=_uu([g for f in FBR for g in f['pads']]);PT[:]=[p for p in PT if p[0] in('zebra',) or not _pd.intersects(Point(p[1],p[2]).buffer(.6))] if FBR else PT
if FBR:
    for l in LN:
        if l['l'].intersects(_pd) and l['k'] not in('hv','seacable'):
            u=l['l'].difference(_pd.buffer(.4));u=max(getattr(u,'geoms',[u]),key=lambda q:q.length,default=u)
            if not u.is_empty and u.geom_type=='LineString': l['l']=u
# nothing stands in the way of somebody who steps off a zebra
_ze=STRtree([Point(p[1],p[2]).buffer(1.7) for p in CX if p[0]=='tactile']);_kp={'grate','bayg','bayh','arrow'};_n0=len(PT);PT[:]=[p for p in PT if p[0] in _kp or not len(_ze.query(Point(p[1],p[2]),predicate='intersects'))];NT['cleared at the end of a zebra']=_n0-len(PT)
for f in FBR: f.pop('pads')
CROSSN={z[0] for z in CX}|{'zebra'}
json.dump(dict(说明='车靠左走，和游戏一样。斑马线横过整条路，两端是黄色导盲砖和放低的路缘。',斑马线=XREC,红绿灯=[z[4] for z in SIGN],人行天桥=FBR),open('/tmp/h/crossings.json','w'),ensure_ascii=False)
_cz=STRtree([Point(z).buffer(4.3) for z in Z]);_mk=[]             # the centre line stops before a crossing
for s,l in W['surf']['mk']:
    q=[_cz.geometries[i] for i in _cz.query(l,predicate='intersects')]
    if q: l=l.difference(_uu(q))
    _mk+=[(s,u) for u in getattr(l,'geoms',[l]) if u.geom_type=='LineString' and u.length>4]
W['surf']['mk']=_mk
print('zebras',len(XREC),collections.Counter(z['为什么'] for z in XREC),'lights',collections.Counter(z[2] for z in SIGN),'foot bridges',[(f['名'],f['x'],f['y'],f['过哪条路']) for f in FBR]);PT.extend(CX)

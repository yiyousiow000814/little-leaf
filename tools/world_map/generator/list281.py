# buildings get the size they have in reality. Big blocks marked as one shop become a row of narrow shop houses;
# other houses that are too big are cut back from behind and from the sides, so that door and garage stay where they are.
import random,json,shapely
from shapely.geometry import Point,Polygon,LineString
from shapely.ops import unary_union
from shapely.affinity import rotate as _rot,translate as _tr
def _lf(cx,cy,a):
    c,s=math.cos(a),math.sin(a)
    return (lambda x,y:((x-cx)*c+(y-cy)*s,-(x-cx)*s+(y-cy)*c)),(lambda u,v:(cx+u*c-v*s,cy+u*s+v*c))
def _rect(p): 
    x,y,w,d,a=p[:5];_,g=_lf(x,y,a);return Polygon([g(-w/2,-d/2),g(w/2,-d/2),g(w/2,d/2),g(-w/2,d/2)])
_yi=[i for i,a in enumerate(AR) if a.get('yd') and a['k']!='park'];_YT=shapely.STRtree([AR[i]['g'] for i in _yi])
_pp=lambda g,a=0:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>a]
_OLD=[b['g'] for b in BL];_BT=shapely.STRtree(_OLD);z281=[];_moves=[];_dead=set();_newb=[]
for b in BL: b.setdefault('use',None)
ROOFK={'roofgear','watertank','roofsun','roofgarden','solar','chimney','steam','helipad','solarrow'}
_seed=lambda b:random.Random(int(b['g'].centroid.x*7)*1000003+int(b['g'].centroid.y*13))
# ---- 1. rows of shop houses
LOT={};_STRP=[];_STR=[];_WT=shapely.STRtree(S['w']);SHF=3.0;COL=['#8f9aa0','#c98f62','#b9694d','#7f8b6e','#a7775a','#6f7f8c','#c2a071','#9b6a58','#87796b']
USE=['店铺','店铺','杂货店','餐厅','面包店','茶馆','修理铺','店铺','小吃铺','店铺','手工作坊']
def _unit(o,cu,w,d,h,rf,a,g,base,rng):
    # o: point of the front line in the frame (u along the front, v into the plot)
    cx,cy=g(cu,d/2);p=(cx,cy,w,d,a,rf,base.get('col') or rng.choice(COL));b=dict(parts=[p],k=base['k'],n=base.get('n'),a=base.get('a'),h=h,use=base['use'],town=base.get('town'))
    if base.get('who'): b['who']=base['who']
    b['g']=_rect(p);u=base.get('du',cu+rng.choice([-.22,0,.22])*w);b['door']=g(u,0);b['dr']=(o,base.get('dt') or rng.choice([7,7,1,3]));return b
WID={'修钟铺':(6,8),'花店':(7,9),'家具店':(8,9),'邮局':(13,14),'电台':(9,12),'甜点房':(7.5,10),'点灯人小屋':(7,9)}
def _isrow(b):
    if b['g'].area<200 or not b.get('dr') or len(b['parts'])>2: return False
    if b.get('n') in WID or b.get('n')=='Little Leaf Café': return True
    return (b['k'] in('shop','public') and b['use'] in('楼下店铺，楼上住家','店铺')) or (b['use'] or '').startswith('转角的老房子') or b.get('n') in('拖拖木拖鞋铺','水姜温泉蛋','香料铺','抹茶铺','花瓣点心铺')
def _front(b):
    """frame of the front wall: origin at its left end seen in the frame, u along it, v into the block"""
    # the front is the wall towards the street of the address, not where the old door happened to be
    x,y=b['door'];o=b['dr'][0]
    rs=[r['l'] for r in RD if not r.get('gone') and r['c'] not in('path','alley','trail') and (r.get('n')==b['a'][0] if b.get('a') else r['w']>=7) and r['l'].distance(b['g'])<40]
    if rs and b.get('town'):
        r=min(rs,key=lambda l:l.distance(b['g']));ex=list(b['g'].exterior.coords) if len(b['parts'])==1 else []
        E=[(LineString(ex[i:i+2]).interpolate(.5,normalized=True),LineString(ex[i:i+2])) for i in range(len(ex)-1)]
        if E:
            m,l=min(E,key=lambda e:e[0].distance(r))
            if l.distance(Point(x,y))>.6:
                x,y=m.x,m.y;c=b['g'].centroid;o=math.atan2(y-c.y,x-c.x);print('door turned to the street',b.get('n'),b.get('a'),round(x),round(y))
    a=max(b['parts'],key=lambda p:p[2]*p[3])[4];q=round((o+math.pi/2-a)/(math.pi/2));a=a+q*math.pi/2   # v axis points away from the street
    f,g=_lf(x,y,a);P=[f(*c) for c in b['g'].exterior.coords];return a,f,g,min(p[0] for p in P),max(p[0] for p in P),min(p[1] for p in P),max(p[1] for p in P)
for i,b in enumerate(BL):
    if not _isrow(b): continue
    rng=_seed(b);a,f,g0,u0,u1,v0,v1=_front(b);o=a-math.pi/2;v0=0 if abs(v0)>1.5 else v0;sh=min(SHF,max(0,v1-v0-9.5)) if _WT.query(Polygon([g0(u0,v0-1.4),g0(u1,v0-1.4),g0(u1,v0),g0(u0,v0)]),'intersects').size else 0
    if sh: _STR.append((Polygon([g0(u0,v0-1.5),g0(u1,v0-1.5),g0(u1,v0+sh),g0(u0,v0+sh)]),sh))
    v0+=sh;LOT[i]=(a,g0,u0,u1,v0,v1);g=lambda u,v,_g=g0,_v=v0:_g(u,v+_v)
    n=b.get('n');cafe=n=='Little Leaf Café';w,d=(12,9) if cafe else WID.get(n,(rng.choice([6,6.5,7,7.5]),rng.choice([9,10,10.5,11])))
    w=min(w,u1-u0);d=min(d,v1-v0)
    base={k:b[k] for k in('k','n','a','use','town','who') if b.get(k)};base['dt']=b['dr'][1];base['col']=b['parts'][0][6]
    if b['k']=='shop' or (b['use'] or '').startswith('转角'): base['use']=b['use']
    trio={'家具店':(-1),'花店':0,'修钟铺':1}.get(n)
    if trio is not None: _newb.append(('trio',i));continue
    # place of the main unit: around its door, the rest of the front must be 0 or wide enough for whole units
    MIN=5.4;c=max(u0+w/2,min(u1-w/2,0));L=c-w/2-u0
    if cafe: U=[(c,w,d,base)]
    else:
        if 0<L<MIN: c=u0+w/2 if L<MIN/2 else min(u1-w/2,u0+MIN+w/2)
        R=u1-c-w/2
        if 0<R<MIN: c2=u1-w/2;c=c2 if c2-w/2-u0>=MIN or c2-w/2-u0<.05 else c
        if u1-c-w/2<MIN and u1-c-w/2>.05: w+=u1-c-w/2;c=u1-w/2
        if c-w/2-u0<MIN and c-w/2-u0>.05: e=c+w/2;w=e-u0;c=u0+w/2
        U=[(c,w,d,base)]
    if abs(c)>w/2-.9: pass
    else: base['du']=0
    def fill(p,q):
        L=q-p
        if L<MIN: return
        m=max(1,round(L/rng.uniform(6.2,7.6)))
        while L/m<MIN: m-=1
        ws=[1+rng.uniform(-.13,.13) for _ in range(m)];s=sum(ws);t=p
        for k in ws:
            k=k/s*L;U.append((t+k/2,k,min(v1-v0,rng.choice([8.5,9,9.5,10,11,12])),dict(k='shop' if b['k'] in('shop','public') else b['k'],use=rng.choice(USE),town=b.get('town'))));t+=k
    if cafe: fill(u0,c-9.6);fill(c+9.6,u1)
    else: fill(u0,c-w/2);fill(c+w/2,u1)
    out=[_unit(o,cu,ww,min(dd,v1-v0),b['h'] if bs is base else rng.choice([2,2,3] if b['h']>1 else [1,2]),'gable' if b['k']!='adobe' else 'flat',a,g,bs,rng) for cu,ww,dd,bs in U]
    _newb.append((i,out))
# the three shops of the user's picture stand in one row: furniture, flowers, clocks from west to east, the flower shop in the middle
T={BL[i]['n']:BL[i] for t,i in[(q[0],q[1]) for q in _newb if q[0]=='trio']}
if len(T)==3:
    idx={BL[i]['n']:i for t,i in[(q[0],q[1]) for q in _newb if q[0]=='trio']};_newb=[q for q in _newb if q[0]!='trio']
    F=[]
    for n in('家具店','花店','修钟铺'):
        a,f,g,u0,u1,v0,v1=_front(T[n]);e=[g(u0,v0),g(u1,v0)];F+=sorted(e)
    line=LineString([F[0]]+[(( F[1][0]+F[2][0])/2,(F[1][1]+F[2][1])/2),((F[3][0]+F[4][0])/2,(F[3][1]+F[4][1])/2)]+[F[5]]);line=line.parallel_offset(SHF,'right' if line.coords[0][0]>line.coords[-1][0] else 'left');line=LineString(line.coords[::-1]) if line.coords[0][0]>line.coords[-1][0] else line;rng=random.Random(281)
    m=line.project(Point(T['花店']['door']));at=m-3.5;U=[]
    U+=[(m-3.5-4,8,9,'家具店'),(m,7,9.6,'花店'),(m+3.5+3,6,8,'修钟铺')]
    def fill(p,q):
        L=q-p;k=round(L/6.9);ws=[1+rng.uniform(-.13,.13) for _ in range(k)];s=sum(ws);t=p
        for w in ws: w=w/s*L;U.append((t+w/2,w,rng.choice([9,9.5,10,11,12]),None));t+=w
    fill(0,m-11.5-3.2);fill(m+9.5+3.2,line.length)
    out={n:[] for n in T}
    for t,w,d,n in U:
        p,q=line.interpolate(max(0,t-w/2)),line.interpolate(min(line.length,t+w/2));a=math.atan2(q.y-p.y,q.x-p.x);c=((p.x+q.x)/2,(p.y+q.y)/2);_,g=_lf(*c,a)
        if n: b=T[n];base={k:b[k] for k in('k','n','a','use','town','who') if b.get(k)};base.update(dt=7,du=0,col=b['parts'][0][6])
        else: base=dict(k='shop',use=rng.choice(USE),town=1)
        u=_unit(a-math.pi/2,0,w+.06,d,2 if n else rng.choice([2,2,3]),'gable',a,g,base,rng)
        out[n or min(T,key=lambda k:T[k]['g'].distance(u['g'].centroid))].append(u)
    for n in T: _newb.append((idx[n],out[n]))
print('rows',len(_newb),'units',sum(len(q[1]) for q in _newb))
# ---- 1b. a wide pavement before the shops: two metres at the wall for the goods, the rest to walk
_ground=unary_union([m for k in S['m'] for m in S['m'][k] if m.intersects(shapely.box(8500,6800,9300,7350))]);_ws=unary_union([p.buffer(4.2,join_style=2) for p,_ in _STR]).buffer(-4.2,join_style=2);wid=0
_uu=unary_union([u['g'] for q in _newb for u in q[1]])
_oth=unary_union([b['g'] for i,b in enumerate(BL) if i not in {q[0] for q in _newb} and b['g'].distance(_ws)<3])
for q in _pp(_ws.difference(_uu.buffer(.02,join_style=2)).difference(_oth.buffer(.05)),2):
    js=[int(j) for j in _WT.query(q,'dwithin',distance=.3)]
    if not js: continue
    for m in S['m'].values():
        for z in m:
            if z.intersects(q): q=q.difference(z)
    _STRP.append(q)
    j=max(js,key=lambda j:S['w'][j].intersection(q.buffer(.3)).area);g=unary_union([S['w'][j],q.buffer(.02,join_style=2)]).buffer(.15,join_style=2).buffer(-.15,join_style=2);oth=[S['w'][k] for k in js if k!=j];g=g.difference(unary_union(oth)) if oth else g;S['w'][j]=max(_pp(g),key=lambda z:z.area);wid+=1
GOODS={'花店':[('flowerbox',-1,0,.95),('pottedtree',1,.0,.8),('basket',1,1.0,.9),('planter',1,-.95,.8)],'咖啡馆':[('cafeset',-1,.4,.9),('cafeset',-1,2.3,.9),('cafeset',1,.4,.9),('cafeset',1,2.3,.9)],'餐厅':[('cafeset',-1,.2,.88),('cafeset',1,.2,.88),('board',1,1.6,.5)],'茶馆':[('tableset',-1,.3,.68),('planter',1,.3,.8)],'小吃铺':[('tableset',-1,.3,.68),('tableset',1,.3,.68)],
 '家具店':[('table',-1,.5,.62),('bench',1,.6,.85)],'杂货店':[('basket',-1,-.3,.9),('basket',-1,.6,.9),('crate',1,0,.8),('sacks',1,1.3,.5)],'面包店':[('cafeset',-1,.3,.85),('board',1,.4,.5)],'菜摊':[('st_veg',-1,.4,.62),('basket',1,0,.9),('crate',1,1.0,.8)],'鱼铺':[('fishbox',-1,.4,.6),('barrel',1,.2,.8)],'陶器铺':[('jars',-1,.3,.85),('pot',1,0,.9),('pot',1,1,.7)],'木匠铺':[('trestles',-1,.6,.5),('stump',1,.5,.25)],'椅子铺':[('bench',-1,.5,.8),('table',1,.4,.55)],'旧书店':[('table',-1,.4,.55),('bench',1,.6,.75)],'修理铺':[('bike',-1,.4,.9),('tyre',1,.2,.8)],'伞铺':[('umbrella',1,.6,.45)],'药铺':[('planter',-1,.2,.8)],'杂货铺':[('basket',-1,-.2,.9),('basket',-1,.7,.9),('sacks',1,.6,.55)],'甜点房':[('cafeset',-1,.3,.88),('cafeset',1,.3,.88)],'洗衣店':[('basket',1,.2,.9)],'手工作坊':[('trestles',1,.6,.45)],'乐器铺':[('bench',1,.6,.75)]}
_KEEP=shapely.STRtree([Point(p[1],p[2]) for p in PT]);gd=0;_putg=[]
for i,out in _newb:
    if i not in LOT: continue
    for u in out:
        p=u['parts'][0]
        if not any(q.distance(u['g'])<.3 for q,_ in _STR): continue
        rng=_seed(u);L=GOODS.get(u.get('n')) or GOODS.get(u['use'])
        if not L and u['use'] in('店铺','楼下店铺，楼上住家') and rng.random()<.4 and not u.get('n'): L=rng.choice([[('planter',-1,.3,.8),('planter',1,.3,.8)],[('basket',-1,.1,.9),('board',1,.5,.5)],[('pottedtree',-1,.3,.7)],[('bench',1,.6,.8)]])
        if not L or(not u.get('n') and u['use'] not in('餐厅','茶馆','小吃铺','面包店') and rng.random()<.3): continue
        f,g=_lf(p[0],p[1],p[4]);du=f(*u['door'])[0]
        for kd,sd,off,sc in L:
            U=du+sd*(1.75+off)
            if not -p[2]/2+.5<U<p[2]/2-.5: continue
            V=-p[3]/2-(1.35 if kd not in('board','bench') else 1.1);x,y=g(U,V)
            if any(PT[j][0] in('round','lamp','tactile','bs_town','bs_pole','bin','bikerack') and math.hypot(PT[j][1]-x,PT[j][2]-y)<1.7 for j in _KEEP.query(Point(x,y).buffer(1.8))): continue
            _putg.append((kd,x,y,p[4],sc));gd+=1
print('wide pavements',wid,'goods',gd)
# ---- 2. houses too big: cut back
LIM={'machiya':128,'house':124,'stone':122,'adobe':120,'cabin':104,'chalet':118,'cloud':104,'shop_b':112,'hut':90}
UL={'店铺':84,'小吃铺':84,'餐厅':118,'茶馆':118,'杂货店':104,'面包店':96,'便当店':84,'手工作坊':112,'修理铺':96,'早餐店':90,'房屋行':84,'木匠铺':118,'咖啡馆':112,'甜点店':80,'牙科诊所':104,'钢琴教室':96,'银行':170,'食堂':150,'工坊':140,'染坊':140,'磨坊':120,'藤编工坊':120,'陶器工坊':130,'制茶工坊':140,'椰干工坊':140,'手工作坊 ':112,'除雪站':150,'观景小屋':90,'观鸟屋':80,'瞭望塔':70,'气象站':120,'店铺和住宿':150,'放船的屋子':140,'收奶站':120,'林务站':120,'林务所':120,'旧船具店':160,'图书馆':420,'公寓':700,'仓库':160,'市场':220,'村民会堂':200,'客栈':200,'剪羊毛的棚子':180,'榨油坊':150,'放船帆和绳子的仓库':150,'晒鱼干的工坊':150,'教堂':150,'寺院':170,'出租车调度站':140,'果园合作社':170,'车马店':180,'公共澡堂':190,'补网的公用屋':130,'渡口候船屋':110,'晒场':120}
_rows={q[0] for q in _newb};_G=[]
for p in PT:
    if p[0]=='gdoor': _G.append(Point(p[1],p[2]))
_GT=shapely.STRtree(_G);cut=0;skip={}
for i,b in enumerate(BL):
    if i in _rows: continue
    A=b['g'].area;use=b.get('use');lim=195 if b['k']=='gassho' else 380 if use and '旅馆' in use and b['h']>2 else 320 if use and '旅馆' in use else (UL.get(use) if use else LIM.get(b['k']))
    if use in('教堂','市场') and b['k']!='house': continue
    if not lim or A<lim*1.13 or b['k'] in('school','hospital','temple','station','ware','factory','tower_b'): continue
    rng=_seed(b);tg=lim*rng.uniform(.84,1.09);tg=min(tg,A*.92);a=max(b['parts'],key=lambda p:p[2]*p[3])[4];x,y=b['parts'][0][:2];f,g=_lf(x,y,a)
    if any(min((p[4]-a)%(math.pi/2),-(p[4]-a)%(math.pi/2))>.03 for p in b['parts']): skip['turned']=skip.get('turned',0)+1;continue
    if b['parts'][0][5] in('cone','round','dome'): skip['round']=skip.get('round',0)+1;continue
    R=[]
    for p in b['parts']:
        c=f(p[0],p[1]);s=round((p[4]-a)/(math.pi/2))%2;w,d=(p[3],p[2]) if s else (p[2],p[3]);R.append([c[0]-w/2,c[1]-d/2,c[0]+w/2,c[1]+d/2])
    bx=[min(r[0] for r in R),min(r[1] for r in R),max(r[2] for r in R),max(r[3] for r in R)];lim4=[9e9,9e9,-9e9,-9e9];fix=set()
    # doors and garage doors hold their own wall, and the walls beside them keep a distance
    K=[(b['door'],1.1)] if b.get('door') else []
    K+=[((_G[j].x,_G[j].y),2.0) for j in _GT.query(b['g'],'dwithin',distance=.7)];front=None
    for c,m in K:
        u=f(*c);D=[abs(u[0]-bx[0]),abs(u[1]-bx[1]),abs(u[0]-bx[2]),abs(u[1]-bx[3])];s=min(range(4),key=lambda t:D[t]);fix.add(s);front=s if front is None else front
        for t in(0,1): lim4[t]=min(lim4[t],u[t]-(m if s%2!=t else .4));lim4[t+2]=max(lim4[t+2],u[t]+(m if s%2!=t else .4))
    # a wall shared with a neighbour stays
    for j in _BT.query(b['g'],'dwithin',distance=.6):
        if j==i or _OLD[j].area<30: continue
        q=[f(*c) for c in shapely.ops.nearest_points(_OLD[j],b['g'])[1].coords][0];cc=[f(*c) for c in _OLD[j].centroid.coords][0]
        t=max(range(4),key=lambda t:[bx[0]-cc[0],bx[1]-cc[1],cc[0]-bx[2],cc[1]-bx[3]][t]);fix.add(t)
    cl=list(bx)
    def area(c): return unary_union([shapely.box(max(r[0],c[0]),max(r[1],c[1]),min(r[2],c[2]),min(r[3],c[3])) for r in R if min(r[2],c[2])-max(r[0],c[0])>1.9 and min(r[3],c[3])-max(r[1],c[1])>1.9] or [Point(0,0)])
    back=(front+2)%4 if front is not None else None;G=area(cl);it=0
    while G.area>tg and it<200:
        it+=1;W_,D_=cl[2]-cl[0],cl[3]-cl[1];O=[]
        for s in range(4):
            if s in fix: continue
            dim=W_ if s%2==0 else D_;oth=D_ if s%2==0 else W_
            if dim<=7.0: continue
            c=list(cl);c[s]+=.2 if s<2 else -.2
            if (s<2 and c[s]>lim4[s]) or (s>=2 and c[s]<lim4[s]): continue
            O.append((dim/oth*(1.25 if s==back else 1),s,c))
        ok=False
        for _,s,c in sorted(O,reverse=True):
            H=area(c)
            if H.geom_type=='Polygon' and H.area>0: cl=c;G=H;ok=True;break
        if not ok: break
    if G.area>A*.97 : skip['fixed']=skip.get('fixed',0)+1;z281.append(['left',round(x),round(y),round(A)]);continue
    if b.get('door') and G.exterior.distance(Point(f(*b['door'])))>.5 and b['g'].exterior.distance(Point(b['door']))<.5: skip['door']=skip.get('door',0)+1;continue
    P=[]
    for p,r in zip(b['parts'],R):
        q=[max(r[0],cl[0]),max(r[1],cl[1]),min(r[2],cl[2]),min(r[3],cl[3])]
        if q[2]-q[0]<=1.9 or q[3]-q[1]<=1.9: continue
        s=round((p[4]-a)/(math.pi/2))%2;w,d=q[2]-q[0],q[3]-q[1];c=g((q[0]+q[2])/2,(q[1]+q[3])/2);P.append((c[0],c[1],*((d,w) if s else (w,d)),*p[4:]))
    _u=unary_union([_rect(p) for p in P])
    if _u.geom_type!='Polygon':
        _u=max(_u.geoms,key=lambda q:q.area)
        if b.get('door') and _u.distance(Point(b['door']))>.6: skip['split']=skip.get('split',0)+1;continue
        P=[p for p in P if _u.contains(Point(p[0],p[1]))]
    b['parts']=P;b['g']=_u;b['_mv']=(f,g,bx,cl);cut+=1
    if G.area>lim*1.35: z281.append(['still',round(x),round(y),round(G.area)])
print('cut back',cut,'skipped',skip,'still big',sum(z[0]=='still' for z in z281))
# ---- 3. what was the big house becomes yard, things at the moved walls go with them
add=[];poimv={}
for i,out in _newb: add+=out
CH=[i for i,b in enumerate(BL) if b.get('_mv') or i in _rows];_byi=dict(_newb);newground=0;YN={}
_NB=shapely.STRtree([b['g'] for b in add]) if add else None
CT=shapely.STRtree([_OLD[i] for i in CH])
for i in CH:
    now=unary_union([u['g'] for u in _byi[i]]) if i in _byi else BL[i]['g'];fr=_OLD[i].difference(now.buffer(.01,join_style=2))
    for q in _pp(fr,.3):
        best=None
        for j in _YT.query(q,'dwithin',distance=2.2):
            s=q.buffer(2.3).intersection(AR[_yi[j]]['g']).area
            if s>.3 and (best is None or s>best[0]): best=(s,_yi[j])
        if best: YN.setdefault(best[1],[]).append(q)
        elif q.area>1: newground+=1   # no yard near: the open ground of the region shows
import copy
_NN=[b['g'] for i,b in enumerate(BL) if i not in _rows]+[u['g'] for u in add];_NT=shapely.STRtree(_NN)
for j,L in YN.items():
    Y0=AR[j]['g'];U=[Y0]
    for q in L:
        d=Y0.distance(q);U.append(q.buffer(.05,join_style=2))
        if d>.04: r_=d/2+.12;c=unary_union([Y0,q]);U.append(c.buffer(r_,join_style=2).buffer(-r_,join_style=2).intersection(q.buffer(d+1.2,join_style=2)))
    g=unary_union(U);near=[_NN[t] for t in _NT.query(g) if _NN[t].intersects(g)]
    g=g.difference(unary_union(near)) if near else g;g=g.buffer(-.12,join_style=2).buffer(.12,join_style=2);P=sorted(_pp(g,.2),key=lambda q:-q.area)
    if not P: continue
    AR[j]['g']=P[0]
    for q in P[1:]: n=dict(AR[j]);n['g']=q;AR.append(n)
# behind every shop its own narrow yard, walled, planted or used as a store; behind the café a garden that leaves room to grow
_lots=[];nw=0;_ln0=len(LN)
def _loty(u,a,front,V,cafe,flower):
    p=u['parts'][0];x,y=u['door'];_,g=_lf(p[0],p[1],a);w,d=p[2],p[3]
    wl=w/2+(3.6 if cafe else 0);return Polygon([g(-wl,d/2),g(wl,d/2),g(wl,V-d/2),g(-wl,V-d/2)]),g,wl,d/2,V-d/2
_BTn=shapely.STRtree([b['g'] for b in BL]+[u['g'] for u in add]);_bn=[b['g'] for b in BL]+[u['g'] for u in add];_deadb=set(_rows)
_pathS=[s for s in S['f']+S['w']+S['m'][1]+S['m'][2] if s.intersects(shapely.box(8500,6800,9300,7350))]
for i,out in _newb:
    if i not in LOT or not BL[i].get('town') : continue
    a0,g0,u0,u1,v0,v1=LOT[i]
    for u in out:
        a=u['parts'][0][4];cafe=u.get('n')=='Little Leaf Café';rng=_seed(u);D=v1-v0
        if D-u['parts'][0][3]<5: continue
        q,g,wl,t0,t1=_loty(u,a,None,D+(0 if not cafe else 0),cafe,u.get('n')=='花店')
        q=q.difference(unary_union([_bn[j].buffer(.3,join_style=2) for j in _BTn.query(q) if j not in _deadb and _bn[j] is not u['g']]+[s.buffer(.2) for s in _pathS if s.intersects(q)]+[z.buffer(.02) for z in _lots if z.intersects(q)]))
        P=_pp(q,18)
        if not P: continue
        q=max(P,key=lambda z:z.area);_lots.append(q);k=rng.choice(['garden','garden','jgarden','court','garden']) if u.get('n')!='花店' and not cafe else 'garden'
        T={'garden':('店后面的小园子','几畦菜、一棵树，晾着昨天洗的围裙。'),'jgarden':('店后面的小院','几块石头，一张旧椅子。'),'court':('店后面的小院','堆箱子和放单车的地方。')}[k]
        if cafe: T=('咖啡馆的后园','种着香草，也留着地方，店以后可以往后扩。')
        if u.get('n')=='花店': T=('花店的内院','从店里穿过去就到，花盆一排一排等着换盆。')
        for j in _YT.query(q.buffer(9)):
            A=AR[_yi[j]]
            if not A['g'].intersects(q): continue
            r=sorted(_pp(A['g'].difference(q),.3),key=lambda z:-z.area)
            if r: A['g']=r[0];AR.extend(dict(A,g=z) for z in r[1:])
            else: A['g']=Polygon([(0,0),(.01,0),(0,.01)])
        AR.append(dict(k=k,g=q,yd=1,a=a,t=T[0],d=T[1],pri=1.96))
        def put(kd,U,V,r=0,sc=1):
            x,y=g(U,V)
            if q.buffer(-.75).contains(Point(x,y)): PT.append((kd,x,y,a+r,sc))
        L=t1-t0
        # walls: both sides and the back, with a gate in the back
        gx=rng.choice([-1,1])*wl*.35
        for A_,B_ in(((-wl,t0),(-wl,t1)),((wl,t0),(wl,t1)),((-wl,t1),(gx-.7,t1)),((gx+.7,t1),(wl,t1))):
            l=LineString([g(*A_),g(*B_)]).intersection(q.buffer(.05))
            if l.geom_type=='LineString' and l.length>1.5 and not any(o['k']=='lowwall' and o['l'].distance(l.interpolate(.5,normalized=True))<.4 for o in LN[-14:]): LN.append(dict(k='lowwall',l=l));nw+=1
        if cafe:
            put('round',-wl+2.6,t1-2.8,0,.8);put('round',wl-2.4,t1-2.4,0,.62)
            for U in(-3.4,.9): put('flowerbed',U,t1-2,0,.7)
            for U,V in((-3.6,t0+2.6),(0,t0+3.2),(3.6,t0+2.6)): put('cafeset',U,V,rng.uniform(-.3,.3),.95)
        elif u.get('n')=='花店':
            for V in(t0+2,t0+4.4,t0+6.8): put('flowerbed',-1.9,V,0,.62);put('flowerbed',1.9,V,0,.62)
            put('bench',0,t1-1.6,0,.8);put('pottedtree',-2.4,t1-1.5);put('pottedtree',2.4,t1-1.5)
        else:
            if k!='court' : put('round',rng.choice([-1,1])*wl*.35,t1-2.7,0,rng.uniform(.5,.68))
            O=rng.sample(['cloth','flowerbed','crates','bench','pottedtree','bush','stone','table'] if k!='court' else ['crates','bike','barrel','pottedtree','bin','crates'],4)
            for n_,kd in enumerate(O):
                V=t0+1.7+n_*max(1.9,(L-5.5)/4)
                if V<t1-(4.6 if k!='court' else 1.2): put(kd,(-1)**n_*wl*.42,V,rng.choice([0,0,math.pi/2]) if kd!='cloth' else 0,.62 if kd=='flowerbed' else .5 if kd=='cloth' else .85)
for q in _STRP:
    for j in _YT.query(q.buffer(6)):
        A=AR[_yi[j]]
        if A['g'].intersection(q).area<.05: continue
        r=sorted(_pp(A['g'].difference(q.buffer(.03,join_style=2)),.6),key=lambda z:-z.area)
        if r: A['g']=r[0];AR.extend(dict(A,g=z) for z in r[1:])
        else: A['g']=Polygon([(0,0),(.01,0),(0,.01)])
print('back yards',len(_lots),'walls',nw)
gone=[];mv=0;_np=len(PT)
for n,p in enumerate(PT):
    c=Point(p[1],p[2])
    H=CT.query(c,'dwithin',distance=1.3)
    if not len(H): continue
    i=CH[min(H,key=lambda h:_OLD[CH[h]].distance(c))];ins=_OLD[i].contains(c)
    if i in _byi:
        if p[0]=='cafesign':
            u=next((u for u in _byi[i] if u.get('n')=='Little Leaf Café'),None)
            if u: q=u['parts'][0];x,y=_lf(q[0],q[1],q[4])[1](q[2]/2-1.6,-q[3]/2-2.7);PT[n]=(p[0],x,y,*p[3:])
            continue
        if p[0] in ROOFK and ins: gone.append(n)
        elif p[0]=='gdoor': gone.append(n)
        continue
    if p[0] in('gdoor','tactile','dropk','lamp','bs_pole','bs_town'): continue
    f,g,bx,cl=BL[i]['_mv'];u,v=f(p[1],p[2])
    if ins and p[0] in ROOFK: nu,nv=min(max(u,cl[0]+1.6),cl[2]-1.6),min(max(v,cl[1]+1.6),cl[3]-1.6)
    elif ins: continue
    else:
        nu=u+(cl[0]-bx[0] if u<bx[0] else cl[2]-bx[2] if u>bx[2] else 0);nv=v+(cl[1]-bx[1] if v<bx[1] else cl[3]-bx[3] if v>bx[3] else 0)
        if (nu,nv)==(u,v) or not(cl[0]-1.5<nu<cl[2]+1.5 and cl[1]-1.5<nv<cl[3]+1.5): continue
    x,y=g(nu,nv);PT[n]=(p[0],x,y,*p[3:]);mv+=1
for n in sorted(gone,reverse=True): del PT[n]
PT.extend(_putg)
# fences that ended at the old wall reach the new one
ln=0
for l in LN[:_ln0]:
    if l['k'] not in('hedge','fence','lowwall','wall','stonewall','bamboo','picket'): continue
    c=list(l['l'].coords);ch=False
    for e in(0,-1):
        q=Point(c[e][:2]);H=CT.query(q,'dwithin',distance=.7)
        if not len(H): continue
        i=CH[min(H,key=lambda h:_OLD[CH[h]].distance(q))];now=unary_union([u['g'] for u in _byi[i]]) if i in _byi else BL[i]['g'];d=now.distance(q)
        if d<.8 or d>9: continue
        t=shapely.ops.nearest_points(now,q)[0];m=c[1 if e==0 else -2]
        va,vb=(q.x-m[0],q.y-m[1]),(t.x-q.x,t.y-q.y);co=(va[0]*vb[0]+va[1]*vb[1])/(math.hypot(*va)*math.hypot(*vb)+1e-9)
        if co<-.2: continue
        if e==0: c=[(t.x,t.y)]+c
        else: c=c+[(t.x,t.y)]
        ch=True
    if ch: l['l']=LineString([p[:2] for p in c]);ln+=1
for q in W['pois']:
    c=Point(q['x'],q['y'])
    for h in CT.query(c,'within'):
        i=CH[h];g=(next((u['g'] for u in _byi[i] if u.get('n')==q['n']),_byi[i][0]['g']) if i in _byi else BL[i]['g'])
        if not g.buffer(-1).contains(c): d=g.representative_point() if not g.contains(g.centroid) else g.centroid;poimv[q['n']]=(round(d.x),round(d.y));q['x'],q['y']=type(q['x'])(d.x),type(q['y'])(d.y)
for q in W['pois']:
    for u in add:
        if u.get('n')==q['n'] and not u['g'].contains(Point(q['x'],q['y'])) and u['g'].distance(Point(q['x'],q['y']))<40: q['x'],q['y']=type(q['x'])(u['g'].centroid.x),type(q['y'])(u['g'].centroid.y);poimv[q['n']]=1
for i in sorted(_rows,reverse=True): del BL[i]
BL.extend(add)
for b in BL: b.pop('_mv',None)
_A=[b['g'].area for b in BL];print('new yard pieces',newground,'yards grown',len(YN),'things moved',mv,'roof things gone',len(gone),'fences',ln,'points of interest',len(poimv))
json.dump(z281,open('/tmp/bt/z281.json','w'))

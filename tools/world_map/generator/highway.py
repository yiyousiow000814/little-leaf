# the motorway: its own layer above the old roads, exits, five large bridges, and roundabouts at the gates of the towns. exec'd in joints.py after seaways.py
_cl=LineString(np.load('/tmp/h/cl.npy')).simplify(.4);HL=LineString([(q.x,q.y) for q in(_cl.interpolate(i*12.) for i in range(int(_cl.length//12)+1))]+[_cl.coords[-1]]);HW_=26.;_hp=lambda s:HL.interpolate(max(0,min(HL.length,s)))
def _hd(s): a,b=_hp(s-4),_hp(s+4);return math.atan2(b.y-a.y,b.x-a.x)
_HZ=np.load('/tmp/h/land.npz')['H'];_gz=lambda x,y:float(_HZ[min(_HZ.shape[0]-1,max(0,int(y/6))),min(_HZ.shape[1]-1,max(0,int(x/6)))])
_dryh=drywl if 'drywl' in globals() else _landin
for _c in('rural','main','ramp','street','hw'):
    if _c not in _TP: _TP[_c]=dict(next(r for r in RD if r['c']==(_c if any(q['c']==_c for q in RD) else 'rural')))
# ---- exits
EX=[('森林口',4775,7607,'森林小镇、西线公路'),('小叶北口',9631,6097,'小叶镇、雪山村庄'),('绿洲北口',12614,6313,'沙漠绿洲、松林牧场'),('红岩口',14206,6875,'红岩村、东望港'),('东岬口',16128,7315,'盐湾、风草村'),('海门口',18359,7475,'海门村、海上铁路'),('长桥口',21131,7247,'长桥镇'),('枫林西口',22692,7255,'枫林城、雾泉乡'),
 ('渡口村口',10332,8453,'渡口村、小叶镇南'),('旧城港口',9912,9474,'旧城区、旧城港'),('盐田口',9364,9891,'盐田村'),('海边口',6447,10521,'海边小镇、麦丘'),('麦丘西口',5000,9176,'麦丘、南麦村'),('鹿鸣口',26813,9419,'鹿鸣原、星川东'),('白鹤东口',26469,12578,'白鹤城、杉下村'),('灯河东口',24595,13572,'灯河港')]
_bt=STRtree([b['g'] for b in BL]);_bz=lambda s:s+0;EXO=[];RAMP=[];HB=HL.buffer(HW_/2);_hn2=collections.Counter()
def bez(a,b,c,d,n=22): return LineString([tuple((1-t)**3*np.array(a)+3*(1-t)**2*t*np.array(b)+3*(1-t)*t*t*np.array(c)+t**3*np.array(d)) for t in np.linspace(0,1,n)])
for n,x,y,to in EX:
    s=HL.project(Point(x,y));P0=_hp(s);cand=[r for r in RD if r['c'] in('hw','main','rural','street','track') and r['l'].distance(P0)<8 and r['l'].length>60]
    if not cand: print('exit without a road',n);continue
    R=max(cand,key=lambda r:r['l'].length);l=R['l'];s0=l.project(P0);got=[]
    if R['c']=='track': R['c']='rural';R['w']=6;R.pop('br',None);R['br']=[]
    for side in(1,-1):                                    # side of the motorway, then before or after the crossing
        for ba in(-1,1):
            ok=None
            for D,L in((66,250),(66,200),(52,200),(52,160),(80,260),(40,140),(95,300),(120,340),(150,380),(110,230),(38,110)):
                h=_hd(s);nx,ny=-math.sin(h)*side,math.cos(h)*side
                for e in(1,-1):                           # the end of the old road on this side
                    q=l.interpolate(s0+e*D) if 0<s0+e*D<l.length else None
                    if q is None or (q.x-P0.x)*nx+(q.y-P0.y)*ny<D*.45: continue
                    a=_hp(s+ba*L);ha=_hd(s+ba*L);m=(-math.sin(ha)*side,math.cos(ha)*side);A=(a.x+m[0]*(HW_/2-1.6),a.y+m[1]*(HW_/2-1.6));t=dirat(l,s0+e*D);tn=(-math.sin(t),math.cos(t));sg=1 if (a.x-q.x)*tn[0]+(a.y-q.y)*tn[1]>0 else -1
                    B1=(A[0]-math.cos(ha)*ba*L*.52+m[0]*3,A[1]-math.sin(ha)*ba*L*.52+m[1]*3);C1=(q.x+tn[0]*sg*L*.34,q.y+tn[1]*sg*L*.34);c=bez(A,B1,C1,(q.x,q.y))
                    if any(BL[i]['g'].distance(c)<6 for i in _bt.query(c.buffer(6))) or _dryh(c.buffer(4)).intersection(c).length<c.length-4: continue
                    if len([1 for r in W['rails'] if r['l'].intersects(c)]): continue
                    ok=(c,q,D);break
                if ok: break
            if ok:
                c=ok[0];k=c.length-46;up=sh_sub(c,0,k) if 'sh_sub' in globals() else __import__('shapely.ops',fromlist=['s']).substring(c,0,k);dn=__import__('shapely.ops',fromlist=['s']).substring(c,k,c.length);RAMP.append(dict(l=up,n=n,s=s+ba*1.,inn=(side*ba>0)));r=way('ramp' if 'ramp' in _TP else 'rural',dn);r['w']=6.;got.append((side,ba));_hn2['ramps']+=1
    EXO.append(dict(名=n,往=to,s=round(s),x=round(P0.x),y=round(P0.y),接的路=R['n'] or '乡道',匝道=len(got),编号=0))
    if len(got)<4: print('exit',n,'has only',len(got),'ramps',got)
# ---- the two lines meet: a trumpet north of 小叶镇
_ts=HL.project(_hp(0));_mid=[s for s in np.arange(12000,HL.length,6) if _hp(s).distance(_hp(0))<200];_ms=min(_mid,key=lambda s:_hp(s).distance(_hp(0)));M=_hp(_ms);hm=_hd(_ms);S0=_hp(0)
_u=(math.cos(hm),math.sin(hm));_v=(-_u[1],_u[0]);_sd=1 if (S0.x-M.x)*_v[0]+(S0.y-M.y)*_v[1]>0 else -1;_v=(_v[0]*_sd,_v[1]*_sd);F=lambda a,b:(M.x+_u[0]*a+_v[0]*b,M.y+_u[1]*a+_v[1]*b);print('motorway meets itself at',[round(v) for v in(M.x,M.y,S0.x,S0.y)],'distance',round(M.distance(S0)))
e=HW_/2-1.6;_b0=S0.distance(M)
RAMP+=[dict(l=bez(F(-230,e),F(-120,e+4),F(-9,95),F(-9,240)),n='风口立交',s=_ms,inn=1),dict(l=bez(F(230,e),F(120,e+4),F(9,95),F(9,240)),n='风口立交',s=_ms,inn=0),
 # leaving: under the bridge, a full loop to the left, then south over the bridge; joining: round the outside of that loop
 dict(l=LineString([F(5,_b0+30),F(5,20),F(5,-20),F(5,-e-36)]+[F(39-34*math.cos(t),-e-37-34*math.sin(t)) for t in np.arange(.1,4.63,.12)]+[F(36,-e-3),F(24,-e-1),F(14,-e)]),n='风口立交',s=_ms,inn=0,over=1),
 dict(l=LineString([F(-4,_b0+30),F(-4,-20),F(-4,-e-36)]+[F(39-43*math.cos(t),-e-37-43*math.sin(t)) for t in np.arange(.1,2.36,.12)]+list(bez(F(39+43*math.cos(.78),-e-37-43*math.sin(.78)),F(39+43*math.cos(.78)+34,-e-37-43*math.sin(.78)+34),F(150,-e-2),F(235,-e)).coords)[1:]),n='风口立交',s=_ms,inn=1,over=1)]
# ---- how high it runs
N_=int(HL.length//20)+1;SS=np.arange(N_)*20.;G0=np.array([_gz(*_hp(s).coords[0]) for s in SS]);_gp=_nd_.gaussian_filter1d(G0,4);_k=np.abs(SS[:,None]-SS[None,:])*.055;z=((_gp[None,:]-_k).max(1)+(_gp[None,:]+_k).min(1))/2;need=[]
def add(s,h,w): need.append((s,h,w))
_wx=[]
for r in RD:
    if r['c']=='ghost' or not r['l'].intersects(HB): continue
    x=r['l'].intersection(HL)
    for p in getattr(x,'geoms',[x]):
        if p.geom_type=='Point': add(HL.project(p),_gz(p.x,p.y)+7.2,(r['w']/2+10));_wx.append((HL.project(p),r['c'],r['n']))
for r in W['rails']:
    x=r['l'].intersection(HL)
    for p in getattr(x,'geoms',[x]):
        if p.geom_type=='Point': add(HL.project(p),_gz(p.x,p.y)+9.5,16);_wx.append((HL.project(p),'rail',None))
_seaS=[];_wetm=np.array([not _dryh(_hp(s).buffer(1)).contains(_hp(s)) for s in SS]);i=0
while i<N_:
    if _wetm[i]:
        j=i
        while j+1<N_ and _wetm[j+1]: j+=1
        if (j-i)*20>=20: _seaS.append((SS[i]-14,SS[j]+14))
        i=j
    i+=1
_m=[]
for a,b in _seaS:                                       # gaps of land narrower than 120 m do not end a bridge
    if _m and a-_m[-1][1]<120: _m[-1][1]=b
    else: _m.append([a,b])
SPAN=_m
for a,b in SPAN:
    h=16 if b-a>420 else 8
    for s in np.arange(a,b+1,20): add(s,h,10)
for s,h,w in need: z=np.maximum(z,h-.045*np.maximum(0,np.abs(SS-s)-w))
z=np.maximum(_nd_.gaussian_filter1d(z,2),z-.4)
d=z-G0;kind=np.where(_wetm,'v',np.where(d>8,'v',np.where(d>1.6,'e',np.where(d<-20,'t',np.where(d<-2.5,'c','g')))))
for s,h,w in need: kind[np.abs(SS-s)<w+6]='v'
SEG=[];i=0
while i<N_:
    j=i
    while j+1<N_ and kind[j+1]==kind[i]: j+=1
    SEG.append([float(SS[i])-(10 if i else 0),float(SS[j])+10,str(kind[i])]);i=j+1
SEG[-1][1]=HL.length
big=sorted(SPAN,key=lambda q:q[0]-q[1])[:4];_hv=[q for q in SEG if q[2]=='v' and all(q[1]<a-300 or q[0]>b+300 for a,b in SPAN)];_hh=max(_hv,key=lambda q:max(d[int(q[0]/20):int(q[1]/20)+1],default=0)*min(1,(q[1]-q[0])/200));_ci_=int(_hh[0]/20)+int(np.argmax(d[int(_hh[0]/20):int(_hh[1]/20)+1]));big.append([max(_hh[0],_ci_*20-110),min(_hh[1],_ci_*20+110)]);print('the highest viaduct',_hh,round(float(d[_ci_])),'m over the ground at',[round(v) for v in _hp(_ci_*20).coords[0]]);_ord=dict(zip([q[0] for q in sorted(big[:4],key=lambda q:q[0]-q[1])],('susp','stay','flat','truss')));_ord[big[4][0]]='arch';big.sort();BR=[]
for (a,b),(t,nm) in [(q,(_ord[q[0]],{'stay':'白帆大桥','susp':'长绳大桥','arch':'月牙拱桥','truss':'渡口铁桥','flat':'低潮大桥'}[_ord[q[0]]])) for q in big]: BR.append(dict(名=nm,式={'stay':'单塔斜拉桥','susp':'悬索桥','arch':'拱桥','truss':'钢桁架桥','flat':'连续梁桥'}[t],t=t,a=a-50,b=b+50,长=round(b-a+100)))
_big={0:0};
print('MOTORWAY',round(HL.length),'m, spans over water',[(round(a),round(b),[round(v) for v in _hp((a+b)/2).coords[0]]) for a,b in SPAN],'height',round(float(z.min())),round(float(z.max())),'steepest',round(float(np.abs(np.diff(z)).max()/20*100),1),'% kinds',{k:round(sum(b-a for a,b,t in SEG if t==k)) for k in 'vegct'},dict(_hn2),'crossed',collections.Counter(c for _,c,_ in _wx))
# ---- the land makes room
_kb=HL.buffer(HW_/2+6);_RB=unary_union([r['l'].buffer(6) for r in RAMP]);_KB=unary_union([_kb,_RB]);_kt=STRtree(poly(_KB) if 'poly' in globals() else list(getattr(_KB,'geoms',[_KB])));_kg=_kt.geometries
_no={'water','lake','shoal','reef','sandbar','cloud','mist','seagrass','riprap','quay','pier','dam'}
for a in list(AR):
    h=_kt.query(a['g'],predicate='intersects')
    if a['k'] in _no or not len(h): continue
    g=a['g'].difference(unary_union([_kg[i] for i in h]));g=[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>60]
    if not g: AR.remove(a);continue
    a['g']=g[0];AR+=[{**a,'g':u} for u in g[1:]];_hn2['fields cut']+=1
_o=[]
for l in LN:
    h=_kt.query(l['l'],predicate='intersects')
    if l['k'] in('hv','cable','ug','seacable','ferry','cargo','brook','stream','upipe') or not len(h): _o.append(l);continue
    d_=l['l'].difference(unary_union([_kg[i] for i in h]));_o+=[{**l,'l':u} for u in getattr(d_,'geoms',[d_]) if u.geom_type=='LineString' and u.length>4];_hn2['hedges and fences cut']+=1
LN[:]=_o;_n0=len(PT);PT[:]=[p for p in PT if not len(_kt.query(Point(p[1],p[2]),predicate='intersects'))];_hn2['things moved out']=_n0-len(PT)
for b in BL:                                          # a silo stands too close: it moves
    d_=b['g'].distance(HL)
    if d_<HW_/2+2:
        c=b['g'].centroid;q=HL.interpolate(HL.project(c));m=math.dist((c.x,c.y),(q.x,q.y)) or 1;t=HW_/2+7-d_;dx,dy=(c.x-q.x)/m*t,(c.y-q.y)/m*t;b['g']=affinity.translate(b['g'],dx,dy);b['parts']=[(p[0]+dx,p[1]+dy,*p[2:]) for p in b['parts']];b['door']=(b['door'][0]+dx,b['door'][1]+dy,*b['door'][2:]) if b.get('door') else b.get('door');_hn2['houses moved']+=1
_bd=[(b.get('n'),b['k'],round(b['g'].distance(HL))) for b in BL if b['g'].distance(HL)<HW_/2+4];print('houses under the motorway',_bd)
# rest areas, signs and walls are drawn by highway.js from these data
WALL=[]
for b in BL:
    if b['g'].distance(HL)<75 and b['k'] not in('barn','shed','silo','canopy'): s=HL.project(b['g'].centroid);p=_hp(s);h=_hd(s);c=b['g'].centroid;WALL.append((s-45,s+45,1 if -(c.x-p.x)*math.sin(h)+(c.y-p.y)*math.cos(h)>0 else -1))
WL_=[]
for sd in(1,-1):
    for a,b,_ in sorted(w for w in WALL if w[2]==sd):
        if WL_ and WL_[-1][2]==sd and a<WL_[-1][1]+40: WL_[-1][1]=max(WL_[-1][1],b)
        else: WL_.append([a,b,sd])
for i,x in enumerate(sorted(EXO,key=lambda q:q['s'])): x['编号']=i+1
W['hwy']=dict(l=HL,w=HW_,seg=SEG,ramps=RAMP,ex=EXO,br=BR,wall=WL_,z=[round(float(v),1) for v in z[::5]]);LN.append(dict(k='hwymark',l=HL)) if 0 else None
json.dump(dict(说明='高速走在旧路上面，自己一层。两边各两条车道，中间有隔离带，靠左行驶。真的速度 30 公里，画面上显示 70。',长度公里=round(HL.length/1000,1),宽=HW_,出口=sorted(EXO,key=lambda q:q['编号']),大桥=[{k:v for k,v in b.items() if k not in('t',)} for b in BR],每100米的路面高度=W['hwy']['z'],分段=[dict(从=round(a),到=round(b),样子={'v':'高架','e':'路堤','g':'地面','c':'路堑','t':'隧道'}[t]) for a,b,t in SEG],中线=[[round(x,1),round(y,1)] for x,y in HL.simplify(.6).coords]),open('/tmp/h/highway.json','w'),ensure_ascii=False,separators=(',',':'))
# ===== roundabouts
RBT=[('半岛东',13978,8160,'一截被海冲上来的大树桩，里面住着蘑菇'),('镇西',6874,7102,'三只石头兔子，朝着三条路'),('镇南',9704,7936,'麦捆堆成的小塔，每年秋天换新的'),('旧城西',9564,10288,'旧城门留下的半截石柱'),('绿洲口',13217,7204,'一圈仙人掌，中间一口浅井'),('东望口',15700,6390,'退役的灯塔顶，晚上还会亮'),('星川南',26153,10509,'会倒映夜空的一池浅水'),('樱花口',22134,13341,'一棵垂枝樱，落花的时候车都开得很慢'),('半岛口',13265,8615,'一根风向杆，挂着渔网做的风袋'),('白鹤北',25930,11480,'两只石鹤，一只低头一只抬头'),('海边东',6970,11330,'一只漆成蓝色的旧船')]
W['rbt']=[];_ss=__import__('shapely.ops',fromlist=['s']).substring
for n,x,y,mid in RBT:
    p0=Point(x,y);inc=[r for r in RD if r['c'] in('hw','main','street','rural') and r['l'].distance(p0)<(14 if n!='绿洲口' else 40)];best=None
    for r in inc:
        s0=r['l'].project(p0)
        for d_ in range(-110,111,5):
            if not 0<=s0+d_<=r['l'].length or 9<abs(d_)<34 and len(inc)>1: continue
            c=r['l'].interpolate(s0+d_);cl_=min((b['g'].distance(c) for b in (BL[i] for i in _bt.query(c.buffer(60)))),default=60);ok_=_dryh(c.buffer(26)).contains(c.buffer(24));rl=min((q['l'].distance(c) for q in W['rails']),default=99);arms_=sum(1 for q in RD if q['c'] in('hw','main','street','rural') and q['l'].distance(c)<3)
            for R_ in(20,17,14.5):
                if cl_>R_+(9 if R_>15 else 3.5) and ok_ and rl>R_+13: sc=c.distance(p0)*.6+(20-R_)*4-arms_*9;best=min(best or (1e9,),(sc,c.x,c.y,R_),key=lambda q:q[0]);break
    if best is None: print('no room for the roundabout',n,'nearest house',min(b['g'].distance(p0) for b in BL));continue
    _,cx,cy,R_=best;C=Point(cx,cy);disk=C.buffer(R_,64);pts=[];new=[]
    for r in list(RD):
        if r['c']=='ghost' or not r['l'].intersects(disk): continue
        d_=r['l'].difference(disk);u=[g for g in getattr(d_,'geoms',[d_]) if g.length>3];RD.remove(r)
        for g in u: new.append({**r,'l':g})
        for g in u:
            for e_ in(g.coords[0],g.coords[-1]):
                if abs(C.distance(Point(e_))-R_)<.4: pts.append((math.atan2(e_[1]-cy,e_[0]-cx),r['w'],r['c']))
    if len(pts)<2: print('roundabout with one arm',n)
    # arms that arrive closer than 28 degrees apart share a mouth
    RD+=new;an=sorted({round(a,3) for a,_,_ in pts});an=an or [0.];nmr=next((r['n'] for r in new if r['c'] in('hw','main')),None);cir=[]
    ks=an+[an[0]+2*math.pi]
    for a,b in zip(ks,ks[1:]):
        if b-a<.04: continue
        m=max(4,int((b-a)*R_/3));g=LineString([(cx+R_*math.cos(a+(b-a)*i/m),cy+R_*math.sin(a+(b-a)*i/m)) for i in range(m+1)]);w=way('main' if 'main' in _TP else 'street',g,None);w['w']=8.4;w['rb']=1;cir.append(g)
    g0=C.buffer(R_-5.2,48);AR.append(dict(k='green',g=g0));PT.append(('rb_'+str(len(W['rbt'])),cx,cy,0,(R_-5.2)/14.8));W['rbt'].append(dict(名=n+'圆环',x=round(cx,1),y=round(cy,1),半径=R_,中间=mid,路口=len(an),走法='靠左行驶，顺时针绕，进环让环里的车先走'));PT[:]=[p for p in PT if p[0].startswith('rb_') or math.dist(p[1:3],(cx,cy))>R_+6.5]
    W['pois'].append(dict(i='spot',n=n+'圆环',x=cx,y=cy,d=mid+'。',lv=0,set=1))
    for a in AR:
        if a['k'] in('green',) and a['g'] is g0 or a['k'] in _no: continue
        if a['g'].intersects(C.buffer(R_+7)):
            d_=a['g'].difference(C.buffer(R_+7));d_=max([u for u in getattr(d_,'geoms',[d_]) if u.geom_type=='Polygon'],key=lambda u:u.area,default=None)
            if d_ is not None: a['g']=d_
json.dump(W['rbt'],open('/tmp/h/roundabouts.json','w'),ensure_ascii=False,indent=1);print('ROUNDABOUTS',[(r['名'],r['半径'],r['路口'],round(math.dist((r['x'],r['y']),next(q[1:3] for q in RBT if q[0]+'圆环'==r['名'])))) for r in W['rbt']])

# 钟楼广场：铺地、树、长椅、花坛。坐标跟钟楼同一套
A_=json.load(open('/mnt/project-files/story/站前街四车道/钟楼广场_地面/广场地面.json'));ca,sa=math.cos(.05),math.sin(.05);YY=json.load(open('/tmp/k/cfg.json'))['y']
L2=lambda x,z:((x-9056)*ca+(z-7131)*sa,-(x-9056)*sa+(z-7131)*ca)
PL=A_['平面'];plane=lambda x,z:PL['y0']+PL['a']*(9056+x*ca-z*sa)+PL['b']*(7131+x*sa+z*ca)-YY
g0=A_['可以铺的地面'][0];SQP=Polygon([L2(a[0],a[2]) for a in g0['外']],[[L2(a[0],a[2]) for a in r] for r in g0['洞']]).buffer(0);SQF=Polygon(max(getattr(SQP,'geoms',[SQP]),key=lambda q:q.area).exterior)
SQF=SQF.union(Point(6.5,19.4).buffer(.5).intersection(sbox(5,18,6.95,21))).buffer(0)
ev=np.array([(*L2(a[0],a[2]),a[1]-YY) for a in g0['外']]);ed=ev[:,2]-np.array([plane(x,z) for x,z in ev[:,:2]]);far_=np.abs(ed)>.004
_v=np.load('/tmp/k/out/sq.npy').reshape(-1,3,3);_n=np.cross(_v[:,1]-_v[:,0],_v[:,2]-_v[:,0]);_n/=np.linalg.norm(_n,axis=1)[:,None]+1e-12;_v=_v[np.abs(_n[:,1])>.8]
_q=np.stack([(_v[...,0]-9056)*ca+(_v[...,2]-7131)*sa,_v[...,1]-YY,-(_v[...,0]-9056)*sa+(_v[...,2]-7131)*ca],-1);_q=_q[shapely.contains_xy(SQF.buffer(.3),_q[:,:,0].mean(1),_q[:,:,2].mean(1))]
_tr=shapely.STRtree(shapely.polygons(_q[:,:,[0,2]]))
def gy(x,z):
    """街道那条线给的地面，逐个三角形量"""
    k=_tr.query(Point(x,z).buffer(.002),predicate='intersects')
    if len(k)==0:k=[_tr.nearest(Point(x,z))]
    o=[]
    for t in _q[k]:
        a,b,c=t;d=(b[0]-a[0])*(c[2]-a[2])-(c[0]-a[0])*(b[2]-a[2])
        if abs(d)<1e-7:continue
        u=((x-a[0])*(c[2]-a[2])-(c[0]-a[0])*(z-a[2]))/d;w=((b[0]-a[0])*(z-a[2])-(x-a[0])*(b[2]-a[2]))/d;u,w=np.clip(u,0,1),np.clip(w,0,1);o.append(a[1]+(b[1]-a[1])*u+(c[1]-a[1])*w)
    return max(o) if o else plane(x,z)
GV=lambda t,dy=0.:np.array([(x,gy(x,z)+dy,z) for x,z in t])
SQ_='广场';C1=[hexc(h) for h in('#dfcba6','#d9c49f','#e4d1ae','#d4be98')];C2=[hexc(h) for h in('#ecdfc2','#e8dabb','#f0e4ca')];CB=[hexc(h) for h in('#c1936f','#b98a68','#c89c78')]
def pave(key,region,rows,lens,cols,ang=0.,o=(0,0),dy=.004,pr=None):
    """一排一排铺：每块自己的大小和颜色"""
    c,s=math.cos(ang),math.sin(ang);R=lambda q:np.c_[q[:,0]*c-q[:,1]*s+o[0],q[:,0]*s+q[:,1]*c+o[1]];inv=shapely.transform(region,lambda q:np.c_[(q[:,0]-o[0])*c+(q[:,1]-o[1])*s,-(q[:,0]-o[0])*s+(q[:,1]-o[1])*c]);shapely.prepare(inv);NR=shapely.transform(NEAR,lambda q:np.c_[(q[:,0]-o[0])*c+(q[:,1]-o[1])*s,-(q[:,0]-o[0])*s+(q[:,1]-o[1])*c]);shapely.prepare(NR);x0,y0,x1,y1=inv.bounds;y=math.floor(y0/rows)*rows;j=0
    while y<y1:
        x=x0-rng.uniform(0,lens[1])
        while x<x1:
            l=rng.uniform(*lens);b=sbox(x,y,x+l,y+rows)
            if inv.intersects(b):
                q=b if inv.contains(b) else inv.intersection(b)
                if q.area>1e-4:
                    t=grid2(q,.14) if NR.intersects(q) else tri2(q);col=vary(cols[int(rng.choice(len(cols),p=pr))],.016,.006);add(key,GV(R(t),dy),(0,1,0),col,t-[x,y],I4,(l,rows))
            x+=l
        y+=rows
TWR=sbox(-5.36,-5.36,5.36,5.36);LO=8.6
loop=sbox(-LO,-LO,LO,LO).difference(TWR);edge=sbox(-LO-.24,-LO-.24,LO+.24,LO+.24).difference(sbox(-LO,-LO,LO,LO))
# 四条边各自顺着走的方向铺，转角斜接
tri_=[Polygon([(0,0),(-30,-30),(30,-30)]),Polygon([(0,0),(30,-30),(30,30)]),Polygon([(0,0),(30,30),(-30,30)]),Polygon([(0,0),(-30,30),(-30,-30)])]
# ---- 摆放 ----
TREES=[dict(p=(-9.3,-13.6),h=8.6,r=3.3,s=1,bench='ring'),dict(p=(10.55,-13.2),h=7.4,r=2.5,s=2,bench=None),dict(p=(-8.6,13.6),h=8.0,r=3.0,s=3,bench=None),dict(p=(2.2,15.2),h=7.0,r=2.5,s=4,bench=None)]
LAMPP=[(9.0,-18.0,0.),(-9.6,-8.0,2.2),(10.35,-2.6,-1.57),(6.9,12.6,-.6),(-10.2,9.9,1.57)]
pits=[]
for t in TREES:
    R_=1.02 if t['bench'] else .85;t['pit']=Polygon([(t['p'][0]+R_*math.cos(a),t['p'][1]+R_*math.sin(a)) for a in np.arange(6)*np.pi/3]) if t['bench'] else sbox(t['p'][0]-R_,t['p'][1]-R_,t['p'][0]+R_,t['p'][1]+R_);pits.append(t['pit'])
PIT=unary_union([p.buffer(-.04,join_style=2) for p in pits]);BEDS=[sbox(-5.05,-6.26,-1.95,-5.44),sbox(1.95,-6.26,5.05,-5.44),sbox(-13.35,-16.6,-12.25,-5.2)]
BED=unary_union([b.buffer(-.04,join_style=2) for b in BEDS]);HOLE=PIT.union(BED)
NEAR=unary_union([TWR,*pits,*BEDS]).buffer(.45)
_x0,_z0,_x1,_z1=SQF.bounds;_c=[(x,z) for x in np.arange(_x0,_x1,.4) for z in np.arange(_z0,_z1,.4) if SQF.contains(Point(x,z))]
BUMP=unary_union([sbox(x-.45,z-.45,x+.45,z+.45) for x,z in _c if abs(gy(x,z)-plane(x,z))>.003]);NEAR=NEAR.union(BUMP);print('地面不是一个平面的地方',round(BUMP.area,1),'平方米，石板切细')   # 大石板跨过转折会沉下去，要切细
# 四条边像风车一样一条接一条，不用斜角
E_=5.36;WM=[sbox(-LO,-LO,E_,-E_),sbox(E_,-LO,LO,E_),sbox(-E_,E_,LO,LO),sbox(-LO,-E_,-E_,LO)];O_=LO+.24;WE=[sbox(-O_,-O_,LO,-LO),sbox(LO,-O_,O_,LO),sbox(-LO,LO,O_,O_),sbox(-O_,-LO,-LO,O_)];RW=(LO-E_)/5
for k in range(4):
    a=0. if k in(0,2) else math.pi/2
    pave((SQ_,'石板'),WM[k].intersection(SQF).difference(HOLE),RW,(.62,1.08),C2,a,(0,-LO) if k==0 else (0,E_) if k==2 else (LO,0) if k==1 else (-E_,0))
    pave((SQ_,'石板'),WE[k].intersection(SQF).difference(HOLE),.24,(.34,.46),CB,a,(0,-O_) if k==0 else (0,LO) if k==2 else (O_,0) if k==1 else (-LO,0))
pave((SQ_,'石板'),SQF.difference(sbox(-LO-.24,-LO-.24,LO+.24,LO+.24)).difference(HOLE),.56,(.60,1.02),C1,0.,(.3,.1),pr=[.46,.24,.18,.12])
# 缝底下垫一层，弯的地方也不会漏空
_u=grid2(SQF.difference(HOLE),.25);add((SQ_,'石'),GV(_u,-.03),(0,1,0),hexc('#8f8271'),_u)
# 树坑：石边、土、贴地的小叶子
FL=[];LEAFS=[];OBJ={};LRNG={}   # OBJ：名字→(位置,角度)；LRNG：名字→叶片从第几张到第几张
def obj(n,x,z,rot,f,*a):
    global SQ_
    o=SQ_;SQ_=n;OBJ[n]=((x,gy(x,z),z),rot);k=len(LEAFS);f(*a);LRNG[n]=(k,len(LEAFS));SQ_=o
def kerb(poly,h,w,col=STONE2,key=None,top=None,bev=.02):
    key=key or (SQ_,'石');p=np.array(shapely.geometry.polygon.orient(poly).exterior.coords)[:-1];q=np.array(shapely.geometry.polygon.orient(poly.buffer(-w,join_style=2)).exterior.coords)[:-1]
    q=np.array([q[np.hypot(*(q-a).T).argmin()] for a in p])
    for i in range(len(p)):
        a,b,c,d=p[i],p[(i+1)%len(p)],q[(i+1)%len(p)],q[i];L=np.linalg.norm(b-a);m=max(1,round(L/.95))
        for j in range(m):
            f0,f1=j/m,(j+1)/m;pp=Polygon([a+(b-a)*f0,a+(b-a)*f1,d+(c-d)*f1,d+(c-d)*f0]).buffer(-.003,join_style=2);ce=pp.centroid;y=(gy(ce.x,ce.y) if top is None else 0)+h if top is None else top
            T=np.eye(4);T[:3,0]=(1,0,0);T[:3,1]=(0,0,1);T[:3,2]=(0,1,0);prism(key,pp,-.35+gy(ce.x,ce.y),y,vary(col,.022),T,bev)
    return poly.buffer(-w,join_style=2)
def soil(poly,y):
    t=grid2(poly,.3);add((SQ_,'石'),np.array([(a,(y(a,b) if callable(y) else y),b) for a,b in t]),(0,1,0),hexc('#7a6148'),t)
def leafmass(poly,y,n,size,hump,cols,seed):
    """一丛矮叶子：叶片卡"""
    r=np.random.default_rng(seed);x0,z0,x1,z1=poly.bounds;k=0
    while k<n:
        x,z=r.uniform(x0,x1),r.uniform(z0,z1)
        if not poly.contains(Point(x,z)):continue
        d=min(1,poly.exterior.distance(Point(x,z))/.22);h=hump*(.25+.75*d)*(.72+.28*math.sin(x*3.1+seed)*math.cos(z*2.7));f=r.uniform(.25,1)
        LEAFS.append((x,y(x,z)+h*f,z,r.normal(0,.5),1.,r.normal(0,.5),cols[min(len(cols)-1,int(f*len(cols)*.999))],size*r.uniform(.8,1.25),r.uniform(0,6.28),.25+.75*f));k+=1
def flower(x,y,z,r,c,c2,seed):
    q=np.random.default_rng(seed);n=np.array((q.normal(0,.45),1.,q.normal(0,.45)));n/=np.linalg.norm(n);u=np.cross(n,(1.,0,.3));u/=np.linalg.norm(u);v=np.cross(n,u);a0=q.uniform(0,6.28);tr=[];cc=[]
    for i in range(5):
        a=a0+i*2*np.pi/5;f=lambda ang,rr,up=0.:np.array((x,y,z))+(u*math.cos(ang)+v*math.sin(ang))*rr+n*up;o=f(a,0);p1,p2,p3,p4=f(a-.50,r*.72,.10*r),f(a-.20,r,.02*r),f(a+.20,r,.02*r),f(a+.50,r*.72,.10*r)
        for t in((o,p1,p2),(o,p2,p3),(o,p3,p4)):tr+=t;cc+=[np.array(c)*.90,c,c]
    add((SQ_,'花'),tr,n,np.clip(np.array(cc),0,1))
    tr=[];
    for i in range(5):a,b=i*2*np.pi/5,(i+1)*2*np.pi/5;e=np.array((x,y,z))+n*r*.10;tr+=[e,e+(u*math.cos(a)+v*math.sin(a))*r*.24,e+(u*math.cos(b)+v*math.sin(b))*r*.24]
    add((SQ_,'花'),tr,n,c2)
GRN=[hexc(h) for h in('#5f8a4f','#79a35c','#93b96b','#aecb82')];LIME=[hexc(h) for h in('#85a964','#9cbb6f','#b2cb82','#c9dc99')]
WHT,YEL,PNK,VIO,ORG=[hexc(h) for h in('#fbf7ec','#f3cf63','#eba3ad','#a99ad6','#ec9a62')]
def bed(poly,h,pal,n,nf,hump,seed,base=None):
    top=max(gy(*q) for q in poly.exterior.coords)+h;inn=kerb(poly,h,.15,top=top);soil(inn.buffer(.02),top-.05);yy=lambda x,z:top-.06;leafmass(inn.buffer(-.02),yy,n,.115,hump,GRN,seed);r=np.random.default_rng(seed+50);x0,z0,x1,z1=inn.bounds;cl=[(r.uniform(x0,x1),r.uniform(z0,z1),pal[i%len(pal)]) for i in range(max(3,int(poly.area*1.9)))]
    for i in range(nf):
        cx,cz,c=cl[i%len(cl)];x,z=cx+r.normal(0,.20),cz+r.normal(0,.20)
        if inn.buffer(-.05).contains(Point(x,z)):
            d=min(1,inn.exterior.distance(Point(x,z))/.22);flower(x,top-.02+hump*(.25+.75*d)*r.uniform(.82,1.12),z,r.uniform(.042,.060),c,ORG if c is not ORG else YEL,i+seed*999)
obj('花坛1',BEDS[0].centroid.x,BEDS[0].centroid.y,0.,bed,BEDS[0],.34,[WHT,YEL,WHT,PNK],620,150,.30,11)
obj('花坛2',BEDS[1].centroid.x,BEDS[1].centroid.y,0.,bed,BEDS[1],.34,[WHT,YEL,PNK,WHT],620,150,.30,12)
obj('花坛3',BEDS[2].centroid.x,BEDS[2].centroid.y,0.,bed,BEDS[2],.36,[VIO,WHT,VIO,YEL,PNK],2700,520,.38,13)
# 长椅：橡木条、墨绿铸铁脚（跟车站的长椅同一种料）
IR=hexc('#3d6b55')
def bench(x,z,rot,L=1.85):
    T=mv(x,gy(x,z),z)@ry(rot);K=(SQ_,'木');OAK=hexc('#b98a5c')
    for i,(zz,y) in enumerate(((-.20,.448),(-.10,.440),(.0,.436),(.10,.440),(.20,.452))):box(K,(L,.032,.088),(0,y,zz),vary(OAK,.035),T,.010)
    for y,zz in((.60,-.285),(.71,-.315),(.82,-.345)):box(K,(L,.088,.030),(0,0,0),vary(OAK,.035),T@mv(0,y,zz)@rx(-.27),.010)
    for xx in(-L/2+.16,0,L/2-.16):
        I=(SQ_,'铁');f=lambda *p:[(xx,a,b) for b,a in p]
        tube(I,f((.27,0),(.24,.16),(.21,.34),(.19,.415)),.019,IR,T);tube(I,f((-.33,0),(-.27,.16),(-.235,.34),(-.245,.46),(-.30,.66),(-.365,.88)),.019,IR,T);tube(I,f((.22,.415),(-.24,.41)),.016,IR,T);tube(I,f((.24,.20),(.0,.27),(-.26,.20)),.012,IR,T)
        for zz in(.27,-.33):lathe(I,[(0,0),(.036,0),(.034,.018),(0,.024)],IR,T@mv(xx,0,zz),10)
        if xx:tube(I,f((.20,.44),(.235,.56),(.19,.645),(.02,.66),(-.20,.65),(-.30,.64)),.015,IR,T);box(K,(.055,.026,.30),(xx,.672,.0),vary(OAK,.03),T,.010)
def ringbench(t):
    x,z=t['p'];y=gy(x,z);K=(SQ_,'木');OAK=hexc('#b98a5c');R0,R1=1.16,1.66
    for i in range(6):
        a=(i+.5)*np.pi/3;T=mv(x,y,z)@ry(-a+math.pi/2)          # 局部 +Z 朝外
        for j in range(5):
            r0=R0+(R1-R0)*j/5+.004;r1=R0+(R1-R0)*(j+1)/5-.004;h0,h1=r0*math.tan(np.pi/6)-.004,r1*math.tan(np.pi/6)-.004;q=Polygon([(-h0,r0),(h0,r0),(h1,r1),(-h1,r1)]);M=np.eye(4);M[:3,0]=(1,0,0);M[:3,1]=(0,0,1);M[:3,2]=(0,1,0);prism(K,q,.418,.450,vary(OAK,.035),T@M,.008,back=True)
        for s in(-1,1):
            f=lambda *p:[(s*.42,a_,b_) for b_,a_ in p];tube((SQ_,'铁'),f((R1-.02,0),(R1-.06,.18),(R1-.10,.40)),.019,IR,T);tube((SQ_,'铁'),f((R0+.03,0),(R0+.06,.18),(R0+.08,.40)),.019,IR,T);tube((SQ_,'铁'),f((R1-.03,.405),(R0+.03,.405)),.016,IR,T)
            for b_ in(R1-.02,R0+.03):lathe((SQ_,'铁'),[(0,0),(.036,0),(.034,.018),(0,.024)],IR,T@mv(s*.42,0,b_),10)
obj('圆椅',*TREES[0]['p'],0.,ringbench,TREES[0])
BENCH=[(-2.9,-17.3,0.),(10.6,-9.9,-math.pi/2),(-8.6,11.2,math.pi),(-5.7,14.6,math.pi/2),(-.6,15.4,-math.pi/2),(-11.35,-2.4,math.pi/2)]
for i,b in enumerate(BENCH):obj(f'长椅{i+1}',*b,bench,*b)
# 树
def tree(t):
    x,z=t['p'];y0=gy(x,z);r=np.random.default_rng(t['s']);H_,R_=t['h'],t['r'];K=(SQ_,'木');BK=hexc('#7d6552');inn=kerb(t['pit'],.10 if not t['bench'] else .12,.13);soil(inn.buffer(.02),lambda a,b:gy(a,b)+.05);leafmass(inn,lambda a,b:gy(a,b)+.03,260,.10,.16,GRN[:3],t['s']+70)
    trunk=[(x,y0-.05,z),(x+.03,y0+.35,z),(x+r.normal(0,.06),y0+H_*.18,z+r.normal(0,.06)),(x+r.normal(0,.10),y0+H_*.34,z+r.normal(0,.10)),(x+r.normal(0,.12),y0+H_*.55,z+r.normal(0,.12)),(x+r.normal(0,.10),y0+H_*.78,z+r.normal(0,.1))];tr_=np.array(trunk);k=R_/3
    tube(K,trunk,[.30*k,.205*k,.175*k,.15*k,.095*k,.035*k],BK,n=12)
    for a in np.arange(5)*2*np.pi/5+.3:tube(K,[(x+.34*k*math.cos(a),y0-.02,z+.34*k*math.sin(a)),(x+.20*k*math.cos(a),y0+.08,z+.20*k*math.sin(a)),(x+.10*k*math.cos(a),y0+.42,z+.10*k*math.sin(a))],[.05,.075*k,.05],BK,n=7)
    lob=[(np.array((x,y0+H_*.83,z)),R_*.50)];nb=7
    for i in range(nb):
        a=i*2*np.pi/nb+r.uniform(-.25,.25);e=r.uniform(.62,.78);f=H_*r.uniform(.50,.60);c=np.array((x+R_*.60*math.cos(a),y0+f,z+R_*.60*math.sin(a)));lob.append((c,R_*r.uniform(.40,.50)))
    for i in range(5):
        a=i*2*np.pi/5+.6+r.uniform(-.25,.25);lob.append((np.array((x+R_*.36*math.cos(a),y0+H_*r.uniform(.69,.76),z+R_*.36*math.sin(a))),R_*r.uniform(.40,.47)))
    for i,(c,rr) in enumerate(lob[1:]):
        b=tr_[3] if i<nb else tr_[4];m=(b+c)/2+np.array((0,-.12,0));tube(K,[b,m,c],[.075*k,.05*k,.02*k],BK,n=7)
        for q in range(3):d=r.normal(0,1,3);d/=np.linalg.norm(d);tube(K,[m,(m+c)/2+d*.2,c+d*rr*.7],[.03*k,.02*k,.008],BK,n=5)
    C0=np.array((x,y0+H_*.60,z))
    for c,rr in lob:
        n=int(430*(rr/1.4)**2)
        for _ in range(n):
            d=r.normal(0,1,3);d/=np.linalg.norm(d);q=c+d*np.array((1,.84,1))*rr*(r.uniform(.72,1.03));ins=max(((1-np.linalg.norm((q-c2)/np.array((1,.84,1)))/r2) for c2,r2 in lob));ins=max(0,ins)
            if ins>.42:continue
            o=(q-C0);o/=np.linalg.norm(o)+1e-6;n_=d*.62+o*.5;n_/=np.linalg.norm(n_);up=.5+.5*n_[1];hh=(q[1]-(y0+H_*.36))/(H_*.62);ao=np.clip(.25+.55*hh+.35*d[1]-.9*ins,0.05,1);l=np.clip(.55*up+.5*hh+r.normal(0,.10),0,.999)
            LEAFS.append((*q,*n_,LIME[int(l*4)],.235*r.uniform(.8,1.25),r.uniform(0,6.28),float(ao)))
for i,t in enumerate(TREES):obj(f'树{i+1}',*t['p'],0.,tree,t)
LA=np.array([(a[0],a[1],a[2],a[3],a[4],a[5],*a[6],a[7],a[8],a[9]) for a in LEAFS],'f4');LA.tofile('/tmp/k/out/leaf.bin');print('叶片',len(LA))
json.dump(dict(obj={k:[*v[0],v[1]] for k,v in OBJ.items()},leaf=LRNG,lamps=[[x,gy(x,z),z,r] for x,z,r in LAMPP],zm=[-3.6,gy(-3.6,-11.2),-11.2,2.6]),open('/tmp/k/out/place.json','w'))
# 晚上的灯：路灯、门灯、窗、钟面、钟楼顶层
LAMPS=[(x,gy(x,z)+3.7,z,11.,11.,.5) for x,z,_ in LAMPP]
for s in(-1,1):LAMPS.append((*(TF[0]@np.array((s*2.06,2.55,S1+.34,1)))[:3],1.15,5.,.25))
for k in range(4):LAMPS.append((*(TF[k]@np.array((0,CY,S2+1.3,1)))[:3],.85,4.6,.2))
LAMPS.append((0,13.45,0,2.2,7.5,.2))
for k in(0,1,2):LAMPS.append((*(TF[k]@np.array((0,6.2,S1+.9,1)))[:3],.45,3.2,.15))

LAMPS+=[(0.,13.75,-2.2,2.6,6.5,.3),(0.,13.75,2.2,2.6,6.5,.3)]   # 钟室地板上两盏暖灯，从下面照大钟

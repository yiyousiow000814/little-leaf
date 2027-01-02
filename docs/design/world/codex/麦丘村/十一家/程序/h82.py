# 麦丘村 11082 后院：院子整平，围墙从地面到顶同一面石墙、每层水平、墙顶整齐分级
import os,math,json
import numpy as np
VW_=os.environ.get('VW','A');TOWN='mq';ZONE='麦丘村';HOUSES='';CEN=(7295.,8533.);MAPD='/tmp/mq';HFILE='/tmp/mq/麦丘村.json';YARD=64.05
PU=lambda u,v:(7287.26-.6247*u+.7808*v,8528.13+.7808*u+.6247*v)
def VU(u,v,y,u2,v2,y2,f):a,b=PU(u,v),PU(u2,v2);return(a,(b[0]-a[0],a[1]-b[1]),y,y2-(y-1.65),f)
EYE,DIR,EYEY,ATH,FOV={'I1':VU(1.75,-.95,66.02,1.02,-.1,66.50,40),'I2':VU(.75,-7.0,64.75,1.28,-5.7,64.30,38),'I3':VU(1.55,10.6,64.95,.60,9.15,64.25,40),'I4':VU(.9,-1.75,64.75,.95,-.25,64.25,42),'C2':VU(3.65,.40,65.70,3.65,-6.,65.70,68.1),'Z':VU(9.8,-10.6,65.3,9.3,-7.2,63.6,40),'H':VU(9.8,-10.6,65.3,3.2,-.5,65.4,58),'K':VU(4.5,-15.5,70.2,.6,-1.5,64.3,50),'E':VU(.25,-8.1,65.1,.1,-1.,65.0,58),'V':VU(4.6,-3.0,65.6,2.9,0.,65.35,55),'N':VU(-4.6,-4.9,65.7,-.2,0.,65.0,62),'S':VU(9.6,-1.0,65.3,4.8,3.2,65.3,62),'A':((7296.06,8533.29),(3.26,3.58),65.63,.77,63),'R1':VU(9.8,-10.6,65.3,4.6,.4,67.8,16),'R2':VU(-9.,-7.5,71.5,0,3.,68.2,42),'B':((7297.41,8531.13),(-4.15,-5.26),65.63,.82,61),'C':((7297.49,8534.39),(.13,3.99),65.40,.86,58),'D':((7299.52,8532.18),(0.03,3.56),65.20,.55,56),'F':VU(1.7,-11.2,65.15,-.3,0.,65.55,60),'G':VU(1.0,-3.9,65.65,.35,0.,65.25,56)}[VW_]
WCOL=('ede0c4','e6d8ba','efe4cc');RCOL=('#b95f45','#b56048');DCOL=('8a6a48','5a6a4a');TRIM=('8d7a62','9a876d');EO2,GO2=.2,.35
ROADC=[(.58,.58,.55),(.60,.60,.57),(.78,.70,.58),(.83,.73,.58)];WALKC=[(.89,.81,.67),(.91,.83,.67)];VIEWP=[(-5,-12),(-5,12),(25,36),(130,105),(130,-105),(25,-36)];ROADCOL='c9bda4';ROWS=[.46,.58,.52,.66,.50,.6,.55,.6,.5];SLL=(.55,1.15)
PALEH=('d6cdb8','cbc1ab','ded5c1','d0c6b1');KCH=('bdb39c','b1a790','c8bea8');SCH=('aca089','b6aa93','a1967f');WBASE='9a907c'
def MODH(HS):pass
src=open('/tmp/w/vkit.py').read()
i=src.index('def DCHS():');j=src.index("_t=open('/tmp/w/town.py')")
src=src.replace('B[:,2]=-(-x*s+y*c)','B[:,2]=-(-x*s+y*c);B[:,1]-=.12')
src=src.replace('L,G=base.load(TOWN)','L,G=base.load(TOWN)')
i=src.index('def DCHS():');j=src.index("_t=open('/tmp/w/town.py')")
src=src[:i]+'''def DCHS():
    HS={}
    for b in json.load(open(HFILE)):
        E=b.get('外观');R=(E or {}).get('屋顶')
        if not isinstance(R,dict) or '檐口' not in R or not b.get('宽'):continue
        E['窗']=[dict(w,式='') for w in E['窗']];E['门']=[dict(d,种='',**({'高':2.50} if b['编号']==11082 else {})) for d in E.get('门',[])];HS[b['编号']]=b
    return HS,{}
'''+src[j:]
src=src.replace('_r("abs(h-1.45)<.01","h>1.1")','_r("abs(h-1.45)<.01","h>1.1");_r("AT,62,1200,750","AT,FOV,1200,750")')
src=src.replace("exec(_t)\n",'''_r("[lin('d6ccb4'),lin('cdc2aa'),lin('dcd3be')],t,.045,.32,(.45,.95)","[lin(q) for q in('cbbd9c','c4b591','d3c6a8','bdae8b')],t,.045,.27,(.24,.46)")
exec(_t)
''',1)
exec(src)
ZW=lambda a:a-G
exec(open('/tmp/w/items.py').read());exec(open('/tmp/w/roof82.py').read())
_lt0=lant
def lant(x,z,out,lit,hang=True):
    global H
    if not LANT0:return _lt0(x,z,out,lit,hang)
    k=H;H=Part();item_lamp();LANT0.append((x,z,H));H=k
LANT0=[]
_pl0=plinth
def plinth(W,z0,z1,ops,cols,tf,out=.05,rh=.30,ln=(.38,.85)):
    if LANT0: # 石缝里面深一点；石脚一直做到车位的地下面
        z0=-.90
        n=max(1,round((z1-z0)/rh));hh=(z1-z0)/n
        for r in range(n):
            a=z0+r*hh;iv=[(-W/2-.005,W/2+.005)]
            for c,ob,w,oh in ops:
                if ob<a+hh-.03 and ob+oh>a+.03:iv=[q for s in iv for q in((s[0],min(s[1],c-w/2)),(max(s[0],c+w/2),s[1])) if q[1]-q[0]>.03]
            for s_,t_ in iv:box((t_-s_-.012,.05,hh-.004),((s_+t_)/2,-.010,a+hh/2),axis=0,col=STO[0]*.62,bev=.001,kind=.2,va=0)
    _pl0(W,z0,z1,ops,cols,tf,out,rh,ln)
Fo=np.array((7287.26,8528.13));Fr=np.array((-.6247,.7808));Fi=np.array((.7808,.6247))
H2W=lambda u,v:tuple(W2(*(Fo+Fr*u+Fi*v)))
PTS=[(7282.25,8538.20),(7299.73,8538.08),(7304.58,8531.98),(7297.00,8525.93),(7288.64,8519.38)]
Pw=[tuple(W2(*p)) for p in PTS];FC=(-7.68,-5.52);FE=(11.02,-5.52);YP=Polygon([H2W(10.99,2.38)]+Pw[1:4]+[H2W(*FC),H2W(*FE)]).buffer(0)
G2=lambda u,v:tuple(Fo+Fr*u+Fi*v)
UQ=lambda u0,v0,u1,v1:Polygon([H2W(u0,v0),H2W(u1,v0),H2W(u1,v1),H2W(u0,v1)])
LAND_,STN_=63.35,5
print('street',[float(_hk0_(H2W(q,-6.1))[0]+G) for q in(-7,-4,0,3,5.4,7,8.8,11)]) if 0 else None
_ho=hland;_hk0=hwalk;_ax=np.array(W2(*(Fo+Fi)))-np.array(W2(*Fo));_o0=np.array(W2(*Fo));_ux=np.array(W2(*(Fo+Fr)))-_o0
def hland(xy):
    p=np.atleast_2d(np.asarray(xy,float));z=np.zeros(len(p));k=contains_xy(YP,p[:,0],p[:,1])
    if (~k).any():z[~k]=_ho(p[~k])
    if k.any():
        d=p[k]-_o0;v=d@_ax;u=d@_ux;q=np.full(len(v),YARD)
        a=(u>5.25)&(v<1.80);q[a]=63.51+.02*(v[a]+1.87) # 车位
        a=(v>-1.55)&(v<.3)&(u>.9)&(u<=5.25);q[a]=YARD+(63.53-YARD)*np.clip((u[a]-.95)/4.3,0,1) # 沿墙的斜坡
        a=(abs(u-.08)<1.10)&(v<-3.02);q[a]=LAND_+(YARD-.16-LAND_)*np.clip((v[a]+4.45)/1.4,0,1)-.02
        a=(u>5.9)&(u<7.2)&(v>=1.5)&(v<2.62);q[a]=63.45 # 侧面三级
        z[k]=ZW(q)
    k=~k&(z>ZW(NB)) # 隔壁 11083 也先整平：靠墙的地 64.72，再慢慢回到原来的坡
    if k.any():
        q=p[k];d=shapely.distance(shapely.points(q),YP);sd=(q-np.array(W2(7290.,8538.)))@(np.array(W2(7290.,8537.))-np.array(W2(7290.,8538.)));w=np.clip((d-14)/16,0,1);w=w*w*(3-2*w);z[k]=ZW(NB)+(z[k]-ZW(NB))*w
    return z
NB=64.72
import bmesh
for o in list(sc.objects): # 街上旧的路沿不许伸进院子
    if o.name=='stones':o.location.z+=.022;bpy.context.view_layer.update()
    if o.type!='MESH' or o.name.startswith('land') or len(o.data.vertices)>3000000:continue
    n=len(o.data.vertices);c=np.empty(n*3,'f4');o.data.vertices.foreach_get('co',c);c=c.reshape(-1,3);mw=np.array(o.matrix_world);c=c@mw[:3,:3].T+mw[:3,3];k=contains_xy(YP.buffer(.02),c[:,0],c[:,1])
    if k.any():
        print('清掉',o.name,int(k.sum()));b=bmesh.new();b.from_mesh(o.data);b.verts.ensure_lookup_table();bmesh.ops.delete(b,geom=[b.verts[i] for i in np.nonzero(k)[0]],context='VERTS');b.to_mesh(o.data);b.free()
def hwalk(xy):
    p=np.atleast_2d(np.asarray(xy,float));z=np.asarray(_hk0(p),float).copy();k=contains_xy(YP,p[:,0],p[:,1]);z[k]=hland(p[k]);return z
# ---------- 围墙 ----------
STO=[np.array(lin(c)) for c in('c4b591','cbbd9c','b8a985','d0c3a3','b3a684','bfb08f')]
r0=np.random.default_rng(12);CT=[62.9]
while CT[-1]<68.5:CT.append(CT[-1]+(r0.uniform(.27,.33) if CT[-1]<64.9 else r0.uniform(.21,.27)))
snap=lambda z:min(CT,key=lambda c:abs(c-z))
TH=.34
def stone_(w,h,th,x,y,z,t,low=0.,k=1.):
    c=STO[int(r0.integers(6))]*r0.uniform(.93,1.07)*(1+r0.normal(0,.012,3));c=c*(1-.16*low)*np.array([1-.05*low,1,1-.10*low])*k
    box((w-.012,th+r0.normal(0,.008),h-.012),(x,y,z),axis=0,col=np.clip(c,0,1),bev=.020,kind=.2,va=.04,tf=t)
def wallrun(a,b,secs):
    """secs: [(起, 止, 墙顶海拔)]，沿 a 到 b；每层水平，接缝错开"""
    a,b=np.array(W2(*a)),np.array(W2(*b));an=math.atan2(*(b-a)[::-1]);t=M.Translation((*a,0))@M.Rotation(an,4,'Z')
    secs=[(s,e,snap(z)) for s,e,z in secs];prev=[]
    for s,e,z in secs:
        zb=ZW(63.1);box((e-s,TH-.07,ZW(z)-zb-.01),((s+e)/2,0,(ZW(z)+zb)/2),axis=0,col=STO[0]*.50,bev=.002,kind=.2,tf=t)
    for c0,c1 in zip(CT[:-1],CT[1:]):
        if c0<63.1:continue
        iv=[]
        for s,e,z in secs:
            if z>c0+.02:
                if iv and abs(iv[-1][1]-s)<.01:iv[-1][1]=e
                else:iv.append([s,e])
        js=[]
        for s,e in iv:
            x=s
            while x<e-.01:
                w=r0.uniform(.36,.72)*(1.18 if c0<64.6 else 1.)
                for _ in range(8):
                    if all(abs(x+w-q)>.10 for q in prev):break
                    w=r0.uniform(.34,.74)
                if e-x-w<.26:w=e-x if e-x<.85 else (e-x)/2
                stone_(w,c1-c0,TH,x+w/2,0,ZW((c0+c1)/2),t,max(0,1-(c0-63.9)/.55) if c0>63.6 else 1.);x+=w;js.append(x)
        prev=js
    for s,e,z in secs:box((e-s-.004,TH+.05,.09),((s+e)/2,0,ZW(z)+.047),axis=0,col=STO[0]*.55,bev=.002,kind=.2,tf=t)
    for s,e,z in secs: # 压顶：平的石板
        n=max(1,round((e-s)/.66));w=(e-s)/n
        for k in range(n):stone_(w,.11,TH+.11,s+w*(k+.5),0,ZW(z)+.055,t,0.,1.09)
    part('ywall')
def pier(p,z,ang,w=.50,zb=63.1):
    c=W2(*p);t=M.Translation((*c,0))@M.Rotation(ang,4,'Z');z=snap(z);box((w-.05,w-.05,ZW(z)-ZW(zb)+.04),(0,0,(ZW(z)+ZW(zb))/2+.02),axis=2,col=STO[0]*.55,bev=.002,kind=.2,va=0,tf=t);cs=[q for q in CT if zb-.02<=q<=z+.01];cs=cs if len(cs)%2 else [cs[0]-.28]+cs
    for c0,c1 in zip(cs[:-2:2],cs[2::2]):stone_(w*r0.uniform(.985,1.01),c1-c0,w*r0.uniform(.985,1.01),0,0,ZW((c0+c1)/2),t,max(0,1-(c0-63.9)/.55) if c0>63.6 else 1.) # 整块的转角石，两层一块
    stone_(w+.14,.13,w+.14,0,0,ZW(z)+.065,t,0.,1.10);part('ywall')
def secs(L_,zs):n=len(zs);return[(L_*k/n,L_*(k+1)/n,z) for k,z in enumerate(zs)]
ln=lambda k:math.dist(PTS[k],PTS[k+1]);ang=lambda k:math.atan2(*(np.array(Pw[k+1])-np.array(Pw[k]))[::-1])
TOP=65.50
LOW=64.30
NC=G2(*FC);ln3=math.dist(PTS[3],NC);wallrun(PTS[0],PTS[1],[(0,5.2,64.78),(5.2,ln(0),TOP)]);wallrun(PTS[1],PTS[2],[(0,ln(1),TOP)]);wallrun(PTS[2],PTS[3],[(0,ln(2),TOP)]);wallrun(PTS[3],NC,[(0,ln3-4.6,TOP),(ln3-4.6,ln3,65.0)])
wallrun(G2(*FE),G2(10.99,2.38),[(0,7.0,LOW),(7.0,7.9,64.78)])
def wu(u0,v0,u1,v1,z):L_=math.hypot(u1-u0,v1-v0);wallrun(G2(u0,v0),G2(u1,v1),[(0,L_,z)])
VF=-5.52;au=math.atan2(*(np.array(H2W(1,0))-np.array(H2W(0,0)))[::-1])
for a,b in((-7.68,-1.08),(1.24,5.13),(8.97,11.02)):wu(a,VF,b,VF,LOW)
TH=.24
RT_=64.12
for q in((-1.01,-5.3,-1.01,-2.93),(1.17,-5.3,1.17,-2.93),(1.3,-1.58,5.2,-1.58),(5.22,-5.3,5.22,-1.46),(5.35,1.80,5.95,1.80),(7.15,1.80,10.85,1.80)):wu(*q,RT_)
TH=.34
pier(NC,65.0,au,.46)
for u_ in(-1.08,1.24,5.13,8.97):pier(G2(u_,VF),64.66,au,.42)
pier(G2(*FE),LOW,au,.42)
for k,a_ in((1,ang(1)),(2,ang(1)),(3,ang(2))):pier(PTS[k],TOP,a_)
# ---------- 地 ----------
if RP.area>1:tracks(roadlines()) if roadlines().length>0 else None
print('人行道进院子',round(WP.intersection(YP).area,2));ALL=view.buffer(6);hsq=Polygon([H2W(-5.35,0),H2W(5.35,0),H2W(5.35,8.8),H2W(-5.35,8.8)])
gz=ALL.difference(unary_union([RP.buffer(.1),WP.buffer(.02),hsq,LineString(Pw).buffer(.16)]))
_rp=RP;RP=unary_union([RP,YP.buffer(.25)]);meadow(gz.difference(YP));RP=_rp
GA,GB,GC=[np.array(lin(q)) for q in('668a4a','8aa85e','b6c284')]
yg=YP.difference(unary_union([hsq.buffer(-.1)]));ground('yland',yg,hland,.12,(1,1,1),bpy.data.objects['land'].data.materials[0],-.015)
yi=YP.difference(unary_union([hsq.buffer(.03),LineString(Pw).buffer(.18)]))
PATH=UQ(-.52,-2.98,.68,-.42);ENT=UQ(-.90,-5.6,1.06,-2.98);RAMP=UQ(.68,-1.46,5.35,-.05);PA,PB=UQ(5.45,-5.75,6.95,1.66),UQ(7.45,-5.75,8.25,-.2).union(UQ(5.4,-5.75,8.75,-5.10));SDS=UQ(5.9,1.6,7.2,2.64);VEG=UQ(-4.3,-3.95,-1.9,-2.45)
STEPS=[H2W(*q) for q in((2.12,9.55),(1.95,10.20),(1.55,10.78),(1.02,11.25),(.42,11.62),(-.22,11.92),(-.90,12.15))] # 后门出来的踏脚石
STP=unary_union([Point(p).buffer(.24) for p in STEPS]);DS=Polygon([H2W(1.3,8.8),H2W(3.0,8.8),H2W(3.0,9.20),H2W(1.3,9.20)])
WLS=unary_union([UQ(-1.15,-5.5,-.88,-3.0),UQ(1.04,-5.5,1.31,-3.0),UQ(1.2,-1.72,5.35,-1.4),UQ(5.08,-5.5,5.36,-1.4),UQ(5.3,1.66,5.97,1.94),UQ(7.13,1.66,11,1.94)])
ground('joint',unary_union([PATH,ENT,RAMP.buffer(.03),PA,PB]).buffer(.0),lambda p:hland(p),.10,np.array(lin('a3977c')),'plain',.006)
ground('joint3',UQ(-7.9,-5.8,11.2,-5.15).difference(UQ(-.9,-5.4,1.06,-5.0)),lambda p:np.minimum(_hk0(p)-.04,ZW(63.33)),.08,np.array(lin('a3977c')),'plain')
ground('joint2',UQ(-8.,-6.0,11.4,-5.3).difference(UQ(-.9,-5.52,1.06,-5.2)).difference(UQ(5.3,-5.6,8.8,-5.2)),lambda p:_hk0(p)-.06,.10,np.array(lin('a3977c')),'plain')
yi=yi.difference(unary_union([STP,DS,PATH,ENT,RAMP,PA,PB,SDS,VEG,WLS,UQ(-9,-6.5,12,-5.33)]))
for r1,r2,n in((0,4.5,560000),(4.5,9,480000),(9,16,200000),(16,40,150000)):
    q=yi.intersection(Point(0,0).buffer(r2)).difference(Point(0,0).buffer(r1) if r1 else Point(-99,0))
    if not q.is_empty:grass('grass',q,hland,n,(.018,.050),.0045+r1*.0005,(.30,.95))
rr=np.random.default_rng(5);RS=[[],[],[],0]
def rstone(q,zt,h,col,r=.016):
    """圆边的石板：角先磨圆，边上三圈圆弧"""
    q=q.buffer(-.030).buffer(.030) if q.area>.02 else q
    if q.is_empty or q.geom_type!='Polygon':return
    from shapely.geometry.polygon import orient
    rg=[(0,-h),(0,-r),(.30*r,-.30*r),(r,0)];A=[];m=None
    for k,(i_,dz) in enumerate(rg):
        e=orient(q.buffer(-i_) if i_ else q).exterior;m=m or max(12,int(e.length/.07));e0=orient(q).exterior
        a=np.array([e0.interpolate(t,True).coords[0] for t in np.arange(m)/m]);c=np.array(q.centroid.coords[0]);d=a-c;a=a-d/np.linalg.norm(d,axis=1,keepdims=True)*i_;z=(zt(a) if callable(zt) else np.full(m,zt))+dz;A.append(np.c_[a,z])
    b=RS[3];RS[0].append(np.concatenate(A));c=np.array(q.centroid.coords[0]);RS[0].append(np.array([[*c,A[3][:,2].mean()+.001]]));n=4*m
    for k in range(3):
        for i in range(m):j=(i+1)%m;RS[1].append((b+k*m+i,b+k*m+j,b+(k+1)*m+j));RS[1].append((b+k*m+i,b+(k+1)*m+j,b+(k+1)*m+i))
    for i in range(m):RS[1].append((b+3*m+i,b+3*m+(i+1)%m,b+n))
    RS[2].append(np.tile(np.clip(col,0,1),(7*m,1)));RS[3]+=n+1
def part_rs(name):
    global RS
    tris(name,np.concatenate(RS[0]),RS[1],np.concatenate(RS[2]),'stone',kind=np.full(RS[3],.2),smooth=True);RS=[[],[],[],0]
for p in STEPS:
    a=np.linspace(0,2*pi,8)[:-1]+rr.uniform(-.2,.2,7);q=Polygon([(p[0]+rr.uniform(.23,.31)*math.cos(x),p[1]+rr.uniform(.23,.31)*math.sin(x)) for x in a]).convex_hull;rstone(q,float(hland(p)[0])+.045,.16,STO[int(rr.integers(6))]*.98)
part_rs('stepst')
def brick_(uv,rd,ws,rs,zf,name,col=STO,h=.14):
    """uv 矩形里铺石板：一行一行错缝；rd=0 行沿 u"""
    u0,v0,u1,v1=uv;L_,D_=(u1-u0,v1-v0) if rd==0 else (v1-v0,u1-u0);n=max(1,round(D_/rs));d=D_/n
    for k in range(n):
        x=0;f=True
        while x<L_-.01:
            w=rr.uniform(*ws)*(.55 if f and k%2 else 1);f=False;w=L_-x if L_-x-w<ws[0]*.55 else w;a,b=k*d,(k+1)*d;q=(x,a,x+w,b) if rd==0 else (a,x,b,x+w);P_=UQ(u0+q[0],v0+q[1],u0+q[2],v0+q[3]).buffer(-.008);rstone(P_,zf,h,col[int(rr.integers(len(col)))]*rr.uniform(.98,1.10));x+=w
    part_rs(name)
GHH=lambda p:hland(p)+.03
brick_((-.50,-2.98,.66,-.40),1,(.42,.72),.58,GHH,'path');brick_((.70,-1.44,5.22,-.08),0,(.46,.78),.45,GHH,'ramp');brick_((-.86,-5.50,1.02,-4.45),0,(.45,.8),.40,GHH,'landing')
UV_=lambda p:(np.atleast_2d(p)-_o0)@np.c_[_ux,_ax]
def ENTZ(p):
    p=np.atleast_2d(p);v=UV_(p)[:,1];w=np.clip((-5.55-v)/.5,0,1);return ZW(LAND_+.01)*(1-w)+(_hk0(p)+.030)*w
def APR(p):
    p=np.atleast_2d(p);v=UV_(p)[:,1];w=np.clip((-5.60-v)/.62,0,1);return ZW(63.467)*(1-w)+(_hk0(p)+.030)*w

def pavement():
    """人行道这一段重铺：沿着路沿一行一行，接缝错开，石板不互相压"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    Z_=WP.intersection(UQ(-15.,-16.,17.,-3.)).difference(YP);o=bpy.data.objects.get('stones');keep=[]
    if o:
        me=o.data;n=len(me.vertices);c=np.empty(n*3,'f4');me.vertices.foreach_get('co',c);mw=np.array(o.matrix_world);c=c.reshape(-1,3)@mw[:3,:3].T+mw[:3,3];e=np.empty(len(me.edges)*2,'i4');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2)
        k,lb=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False);cnt=np.bincount(lb);cx=np.c_[np.bincount(lb,c[:,0])/cnt,np.bincount(lb,c[:,1])/cnt];rd=np.zeros(k);np.maximum.at(rd,lb,np.hypot(*(c[:,:2]-cx[lb]).T))
        walk=contains_xy(WP.buffer(-.16),cx[:,0],cx[:,1]);ki=contains_xy(Z_,cx[:,0],cx[:,1])&walk
        near=np.nonzero(walk&~ki&(shapely.distance(shapely.points(cx),Z_)<1.5))[0]
        for q in near:keep.append(MultiPoint(c[lb==q][:,:2]).convex_hull)
        b=bmesh.new();b.from_mesh(me);b.verts.ensure_lookup_table();bmesh.ops.delete(b,geom=[b.verts[i] for i in np.nonzero(ki[lb])[0]],context='VERTS');b.to_mesh(me);b.free();print('人行道拿掉',int(ki.sum()),'块')
    Z_=Z_.difference(unary_union([UQ(-.88,-6.12,1.04,-5.4),UQ(5.34,-6.26,8.76,-5.4),LineString([G_ for G_ in(H2W(*FC),H2W(*FE))]).buffer(.18)]+keep))
    kb=RP.boundary.intersection(UQ(-22.,-18.,24.,-4.))
    kb=max(shapely.ops.linemerge(kb).geoms,key=lambda g:g.length) if kb.geom_type!='LineString' else kb
    kb=kb.simplify(.03);L_=kb.length;d0=.18;R_=np.random.default_rng(4)
    for k,w in enumerate([.52,.60,.48,.64,.52,.58,.5,.6,.5,.6,.5]):
        st=kb.buffer(d0+w,quad_segs=24).difference(kb.buffer(d0,quad_segs=24)).intersection(Z_);d0+=w
        if st.is_empty:continue
        x=-R_.uniform(0,.8)
        while x<L_:
            l=R_.uniform(.72,1.12);p,q=kb.interpolate(max(x,0)),kb.interpolate(min(x+l,L_));d=np.array((q.x-p.x,q.y-p.y));m=np.hypot(*d)
            if m>.05:
                d/=m;nn=np.array((-d[1],d[0]));P0,P1=np.array((p.x,p.y)),np.array((q.x,q.y));g=Polygon([P0-nn*9,P1-nn*9,P1+nn*9,P0+nn*9]).intersection(st)
                for h_ in (g.geoms if hasattr(g,'geoms') else [g]):
                    h_=h_.buffer(-.009,join_style=2) if h_.geom_type=='Polygon' else h_
                    if h_.geom_type=='Polygon' and h_.area>.012:rstone(h_,lambda p:_hk0(p)+.030,.06,STW[int(R_.integers(len(STW)))]*R_.uniform(.97,1.05))
            x+=l
    part_rs('stones_new')
import shapely.ops
from shapely.geometry import MultiPoint
STW=[np.array(lin(q)) for q in('cbbd9c','c4b591','d3c6a8','bdae8b')];pavement()
brick_((-.86,-6.10,1.02,-5.52),0,(.5,.9),.58,ENTZ,'apron')
brick_((5.36,-6.24,8.74,-5.50),0,(.5,.8),.64,APR,'apron')
brick_((5.47,-5.48,6.93,1.64),1,(.46,.8),.365,GHH,'padst');brick_((6.97,-5.48,7.43,-5.12),0,(.4,.5),.46,GHH,'padst');brick_((8.27,-5.48,8.72,-5.12),0,(.4,.5),.46,GHH,'padst');brick_((7.47,-5.48,8.23,-.2),1,(.46,.8),.38,GHH,'padst')

# 墙脚：草长高一点，疏疏密密，几丛野花
def along(g,n,sd,off):
    r=np.random.default_rng(sd);o=[]
    for s in r.uniform(0,g.length,n):
        p=g.interpolate(s)
        if noise_(V((s*.55,sd,1.)))+r.normal(0,.12)>-.05:o.append((p.x+r.normal(0,off),p.y+r.normal(0,off)))
    o=np.array(o);return o[contains_xy(yi,o[:,0],o[:,1])]
inner=YP.buffer(-.24).exterior;hw_l=LineString([H2W(-5.42,5.5),H2W(-5.42,8.87),H2W(1.2,8.87)]);hw_2=LineString([H2W(3.1,8.87),H2W(5.42,8.87),H2W(5.42,5.5)])
tufts(along(inner,900,3,.07),(.10,.26),40,.09,(.25,.8));tufts(along(hw_l,240,4,.05),(.07,.18),34,.07,(.25,.75));tufts(along(hw_2,110,6,.05),(.07,.18),34,.07,(.25,.75))
rd_=unary_union([STP,DS,PATH]).buffer(.03).boundary;tufts(along(rd_,260,9,.02),(.03,.08),14,.04,(.25,.55))
SH=[((7299.10,8529.80),.86),((7294.65,8536.95),.80),((7303.0,8532.3),.52)];YF=yi.difference(unary_union([Point(*W2(*a)).buffer(b+.10) for a,b in SH]))
def bloom(at,col,R,r,nr=None):
    P=[];F=[];C=[];yc=np.array(lin('e2b33e'));np_=8
    for c in at:
        a0=r.uniform(0,6.3);n_=np.array([r.normal(0,.30),r.normal(0,.30),1.]) if nr is None else nr+r.normal(0,.2,3);n_/=np.linalg.norm(n_);u=np.cross(n_,[.3,1,.1]);u/=np.linalg.norm(u);w=np.cross(n_,u);k=R*r.uniform(.8,1.15);cc=col*r.uniform(.93,1.06)
        for q in range(np_):
            a=a0+q*2*pi/np_;d=u*math.cos(a)+w*math.sin(a);e=-u*math.sin(a)+w*math.cos(a);b=len(P);P+=[c+d*k*.18-e*k*.08,c+d*k*.18+e*k*.08,c+d*k*.66+e*k*.27+n_*k*.10,c+d*k*.95+e*k*.16+n_*k*.05,c+d*k*.95-e*k*.16+n_*k*.05,c+d*k*.66-e*k*.27+n_*k*.10];F+=[(b,b+1,b+2,b+5),(b+5,b+2,b+3,b+4)];C+=[cc*.92,cc]
        b=len(P);P+=[c+n_*k*.17]+[c+(u*math.cos(t)+w*math.sin(t))*k*.27+n_*k*.05 for t in np.arange(6)*pi/3];F+=[(b,b+1+2*t,b+1+(2*t+1)%6,b+1+(2*t+2)%6) for t in range(3)];C+=[yc]*3
    if P:tris('bloom',P,F,np.array(C),'leaf')
def flowers(cs,cols,n,h,sz,sd):
    r=np.random.default_rng(sd)
    for i,c in enumerate(cs):
        m=int(r.integers(5,n));p=np.array(c)+r.normal(0,.13,(m,2));p=p[contains_xy(YF,p[:,0],p[:,1])];m=len(p)
        if not m:continue
        z=hland(p);H_=r.uniform(*h,m);col=np.array(lin(cols[i%len(cols)]))
        for (x,y),z0,q in zip(p,z,H_):tube([(x,y,z0),(x+.01,y,z0+q*.6),(x+.02,y+.01,z0+q)],.003,lin('6f8f4e'),.3,4)
        bloom(np.c_[p+[.02,.01],z+H_],col,sz*.62,r)
    part('stems')
# 草地里的小白花、三叶草，一片一片
cl=np.random.default_rng(31).uniform(yi.bounds[:2],yi.bounds[2:],(260,2));cl=cl[contains_xy(yi.buffer(-.3),cl[:,0],cl[:,1])];cl=cl[nz(cl,.45,2.)>.08][:46];flowers(cl,('f6f3e6','f6f3e6','f1dc82'),9,(.05,.09),.026,7)
bd=[]
for s0 in np.arange(.8,inner.length,2.9):
    p=inner.interpolate(s0);q_=np.random.default_rng(int(s0*10)).normal(0,1,(16,2))
    if not contains_xy(yi.buffer(.1),p.x,p.y):continue
    a=inner.interpolate(s0+.1);d=np.array((a.x-p.x,a.y-p.y))/.1;n_=np.array((-d[1],d[0]));c=np.array(yi.representative_point().coords[0]);n_=n_*np.sign((np.array(YP.centroid.coords[0])-(p.x,p.y))@n_)
    bd.append([np.array((p.x,p.y))+d*q_[k,0]*.42+n_*(.10+abs(q_[k,1])*.13) for k in range(16)])
for k,b in enumerate(bd): # 花丛下面的叶子
    b=np.array(b);m=520;c=b[np.random.default_rng(k).integers(len(b),size=m)]+np.random.default_rng(k+9).normal(0,.06,(m,2));c=c[contains_xy(yi,c[:,0],c[:,1])];m=len(c)
    if m:q_=np.random.default_rng(k+3);hh=q_.uniform(.03,.20,m);leaves('bedleaf',np.c_[c,hland(c)+hh],q_.normal(0,.5,(m,3))+[0,0,1.],.050,green(.25+hh*2.4+q_.normal(0,.08,m)))
for k,b in enumerate(bd):tufts(b,(.14,.34),26,.07,(.3,.9));flowers(b,(('e9785c','f4f0e2'),('b9a2da','f4f0e2'),('f0c860','f4f0e2'),('e79aa8','f6ead0'))[k%4],14,(.18,.42),.055,40+k)
c_=along(inner,330,21,.11);flowers(c_[:40],('f4f0e2','e9c76a','c8b4dc','f4f0e2','e3a79a'),15,(.18,.38),.050,2)
# ---------- 灌木：枝、三层叶子、几团不一样大的树冠 ----------
SHP=[None]
def shrub(x,y,R,H_,sd,n=15000,size=.062,tone=0.,fl=None,up=0.):
    r=np.random.default_rng(sd);z=float(hland((x,y))[0])+up;lob=[(np.array((x,y,z+H_*.52)),R*.62),(np.array((x+R*.16,y-R*.1,z+H_*.74)),R*.40)]
    for k in range(13):a=k*2.399+r.uniform(-.4,.4);low=k%3!=0;q=(r.uniform(.40,.62) if low else r.uniform(.22,.46))*R;lob.append((np.array((x+q*math.cos(a),y+q*math.sin(a),z+H_*(r.uniform(.22,.40) if low else r.uniform(.52,.70)))),R*r.uniform(.34,.46)))
    for c,rad in lob:
        m=V((x+(c[0]-x)*.25,y+(c[1]-y)*.25,z-.04));tube([m,m.lerp(V(c),.55)+V((0,0,.05)),V(c)],[.022,.015,.006],lin('7a6048'),1.,7)
        for _ in range(4):d=r.normal(0,1,3);d[2]=abs(d[2])*.8+.1;d/=np.linalg.norm(d);tube([V(c),V(c+d*rad*.98)],[.007,.003],lin('86694e'),1.,5)
    part('twig');W_=np.array([q[1]**2 for q in lob]);W_/=W_.sum();P=[];N_2=[];T=[]
    for (c,rad),w in zip(lob,W_):
        m=int(n*w);d=r.normal(0,1,(m,3));d/=np.linalg.norm(d,axis=1,keepdims=True);l=np.array([noise_(V(tuple(q*2.3+sd+c))) for q in d]);f=r.uniform(.62,1.05,m)*(1+.20*l);p=c+d*(rad*f)[:,None]*[1,1,.92];ok=p[:,2]>z+.07;P.append(p[ok]);N_2.append((d+[0,0,.35])[ok]);T.append((.36+.34*d[:,2]+.95*(f-.90)+.5*(rad/R-.42)*0+.10*math.sin(c[0]*9+c[1]*7)+.25*(p[:,2]-z)/H_+r.normal(0,.07,m)+tone)[ok])
        tris('crowncore',np.array([(0,0,1),(1,0,0),(0,1,0),(-1,0,0),(0,-1,0),(0,0,-1)])*rad*.55+c,[(0,1,2),(0,2,3),(0,3,4),(0,4,1),(5,2,1),(5,3,2),(5,4,3),(5,1,4)],np.array(lin('30502a')),'plain')
    P=np.concatenate(P);leaves('bush',P,np.concatenate(N_2)+r.normal(0,.40,(len(P),3)),size,green(np.concatenate(T)))
    SHP[0]=P
    if fl:
        k=np.argsort(-(P[:,2]+r.normal(0,.25,len(P))))[:260:5]
        for q in P[k]:d=q-np.array((x,y,z+H_*.4));bloom([q+d*.03],np.array(lin(fl)),.036,r,d/np.linalg.norm(d))
GA,GB,GC=[np.array(lin(q)) for q in('44703a','6f9a4c','a3c06c')]
NR=VW_ in 'CD';shrub(*W2(7299.10,8529.80),.86,1.12,4,30000 if NR else 17000,.050 if NR else .062,.02);shrub(*W2(7294.65,8536.95),.80,1.02,9,17000,.062,-.05)
shrub(*W2(7303.0,8532.3),.52,.62,15,8000,.055,.06,'e7b0a4')
# ---------- 树、房子 ----------
GA,GB,GC=[np.array(lin(q)) for q in('5c8746','88ad5c','b9cf80')];T_={}
FRONT=VW_ in 'FGHENKSZV'
SW=[w['中'] for w in HS[11082]['外观']['窗'] if w['面']=='S']
def _curt(w,h,cur,lit,_o=curt):
    n=(cur-1-11082*7)//5-1;out=[];u=SW[n] if FRONT and 0<=n<len(SW) else None
    if u is not None and u>0: # 厨房：下半截亚麻短帘，细铜杆，窗台上香草盆
        cc=np.array(lin('efe2c4'));p,f=curtain(-w/2+.05,w/2-.05,.10,h*.50,.24,cc);p=np.array(p);out.append(tris('win_cur',p,f,cc,'cloth',smooth=True))
        global H
        kept=H;H=Part();tube([(-w/2,.24,h*.50+.012),(w/2,.24,h*.50+.012)],.006,lin('b57a4a'),.1,8);out+=part('win_rod');H=kept
        return out
    cc=np.array(lin('e6cf9a' if u is not None else '8fa58a'))
    for s_ in(-1,1):
        q=sorted((s_*(w/2+.02),s_*(w/2-w*.24)));p,f=curtain(q[0],q[1],-.02,h+.02,.26,cc);out.append(tris('win_cur',p,f,cc,'cloth',smooth=True))
    return out
_cu=curt;
_cw=cutwall
def cutwall(name,W,z0,z1,ops,col,mat,tf,top=None,step=.35):
    if name!='wall' or mat!='plaster':return _cw(name,W,z0,z1,ops,col,mat,tf,top,step)
    R_c=.03;W2_=W-2*R_c;o=_cw(name,W2_,z0,z1,ops,col,mat,tf,(lambda x:top(x)) if top else None,step);ze=top(W/2) if top else z1;P=[];U=[];F=[]
    for s in(-1,1):
        b=len(P);zs=np.linspace(z0,ze,10)
        for k in range(6):
            a=pi/2*k/5*.5
            for z in zs:x=s*(W/2-R_c+R_c*math.sin(a));P.append((x,R_c-R_c*math.cos(a),z));U.append((x,z))
        for k in range(5):
            for j in range(9):q=(b+k*10+j,b+(k+1)*10+j,b+(k+1)*10+j+1,b+k*10+j+1);F.append(q if s>0 else q[::-1])
    tris('wallc',P,F,col,mat,[U[q] for f in F for q in f],parent=tf,smooth=True);return o
_ch=chimn
def chimn(tf,c,z0,*a):
    if c['顶']<6.5 or (c['u'],c['v'])!=(E0['烟囱'][0]['u'],E0['烟囱'][0]['v']):return _ch(tf,c,z0,*a)
    u,v,w,d=c['u'],c['v'],c.get('宽',.6),c.get('深',.6);z1=c['顶'];q=np.random.default_rng(4);box((w-.06,d-.06,z1-z0),(u,v,(z0+z1)/2),axis=2,col=STO[0]*.55,bev=.003,kind=.2);n=round((z1-z0)/.235);h=(z1-z0)/n
    for k in range(n): # 田里的石头：转角整块，上下层错开
        z=z0+h*(k+.5);A_=k%2;cs=lambda:STO[int(q.integers(6))]*q.uniform(.94,1.08)
        for sy in(-1,1):
            f=q.uniform(.44,.58) if A_ else .5;ll=w if A_ else w-.44
            for a_,l in((-ll/2+ll*f/2,ll*f),(ll/2-ll*(1-f)/2,ll*(1-f))) if ll>.5 else((0,ll),):box((l-.010,.20,h-.010),(u+a_,v+sy*(d/2-.10)+q.normal(0,.004),z),axis=0,col=cs(),bev=.022,kind=.2,va=.05)
        for sx in(-1,1):
            ll=d-.40 if A_ else d;f=q.uniform(.42,.58)
            for a_,l in(((0,ll),) if ll<.4 else((-ll/2+ll*f/2,ll*f),(ll/2-ll*(1-f)/2,ll*(1-f)))):box((.22,l-.010,h-.010),(u+sx*(w/2-.11)+q.normal(0,.004),v+a_,z),axis=1,col=cs(),bev=.022,kind=.2,va=.05)
    box((w+.16,d+.16,.10),(u,v,z1+.05),axis=0,col=STO[3]*1.05,bev=.024,kind=.2);lathe((u,v,z1+.10),[(.13,0),(.115,.30),(.145,.33),(.145,.40),(.105,.40),(.10,.1)],lin('b06f52'),.2,24);part('chimn',tf)
curt=_curt;_lg0=lantglow;lantglow=lambda *k,**q:None;E0=HS[11082]['外观'];E0_W=HS[11082]['宽'];LANT0=[1];_rf82=rf;_ck=E0['烟囱'][0];rf=lambda *k,**q:roof82(*k,chim=(_ck['u'],_ck['v'],_ck['宽'],_ck['深']),**q);T_[11082]=house(11082,{},1);rf=_rf82;curt=_cu;PC.clear();LT=T_[11082]@M.Translation((E0['门灯']['中'],0,E0['门灯']['高']));item_lamp();part('lant',LT);item_lamp_glass(0.,LT);LANT0=[];lantglow=_lg0
for p,(x,y) in OBJ:
    if p['kind'] in('round','tree','apple') and math.hypot(x,y)<60 and (x>1 or VW_=='B'):h=4.6*p.get('scale',1);zt_=float(hland((x,y))[0]);tube([(x,y,zt_-.2),(x+.03,y,zt_+h*.25),(x-.02,y,zt_+h*.52)],[.13,.10,.08],lin('7d6650'),1.,12);part('tree');shrub(x,y,h*.37,h*.62,int(x*7+y)%97,20000,.11,0.,None,h*.36) if math.hypot(x,y)<22 else tree(x,y,h,h*.36,int(x*7+y)%97,.11,.15 if math.hypot(x,y)<20 else .22,12000)
ns=sorted((math.hypot(*(np.array(W2(*b['位置']['门面正中'])))),k) for k,b in HS.items() if k!=11082)
if VW_=='C2':
    for o in sc.objects:
        if o.type=='MESH' and 'plaster' not in '' and o.name.startswith(('wall','win','door','roof','rf','hip','ridge','mull','lant','sh','pipe','chimn','hd','eave','leafdoor')):o.hide_render=True
for d,k in ns:
    x,y=W2(*HS[k]['位置']['门面正中'])
    if d<75 and x>2 and abs(y)<x*1.3+10:T_[k]=house(k,{},k%7,False);print('邻居',k,round(d))
farhouses(list(T_),60)
def own(names):
    for n_,A in L:
        if n_ in names:
            B=A.copy();k=np.repeat((np.abs(B.reshape(-1,3,6)[:,0,[0,2]]).max(1)<110),3);B=B[k]
            if len(B):tris('rail',np.c_[B[:,0],-B[:,2],B[:,1]-G],np.arange(len(B)).reshape(-1,3),(B[:,3:6]**2.2),'plain')
own(('RailFormation','RailSleepers'))
OUT=YP.buffer(.35)
for P in lines('lowwall',60):
    g=LineString(P).difference(OUT)
    for q in(g.geoms if hasattr(g,'geoms') else [g]):
        if q.length>.4 and max(c[0] for c in q.coords)>1:lowwall(list(q.coords),cols=('c4b591','cbbd9c','b8a985','d0c3a3'),near=22)
for P in lines('hedge',60):
    for a,b in zip(P[:-1],P[1:]):
        if math.dist(a,b)>.5 and max(a[0],b[0])>1:hedge([a,b],hland,.62,1.12)
# ---------- 前面：台阶、门、车位、菜地 ----------
TF=T_[11082];Z0=64.20;at=lambda u,v,z=Z0:TF@M.Translation((u,v,z-Z0));zl=lambda z:z-Z0
WC_=lin('cfc2a2')
def steps_(u0,u1,v0,dv,n,z0,rise,name,sg=1):
    for k in range(n):
        m=max(2,round((u1-u0)/.9));L_=(u1-u0)/m
        for j in range(m):box((L_-.008,dv+.10,rise+.06),(u0+L_*(j+.5),v0+sg*(dv*(k+.5)+.03),zl(z0+rise*(k+1))-(rise+.06)/2),axis=0,col=STO[int(rr.integers(6))]*rr.uniform(1.0,1.12),bev=.018,kind=.2,va=.04)
        box((u1-u0-.02,dv+.02,zl(z0+rise*(k+1))-.08-zl(63.0)),((u0+u1)/2,v0+sg*(dv*(k+.5)+.04),(zl(z0+rise*(k+1))-.08+zl(63.0))/2),axis=0,col=STO[0]*.55,bev=.002,kind=.2)
    part(name,TF)
steps_(-.86,1.02,-4.45,.30,5,LAND_,.14,'gatestep');steps_(5.99,7.11,1.62,.30,3,63.58,.47/3,'sidestep')
IR=lin('3f474d');BL='6f8a96'
def leaf(u,v,z,w,a,sg,h=.98):
    """一扇矮木门：转轴在 (u,v)，往 sg 方向伸；圆头竖条、两横一斜、铁铰链和插销"""
    t=TF@M.Translation((u,v,z-Z0))@M.Rotation(a,4,'Z');c=np.array(lin(BL));n=max(5,round(w/.115));X=lambda x:sg*x
    for k in range(n):
        x=.035+(w-.07)*k/(n-1);hh=h-.16+.14*math.sin(pi*k/(n-1));box((.070,.022,hh),(X(x),-.030,.06+hh/2),axis=2,col=c*rr.uniform(.95,1.06),bev=.005,kind=1.1);lathe((X(x),-.030,.06+hh-.004),[(.035,0),(.033,.012),(.024,.024),(.010,.031),(.001,.033)],c,1.1,12)
    for zz in(.22,h-.26):box((w-.01,.036,.085),(X(w/2),.0,zz),axis=0,col=c*.97,bev=.007,kind=1.1)
    zz0,zz1=.27,h-.31;l=math.hypot(w-.10,zz1-zz0);box((l,.030,.070),(X(w/2),.002,(zz0+zz1)/2),rot=M.Rotation(-math.atan2(zz1-zz0,w-.10)*sg,3,'Y'),axis=0,col=c*.94,bev=.006,kind=1.1)
    for zz in(.22,h-.26):
        box((w*.42,.006,.036),(X(w*.21),-.045,zz),axis=0,col=IR,bev=.0025,kind=.1);tube([(X(-.012),-.030,zz-.05),(X(-.012),-.030,zz+.05)],.012,IR,.1,12)
        for q in(.10,.24,.36):dome((X(w*q),-.049,zz),.009,(0,-1,0),IR)
    part('gate',t)
def latch(u,v,z):box((.12,.012,.030),(u,v-.055,zl(z)+.66),axis=0,col=IR,bev=.003,kind=.1);lathe((u+.03,v-.075,zl(z)+.655),[(.0,0),(.014,.002),(.016,.014),(.010,.026),(.0,.028)],IR,.1,12);part('latch',TF)
OP=1.25
leaf(-.845,-5.50,LAND_+.02,.915,OP,1);leaf(1.005,-5.50,LAND_+.02,.915,0,-1)
leaf(5.36,-5.50,63.47,1.685,0,1);leaf(8.74,-5.50,63.47,1.685,0,-1);latch(7.05,-5.50,63.47)
# 台阶边一根铁扶手
hp=[(.93,-4.52,zl(LAND_)+.92),(.93,-3.08,zl(YARD)+.90)];tube([(.93,-4.52,zl(LAND_)),hp[0]],.014,IR,.1,10);tube([(.93,-3.08,zl(YARD-.1)),hp[1]],.014,IR,.1,10);tube([(.93,-4.80,hp[0][2]-.05),(.93,-4.72,hp[0][2]),hp[0],hp[1],(.93,-2.86,hp[1][2]),(.93,-2.78,hp[1][2]-.05)],.019,IR,.1,12);part('rail_',TF)
for s_ in(-1,1):
    for z in(-.35,.95,2.2):box((.13,.10,.030),(s_*(E0_W/2+.07),.10,z),axis=0,col=IR,bev=.004,kind=.1)
part('clips',TF)
# 信箱，挂在院门右边的石柱上
mb=TF@M.Translation((1.24,VF-.21,zl(64.28)));item_mailbox();part('mailbox',mb)
# 房门：把手、长铰链、狗抓的痕迹
def doorfit(c,w,h,f):
    t=TF@M.Translation((c,0 if f=='S' else 8.8,0))@(M.Rotation(0 if f=='S' else pi,4,'Z'));br=lin('b08d4a');x=w/2-.13
    box((.045,.008,.19),(x,.111,1.0),axis=2,col=br,bev=.003,kind=.1);tube([(x,.112,1.02),(x,.060,1.02),(x-.02,.050,1.02),(x-.115,.050,1.018)],.0095,br,.1,12);dome((x,.106,.94),.007,(0,-1,0),lin('2a2622'))
    for z in(.30,h-.60):
        box((w*.62,.007,.040),(-w/2+w*.31,.085,z),axis=0,col=IR,bev=.003,kind=.1)
        for q in(.08,.30,.54):dome((-w/2+w*q,.081,z),.011,(0,-1,0),IR)
    if f=='S':
        q_=np.random.default_rng(3)
        for k in range(9):
            a=-.22+k*.05+q_.normal(0,.012);z=q_.uniform(.50,.66);l=q_.uniform(.10,.24);tube([(a,.1135,z),(a+.006,.1135,z-l*.5),(a+.016,.1135,z-l)],.0022,lin('b8946a'),1.1,5)
    part('doorfit',t)
for a in E0['门']:doorfit(a['中'] if a['面']=='S' else a['中'],a['宽'],a['高'],a['面'])
# 胶靴两双、扫把
for k,(u,a) in enumerate(((.905,.06),(1.035,-.07))):item_boot(1.,'5f7350',k==0);part('boot',at(u,-.32,YARD+.035)@M.Rotation(a,4,'Z'))
for k,(u,a) in enumerate(((1.225,.12),(1.335,-.14))):item_boot(.72,'c9a04c',k==0);part('boot',at(u,-.30,YARD+.035)@M.Rotation(a,4,'Z'))
tube([(-.66,-.30,zl(YARD)+.34),(-.72,-.045,zl(YARD)+1.45)],.012,lin('b08a5c'),1.1,10)
for k in range(60):
    q=rr.normal(0,1,2);tube([(-.66,-.30,zl(YARD)+.36),(-.655+q[0]*.030,-.315+q[1]*.016,zl(YARD)+.24),(-.65+q[0]*.062,-.33+q[1]*.03,zl(YARD)+.045)],.0032,np.array(lin('c2a05e'))*rr.uniform(.8,1.1),1.1,5)
tube([(-.66,-.302,zl(YARD)+.37),(-.657,-.312,zl(YARD)+.27)],.026,lin('8d4a3a'),.6,12);part('broom',TF)
# 菜地：石边、松土、三行生菜
rr2=np.random.default_rng(8);u0,v0,u1,v1=-4.3,-3.95,-1.9,-2.45
for a,b,c_0,ax in((u0,u1,v0,0),(u0,u1,v1,0),(v0,v1,u0,1),(v0,v1,u1,1)):
    n=round((b-a)/.34);w=(b-a)/n
    for k in range(n):p=(a+w*(k+.5),c_0) if ax==0 else (c_0,a+w*(k+.5));box((w-.01,.13,.20) if ax==0 else (.13,w-.01,.20),(*p,zl(YARD)+.02),axis=ax,col=STO[int(rr2.integers(6))]*rr2.uniform(.95,1.08),bev=.024,kind=.2)
part('vegedge',TF)
gx,gy=np.meshgrid(np.linspace(u0+.05,u1-.05,61),np.linspace(v0+.05,v1-.05,41));gz_=zl(YARD)+.045+.028*np.cos((gy-v0)/(v1-v0)*3*2*pi+pi)+rr2.normal(0,.006,gx.shape);n=41*61;I=np.arange(n).reshape(41,61);F=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4)
tris('soil',np.c_[gx.ravel(),gy.ravel(),gz_.ravel()],F,np.array(lin('7a5a42'))*rr2.uniform(.9,1.08,(len(F),1)),'plain',parent=TF,smooth=True)
def lettuce(p,R,col,sd):
    q=np.random.default_rng(sd);P=[];F=[];C=[]
    for ring_,(m,el,l) in enumerate(((9,.35,1.),(8,.75,.86),(6,1.1,.66),(4,1.4,.45))):
        for k in range(m):
            a=2*pi*k/m+ring_*.5+q.normal(0,.1);d=np.array((math.cos(a),math.sin(a),0));s=np.array((-d[1],d[0],0));L_=R*l*q.uniform(.9,1.1);b=len(P);ph=q.uniform(0,6)
            for i in range(6):
                t=i/5;c=np.array(p)+d*L_*(t*math.cos(el*(1-.45*t)))+np.array((0,0,L_*t*math.sin(el*(1-.25*t))+.01));w_=L_*.52*math.sin(min(1,t*1.15+.12)*pi*.72)
                for j in range(5):x=(j-2)/2;P.append(c+s*w_*x+np.array((0,0,.10*L_*x*x+.05*L_*t*math.sin(ph+j*2.6+i*1.3))))
            F+=[(b+i*5+j,b+i*5+j+1,b+i*5+j+6,b+i*5+j+5) for i in range(5) for j in range(4)];C+=[np.array(lin(col))*(.72+.30*ring_/3+.20*i/5)*q.uniform(.96,1.04) for i in range(5) for j in range(4)]
    return tris('lettuce',P,F,np.array(C),'leaf',smooth=True,parent=TF)
for j in range(3):
    for k in range(6):lettuce((u0+.28+k*.368+rr2.normal(0,.02),v0+.25+j*.5+rr2.normal(0,.02),zl(YARD)+.06),.165*rr2.uniform(.85,1.12),('8fb35a','8fb35a','9c6a5e','7fa658')[(j*3+(j==1)*2)%4],k+j*9)
for a in E0['门']: # 门槛石
    f=a['面'];t=TF@M.Translation((a['中'],0 if f=='S' else 8.8,0))@(M.Rotation(0 if f=='S' else pi,4,'Z'));box((a['宽']+.02,.34,.16),(0,.13,-.062),axis=0,col=STO[3]*1.04,bev=.014,kind=.2);part('sillst',t)
# 左窗下一排薰衣草，右边围墙脚几丛
def lav(u,v,sd,R=.26):
    q=np.random.default_rng(sd);m=70;c=np.array(W2(*G2(u,v)));z=float(hland(c)[0]);a=q.uniform(0,6.3,m);r1=np.sqrt(q.uniform(0,1,m))*R*.35;P=[];N_=[];T=[]
    for k in range(m):
        d=np.array((math.cos(a[k]),math.sin(a[k])));h=q.uniform(.30,.46);b=np.array((*(c+d*r1[k]),z));e=np.array((*(c+d*(r1[k]+R*q.uniform(.3,.95))),z+h));tube([tuple(b),tuple(b*.5+e*.5+[0,0,.05]),tuple(e)],.0022,lin('7d9a5e'),.3,4)
        for i in range(5):g=e+(0,0,.018*i);P+=[g+q.normal(0,.008,3) for _ in range(4)];N_+=[q.normal(0,1,3)+[0,0,.6] for _ in range(4)];T+=[np.array(lin(('8f82c4','7c6fb4','a498d2')[k%3]))*q.uniform(.92,1.08)]*4
    part('lavst');leaves('lavfl',np.array(P),np.array(N_),.026,np.array(T))
    m=420;d=q.normal(0,1,(m,2));p=c+d*R*.40;hh=q.uniform(.02,.24,m);leaves('lavlf',np.c_[p,z+hh],np.c_[d*.6,np.full(m,.7)]+q.normal(0,.4,(m,3)),.040,np.array(lin('7f9a72'))*(.75+hh[:,None]*1.6))
for k,u in enumerate(np.arange(-5.0,-1.1,.44)):lav(u+rr2.normal(0,.03),-.42+rr2.normal(0,.03),50+k)
GA,GB,GC=[np.array(lin(q)) for q in('44703a','6f9a4c','a3c06c')]
shrub(*W2(*G2(4.2,-2.5)),.52,.74,23,12000,.055,.03);shrub(*W2(*G2(-6.6,-1.5)),.62,.9,29,13000,.058,-.03)
def apple(u,v,sd):
    x,y=W2(*G2(u,v));z=float(hland((x,y))[0]);tube([(x,y,z-.1),(x+.04,y+.02,z+.5),(x-.02,y+.05,z+1.15)],[.085,.065,.055],lin('7d6650'),1.,12);part('tree');shrub(x,y,1.15,1.9,sd,24000,.075,.02,None,1.05)
    q=np.random.default_rng(sd)
    P=SHP[0];c=np.array((x,y,z+2.0));e=P-c;rr_=np.linalg.norm(e*[1,1,1.15],axis=1);az=np.arctan2(e[:,1],e[:,0]);got=[]
    for k in range(300): # 挂在外层的叶子下面
        a=q.uniform(-pi,pi);h=q.uniform(-.55,.55);m=np.nonzero((abs(np.angle(np.exp(1j*(az-a))))<.14)&(abs(e[:,2]-h)<.10))[0]
        if len(m)<12:continue
        p=P[m[np.argsort(rr_[m])[int(len(m)*.90)]]]-[0,0,.035]
        if any(np.linalg.norm(p-g)<.22 for g in got):continue
        got.append(p);lathe(tuple(p),[(.0,-.034),(.020,-.032),(.037,-.012),(.039,.008),(.028,.028),(.008,.026),(0.,.022)],lin(('c4523c','d06a45','c9a04a')[k%3]),.6,14);tube([tuple(p+[0,0,.022]),tuple(p+[.004,0,.055])],.0028,lin('6a5238'),1.,5)
        if len(got)>=24:break
    part('apples')
apple(-5.9,-3.5,61)
# 我们加的：后门边一只木桶和一把浇花壶
tb=T_[11082]@M.Translation((.92,9.14,ZW(YARD)-ZW(64.2)))
item_tub()
part('tub',tb);item_can();part('can',tb@M.Translation((.47,-.02,0))@M.Rotation(-.55,4,'Z'))
wild(150,lambda x,y:YP.buffer(1.5).contains(Point(x,y)))
hills(7)
shot('',ATH)
if os.environ.get('WHO'):
    for s in os.environ['WHO'].split(';'):who(*map(int,s.split(',')))
exec(open('/tmp/w/v_an.py').read())
ANP.update(shc='#b3b2d6',shk=.86,bounce='#d8c2b4',sun={'R1':(150,47),'R2':(150,47),'I1':(150,47),'I2':(100,47),'I3':(60,47),'I4':(150,47),'C2':(150,47),'V':(150,47),'Z':(150,47),'H':(150,47),'K':(150,47),'E':(150,47),'N':(150,47),'S':(200,47),'A':(228,47),'B':(52,47),'C':(268,47),'D':(262,47),'F':(150,47),'G':(120,47)}[VW_],clouds=[(5,[(.05,-.02,.36,.15)],.26,1.),(21,[(.60,-.03,.36,.14)],.10,1)],fog0=40);an_go(OUTF,ANP,SPP,HK,int(os.environ.get('WD','1200')))

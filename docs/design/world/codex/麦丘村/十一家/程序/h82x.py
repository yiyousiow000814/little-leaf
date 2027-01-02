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
LV=int(os.environ.get('LV','0'));DL=[]
src=src.replace("exec(_t)\n","""
_r("if not vis:","if False:")
_r("    ht=h-.32;n=max(4,round(w/.15))","    DK=globals()['H'];globals()['H']=Part();ht=h-.32;n=max(4,round(w/.15))")
_r("    box((w,.07,.06),(x,.13,ht+.03)","    [box(((w-.03)/n-.003,.016,ht-.02),(x-(w-.03)/2+(k_+.5)*(w-.03)/n,.159,ht/2),axis=2,col=lin(('c98a45','d2944e','c08240','c98a45','bb7d3c')[k_%5]),bev=.004,kind=1.1,va=.04) for k_ in range(n)];[box((w-.10,.022,.11),(x,.174,z_),axis=0,col=lin('c08240'),bev=.006,kind=1.1) for z_ in(.30,ht-.28)];DL.append((x,w,globals()['H']));globals()['H']=DK\\n    box((w,.07,.06),(x,.13,ht+.03)")
_r("    dome((x+w/2-.13,.095,1.02)","    0 and dome((x+w/2-.13,.095,1.02)")
exec(_t)
""",1)
exec(src)
OLD=set(o.name for o in sc.objects)
def box(size,at,rot=None,axis=0,col=(1,1,1),bev=.003,kind=1.,seg=2,va=.05,hold=None,tf=None):
    """游戏用：每条边一道斜面，法线磨圆"""
    b=min(bev*1.2,min(size)*.40);S=[q/2 for q in size];A=[]
    if LV or b<.0032 or min(size)<.012:
        Q=[(x,y,z) for x in(-S[0],S[0]) for y in(-S[1],S[1]) for z in(-S[2],S[2])];F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    else:
        Q=[];I={}
        for sx in(-1,1):
            for sy in(-1,1):
                for sz in(-1,1):
                    for k in range(3):
                        I[(sx,sy,sz,k)]=len(Q);q=[sx*(S[0]-b),sy*(S[1]-b),sz*(S[2]-b)];q[k]=(sx,sy,sz)[k]*S[k];Q.append(tuple(q))
        F=[]
        for k in range(3):
            a,c=(k+1)%3,(k+2)%3
            for s_ in(-1,1):
                f=[]
                for u,v in((-1,-1),(1,-1),(1,1),(-1,1)):e=[0,0,0];e[k]=s_;e[a]=u;e[c]=v;f.append(I[(*e,k)])
                F.append(tuple(f) if s_>0 else tuple(f[::-1]))
            for u in(-1,1): # 棱：沿 k 方向
                for v in(-1,1):
                    e0=[0,0,0];e0[a]=u;e0[c]=v;e1=list(e0);e0[k]=-1;e1[k]=1;f=(I[(*e0,a)],I[(*e1,a)],I[(*e1,c)],I[(*e0,c)]);F.append(f if u*v<0 else f[::-1])
        for sx in(-1,1):
            for sy in(-1,1):
                for sz in(-1,1):f=tuple(I[(sx,sy,sz,k)] for k in range(3));F.append(f if sx*sy*sz>0 else f[::-1])
    P=[]
    for q in Q:q=V(q);p=(rot@q if rot else q)+V(at);P.append(tf@p if tf else p)
    U=[]
    for f in F:
        q=[Q[i] for i in f];n=np.cross(np.subtract(q[1],q[0]),np.subtract(q[2],q[0]));m=int(np.argmax(abs(n)));ax=[i for i in range(3) if i!=m];ax=ax if axis not in ax else [axis]+[i for i in ax if i!=axis];of=(hash(tuple(np.round(at,2)))%97)*.13;U.append([(p[ax[0]]+of,p[ax[1]]+of*.37) for p in q])
    H.add(P,F,vary(col,va),[(0,0,0)]*len(P),kind,U)
    if len(F)>6 and bev>=.006: # 手绘感：每块上沿亮一点，下沿深一点
        for i in range(len(Q)):t=Q[i][2]/S[2];g=1.+(.10 if kind<.5 else .05)*t*(1 if t>0 else .8);H.c[-len(Q)+i]=tuple(min(1.,c*g) for c in H.c[-len(Q)+i][:3])+(1.,)
def lowtile(w=.185,t=.014):
    n=4 if LV==0 else 2;P=[];Y=(0,.335,.36) if LV==0 else (.03,.36)
    for k,y in enumerate(Y):
        for i in range(n):
            u=i/(n-1)*2-1;hw=w/2*(.74 if (LV==0 and k==2) else 1);P.append((u*hw,-y,.010*(1-u*u)+t))
    m=len(Y);F=[(k*n+i,(k+1)*n+i,(k+1)*n+i+1,k*n+i+1) for k in range(m-1) for i in range(n-1)]
    if LV==0:b=len(P);P+=[(p[0],p[1],p[2]-t) for p in P[2*n:3*n]];F+=[(2*n+i,b+i,b+i+1,2*n+i+1) for i in range(n-1)]
    return np.array(P),np.array(F)
TP,TF_=lowtile();TILE=(TP,TF_);globals()['TF']=TF_
_tb=tube
def tube(path,rad,col,kind=0.,n=10,tf=None,flat=1.,cap=True):_tb(path,rad,col,kind,3 if (rad if not isinstance(rad,(list,tuple)) else max(rad))<.0045 else max(4,n//3) if LV else min(n,8),tf,flat,cap and n>5)
_lv=leaves
def leaves(name,at,nrm,size,col,mat='leaf',droop=.3,per=1):
    n=len(at);k={'bush':.20,'bedleaf':.16,'lavfl':.5,'lavlf':.4}.get(name,1.)*(1. if not LV else .28);i=np.random.default_rng(1).random(n)<k;c=np.asarray(col);at=np.asarray(at)[i];nn=np.asarray(nrm)[i];c=c[i] if len(c)==n else np.tile(c,(len(at),1));m=len(at)
    nn=nn/(np.linalg.norm(nn,axis=1,keepdims=True)+1e-9);a=rng.normal(0,1,(m,3))+[0,0,droop];d=a-(a*nn).sum(1,keepdims=True)*nn*.8;d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;s_=np.cross(d,nn);s_/=np.linalg.norm(s_,axis=1,keepdims=True)+1e-9;u=np.cross(s_,d);sz=np.asarray(size)*k**-.42*rng.uniform(.75,1.2,m)
    T=np.array([(0,0,0),(.33,.50,.10),(0,1.,-.16),(-.33,.50,.10)]);P=at[:,None]+(T[None,:,0,None]*s_[:,None]+T[None,:,1,None]*d[:,None]+T[None,:,2,None]*u[:,None])*sz[:,None,None];F=(np.array([(0,1,2),(0,2,3)])[None]+np.arange(m)[:,None,None]*4).reshape(-1,3)
    o=tris(name,P.reshape(-1,3),F,np.repeat(c,2,0),mat);o.data.polygons.foreach_set('use_smooth',np.ones(len(F),bool));o.data.normals_split_custom_set_from_vertices(np.repeat(nn,4,0).tolist());return o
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
        zb=ZW(63.1);box((e-s,TH-.07,ZW(z)-zb-.01),((s+e)/2,0,(ZW(z)+zb)/2),axis=0,col=STO[0]*.40,bev=.002,kind=.2,tf=t)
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
    for s,e,z in secs:box((e-s-.004,TH+.05,.09),((s+e)/2,0,ZW(z)+.047),axis=0,col=STO[0]*.38,bev=.002,kind=.2,tf=t)
    for s,e,z in secs: # 压顶：平的石板
        n=max(1,round((e-s)/.66));w=(e-s)/n
        for k in range(n):stone_(w,.11,TH+.11,s+w*(k+.5),0,ZW(z)+.055,t,0.,1.09)
    part('ywall')
def pier(p,z,ang,w=.50,zb=63.1):
    c=W2(*p);t=M.Translation((*c,0))@M.Rotation(ang,4,'Z');z=snap(z);box((w-.05,w-.05,ZW(z)-ZW(zb)+.04),(0,0,(ZW(z)+ZW(zb))/2+.02),axis=2,col=STO[0]*.38,bev=.002,kind=.2,va=0,tf=t);cs=[q for q in CT if zb-.02<=q<=z+.01];cs=cs if len(cs)%2 else [cs[0]-.28]+cs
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
_rp=RP;RP=unary_union([RP,YP.buffer(.25)]);0 and meadow(gz.difference(YP));RP=_rp
GA,GB,GC=[np.array(lin(q)) for q in('668a4a','8aa85e','b6c284')]
yg=YP.difference(unary_union([hsq.buffer(-.1)]));ground('yland',yg,hland,.12,(1,1,1),MT['plain'],-.015)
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
    if 0:grass('grass',q,hland,n,(.018,.050),.0045+r1*.0005,(.30,.95))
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
    P=[];F=[];C=[];yc=np.array(lin('e2b33e'));np_=6
    for c in at:
        a0=r.uniform(0,6.3);n_=np.array([r.normal(0,.30),r.normal(0,.30),1.]) if nr is None else nr+r.normal(0,.2,3);n_/=np.linalg.norm(n_);u=np.cross(n_,[.3,1,.1]);u/=np.linalg.norm(u);w=np.cross(n_,u);k=R*r.uniform(.8,1.15);cc=col*r.uniform(.93,1.06)
        for q in range(np_):
            a=a0+q*2*pi/np_;d=u*math.cos(a)+w*math.sin(a);e=-u*math.sin(a)+w*math.cos(a);b=len(P);P+=[c+d*k*.18-e*k*.08,c+d*k*.18+e*k*.08,c+d*k*.66+e*k*.27+n_*k*.10,c+d*k*.95+e*k*.16+n_*k*.05,c+d*k*.95-e*k*.16+n_*k*.05,c+d*k*.66-e*k*.27+n_*k*.10];F+=[(b,b+1,b+2,b+5),(b+5,b+2,b+3,b+4)];C+=[cc*.92,cc]
        b=len(P);P+=[c+n_*k*.17]+[c+(u*math.cos(t)+w*math.sin(t))*k*.27+n_*k*.05 for t in np.arange(6)*pi/3];F+=[(b,b+1+2*t,b+1+(2*t+1)%6,b+1+(2*t+2)%6) for t in range(3)];C+=[yc]*3
    if P:tris('bloom',P,F,np.array(C),'leaf')
def flowers(cs,cols,n,h,sz,sd):
    r=np.random.default_rng(sd)
    for i,c in enumerate(cs):
        m=int(r.integers(4,max(5,n*(.7 if not LV else .3))));p=np.array(c)+r.normal(0,.13,(m,2));p=p[contains_xy(YF,p[:,0],p[:,1])];m=len(p)
        if not m:continue
        z=hland(p);H_=r.uniform(*h,m);col=np.array(lin(cols[i%len(cols)]))
        for (x,y),z0,q in zip(p,z,H_):tube([(x,y,z0),(x+.01,y,z0+q*.6),(x+.02,y+.01,z0+q)],.003,lin('6f8f4e'),.3,4)
        bloom(np.c_[p+[.02,.01],z+H_],col,sz*.95,r)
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
    u,v,w,d=c['u'],c['v'],c.get('宽',.6),c.get('深',.6);z1=c['顶'];q=np.random.default_rng(4);box((w-.06,d-.06,z1-z0),(u,v,(z0+z1)/2),axis=2,col=STO[0]*.38,bev=.003,kind=.2);n=round((z1-z0)/.235);h=(z1-z0)/n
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
for p,(x,y) in []:
    if p['kind'] in('round','tree','apple') and math.hypot(x,y)<60 and (x>1 or VW_=='B'):h=4.6*p.get('scale',1);zt_=float(hland((x,y))[0]);tube([(x,y,zt_-.2),(x+.03,y,zt_+h*.25),(x-.02,y,zt_+h*.52)],[.13,.10,.08],lin('7d6650'),1.,12);part('tree');shrub(x,y,h*.37,h*.62,int(x*7+y)%97,20000,.11,0.,None,h*.36) if math.hypot(x,y)<22 else tree(x,y,h,h*.36,int(x*7+y)%97,.11,.15 if math.hypot(x,y)<20 else .22,12000)
ns=sorted((math.hypot(*(np.array(W2(*b['位置']['门面正中'])))),k) for k,b in HS.items() if k!=11082)
if VW_=='C2':
    for o in sc.objects:
        if o.type=='MESH' and 'plaster' not in '' and o.name.startswith(('wall','win','door','roof','rf','hip','ridge','mull','lant','sh','pipe','chimn','hd','eave','leafdoor')):o.hide_render=True
for d,k in []:
    x,y=W2(*HS[k]['位置']['门面正中'])
    if d<75 and x>2 and abs(y)<x*1.3+10:T_[k]=house(k,{},k%7,False);print('邻居',k,round(d))
0 and farhouses(list(T_),60)
def own(names):
    for n_,A in L:
        if n_ in names:
            B=A.copy();k=np.repeat((np.abs(B.reshape(-1,3,6)[:,0,[0,2]]).max(1)<110),3);B=B[k]
            if len(B):tris('rail',np.c_[B[:,0],-B[:,2],B[:,1]-G],np.arange(len(B)).reshape(-1,3),(B[:,3:6]**2.2),'plain')
0 and own(('RailFormation','RailSleepers'))
OUT=YP.buffer(.35)
for P in []:
    g=LineString(P).difference(OUT)
    for q in(g.geoms if hasattr(g,'geoms') else [g]):
        if q.length>.4 and max(c[0] for c in q.coords)>1:lowwall(list(q.coords),cols=('c4b591','cbbd9c','b8a985','d0c3a3'),near=22)
for P in []:
    for a,b in zip(P[:-1],P[1:]):
        if math.dist(a,b)>.5 and max(a[0],b[0])>1:hedge([a,b],hland,.62,1.12)
# ---------- 前面：台阶、门、车位、菜地 ----------
TF=T_[11082];HX=TF;Z0=64.20;at=lambda u,v,z=Z0:TF@M.Translation((u,v,z-Z0));zl=lambda z:z-Z0
WC_=lin('cfc2a2')
def steps_(u0,u1,v0,dv,n,z0,rise,name,sg=1):
    for k in range(n):
        m=max(2,round((u1-u0)/.9));L_=(u1-u0)/m
        for j in range(m):box((L_-.008,dv+.10,rise+.06),(u0+L_*(j+.5),v0+sg*(dv*(k+.5)+.03),zl(z0+rise*(k+1))-(rise+.06)/2),axis=0,col=STO[int(rr.integers(6))]*rr.uniform(1.0,1.12),bev=.018,kind=.2,va=.04)
        box((u1-u0-.02,dv+.02,zl(z0+rise*(k+1))-.08-zl(63.0)),((u0+u1)/2,v0+sg*(dv*(k+.5)+.04),(zl(z0+rise*(k+1))-.08+zl(63.0))/2),axis=0,col=STO[0]*.38,bev=.002,kind=.2)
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
    global H
    x_,w_,H=DL[0 if f=='S' else 1];H.v=[(p[0]-x_,p[1],p[2]) for p in H.v]
    t=TF@M.Translation((c,0 if f=='S' else 8.8,0))@(M.Rotation(0 if f=='S' else pi,4,'Z'));br=lin('b08d4a');x=w/2-.13
    box((.045,.008,.19),(x,.111,1.0),axis=2,col=br,bev=.003,kind=.1);tube([(x,.112,1.02),(x,.060,1.02),(x-.02,.050,1.02),(x-.115,.050,1.018)],.0095,br,.1,12);dome((x,.106,.94),.007,(0,-1,0),lin('2a2622'))
    for z in(.30,h-.60):
        box((w*.62,.007,.040),(-w/2+w*.31,.085,z),axis=0,col=IR,bev=.003,kind=.1)
        for q in(.08,.30,.54):dome((-w/2+w*q,.081,z),.011,(0,-1,0),IR)
    if f=='S':
        q_=np.random.default_rng(3)
        for k in range(9):
            a=-.22+k*.05+q_.normal(0,.012);z=q_.uniform(.50,.66);l=q_.uniform(.10,.24);tube([(a,.1135,z),(a+.006,.1135,z-l*.5),(a+.016,.1135,z-l)],.0022,lin('b8946a'),1.1,5)
    part('leafdoor'+f,t)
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
0 and wild(150,lambda x,y:YP.buffer(1.5).contains(Point(x,y)))
0
# ---------- 导出 ----------
XD=os.environ.get('XD','/tmp/w/x');os.makedirs(XD,exist_ok=True)
GRP=[('院墙',('ywall',)),('石板和台阶',('stepst','path','ramp','landing','apron','padst','gatestep','sidestep')),('铁扶手',('rail_',)),('信箱',('mailbox',)),('菜地',('vegedge','soil','lettuce')),('薰衣草',('lavst','lavfl','lavlf')),('苹果树',('tree','apples')),('灌木',('bush','twig','crowncore')),('墙脚的花',('stems','bloom','bedleaf')),('靴子',('boot',)),('扫把',('broom',)),('木桶',('tub',)),('洒水壶',('can',)),('门灯',('lant',)),('插销',('latch',)),('窗里_室内没加载时用',('win_room','win_cur','win_rod','room')),('_不要',('yland','joint','tuft','grass','stones_','land'))]
new=[o for o in sc.objects if o.type=='MESH' and o.name not in OLD and not o.hide_render];bpy.context.view_layer.update()
def kk(o):
    n=o.data.materials[0].name if o.data.materials else 'plain'
    for q in MT:
        if (MT[q].m if hasattr(MT[q],'m') else MT[q]) is o.data.materials[0]:n=q
    return n if n in('plaster','stone','tile','metal','paint','wood','boards','glass','leaf','cloth') else 'plain'
G_={}
def gr(o):
    n=o.name
    if n.startswith('gate_'):t=(HX.inverted()@o.matrix_world).translation;return ('院门_左扇' if t.x<0 else '院门_右扇') if t.x<3 else ('车门_左扇' if t.x<7 else '车门_右扇')
    if n.startswith('leafdoorS'):return '前门_门扇'
    if n.startswith('leafdoorN'):return '后门_门扇'
    if n.startswith(('bush','twig','crowncore','boot')):
        w=np.array([HX.inverted()@o.matrix_world@v.co for v in list(o.data.vertices)[:400:7]]).mean(0)
        if n.startswith('boot'):return '靴子_大' if w[0]<1.12 else '靴子_小'
        k=int(np.argmin([math.dist(w[:2],c[:2]) for c in SHC]));return SHC[k][2]
    for g,ps in GRP:
        if n.startswith(ps):return g
    return '屋顶瓦' if kk(o)=='tile' else '房子'
SHC=[(*UV_(W2(*p))[0],n) for p,n in(((7299.10,8529.80),'灌木_后院大'),((7294.65,8536.95),'灌木_后院圆'),((7303.0,8532.3),'灌木_后院角落'),(G2(4.2,-2.5),'灌木_前院小'),(G2(-6.6,-1.5),'灌木_前院角落'),(G2(-5.9,-3.5),'苹果树'))]
for o in new:G_.setdefault(gr(o),[]).append(o)
print({k:len(v) for k,v in G_.items()})
SZ={'plaster':2.,'stone':1.,'wood':.8,'tile':.6,'paint':.8};MEAN=json.load(open('/tmp/w/xtex/mean.json'))
XM={}
def xmat(k):
    k={'boards':'wood'}.get(k,k)
    if k in XM:return XM[k]
    m=bpy.data.materials.new('mq_'+k);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Roughness'].default_value={'plaster':.92,'stone':.88,'tile':.80,'metal':.50,'paint':.65,'wood':.72,'glass':.05,'cloth':.95,'leaf':.60}.get(k,.88);b.inputs['Metallic'].default_value=.3 if k=='metal' else 0.
    vc=nt.nodes.new('ShaderNodeVertexColor');vc.layer_name='Col'
    if k in SZ:
        t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f'/tmp/w/xtex/mq_{k}_a.png',check_existing=True);mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1.;nt.links.new(t.outputs[0],mx.inputs[6]);nt.links.new(vc.outputs[0],mx.inputs[7]);nt.links.new(mx.outputs[2],b.inputs['Base Color'])
        tn=nt.nodes.new('ShaderNodeTexImage');tn.image=bpy.data.images.load(f'/tmp/w/xtex/mq_{k}_n.png',check_existing=True);tn.image.colorspace_settings.name='Non-Color';nm=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(tn.outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],b.inputs['Normal'])
    else:nt.links.new(vc.outputs[0],b.inputs['Base Color'])
    if k=='glass':[nt.links.remove(l) for l in list(b.inputs['Base Color'].links)];b.inputs['Base Color'].default_value=(*lin('a9c8dc'),1);b.inputs['Alpha'].default_value=.22
    m.use_backface_culling=k not in('leaf','cloth','glass','plain');XM[k]=m;return m
COLS={};INFO={}
def arrays(obs,org):
    """一组物体按料合并：P,N,C,UV"""
    inv=org.inverted();R={}
    for o in obs:
        k={'boards':'wood'}.get(kk(o),kk(o));k='leaf' if o.name.startswith(('stems','lavst')) else 'plain' if o.name.startswith('apples') else k;me=o.data;me.calc_loop_triangles();mw=np.array(inv@o.matrix_world);nl=len(me.loops);lt=np.empty(len(me.loop_triangles)*3,'i4');me.loop_triangles.foreach_get('loops',lt);vi=np.empty(nl,'i4');me.loops.foreach_get('vertex_index',vi);co=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',co);co=co.reshape(-1,3)@mw[:3,:3].T+mw[:3,3]
        nn=np.empty(nl*3,'f4');me.corner_normals.foreach_get('vector',nn);nn=nn.reshape(-1,3)@mw[:3,:3].T;ca=me.color_attributes.get('c');c=np.ones(nl*4,'f4')
        if ca:ca.data.foreach_get('color',c)
        c=c.reshape(-1,4)[:,:3];p=co[vi]
        if me.uv_layers and k!='plaster':u=np.empty(nl*2,'f4');me.uv_layers[0].data.foreach_get('uv',u);u=u.reshape(-1,2)%64
        else:
            fn=np.repeat(np.cross(p[lt[1::3]]-p[lt[0::3]],p[lt[2::3]]-p[lt[0::3]]),3,0);u=np.zeros((nl,2),'f4');m=np.abs(fn).argmax(1);q=p[lt];u[lt]=np.where((m==0)[:,None],q[:,[1,2]],np.where((m==1)[:,None],q[:,[0,2]],q[:,[0,1]]))
        R.setdefault(k,[]).append((p[lt],nn[lt],c[lt],u[lt]/SZ.get(k,1.)))
    return {k:[np.concatenate([a[i] for a in v]) for i in range(4)] for k,v in R.items()}
def node(name,obs,org,far=False):
    A=arrays(obs,org);P=[];N_2=[];C=[];U=[];mi=[];ks=sorted(A)
    for j,k in enumerate(ks):
        p,n,c,u=A[k];P.append(p);N_2.append(n);C.append(np.clip(c/MEAN.get(k,1.),0,1));U.append(u);mi+= [j]*(len(p)//3)
        q=np.round(np.clip(c[::3],0,1)*40).astype(int);COLS.setdefault(k,[]).append(c[::3])
    P=np.concatenate(P);N_2=np.nan_to_num(np.concatenate(N_2));C=np.concatenate(C);U=np.nan_to_num(np.concatenate(U));mi=np.array(mi)
    q=np.round(P*2e4).astype('i8').reshape(-1,3,3);ok=(q[:,0]!=q[:,1]).any(1)&(q[:,1]!=q[:,2]).any(1)&(q[:,0]!=q[:,2]).any(1)&(np.linalg.norm(np.cross(P[1::3]-P[::3],P[2::3]-P[::3]),axis=1)>1e-9);k3=np.repeat(ok,3);P,N_2,C,U,mi=P[k3],N_2[k3],C[k3],U[k3],mi[ok]
    me=bpy.data.meshes.new(name);m=len(P)
    key=np.round(np.c_[P*2e4,N_2*200,C*400,U*4000,np.repeat(mi,3)]).astype('i8');_,i0,iv=np.unique(key,axis=0,return_index=True,return_inverse=True);iv=iv.reshape(-1)
    me.vertices.add(len(i0));me.vertices.foreach_set('co',P[i0].astype('f4').ravel());me.loops.add(m);me.loops.foreach_set('vertex_index',iv.astype('i4'));me.polygons.add(m//3);me.polygons.foreach_set('loop_start',np.arange(m//3,dtype='i4')*3);me.polygons.foreach_set('material_index',mi.astype('i4'));[me.materials.append(xmat(k)) for k in ks]
    uu=me.uv_layers.new(name='UVMap');uu.data.foreach_set('uv',U.astype('f4').ravel());ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER');ca.data.foreach_set('color',np.c_[C,np.ones(m)].astype('f4').ravel());me.color_attributes.active_color_index=0
    me.update(calc_edges=True);me.polygons.foreach_set('use_smooth',np.ones(m//3,bool));me.normals_split_custom_set(N_2.astype('f4'))
    o=bpy.data.objects.new(name,me);XC.objects.link(o);o.matrix_world=HX.inverted()@org;lo,hi=P.min(0),P.max(0);t=(HX.inverted()@org).translation
    INFO[name]={'三角':m//3,'原点_uvz':[round(t.x,3),round(t.y,3),round(t.z,3)],'大小_uvz':[round(float(q),3) for q in hi-lo],'最低最高_相对原点':[round(float(lo[2]),3),round(float(hi[2]),3)],'材质':['mq_'+k for k in ks]};return o
XC=bpy.data.collections.new('x');sc.collection.children.link(XC)
def save(f,obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f,export_format='GLB',use_selection=True,export_yup=True,export_normals=True,export_texcoords=True,export_vertex_color='MATERIAL',export_materials='EXPORT',export_image_format='AUTO',export_animations=False)
HG={'前门_门扇':lambda o:o.matrix_world@M.Translation((-.0,.16,0)),'后门_门扇':lambda o:o.matrix_world@M.Translation((0,.16,0))}
for a in E0['门']:
    k='前门_门扇' if a['面']=='S' else '后门_门扇';HG[k]=(lambda w:(lambda o:o.matrix_world@M.Translation((-w/2,.165,0))))(a['宽'])
OUTN=[]
LOC={'信箱':(1.24,VF-.21,Z0+zl(64.28)),'扫把':(-.66,-.30,YARD),'靴子_大':(.965,-.32,YARD+.035),'靴子_小':(1.275,-.30,YARD+.035),'木桶':(.92,9.14,YARD),'洒水壶':(1.39,9.12,YARD),'门灯':(E0['门灯']['中'],0,Z0+E0['门灯']['高']),'菜地':(-3.1,-3.2,YARD),'薰衣草':(-3.0,-.42,YARD),'苹果树':(-5.9,-3.5,YARD),'铁扶手':(.93,-3.08,YARD)}
for a_,b_,n_ in SHC:LOC.setdefault(n_,(a_,b_,YARD))
for g,obs in G_.items():
    if g[0]=='_':continue
    if g in LOC:HG[g]=(lambda q:(lambda o:at(*q)))(LOC[g])
    org=HG[g](obs[0]) if g in HG else (obs[0].matrix_world.copy() if g.endswith('扇') else HX);OUTN.append(node(g,obs,org))
IN=[o for o in OUTN if o.name.startswith('窗里')]
NM={'房子':'house_body','前门_门扇':'door_M1','后门_门扇':'door_M2','院门_左扇':'gate_G1_left','院门_右扇':'gate_G1_right','车门_左扇':'gate_G2_left','车门_右扇':'gate_G2_right','院墙':'yard_wall','石板和台阶':'paving_steps','铁扶手':'handrail','信箱':'mailbox','菜地':'vegetable_bed','薰衣草':'lavender','墙脚的花':'flowers','苹果树':'apple_tree','灌木_后院大':'shrub_A','灌木_后院圆':'shrub_B','灌木_后院角落':'shrub_C','灌木_前院小':'shrub_D','灌木_前院角落':'shrub_E','靴子_大':'boots_green','靴子_小':'boots_yellow','扫把':'broom','木桶':'wooden_tub','洒水壶':'watering_can','屋顶瓦':'house_roof','门灯':'door_lamp','插销':'gate_latch','窗里_室内没加载时用':'window_rooms'}
PLC={}
for o in OUTN:
    t=o.matrix_world.copy();n=NM[o.name];PLC[n]=[o.name,[round(v,4) for v in (t.translation.x,t.translation.z,-t.translation.y)],round(math.degrees(t.to_euler().z),3)];o.matrix_world=M();save(f'{XD}/{n}.glb',[o]);o.matrix_world=t
json.dump(PLC,open(f'{XD}/放哪里.json','w'),ensure_ascii=False,indent=1)
json.dump(INFO,open(f'{XD}/info{LV}.json','w'),ensure_ascii=False,indent=1);print('总三角',sum(v['三角'] for v in INFO.values()))
for k,v in INFO.items():print(k,v['三角'],v['大小_uvz'],v['材质'])
if LV==0:
    def hx_(c):c=np.clip(c,0,1);c=np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055);return '#%02x%02x%02x'%tuple(int(round(x*255)) for x in c)
    CO={}
    for g,obs in G_.items():
        if g[0]=='_':continue
        for k,(p,n,c,u) in arrays(obs,HX).items():
            ar=np.linalg.norm(np.cross(p[1::3]-p[::3],p[2::3]-p[::3]),axis=1)/2;cc=c[::3];CO.setdefault(g,{})['mq_'+k]={'平均':hx_((cc*ar[:,None]).sum(0)/ar.sum()),'最深':hx_(np.percentile(cc,5,axis=0)),'最浅':hx_(np.percentile(cc,95,axis=0)),'面积_平方米':round(float(ar.sum()),2)}
    json.dump(CO,open(f'{XD}/色号_从模型算出.json','w'),ensure_ascii=False,indent=1)
bpy.ops.wm.save_as_mainfile(filepath=f'{XD}/x{LV}.blend') if os.environ.get('BL') else 0
if LV==0: # ---------- 碰撞、地面、尺寸表 ----------
    CB=[]
    def conv(name,pts):
        from scipy.spatial import ConvexHull
        p=np.array(pts,float);h=ConvexHull(p);F=[]
        for s_,e in zip(h.simplices,h.equations):a,b,c=p[s_];F.append(tuple(s_) if np.cross(b-a,c-a)@e[:3]>0 else tuple(s_[::-1]))
        me=bpy.data.meshes.new(name);me.from_pydata([tuple(q) for q in p],[],[tuple(int(i) for i in f) for f in F]);me.update();o=bpy.data.objects.new(name+'-convcolonly',me);XC.objects.link(o);CB.append(o)
    bx=lambda n,u0,v0,z0,u1,v1,z1:conv(n,[(u,v,z-Z0) for u in(u0,u1) for v in(v0,v1) for z in(z0,z1)])
    b_=HS[11082];hw=b_['宽']/2;De=b_['深'];ev=E0['屋顶']['檐口'];rd=E0['屋顶']['脊高'];k_=0
    dr={a['面']:a for a in E0['门']}
    for f,v0,v1 in(('S',0,.40),('N',De-.40,De)):
        a=dr[f];c,w,h=a['中'],a['宽'],a['高'];bx(f'墙{f}1',-hw,v0,62.9,c-w/2,v1,Z0+ev);bx(f'墙{f}2',c+w/2,v0,62.9,hw,v1,Z0+ev);bx(f'墙{f}3',c-w/2,v0,Z0+h,c+w/2,v1,Z0+ev);bx(f'墙{f}4',c-w/2,v0,62.9,c+w/2,v1,Z0)
    bx('一楼地板',-hw+.05,.05,62.9,hw-.05,De-.05,Z0)
    bx('墙W',-hw,0,62.9,-hw+.40,De,Z0+ev);bx('墙E',hw-.40,0,62.9,hw,De,Z0+ev)
    hp_=E0['屋顶'].get('屋脊两头缩进',0);eo=E0['屋顶'].get('出檐',.35);conv('屋顶',[(s*(hw+E0['屋顶'].get('山墙出檐',.16)),v,ev-eo*(rd-ev)/(De/2)+.05) for s in(-1,1) for v in(-eo,De+eo)]+[(s*max(.05,hw-hp_),De/2,rd) for s in(-1,1)])
    c=E0['烟囱'][0];bx('烟囱',c['u']-c['宽']/2,c['v']-c['深']/2,Z0+ev-.4,c['u']+c['宽']/2,c['v']+c['深']/2,Z0+c['顶'])
    UVG=lambda p:((np.array(p)-Fo)@Fr,(np.array(p)-Fo)@Fi)
    def cw(n,a,b,th,z0,z1):
        a,b=np.array(a),np.array(b);d=(b-a)/np.linalg.norm(b-a);q=np.array((-d[1],d[0]))*th/2;conv(n,[(*p,z-Z0) for p in(a+q,a-q,b+q,b-q) for z in(z0,z1)])
    U_=[UVG(p) for p in PTS];WL=[]
    def W_(n,a,b,th,top):
        t=snap(top)+.11;cw(n,a,b,th,62.9,t);WL.append({'段':n,'从_uv':[round(float(q),2) for q in a],'到_uv':[round(float(q),2) for q in b],'从_世界xz':[round(float(q),3) for q in G2(*a)],'到_世界xz':[round(float(q),3) for q in G2(*b)],'厚':round(th-.0,2),'墙顶海拔_含压顶':round(t,2)})
    lp=lambda a,b,d:tuple(np.array(a)+(np.array(b)-np.array(a))*d/np.linalg.norm(np.array(b)-np.array(a)))
    W_('后墙_矮的一段',U_[0],lp(U_[0],U_[1],5.2),.34,64.78);W_('后墙',lp(U_[0],U_[1],5.2),U_[1],.34,TOP);W_('东墙',U_[1],U_[2],.34,TOP);W_('东北墙',U_[2],U_[3],.34,TOP);W_('北墙',U_[3],lp(U_[3],FC,ln3-4.6),.34,TOP);W_('北墙_矮的一段',lp(U_[3],FC,ln3-4.6),FC,.34,65.0)
    W_('南墙_前',FE,(11.0,1.48),.34,LOW);W_('南墙_后',(11.0,1.48),U_[0],.34,64.78)
    for n,a,b in(('前墙_北',-7.68,-1.08),('前墙_中',1.24,5.13),('前墙_南',8.97,11.02)):W_(n,(a,VF),(b,VF),.34,LOW)
    for n,q in(('台阶边_北',(-1.01,-5.3,-1.01,-2.93)),('台阶边_南',(1.17,-5.3,1.17,-2.93)),('坡道边',(1.3,-1.58,5.2,-1.58)),('车位边_北',(5.22,-5.3,5.22,-1.46)),('车位后_西',(5.35,1.80,5.95,1.80)),('车位后_东',(7.15,1.80,10.85,1.80))):W_(n,q[:2],q[2:],.24,RT_)
    for n,p,w,z in(('石柱_后东',U_[1],.50,TOP),('石柱_东',U_[2],.50,TOP),('石柱_东北',U_[3],.50,TOP),('石柱_北前',FC,.46,65.0),('石柱_院门北',(-1.08,VF),.42,64.66),('石柱_院门南',(1.24,VF),.42,64.66),('石柱_车门北',(5.13,VF),.42,64.66),('石柱_车门南',(8.97,VF),.42,64.66),('石柱_南前',FE,.42,LOW)):bx(n,p[0]-w/2,p[1]-w/2,62.9,p[0]+w/2,p[1]+w/2,snap(z)+.13);WL.append({'石柱':n,'中心_uv':[round(float(q),2) for q in p],'中心_世界xz':[round(float(q),3) for q in G2(*p)],'边长':w,'柱顶海拔_含压顶':round(snap(z)+.13,2)})
    conv('台阶_坡',[(u,v,z-Z0) for u in(-.86,1.02) for v,z in((-4.47,LAND_),(-2.98,YARD+.03),(-4.47,62.9),(-2.98,62.9))]);conv('侧台阶_坡',[(u,v,z-Z0) for u in(5.99,7.11) for v,z in((1.55,63.6),(2.52,YARD+.02),(1.55,62.9),(2.52,62.9))])
    [conv('门前_'+f,[(u,v,z) for u in(c-.72,c+.72) for v,z in((v0,YARD-Z0+.01),(v1,0.),(v0,-.6),(v1,-.6))]) for f,c,v0,v1 in(('S',dr['S']['中'],-.34,-.02),('N',dr['N']['中'],De+.34,De+.02))]
    bx('树干',-5.98,-3.58,YARD-.2,-5.82,-3.42,YARD+1.2)
    yo=[o for o in new if o.name.startswith('yland')]
    for o in yo:o.data.color_attributes['c'].data.foreach_set('color',np.tile(np.r_[lin('7ba14c'),1.],len(o.data.loops)).astype('f4'))
    yo+=[o for o in new if o.name.startswith('joint')];gd=node('院子地面',yo,HX);save(f'{XD}/ground.glb',[gd]);
    # 院子地面的碰撞：25 厘米一格，高低跟看到的地面一样
    st_=.25;us=np.arange(-7.9,11.2,st_);vs=np.arange(-6.5,10.9,st_);UU_,VV_=np.meshgrid(us,vs,indexing='ij');pw=_o0+UU_.reshape(-1,1)*_ux+VV_.reshape(-1,1)*_ax;zz_=hland(pw)-ZW(Z0);ga=((UU_.ravel()>5.2)&(UU_.ravel()<8.95))|((UU_.ravel()>-.95)&(UU_.ravel()<1.1));out_=VV_.ravel()<-5.3;ins=np.where(out_,ga,contains_xy(YP.buffer(.45),pw[:,0],pw[:,1]))
    nu,nv=len(us),len(vs);zz_=np.where(out_&ga,np.where(UU_.ravel()>3,APR(pw),ENTZ(pw))-ZW(Z0)-.02,zz_);P_=[(float(a),float(b),float(c)+.02) for a,b,c in zip(UU_.ravel(),VV_.ravel(),zz_)];F_=[]
    for i in range(nu-1):
        for j in range(nv-1):
            q=(i*nv+j,(i+1)*nv+j,(i+1)*nv+j+1,i*nv+j+1)
            if all(ins[k] for k in q):F_+=[q[:3],(q[0],q[2],q[3])]
    me=bpy.data.meshes.new('yg');me.from_pydata(P_,[],F_);me.update();o=bpy.data.objects.new('院子地面-colonly',me);XC.objects.link(o);CB.append(o);print('地面碰撞',len(F_),'街边高',[round(float(q),3) for q in (_hk0(np.array([H2W(u,-6.6) for u in(-.45,.08,6.5)]))-ZW(Z0))]);save(f'{XD}/collision.glb',CB);INFO.pop('院子地面')
    gr_=np.random.default_rng(77);pp=gr_.uniform(yi.bounds[:2],yi.bounds[2:],(90000,2));pp=pp[contains_xy(yi.buffer(-.03),pp[:,0],pp[:,1])][:26000];zz=hland(pp)-ZW(Z0);uv_=UV_(pp);tn=np.clip(.5+.55*nz(pp,.55,3.)+gr_.normal(0,.16,len(pp)),0,1)
    json.dump([[round(float(a),3),round(float(z),3),round(-float(b),3),round(float(t),2)] for (a,b),z,t in zip(uv_,zz,tn)],open(f'{XD}/grass_points.json','w'));print('草',len(pp))
    inv_=np.linalg.inv(np.c_[_ux,_ax].T);ring=lambda g:[[round(float(q),2) for q in (UV_(p)[0])] for p in g.exterior.simplify(.02).coords]
    gs=[g for g in(yi.geoms if yi.geom_type=='MultiPolygon' else [yi]) if g.area>.15]
    json.dump({'说明':'uv：u 往右（从街上看），v 往屋里，原点在正面墙外皮正中；世界 x=7287.26-0.6247u+0.7808v，z=8528.13+0.7808u+0.6247v。海拔是世界 y','原点_世界':[7287.26,64.20,8528.13],'转角_rotation_y_度':231.34,'围墙和石柱':WL,'石头每层的海拔线':[round(c,3) for c in CT if 62.9<=c<=65.7],'地面':{'院子':YARD,'院门口平地':LAND_,'院门到院子':'5 级，每级 0.14，深 0.30，从 v=-4.45 开始往里','车位':'海拔 = 63.51 + 0.02 × (v + 1.87)','沿墙斜坡':'u 0.95 到 5.25，从 64.05 降到 63.53','车位到后院':'3 级，u 5.99 到 7.11，从 v=1.62 开始往里','隔壁 11083 靠墙的地不高过':NB},'长草的范围_uv':[{'外圈':ring(g),'洞':[[[round(float(q),2) for q in UV_(p)[0]] for p in h.simplify(.02).coords] for h in map(lambda h:Polygon(h).exterior,g.interiors) if Polygon(h).area>.05]} for g in gs]},open(f'{XD}/尺寸和位置.json','w'),ensure_ascii=False,indent=1)
    # 远处用的简单版
    LV=1;H=Part();pc=np.array(lin('ede0c4'));sc2=np.mean([np.array(q) for q in STO],0);rc=np.array(lin('b95f45'));before=set(sc.objects)
    box((2*hw,De,ev),(0,De/2,ev/2),col=pc,bev=0,kind=.3,va=0);box((2*hw+.08,De+.08,.8+1.2),(0,De/2,.8-1.0),col=sc2,bev=0,kind=.2,va=0);cc=E0['烟囱'][0];box((cc['宽'],cc['深'],cc['顶']-ev+.4),(cc['u'],cc['v'],(cc['顶']+ev-.4)/2),col=sc2,bev=0,kind=.2,va=0)
    for a in E0['窗']+E0['门']:
        f=a['面'];w,h=a['宽'],a['高'];z=a.get('底',0)+h/2;dark=np.array(lin('7f93a4')) if a in E0['窗'] else np.array(lin('8a6a48'));S_=f in'SN';o_={'S':-.03,'N':De+.03}.get(f);p=(a['中'],o_,z) if S_ else ((-hw-.03 if f=='W' else hw+.03),a['中'],z);box((w,.05,h) if S_ else (.05,w,h),p,col=dark,bev=0,kind=.6,va=0)
        if a.get('窗板') and S_ and w<1.45:
            for s in(-1,1):box((.48,.05,h+.1),(a['中']+s*(w/2+.27),o_-.02*(1 if f=='S' else -1),z),col=np.array(lin('6f8a96')),bev=0,kind=.6,va=0)
    part('far',HX);eo,go=E0['屋顶'].get('出檐',.35),E0['屋顶'].get('山墙出檐',.16);e_=hw+go;r_=max(.05,hw-hp_);ze_=ev-eo*(rd-ev)/(De/2)+.07;Q=[(-e_,-eo,ze_),(e_,-eo,ze_),(e_,De+eo,ze_),(-e_,De+eo,ze_),(-r_,De/2,rd+.07),(r_,De/2,rd+.07)]
    tris('far_r1',Q,[(0,1,5,4),(2,3,4,5)],rc,'tile',parent=HX);tris('far_r2',Q,[(1,2,5),(3,0,4)],rc*.97,'tile',parent=HX);tris('far_r3',Q[:4],[(3,2,1,0)],rc*.5,'tile',parent=HX)
    b4=set(sc.objects);dz=-.13;q2=[(x*.997,y,z+dz) for x,y,z in Q]
    tris('rs',q2,[(0,1,5),(0,5,4),(2,3,4),(2,4,5),(1,2,5),(3,0,4),(3,2,1),(3,1,0)],rc,'plain',parent=HX);bpy.context.view_layer.update();so=[o for o in sc.objects if o not in b4];sn=node('屋顶影子',so,HX);save(f'{XD}/roof_shadow.glb',[sn]);[bpy.data.objects.remove(o) for o in so];INFO.pop('屋顶影子')
    # 墙的影子：往里缩 6 厘米的实心块，自己照不到自己，墙上就没有条纹
    b4=set(sc.objects);I_=.06;b_=HS[11082];hw=b_['宽']/2;De=b_['深'];zt=E0['屋顶']['檐口']-.05
    ib=lambda u0,v0,z0,u1,v1,z1:box((u1-u0,v1-v0,z1-z0),((u0+u1)/2,(v0+v1)/2,(z0+z1)/2),axis=0,col=(.5,.5,.5),bev=0,kind=.2,va=0)
    for f,v0,v1 in(('S',I_,.34),('N',De-.34,De-I_),('W',-hw+I_,-hw+.34),('E',hw-.34,hw-I_)):
        ops=sorted((a['中']-a['宽']/2-I_*0,a['中']+a['宽']/2,a.get('底',0),a.get('底',0)+a['高']) for a in E0['窗']+E0['门'] if a['面']==f);lo,hi=(-hw+I_,hw-I_) if f in'SN' else(.34,De-.34);x=lo
        q=lambda a,b,z0,z1:(ib(a,v0,z0,b,v1,z1) if f in'SN' else ib(v0,a,z0,v1,b,z1)) if b-a>.02 and z1-z0>.02 else None
        for a,b,z0,z1 in ops:q(x,a,-1.1,zt);q(a,b,-1.1,z0);q(a,b,z1,zt);x=b
        q(x,hi,-1.1,zt)
    c=E0['烟囱'][0];ib(c['u']-c['宽']/2+I_,c['v']-c['深']/2+I_,E0['屋顶']['檐口']-.3,c['u']+c['宽']/2-I_,c['v']+c['深']/2-I_,c['顶']+.06)
    for q in WL:
        if '段' not in q:continue
        a,b=np.array(q['从_uv']),np.array(q['到_uv']);d=b-a;l=np.hypot(*d);zz=q['墙顶海拔_含压顶'];box((l,q['厚']-2*I_,zz-I_*.5-63.0),(0,0,0),col=(.5,.5,.5),bev=0,kind=.2,va=0,tf=M.Translation((*((a+b)/2),(zz-I_*.5+63.0)/2-Z0))@M.Rotation(math.atan2(d[1],d[0]),4,'Z'))
    for q in WL:
        if '段' in q:continue
        w=q['边长']/1. if q['边长']<5 else q['边长']/1000;zz=q['柱顶海拔_含压顶'];u,v=q['中心_uv'];a=q.get('角',0.);w=w-2*I_;ib(u-w/2,v-w/2,63.0-Z0,u+w/2,v+w/2,zz-.13-Z0);ib(u-w/2-.06,v-w/2-.06,zz-.10-Z0,u+w/2+.06,v+w/2+.06,zz-.03-Z0)
    part('ws',HX);bpy.context.view_layer.update();so=[o for o in sc.objects if o not in b4];sn=node('墙影子',so,HX);save(f'{XD}/wall_shadow.glb',[sn]);[bpy.data.objects.remove(o) for o in so];INFO.pop('墙影子')
    for q in WL:
        if '段' in q:
            a,b=np.array(q['从_uv']),np.array(q['到_uv']);d=b-a;l=np.hypot(*d);zt=q['墙顶海拔_含压顶'];box((l,q['厚'],zt-63.0),(0,0,0),rot=None,col=sc2,bev=0,kind=.2,va=0,tf=M.Translation((*((a+b)/2),(zt+63.0)/2-Z0))@M.Rotation(math.atan2(d[1],d[0]),4,'Z'))
    part('far_w',HX);fo=[o for o in sc.objects if o not in before];bpy.context.view_layer.update();fn=node('远看',fo,HX);save(f'{XD}/far.glb',[fn]);print('远看',INFO['远看']['三角']);json.dump(INFO,open(f'{XD}/info0.json','w'),ensure_ascii=False,indent=1)

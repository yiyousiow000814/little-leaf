# 旧城车站细模型：python3 old_st.py -> old_st.npz/json。x 沿轨道（正对站房看是往右），z 往广场为正、往铁轨为负，y=0 是广场、大厅和月台，海拔 88.30。原点见 c_旧城车站.py
import json,math,sys,numpy as np
from lkit import *
import lkit
_ir=lkit.irail
def irail(*a,**k):k['leaf']=False;return _ir(*a,**k)
_f=open('/tmp/t/forst.py').read();exec(_f[_f.index("WARP="):_f.index("def shingles")])
_s=open('/tmp/t/sea_st.py').read()
def cut(a,b):return _s[_s.index(a):_s.index(b,_s.index(a))]
IR=col('#55806f');IR2=col('#46705f');TILE=col('#6f7f8c');lkit.IR,lkit.IR2,lkit.TILE=IR,IR2,TILE;lkit.STONE=col('#dccfb2');lkit.STONE2=col('#c8b998');lkit.WHITE=WHITE=col('#f6eedb')
SG,SG2=col('#d8ccb4'),col('#c4b698');TR=col('#e6d9ba');BR=col('#c1755a');ASH=col('#d5c6a2');PLA=col('#e2d5b6');PLB=PLA;WB_=col('#f1e9d6');COP=col('#86ad9e');GOLD=col('#e0b862')
PG=0.;PM=3.2;DOT=mesh('dots','dots');GL=mesh('fglass','glass');W=mesh('walls');T_=mesh('things');G=mesh('glow','paper');CG=mesh('shedglass','clear');R_=mesh('rail')
V3=lambda o:np.array([o[0],0,o[1]],float)
exec(cut("def plat(","plat('west'"));exec(cut("def gate(","LX=34.6"))
XA,XB=-70.,70.
P1,P2,P3=(-18.6,-12.6),(-30.8,-22.4),(-48.,-39.4)
def deck(tag,z0,z1,edges):plat(tag,XA,XB,z0,z1,edges,11)
deck('p1',*P1,[(P1[0],-1)]);deck('p2',*P2,[(P2[0],-1),(P2[1],1)]);deck('p3',*P3,[(P3[1],1)])
for tag,(a,b) in(('p1',P1),('p2',P2),('p3',P3)):
    for x,o in((XA,-1),(XB,1)):masonry(mesh(tag),(x,a+.1),(x,b-.1),lambda X,z:-.012,lambda X,z:-2.3,(o,0),.36,SG2)
masonry(mesh('p3'),(XA,P3[0]),(XB,P3[0]),lambda X,z:-.012,lambda X,z:-2.3,(0,-1),.36,SG2)
exec(cut("def sign(","for i in(1,5,8)").replace("SIGNS=[]","")) if 0 else None
SIGNS=[];CLOCKS=[]
exec(cut("def sign(","for i in(1,5,8)"));exec(cut("def pend(","for X,z,h in"));exec(cut("def fringe(","CW,CI=5.3"))
# ---- 栏杆：两头、三号站台后面、一号站台后面
for x,s in((XA+.15,-1),(XB-.15,1)):
    irail(R_,[(x,0,P1[1]-.1),(x,0,P1[0]+2.7)]);gate(x,P1[0]+2.6,P1[0]+1.6);irail(R_,[(x,0,P2[0]+2.7),(x,0,P2[1]-2.7)]);gate(x,P2[0]+2.6,P2[0]+1.6);gate(x,P2[1]-2.6,P2[1]-1.6);irail(R_,[(x,0,P3[0]+.16),(x,0,P3[1]-2.7)]);gate(x,P3[1]-2.6,P3[1]-1.6)
irail(R_,[(XA+.15,0,P3[0]+.16),(XB-.15,0,P3[0]+.16)],first=False);irail(R_,[(XA+.15,0,P1[1]-.12),(-36.9,0,P1[1]-.12)],first=False);irail(R_,[(37.,0,P1[1]-.12),(39.8,0,P1[1]-.12)]);irail(R_,[(43.2,0,P1[1]-.12),(XB-.15,0,P1[1]-.12)],last=False)
for x in(39.8,43.2):T_.box((.5,1.35,.5),(x,.67,P1[1]-.05),vary(lkit.STONE,.03),.2,.03);T_.box((.62,.12,.62),(x,1.40,P1[1]-.05),lkit.STONE*1.03,.2,.03)
# ---- 玻璃拱顶大棚：一跨到底
m=mesh('shed');SX=36.5;ZA,ZB=-47.6,-12.9;SP=7.6;RS=8.4;NX=12;XR=np.linspace(-SX,SX,NX+1);NA=30
zo,yo,to=arch(ZA,ZB,RS,NA);zi,yi,ti=arch(ZA+.45,ZB-.45,RS-.75,NA)
No=np.array([(0,math.cos(t),math.sin(t)) for t in to])
O_=lambda x,i,o=0.:np.array([x,SP+yo[i],zo[i]])+No[i]*o
I_=lambda x,i:np.array([x,SP+yi[i]-.0,zi[i]])
for k,x in enumerate(XR):
    end=k in(0,NX);w=.20 if end else .15
    for i in range(NA):
        m.beam(O_(x,i),O_(x,i+1),w,.13,IR,0.,.012);m.beam(I_(x,i),I_(x,i+1),w,.12,IR,0.,.012)
        a,b=(O_(x,i),I_(x,i+1)) if i%2 else (I_(x,i),O_(x,i+1));m.beam(a,b,.06,.05,IR,0.,.005)
        if i:m.beam(O_(x,i),I_(x,i),.06,.05,IR,0.,.005,up=(1,0,0))
    for z,s in((ZA+.2,1),(ZB-.2,-1)):
        if s<0 and abs(x)<1:pass
        column(m,(x,0,z),SP-.05,.165,lkit.STONE);m.box((.62,.55,.62),(x,.26,z),vary(lkit.STONE,.03),.2,.04);curl(m,x,z,SP+1.1,s,3.0,3.0,.10)
        for e in(-1,1):
            if not((k==0 and e<0) or (k==NX and e>0)):curlx(m,x,z,SP-.75,e,1.7,1.5,.08)
for a,b in zip(XR,XR[1:]):
    for z in(ZA+.2,ZB-.2):
        for h in(SP-.70,SP-.02):m.beam((a,h,z),(b,h,z),.14,.13,IR,0.,.01)
        q=np.linspace(a,b,9)
        for i,(u,v) in enumerate(zip(q,q[1:])):m.beam((u,SP-(.66 if i%2 else .06),z),(v,SP-(.06 if i%2 else .66),z),.05,.05,IR,0.,.005)
    for i in range(0,NA+1,2):
        if i in(NA//2-1,NA//2,NA//2+1):continue
        m.beam(O_(a,i,.06),O_(b,i,.06),.07,.11,IR,0.,.006,up=tuple(No[i]))
    for x in np.linspace(a,b,9)[1:-1]:
        for i in range(0,NA):m.beam(O_(x,i,.12),O_(x,i+1,.12),.032,.05,WHITE*.93,0.,.0)
    for i in range(NA):
        if NA//2-2<=i<NA//2+2:continue
        CG.quad([O_(a,i,.13),O_(b,i,.13),O_(b,i+1,.13),O_(a,i+1,.13)],LGLASS,0.,[No[i],No[i],No[i+1],No[i+1]])
# 最高处透气的小屋脊
i0,i1=NA//2-2,NA//2+2;zc=(ZA+ZB)/2;yb=SP+yo[i0];yt=SP+RS+1.55;h2=.95
for a,b in zip(XR,XR[1:]):
    for s,i in((-1,i0),(1,i1)):
        for h in(.10,h2):m.beam((a,yb+h,zo[i]),(b,yb+h,zo[i]),.09,.10,IR,0.,.006)
        for x in np.linspace(a,b,6)[:-1]:
            m.beam((x,yb+.1,zo[i]),(x,yb+h2,zo[i]),.05,.05,WHITE*.93,0.,.0,up=(1,0,0));m.beam((x,yb+h2,zo[i]+s*.25),(x,yt,zc),.035,.05,WHITE*.93,0.,.0)
        for q in range(3):h=yb+.25+q*.2;m.beam((a,h,zo[i]),(b,h,zo[i]),.05,.03,IR*1.05,0.,0.)
        CG.quad([(a,yb+h2+.03,zo[i]+s*.3),(b,yb+h2+.03,zo[i]+s*.3),(b,yt+.03,zc),(a,yt+.03,zc)],LGLASS,0.,unit((0,abs(zo[i]-zc),s*(yt-yb-h2))))
    m.beam((a,yt+.05,zc),(b,yt+.05,zc),.16,.10,IR,0.,.01)
# 两头的玻璃山墙：火车从下面开出去
YH=6.3
for x,s in((-SX,-1),(SX,1)):
    m.beam((x,YH,ZA+.2),(x,YH,ZB-.2),.22,.26,IR,0.,.015);m.beam((x,SP+.9,ZA+.9),(x,SP+.9,ZB-.9),.12,.12,IR,0.,.01);m.beam((x,SP+4.,ZA+3.3),(x,SP+4.,ZB-3.3),.12,.12,IR,0.,.01)
    for z in np.linspace(ZA+.2,ZB-.2,25)[1:-1]:t=float(np.interp(z,zi,SP+yi));m.beam((x,YH,z),(x,t,z),.10 if abs((z-ZA-.2)/((ZB-ZA-.4)/24)%4)<.01 else .05,.08,IR,0.,.005,up=(1,0,0))
    for i in range(NA):CG.quad([(x,YH,zi[i]),(x,YH,zi[i+1]),(x,SP+yi[i+1],zi[i+1]),(x,SP+yi[i],zi[i])],LGLASS,0.,(s,0,0))
    n=round((ZB-ZA)/.19)
    for i in range(n):z=ZA+.3+(ZB-ZA-.6)*(i+.5)/n;fringe(m,(x+s*.0,YH-.12,z),(0,0,1),(s,0,0),.17,.42 if i%2 else .30)
# 后面那边：上半截挡风的玻璃
for a,b in zip(XR,XR[1:]):
    z=ZA+.2
    for h in(3.1,5.0):m.beam((a,h,z),(b,h,z),.08,.09,IR,0.,.006)
    for x in np.linspace(a,b,6)[1:-1]:m.beam((x,3.1,z),(x,SP-.7,z),.045,.05,IR,0.,.004,up=(1,0,0))
    CG.quad([(a,3.1,z),(b,3.1,z),(b,SP-.7,z),(a,SP-.7,z)],LGLASS,0.,(0,0,1))
m.box((2*SX,.10,1.55),(0,SP+.05,-12.05),WHITE*.9,0.,.01)
# ---- 棚下面
mid=lambda X:[(a+b)/2 for a,b in zip(X,X[1:])]
MX=mid(XR)
for i in(1,3,8,10):bench(T_,(MX[i],-14.55),0.,face=-1)
for i in(1,3,5,6,8,10):bench(T_,(MX[i],-26.6),0.)
for i in(1,3,5,6,8,10):bench(T_,(MX[i],-45.6),0.,face=1)
for z,L in((-14.55,(-58.,-47.,60.)),(-45.6,(-58.,-47.,60.))):
    for x in L:bench(T_,(x,z),0.,face=-1 if z>-20 else 1)
for x in(-58.,-47.,61.):bench(T_,(x,-26.6),0.)
def stand(x,z):          # 立着的站名牌
    sign(x,z,2.35)
    for s in(-1,1):T_.tube([(x+s*1.16,0,z),(x+s*1.16,2.74,z)],.038,IR,0.,10);T_.lathe([(0,0),(.09,0),(.09,.05),(.05,.10),(.04,.2)],(x+s*1.16,0,z),IR2,0.,14);T_.lathe([(.045,0),(.06,.03),(0,.09)],(x+s*1.16,2.74,z),IR,0.,10)
_t=T_.tube
for x,z in((XR[3],-15.3),(XR[10],-15.3),(MX[2],-26.6),(MX[9],-26.6),(XR[3],-44.6),(XR[10],-44.6),(-52.5,-26.6),(56.5,-26.6)):
    n0=len(T_.v);stand(x,z)
def clockpost(x,z,r=.62,h=4.0):
    m=T_;m.box((.7,.4,.7),(x,.2,z),lkit.STONE,.2,.04);m.lathe([(.20,.4),(.22,.5),(.13,.62),(.12,1.2),(.15,1.26),(.085,1.36),(.075,h-r-.35),(.13,h-r-.28),(.09,h-r-.2),(.09,h-r+.02)],(x,0,z),IR,0.,18)
    for s in(-1,1):clockface((x+s*.17,h,z),(s,0,0),r,.10)
    Q=np.linspace(0,2*PI,33)
    for a,b in zip(Q,Q[1:]):
        p=lambda t,e:np.array([x+e*.17,h+(r+.06)*math.cos(t),z+(r+.06)*math.sin(t)]);m.quad([p(a,-1),p(b,-1),p(b,1),p(a,1)],IR,0.,unit((0,math.cos((a+b)/2),math.sin((a+b)/2))))
    m.lathe([(0,.0),(.10,.02),(.05,.10),(.07,.2),(0,.42)],(x,h+r+.08,z),IR,0.,12)
clockpost(0.,-26.6)
for x in(-24.3,-12.2,12.2,24.3):planter(T_,x,0,-13.75,1.5)
for x in XR[1:-1:2]:planter(T_,x+.95,0,-46.9,1.35)
for x in(-15.2,-9.1,9.1,15.2):planter(T_,x,0.,-26.6,1.5) if abs(x)>12 else None
# ---- 天桥：棚的东头，三个月台都有楼梯和电梯
BY=5.45;BX0,BX1=46.,49.4;BZ0,BZ1=-46.6,-12.7;m=mesh('bridge')
m.box((BX1-BX0,.12,BZ1-BZ0),((BX0+BX1)/2,BY-.06,(BZ0+BZ1)/2),col('#cfa97c'),1.3+.15,0.)
SZ=[(-14.95,2.6),(-26.6,3.0),(-43.9,2.8)];LZ=[-14.9,-26.6,-43.9]
for x in(BX0,BX1):
    for h in(-.16,):m.beam((x,BY+h,BZ0),(x,BY+h,BZ1),.14,.34,IR,0.,.012)
    gaps=[(z-w/2,z+w/2) for z,w in SZ] if x==BX0 else [(z-.75,z+.75) for z in LZ]
    z=BZ0
    for a,b in gaps+[(BZ1,BZ1)]:
        if a-z>.3:
            n=max(1,round((a-z)/1.3));q=np.linspace(z,a,n+1)
            for u,v in zip(q,q[1:]):m.beam((x,BY+.1,u),(x,BY+1.08,v),.045,.04,IR,0.,.004);m.beam((x,BY+1.08,u),(x,BY+.1,v),.045,.04,IR,0.,.004)
            for u in q:m.beam((x,BY,u),(x,BY+1.12,u),.07,.07,IR,0.,.006,up=(1,0,0))
            m.beam((x,BY+1.17,z),(x,BY+1.17,a),.085,.05,RAIL,1.05,.014);m.beam((x,BY+.1,z),(x,BY+.1,a),.05,.05,IR,0.,.006)
        z=b
    PZ=np.linspace(BZ0,BZ1,11)
    for u in PZ:m.beam((x,BY,u),(x,BY+2.6,u),.10,.10,IR,0.,.01,up=(1,0,0)) if not any(a+.05<u<b-.05 for a,b in gaps) else None
    m.beam((x,BY+2.6,BZ0-.3),(x,BY+2.6,BZ1+.3),.12,.16,IR,0.,.01)
    for z in(-13.1,-17.1,-23.6,-29.6,-40.6,-46.2):
        column(m,(x,0,z),BY-.33,.13,lkit.STONE)
        for s in(-1,1):curl(m,x,z,BY-.33,s,1.3,1.1,.07)
gvault(m,CG,BZ0-.3,BZ1+.3,BX0-.15,BX1+.15,lambda z:BY+2.68,.85,along='z',step=1.7)
for z in(BZ0,BZ1):irail(m,[(BX0,BY,z),(BX1,BY,z)],1.12,foot=False)
for z,s in((BZ0-.3,-1),(BZ1+.3,1)):fan(m,CG,z,BX0-.15,BX1+.15,BY+2.68,0.,.85,'z') if 0 else None
FOOT=0
def stairs(zc,w):
    global FOOT
    m=mesh('bridge');n=16;run=.30;rise=BY/(2*n);x=BX0;h=BY;pts=[(x,h)]
    for f in range(2):
        for i in range(n):
            h-=rise;m.box((run+.03,.07,w-.12),(x-run/2,h-.035,zc),vary(lkit.STONE,.03),.2,.008,None,2);m.box((.05,.006,w-.16),(x-run+.03,h+.001,zc),YELLOW*.97,0.,0.);m.box((.02,rise-.05,w-.16),(x-.005,h+rise/2-.01,zc),lkit.STONE*.9,.2,.0);x-=run
        pts.append((x,h))
        if f==0:
            m.box((1.4,.12,w),(x-.7,h-.06,zc),lkit.STONE,.2,.01);x-=1.4;pts.append((x,h))
            for z in(zc-w/2+.05,zc+w/2-.05):column(m,(x+.7,0,z),h-.2,.09,lkit.STONE)
    FOOT=x
    for z in(zc-w/2+.05,zc+w/2-.05):
        for (a,p),(b,q) in zip(pts,pts[1:]):m.beam((a,p-.15,z),(b,q-.15,z),.10,.36,IR,0.,.01);irail(m,[(b+.03,q+.03,z),(a-.03,p+.03,z)],1.0,1.6,foot=False)
        for (a,p),(b,q) in zip(pts,pts[1:]):m.beam((a,p+2.5,z),(b,q+2.5,z),.09,.12,IR,0.,.008)
        for (a,p) in pts[1:]:m.beam((a,p,z),(a,p+2.5,z),.08,.08,IR,0.,.008,up=(1,0,0))
    X_=[p[0] for p in pts][::-1];Y_=[p[1] for p in pts][::-1];ev=lambda xx:float(np.interp(xx,X_,Y_))+2.56
    for a,b in zip(X_,X_[1:]):gvault(m,CG,a,b,zc-w/2-.05,zc+w/2+.05,ev,.55,step=1.6,nz=4)
for z,w in SZ:stairs(z,w)
for i,z in enumerate(LZ):
    x=BX1+1.12;d=(0,-1) if i==0 else (0,1);lift('l%d'%i,x,z,0.,BY,BY+2.9,1.05,d,(-1,0))
# ---- 轨道
exec(_f[_f.index("def track("):_f.index("track(0.,")])
TZ=(-20.5,-32.9,-37.5,-49.9)
for i,z in enumerate(TZ):track(z,-1.10,-190,210,1 if i<3 else 3)
Bc=col('#cdc3b6')
for za,zb in((P2[1]-.05,P1[0]+.05),(P3[1]-.05,P2[0]+.05)):
    for a in range(-78,78,6):mesh('track').quad([(a,-1.345,za),(a+6,-1.345,za),(a+6,-1.345,zb),(a,-1.345,zb)],Bc*.88,.2,UP)
    n=int(2200*(zb-za));x_,z_=rng.uniform(-70,70,n),rng.uniform(za+.1,zb-.1,n);r_=rng.uniform(.025,.055,n);ok=np.min([np.abs(z_-t) for t in TZ],0)>1.85;x_,z_,r_=x_[ok],z_[ok],r_[ok];n=len(x_);a_=rng.uniform(0,6.3,n)
    T4=[np.stack([x_+r_*np.cos(a_+t),np.full(n,-1.35),z_+r_*np.sin(a_+t)],1) for t in(0,1.6,3.1,4.7)];p_=np.stack([x_,-1.345+r_*.75,z_],1);C_=np.clip(Bc*rng.uniform(.80,1.10,n)[:,None],0,1)
    for j in range(4):q=np.stack([p_,T4[(j+1)%4],T4[j]],1);N_=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);N_=unit(N_*np.where(N_[:,1:2]>0,1,-1));mesh('stones').tri(q.reshape(-1,3),np.repeat(N_,3,0),np.repeat(C_,3,0),np.zeros((3*n,2)),0.)
# ---- 站房
exec(cut("def bandh(","# ---- 站房"));exec(cut("def hip(","RY=hip"));exec(cut("def curved(","TT=4.6"))
BK,AK=.25,.26
def bpanel(m,a,b,out,h0,h1,c,kind,holes=()):          # 砖墙：砖缝整面墙对齐
    a,b=np.array(a,float),np.array(b,float);L=np.linalg.norm(b-a);d=(b-a)/L;o=np.array(out,float);P=lambda s,h,q=0.:np.array((a[0]+d[0]*s+o[0]*q,h,a[1]+d[1]*s+o[1]*q))
    ss=sorted({0,L,*[v for q in holes for v in q[:2]]});hh=sorted({h0,h1,*[min(max(v,h0),h1) for q in holes for v in q[2:]]})
    for s0,s1 in zip(ss,ss[1:]):
        for u,v in zip(hh,hh[1:]):
            if v-u<1e-6 or s1-s0<1e-6 or any(q[0]<=s0+1e-6 and s1<=q[1]+1e-6 and q[2]<=u+1e-6 and v<=q[3]+1e-6 for q in holes):continue
            m.quad([P(s0,u),P(s1,u),P(s1,v),P(s0,v)],c,kind,(o[0],0,o[1]),uv=np.array([(s0,u),(s1,u),(s1,v),(s0,v)]))
    return P,np.array((d[0],0,d[1]))
H1,H2,EV=3.45,6.45,9.2          # 一楼石头，二楼三楼红砖
ROW=[(1.0,1.55),(H1+.95,1.6),(H2+.80,1.5)]
def lintel(P,u,w,h):          # 窗上一排斜斜的砖和一块石头
    n3=unit(P(u,h,1.)-P(u,h,0.))
    for j in range(7):
        a=(j-3)*.17;k=TR if j==3 else vary(BR*.93,.04);W.beam(P(u+a*(w/1.0),h+.03,.0),P(u+a*(w/1.0)*1.16,h+(.36 if j==3 else .27),.0),.15*(w/1.0),.06 if j!=3 else .10,k,.2,.006,up=n3)
def wing(a,b,out,us,ground=True,doors=(),shops=(),w=1.05,hb=0.):
    L=math.dist(a,b);sk=[(q[0]-q[1]/2-.2,q[0]+q[1]/2+.2) for q in doors]+[(q[0]-.2,q[1]+.2) for q in shops];gu=[u for u in us if ground and not any(p<u<q for p,q in sk)]
    H=[(u-w/2,u+w/2,ROW[0][0],ROW[0][0]+ROW[0][1]) for u in gu]+[(u-d/2,u+d/2,0.,t) for u,d,t in doors]+list(shops)
    P,d=bpanel(W,a,b,out,hb,H1,ASH,AK,H);U=[(u-w/2,u+w/2,h,h+t) for u in us for h,t in ROW[1:]];bpanel(W,a,b,out,H1,EV,BR,BK,U)
    for q in [h for h in H[:len(gu)]]:win(W,GL,P,d,out,q,False)
    for i,q in enumerate(U):win(W,GL,P,d,out,q,False,i%4==0 and out==(0,1));lintel(P,(q[0]+q[1])/2,w,q[3]+.13)
    for u,dw,t in doors:arched(P,L,out,u,dw,t,0.,ASH,True)
    for q in shops:shopwin(P,d,out,q)
    ex=sorted(sk[:len(doors)]);z=0.
    for p,q in ex+[(L,L)]:
        if p-z>.3:bandh(lambda s,h,o,_z=z:P(_z+s,h,o),p-z,.28,.56,.10,TR*.94)
        z=q
    bandh(P,L,H1,.24,.10);bandh(P,L,H2-.02,.13,.06);bandh(P,L,EV-.16,.32,.14);bandh(P,L,EV-.40,.09,.07);return P,d,L
sh=lambda x0:(lambda *q:[x-x0 for x in q])
f1=sh(-23.5);f2=sh(6.5);U1=f1(-21.6,-18.8,-16.0,-13.2,-10.4,-8.1);U2=f2(8.1,10.4,13.2,16.0,18.8,21.6)
Pw1,_,_=wing((-23.5,0.),(-6.5,0.),(0,1),U1);Pw2,_,_=wing((6.5,0.),(23.5,0.),(0,1),U2,shops=[(f2(14.9)[0],f2(19.9)[0],.55,2.95)])
Ue=[1.7,4.55,8.45,11.3]
Pe1,_,_=wing((-36.5,3.5),(-23.5,3.5),(0,1),Ue,doors=[(6.5,1.7,2.75)]);Pe2,_,_=wing((23.5,3.5),(36.5,3.5),(0,1),Ue,doors=[(6.5,1.7,2.75)])
wing((-36.5,-12.5),(-36.5,3.5),(-1,0),[2.2,5.1,8.,10.9,13.8]);wing((36.5,-12.5),(36.5,3.5),(1,0),[2.2,5.1,8.,10.9,13.8])
wing((-23.5,0.),(-23.5,3.5),(1,0),[1.75]);wing((23.5,0.),(23.5,3.5),(-1,0),[1.75])
for a,b in((-36.5,-23.5),(23.5,36.5)):wing((a,-12.5),(b,-12.5),(0,-1),Ue,doors=[(6.5,1.7,2.75)])
wing((-23.5,-11.),(-6.5,-11.),(0,-1),U1,doors=[(f1(-14.6)[0],1.9,2.9)]);wing((6.5,-11.),(23.5,-11.),(0,-1),U2,doors=[(f2(14.6)[0],1.9,2.9)])
for x,z,ox,oz in((-36.5,3.5,-1,1),(-23.5,3.5,1,1),(23.5,3.5,-1,1),(36.5,3.5,1,1),(-36.5,-12.5,-1,-1),(36.5,-12.5,1,-1),(-23.5,-12.5,1,-1),(23.5,-12.5,-1,-1)):quoin(x,z,ox,oz,H1+.15,EV-.45)
for a in(-23.5,23.5):bpanel(W,(a,-12.5),(a,-11.),(1 if a<0 else -1,0),0.,EV,ASH,AK)
hip('w1',-24.2,-6.,-11.,0.,EV+.03,.62,.5);hip('w2',6.,24.2,-11.,0.,EV+.03,.62,.5);hip('e1',-36.5,-23.5,-12.5,3.5,EV+.03,.66,.5) if 0 else None
def hipz(tag,x0,x1,z0,z1,ev,pitch,over):          # 屋脊顺着 z 的四面坡：转 90 度借用 hip
    global W
    keep={k:len(q.v) for k,q in M.items()};hip(tag,z0-0.,z1+0.,-x1,-x0,ev,pitch,over)
    for k,q in M.items():
        for i in range(keep.get(k,0),len(q.v)):
            v=np.asarray(q.v[i]);n=np.asarray(q.n[i]);q.v[i]=np.stack([-v[:,2],v[:,1],v[:,0]],1);q.n[i]=np.stack([-n[:,2],n[:,1],n[:,0]],1)
hipz('e1',-36.5,-23.5,-12.5,3.5,EV+.03,.66,.5);hipz('e2',23.5,36.5,-12.5,3.5,EV+.03,.66,.5)
def dormer(x,z,s=1,ax='z'):          # 屋顶上的小圆窗
    m=W;y=EV+.03+(6.-(abs(z+5.5)))*.62;w=.75
    m.box((2*w,1.5,1.9),(x,y+.35,z-s*.75),PLA,.2,.02);c=np.array([x,y+.55,z+s*.21]);A=np.linspace(0,2*PI,25)
    for a,b in zip(A,A[1:]):p=lambda t,r:c+[r*math.cos(t),r*math.sin(t),0];GL.tri([c,p(a,.40),p(b,.40)],(0,0,s),col('#9fb8c4'),np.zeros((3,2)),0.);m.tube([p(a,.44)+[0,0,s*.03],p(b,.44)+[0,0,s*.03]],.065,TR,.2,8,False)
    for u,v in(((-.4,0),(.4,0)),((0,-.4),(0,.4))):m.beam(c+[*u,s*.02],c+[*v,s*.02],.04,.04,WHITE,0.,.004,up=(0,0,1))
    A=np.linspace(0,PI,11)
    for a,b in zip(A,A[1:]):
        q=lambda t,zz:np.array([x+(w+.10)*math.cos(t),y+1.05+(w-.05)*math.sin(t),zz]);m.quad([q(a,z+s*.36),q(b,z+s*.36),q(b,z-s*2.4),q(a,z-s*2.4)],TILE*1.05,.35,unit((math.cos((a+b)/2),math.sin((a+b)/2),0)));m.tri([np.array([x,y+1.05,z+s*.30]),q(a,z+s*.30),q(b,z+s*.30)],(0,0,s),PLA,np.zeros((3,2)),.2)
        m.beam(q(a,z+s*.36),q(b,z+s*.36),.12,.10,TR,.2,.008)
for x in(-19.,-14.6,-10.2,10.2,14.6,19.):dormer(x,-1.5)
for x,z in((-17.,-7.6),(-12.,-7.6),(12.,-7.6),(17.,-7.6),(-30.,-9.),(30.,-9.),(-33.2,-2.),(33.2,-2.)):
    y=EV+1.6;W.box((1.05,3.9,.75),(x,y+1.3,z),BR*.97,.2,.02);W.box((1.25,.16,.95),(x,y+3.2,z),TR,.2,.02);[W.lathe([(0,0),(.15,0),(.12,.45),(.15,.5),(0,.5)],(x+e*.28,y+3.28,z),col('#b8785c'),.2,12) for e in(-1,1)]
# 中间：石头大厅，三扇高拱窗，大钟，铜绿圆顶
CX,CZ0,CZ1,CT=6.5,-11.5,3.5,11.4
ff=lambda x:x+CX
AR=[(ff(0.),2.7,3.9,0.,True),(ff(-4.),1.9,3.2,0.,True),(ff(4.),1.9,3.2,0.,True)]+[(ff(u),w,t,h,False) for u,w,t,h in((-4.,1.7,3.3,5.35),(0.,2.3,3.7,5.35),(4.,1.7,3.3,5.35))]
def stonewall(a,b,o,arcs,h0=0.,h1=CT):
    L=math.dist(a,b);P,d=bpanel(W,a,b,o,h0,h1,ASH,AK,[(u-w/2,u+w/2,h,h+t) for u,w,t,h,_ in arcs])
    for u,w,t,h,dr in arcs:arched(P,L,o,u,w,t,h,ASH,dr,.34,.28)
    return P,d,L
Pc,_,_=stonewall((-CX,CZ1),(CX,CZ1),(0,1),AR);stonewall((-CX,CZ0),(CX,CZ0),(0,-1),AR);
stonewall((-CX,0.),(-CX,CZ1),(-1,0),[]);stonewall((CX,0.),(CX,CZ1),(1,0),[]);stonewall((-CX,CZ0),(-CX,0.),(-1,0),[],EV-.5);stonewall((CX,CZ0),(CX,0.),(1,0),[],EV-.5)
Sd=[(Pc,13.),(lambda s,h,q=0.:np.array([-CX+s,h,CZ0-q]),13.),(lambda s,h,q=0.:np.array([-CX-q,h,CZ0+s]),15.),(lambda s,h,q=0.:np.array([CX+q,h,CZ0+s]),15.)]
for i,(P,L) in enumerate(Sd):
    bandh(P,L,CT-.20,.40,.20);bandh(P,L,CT-.52,.12,.10)
    if i<2:bandh(P,L,4.75,.26,.12)
    q=P
    for s in range(int(L/.55)):W.box((.20,.22,.20),q((s+.5)*L/int(L/.55),CT-.52+.02,.10) if 0 else q((s+.5)*L/int(L/.55),CT-.44,.12),TR*.97,.2,.01)
for a,b in(((-CX,CZ1-.2),(CX,CZ1-.2)),((-CX,CZ0+.2),(CX,CZ0+.2)),((-CX+.2,CZ0),(-CX+.2,CZ1)),((CX-.2,CZ0),(CX-.2,CZ1))):W.beam((a[0],CT+.42,a[1]),(b[0],CT+.42,b[1]),.40,.84,ASH*1.02,.2,.02);W.beam((a[0],CT+.90,a[1]),(b[0],CT+.90,b[1]),.54,.14,TR,.2,.02)
for x in(-CX+.2,CX-.2):
    for z in(CZ1-.2,CZ0+.2):W.box((.8,1.25,.8),(x,CT+.62,z),TR,.2,.03);W.lathe([(0,0),(.30,0),(.12,.12),(.30,.42),(.26,.62),(.08,.74),(.05,.9),(0,.92)],(x,CT+1.25,z),TR,.2,18)
W.quad([(-CX,CT+.05,CZ0),(CX,CT+.05,CZ0),(CX,CT+.05,CZ1),(-CX,CT+.05,CZ1)],TILE*.9,.35,UP)
for x,z,ox,oz in((-CX,CZ1,-1,1),(CX,CZ1,1,1)):quoin(x,z,ox,oz,.56,CT-.6)
for P,z in((Pc,0),):
    x=0.
    for a,b in((0.,1.5),(3.5,5.0),(8.0,9.5),(11.5,13.)):bandh(lambda s,h,o,_a=a:P(_a+s,h,o),b-a,.28,.56,.10,TR*.94)
# 大钟：石头的弧顶抬起来托着它
for s,z in((1,CZ1),(-1,CZ0)):
    c=np.array([0.,CT+1.05,z+s*.02]);A=np.linspace(0,PI,17);r=1.75
    for a,b in zip(A,A[1:]):
        q=lambda t,zz,R=r:np.array([R*math.cos(t),CT+1.05+R*math.sin(t),zz]);W.tri([c+[0,0,s*.10],q(a,z+s*.12),q(b,z+s*.12)],(0,0,s),ASH*1.03,np.zeros((3,2)),.2);W.quad([q(a,z+s*.12),q(b,z+s*.12),q(b,z-s*.7),q(a,z-s*.7)],TR,.2,unit((math.cos((a+b)/2),math.sin((a+b)/2),0)));W.beam(q(a,z+s*.14,r+.04),q(b,z+s*.14,r+.04),.34,.18,TR,.2,.012)
        W.tri([c-[0,0,s*.72],q(a,z-s*.7),q(b,z-s*.7)],(0,0,-s),ASH,np.zeros((3,2)),.2)
    W.box((3.5,1.75,.82),(0,CT+.25,z-s*.29),ASH*1.03,.2,.02);clockface(c+[0,0,s*.16],(0,0,s),1.18,.17)
# 鼓座和圆顶
DC=np.array([0.,CT,-4.]);DR=5.0;W.lathe([(DR+.35,0),(DR+.35,.35),(DR,.45),(DR,1.95),(DR+.22,2.05),(DR+.30,2.25),(DR+.05,2.35)],DC,ASH*1.02,.2,64)
for i in range(16):
    a=(i+.5)*2*PI/16;n=np.array([math.sin(a),0,math.cos(a)]);u=np.array([n[2],0,-n[0]]);p=DC+n*(DR+.02);GL.quad([p-u*.45+UP*.75,p+u*.45+UP*.75,p+u*.45+UP*1.72,p-u*.45+UP*1.72],col('#9fb8c4'),0.,n)
    for s in(-.5,.5):W.beam(p+u*s+UP*.68,p+u*s+UP*1.80,.12,.12,TR,.2,.01,up=n)
    for h in(.69,1.78):W.beam(p-u*.56+UP*h,p+u*.56+UP*h,.13,.12,TR,.2,.01)
    W.beam(p+UP*.75,p+UP*1.72,.05,.05,WHITE,0.,.004,up=n)
D0=DC+UP*2.3;DH=4.7;Q=np.linspace(0,PI/2*.93,17);prof=[(DR*math.cos(t),DH*math.sin(t)) for t in Q];m=mesh('dome');NS=48
for i in range(NS):
    a0,a1=i*2*PI/NS,(i+1)*2*PI/NS;e=lambda a,k:D0+np.array([prof[k][0]*math.sin(a),prof[k][1],prof[k][0]*math.cos(a)]);nn=lambda a,k:unit((math.cos(Q[k])/DR*math.sin(a),math.sin(Q[k])/DH,math.cos(Q[k])/DR*math.cos(a)));kk=vary(COP,.03)
    for k in range(16):m.quad([e(a0,k),e(a1,k),e(a1,k+1),e(a0,k+1)],kk*(1+.03*math.sin(k*2.1+i)),.2,[nn(a0,k),nn(a1,k),nn(a1,k+1),nn(a0,k+1)])
    if i%3==0:
        for k in range(16):m.tube([e(a0,k)+nn(a0,k)*.03,e(a0,k+1)+nn(a0,k+1)*.03],.075,COP*.93,.2,8,False)
    for k in(5,10):m.tube([e(a0,k)+nn(a0,k)*.01,e(a1,k)+nn(a1,k)*.01],.03,COP*.9,.2,6,False)
LT=D0+UP*(DH*math.sin(Q[-1])-.05);m.lathe([(0,0),(1.0,0),(1.0,.16),(.80,.22),(.80,.3)],LT,COP*.96,.2,28)
for i in range(8):a=i*PI/4;m.tube([LT+[.72*math.sin(a),.25,.72*math.cos(a)],LT+[.72*math.sin(a),1.45,.72*math.cos(a)]],.065,TR,.2,10)
GL.lathe([(.60,.25),(.60,1.45)],LT,col('#a9bfc8'),0.,24);m.lathe([(.95,1.42),(.98,1.52),(.90,1.60),(.74,1.95),(.42,2.28),(.12,2.45),(.08,2.6),(0,2.62)],LT,COP,.2,28);m.lathe([(0,0),(.17,.10),(.21,.22),(.16,.35),(.04,.44),(.025,1.15),(0,1.2)],LT+UP*2.55,GOLD,0.,16)
# 正门的玻璃雨棚
exec(cut("m,g=mesh('porch')","for x in(-7.2,7.2)").replace("HZ1","CZ1").replace("PG+4.05","PG+4.60").replace("curl(m,x,Z1-.35,hy(Z1-.35)-.14,-1,1.1,.8)","curl(m,x,Z1-.35,hy(Z1-.35)-.14,-1,1.1,.8)").replace("PG+3.32","PG+3.75"))
# ---- 站前广场
for x in(-20.,-10.,10.,20.):planter(T_,x,0.,2.0 if abs(x)>12 else 5.4,1.9)
for x in(-20.2,-16.,-11.8):bench(T_,(x,1.15),0.,face=1)
for x in(16.,24.):bench(T_,(x,13.6),0.,face=-1)
def hoop(x,z):T_.tube([(x,0,z-.38),(x,.62,z-.38),(x,.80,z-.28),(x,.84,z),(x,.80,z+.28),(x,.62,z+.38),(x,0,z+.38)],.024,IR,0.,8)
exec(cut("def bike(","placed(hut('bike')"))
for k,x0 in enumerate((10.6,)):
    for i in range(6):
        hoop(x0+i*.72-.25,2.1)
        if i in(0,1,3):bike(x0+i*.72,2.15,(IR,col('#b8604a'),col('#4f7f96'))[i%3])
# 广场跟街中间的矮石墙和台阶
yS=lambda x:float(np.interp(x,[-41,-31,-21,-11,-1.3,8.7,18.6,28.5,33.25],[3.3,2.85,2.4,1.95,1.59,1.19,.79,.47,.24]))          # 跟地图上那条街的高度走：路面加 12 厘米
RX=[-50.76,-40.95,-31.01,-21.17,-11.22,-1.26,8.69,18.59,28.49,37.53,46.72];RE=lambda x:float(np.interp(x,RX,[32.07,30.54,29.27,28.29,27.55,26.82,26.09,25.23,24.06,22.04,22.52]))-4.36;RH=lambda x:float(np.interp(x,RX,[4.1,3.6,3.,2.5,1.9,1.5,1.1,.7,.4,.1,.3]))
S0=mesh('swall');ZW=17.6
def low(x0,x1):
    masonry(S0,(x0,ZW),(x1,ZW),lambda x,z:yS(x)+.02,lambda x,z:-.4,(0,-1),.36,lkit.STONE2,(.6,1.1));masonry(S0,(x0,ZW+.30),(x1,ZW+.30),lambda x,z:yS(x)+.02,lambda x,z:-.6,(0,1),.36,lkit.STONE2,(.6,1.1));n=round((x1-x0)/1.2);q=np.linspace(x0,x1,n+1)
    for a,b in zip(q,q[1:]):S0.beam((a+.004,yS(a)+.12,ZW+.14),(b-.004,yS(b)+.12,ZW+.14),.52,.22,vary(lkit.STONE,.04),.2,.03)
SW0,SW1=-1.2,5.0;low(-41.,SW0-.4);low(SW1+.4,32.6)
irail(R_,[(-41.,yS(-41)+.2,ZW+.16),(-20,yS(-20)+.2,ZW+.16),(SW0-.5,yS(SW0-.5)+.2,ZW+.16)]);irail(R_,[(SW1+.5,yS(SW1+.5)+.2,ZW+.16),(18.,yS(18.)+.2,ZW+.16)])
masonry(S0,(-41.,-12.),(-41.,ZW+.3),lambda x,z:3.32,lambda x,z:-.4,(1,0),.40,lkit.STONE2,(.7,1.2))
for z in np.arange(-12,ZW,1.2):S0.box((.52,.22,1.19),(-41.12,3.42,z+.6),vary(lkit.STONE,.04),.2,.03)
m=mesh('stair');nS=9;top=yS((SW0+SW1)/2);rS=top/nS
for i in range(nS):y=rS*(i+1);z=ZW-.6+i*.34;m.box((SW1-SW0,.10,.38),((SW0+SW1)/2,y-.05,z+.17),vary(SG*1.02,.03),.2,.012);m.box((SW1-SW0,rS+.02,.03),((SW0+SW1)/2,y-rS/2-.03,z),SG2,.2,0.);m.box((SW1-SW0-.1,.006,.05),((SW0+SW1)/2,y+.002,z+.05),YELLOW*.97,0.,0.)
for x in(SW0-.2,SW1+.2):
    m.box((.42,top+.9,.42+nS*.34),(x,(top+.3)/2-.35,ZW-.6+nS*.17),lkit.STONE2,.2,.02);a,b=(x,.35,ZW-.75),(x,top+.30,ZW-.6+nS*.34+.1);m.beam(a,b,.50,.22,lkit.STONE,.2,.03)
m.tube([((SW0+SW1)/2,.0,ZW-.75),((SW0+SW1)/2,.92,ZW-.75),((SW0+SW1)/2,top+.92,ZW-.6+nS*.34),((SW0+SW1)/2,top,ZW-.6+nS*.34)],.028,IR,0.,10)
# 街边的人行道：石板铺在矮墙外面，跟着街的坡；台阶上头多一块平台
W_K=mesh('walk')
def slab(x0,x1,z0,z1):
    k=vary(SG*1.0,.05);W_K.quad([(x0+.004,yS(x0)+.03,z0+.004),(x1-.004,yS(x1)+.03,z0+.004),(x1-.004,yS(x1)+.03,z1-.004),(x0+.004,yS(x0)+.03,z1-.004)],k,.35,UP)
def kerb(x0,x1,z):
    n=max(1,round((x1-x0)/1.1));q=np.linspace(x0,x1,n+1)
    for a,b in zip(q,q[1:]):W_K.beam((a+.004,yS(a)-.09,z),(b-.004,yS(b)-.09,z),.20,.26,vary(lkit.STONE,.04),.2,.015)
from shapely.geometry import Polygon as PG_,box as bx_
from shapely import constrained_delaunay_triangles as CDT_
LW=-4.;out_=lambda x:min(20.6,RE(x)-3.) if x<LW else RE(x)
X_=sorted([-41.3,LW-.001,LW,33.25]+[float(v) for v in np.arange(-40,33,1.)])
WP=PG_([(x,out_(x)-(.2 if x>=LW else 0)) for x in X_]+[(33.25,17.62),(32.6,17.62),(32.6,17.88),(SW1+.42,17.88),(SW1+.42,ZW-.6+nS*.34+.02),(SW0-.42,ZW-.6+nS*.34+.02),(SW0-.42,17.88),(-41.3,17.88)])
def put(g,c,dy,kd):
    for p in getattr(g,'geoms',[g]):
        if p.is_empty or p.geom_type!='Polygon' or p.area<.002:continue
        if len(p.exterior.coords)==5 and not p.interiors and abs(p.area-p.minimum_rotated_rectangle.area)<1e-6:W_K.quad([(a,yS(a)+dy,b) for a,b in p.exterior.coords[:4]],c,kd,UP);continue
        for t in CDT_(p).geoms:W_K.tri(np.array([(a,yS(a)+dy,b) for a,b in t.exterior.coords[:3]]),UP,c,np.zeros((3,2)),kd)
for i in range(-42,34):put(WP.intersection(bx_(i,17,i+1,26)),SG2*.8,.018,.2)
for j in range(9):
    for i in range(-39,32):
        x=i*1.1+(j%2)*.55;put(bx_(x+.005,17.88+j*.92+.005,x+1.095,17.88+j*.92+.915).intersection(WP),vary(SG*1.0,.05),.03,.35)
q=np.linspace(LW,33.25,34)
for a,b in zip(q,q[1:]):W_K.beam((a+.004,yS(a)-.09,RE(a)-.1),(b-.004,yS(b)-.09,RE(b)-.1),.20,.26,vary(lkit.STONE,.04),.2,.015)
bad=[k for k,q in M.items() if q.v and any(not np.isfinite(np.asarray(v)).all() for v in q.v)];print('nan',bad,'foot',FOOT)
save('/tmp/t/old_st',dict(signs=SIGNS,clocks=CLOCKS,board=SB,foot=FOOT),lambda v:v)

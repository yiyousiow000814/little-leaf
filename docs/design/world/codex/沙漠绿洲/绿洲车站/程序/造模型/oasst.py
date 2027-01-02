# 绿洲车站细模型：python3 oas_st.py -> oas_st.npz/json。x 正对站房往右（往西），z 往广场（北）为正、往铁轨（南）为负。y=0 是月台、站房和院子，海拔 85.95。世界 X=14228-x，Y=8192-z
import json,math,sys,numpy as np
from lkit import *
import lkit
exec(open('/tmp/t/calm.py').read());CALM['块差']=.75;lkit.LIFT['gap']=2.6;lkit.LSM.update(STEEL=col('#c3cfd0'),MIR2=1)
_q=open('/tmp/t/forin.py').read();exec(_q[_q.index('class Loc'):_q.index('def ring(')]);from soft import puff,pillow,sofa_new
SIGN3=[];MT_=col('#c3cfd0');SC_=col('#1f2f33');LGLASS=getattr(lkit,'LGLASS',col('#dcecee'))
_ir=lkit.irail
RLOG=[]
def irail(m,path,h=1.10,*a,**k):
    k['leaf']=False;RLOG.append(([[float(v) for v in p] for p in path],float(h)));return _ir(m,path,h,*a,**k)
_f=open('/tmp/t/forst.py').read();exec(_f[_f.index("WARP="):_f.index("def shingles")])
_s=open('/tmp/t/sea_st.py').read();_o=open('/tmp/t/old_st.py').read()
def cut(a,b,s=None):s=s or _s;return s[s.index(a):s.index(b,s.index(a))]
IR=col('#4f8f94');IR2=col('#3f7a80');TILE=col('#4fa3a6');lkit.IR,lkit.IR2,lkit.TILE=IR,IR2,TILE;lkit.STONE=col('#e3cda2');lkit.STONE2=col('#d2b587');lkit.WHITE=WHITE=col('#f6eedb')
SG,SG2=col('#e0d1b0'),col('#cdb48a');TR=col('#ecdab4');ADB=col('#dbb78c');ADC=col('#e8cda4');WB_=col('#f1e9d6');LOG=col('#8a5f41');LIN=col('#f3e7cc');BLU=col('#4b8799');COP=col('#c08a5a')
PG=0.;PM=3.2;DOT=mesh('dots','dots');GL=mesh('fglass','glass');CLR=False;PAN=mesh('wglass','clear');DRL=mesh('doors');INN=mesh('inwall');DEEP=.42;WIC=col('#f6ecd8');W=mesh('walls');T_=mesh('things');G=mesh('glow','paper');CG=mesh('l_x','clear');R_=mesh('rail');CL=mesh('cloth');WD=mesh('wood')
V3=lambda o:np.array([o[0],0,o[1]],float)
exec(cut("def plat(","plat('west'"));exec(cut("def gate(","LX=34.6"))
_g0=gate
def gate(x,z0,z1):RLOG.append(([[x,0.,z0],[x,0.,z1]],1.1));_g0(x,z0,z1)
XA,XB=-65.,65.
P1,P2,P3=(-6.1,.3),(-18.5,-9.9),(-35.5,-26.9)
def deck(tag,z0,z1,edges):plat(tag,XA,XB,z0,z1,edges,11)
deck('p1',*P1,[(P1[0],-1)]);deck('p2',*P2,[(P2[0],-1),(P2[1],1)]);deck('p3',*P3,[(P3[1],1)])
for tag,(a,b) in(('p1',P1),('p2',P2),('p3',P3)):
    for x,o in((XA,-1),(XB,1)):masonry(mesh(tag),(x,a+.1),(x,b-.1),lambda X,z:-.012,lambda X,z:-2.3,(o,0),.36,SG2)
masonry(mesh('p3'),(XA,P3[0]),(XB,P3[0]),lambda X,z:-.012,lambda X,z:-6.,(0,-1),.40,SG2)
masonry(mesh('p1'),(XA,P1[1]),(-26.,P1[1]),lambda X,z:-.012,lambda X,z:-4.,(0,1),.40,SG2)
SIGNS=[];CLOCKS=[]
exec(cut("def sign(","for i in(1,5,8)"));exec(cut("def pend(","for X,z,h in"));exec(cut("def fringe(","CW,CI=5.3"))
# ---- 栏杆
for x,s in((XA+.15,-1),(XB-.15,1)):
    irail(R_,[(x,0,P1[1]-.1),(x,0,P1[0]+2.7)]);gate(x,P1[0]+2.6,P1[0]+1.6);irail(R_,[(x,0,P2[0]+2.7),(x,0,P2[1]-2.7)]);gate(x,P2[0]+2.6,P2[0]+1.6);gate(x,P2[1]-2.6,P2[1]-1.6);irail(R_,[(x,0,P3[0]+.16),(x,0,P3[1]-2.7)]);gate(x,P3[1]-2.6,P3[1]-1.6)
irail(R_,[(XA+.15,0,P3[0]+.16),(XB-.15,0,P3[0]+.16)],first=False);irail(R_,[(XA+.15,0,P1[1]-.12),(-25.6,0,P1[1]-.12)],first=False);irail(R_,[(25.6,0,P1[1]-.12),(XB-.15,0,P1[1]-.12)],last=False)
# ---- 拉布的遮阳棚：圆木柱、横梁，一条一条的麻布搭在横杆上，中间软软地垂下去，边上一道蓝
def pole(m,a,b,r,c=None,n=12):m.tube([a,b],r,vary(LOG if c is None else c,.05),1.,n)
SPN=6.;EH=3.35
def shade(xs,zc,half,over):
    Z=half+over
    for x in xs:
        for s in(-1,1):
            z=zc+s*half;WD.lathe([(0,0),(.24,0),(.24,.30),(.19,.38),(0,.38)],(x,0,z),vary(lkit.STONE,.03),.2,20);pole(WD,(x,.36,z),(x,EH-.10,z),.105)
            for e in(-1,1):pole(WD,(x,EH-.85,z),(x+e*.72,EH-.16,z),.045,n=8)
            pole(WD,(x,EH-.85,z),(x,EH-.16,z+s*over*.8),.045,n=8);[WD.tube([(x-.13,h,z-.0),(x+.13,h,z)],.118,col('#b99a6a'),1.,12) if 0 else WD.lathe([(.108,0),(.122,.02),(.122,.10),(.108,.12)],(x,h,z),col('#c7ab78'),1.,14) for h in(EH-.98,)]
        pole(WD,(x,EH,zc-Z-.25),(x,EH,zc+Z+.25),.085)
    for s in(-1,1):pole(WD,(xs[0]-1.2,EH-.14,zc+s*half),(xs[-1]+1.2,EH-.14,zc+s*half),.09)
    X0=xs[0]-1.0;nb=round((xs[-1]-xs[0]+2.)/2.);dx=(xs[-1]-xs[0]+2.)/nb;U=np.linspace(0,1,9);V=np.linspace(-Z,Z,13)
    for i in range(nb+1):
        x=X0+i*dx
        if min(abs(x-q) for q in xs)>.2:pole(WD,(x,EH+.02,zc-Z-.18),(x,EH+.02,zc+Z+.18),.05,n=10)
    for i in range(nb):
        a=X0+i*dx+.05;b=X0+(i+1)*dx-.05;sg=rng.uniform(.17,.25);k=vary(LIN,.02);ph=rng.uniform(0,6)
        y=lambda u,v:EH+.10-sg*4*u*(1-u)*(1-.25*(v/Z)**2)-.05*(abs(v)/Z)**3+.010*math.sin(v*5+ph)
        for u0,u1 in zip(U,U[1:]):
            for v0,v1 in zip(V,V[1:]):
                p=[np.array([a+(b-a)*u,y(u,v),zc+v]) for u,v in((u0,v0),(u1,v0),(u1,v1),(u0,v1))];n=unit(np.cross(p[3]-p[0],p[1]-p[0]));n=n if n[1]>0 else -n;e=max(abs(v0),abs(v1));c=BLU if abs(e-Z*10/12)<.02 or 0 else k
                CL.quad(p,c,0.,n);CL.quad([q-UP*.012 for q in p],c*.93,0.,-n)
        for s in(-1,1):          # 垂下来的布边，一小截
            for u0,u1 in zip(U,U[1:]):
                q=lambda u,h:np.array([a+(b-a)*u,y(u,s*Z)-h,zc+s*(Z+.012)]);h0=.20+.05*math.cos(u0*4*PI);h1=.20+.05*math.cos(u1*4*PI)
                for o in(-1,1):CL.quad([q(u0,0),q(u1,0),q(u1,h1),q(u0,h0)],k,0.,(0,0,o));CL.quad([q(u0,h0-.05)+[0,0,o*.004],q(u1,h1-.05)+[0,0,o*.004],q(u1,h1),q(u0,h0)],BLU,0.,(0,0,o))
    return y
C1=[-20.,-14.,-8.,-2.,4.,10.,16.,22.];C1=[-21.+6*i for i in range(8)];C2=[-28.+6*i for i in range(13)];C3=[-28.+6*i for i in range(11)]
Zc=(-2.55,-14.2,-31.6)
shade(C1,Zc[0],1.35,.75);shade(C2,Zc[1],1.8,.9);shade(C3,Zc[2],1.8,.9)
mid=lambda X:[(a+b)/2 for a,b in zip(X,X[1:])]
for i in(0,2,4,6):bench(T_,(mid(C1)[i],Zc[0]),0.,face=-1)
for i in(1,3,5,7,9,11):bench(T_,(mid(C2)[i],Zc[1]),0.)
for i in(1,3,5,7,9):bench(T_,(mid(C3)[i],Zc[2]),0.,face=1)
def hsign(x,z):sign(x,z,2.42)
for X,z,I in((C1,Zc[0],(1,5)),(C2,Zc[1],(2,6,10)),(C3,Zc[2],(2,6))):
    for i in I:hsign(mid(X)[i],z)
def hclock(x,z):
    for s in(-1,1):clockface((x+s*.08,2.55,z),(s,0,0),.27,.05)
    T_.box((.14,.36,.36),(x,2.55,z),IR,0.,.05);T_.tube([(x,2.85,z),(x,3.3,z)],.018,IR,0.,6)
hclock(mid(C1)[3],Zc[0]);hclock(mid(C2)[4],Zc[1]);hclock(mid(C2)[8],Zc[1]);hclock(mid(C3)[4],Zc[2])
def pot(x,z,s=1.,y=0.,plant=True):          # 陶罐，种仙人掌和小叶子
    T_.lathe([(0,0),(.17*s,0),(.27*s,.18*s),(.30*s,.36*s),(.24*s,.52*s),(.20*s,.58*s),(.25*s,.64*s),(.22*s,.65*s),(.17*s,.58*s),(0,.56*s)],(x,y,z),vary(col('#cd8258'),.05),.2,28);T_.lathe([(.303*s,.31*s),(.308*s,.34*s),(.306*s,.40*s),(.296*s,.42*s)],(x,y,z),BLU,.2,28)
    if plant:f=mesh('plants','leaf');leafblob(f,(x,y+.86*s,z),(.32*s,.28*s,.32*s),int(300*s),.06*s,LEAFG);leafblob(f,(x,y+.95*s,z),(.33*s,.24*s,.33*s),int(70*s),.04*s,[col('#e8776a'),col('#f3a25f')])
for X,z in((C2,Zc[1]),(C3,Zc[2])):
    for i in range(2,len(X)-1,4):pot(mid(X)[i]+1.7,z,1.15)
def iwin_pass(P,d,n3,u,r,y,sp,dp):
    A=np.linspace(PI,0,33);E=lambda q,e=0.:(u+(r+e)*math.cos(q),sp+(r+e)*math.sin(q));t=-dp
    for a,b in zip(A,A[1:]):
        p,q=E(a),E(b);p1,q1=E(a,.11),E(b,.11);INN.quad([P(*p,t-.016),P(*q,t-.016),P(*q1,t-.016),P(*p1,t-.016)],WHITE,0.,-n3);p2,q2=E(a,.10),E(b,.10);INN.quad([P(*p2,t),P(*q2,t),P(q2[0],sp+r+.10,t),P(p2[0],sp+r+.10,t)],WIC,0.,-n3)
    for e in(-1,1):INN.beam(P(u+e*(r+.055),y,t-.008),P(u+e*(r+.055),sp,t-.008),.11,.016,WHITE,0.,0.,up=n3)
def iwin(P,d,n3,u,r,y,sp,zz,dp,kind):          # 透明窗和门的屋里那一面：洞口抹白、一圈边、蓝窗台；门扇往里开着
    A=np.linspace(PI,0,33);E=lambda q,e=0.:(u+(r+e)*math.cos(q),sp+(r+e)*math.sin(q));t=-dp
    for a,b in zip(A,A[1:]):
        p,q=E(a),E(b);p1,q1=E(a,.11),E(b,.11);INN.quad([P(*p,zz),P(*q,zz),P(*q,t),P(*p,t)],WIC*.985,0.,unit(P(u,sp,0)-(P(*p,0)+P(*q,0))/2));INN.quad([P(*p,t-.016),P(*q,t-.016),P(*q1,t-.016),P(*p1,t-.016)],WHITE,0.,-n3);INN.quad([P(*p1,t-.016),P(*q1,t-.016),P(*q1,t),P(*p1,t)],WHITE,0.,unit((P(*p1,0)+P(*q1,0))/2-P(u,sp,0)))
        p2,q2=E(a,.10),E(b,.10);INN.quad([P(*p2,t),P(*q2,t),P(q2[0],sp+r+.10,t),P(p2[0],sp+r+.10,t)],WIC,0.,-n3)
    for e in(-1,1):
        INN.quad([P(u+e*r,y,zz),P(u+e*r,sp,zz),P(u+e*r,sp,t),P(u+e*r,y,t)],WIC*.985,0.,-e*np.array(d));INN.beam(P(u+e*(r+.055),y,t-.008),P(u+e*(r+.055),sp,t-.008),.11,.016,WHITE,0.,0.,up=n3)
    if kind!='door':INN.quad([P(u-r,y,zz),P(u+r,y,zz),P(u+r,y,t),P(u-r,y,t)],WIC,0.,UP);DRL.beam(P(u-r-.13,y-.02,t-.05),P(u+r+.13,y-.02,t-.05),.05,.16,IR,0.,.010,up=UP) if 0 else DRL.box(tuple(np.abs(np.array(d)*(2*r+.28)+n3*.17+UP*.045)),P(u,y+.0,t-.035),IR,0.,.012);return
    for e in(-1,1):          # 门扇：开到跟墙垂直，贴着洞边往里
        L=r-.06;b0=t-.03;q=lambda a,h:P(u+e*(r-.045),h,b0-a);w_=np.array(d);B=lambda a,ha,b,hb,w,k=.046,c=IR:DRL.beam(q(a,ha),q(b,hb),w,k,c,0.,.006,up=w_)
        for a in(.045,L-.045):B(a,y+.03,a,sp-.02,.09)
        for h in(y+.085,y+.86,sp-.065):B(0,h,L,h,.10 if h<sp-.2 else .09)
        DRL.box(tuple(np.abs(n3*(L-.1)+w_*.026+UP*.72)),q(L/2,y+.47),IR*.95,0.,.004);PAN.quad([q(.07,y+.9),q(L-.07,y+.9),q(L-.07,sp-.1),q(.07,sp-.1)],LGLASS,0.,w_)
        for s_ in(-1,1):DRL.tube([q(L-.10,y+.93)+w_*s_*.06,q(L-.10,y+1.28)+w_*s_*.06],.014,COP,0.,10);[DRL.tube([q(L-.10,h),q(L-.10,h)+w_*s_*.06],.010,COP,0.,8) for h in(y+.95,y+1.26)]
# ---- 土墙：厚、角是圆的、墙头鼓起来，一排伸出来的椰枣木梁
REV=.55
def aw(a,b,o,h,holes=(),h0=0.,c=ADB):          # 一面土墙；holes = (中心, 宽, 高, 底, 种类)  种类: open door win
    L=math.dist(a,b);RG=.19;H=[(q[0]-q[1]/2-RG,q[0]+q[1]/2+RG,q[3],q[3]+q[2]+RG) for q in holes];P,d=panel(W,a,b,o,h0,h,c,.2,H)
    for u,w,t,y,kind in holes:
        r=w/2;sp=y+t-r;n3=V3(o);A=np.linspace(PI,0,45);E=lambda q,e=0.:(u+(r+e)*math.cos(q),sp+(r+e)*math.sin(q));dp=REV if kind=='open' else DEEP if CLR else .34
        for t0,t1 in zip(A,A[1:]):
            dq=.25 if CLR and kind in('win','door') else dp;p,q=E(t0),E(t1);p2,q2=E(t0,RG),E(t1,RG);W.quad([P(*p2,0),P(*q2,0),P(q2[0],y+t+RG,0),P(p2[0],y+t+RG,0)],c,.2,n3);W.quad([P(*p,0),P(*q,0),P(*q,-dq),P(*p,-dq)],c*.94,.2,unit(P(u,sp,0)-(P(*p,0)+P(*q,0))/2))
            p1,q1=E(t0,.20),E(t1,.20);W.quad([P(*p,.03),P(*q,.03),P(*q1,.03),P(*p1,.03)],ADC*1.05,.2,n3);W.quad([P(*p1,.03),P(*q1,.03),P(*q1,-.01),P(*p1,-.01)],ADC,.2,unit((P(*p1,0)+P(*q1,0))/2-P(u,sp,0)))
        for e in(-1,1):
            W.quad([P(u+e*r,y,0),P(u+e*r,sp,0),P(u+e*r,sp,-dq),P(u+e*r,y,-dq)],c*.94,.2,-e*np.array(d));s0,s1=sorted((u+e*r,u+e*(r+.20)));W.quad([P(s0,y,.03),P(s1,y,.03),P(s1,sp,.03),P(s0,sp,.03)],ADC*1.05,.2,n3);W.quad([P(u+e*(r+.2),y,.03),P(u+e*(r+.2),sp,.03),P(u+e*(r+.2),sp,-.01),P(u+e*(r+.2),y,-.01)],ADC,.2,e*np.array(d))
        if kind=='pass':
            if CLR:iwin_pass(P,d,n3,u,r,y,sp,dp)
            continue
        if kind!='open':
            zz=-.25 if CLR else -dp*.8;bb=lambda p,q,w_,k=.05,z=zz+.03,cc=IR:WD.beam(P(*p,z),P(*q,z),w_,k,cc,0.,.006,up=n3)
            Q=[E(t) for t in A];GM,gc_=(PAN,LGLASS) if CLR else (GL,col('#7f9aa6'));[GM.tri([P(u,sp,zz),P(*p,zz),P(*q,zz)],n3,gc_,np.zeros((3,2)),0.) for p,q in zip(Q,Q[1:])]
            if CLR and kind=='win':W.quad([P(u-r,y,0),P(u+r,y,0),P(u+r,y,zz-.02),P(u-r,y,zz-.02)],ADC,.2,UP)          # 窗洞的底：没有它，太阳会从窗框下面漏进屋里一条线
            if CLR:iwin(P,d,n3,u,r,y,sp,zz,dp,kind)
            if CLR and kind=='door':
                [bb(p,q,.09) for p,q in zip(Q,Q[1:])];bb((u-r,sp),(u+r,sp),.09);bb((u,sp),(u,sp+r),.06);[bb((u+e*(r-.03),y),(u+e*(r-.03),sp),.07) for e in(-1,1)];continue
            GM.quad([P(u-r,y,zz),P(u+r,y,zz),P(u+r,sp,zz),P(u-r,sp,zz)],gc_,0.,n3)
            for p,q in zip(Q,Q[1:]):bb(p,q,.09)
            for s in(-r+.03,0,r-.03):bb((u+s,y),(u+s,sp if s else sp+r),.08 if s else .06)
            bb((u-r,sp),(u+r,sp),.08);bb((u-r,y+.05),(u+r,y+.05),.10)
            if kind=='door':
                for s in(-1,1):
                    a0,a1=sorted((u+s*.03,u+s*(r-.05)));WD.quad([P(a0,y+.08,zz+.02),P(a1,y+.08,zz+.02),P(a1,y+.95,zz+.02),P(a0,y+.95,zz+.02)],IR*.95,0.,n3);bb((a0,y+.95),(a1,y+.95),.09);WD.tube([P(u+s*.10,y+1.0,zz+.09),P(u+s*.10,y+1.35,zz+.09)],.018,COP,0.,8)
            else:
                W.beam(P(u-r-.16,y-.05,.05),P(u+r+.16,y-.05,.05),.18,.10,IR,0.,.012)
                for h in ((y+.72,) if CLR else np.arange(y+.28,sp,.28)):bb((u-r,h),(u+r,h),.030 if CLR else .022,.03,zz+(.03 if CLR else .05))
    return P,d,L
def block(x0,x1,z0,z1,h,S=None,N=None,E_=None,Wt=None,par=.62,vig=True,c=ADB,skip=()):          # S=朝广场(+z) N=朝铁轨(-z) E_=-x Wt=+x
    for nm,a,b,o,hs in(('S',(x0,z1),(x1,z1),(0,1),S),('N',(x0,z0),(x1,z0),(0,-1),N),('E',(x0,z0),(x0,z1),(-1,0),E_),('W',(x1,z0),(x1,z1),(1,0),Wt)):
        if nm in skip:continue
        P,d,L=aw(a,b,o,h+par,hs or (),c=c);n3=V3(o)
        n=max(1,round(L/2.4));q=np.linspace(.0,L,n+1)                    # 墙头：鼓鼓的圆边，不是一条死直的线
        yy=[h+par+.05*math.sin(i*1.7+x0) for i in range(n+1)]
        for i in range(n):W.tube([P(q[i],yy[i],-.17),P(q[i+1],yy[i+1],-.17)],.21,c*1.03,.2,14,False)
        u0=0.
        for u1,u2 in sorted((q_[0]-q_[1]/2-.2,q_[0]+q_[1]/2+.2) for q_ in (hs or ()) if q_[3]<.3)+[(L,L)]:
            if u1-u0>.05:W.quad([P(u0,0,.05),P(u1,0,.05),P(u1,.55,.02),P(u0,.55,.02)],c*.90,.2,n3);W.quad([P(u0,.55,.02),P(u1,.55,.02),P(u1,.57,0),P(u0,.57,0)],c*.95,.2,UP)
            u0=u2
        if vig:
            nv=int(L/.95)
            for i in range(nv):
                s=(i+.5)*L/nv
                if nm=='S' and c is ADC and abs(s-L/2)<3.1:continue
                r_=rng.uniform(.062,.082);pole(WD,P(s,h-.12,-.1),P(s,h-.12+rng.uniform(-.03,.03),rng.uniform(.48,.66)),r_,n=10)
    for x in(x0,x1):
        for z in(z0,z1):e=(1 if x==x1 else -1,1 if z==z1 else -1);W.tube([(x-e[0]*.17,-.1,z-e[1]*.17),(x-e[0]*.17,h*.5,z-e[1]*.17),(x-e[0]*.19,h+par+.06,z-e[1]*.19)],[.34,.27,.23],c*1.01,.2,22,True)
    if CLR and h<6:hroof(x0,x1,z0,z1,h+.05,c*.96)
    else:W.quad([(x0,h+.05,z0),(x1,h+.05,z0),(x1,h+.05,z1),(x0,h+.05,z1)],c*.96,.2,UP)
from shapely.geometry import Point as _Pt,box as _bx0
from shapely import constrained_delaunay_triangles as _cdt
def hroof(x0,x1,z0,z1,y,c,m=None,n=UP,r=None,k=.2):          # 平面上挖一个圆洞
    cx=(x0+x1)/2;r=r or(3.35 if cx>0 else 2.35);m=m or W
    for t in _cdt(_bx0(x0,z0,x1,z1).difference(_Pt(cx,7.).buffer(r,24))).geoms:m.tri(np.array([(a,y,b) for a,b in t.exterior.coords[:3]]),n,c,np.zeros((3,2)),k)
H_=5.0;CLR=True
sw=lambda x0:(lambda x:x-x0)
q=sw(9.)
block(9.,25.,1.,13.,H_,S=[(q(12.2),1.25,2.2,.95,'win'),(q(17.),1.9,3.1,0,'door'),(q(21.8),1.25,2.2,.95,'win')],N=[(q(12.2),1.25,2.2,.95,'win'),(q(17.),1.9,3.1,0,'door'),(q(21.8),1.25,2.2,.95,'win')],Wt=[(3.,1.1,2.1,.95,'win'),(9.,1.1,2.1,.95,'win')],E_=[(9.6,1.7,2.9,0,'door'),(3.25,2.0,3.0,0,'pass')])
q=sw(-25.)
block(-25.,-9.,1.,13.,H_,S=[(q(-21.8),1.25,2.2,.95,'win'),(q(-17.),1.9,3.1,0,'door'),(q(-12.2),1.25,2.2,.95,'win')],N=[(q(-21.8),1.25,2.2,.95,'win'),(q(-17.),1.9,3.1,0,'door'),(q(-12.2),1.25,2.2,.95,'win')],E_=[(3.,1.1,2.1,.95,'win'),(9.,1.1,2.1,.95,'win')],Wt=[(9.6,1.7,2.9,0,'door')])
CLR=False
# 中间的穿堂：前后各三个大拱，看得到火车，风吹得过去
HH=6.1;A3=[(9.2-5.4,3.1,4.3,0,'open'),(9.2,3.9,5.1,0,'open'),(9.2+5.4,3.1,4.3,0,'open')]
block(-9.2,9.2,.5,8.0,HH,S=A3,N=A3,c=ADC,skip=('E','W'))
for s in(-1,1):aw((s*9.2,.5),(s*9.2,8.),(s,0),HH+.62,(),4.5,ADC)
for z,o in((8.-.55,-1),(.5+.55,1)):          # 拱墙里面那一面
    REV=.002;aw((-9.2,z),(9.2,z),(0,o),HH,[(u,w,t,y,'open') for u,w,t,y,_ in A3],c=ADC*.97)
REV=.55
for s in(-1,1):aw((s*9.02,.5),(s*9.02,8.),(-s,0),HH,[(3.75,2.0,3.0,0.,'pass')] if s>0 else [],c=ADC*.97)
W.quad([(-9.2,HH-.05,.5),(9.2,HH-.05,.5),(9.2,HH-.05,8.),(-9.2,HH-.05,8.)],col('#c9a273'),1.,-UP)
for x in np.arange(-8.6,8.7,.86):pole(WD,(x,HH-.16,.6),(x,HH-.16,7.9),.09,n=10)
paving(mesh('floor'),-9.1,9.1,.3,8.3,lambda x:0.004,.62,SG*1.02) if 0 else None
for x in(-5.4,0.,5.4):pend(WD,(x,3.7,4.2),2.2,1.5)
# 免费喝水的地方：穿堂左边墙上蓝瓷砖的水池
FX=-8.98;m=mesh('tile')
for j in range(9):
    for i in range(12):
        u=2.55+i*.2;h=.95+j*.2;k=[TILE,col('#e9dfc4'),col('#3f7f95'),TILE*1.08][(i*3+j*5+(i*j)%3)%4];m.quad([(FX,h+.004,u+.004),(FX,h+.196,u+.004),(FX,h+.196,u+.196),(FX,h+.004,u+.196)],vary(k,.04),.35,(1,0,0))
W.box((.62,.80,2.6),(-8.75,.40,3.75),lkit.STONE,.2,.04);W.box((.70,.12,2.7),(-8.72,.84,3.75),lkit.STONE*1.03,.2,.03);GL.quad([(-8.98,.905,2.6),(-8.46,.905,2.6),(-8.46,.905,4.9),(-8.98,.905,4.9)],col('#7fc0c6'),0.,UP)
for u in(3.05,3.75,4.45):T_.tube([(-8.97,1.35,u),(-8.80,1.38,u),(-8.72,1.33,u),(-8.72,1.25,u)],.022,COP,0.,10)
for x in(-7.,7.):bench(T_,(x,4.2),0.,face=0) if 0 else None
# 圆顶：蓝瓷砖的大圆顶，土色的小圆顶
def dome(cx,cz,y0,r,hr,tile):
    m=mesh('dome');W.lathe([(r+.45,0),(r+.45,.25),(r+.18,.40),(r+.18,1.05),(r+.30,1.12),(r+.30,1.28),(r,1.34)],(cx,y0,cz),ADC,.2,56);nr,ns=18 if tile else 14,round(2*PI*r/.42);D=np.array([cx,y0+1.3,cz]);T=np.linspace(0,PI/2,nr+1)
    e=lambda a,t:D+np.array([r*math.cos(t)*math.sin(a),hr*math.sin(t),r*math.cos(t)*math.cos(a)]);nn=lambda a,t:unit((math.cos(t)/r*math.sin(a),math.sin(t)/hr,math.cos(t)/r*math.cos(a)))
    for j in range(nr):
        for i in range(ns):
            g=.006 if tile else 0.;da=2*PI/ns;a0,a1=i*da+(j%2)*da/2,(i+1)*da+(j%2)*da/2;t0,t1=T[j],T[j+1]
            if tile:k=vary(TILE*(1.+.05*math.sin(j*1.1)),.07);k=vary(col('#e6dcc0'),.03) if j in(2,) else vary(col('#3a7d93'),.05) if j in(1,3) else k;m.quad([e(a0,t0),e(a1,t0),e(a1,t1),e(a0,t1)],k*.72,.35,[nn(a0,t0),nn(a1,t0),nn(a1,t1),nn(a0,t1)]);q=[e(a0+da*.03,t0+.004),e(a1-da*.03,t0+.004),e(a1-da*.03,t1-.004),e(a0+da*.03,t1-.004)];m.quad([v+nn((a0+a1)/2,(t0+t1)/2)*.012 for v in q],k,.35,[nn(a0,t0),nn(a1,t0),nn(a1,t1),nn(a0,t1)])
            else:m.quad([e(a0-(j%2)*da/2,t0),e(a1-(j%2)*da/2,t0),e(a1-(j%2)*da/2,t1),e(a0-(j%2)*da/2,t1)],col('#d68f5e'),.2,[nn(a0-(j%2)*da/2,t0),nn(a1-(j%2)*da/2,t0),nn(a1-(j%2)*da/2,t1),nn(a0-(j%2)*da/2,t1)])
    m.lathe([(0,0),(.20,.02),(.10,.14),(.17,.32),(.10,.48),(.04,.56),(.09,.72),(.03,.85),(.02,1.15),(0,1.2)],D+UP*(hr-.04),COP,0.,18)
    for i in range(8):a=(i+.5)*PI/4;n=np.array([math.sin(a),0,math.cos(a)]);u=np.array([n[2],0,-n[0]]);p=np.array([cx,y0+.73,cz])+n*(r+.185);PAN.quad([p-u*.22-UP*.22,p+u*.22-UP*.22,p+u*.22+UP*.22,p-u*.22+UP*.22],LGLASS,0.,n);[W.beam(p+u*s-UP*.28,p+u*s+UP*.28,.08,.06,TR,.2,.01,up=n) for s in(-.26,.26)];[W.beam(p-u*.3+UP*s,p+u*.3+UP*s,.08,.06,TR,.2,.01) for s in(-.26,.26)]
dome(17.,7.,H_+.05,3.5,3.7,True);dome(-17.,7.,H_+.05,2.5,2.5,False)
# 捕风塔：高处的风从槽里进来，吹到穿堂下面
tx,tz,tw=-6.6,2.4,1.45
for a,b,o in(((tx-tw,tz+tw),(tx+tw,tz+tw),(0,1)),((tx-tw,tz-tw),(tx+tw,tz-tw),(0,-1)),((tx-tw,tz-tw),(tx-tw,tz+tw),(-1,0)),((tx+tw,tz-tw),(tx+tw,tz+tw),(1,0))):
    P,d,L=aw(a,b,o,11.6,(),HH,ADB)
    for i in range(4):
        s=.42+i*(L-.84)/3;W.beam(P(s,8.7,.05),P(s,10.9,.05),.20,.14,ADC,.2,.03,up=V3(o))
        if i<3:t=s+(L-.84)/6;W.quad([P(t-.21,8.8,.012),P(t+.21,8.8,.012),P(t+.21,10.8,.012),P(t-.21,10.8,.012)],col('#6b4a34'),.2,V3(o))
    W.beam(P(-.1,11.0,.06),P(L+.1,11.0,.06),.22,.24,ADC,.2,.04);W.beam(P(-.05,8.6,.05),P(L+.05,8.6,.05),.18,.18,ADC,.2,.04);W.beam(P(-.14,11.62,.02),P(L+.14,11.62,.02),.45,.22,ADC,.2,.07);[pole(WD,P(s,7.9,-.1),P(s,7.9,.55),.06,n=8) for s in(.5,L/2,L-.5)]
W.quad([(tx-tw,11.6,tz-tw),(tx+tw,11.6,tz-tw),(tx+tw,11.6,tz+tw),(tx-tw,11.6,tz+tw)],ADB,.2,UP)
# 站名牌：木板，挂在穿堂大拱上面
SB=[0.,5.88,8.16];WD.box((5.2,.86,.10),(0,5.88,8.10),col('#f4e8cc'),1.,.02)
for s in(-1,1):WD.beam((-2.68,5.88+s*.46,8.12),(2.68,5.88+s*.46,8.12),.11,.15,IR,0.,.015);WD.beam((s*2.63,5.4,8.12),(s*2.63,6.36,8.12),.11,.15,IR,0.,.015,up=(0,0,1))
for z,s in((8.,1),(.5,-1)):clockface((-5.4 if s>0 else 0.,5.35 if s>0 else 5.82,z+s*.06),(0,0,s),.52,.10)
# 站房两翼前面的布棚（买票、候车）
def awn(x0,x1,z0,out,y1=2.95,y0=2.45):
    for x in(x0,x1):pole(WD,(x,-.02,z0+out),(x,y0+.06,z0+out),.06);pole(WD,(x,y1,z0-.05),(x,y0,z0+out+.12),.045,n=8)
    pole(WD,(x0-.2,y0+.02,z0+out),(x1+.2,y0+.02,z0+out),.05,n=8);U=np.linspace(0,1,9);n=round((x1-x0+.3)/.45)
    for i in range(n):
        a,b=x0-.15+(x1-x0+.3)*i/n,x0-.15+(x1-x0+.3)*(i+1)/n;k=BLU if i%4==1 else LIN
        for u,v in zip(U,U[1:]):
            g=lambda t:(y1+.05-(y1-y0)*t-.16*4*t*(1-t),z0+(out+.15)*t);(p,r),(s_,t_)=g(u),g(v);nn=unit((0,t_-r,p-s_));Q=[(a,p,r),(b,p,r),(b,s_,t_),(a,s_,t_)];CL.quad(Q,k,0.,nn);CL.quad([np.array(e)-UP*.01 for e in Q],k*.93,0.,-nn)
        e_=g(1.);[CL.quad([(a,e_[0],e_[1]),(b,e_[0],e_[1]),(b,e_[0]-.22,e_[1]+.01),(a,e_[0]-.22,e_[1]+.01)],k,0.,(0,0,o)) for o in(-1,1)]
for c in(17.,-17.):awn(c-2.6,c+2.6,13.,2.3)
exec(open('/tmp/t/oasin.py').read())
# ---- 院子：井、椰枣树、陶罐、长椅
S_=np.linspace(0,2*PI,19)
for j in range(3):
    for a,b in zip(S_,S_[1:]):
        o=(j%2)*.17;p=lambda t,r,h:np.array([r*math.sin(t+o),h,12.+r*math.cos(t+o)]);k=vary(lkit.STONE2,.06);h0,h1=j*.27,(j+1)*.27-.012;W.quad([p(a+.01,1.05,h0),p(b-.01,1.05,h0),p(b-.01,1.05,h1),p(a+.01,1.05,h1)],k,.35,unit((math.sin((a+b)/2+o),0,math.cos((a+b)/2+o))))
yr_=mesh('yring')          # 井边的圆地面（只给画图用；成品里地面本来就有，见 oasglb.py）
for a0_,b0_,c_ in((3.1,2.98,'#b98f62'),(2.98,2.62,'#7fb0b2'),(2.62,2.5,'#b98f62'),(2.5,.9,'#b99a6c')):
    for t_ in np.linspace(0,2*PI,97)[:-1]:
        u_=t_+2*PI/96;p=lambda q,t:(q*math.sin(t),.008 if a0_>2.5 else .006,12.+q*math.cos(t));yr_.quad([p(b0_,t_),p(b0_,u_),p(a0_,u_),p(a0_,t_)],col(c_),.35,UP)
for i in range(24):
    k=vary(col('#ecd9b0'),.03);T=np.linspace(i*PI/12+.012,(i+1)*PI/12-.012,5)
    for t_,u_ in zip(T,T[1:]):p=lambda q,t:(q*math.sin(t),.010,12.+q*math.cos(t));yr_.quad([p(1.,t_),p(1.,u_),p(2.49,u_),p(2.49,t_)],k,.35,UP)
W.lathe([(.72,.2),(.72,.80),(.70,.86),(1.10,.86),(1.14,.92),(1.14,.99),(1.10,1.02),(.74,1.02),(.70,.98),(.69,.95)],(0,0,12.),lkit.STONE*1.03,.2,40);W.lathe([(.69,.95),(.69,.70)],(0,0,12.),col('#a8895f'),.2,40);W.lathe([(.69,.70),(.69,.2)],(0,0,12.),col('#6f5c4c'),.2,40);GL.lathe([(0,.35),(.71,.35)],(0,0,12.),col('#3f8f9c'),0.,32)
for s in(-1,1):pole(WD,(s*1.28,-.1,12.),(s*1.18,2.55,12.),.075)
pole(WD,(-1.45,2.50,12.),(1.45,2.50,12.),.07);WD.lathe([(0,-.05),(.2,-.05),(.16,0),(.2,.05),(0,.05)],(0,0,0),LOG,1.,4) if 0 else None;WD.tube([(0,2.45,12.),(0,1.55,12.)],.012,col('#cdb384'),1.,6);T_.lathe([(0,0),(.13,0),(.16,.26),(.15,.26),(0,.2)],(0,1.28,12.),COP,0.,18)
def palm(x,z,y=0.,h=6.2,seed=0,s=1.):          # 椰枣树：一圈圈鳞片的干，拱下来的羽叶，几串枣
    R=np.random.RandomState(seed);f=mesh('palm','leaf');lean=R.uniform(-.5,.5,2);top=np.array([x+lean[0],y+h,z+lean[1]]);n=int(h/.20);P=lambda t:np.array([x+lean[0]*t**2,y-.1+(h+.1)*t,z+lean[1]*t**2])
    for i in range(n):
        a,b=P(i/n),P((i+1)/n);r=(.23-.07*i/n)*s;WD.tube([a,b+UP*.02],[r*.86,r*1.10],vary(col('#a07850'),.07),1.,11)
    WD.lathe([(0,-.35),(.20*s,-.25),(.30*s,.05),(.2*s,.30),(0,.35)],top,col('#a98a55'),1.,14)
    nf=26
    for i in range(nf):
        a=i*2.399+R.uniform(-.15,.15);el=1.15-1.55*(i/nf)+R.uniform(-.1,.1);L=(3.0+.5*math.sin(i))*s;d=np.array([math.cos(a),0,math.sin(a)]);Q=[];p=top+UP*.15;v=d*math.cos(el)+UP*math.sin(el);m_=11
        for k in range(m_+1):Q.append(p.copy());p=p+v*L/m_;v=unit(v-UP*(.13+.012*k))
        WD.tube(Q,np.linspace(.035,.008,len(Q)),col('#a9b06a'),0.,5,False);g=vary(col('#86ac58') if i>nf*.35 else col('#a3c266'),.06)
        for k in range(1,m_):
            for sub in(0,.5):
                c=Q[k]*(1-sub)+Q[k+1]*sub;t=unit(Q[k+1]-Q[k]);sd=unit(np.cross(t,UP));l=(.70*math.sin(PI*min(1,(k+sub)/m_*.86+.13))+.06)*s
                for e in(-1,1):
                    tip=c+sd*e*l*.86+t*l*.55-UP*l*(.30+.2*R.rand());w=t*.045*s;nn=unit(np.cross(tip-c,t));nn=nn if nn[1]>0 else -nn;mm=(c+tip)/2+UP*.03;kk=g*R.uniform(.9,1.1)
                    f.tri([c-w,c+w,mm+w*1.1],nn,np.clip(kk,0,1),np.zeros((3,2)),0.);f.tri([c-w,mm+w*1.1,mm-w*1.1],nn,np.clip(kk,0,1),np.zeros((3,2)),0.);f.tri([mm-w*1.1,mm+w*1.1,tip],nn,np.clip(kk*1.05,0,1),np.zeros((3,2)),0.)
    for i in range(4):
        a=i*1.7+seed;q=top+np.array([math.cos(a)*.42,-.25,math.sin(a)*.42])*s
        for _ in range(38):o=R.normal(0,1,3)*[.09,.17,.09];c=q+o;f.tri([c+[-.03,0,0],c+[.03,0,0],c+[0,-.055,.01]],unit((math.cos(a),.2,math.sin(a))),col('#c9803a')*R.uniform(.85,1.1),np.zeros((3,2)),0.)
def pit(x,z,r=.95):          # 种树的圆石圈
    for t0,t1 in zip(np.linspace(0,2*PI,13),np.linspace(0,2*PI,13)[1:]):W.beam((x+r*math.cos(t0+.02),.09,z+r*math.sin(t0+.02)),(x+r*math.cos(t1-.02),.09,z+r*math.sin(t1-.02)),.24,.22,vary(lkit.STONE,.04),.2,.03)
    W.quad([(x-r*.7,.10,z-r*.7),(x+r*.7,.10,z-r*.7),(x+r*.7,.10,z+r*.7),(x-r*.7,.10,z+r*.7)],col('#a98256'),.2,UP);f=mesh('plants','leaf');leafblob(f,(x,.28,z),(.6,.18,.6),260,.08,LEAFG)
for x,z,h,s in((6.6,14.,6.4,1.),(-6.6,14.,5.6,.95),(27.6,9.,6.,1.),(-27.6,9.,6.6,1.)):pit(x,z);palm(x,z,0.05,h,int(x*3+z)%97,s)
for x in(4.6,-4.6):
    for z in(9.1,):pot(x if abs(x)>9 else x*1.0,z-.15,1.35) if 0 else None
for x,z,s in((2.55,8.6,1.35),(-2.55,8.6,1.35),(8.2,8.7,1.2),(-8.2,8.7,1.2),(14.62,13.55,1.),(-14.62,13.55,1.),(14.4,.35,1.),(-14.4,.35,1.)):pot(x,z,s)
for s in(-1,1):bench(T_,(s*8.25,10.9),0.,face=0) if 0 else None
for x in(-21.5,-12.7,13.0,21.5):bench(T_,(x,13.55),0.,face=1)
# ---- 上广场的宽台阶和坡道
sq=lambda x:.35*float(np.clip((x-26.)/12.,0,1));UPY=1.45;m=mesh('steps');nS=9;ru=.42;rS=UPY/nS;SZ0=17.;SW=10.
STQ=mesh('sstep')
for i in range(nS):
    n=9
    for j in range(n):a,b=-SW+2*SW*j/n,-SW+2*SW*(j+1)/n;STQ.box((b-a-.008,.12,ru+.05),((a+b)/2,rS*(i+1)-.06,SZ0+ru*(i+.5)),vary(SG*1.03,.035),.2,.015)
    STQ.box((2*SW,rS+.02,.03),(0,rS*(i+.5)-.05,SZ0+ru*i+.03),SG2,.2,0.);STQ.box((2*SW-.1,.006,.05),(0,rS*(i+1)+.002,SZ0+ru*i+.06),YELLOW*.97,0.,0.)
ZT=SZ0+ru*nS
for x in(-SW,-SW/3,SW/3,SW):m.tube([(x,.0,SZ0-.35),(x,.92,SZ0-.35),(x,UPY+.92,ZT-.1),(x,UPY+.92,ZT+.35),(x,UPY,ZT+.35)],.028,IR,0.,10)
def lowwall(a,b,o,top,foot=-.3,cap=True):
    masonry(m,a,b,top,lambda x,z:foot,o,.36,lkit.STONE2,(.6,1.1))
    if cap:
        L=math.dist(a,b);n=max(1,round(L/1.2));A_,B_=np.array(a),np.array(b)
        for i in range(n):p,q=A_+(B_-A_)*i/n,A_+(B_-A_)*(i+1)/n;m.beam((p[0],top(*p)+.05,p[1]),(q[0],top(*q)+.05,q[1]),.42,.18,vary(lkit.STONE,.04),.2,.03)
for x,s in((-SW-.2,-1),(SW+.2,1)):m.box((.4,UPY+.6,ru*nS+.3),(x,(UPY+.3)/2-.15,SZ0+ru*nS/2),lkit.STONE2,.2,.03)
RX0,RX1=SW+.6,35.6;RZ0,RZ1=17.2,19.4;RT_=RX1-2.4;ry=lambda x,z=0:float((UPY+sq(RT_))*np.clip((x-RX0-2.)/(RT_-RX0-2.),0,1)) if x<RT_ else UPY+sq(x)          # 坡道 1:12.5，下头 2 米是平的，从院子进来
q=np.array(sorted([*np.linspace(RX0,RX1,25),RX0+2.,RT_]))
for a,b in zip(q,q[1:]):
    for u,v in((RZ0,(RZ0+RZ1)/2),((RZ0+RZ1)/2,RZ1)):m.quad([(a+.004,ry(a)+.01,u+.004),(b-.004,ry(b)+.01,u+.004),(b-.004,ry(b)+.01,v-.004),(a+.004,ry(a)+.01,v-.004)],vary(SG,.05),.35,UP)
lowwall((RX0+2.,RZ0),(RX1,RZ0),(0,-1),lambda x,z:ry(x)+.02,-1.2,False);lowwall((RX0,RZ1+.1),(RT_,RZ1+.1),(0,-1),lambda x,z:UPY+sq(x)+.05);lowwall((RT_,RZ1+.1),(RX1,RZ1+.1),(0,-1),lambda x,z:UPY+sq(x)-.10,-.3,False)
for k_ in range(3):a=RT_+.8*k_;b=a+.8;m.quad([(a+.004,UPY+sq(a)+.005,RZ1+.004),(b-.004,UPY+sq(b)+.005,RZ1+.004),(b-.004,UPY+sq(b)+.005,RZ1+.25),(a+.004,UPY+sq(a)+.005,RZ1+.25)],vary(SG,.05),.35,UP)          # 坡道上头转上广场：平的，没有坎
irail(R_,[(RX0+2.05,float(ry(RX0+2.05)),RZ0+.1),(RX1-.1,float(ry(RX1-.1)),RZ0+.1)],1.0);irail(R_,[(RX0+.4,UPY+.14,RZ1+.1),(26.,UPY+.14,RZ1+.1),(RX1-2.4,UPY+sq(RX1-2.4)+.14,RZ1+.1)],1.05)
irail(R_,[(RX1-.1,float(ry(RX1)),RZ0+.1),(RX1-.1,float(ry(RX1)),RZ1+.3)],1.0)          # 坡道上头的尽头也要有栏杆，从北边转上广场
irail(R_,[(RX1-.1,float(ry(RX1))+.02,RZ1+.3),(37.9,UPY+sq(37.9)+.02,RZ1+.3)],1.0);lowwall((RX1,RZ1+.1),(38.,RZ1+.1),(0,-1),lambda x,z:UPY+sq(x)+.0,-.4,False);lowwall((RX1,RZ0-.1),(RX1,RZ1+.1),(1,0),lambda x,z:float(ry(RX1))+.0,-.4,False)          # 坡道尽头的墙
for j_ in range(3):
    for a_,b_ in((RX0-.42,RX0+.01),(RX1-.05,RX1+.21)):m.quad([(a_,.004,17.2+.733*j_),(b_,.004,17.2+.733*j_),(b_,.004,17.93+.733*j_),(a_,.004,17.93+.733*j_)],vary(SG,.05),.35,UP)          # 坡道两头跟墙之间的缝也铺满
for i_ in range(6):
    for j_ in range(3):a=RX1+.2+.8*i_;b=min(a+.8,40.);c_=17.2+.78*j_;m.quad([(a+.005,0.,c_+.005),(b-.005,0.,c_+.005),(b-.005,0.,c_+.775),(a+.005,0.,c_+.775)],vary(SG,.05),.35,UP)          # 墙角这一小块也铺石板，跟院子接平
m.quad([(RX1,UPY+sq(RX1)+.004,RZ1+.004),(38.,UPY+sq(38.)+.004,RZ1+.004),(38.,UPY+sq(38.)+.004,RZ1+.25),(RX1,UPY+sq(RX1)+.004,RZ1+.25)],SG,.35,UP)
lowwall((-30.,SZ0+.2),(-SW-.4,SZ0+.2),(0,-1),lambda x,z:UPY+.05);irail(R_,[(-30.,UPY+.14,SZ0+.25),(-SW-.5,UPY+.14,SZ0+.25)],1.05)
masonry(m,(-30.,.3),(-30.,SZ0+.3),lambda x,z:-.02,lambda x,z:-4.,(-1,0),.40,lkit.STONE2);irail(R_,[(-29.85,0,.2),(-29.85,0,SZ0)],1.10);irail(R_,[(39.85,0,.2),(39.85,0,19.35)],1.10)
lowwall((-34.45,SZ0+.2),(-30.,SZ0+.2),(0,-1),lambda x,z:UPY+.05,-3.5);irail(R_,[(-34.3,UPY+.14,SZ0+.25),(-30.,UPY+.14,SZ0+.25)],1.05)          # 厕所小屋和院子之间的一角：石板、石墙、栏杆都接上
for a_,b_,o_,t_,f_ in(((40.,.3),(40.,19.55),(1,0),lambda x,z:-.02,-2.),((38.,19.55),(40.,19.55),(0,1),lambda x,z:-.02,-2.),((38.,19.55),(38.,29.),(1,0),lambda x,z:UPY+sq(38.)-.02,-2.),((-40.5,29.),(38.,29.),(0,1),lambda x,z:UPY+sq(x)-.02,-1.),((-40.5,21.45),(-40.5,29.),(-1,0),lambda x,z:UPY-.02,-2.),((-40.5,21.45),(-39.6,21.45),(0,-1),lambda x,z:UPY-.02,-2.),((-39.6,17.4),(-39.6,21.45),(-1,0),lambda x,z:UPY+.02,-2.),((-39.6,17.4),(-34.4,17.4),(0,-1),lambda x,z:UPY+.02,-3.5)):masonry(m,a_,b_,t_,lambda x,z,f_=f_:f_,o_,.30,lkit.STONE2,(.6,1.1))          # 院子和广场四边往下的石墙：沙地没接到也不会悬空
for x0,x1,z0 in((-34.4,-SW-.4,SZ0+.35),(RX0-.2,RX1+2.,RZ1+.25)):
    for j in range(2 if z0>19 else 5):
        q=np.arange(x0-(j%2)*.4,x1,.8)
        for a in q:a_,b_=max(a,x0),min(a+.8,x1);b_-a_>.05 and m.quad([(a_+.004,UPY+sq(a_),z0+j*.8+.004),(b_-.004,UPY+sq(b_),z0+j*.8+.004),(b_-.004,UPY+sq(b_),min(z0+j*.8+.796,20.746 if z0<19 else 99)),(a_+.004,UPY+sq(a_),min(z0+j*.8+.796,20.746 if z0<19 else 99))],vary(SG,.05),.35,UP)
# 广场上的两个遮阳布棚，棚下长椅朝站房；棚边陶罐
n1={k:len(q.v) for k,q in M.items()}
for s_ in(-1,1):
    X=[s_*20.-6.,s_*20.,s_*20.+6.];X=[v-(1. if s_>0 else 0) for v in X];shade(X,26.7,1.5,.75)
    for q in mid(X):bench(T_,(q,26.9),0.,face=-1)
    for q in(X[0]-1.7,X[-1]+1.7):pot(q,26.7,1.35)
for x,h_ in((-8.6,6.3),(8.6,5.9),(-32.,5.6),(33.,6.2)):pit(x,26.9,1.15);palm(x,26.9,.05,h_,int(x*3+80)%97,1.)
for k,q in M.items():
    for i in range(n1.get(k,0),len(q.v)):q.v[i]=np.asarray(q.v[i])+[0,UPY+.0,0]
for z in(21.4,23.1,24.8,26.5,28.2):y_=UPY+sq(37.4);W.lathe([(0,0),(.17,0),(.17,.06),(.13,.10),(.12,.72),(.16,.78),(.14,.90),(.06,.97),(0,.98)],(37.4,y_,z),vary(lkit.STONE,.04),.2,18)          # 矮柱：车到这里为止
# 广场上的厕所小屋：地图的位置
def shift(names,dy):
    for k in names:
        for i in range(n0[k],len(M[k].v)):M[k].v[i]=np.asarray(M[k].v[i])+[0,dy,0]
CLR=False;n0={k:len(M[k].v) for k in('walls','wood','fglass')};block(-39.6,-34.4,17.4,21.4,2.75,N=[(1.3,.70,1.05,1.30,'win'),(3.9,.70,1.05,1.30,'win')],S=[(1.3,1.0,2.15,0,'pass'),(3.9,1.0,2.15,0,'pass')],par=.45);shift(n0,UPY)
WCB=[-37.,3.32,21.47]
WD.box((1.06,.34,.05),(-37.,3.32,21.43),col('#f4e8cc'),0.,.01)
# ---- 天桥：东头，三个月台都有楼梯和电梯。先照旧城车站的做法做在 +x 这边，再镜像到 -x
BASE_=set(M);_T=T_;_CG=CG;T_=mesh('bthings');CG=mesh('bx','clear')
exec(open('/tmp/t/oasbr.py').read())
NEW=[k for k in M if k not in BASE_ or k in('bridge',)]
for k in NEW:
    q=M[k]
    for i in range(len(q.v)):
        r=len(q.v[i])//3;ix=np.arange(len(q.v[i])).reshape(-1,3)[:,::-1].ravel();f=np.array([-1.,1,1]);q.v[i]=(np.asarray(q.v[i])*f)[ix];q.n[i]=(np.asarray(q.n[i])*f)[ix];q.c[i]=np.asarray(q.c[i])[ix];q.uv[i]=np.asarray(q.uv[i])[ix];q.kd[i]=np.asarray(q.kd[i])[ix] if np.ndim(q.kd[i]) else q.kd[i]
T_=_T
exec(open('/tmp/t/oaswc.py').read())
# ---- 轨道
exec(_f[_f.index("def track("):_f.index("track(0.,")])
TZ=(-8.,-20.4,-25.,-37.4)
for i,z in enumerate(TZ):track(z,-1.10,-78,78,1 if i<3 else 3)
Bc=col('#cdc3b6');t_=cut("for za,zb in((P2[1]-.05,P1[0]+.05)","# ---- 站房",_o);exec(t_)

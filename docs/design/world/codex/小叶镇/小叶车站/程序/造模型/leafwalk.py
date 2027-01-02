# 小叶车站 站房西边的人行道。x 往南，z 往西，高从西月台 65.10 算起
from scipy.interpolate import PchipInterpolator as _PI
_rz=[7052.1,7062.1,7072.1,7082,7092,7102,7112,7122,7132,7141.9,7151.9,7161.8,7171.7,7181.7];_rh=[71.6,71.4,71.2,71.0,70.7,70.4,70.1,69.7,69.3,68.9,68.4,68.0,67.4,66.8]
rd=_PI(np.array(_rz)-7115,np.array(_rh)-65.10)
_kx=[7056,7060,7064,7068,7072,7076,7080,7084,7088,7092,7096,7100,7104,7108,7112,7116,7120,7124,7128,7132,7136,7140,7144,7148,7152,7156,7160,7164]
_kv=[9293.60,9293.93,9294.20,9294.39,9294.50,9294.56,9294.55,9294.50,9294.37,9294.20,9293.99,9293.77,9293.53,9293.25,9293.02,9292.73,9292.44,9292.16,9291.87,9291.58,9291.28,9290.96,9290.64,9290.31,9289.95,9289.54,9289.09,9288.59]
zk0=_PI(np.array(_kx)-7115.,9333-np.array(_kv))          # 环镇路原来的路边线
_bp=_PI([-60,-26,-25.4,-22.6,-22,15,15.6,18.4,19,60],[0,0,.06,1.94,2,2,1.94,.06,0,0])          # 正门前凸出去 2 米：门口有 4 米宽，种得下树，过马路也短一点
zk=lambda x:zk0(x)+_bp(x)
TRX=(-11.6,-16.4,-21.2);TRZ=lambda x:float(zk(x))-.95          # 街树，游戏里种小叶镇的圆树
pv=lambda x:float(rd(x))+.13
W0,W1=-42.,42.;XA=9.6;XR=14.6;ZN=36.58;ZS=39.05;ZC0=12.4          # 挡墙从正门两边 9.6 米开始；斜道到 14.6 米；斑马线在 12.4
WP,WT,WF=col('#dccfb6'),STONE*1.02,STONE*1.03
Nn,Ns=8,10;NX0=-37.25;NX1=NX0-.32*(Nn-1);SX0=37.25;SX1=SX0+.32*(Ns-1)
def ys(x):          # 雨棚下面那一条
    a=abs(x);e=pv(-XA if x<0 else XA)
    return 5. if a>=XR else pv(x) if a<=XA else e+(5.-e)*(a-XA)/(XR-XA)
def yw1(x,z):          # 整片街边：靠路跟着路，靠门是 5.00，斑马线放低
    k=float(zk(x));y=pv(x)
    if abs(x)<8.3:
        t=np.clip((abs(x)-2.5)/5.7,0,1);T=5.+(pv(math.copysign(8.2,x))-5.)*t;w=np.clip((z-38.15)/max(k-.35-38.15,.3),0,1);y=T+(y-T)*w
    d=np.clip((2.8-abs(x-ZC0))/1.0,0,1);return float(y-.11*d*np.clip((z-(k-1.55))/1.35,0,1))
def pavs(nm,x0,x1,za,zb,yf,c,sx=.8,sz=.8,off=.5):          # 石板，边上跟着线收
    m=mesh(nm);n=max(1,round((x1-x0)/sx));X=np.linspace(x0,x1,n+1)
    for i in range(n):
        a,b=X[i],X[i+1];xm=(a+b)/2;nr=max(1,round((zb(xm)-za(xm))/sz));o=off*(i%2)
        for j in range(nr+(1 if o else 0)):
            t0,t1=max(0,(j-o)/nr),min(1,(j+1-o)/nr)
            if t1-t0<1e-6:continue
            g=.004;q=[]
            for x_,t,e in((a+g,t0,1),(b-g,t0,1),(b-g,t1,-1),(a+g,t1,-1)):z_=za(x_)+(zb(x_)-za(x_))*t+e*g;q.append((x_,yf(x_,z_),z_))
            m.quad(q,vary(c,.045),.4,UP)
        for j in range(6):
            q=[]
            for x_,t in((a,j/6),(b,j/6),(b,(j+1)/6),(a,(j+1)/6)):z_=za(x_)+(zb(x_)-za(x_))*t;q.append((x_,yf(x_,z_)-.035,z_))
            m.quad(q,c*.72,.4,UP)
zke=lambda x:float(zk(x))-.21
C_=lambda v:(lambda x:v)
for a,b,lo in((W0,NX1-.05,34.88),(NX1-.05,-XA,ZN+.30),(-XA,-8.02,35.02),(-8.02,8.02,37.88),(8.02,XA,35.02),(XA,SX1+.05,ZS),(SX1+.05,W1,37.0)):pavs('wkp',a,b,C_(lo),zke,yw1,WP)
ys_=lambda x,z:ys(x)
for a,b,lo,hi in((NX0,-XR,35.0,ZN),(-XR,-XA,35.0,ZN),(XA,XR,35.0,ZS-.3),(XR,SX0,35.0,ZS-.3)):pavs('wkp',a,b,C_(lo),C_(hi),ys_,WF,.8,.52 if a<0 else .75)
# 路边石
_xk=np.unique(np.r_[np.linspace(W0,W1,71),-26,-25.4,-22.6,-22,15,15.6,18.4,19])
for a,b in zip(_xk,_xk[1:]):
    p,q=[np.array([x,yw1(x,float(zk(x))-.1)-.13,float(zk(x))-.10]) for x in(a+.004,b-.004)];mesh('wkk').beam(p,q,.20,.30,vary(STONE,.03),.2,.022)
for a,b in zip(_xk,_xk[1:]):          # 路边石底下垫一条，斜着收的两头不会漏
    mesh('wkp').quad([(a,yw1(a,zke(a))-.055,zke(a)-.04),(b,yw1(b,zke(b))-.055,zke(b)-.04),(b,yw1(b,zke(b))-.055,float(zk(b))-.01),(a,yw1(a,zke(a))-.055,float(zk(a))-.01)],WP*.72,.4,UP)
# 挡土墙：跟站房石脚同一种石头
def swall(a,b,out,lo,hi,ref,th=.30,seed=3,row=.30):
    m=mesh('wkw');Rr=np.random.RandomState(seed);a,b=np.array(a,float),np.array(b,float);L=np.linalg.norm(b-a);d=(b-a)/L;o=np.array(out,float);P=lambda u,h,t:np.array([a[0]+d[0]*u+o[0]*t,h,a[1]+d[1]*u+o[1]*t]);k=max(1,round(L/.8));U=np.linspace(0,L,k+1);n3=np.array([o[0],0,o[1]])
    for u,w in zip(U,U[1:]):
        m.quad([P(u,lo(u)-.3,-.03),P(w,lo(w)-.3,-.03),P(w,hi(w),-.03),P(u,hi(u),-.03)],col('#8d7f74'),.2,n3)
    top,bot=max(hi(u) for u in U),min(lo(u) for u in U);r0=math.floor((bot-ref)/row);r1=math.ceil((top-ref)/row)
    for r in range(r0,r1+1):
        u=0.
        while u<L-1e-6:
            w=Rr.uniform(.44,.88);w=L-u if L-u-w<.34 else w;uc=u+w/2;h0=max(ref+r*row,lo(uc)-.26);h1=min(ref+(r+1)*row,hi(uc)-.01);c=np.clip(FOOT[Rr.randint(5)]*Rr.uniform(.95,1.05),0,1);t=Rr.uniform(0,.018)
            if h1-h0>.05:m.beam(P(u+.008,(h0+h1)/2,-.055+t),P(u+w-.008,(h0+h1)/2,-.055+t),.11,h1-h0-.016,c,.2,min(.024,(h1-h0)/4))
            u+=w
def cap(P,w=.42,h=.10):          # 压顶石，一块一块
    Rr=np.random.RandomState(7)
    for p,q in zip(P,P[1:]):
        p,q=np.array(p,float),np.array(q,float);L=np.linalg.norm(q-p);n=max(1,round(L/1.15))
        for i in range(n):e=(q-p)/L*.004;mesh('wkw').beam(p+(q-p)*i/n+e+UP*h/2,p+(q-p)*(i+1)/n-e+UP*h/2,w,h,np.clip(WT*Rr.uniform(.97,1.02),0,1),.2,.018)
def pts(f,x0,x1,z,st=2.):n=max(1,math.ceil(abs(x1-x0)/st));return[(x,f(x),z) for x in np.linspace(x0,x1,n+1)]
TN=NX1-.05;TS=SX1+.05          # 两头楼梯的外端
# 北边：街在上，雨棚在下，墙托着街
yn=lambda x:pv(x)
low=lambda x:ys(x) if x>NX0 else 5.
swall((TN,ZN),(-XA-.25,ZN),(0,-1),lambda u:low(TN+u),lambda u:yn(TN+u),5.,seed=3)
cap(pts(yn,TN,-XA-.25,ZN+.15));irail(mesh('wkr'),pts(lambda x:yn(x)+.10,TN+.02,-XA-.30,ZN+.15,3.8),h=1.06)
# 北头八级石阶
YN=pv(TN);rn=(YN-5.)/Nn
def steps(x0,d,z0,z1,y0,r,n,run=.32):
    for i in range(n-1):
        x=x0+d*run*i;y=y0+r*(i+1);k=max(2,round((z1-z0)/.72))
        for j in range(k):a,b=z0+(z1-z0)*j/k+.003,z0+(z1-z0)*(j+1)/k-.003;mesh('wkp').box((run+.03,abs(r)+.05,b-a),(x+d*(run/2-.015),y-(abs(r)+.05)/2,(a+b)/2),vary(WT,.03),.25,.014)
steps(NX0,-1,34.88,ZN-.02,5.,rn,Nn)
pavs('wkp',TN,NX0-.32*(Nn-1)+.0,C_(34.98),C_(ZN),lambda x,z:YN,WT) if TN<NX1-.2 else None
def hand(x0,y0,x1,y1,z,d):          # 楼梯扶手，两头各伸平 0.3
    m=mesh('wkr');h=.92;P=[(x0-d*.3,y0+h,z),(x0,y0+h,z),(x1,y1+h,z),(x1+d*.3,y1+h,z)]
    for p,q in zip(P,P[1:]):m.beam(p,q,.060,.042,RAIL,1.05,.016);m.beam(np.array(p)-UP*.032,np.array(q)-UP*.032,.036,.016,IR,0.,.003)
    for p in(P[0],P[-1]):m.lathe([(0,-.045),(.03,-.035),(.042,0),(.03,.035),(0,.045)],np.array(p)-UP*.004,RAIL,1.05,10)
    for t in np.linspace(0,1,4):x=x0+(x1-x0)*t;y=y0+(y1-y0)*t;m.lathe([(0,0),(.055,0),(.055,.03),(.03,.06),(0,.06)],(x,y-.02,z),IR2,0.,10);m.tube([(x,y-.02,z),(x,y+h-.03,z)],.022,IR,0.,10,False)
hand(NX0,5.,NX1,YN,35.42,-1)
# 石阶靠站内一边的矮墙和北头
ZI=34.84
swall((NX0+.1,ZI-.30),(W0,ZI-.30),(0,-1),lambda u:4.9,lambda u:YN if NX0+.1-u<NX1 else 5.+(YN-5.)*(u-.1)/(NX0-NX1),5.,seed=5)
yi_=lambda x:YN if x<NX1 else 5.+(YN-5.)*max(0,(NX0-x))/(NX0-NX1)
cap([(NX0+.1,5.,ZI-.13),(NX0,5.,ZI-.13),(NX1,YN,ZI-.13),(W0,pv(W0),ZI-.13)]);irail(mesh('wkr'),[(NX0+.02,5.1,ZI-.13),(NX1,YN+.10,ZI-.13),(W0+.50,pv(W0)+.10,ZI-.13)],h=1.06)
swall((W0+.03,ZI-.33),(W0+.03,ZI+.10),(-1,0),lambda u:4.9,lambda u:pv(W0),5.,seed=14)
# 南边：雨棚在上，街在下
swall((XA+.25,ZS),(TS,ZS),(0,1),lambda u:pv(XA+.25+u),lambda u:5. if XA+.25+u<SX0 and XA+.25+u>XR else ys(XA+.25+u) if XA+.25+u<SX0 else 5.+(pv(TS)-5.)*min(1,(XA+.25+u-SX0)/(SX1-SX0)),5.,seed=4)
YS=pv(TS);ysc=lambda x:ys(x) if x<=SX0 else 5.+(YS-5.)*min(1,(x-SX0)/(SX1-SX0))
cap(pts(ysc,XA+.25,SX0,ZS-.15)+[(SX1,YS,ZS-.15)]);irail(mesh('wkr'),[(p[0],p[1]+.10,p[2]) for p in pts(ysc,XA+.30,SX0,ZS-.15,4.6)]+[(SX1,YS+.10,ZS-.15)],h=1.06)
rs=(YS-5.)/Ns
ZJ=37.0
for i in range(Ns-1):          # 南头十级石阶往下
    x=SX0+.32*i;y=5.+rs*(i+1)
    for j in range(3):a,b=ZJ+(ZS-.32-ZJ)*j/3+.003,ZJ+(ZS-.32-ZJ)*(j+1)/3-.003;mesh('wkp').box((.35,.24,b-a),(x+.145,y-.12,(a+b)/2),vary(WT,.03),.25,.014)
mesh('wkp').box((.34,.22,ZS-.32-ZJ),(SX0-.17,5.-.11,(ZJ+ZS-.32)/2),WT,.25,.014)
hand(SX0,5.,SX1,YS,ZJ+.42,1)
# 石阶里边的挡墙，拐过来挡住草坡
swall((SX0-.1,ZJ-.0),(W1,ZJ-.0),(0,1),lambda u:ysc(SX0-.1+u)-.1,lambda u:5.,5.,seed=6);swall((W1-.0,ZJ-.1),(W1,ZS+.5),(-1,0),lambda u:YS-.1,lambda u:5.-(5.-YS-.25)*u/(ZS+.6-ZJ),5.,seed=8)
cap([(SX0-.1,5.,ZJ-.17),(W1+.20,5.,ZJ-.17)]);cap([(W1+.17,5.,ZJ+.04),(W1+.17,YS+.25,ZS+.5)]);irail(mesh('wkr'),[(SX0-.05,5.1,ZJ-.17),(W1+.17,5.1,ZJ-.17)],h=1.06);irail(mesh('wkr'),[(W1+.17,5.1,ZJ-.17),(W1+.17,YS+.45,ZS+.20)],h=1.06,first=False)
swall((W1+.34,ZS+.5),(W1+.34,ZJ-.38),(1,0),lambda u:YS-.62,lambda u:YS+.25+(5.-YS-.25)*min(1,u/(ZS+.46-ZJ)),5.,seed=15);swall((W1+.34,ZS+.48),(W1,ZS+.48),(0,1),lambda u:YS-.62,lambda u:YS+.25,5.,seed=16)
swall((SX0,35.0),(SX0,ZJ-.05),(1,0),lambda u:4.7,lambda u:5.,5.,seed=9);cap([(SX0-.15,5.,35.02),(SX0-.15,5.,ZJ-.33)]);irail(mesh('wkr'),[(SX0-.15,5.1,35.1),(SX0-.15,5.1,ZJ-.2)],h=1.06)
# 墙头的石墩，上面一盏小灯笼
def pier(x,z,y0,y1):
    m=mesh('wkw');H=y1-y0;m.box((.44,H+.3,.44),(x,y0+H/2-.15,z),col('#8d7f74'),.2,.02);n=max(2,round(H/.3))
    for i in range(n):
        h=y0+H*(i+.5)/n
        for s in(-1,1):
            c=np.clip(FOOT[(i*2+s)%5],0,1);m.box((.52 if i%2 else .46,H/n-.014,.10),(x,h,z+s*.21),c,.2,.02);m.box((.10,H/n-.014,.46 if i%2 else .52),(x+s*.21,h,z),c,.2,.02)
    m.box((.64,.10,.64),(x,y1+.05,z),WT,.2,.022);m.box((.46,.06,.46),(x,y1+.13,z),WT,.2,.018)
    c=(x,y1+.16,z);f=mesh('wkr');g=mesh('glow')
    f.lathe([(0,0),(.11,0),(.11,.03),(.05,.06),(.05,.10),(.13,.13),(.13,.155),(0,.155)],c,IR2,0.,6);g.lathe([(.085,.16),(.125,.44),(0,.44)],c,col('#fff0cf'),0.,6);f.lathe([(.165,.44),(.175,.47),(.10,.55),(.04,.60),(.03,.64),(.045,.665),(.02,.70),(0,.71)],c,IR2,0.,6);f.lathe([(0,.44),(.165,.44)],c,IR2,0.,6)
    for i in range(6):a=i*PI/3;f.tube([(c[0]+math.cos(a)*.092,c[1]+.15,c[2]+math.sin(a)*.092),(c[0]+math.cos(a)*.14,c[1]+.45,c[2]+math.sin(a)*.14)],.008,IR,0.,5,False)
for x,z in((-XA,ZN+.15),(XA,ZS-.15)):pier(x,z,pv(x),pv(x)+.98)
PIERS=[(-XA,ZN+.15,pv(-XA)),(XA,ZS-.15,pv(XA)),(W1+.17,ZS+.42,YS-.05),(W1+.17,ZJ-.17,5.0),(W0+.27,ZI-.13,pv(W0)-.05)]
for x,z,y in PIERS[2:]:pier(x,z,y,y+1.0);mesh('wkw').box((.50,y-min(y-1.5,YS-.62),.50),(x,(y+min(y-1.5,YS-.62))/2-.01,z),FOOT[1],.2,.022)
# 墙上的壁灯，照雨棚下面
for x in(-33.15,-22.65,-12.2,12.2,22.65,33.1):wlamp(mesh('glow'),mesh('wkr'),x,7.12,HZ1+.01,1)
# 南半边头两根柱子下面垫石头，正门山墙脚补一层石头
for x in np.linspace(9.1,36.5,7)[:2]:
    if ys(x)<4.99:mesh('wkw').box((.36,5.-ys(x)+.04,.36),(x,(5.+ys(x))/2-.0,HZ1+3.4),STONE,.2,.022)
def under(a,b,out,lo):swall(a,b,out,lo,lambda u:5.,5.,seed=12,row=.31)
under((2.44,Z2+.045),(8.05,Z2+.045),(0,1),lambda u:yw1(2.44+u,Z2+.1));under((8.045,Z2+.05),(8.045,HZ1),(1,0),lambda u:pv(8.1));under((8.,HZ1+.045),(XR,HZ1+.045),(0,1),lambda u:ys(8.+u))
# 墙脚一条花畦
BX=(20.,35.6)
n_=13
for i in range(n_):
    a,b=BX[0]+(BX[1]-BX[0])*i/n_,BX[0]+(BX[1]-BX[0])*(i+1)/n_;mesh('wkk').beam((a+.004,pv(a)+.05,ZS+.62),(b-.004,pv(b)+.05,ZS+.62),.11,.22,vary(STONE,.03),.2,.02);mesh('wkk').quad([(a,pv(a)+.10,ZS),(b,pv(b)+.10,ZS),(b,pv(b)+.10,ZS+.57),(a,pv(a)+.10,ZS+.57)],col('#8c6f55'),.2,UP)
for x in BX:mesh('wkk').box((.12,.24,.66),(x,pv(x)+.05,ZS+.33),STONE,.2,.02)
Rb=np.random.RandomState(31);x=BX[0]+.35
while x<BX[1]-.25:
    h=Rb.uniform(.20,.38);leafblob(mesh('wkpl','leaf'),(x,pv(x)+.10+h*.8,ZS+.30),(.28,h,.23),int(70+120*h),.072)
    if Rb.rand()<.75:leafblob(mesh('wkpl','leaf'),(x+Rb.uniform(-.1,.1),pv(x)+.13+h*1.2,ZS+.34),(.22,.13,.18),18,.042,FLO)
    x+=Rb.uniform(.36,.55)
# 树坑：四条石边，里面是土
for x in TRX:
    z=TRZ(x);y=max(yw1(x+i,z+j) for i in(-.55,.55) for j in(-.55,.55))+.03;m=mesh('wkk')
    for s_ in(-1,1):m.box((1.16,.16,.11),(x,y-.05,z+s_*.525),STONE,.2,.016);m.box((.11,.16,.94),(x+s_*.525,y-.05,z),STONE,.2,.016)
    m.quad([(x-.48,y-.01,z-.48),(x+.48,y-.01,z-.48),(x+.48,y-.01,z+.48),(x-.48,y-.01,z+.48)],col('#8c6f55'),.2,UP);leafblob(mesh('wkpl','leaf'),(x-.22,y+.07,z+.18),(.20,.12,.18),40,.055);leafblob(mesh('wkpl','leaf'),(x+.2,y+.07,z-.2),(.22,.12,.2),44,.055)
# 盲道
TY=col('#e9c766');_tz=_PI([-42,-38,-30,-20,-15,-12.5,-9,-4,0,5,9,13,20,30,42],[float(zk(-42))-.85,float(zk(-38))-.85,float(zk(-30))-.85,37.95,37.95,37.8,37.85,38.75,39.1,39.45,39.9,40.25,float(zk(20))-.95,float(zk(30))-1.1,float(zk(42))-1.2])
def ttile(p,d,dot=False):          # 30 厘米一块，条或者点
    m=mesh('wkt');up=.014 if .9<abs(p[0]-ZC0)<3.4 else 0.;d=np.array(d,float);d/=np.linalg.norm(d);s=np.array([-d[1],d[0]]);P=lambda a,b,h:(p[0]+d[0]*a+s[0]*b,yw1(p[0]+d[0]*a+s[0]*b,p[1]+d[1]*a+s[1]*b)+h+up,p[1]+d[1]*a+s[1]*b);c=vary(TY,.03)
    m.quad([P(-.147,-.147,.006),P(.147,-.147,.006),P(.147,.147,.006),P(-.147,.147,.006)],c,.3,UP)
    if dot:
        for i in range(4):
            for j in range(4):a,b=-.108+.072*i,-.108+.072*j;m.lathe([(.024,0),(.017,.006),(0,.006)],P(a,b,.005),c*1.04,.3,7)
    else:
        for b in(-.105,-.035,.035,.105):m.quad([P(-.13,b-.016,.011),P(.13,b-.016,.011),P(.13,b+.016,.011),P(-.13,b+.016,.011)],np.clip(c*1.05,0,1),.3,UP)
_x=W0+.15
while _x<W1:
    if all(abs(_x-q)>.16 for q in(0.,ZC0)):ttile((_x,float(_tz(_x))),(1,float(_tz(_x+.1)-_tz(_x-.1))/.2))
    _x+=.30/math.hypot(1,float(_tz(_x+.1)-_tz(_x-.1))/.2)
ttile((0,float(_tz(0))),(1,0),True);ttile((ZC0,float(_tz(ZC0))),(1,0),True)
for z in np.arange(float(_tz(0))-.3,38.3,-.3):ttile((0,z),(0,1),z<38.6)
for z in np.arange(float(_tz(ZC0))+.3,float(zk(ZC0))-.3,.3):ttile((ZC0,z),(0,1))
for i in range(-5,6):ttile((ZC0+.3*i,float(zk(ZC0+.3*i))-.38),(1,0),True)
# 下沉那一条的雨水篦子
for x in np.arange(-35,-15,6.):
    m=mesh('wkr');m.box((.9,.012,.16),(x,5.003,ZN-.17),col('#3a4a44'),0.,.0);[m.box((.02,.02,.15),(x-.41+i*.0745,5.008,ZN-.17),IR2,0.,.003) for i in range(12)]
# 拍照用的路面，不进交付的场景
TEST=[]
def tq(q,c):TEST.append([[round(-z,3),round(float(y),3),round(float(x),3)] for x,y,z in q]+[c])
K=lambda x:float(zk0(np.clip(x,-59,49)))+((x-49)*.13 if x>49 else 0);R_=lambda x:float(rd(np.clip(x,-62.9,66.7)))
_w=[*np.linspace(-90,W0,17),*np.linspace(W0,W1,43)[1:],*np.linspace(W1,70,11)[1:]]
for a,b in zip(_w,_w[1:]):
    tq([(a,R_(a),K(a)-.02),(b,R_(b),K(b)-.02),(b,R_(b),K(b)+13),(a,R_(a),K(a)+13)],'#a3a5b1')
    tq([(a,R_(a)+.13,K(a)+13),(b,R_(b)+.13,K(b)+13),(b,R_(b)+.13,K(b)+40),(a,R_(a)+.13,K(a)+40)],'#9fbf6e')
    if b<=W0+.01 or a>=W1-.01:tq([(a,R_(a)+.13,K(a)-3),(b,R_(b)+.13,K(b)-3),(b,R_(b)+.13,K(b)),(a,R_(a)+.13,K(a))],'#d6c9ae')
    if a>=W1-.1:tq([(x_,y_,z_) for x_,y_,z_ in((a,R_(a)+.13,K(a)-3),(b,R_(b)+.13,K(b)-3),(b,max(R_(b)+.13,4.9-.13*(b-42)),36.85),(a,max(R_(a)+.13,4.9-.13*(a-42)),36.85))],'#9fbf6e')
    if b<=W0+.1:tq([(a,R_(a)+.13,K(a)-3),(b,R_(b)+.13,K(b)-3),(b,4.96,32),(a,4.96,32)],'#9fbf6e')
for i in range(11):z_=float(zk(ZC0))+.35+i*.95;tq([(x_,R_(x_)+.012,z__) for x_,z__ in((ZC0-2,z_),(ZC0+2,z_),(ZC0+2,z_+.48),(ZC0-2,z_+.48))],'#ecebec')
for i in range(-22,18):
    a=i*4.;b=a+2.
    if abs(a+1-ZC0)>4:tq([(a,R_(a)+.012,K(a)+6.4),(b,R_(b)+.012,K(b)+6.4),(b,R_(b)+.012,K(b)+6.55),(a,R_(a)+.012,K(a)+6.55)],'#e6e5e8')
tq([(W0,4.96,21.97),(NX0+.2,4.96,21.97),(NX0+.2,4.96,34.6),(W0,4.96,34.6)],'#9fbf6e');tq([(-90,4.96,21.97),(W0,4.96,21.97),(W0,4.96,32),(-90,4.96,32)],'#9fbf6e')
tq([(37,4.96,21.97),(W1,4.9,21.97),(W1,4.9,36.8),(37,4.96,36.8)],'#9fbf6e');[tq([(a,4.9-.13*(a-42),21.97),(b,4.9-.13*(b-42),21.97),(b,max(R_(b)+.13,4.9-.13*(b-42)),36.85),(a,max(R_(a)+.13,4.9-.13*(a-42)),36.85)],'#9fbf6e') for a,b in zip(_w,_w[1:]) if a>=W1-.1]
import json as _js;_js.dump([[round(-TRZ(x),2),round(x,2),round(yw1(x,TRZ(x)),3)] for x in TRX],open('/tmp/t/walk_trees.json','w'));_js.dump(TEST,open('/tmp/t/walk_test.json','w'))
print('人行道',dict(北头级数=Nn,每级=round(rn,3),南头级数=Ns,每级南=round(-rs,3),北端=round(YN,2),南端=round(YS,2)))

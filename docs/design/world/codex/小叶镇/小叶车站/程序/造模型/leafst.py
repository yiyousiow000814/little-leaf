# 小叶车站细模型：python3 leafst.py -> leaf.npz。x 沿轨道往南，z 往西（站房那边）为正，y=0 是海拔 65.10
import json,math,numpy as np
from lkit import *
import lkit
exec(open('/tmp/t/calm.py').read());CALM['块差']=.75;lkit.LIFT['gap']=2.6;lkit.LSM.update(STEEL=col('#c3cfd0'),MIR2=1)
_f=open('/tmp/t/forin.py').read();exec(_f[_f.index('class Loc'):_f.index('def ring(')]);from soft import puff
SIGN3=[];RB=col('#b58352');WC_=col('#f6efdf');MT_=col('#c3cfd0');SC_=col('#1f2f2b')          # RB：屋架，比天花木板深；WC_：候车厅天花和梁同一个白
pe=[q for q in json.load(open('/tmp/x2/pe.json'))['月台边'] if q['站']=='小叶车站'];edges={}
def ln(i,l):
    b=np.array([q['边'] for q in pe if q['月台']==i and l in q['线']][0]);b=b[np.argsort(b[:,1])];return lambda x:np.interp(x+7115,b[:,1],9333-b[:,0])
zW,zI,zE,zF=ln(29,''),ln(30,'小叶线'),ln(30,'旧城线'),ln(31,'')
KZ=[-60,-20.9,-6.65,6.1,9.9,16.5,60]
def warp(v):
    x=v[:,0];z=v[:,2];T=np.stack([np.full(len(x),-60.),zF(x),zE(x),zI(x),zW(x),np.full(len(x),16.5),np.full(len(x),60.)],1);i=np.clip(np.searchsorted(KZ,z)-1,0,5);K=np.array(KZ);t=(z-K[i])/(K[i+1]-K[i]);r=np.arange(len(x));o=v.copy();o[:,2]=T[r,i]*(1-t)+T[r,i+1]*t;return o
Wx0,Wx1=-54.4,65.7;Ix0,Ix1=-54.4,89.
B5=5.0;BX0,BX1=-13.1,1.1
yw=lambda x,z:0.
yi=lambda x,z:.30*np.clip((6.1-z)/12.75,0,1)
yf=lambda x,z:.30
DOT=mesh('dots','dots')
def plat(tag,x0,x1,z0,z1,edge_,y,xs):          # edge_: [(z, 轨道在哪一边 +1/-1)]
    for a,b in zip(xs,xs[1:]):
        m=mesh(tag);lo,hi=z0,z1
        for ze,s in edge_:
            coping(m,a,b,ze,s,y);z=ze-s*.555;tactile(m,DOT,a,b,z-s*.10,z-s*.40,y,-s)
            for u,v,k in((0,.10,.90),(.40,.46,.84)):q=sorted((z-s*u,z-s*v));m.quad([(a,y(a,q[0]),q[0]),(a,y(a,q[1]),q[1]),(b,y(b,q[1]),q[1]),(b,y(b,q[0]),q[0])],STONE*k,.4,UP)
            masonry(m,(a,ze-s*.13),(b,ze-s*.13),lambda x,z:y(x,z)-.15,lambda x,z:-1.62,(0,s),.33)
            if s>0:hi=z-.46
            else:lo=z+.46
        paving(m,a,b,lo,hi,y,.62)
plat('west',Wx0,Wx1,9.9,22.0,[(9.9,-1)],yw,np.linspace(Wx0,Wx1,6))
plat('island',Ix0,Ix1,-6.65,6.1,[(6.1,1),(-6.65,-1)],yi,np.linspace(Ix0,Ix1,7))
plat('freight',-40,40,-32.7,-20.9,[(-20.9,1)],yf,np.linspace(-40,40,5))
for tag,x0,x1,za,zb,y in(('west',Wx0,Wx1,9.9,21.5,yw),('island',Ix0,Ix1,-6.65,6.1,yi),('freight',-40,40,-32.7,-20.9,yf)):
    for x,s in((x0,-1),(x1,1)):masonry(mesh(tag),(x,za+.1),(x,zb-.1),lambda X,z,y=y:y(X,z)-.012,lambda X,z:-2.3,(s,0));mesh(tag).beam((x+s*.0-s*.16,y(x,za)+.06,za+(2.7 if za==9.9 else 2.7 if tag=='island' else .2)),(x-s*.16,y(x,zb)+.06,zb-(2.7 if tag!='west' else 0)),.32,.14,STONE,.2,.02)
R_=mesh('rail')
def gate(x,z0,z1,y,m=None):
    a,b=np.array([x,y(x,z0),z0]),np.array([x,y(x,z1),z1]);m=m or R_
    for h in(.16,1.02):m.beam(a+UP*h,b+UP*h,.03,.04,IR,0.,.005)
    for i in range(9):p=a+(b-a)*i/8;m.box((.018,.88,.018),p+UP*.59,IR,0.,.003)
    m.box((.02,.20,.40),(a+b)/2+UP*.74,YELLOW,0.,.004)
P3=lambda x,z,y:(x,y(x,z)+.13,z)
for x in(Wx0+.16,Wx1-.16):irail(R_,[P3(x,21.4,yw),P3(x,12.6,yw)]);gate(x,12.5,11.5,yw)
for x in(Ix0+.16,Ix1-.16):irail(R_,[P3(x,-3.95,yi),P3(x,3.4,yi)]);gate(x,-4.05,-5.05,yi);gate(x,3.5,4.5,yi)
irail(R_,[P3(Wx1-.16,21.4,yw),P3(Wx1-.16,21.4,yw)]) if 0 else None
# 挡土墙
wt=lambda x:float(np.interp(x,[-60,38,50,62,90],[4.98,4.98,3.55,2.2,1.4]))
awall(-59.8,Wx1+3,22.0,wt)
irail(R_,[(-59.6,4.99,21.95),(-37.4,4.99,21.95)],h=1.12);irail(R_,[(37.4,4.99,21.95),(38,4.99,21.95),(50,wt(50),21.95),(62,wt(62),21.95),(68.4,wt(68.4),21.95)],h=1.12)
wp=lambda s,h,q=0.:np.array([s,h,21.68-q])
for a,b,n,sd in((-57,-49,2600,3),(-46,-39.5,1500,5),(39,47,2200,8),(52,60,1100,9)):ivy(mesh('wall'),wp,a,b,0.,min(wt(a),wt(b))+.05,int(n*2.6),(0,0,-1),sd)
def pend(g,m,p,top,r=.30):          # 吊灯：绿搪瓷罩、奶白灯泡
    p=np.array(p,float);m.tube([p+UP*.24,(p[0],top,p[2])],.014,IR,0.,8);m.lathe([(.03,.34),(.06,.30),(.07,.22),(r*.55,.16),(r*.92,.05),(r,.0),(r*.97,-.012),(r*.90,.03),(.0,.10)],p,IR2,0.,24);m.lathe([(r*.96,.006),(r*.90,.036),(.07,.15),(0,.15)],p,CREAM,0.,24);g.lathe([(0,-.13),(.07,-.115),(.115,-.06),(.125,0.),(.09,.07),(.04,.10)],p,col('#fff0cf'),0.,16)
# 雨棚：两个月台同一种
cW,cI=14.7,-.28
XN=[-44.6+5.6*i for i in range(6)];XSW=[3.4+5.6*i for i in range(6)];XSI=[14.4+5.6*i for i in range(4)]
gcanopy('wcanN',XN,cW,2.0,0.);gcanopy('wcanS',XSW,cW,2.0,0.);gcanopy('icanN',XN,cI,2.0,.15);gcanopy('icanS',XSI,cI,2.0,.15)
T_=mesh('things');mid=lambda X:[(a+b)/2 for a,b in zip(X,X[1:])]
for X_,z_,b_ in((XN,cW,0.),(XSW,cW,0.),(XN,cI,.15),(XSI,cI,.15)):          # 棚下的吊灯，每道横梁一盏，离地 2.7 米
    for x in X_:pend(mesh('glow','paper'),T_,(x,b_+2.84,z_),b_+3.42,.24)
BEN=[]
for i,x in enumerate(mid(XN)):
    if i%2==0:bench(T_,(x,cW+.30),0.,face=-1);bench(T_,(x,cI),yi(x,cI));BEN.append(x)
for i,x in enumerate(mid(XSW)):
    if i%2==1:bench(T_,(x,cW+.30),0.,face=-1)
for i,x in enumerate(mid(XSI)):
    if i%2==0:bench(T_,(x,cI),yi(x,cI))
SIGNS=[];CLOCKS=[]
def sign(x,z,y,h=2.42):       # 挂在雨棚下的站名牌，前后都看得到
    c=np.array([x,y+h,z]);T_.box((2.1,.46,.05),c,WHITE,0.,.012);T_.box((2.2,.05,.075),c+UP*.25,IR,0.,.01);T_.box((2.2,.05,.075),c-UP*.25,IR,0.,.01);[T_.box((.05,.55,.075),c+[s*1.08,0,0],IR,0.,.01) for s in(-1,1)];[T_.tube([c+[s*.8,.27,0],c+[s*.8,1.2,0]],.014,IR,0.,8) for s in(-1,1)]
    for s in(-1,1):T_.box((2.02,.035,.004),c+[0,-.155,s*.027],col('#8dbb74'),0.,0.);SIGNS.append([x,float(y+h),z+s*.03,s])
for x,z,y in((mid(XN)[1],cW,0.),(mid(XN)[3],cI,yi(0,cI)),(mid(XSW)[2],cW,0.),(mid(XSI)[1],cI,yi(0,cI)),(mid(XN)[3]+0,cW,0.)):sign(x,z,y)
def clk(x,z,h):              # 两面钟，挂着，一圈铁叶
    m=T_;m.tube([(x,h+.30,z),(x,h+1.1,z)],.022,IR,0.,8);A=np.linspace(0,2*PI,33)
    for s in(-1,1):
        c=np.array([x+s*.075,h,z]);R=[c+[0,math.sin(t)*.27,math.cos(t)*.27] for t in A]
        for a,b in zip(R,R[1:]):mesh('clockface').tri([c,a,b],(s,0,0),col('#fffaf0'),np.zeros((3,2)),0.)
        for k in range(12):t=k*PI/6;u=np.array([0,math.sin(t),math.cos(t)]);m.beam(c+u*.205+[s*.004,0,0],c+u*.245+[s*.004,0,0],.016 if k%3 else .028,.006,col('#4c5a55'),0.,0.,up=(1,0,0))
    q=np.array([[x,h+math.sin(t)*.295,z+math.cos(t)*.295] for t in A]);N=np.array([[0,math.sin(t),math.cos(t)] for t in A]);X=np.array([1.,0,0])
    m.strip([q-X*.09,q+X*.09],IR,0.,[N,N]);[m.strip([q+X*s*.09,q+X*s*.09-N*.035],IR,0.,[np.tile(s*X,(33,1))]*2) for s in(-1,1)]
    CLOCKS.append([x,h,z])
clk(XN[4],cW-1.0,2.62);clk(XSW[1],cW-1.0,2.62);clk(XN[4],cI,2.75);clk(XSI[1],cI,2.75)
# 花：柱子旁边的木桶，不是每根都有
for x,z,y in((XN[1],cW+2.75,0),(XN[3],cW+2.75,0),(XSW[3],cW+2.75,0),(XN[0],cI-2.0-.62,.2),(XN[2],cI+2.62,.1)):
    if z>5:planter(T_,x,y,z)
for x in(-54.6,-49.4,39.0,44.2,49.4,54.6):planter(T_,x,0.,20.75,1.12)
for x in(-52.6,-48.2):planter(T_,x,.15,-.28+(1.6 if x<-50 else -1.6),1.0)
# 天桥厅：绿铁架、玻璃墙、玻璃拱顶
m=mesh('hallb');g=mesh('hallb_clear','clear');Z0,Z1=-23.2,21.9
m.box((BX1-BX0,.16,Z1-Z0),((BX0+BX1)/2,B5-.08,(Z0+Z1)/2),col('#d9b78c'),1.3+.16,.0)
m.box((BX1-BX0-.3,.08,Z1-Z0),((BX0+BX1)/2,B5-.24,(Z0+Z1)/2),col('#e9ddc4'),1.3+.15,.0)
ZC=[19.4,12.2,4.6,-.28,-5.2,-13.6,-21.2]
for x in(BX0+.2,BX1-.2):
    m.beam((x,B5-.42,Z0),(x,B5-.42,Z1),.20,.62,IR,0.,.012);[m.beam((x,B5-h,Z0),(x,B5-h,Z1),.30,.05,IR2,0.,.008) for h in(.72,.12)]
    k=round((Z1-Z0)/1.1);s=1 if x>-6 else -1
    for i in range(k):z=Z0+(Z1-Z0)*(i+.5)/k;m.beam((x+s*.11,B5-.68,z),(x+s*.11,B5-.16,z),.05,.04,IR2,0.,.004,up=(0,0,1))
for z in np.linspace(Z0+.2,Z1-.2,23):m.beam((BX0+.2,B5-.45,z),(BX1-.2,B5-.45,z),.12,.34,IR2,0.,.008)
for z in ZC[1:]:
    for x in(BX0+.2,-6.,BX1-.2):
        if x==-6. and z in(-.28,):continue
        b=0. if z>5 else float(yi(x,z)) if z>-7 else -2. if z>-14 else .3
        if z in(-.28,) or (z>18):continue
        column(m,(x,b,z),B5-.62,.15)
        for s in(-1,1):curl(m,x,z,B5-.62,s,1.35,1.1,.07)
EV=B5+3.8;RS=1.65;nz=round((Z1-Z0)/2.2);zs=np.linspace(Z0,Z1,nz+1)
OPS={1:[(18.3,21.3),(-1.78,1.22)],-1:[(18.45,20.55),(-1.33,.77)]}
for x,s in((BX0+.12,-1),(BX1-.12,1)):
    for a,b in zip(zs,zs[1:]):
        op=[o for o in OPS[s] if o[0]<b-.3 and o[1]>a+.3]
        if op:g.quad([(x,B5+2.55,a),(x,B5+2.55,b),(x,EV,b),(x,EV,a)],LGLASS,0.,(s,0,0));continue
        for o in(0,1):m.quad([(x+s*(.05-o*.1),B5,a),(x+s*(.05-o*.1),B5,b),(x+s*(.05-o*.1),B5+.7,b),(x+s*(.05-o*.1),B5+.7,a)],CREAM,1.3+.2,(s*(1-2*o),0,0),grain=UP)
        g.quad([(x,B5+.7,a),(x,B5+.7,b),(x,EV,b),(x,EV,a)],LGLASS,0.,(s,0,0))
        m.beam((x+s*.03,B5+.70,a),(x+s*.03,B5+.70,b),.18,.07,IR,0.,.01)
        for q in(1/3,2/3):m.beam((x,B5+.7,a+(b-a)*q),(x,EV,a+(b-a)*q),.045,.05,IR,0.,.005,up=(1,0,0))
        A=np.linspace(0,PI,9);c=(a+b)/2;m.tube([(x+s*.03,B5+3.0+math.sin(t)*.62,c+math.cos(t)*(b-a)/2) for t in A],.022,IR,0.,6,False)
        # 窗下的花箱，隔一格放一个
        if s>0 and int(round((a-Z0)/2.2))%3==1:flowers(m,lambda S,h,q=0.,x=x:np.array([x+q+.0,h,S]),np.array([0,0,1.]),np.array([1.,0,0]),a+.25,b-.25,B5+.55)
    for z in zs:lo_=2.6 if any(a_<z<b_ for a_,b_ in OPS[s]) else 0.;m.box((.13,3.8-lo_,.13),(x,B5+(3.8+lo_)/2,z),IR,0.,.012,None,1)          # 门口中间不落柱
    m.beam((x,B5+3.0,Z0),(x,B5+3.0,Z1),.08,.07,IR,0.,.008);m.beam((x,EV,Z0),(x,EV,Z1),.18,.16,IR,0.,.012)
    for a,b in OPS[s]:[m.box((.16,2.6,.16),(x,B5+1.3,q),IR,0.,.012,None,1) for q in(a-.05,b+.05)];m.beam((x,B5+2.6,a-.1),(x,B5+2.6,b+.1),.18,.18,IR,0.,.012)
gvault(m,g,Z0,Z1,BX0+.1,BX1-.1,lambda q:EV+.06,RS,'z',2.2,8)
_z,_h,_=arch(BX0+.1,BX1-.1,RS,18)          # 拱顶靠站房那一头：屋面以上用木板封住
for a,b,p_,q_ in zip(_z,_z[1:],_h,_h[1:]):
    if (a+b)/2<-6.8:
        for zz_,oz in((21.84,-1),(21.9,1)):m.quad([(a,B5+4.1,zz_),(b,B5+4.1,zz_),(b,EV+.06+q_,zz_),(a,EV+.06+p_,zz_)],CREAM,1.3+.2,(0,0,oz),grain=UP)
glo=mesh('glow','paper')
for z in(16,8,0,-8,-16):
    for x_ in(-9.7,-2.3):p=np.array([x_,B5+3.05,z]);m.tube([p+UP*.2,p+UP*2.16],.014,IR,0.,8);m.lathe([(.05,.24),(.12,.20),(.33,.06),(.34,.03),(.0,.08)],p,IR,0.,18);glo.lathe([(0,-.12),(.09,-.09),(.13,0),(.09,.08),(0,.1)],p,col('#fff0cf'),0.,14)
for z in(3.2,-7.9):
    m.box((1.7,.40,.52),(-6,B5+.22,z),vary(POST),1.,.02);[m.box((1.76,.05,.58),(-6,B5+h_,z),IR2,0.,.01) for h_ in(.05,.42)];[m.box((.06,.40,.58),(-6+e*.84,B5+.23,z),IR2,0.,.01) for e in(-1,1)]
    for e in(-.52,0,.52):leafblob(mesh('plants','leaf'),(-6+e,B5+.62,z),(.34,.24,.27),330,.055);leafblob(mesh('plants','leaf'),(-6+e,B5+.68,z),(.33,.22,.26),60,.04,FLO if e else [col('#fff6e8'),col('#ffe39a'),col('#f7d06a')])
#@楼梯：从天桥厅往南下到两个月台，玻璃顶
def stair(tag,zc,w,base):
    m,g=mesh(tag),mesh(tag+'_clear','clear');zl,zh=zc-w/2,zc+w/2;n=15;run=.30;land=1.5;top0=.9;rise=(B5-base)/(2*n);x=BX1;h=B5;pts=[(x,h)]
    m.box((top0,.14,w),(x+top0/2,h-.07,zc),STONE,.2,.012);x+=top0;pts.append((x,h))
    for f in range(2):
        for i in range(n):
            h-=rise
            if not(f==1 and i==n-1):m.box((run+.03,.06,w-.14),(x+run/2-.01,h-.03,zc),vary(STONE,.03),.2,.010,None,2);m.box((.05,.006,w-.16),(x+run-.04,h+.001,zc),YELLOW*.97,0.,0.)
            m.box((.02,rise-.05,w-.16),(x+.005,h+rise/2-.01,zc),IR2,0.,.0);x+=run
        pts.append((x-(run if f else 0),h+(rise if f else 0)))
        if f==0:m.box((land,.14,w),(x+land/2,h-.07,zc),STONE,.2,.012);x+=land;pts.append((x,h))
    pts[-1]=(x,base)
    for z in(zl+.05,zh-.05):
        for (a,p),(b,q) in zip(pts,pts[1:]):m.beam((a-.02,p-.16,z),(b+.02,q-.16,z),.10,.42,IR,0.,.012)
        for (a,p),(b,q) in zip(pts,pts[1:]):irail(m,[(a+.03,p+.05,z),(b-.03,q+.05,z)],1.0,1.6,leaf=False,foot=False,last=b==pts[-1][0])
    LX=[a for a,_ in pts];LH=[b for _,b in pts];fl=lambda q:float(np.interp(q,LX,LH));ev=lambda q:fl(q)+2.35
    for i,(a,b) in enumerate(((LX[0]+.15,LX[1]),(LX[1],LX[2]),(LX[2],LX[3]),(LX[3],LX[4]-.2))):gvault(m,g,a,b,zl+.02,zh-.02,ev,.62,'x',1.5,4,rim=i in(1,3) or True)
    fan(m,g,LX[4]-.2,zl+.02,zh-.02,ev(LX[4]-.2),.62,1,'x')
    for q in(LX[1],(LX[1]+LX[2])/2,LX[2],LX[3],(LX[3]+LX[4])/2,LX[4]-.2):
        for z in(zl+.05,zh-.05):m.box((.075,ev(q)-fl(q)+.25,.075),(q,(ev(q)+fl(q)-.25)/2,z),IR,0.,.008,None,1);m.box((.03,.10,.03),(q,ev(q)+.05,z),IR,0.,0.)
    for q in(LX[2]+.08,LX[3]-.08):
        for z in(zl+.05,zh-.05):column(m,(q,base,z),fl(q)-.3,.08)
        m.beam((q,fl(q)-.3,zl),(q,fl(q)-.3,zh),.1,.16,IR,0.,.01)
    for z in(zl+.05,zh-.05):       # 低的那段底下用竖条围起来，不会撞头
        for i in range(1,34):
            q=LX[4]-.2-(LX[4]-LX[3]-.1)*i/33;t=fl(q)-.38
            if t-base>.12:m.box((.03,t-base,.018),(q,(t+base)/2,z),IR,0.,.0)
stair('stw',19.8,3.0,0.);stair('sti',-.28,3.0,float(yi(0,-.28)))
lift('liw',BX0-1.17,19.5,0.,B5,B5+2.95,1.05,(-1,0),(1,0));lift('lii',BX0-1.17,-.28,float(yi(0,-.28)),B5,B5+2.95,1.05,(-1,0),(1,0))
# 房子：墙、窗、红瓦
def roof(tag,x0,x1,z0,z1,ev,rg,over=.55,gab=.45,tag2=None,ends=(1,1)):       # 沿 x 的两面坡
    m,t=mesh(tag),mesh(tag+'_tiles');zc=(z0+z1)/2;W=(z1-z0)/2;p=(rg-ev)/W;k=math.hypot(1,p);X0,X1=x0-gab*ends[0],x1+gab*ends[1]
    for s in(-1,1):
        E=lambda x,q,o=0.:np.array([x,ev+(W-q)*p+o,zc+s*q]);tiles(t,E(X0,W+over,.12),E(X1,W+over,.12),np.array([0,p,-s])/k,(W+over)*k)
        m.quad([E(X0,W+over),E(X1,W+over),E(X1,W-.05),E(X0,W-.05)],vary(CREAM),1.3+.14,(0,-1,0))
        q=W+over;m.beam(E(X0,q,.03),E(X1,q,.03),.05,.20,CREAM,0.,.01)
        A=np.linspace(0,PI,7);nn=[np.array([0,-math.sin(a),math.cos(a)]) for a in A];m.strip([[E(x,q+.09,.08)+v*.075 for v in nn] for x in(X0,X1)],IR2,0.,[nn,nn])
        for (x,e),w_ in zip(((X0,-1),(X1,1)),ends):
            if not w_:continue
            m.beam(E(x+e*.02,q+.05,.03),E(x+e*.02,0,.03),.07,.28,CREAM,0.,.014);m.beam(E(x+e*.05,q+.05,.13),E(x+e*.05,0,.13),.07,.07,CREAM*.98,0.,.012)
            for g_ in np.arange(.5,W-.2,1.15):m.beam(E(x-e*gab,g_,-.16),E(x-e*.02,g_,-.16),.12,.14,CREAM*.96,0.,.014)
    ridge(t,(X0,rg+.13,zc),(X1,rg+.13,zc))
def gab(m,x,z0,z1,ev,rg,o,c,kd=0.):
    zc=(z0+z1)/2;m.tri([(x,ev,z0),(x,ev,z1),(x,rg,zc)],(o,0,0),c,np.array([(z0,ev),(z1,ev),(zc,rg)]),kd)
FOOT=[col(c) for c in('#d8cbb0','#cbbd9f','#e0d5bf','#c4b596','#d3c6ad')]
def sfoot(m,A,B,out,h0,rows=(.33,.27),q=.0,seed=1,top=True):          # 石脚：一块一块圆角的石头，缝是深的
    Rr=np.random.RandomState(seed);A,B=np.array(A,float),np.array(B,float);L=np.linalg.norm(B-A);d=(B-A)/L;o=np.array(out,float);n3=np.array([o[0],0,o[1]]);P=lambda u,h,t:np.array([A[0]+d[0]*u+o[0]*(t+q),h,A[1]+d[1]*u+o[1]*(t+q)]);H=sum(rows)
    m.beam(P(0,h0+H/2-.05,.02),P(L,h0+H/2-.05,.02),.07,H-.02+.10,col('#8d7f74'),.2,.0);h=h0
    for i,r in enumerate(rows):
        u=0.
        while u<L-1e-6:
            w=Rr.uniform(.42,.86);w=L-u if L-u-w<.34 else w;c=np.clip(FOOT[Rr.randint(5)]*Rr.uniform(.95,1.05),0,1);t=.045+Rr.uniform(0,.018);m.beam(P(u+.008,h+r/2,t),P(u+w-.008,h+r/2,t),.11,r-.017,c,.2,.024);u+=w
        h+=r
    if top:m.beam(P(0,h+.035,.05),P(L,h+.035,.05),.17,.07,STONE*1.02,.2,.018)
    return h+.07
def quoin(m,x,z,sx,sz,h0,h1,c=None,a=.56,b=.38,t=.05,seed=1):          # 包住转角的石头，一长一短
    Rr=np.random.RandomState(seed);h=h0;i=0
    while h<h1-.15:
        r=min(.40,h1-h);r=h1-h if h1-h-r<.18 else r;wx,wz=(a,b) if i%2 else (b,a);k=np.clip((FOOT[Rr.randint(5)] if c is None else c)*Rr.uniform(.97,1.05),0,1)
        m.box((wx,r-.016,wz),(x-sx*(wx/2-t),h+r/2,z-sz*(wz/2-t)),k,.2,.022);h+=r;i+=1
def cornice(m,a,b,out,y,c=None,k=1.):          # 檐口线：三层一层比一层出去
    c=CREAM if c is None else c;a,b=np.array(a,float),np.array(b,float);o=np.array(out,float)
    for dy,hh,t in((0.,.07,.05),(.075,.09,.11),(.165,.06,.17)):p=a+o*t*k/2;q=b+o*t*k/2;m.beam((p[0],y+(dy+hh/2)*k,p[1]),(q[0],y+(dy+hh/2)*k,q[1]),t*k+.02,hh*k,c,0.,.012)
def wlamp(g,m,x,y,z,o):          # 门边的壁灯
    m.box((.16,.30,.05),(x,y,z+o*.03),IR2,0.,.012);m.tube([(x,y+.02,z+o*.05),(x,y+.10,z+o*.18),(x,y+.06,z+o*.27),(x,y-.02,z+o*.28)],.016,IR,0.,8);c=(x,y-.36,z+o*.28)
    m.lathe([(0,.42),(.02,.40),(.03,.35),(.14,.27),(.15,.25),(0,.25)],c,IR2,0.,6);g.lathe([(.06,.03),(.095,.25),(0,.25)],c,col('#fff0cf'),0.,6);m.lathe([(0,0.),(.07,.0),(.075,.03),(0,.03)],c,IR2,0.,6)
    for i in range(6):a=i*PI/3;m.tube([(c[0]+math.cos(a)*.064,c[1]+.03,c[2]+math.sin(a)*.064),(c[0]+math.cos(a)*.10,c[1]+.25,c[2]+math.sin(a)*.10)],.006,IR,0.,5,False)
F1=5.0;m=mesh('hall');gg=mesh('hall_clear','clear');HZ0,HZ1=21.9,34.9;HX=37.
N1=[-24.4,-20.91,-17.43,-13.94,10.46,13.94,17.43,20.91,24.4,27.89,31.37,34.86,-27.9,-31.4,-34.9]
def wallrow(a,b,out,cs,top,c=CORAL,q=(.8,3.2,1.5),box=False,m=m,F=F1,sh=True,base=True):
    H=[(s-q[2]/2,s+q[2]/2,F+q[0],F+q[1]) for s in cs];P,d=panel(m,a,b,out,F,F+top,c,0.,H)
    for i,k in enumerate(H):win(m,gg,P,d,out,k,sh,box and i%2==0)
    L=np.linalg.norm(np.array(b)-a);n3=np.array([out[0],0,out[1]])
    if base:
        sfoot(m,a,b,out,F,seed=int(abs(a[0]*7+a[1])))
    cornice(m,a,b,out,F+top-.30)
    for s in(.22,L-.22):
        for i in range(2,int(top/.42)):m.beam(P(s-(.22 if i%2 else .16),F+.1+i*.42+.2,.02),P(s+(.22 if i%2 else .16),F+.1+i*.42+.2,.02),.07,.39,vary(STONE,.03),.2,.01) if .1+i*.42+.4<top else None
    return P,d
off=HX;GX=8.
wallrow((-HX,HZ0),(-GX,HZ0),(0,-1),sorted(c+off for c in N1 if c<-9 and not -15<c<-12 or 0),4.2,box=True)
wallrow((GX,HZ0),(HX,HZ0),(0,-1),sorted(c-GX for c in N1 if c>9),4.2,box=True)
wallrow((-HX,HZ1),(-GX,HZ1),(0,1),sorted(c+off for c in N1 if c<-9),4.2);wallrow((GX,HZ1),(HX,HZ1),(0,1),sorted(c-GX for c in N1 if c>9),4.2)
for x,o in((-HX,-1),(HX,1)):wallrow((x,HZ0),(x,HZ1),(o,0),[2.6,6.5,10.4],4.2);gab(m,x,HZ0,HZ1,F1+4.2,F1+10.8,o,CORAL)
for x,o in((-HX,-1),(HX,1)):
    P,d=panel(m,(x,27.4),(x,29.4),(o,0),F1+6.0,F1+6.01,CORAL,0.,[]);win(m,gg,lambda a_,b_,q=0.,P=P:P(a_,b_,q+.17),d,(o,0),(.35,1.65,F1+5.4,F1+7.3),True);m.quad([(x+o*.004,F1+5.4,27.75),(x+o*.004,F1+5.4,29.05),(x+o*.004,F1+7.3,29.05),(x+o*.004,F1+7.3,27.75)],col('#8fa8bc'),0.,(o,0,0))
roof('hall',-HX,-8.0,HZ0,HZ1,F1+4.2,F1+10.8,ends=(1,0));roof('hall',8.0,HX,HZ0,HZ1,F1+4.2,F1+10.8,ends=(0,1))
def midroof():          # 中间：比尖顶低的瓦不要，里面是空的
    k=mesh('_mid');old=M.pop('hall_tiles');t=mesh('hall_tiles');p=6.6/6.5
    for x0_ in np.arange(-8.,8.,.5):
        for s_ in(-1,1):kk=math.hypot(1,p);zc=(HZ0+HZ1)/2;E=lambda x:np.array([x,F1+4.2-.55*p+.12,zc+s_*7.05]);tiles(t,E(x0_),E(x0_+.5),np.array([0,p,-s_])/kk,7.05*kk)
    ridge(t,(-8,F1+10.93,(HZ0+HZ1)/2),(8,F1+10.93,(HZ0+HZ1)/2));v,n,c,uv,kd=t.arrays();T=v.reshape(-1,3,3);g_=T.mean(1);keep=(g_[:,1]>F1+10.55-.7125*np.abs(g_[:,0]))&(T[:,:,1].max(1)-T[:,:,1].min(1)<3.);w=np.repeat(keep,3)
    M['hall_tiles']=old;M.pop('_mid')
    for l,a in((old.v,v),(old.n,n),(old.c,c),(old.uv,uv),(old.kd,kd)):l.append(a[w])
midroof()
def crossgable(z,o,big=True,holes=()):          # 正中的尖山墙，大拱窗
    m=mesh('hall');zz=z;W=8.;ev=F1+4.9;rg=F1+10.6;c=CREAM;n3=(0,0,o);r=4.6;h0=F1+3.7;A=np.linspace(PI,0,25)
    panel(m,(-W,zz),(W,zz),(0,o),F1,h0,c,0.,[(a+W,b+W,p,q) for a,b,p,q in holes]);top=lambda x:ev+(rg-ev)*(1-abs(x)/W)
    Q=[(-W,h0)]+[(r*math.cos(t),h0+r*.98*math.sin(t)) for t in A]+[(W,h0)]
    for (a,p),(b,q) in zip(Q,Q[1:]):m.quad([(a,p,zz),(b,q,zz),(b,top(b),zz),(a,top(a),zz)],c,0.,n3)
    for (a,p),(b,q) in zip(Q[1:-1],Q[2:-1]):m.quad([(a,p,zz),(b,q,zz),(b,q,zz-o*.3),(a,p,zz-o*.3)],WHITE*.92,0.,unit(np.array([-(a+b)/2,-(p+q)/2+h0,0])))
    G=[(0,h0)]+Q[1:-1]
    for a,b in zip(G[1:],G[2:]):gg.tri([(*G[0],zz-o*.2),(*a,zz-o*.2),(*b,zz-o*.2)],n3,col('#8fa8bc'),np.zeros((3,2)),0.)
    V=lambda k,t,q=-.14:(r*k*math.cos(t),h0+r*.98*k*math.sin(t),zz+o*q)
    m.tube([V(1.,t,.02) for t in A],.12,IR,0.,8,False);m.tube([V(.42,t) for t in A],.05,IR,0.,8,False);m.tube([V(.72,t) for t in A],.035,IR,0.,8,False)
    for i in range(1,10):m.tube([V(.42 if i%2 else .08,PI*i/10),V(1,PI*i/10)],.045,IR,0.,6,False)
    m.beam((-r-.5,h0-.05,zz+o*.06),(r+.5,h0-.05,zz+o*.06),.34,.20,STONE,.2,.02)
    for s in(-1,1):m.beam((s*(r+.5),h0-.06,zz+o*.03),(s*W,h0-.06,zz+o*.03),.12,.13,STONE,.2,.016)
    nv=21
    for j_ in range(nv):          # 拱窗外面一圈石头
        t0,t1=PI*j_/nv+.006,PI*(j_+1)/nv-.006;key=j_==nv//2;q_=.20 if not key else .25;f0=(r+.08+q_)/r;V2=lambda t,f:(r*f*math.cos(t),h0+r*.98*f*math.sin(t),zz+o*(.045 if not key else .07));m.beam(V2(t0,f0),V2(t1,f0),.34 if not key else .46,.15,np.clip(FOOT[(j_*3)%5]*1.02,0,1),.2,.022,up=(0,0,1))
    for s in(-1,1):
        u_=unit(np.array([-s*(W+.55),rg+.14-ev+.36,0]));p0=np.array([s*(W+.55),ev-.36,0.]);Lr=math.hypot(W+.55,rg+.14-ev+.36);dn=np.array([s*u_[1]*-1*s,0,0])
        for dy_,w_,h_,q_ in((-.27,.30,.12,.15),(-.38,.16,.12,.08)):m.beam((s*(W+.45),ev-.30+dy_,zz+o*q_),(0,rg+.14+dy_,zz+o*q_),w_,h_,CREAM*.99,0.,.018)
        for k_ in np.arange(.9,Lr-.5,.92):p_=p0+u_*k_;m.box((.15,.19,.34),(p_[0],p_[1]-.36,zz+o*.19),CREAM*.95,0.,.018,(u_,np.cross((0,0,1.),u_)*1.,np.array([0,0,1.])))
        m.beam((s*(W+.62),ev-.28,zz+o*.30),(0,rg+.30,zz+o*.30),.62,.07,CREAM*1.0,0.,.014)
    for s in(-1,1):m.beam((s*(W+.55),ev-.36,zz+o*.28),(0,rg+.14,zz+o*.28),.5,.30,CREAM,0.,.03);quoin(m,s*W,zz,s,o,F1+.62,ev-.42,seed=3+s)
FW=[(c_-.8,c_+.8,F1+.9,F1+3.1) for c_ in(-5.7,5.7)];BO=(-7.45,-2.0)          # 正门两边的窗；通天桥厅的大门洞
swapbb=1
crossgable(HZ0-.35,-1,holes=[(*BO,F1,F1+3.0)]);crossgable(HZ1+3.,1,holes=[(-2.,2.,F1,F1+3.2)]+FW)
def archfill(m,q0,q1,h_,z,o,cl,lights=True,rise=.98,both=.16):          # 门洞上角的圆拱、门框
    c_=(q0+q1)/2;R_=(q1-q0)/2-.05;hb=h_-rise-.04;AT=np.linspace(0,PI,25);pt=lambda t,f=1.:(c_+R_*f*math.cos(t),hb+rise*f*math.sin(t));zi=z-o*.12
    for x_ in(q0+.05,q1-.05):m.beam((x_,F1,zi),(x_,h_,zi),.12,.34,IR,0.,.012,up=(0,0,1))
    m.beam((q0,h_-.02,zi),(q1,h_-.02,zi),.34,.14,IR,0.,.012)
    for a_,b_ in zip(AT,AT[1:]):
        (u,h0_),(v,h1_)=pt(a_),pt(b_)
        for zz,oz in((z+o*.004,o),(z-o*both,-o)):m.quad([(u,h0_,zz),(v,h1_,zz),(v,h_+.05,zz),(u,h_+.05,zz)],CREAM,0.,(0,0,oz))
        m.beam((u,h0_,z-o*.10),(v,h1_,z-o*.10),.12,.32,IR,0.,.004,up=(0,0,1))
    if lights:
        ht=hb-.05;zz=z-o*.14;m.beam((q0,ht,zz),(q1,ht,zz),.2,.08,IR,0.,.01);cl.quad([(q0,ht,zz),(q1,ht,zz),(q1,h_,zz),(q0,h_,zz)],LGLASS,0.,(0,0,o))
        for t_ in(PI*.2,PI*.4,PI*.6,PI*.8):m.tube([(c_,ht,zz),(*pt(t_),zz)],.022,IR,0.,6,False)
        return ht
def leaf_(m,cl,a,b,ht):          # 一扇玻璃门
    a,b=np.array(a,float),np.array(b,float);u=b-a;L_=np.linalg.norm(u);u=u/L_;nn=unit(np.cross(u,UP));H=ht-.05
    m.beam(a+u*.02+UP*.40,a+u*(L_-.02)+UP*.40,.05,.72,col('#c99562'),1.,.01)
    for d_ in(.05,L_-.05):m.beam(a+u*d_+UP*.03,a+u*d_+UP*H,.09,.05,IR,0.,.006,up=nn)
    for h_ in(H-.04,.80):m.beam(a+UP*h_+u*.02,a+UP*h_+u*(L_-.02),.05,.09,IR,0.,.006)
    cl.quad([a+UP*.76,a+u*L_+UP*.76,a+u*L_+UP*H,a+UP*H],LGLASS,0.,nn);[m.tube([a+u*(L_-.16)+UP*.95+nn*.05*k,a+u*(L_-.16)+UP*1.35+nn*.05*k],.014,YELLOW*.8,0.,8) for k in(-1,1)]
m=mesh('hall');cl=mesh('hall_clear','clear');Z2=HZ1+3.;ht=archfill(m,-2.,2.,F1+3.2,Z2,1,cl,rise=.72)-F1          # 正门：两扇门往里开着
for s_ in(-1,1):leaf_(m,cl,(s_*1.86,F1,Z2-.2),(s_*1.86,F1,Z2-.2-1.78),ht)
for s_ in(-1,1):m.beam((s_*2.14,F1,Z2+.03),(s_*2.14,F1+3.3,Z2+.03),.28,.10,STONE,.2,.02,up=(0,0,1))
m.beam((-2.4,F1+3.34,Z2+.05),(2.4,F1+3.34,Z2+.05),.14,.22,STONE,.2,.02)
for q0,q1,h0_,h1_ in FW:          # 正门两边的十字窗
    c_=(q0+q1)/2;zz=Z2-.12;gg.quad([(q0,h0_,zz-.03),(q1,h0_,zz-.03),(q1,h1_,zz-.03),(q0,h1_,zz-.03)],col('#8fa8bc'),0.,(0,0,1))
    for x_ in(q0+.04,c_,q1-.04):m.beam((x_,h0_,zz),(x_,h1_,zz),.08 if x_!=c_ else .06,.08,WHITE,0.,.008,up=(0,0,1))
    for h_ in(h0_+.04,h0_+1.5,h1_-.04):m.beam((q0,h_,zz),(q1,h_,zz),.08,.08,WHITE,0.,.008)
    flowers(mesh('hall'),lambda a_,b_,q=0.:np.array([a_,b_,Z2+.06+q]),np.array([1.,0,0]),np.array([0,0,1.]),q0-.02,q1+.02,h0_-.24);m.beam((q0-.12,h0_-.06,Z2+.07),(q1+.12,h0_-.06,Z2+.07),.24,.12,STONE,.2,.02);m.beam((q0-.24,h1_+.13,Z2+.03),(q1+.24,h1_+.13,Z2+.03),.10,.26,STONE,.2,.015)
    for e_ in(q0-.13,q1+.13):m.beam((e_,h0_,Z2+.02),(e_,h1_,Z2+.02),.24,.08,STONE,.2,.015,up=(0,0,1))
for a_,b_,sd in((-8.,-2.44,4),(2.44,8.,5)):sfoot(m,(a_,Z2),(b_,Z2),(0,1),F1,seed=sd)
for s_ in(-1,1):sfoot(m,(s_*8,HZ1+.02),(s_*8,Z2+.05),(s_,0),F1,seed=8+s_);cornice(m,(s_*8,HZ1+.1),(s_*8,Z2-.3),(s_,0),F1+4.55);wlamp(mesh('glow'),m,s_*3.35,F1+2.75,Z2,1)
Z3=HZ0-.35;archfill(m,*BO,F1+3.0,Z3,-1,cl,lights=False,rise=.55,both=.30)          # 通天桥厅：一直开着的大门洞
for e_ in BO:m.beam((e_+(-.13 if e_<-5 else .13),F1,Z3-.03),(e_+(-.13 if e_<-5 else .13),F1+3.1,Z3-.03),.26,.10,STONE,.2,.02,up=(0,0,1))
m.beam((BO[0]-.3,F1+3.13,Z3-.05),(BO[1]+.3,F1+3.13,Z3-.05),.14,.22,STONE,.2,.02)
LIN=.30;li=mesh('hall_in');WI=col('#f6ead6')          # 站房里面的底：白墙、地、天花，游戏里有了室内就把它盖住
def lin(a,b,out,H,h=4.06):panel(li,a,b,out,F1-.01,F1+h,WI,0.,H)
QH=lambda cs,g:[(c-g-.75,c-g+.75,F1+.8,F1+3.2) for c in sorted(cs)]
a0=-HX+LIN;z0_,z1_=HZ0+LIN,HZ1-LIN
lin((a0,z0_),(HX-LIN,z0_),(0,1),[(c-.75-a0,c+.75-a0,F1+.8,F1+3.2) for c in sorted(N1) if 9<abs(c) and not -15<c<-12 and abs(c)<HX-1.2]+[(BO[0]-a0,BO[1]-a0,F1-.01,F1+3.)])
lin((a0,z1_),(HX-LIN,z1_),(0,-1),[(c-.75-a0,c+.75-a0,F1+.8,F1+3.2) for c in sorted(N1) if 9<abs(c)<HX-1.2]+[(-1.6-a0,1.6-a0,F1-.01,F1+3.)])
for x_,o_ in((a0,1),(HX-LIN,-1)):lin((x_,z0_),(x_,z1_),(o_,0),[(s-.75-LIN,s+.75-LIN,F1+.8,F1+3.2) for s in(2.6,6.5,10.4)])
Z4=HZ1+.1;lin((-7.7,Z4),(7.7,Z4),(0,1),[(6.1,9.3,F1-.01,F1+3.)]);lin((-7.7,Z2-LIN),(7.7,Z2-LIN),(0,-1),[(5.7,9.7,F1-.01,F1+3.2)]+[(c+7.7-.8,c+7.7+.8,F1+.9,F1+3.1) for c in(-5.7,5.7)])
for x_,o_ in((-7.7,1),(7.7,-1)):lin((x_,Z4),(x_,Z2-LIN),(o_,0),[])
for s_ in(-1,1):li.quad([(s_*1.6,F1,z1_),(s_*1.6,F1+3.,z1_),(s_*1.6,F1+3.,Z4),(s_*1.6,F1,Z4)],WI,0.,(-s_,0,0))
li.quad([(-1.6,F1+3.,z1_),(1.6,F1+3.,z1_),(1.6,F1+3.,Z4),(-1.6,F1+3.,Z4)],WI,0.,(0,-1,0))
def winrev(ax,pl,a,b,y0,y1,o,dep=.17,sill=True,m=None):          # ax='z'：墙在 z=pl，窗顺着 x；o 朝屋里
    m=m or li;Q=(lambda u,h,q=0.:np.array([u,h,pl+o*q])) if ax=='z' else (lambda u,h,q=0.:np.array([pl+o*q,h,u]));n3=Q(0,0,1)-Q(0,0,0);d=Q(1,0)-Q(0,0)
    for u,e in((a,1),(b,-1)):m.quad([Q(u,y0),Q(u,y1),Q(u,y1,-dep),Q(u,y0,-dep)],WHITE*.98,0.,d*e);m.beam(Q(u-e*.05,y0,.014),Q(u-e*.05,y1+.10,.014),.10,.04,WHITE,0.,.008,up=n3)
    m.quad([Q(a,y1),Q(b,y1),Q(b,y1,-dep),Q(a,y1,-dep)],WHITE*.96,0.,-UP);m.beam(Q(a-.10,y1+.05,.016),Q(b+.10,y1+.05,.016),.045,.10,WHITE,0.,.008)
    if sill:m.quad([Q(a,y0),Q(b,y0),Q(b,y0,-dep),Q(a,y0,-dep)],WHITE*.98,0.,UP);m.beam(Q(a-.14,y0-.022,.05),Q(b+.14,y0-.022,.05),.18,.05,WHITE,0.,.012)
for c in N1:
    if 9<abs(c)<HX-1.2:
        winrev('z',z1_,c-.75,c+.75,F1+.8,F1+3.2,-1)
        if not -15<c<-12:winrev('z',z0_,c-.75,c+.75,F1+.8,F1+3.2,1)
for x_,o_ in((a0,1),(HX-LIN,-1)):[winrev('x',x_,HZ0+s-.75,HZ0+s+.75,F1+.8,F1+3.2,o_) for s in(2.6,6.5,10.4)]
winrev('z',z0_,*BO,F1,F1+3.,1,.40,False)
for c in(-5.7,5.7):winrev('z',Z2-LIN,c-.8,c+.8,F1+.9,F1+3.1,-1)
def bceil(m,P,z0,z1,W,ZB,UB,n,bw=.08):          # 木天花：贴着梁的地方暗一圈
    of=(0,.05,.12,.22,.36);c0=vary(BOARD*.97,.02)
    def cut(a,b,B):return np.unique(np.round([a,b]+[q+s*(bw+o) for q in B for s in(-1,1) for o in of if a<q+s*(bw+o)<b],4))
    d=lambda v,B:max(0,min([abs(v-q) for q in B]+[9.])-bw)
    Zs,Us=cut(z0,z1,ZB),cut(0,W,UB)
    for a,b in zip(Zs,Zs[1:]):
        for p,q in zip(Us,Us[1:]):
            k=(1-.36*math.exp(-d((a+b)/2,ZB)/.11))*(1-.28*math.exp(-d((p+q)/2,UB)/.09));m.quad([P(p,a),P(p,b),P(q,b),P(q,a)],c0*np.array([k,k**1.08,k**1.12]),1.3+.14,n,uv=np.array([(a,p),(b,p),(b,q),(a,q)]))
yc=lambda x:F1+10.6-.7125*abs(x)-.26
li.quad([(-7.7,F1+4.06,z1_),(7.7,F1+4.06,z1_),(7.7,F1+4.06,Z4),(-7.7,F1+4.06,Z4)],WI,0.,UP);li.beam((-7.7,F1+4.10,z1_+.2),(7.7,F1+4.10,z1_+.2),.56,.12,RB,1.,.014)
for zi_,oz,r_,zo in((z0_,1,4.6,HZ0-.35),(Z2-LIN,-1,4.6,Z2)):          # 两头的尖墙，拱窗对着外面的拱窗
    AA=np.linspace(PI,0,25);h0=F1+3.7;QQ=[(-7.7,h0)]+[(r_*math.cos(t),h0+r_*.98*math.sin(t)) for t in AA]+[(7.7,h0)];lo=F1+4.06
    for (a,p_),(b,q_) in zip(QQ,QQ[1:]):
        if max(p_,q_)<yc((a+b)/2):li.quad([(a,max(p_,lo),zi_),(b,max(q_,lo),zi_),(b,yc(b),zi_),(a,yc(a),zi_)],WI,0.,(0,0,oz))
    for (a,p_),(b,q_) in zip(QQ[1:-1],QQ[2:-1]):li.quad([(a,p_,zi_),(b,q_,zi_),(b,q_,zo-oz*-.3),(a,p_,zo-oz*-.3)],WHITE*.95,0.,unit(np.array([-(a+b)/2,-(p_+q_)/2+h0,0])))
    li.beam((-7.7,F1+4.12,zi_+oz*.05),(7.7,F1+4.12,zi_+oz*.05),.12,.16,RB,1.,.014)
for s_ in(-1,1):
    li.quad([(s_*7.7,F1+4.05,z0_),(s_*7.7,F1+4.05,Z2-LIN),(s_*7.7,yc(7.7),Z2-LIN),(s_*7.7,yc(7.7),z0_)],WI,0.,(-s_,0,0));kk=math.hypot(1,.7125);li.beam((s_*7.66,F1+4.12,z0_),(s_*7.66,F1+4.12,Z2-LIN),.16,.22,RB,1.,.014)
    for a,b in zip(np.linspace(z0_,Z2-LIN,7),np.linspace(z0_,Z2-LIN,7)[1:]):
        bceil(li,lambda u,z:(s_*(7.7-u/kk),yc(7.7-u/kk),z),a,b,7.7*kk,(z0_+.25,25.3,28.4,31.5,z1_+.2,Z2-LIN-.2),(0.,7.7*kk*.34,7.7*kk*.67,7.7*kk),unit(np.array([-s_*.7125,-1,0])))
    for z_ in(z0_+.25,25.3,28.4,31.5,z1_+.2,Z2-LIN-.2):li.beam((s_*7.7,yc(7.7)-.13,z_),(0,yc(0)-.13,z_),.16,.26,RB,1.,.014)
    for f_ in(.34,.67):li.beam((s_*7.7*(1-f_),yc(7.7*(1-f_))-.06,z0_),(s_*7.7*(1-f_),yc(7.7*(1-f_))-.06,Z2-LIN),.10,.12,RB*1.03,1.,.01)
li.beam((0,yc(0)-.12,z0_),(0,yc(0)-.12,Z2-LIN),.14,.24,RB,1.,.014)
for z_ in(25.3,28.4,31.5):
    li.beam((-7.7,F1+4.86,z_),(7.7,F1+4.86,z_),.18,.28,RB,1.,.016);li.beam((0,F1+4.9,z_),(0,yc(0)-.2,z_),.16,.18,RB,1.,.014,up=(0,0,1));li.beam((-3.3,yc(3.3)-.35,z_),(3.3,yc(3.3)-.35,z_),.14,.20,RB,1.,.014)
    for s_ in(-1,1):li.beam((s_*.05,F1+5.1,z_),(s_*3.1,yc(3.1)-.4,z_),.12,.14,RB,1.,.012);li.tube([(s_*7.62,F1+3.3+1.45*math.sin(t),z_) if 0 else (s_*(7.62-1.35*(1-math.cos(t))),F1+3.35+1.4*math.sin(t),z_) for t in np.linspace(0,PI/2,9)],.065,RB*.96,1.,8)
GP=mesh('glow','paper')
for x_,z_ in((-3.6,25.3),(3.6,25.3),(-3.6,31.5),(3.6,31.5)):pend(GP,li,(x_,F1+3.55,z_),F1+4.75,.36)
G2=mesh('glow2','paper')
for x_ in(-32.,-23.,-14.,13.,20.,27.,33.5):pend(G2,li,(x_,F1+3.1,28.4),F1+4.04,.30)
pend(GP,li,(0,F1+3.3,36.3),F1+8.,.30)
def skirt(a,b,o,h=.0):          # 里面的木墙裙
    a,b,o=np.array(a,float),np.array(b,float),np.array(o,float);L=np.linalg.norm(b-a);d=(b-a)/L;Q=lambda u,t:a+d*u+o*t;n3=np.array([o[0],0,o[1]])
    if L<.25:return
    p,q=Q(0,.018),Q(L,.018);li.quad([(p[0],F1,p[1]),(q[0],F1,q[1]),(q[0],F1+.74,q[1]),(p[0],F1+.74,p[1])],col('#a9c2ad'),0.,n3)
    for h_,t,w in((.07,.05,.14),(.745,.05,.06)):p,q=Q(0,t/2),Q(L,t/2);li.beam((p[0],F1+h_,p[1]),(q[0],F1+h_,q[1]),t,w,IR2 if h_<.5 else POST,0. if h_<.5 else 1.,.008)
    k=max(1,round(L/.62))
    for i in range(k+1):p=Q(np.clip(L*i/k,.04,L-.04),.022);li.beam((p[0],F1+.14,p[1]),(p[0],F1+.72,p[1]),.06,.03,col('#9db8a3'),0.,.006,up=n3)
skirt((a0,z0_),(BO[0]-.1,z0_),(0,1));skirt((BO[1]+.1,z0_),(HX-LIN,z0_),(0,1));skirt((-7.7,z1_),(-1.7,z1_),(0,-1));skirt((1.7,z1_),(7.7,z1_),(0,-1));skirt((7.7,z1_),(29.4,z1_),(0,-1));skirt((-7.7,Z2-LIN),(-2.1,Z2-LIN),(0,-1));skirt((2.1,Z2-LIN),(7.7,Z2-LIN),(0,-1))
# 隔墙和内门：位置照室内图 1925
def part(u0,v0,u1,v1,holes=()):
    z_=lambda v:34.9-v
    if u1-u0>v1-v0:
        for v,o_ in((v0,1),(v1,-1)):panel(li,(u0,z_(v)),(u1,z_(v)),(0,o_),F1-.01,F1+4.06,WI,0.,[(a-u0,b-u0,F1+c,F1+d) for a,b,c,d in holes])
        for a,b,c,d in holes:
            for x_,e in((a,1),(b,-1)):li.quad([(x_,F1+c,z_(v0)),(x_,F1+d,z_(v0)),(x_,F1+d,z_(v1)),(x_,F1+c,z_(v1))],WHITE*.95,0.,(e,0,0))
            li.quad([(a,F1+d,z_(v0)),(b,F1+d,z_(v0)),(b,F1+d,z_(v1)),(a,F1+d,z_(v1))],WHITE*.95,0.,(0,-1,0))
    else:
        for u,o_ in((u0,-1),(u1,1)):panel(li,(u,z_(v1)),(u,z_(v0)),(o_,0),F1-.01,F1+4.06,WI,0.)
def idoor(u,v,w,o_):          # 关着的木门：框、四块门板、铜把手
    z_=34.9-v;c=col('#b0794f');H=2.15
    for e in(-1,1):li.box((.11,H+.1,.20),(u+e*(w/2+.02),F1+H/2+.05,z_),POST,1.,.012,None,1)
    li.box((w+.26,.13,.21),(u,F1+H+.06,z_),POST,1.,.012);li.box((w-.06,H-.01,.05),(u,F1+H/2,z_),c,1.,.008,None,1)
    for e in(-1,1):
        for h_,k_ in((.52,.72),(1.45,.86)):li.box((w*.34,k_,.066),(u+e*w*.215,F1+h_,z_),c*1.07,1.,.014,None,1)
    for e in(-1,1):li.tube([(u+w*.38,F1+1.02,z_+e*.03),(u+w*.38,F1+1.02,z_+e*.075),(u+w*.27,F1+1.02,z_+e*.085)],.012,YELLOW*.8,0.,8)
TW=[(-18.25,-16.15,.98,2.25),(-15.65,-13.55,.98,2.25)]
for q_ in([-18.72,.4,-18.6,4.12],[-9.6,.4,-9.48,4.12],[19.48,7.88,19.6,12.6],[29.6,7.88,29.72,12.6],[-27.1,.4,-26.98,7.12],[-31.6,7.88,-31.48,12.6],[-26.6,7.88,-26.48,12.6],[29.48,.4,29.6,6.92]):part(*q_)
part(-18.6,4.,-9.6,4.12,TW+[(-11.5,-10.5,0.,2.15)]);idoor(-11.,4.06,1.,1)
for q_,u,w in(([19.6,7.88,29.6,8.],24.6,1.2),([-36.6,7.,-27.1,7.12],-28.6,1.2),([-36.6,7.88,-31.6,8.],-32.8,1.),([-31.48,7.88,-26.6,8.],-30.2,1.),([29.6,6.8,36.6,6.92],35.2,1.2)):part(*q_,[(u-w/2,u+w/2,0.,2.15)]);idoor(u,(q_[1]+q_[3])/2,w,1)
# 售票窗：绿木框、石台、玻璃上的说话口、铜条
hf=mesh('hallf');hc=mesh('hallf_clear','clear');zt=34.9-4.12
for i_,(a,b,c,d) in enumerate(TW):
    m_=(a+b)/2
    for x_ in(a-.09,b+.09):hf.box((.20,1.52,.20),(x_,F1+c+.58,zt-.05),IR,0.,.016,None,1);hf.lathe([(0,0),(.055,.02),(.06,.07),(.03,.11),(0,.12)],(x_,F1+d+.44,zt-.05),YELLOW*.85,0.,12)
    hf.box((b-a+.40,.34,.18),(m_,F1+d+.20,zt-.06),IR,0.,.018);hf.box((b-a+.06,.24,.20),(m_,F1+d+.20,zt-.065),CREAM,0.,.012);hf.box((b-a+.52,.07,.28),(m_,F1+d+.40,zt-.08),IR2,0.,.014)
    hf.box((b-a+.44,.07,.50),(m_,F1+c,zt-.14),STONE*1.04,.35,.016);hf.box((b-a+.30,.90,.12),(m_,F1+c-.49,zt-.05),IR,0.,.012)
    for k_ in range(4):hf.box(((b-a)/4-.06,.66,.14),(a+(b-a)*(k_+.5)/4,F1+.50,zt-.055),IR*1.05,0.,.014)
    for x_ in(a+.5,b-.5):cast(hf,x_,[(zt-.12,F1+c-.38),(zt-.16,F1+c-.18),(zt-.32,F1+c-.06)],.045,[.045,.04,.035],IR2)
    hc.quad([(a,F1+c+.16,zt+.05),(b,F1+c+.16,zt+.05),(b,F1+d,zt+.05),(a,F1+d,zt+.05)],LGLASS,0.,(0,0,-1))
    for x_ in(a+.015,b-.015):hf.beam((x_,F1+c+.03,zt+.05),(x_,F1+d,zt+.05),.03,.04,MT_,0.,.006,up=(0,0,1))
    for h_ in(F1+c+.165,F1+d-.015):hf.beam((a,h_,zt+.05),(b,h_,zt+.05),.035,.028,MT_,0.,.006)
    for x_ in((a+m_)/2,(b+m_)/2):
        hf.tube([(x_+.22,F1+c+.036,zt-.03),(x_+.22,F1+c+.045,zt-.03)],.055,MT_,0.,20);hf.tube([(x_+.22,F1+c+.045,zt-.03),(x_+.22,F1+c+.20,zt-.03),(x_+.22,F1+c+.235,zt-.05)],.008,col('#3b474d'),0.,8)
        hf.box((.14,.016,.15),(x_-.10,F1+c+.044,zt-.19),SC_,0.,.006);hf.box((.11,.002,.08),(x_-.10,F1+c+.0535,zt-.21),col('#8fd0b4'),0.,0.)
        hf.box((.02,.13,.10),(x_,F1+1.00,zt+.44),MT_,0.,.004);hf.box((.46,.28,.018),(x_,F1+1.20,zt+.43),col('#22323b'),0.,.008);hf.box((.43,.25,.004),(x_,F1+1.20,zt+.4405),col('#8fc8b8'),0.,0.)
    pend(G2,li,(m_,F1+2.55,zt+1.3),F1+4.04,.24);hf.box((b-a,.05,.62),(m_,F1+.92,zt+.40),POST,1.,.01)          # 里面的台子和灯
    for k_ in(0,1,4,8):Rr=np.random.RandomState(k_+i_*9);hf.box((.12,Rr.uniform(.05,.16),.16),(a+.16+k_*(b-a-.3)/8,F1+.99,zt+.45),[CREAM,col('#8fb3a2'),col('#d98a72'),col('#e8c987')][Rr.randint(4)],0.,.008)
    for h_ in(1.5,1.95,2.4):hf.box((b-a+.2,.035,.28),(m_,F1+h_,z1_-.35),POST,1.,.006) if 0 else None
# 电子屏时刻表：薄薄的深色屏，绿色细边，字是场景里的字（SIGN3）
TTB=('10:20 10:45 11:05 11:30 12:10 12:35'.split(),'海边小镇 旧城区 麦丘村 森林小镇 旧城区 海边小镇'.split(),list('121312'),['准点']*6)
def board(m,x,y,z,o,w=3.3,h=1.72,wall=True,rows=5,seed=2):
    f=Loc((x,y,z+(0 if wall else o*.0)),0 if o>0 else 180,m);D0=.0 if wall else -.13
    f.bx(-w/2,w/2,-h/2,h/2,D0,.13,IR2,0.,.022);f.bx(-w/2+.05,w/2-.05,-h/2+.05,h/2-.05,.09,.138,SC_,0.,.006);f.bx(-w/2+.055,w/2-.055,h/2-.29*min(1,h/1.5)-.05,h/2-.055,.13,.1405,col('#3f8068'),0.,0.)
    hh=.29*min(1,h/1.5);top=h/2-.055-hh;rh=(h-.11-hh)/rows;C_=((-.36,'时间','#ffd58a',0),(-.06,'开往','#f6f1e4',1),(.20,'站台','#a9dfc4',2),(.38,'状态','#b9e39c',3));a=f.a
    for i in range(1,rows):f.bx(-w/2+.12,w/2-.12,top-rh*i-.003,top-rh*i+.003,.13,.1395,col('#3c5850'),0.,0.)
    for u,hd,c,q in C_:
        SIGN3.append([hd,*[float(v) for v in f.p(u*w,top+hh/2-.005,.1435)],a,hh*.40,'#f6f1e4'])
        for i in range(rows):SIGN3.append([TTB[q][i],*[float(v) for v in f.p(u*w,top-rh*(i+.5),.1420)],a,min(rh*.52,.15),c])
TB=(-4.7,F1+2.45,z1_);board(hf,*TB,-1,3.3,1.72);HB=(-4.72,F1+3.32,16.6)
bf=mesh('hallbf')
for o_ in(-1,1):board(bf,HB[0],HB[1]-.1,HB[2]+o_*.14,o_,2.9,1.10,False,4,5)
for x_ in(HB[0]-1.2,HB[0]+1.2):bf.tube([(x_,HB[1]+.5,HB[2]),(x_,B5+4.9,HB[2])],.022,IR,0.,8)
# 里面的壁柱、天花上的木梁、墙头的线
for x_ in(-33.1,-29.6,-26.1,-22.7,-19.2,-8.9,8.9,12.2,15.7,19.2,22.7,26.1,29.6,33.1):
    li.beam((x_,F1+3.96,z0_),(x_,F1+3.96,z1_),.16,.18,WC_,0.,.014)
    for z_,o_ in((z0_,1),(z1_,-1)):
        li.beam((x_,F1+.02,z_+o_*.04),(x_,F1+3.88,z_+o_*.04),.24,.10,CREAM,0.,.014,up=(0,0,1));li.box((.34,.12,.18),(x_,F1+3.80,z_+o_*.07),CREAM,0.,.016);li.box((.32,.16,.16),(x_,F1+.08,z_+o_*.06),CREAM,0.,.012)
for a,b in((a0,-7.7),(7.7,HX-LIN)):
    for z_,o_ in((z0_,1),(z1_,-1)):li.beam((a,F1+3.99,z_+o_*.05),(b,F1+3.99,z_+o_*.05),.10,.13,CREAM,0.,.014)
# 大厅的钟、线路图、画
def wclk(x,y,z,o,r=.46):
    A=np.linspace(0,2*PI,41);f=lambda R_,t,q:(x+math.cos(t)*R_,y+math.sin(t)*R_,z+o*q)
    for a,b in zip(A,A[1:]):hf.tri([(x,y,z+o*.10),f(r,a,.10),f(r,b,.10)],(0,0,o),col('#fffaf0'),np.zeros((3,2)),0.)
    hf.tube([f(r+.03,t,.08) for t in A],.05,IR,0.,8,False);hf.tube([f(r-.035,t,.105) for t in A],.008,YELLOW*.85,0.,6,False)
    for k in range(12):t=k*PI/6;u=np.array([math.cos(t),math.sin(t),0]);c=np.array([x,y,z+o*.104]);hf.beam(c+u*r*.74,c+u*r*.88,.022 if k%3 else .042,.006,col('#3f4f48'),0.,0.,up=(0,0,1))
WCL=(-4.72,F1+3.66,z0_);wclk(*WCL,1)
def frame(x,y,z,o,w,h,c=POST):          # 画框
    for e in(-1,1):hf.box((.07,h+.14,.05),(x+e*(w/2+.035),y,z+o*.03),c,1.,.01,None,1);hf.box((w,.07,.05),(x,y+e*(h/2+.035),z+o*.03),c,1.,.01)
def pic(x,y,z,o,w,h,kind):          # 沿线风景，平涂几层
    q=z+o*.02;X=lambda u:x+u*w/2;Y=lambda v:y+v*h/2;n=(0,0,o);k=[0.]
    def poly(P,c):
        k[0]+=.0012;P=[(X(a),Y(b),q+o*k[0]) for a,b in P];[hf.tri([P[0],P[i],P[i+1]],n,c,np.zeros((3,2)),0.) for i in range(1,len(P)-1)]
    def hill(y0,amp,ph,c,f=2.):
        u=np.linspace(-1,1,17);k[0]+=.0012
        for a,b in zip(u,u[1:]):ya,yb=[y0+amp*math.sin(t*f+ph)+amp*.4*math.sin(t*f*2.3+ph*2) for t in(a,b)];hf.quad([(X(a),Y(-1),q+o*k[0]),(X(b),Y(-1),q+o*k[0]),(X(b),Y(yb),q+o*k[0]),(X(a),Y(ya),q+o*k[0])],c,0.,n)
    sky=[col('#a9d6ea'),col('#f6d6ae'),col('#bfe0e6')][kind%3];poly([(-1,-1),(1,-1),(1,1),(-1,1)],sky);c_=[(.45,.52),(-.4,.45),(.3,.6)][kind%3];poly([(c_[0]+.13*math.cos(t),c_[1]+.13*w/h*math.sin(t)) for t in np.linspace(0,2*PI,17)[:-1]],col('#fff4d2'))
    hill(.05,.16,kind,col(['#8fbfae','#c98f86','#7fb3c4'][kind%3]));hill(-.22,.12,kind*2+1,col(['#7fae62','#a8705f','#4f95b5'][kind%3]),3.);hill(-.55,.10,kind+2,col(['#5f9450','#7d8c52','#f0dcae'][kind%3]),2.4)
    if kind%3==0:[poly([(u,-.5),(u+.05,-.5),(u+.05,-.3),(u,-.3)],col('#8a6244')) or poly([(u+.025+.13*math.cos(t),-.12+.26*math.sin(t)) for t in np.linspace(0,2*PI,13)[:-1]],col('#4f8a4c')) for u in(-.6,-.2,.5)]
    if kind%3==1:poly([(-1,-.62),(1,-.50),(1,-.56),(-1,-.68)],col('#5b4b45'));[poly([(u,-.52+u*.06),(u+.30,-.50+u*.06),(u+.30,-.30+u*.06),(u,-.32+u*.06)],col('#3f8068')) or poly([(u+.04,-.40+u*.06),(u+.26,-.385+u*.06),(u+.26,-.335+u*.06),(u+.04,-.35+u*.06)],col('#fbe9b8')) for u in(-.55,-.22,.11)]
    if kind%3==2:poly([(-.35,-.25),(.25,-.25),(.15,-.38),(-.25,-.38)],col('#c9604f'));poly([(-.05,-.22),(-.05,.35),(-.35,-.2)],WHITE);poly([(0,-.22),(0,.28),(.22,-.2)],col('#f3dfc0'))
    frame(x,y,z,o,w,h)
for x_,z_,o_,kk in((3.05,z1_,-1,0),(4.75,z1_,-1,1),(6.45,z1_,-1,2),(-6.3,Z2-LIN,-1,1),(-4.1+.0,Z4,1,0),(4.1,Z4,1,2),(12.2-1.75+.0,0,0,0)):
    if o_:pic(x_,F1+2.2,z_,o_,1.15 if kk!=9 else 1,1.5,kk)
mx,my,mz=3.1,F1+2.15,z0_          # 线路图：两条线、站点；旁边的长椅靠墙
[hf.quad([(mx-1.7+.2*i,my-.85+.17*j,mz+.02),(mx-1.5+.2*i,my-.85+.17*j,mz+.02),(mx-1.5+.2*i,my-.68+.17*j,mz+.02),(mx-1.7+.2*i,my-.68+.17*j,mz+.02)],col('#f6efdd'),0.,(0,0,1)) for i in range(17) for j in range(10)];frame(mx,my,mz,1,3.4,1.7,IR)
for c,P in((col('#5c9d6c'),[(1.5,.45),(.9,.42),(.45,.12),(.05,.0),(-.5,-.02),(-1.0,-.35),(-1.5,-.40)]),(col('#d98a4e'),[(1.45,-.5),(.8,-.42),(.35,-.15),(.05,.0),(-.35,.30),(-.9,.42),(-1.5,.30)])):
    for (a,b),(d,e) in zip(P,P[1:]):hf.beam((mx+a,my+b-.05,mz+.026),(mx+d,my+e-.05,mz+.026),.045,.008,c,0.,0.,up=(0,0,1))
    for a,b in P:
        for r_,q_,k_ in((.055 if a!=.05 else .10,.033,c if a!=.05 else col('#c4503f')),(.032 if a!=.05 else .06,.036,WHITE)):[hf.tri([(mx+a,my+b-.05,mz+q_),(mx+a+r_*math.cos(t),my+b-.05+r_*math.sin(t),mz+q_),(mx+a+r_*math.cos(t+.53),my+b-.05+r_*math.sin(t+.53),mz+q_)],(0,0,1),k_,np.zeros((3,2)),0.) for t in np.arange(12)*.5236]
bench(hf,(4.9,z0_+.02),F1,face=1)
# 大厅中间：地上一圈拼花，圆木花台围一圈坐凳；正门里那一块颜色不同的地砖
def disc(x,z,r0,r1,c,y=F1-.004,n=48,f=lambda i:1):
    A=np.linspace(0,2*PI,n+1)
    for i in range(n):
        if f(i):P=lambda r,t:(x+r*math.cos(t),y,z+r*math.sin(t));li.quad([P(r0,A[i]),P(r0,A[i+1]),P(r1,A[i+1]),P(r1,A[i])],c,0.,UP)
IX,IZ=3.9,28.4;G1,G2,G3=col('#7fa68f'),col('#f2e9d6'),col('#d99a78')
disc(IX,IZ,0,2.62,G2);disc(IX,IZ,2.48,2.62,G1,F1-.002);disc(IX,IZ,2.16,2.40,G3,F1-.002,48,lambda i:i%2);disc(IX,IZ,2.16,2.40,G1,F1-.002,48,lambda i:i%2==0);disc(IX,IZ,1.98,2.08,G1,F1-.002)
hf.lathe([(0,0),(.62,0),(.62,.08),(.58,.10),(.58,.44),(.64,.46),(.66,.52),(.58,.54),(.54,.48),(0,.48)],(IX,F1,IZ),IR,0.,32)
for i in range(16):a=i*PI/8;hf.beam((IX+.60*math.cos(a),F1+.12,IZ+.60*math.sin(a)),(IX+.60*math.cos(a),F1+.42,IZ+.60*math.sin(a)),.035,.03,IR2,0.,.006,up=(math.cos(a),0,math.sin(a)))
for i in range(40):          # 一圈木条座面
    a=i*PI/20;u=np.array([math.cos(a),0,math.sin(a)]);c=np.array([IX,F1+.43,IZ]);hf.beam(c+u*.74,c+u*1.16,.118 if i%2 else .122,.035,vary(RAIL,.035),1.,.010)
for r_ in(.80,1.10):A_=np.linspace(0,2*PI,33);hf.tube([(IX+r_*math.cos(t),F1+.395,IZ+r_*math.sin(t)) for t in A_],.018,IR2,0.,8,False)
for i in range(8):
    a=i*PI/4+.2;hf.tube([(IX+1.06*math.cos(a),F1+.40,IZ+1.06*math.sin(a)),(IX+1.0*math.cos(a),F1+.22,IZ+1.0*math.sin(a)),(IX+1.08*math.cos(a),F1+.01,IZ+1.08*math.sin(a))],.02,IR,0.,8);hf.tube([(IX+1.04*math.cos(a),F1+.38,IZ+1.04*math.sin(a)),(IX+.63*math.cos(a),F1+.30,IZ+.63*math.sin(a))],.015,IR,0.,8)
hp=mesh('hallpl','leaf')
for i in range(6):a=i*PI/3;leafblob(hp,(IX+.30*math.cos(a),F1+.66,IZ+.30*math.sin(a)),(.28,.22,.28),300,.055)
leafblob(hp,(IX,F1+1.02,IZ),(.30,.50,.30),700,.055);leafblob(hp,(IX,F1+1.55,IZ),(.20,.30,.20),260,.05)
for i in range(6):a=i*PI/3+.5;leafblob(hp,(IX+.42*math.cos(a),F1+.72,IZ+.42*math.sin(a)),(.17,.12,.17),34,.04,FLO if i%2 else [col('#fff6e8'),col('#ffe39a'),col('#f7d06a')])
li.quad([(-.3,F1-.003,36.0),(.3,F1-.003,36.0),(.3,F1-.003,36.6),(-.3,F1-.003,36.6)],G3,0.,UP)
# 感应闸机：三台，四条路，玻璃门收在机身旁边（开着）
GT_=col('#f1efe6')
for i_ in range(3):
    x_=BO[0]+(BO[1]-BO[0])*(i_+1)/4;zz=23.15;hf.box((.24,.90,1.36),(x_,F1+.47,zz),GT_,0.,.045,None,1);hf.box((.28,.05,1.40),(x_,F1+.03,zz),MT_*.9,0.,.012);hf.box((.25,.028,1.37),(x_,F1+.934,zz),IR2,0.,.012)
    for e in(-1,1):
        hf.box((.008,.50,.94),(x_+e*.121,F1+.45,zz),IR,0.,.004);hf.box((.012,.02,.94),(x_+e*.122,F1+.74,zz),col('#a9dfc4'),0.,.003)
        f=Loc((x_,F1+.948,zz+e*.44),0 if e>0 else 180,hf);f.bx(-.085,.085,.0,.014,-.10,.10,SC_,0.,.005);f.bx(-.07,.07,.014,.0155,-.085,.03,col('#8fd0b4'),0.,0.)
        for r_ in(.018,.032,.046):f.tb([(r_*math.cos(t),.0165,-.028+r_*math.sin(t)) for t in np.linspace(PI*.2,PI*.8,7)],.0028,col('#f6f1e4'),0.,4)
        hf.box((.10,.10,.012),(x_,F1+.66,zz+e*.685),SC_,0.,.004);f2=Loc((x_,F1+.66,zz+e*.692),0 if e>0 else 180,hf);f2.flat([(-.030,.006,.001),(.006,.006,.001),(.006,.028,.001),(.036,0,.001),(.006,-.028,.001),(.006,-.006,.001),(-.030,-.006,.001)],col('#a6e08f')) if 0 else [f2.flat(P_,col('#a6e08f')) for P_ in([(-.030,-.007,.001),(.006,-.007,.001),(.006,.007,.001),(-.030,.007,.001)],[(.004,-.028,.001),(.036,0,.001),(.004,.028,.001)])]
        hc.quad([(x_+e*.16,F1+.24,zz-.21),(x_+e*.16,F1+.24,zz+.21),(x_+e*.16,F1+.86,zz+.21),(x_+e*.16,F1+.86,zz-.21)],LGLASS,0.,(e,0,0));hf.box((.05,.64,.035),(x_+e*.14,F1+.55,zz-.215),MT_,0.,.008)
# 长椅、花、伞
CU_=[col(c) for c in('#8fb89f','#e6d3a8','#d99a78','#a9c6b4')]
def cbench(u,v,o):
    bench(hf,(u,34.9-v),F1,face=o);f=Loc((u,F1,34.9-v),0 if o>0 else 180,hf)
    for q in range(3):puff(f,-1.14+.76*q+.012,-.38+.76*q-.012,.420,.492,.155,.575,CU_[(q*0+int(abs(u)))%2],5)
for u in(6.8,10.4,14.,17.6):
    for v in(4.6,7.6):cbench(u,v,1 if v<6 else -1)
for u in(-20.0,):
    for v in(5.0,8.6):cbench(u,v,1 if v<6 else -1)
for x_,z_ in((-.75,22.75),(7.1,22.75),(-7.1,33.9),(1.9+.45,33.95),(-6.9,36.9),(6.9,36.9)):planter(hf,x_,F1,z_,1.2)
OW=col('#d9b27c');OWD=col('#b98a5e');CRM=col('#f3e6cc');CORL=col('#d98a66');SUNY=col('#ecc067');SGT=[col(c) for c in('#a9c6b4','#8fb89f','#9dbfa9','#86ad95')]
_g=open('/tmp/t/seafurn.py').read();_k=lambda a,b:_g[_g.index(a):_g.index(b,_g.index(a))]
exec((_k('def pot(f','def palm(')+_k('def palm(f','def bench2(')+_k('def rtab(','rug(wf,')+_k('def swaprun(','BT=(')).replace("mesh('plants','leaf')","mesh('hallpl','leaf')"))
from soft import pillow,sofa_new
def sofa_leaf(f,c,rnd,pil,w=2.0):k=w/1.776;sofa_new(f,'沙发_A@城',[c,c*1.05,c*.72,OW,None,None,rnd,rnd*.8],k);pillow(f.sub(-.50*k,.425*k,.395,0),.44,.42,.15,pil[0],pil[1])
HL=lambda x,z,a:Loc((x,F1,z),a,hf)
sofa_leaf(HL(-23.9,29.95,180),col('#7fae94'),SUNY,(WHITE,IR));sofa_leaf(HL(-23.9,26.45,0),col('#d9a184'),col('#8fb89f'),(CRM,CORL));f=HL(-23.9,28.2,0);rtab(f,.46,.44)
for i,c in enumerate((CORL,SGT[1],CRM)):f.bx(-.26+.01*i,0.-.01*i,.445+.02*i,.463+.02*i,-.11,.08,c,0.,.003)
f.lt([(0,0),(.05,0),(.065,.05),(.05,.12),(.055,.13),(.045,.13),(.04,.12),(0,.02)],.18,.44,.06,WHITE,0.,18);[leafblob(mesh('hallpl','leaf'),f.p(.18+dx,.60,.06+dz),(.07,.06,.07),26,.03) for dx,dz in((0,0),(.05,.03),(-.04,.04))]
rug(hf,-25.35,-22.45,26.9,29.5,F1+.006,(CRM,CRM,SGT[0],CRM))
def vend(f,c,seed):          # 自动贩卖机：玻璃门里一排排瓶子，旁边刷卡
    R=np.random.RandomState(seed);f.bx(-.48,.48,.05,1.86,.0,.70,c,0.,.03,1);f.bx(-.44,.44,.0,.06,.04,.64,SC_,0.,.006);f.bx(-.42,.24,.42,1.66,.690,.704,SC_,0.,.01);f.bx(-.46,.46,1.70,1.83,.695,.712,CREAM,0.,.008)
    for j in range(4):
        f.bx(-.40,.22,.46+.295*j,.475+.295*j,.700,.718,MT_,0.,.002)
        for i in range(6):k=[CORL,SUNY,col('#7fb38f'),col('#8fc8cf'),col('#f3e6cc'),col('#e39a8a')][R.randint(6)];x=-.355+.105*i;f.lt([(0,0),(.034,0),(.034,.13),(.014,.175),(.014,.20),(0,.20)],x,.476+.295*j,.712,k,0.,10);f.lt([(.0345,.05),(.0345,.10)],x,.476+.295*j,.712,WHITE,0.,10)
    f.bx(.275,.425,1.20,1.42,.695,.708,SC_,0.,.005);f.bx(.29,.41,1.27,1.405,.706,.7095,col('#8fd0b4'),0.,0.);f.bx(.29,.41,1.02,1.14,.695,.716,SC_,0.,.01);f.bx(.305,.395,1.045,1.115,.714,.7175,col('#a6e08f'),0.,.0);f.bx(-.40,.22,.16,.34,.692,.708,SC_,0.,.012);f.bx(-.40,.22,.325,.35,.70,.73,MT_,0.,.006)
vend(HL(-26.47,23.2,90),IR,3);vend(HL(-26.47,24.3,90),col('#e9dcc2'),8)
def lock2(f,nx=6,ny=3,w=3.3,h=1.95,d=.48):          # 电子寄物柜：奶油色柜身，绿门，中间一格是屏幕
    f.bx(-w/2,w/2,.07,h,0,d-.02,CREAM,0.,.014);f.bx(-w/2+.03,w/2-.03,0,.08,.02,d-.05,IR2,0.,.004);f.bx(-w/2-.03,w/2+.03,h,h+.05,0,d+.02,RB,1.,.014);cw,ch=(w-.08)/(nx+1),(h-.17)/ny
    for i in range(nx+1):
        for j in range(ny):
            x0=-w/2+.04+cw*i;y0=.11+ch*j
            if i==nx//2:continue
            f.bx(x0+.012,x0+cw-.012,y0+.012,y0+ch-.012,d-.03,d,[col('#a9c6b4'),col('#9dbfa9')][(i+j)%2],0.,.012,1);f.bx(x0+cw-.085,x0+cw-.055,y0+ch*.5-.07,y0+ch*.5+.07,d,d+.014,MT_,0.,.005);f.bx(x0+.05,x0+.13,y0+ch-.13,y0+ch-.07,d,d+.004,WHITE,0.,.002)
    x0=-w/2+.04+cw*(nx//2);f.bx(x0+.012,x0+cw-.012,.122,h-.07,d-.03,d,CREAM*.97,0.,.012,1);f.bx(x0+.06,x0+cw-.06,1.12,1.52,d-.002,d+.012,SC_,0.,.008);f.bx(x0+.08,x0+cw-.08,1.15,1.49,d+.010,d+.0135,col('#8fd0b4'),0.,0.);f.bx(x0+.14,x0+cw-.14,.96,1.05,d-.002,d+.014,SC_,0.,.006)
lock2(HL(19.48,24.65,270))
for o,a,k,w_,h_ in(((-26.98,F1+2.15,29.9),90,0,1.5,1.5),((-26.98,F1+2.15,32.2),90,2,1.5,1.5),((29.48,F1+2.2,31.2),270,1,2.6,1.5)):swaprun(lambda k=k,w_=w_,h_=h_:pic(0,0,0,1,w_,h_,k),o,a)
for x,z,h_,sd in((-26.35,25.6,1.55,1),(28.95,28.6,1.6,2),(28.95,33.8,1.45,3),(8.35,22.75,1.5,4)):f=HL(x,z,0);pot(f,0,0,.25,.42,[CORL,CRM][sd%2]);palm(f,0,0,h_,11,sd)
BBZ=[10.6,6.0,-5.6,-10.2,-14.8]
def bbench():
    for z_ in BBZ:
        for x_,f_ in((-9.55,-1),(-2.45,1)):bench(mesh('hallbf'),(z_,x_),B5,face=f_)
for x0,x1,q0,q1 in((a0,-7.7,z0_,z1_),(7.7,HX-LIN,z0_,z1_)):li.quad([(x0,F1+4.05,q0),(x1,F1+4.05,q0),(x1,F1+4.05,q1),(x0,F1+4.05,q1)],WC_,0.,(0,-1,0))
def tilefloor(x0,x1,q0,q1,s=.6):
    X=np.unique(np.r_[x0,np.arange(math.ceil(x0/s),math.floor(x1/s)+1)*s,x1]);Z=np.unique(np.r_[q0,np.arange(math.ceil(q0/s),math.floor(q1/s)+1)*s,q1])
    for a,b in zip(X,X[1:]):
        for c,d in zip(Z,Z[1:]):li.quad([(a,F1-.008,c),(b,F1-.008,c),(b,F1-.008,d),(a,F1-.008,d)],col('#efe6d2' if (round((a+b)/2//s)+round((c+d)/2//s))%2 else '#b9cdbd'),0.,UP)
tilefloor(-HX+.1,HX-.1,HZ0+.1,HZ1+.05);tilefloor(-7.9,7.9,HZ1+.05,Z2);tilefloor(BO[0],BO[1],Z3,HZ0+.1);m=mesh('hall')
for s in(-1,1):
    m.quad([(s*8,F1,HZ1),(s*8,F1,HZ1+3),(s*8,F1+4.9,HZ1+3),(s*8,F1+4.9,HZ1)],CREAM,0.,(s,0,0));m.quad([(s*8,F1,HZ0),(s*8,F1,HZ0-.35),(s*8,F1+4.9,HZ0-.35),(s*8,F1+4.9,HZ0)],CREAM,0.,(s,0,0))
    p=(10.6-4.9)/8;k=math.hypot(1,p);tiles(mesh('hall_tiles'),(s*8.6,F1+4.9-.6*p+.15,HZ0-.7),(s*8.6,F1+4.9-.6*p+.15,HZ1+3.4),np.array([-s,p,0])/k,8.6*k)
ridge(mesh('hall_tiles'),(0,F1+10.75,HZ0-.7),(0,F1+10.75,HZ1+3.4))
# 天桥厅两侧靠近山墙的小窗和门洞由天桥厅挡住；站房朝镇那边的长雨棚
# 北半边的街道贴着柱子，路还高出去一米：雨棚收窄，挂在墙上，不要柱子
def northcan(x0,x1):
    zz=HZ1;m2=mesh('hall');D=1.46;ye,yw_=F1+3.30,F1+3.63;AQ=np.linspace(0,PI,7);nn_=[np.array([0,-math.sin(a),math.cos(a)]) for a in AQ]
    for x in(-36.45,-33.15,-29.65,-26.15,-22.65,-19.17,-15.69,-12.2,-9.1):
        m2.beam((x,F1+2.42,zz+.05),(x,F1+3.52,zz+.05),.11,.07,IR,0.,.014,up=(0,0,1));curl(m2,x,zz-.02,F1+3.30,1,1.16,.80);m2.beam((x,yw_-.10,zz),(x,ye-.12,zz+D-.03),.06,.11,IR,0.,.008);m2.box((.17,.14,.13),(x,F1+2.40,zz+.055),IR2,0.,.016)
    m2.beam((x0-.05,ye-.06,zz+D),(x1+.05,ye-.06,zz+D),.06,.17,IR,0.,.012);m2.strip([[np.array([x,ye-.01,zz+D+.09])+v*.07 for v in nn_] for x in(x0-.05,x1+.05)],IR2,0.,[nn_,nn_]);n3=unit(np.array([0,D,yw_-ye]));k=round((x1-x0)/.5)
    for i in range(k):a,b=x0+(x1-x0)*i/k,x0+(x1-x0)*(i+1)/k;m2.quad([(a,ye,zz+D),(b,ye,zz+D),(b,yw_,zz),(a,yw_,zz)],vary(col('#a9c9b6'),.03),0.,n3);m2.beam((a,ye+.03,zz+D),(a,yw_+.03,zz),.02,.04,col('#93b8a4'),0.,0.)
northcan(-HX,-8.6)
for x0,x1 in((8.6,HX),):
    for s_ in(0,):
        zz=HZ1;m2=mesh('hall');n=round((x1-x0)/4.7);XX=np.linspace(x0+.5,x1-.5,n+1)
        for x in XX:column(m2,(x,F1,zz+3.4),F1+3.0,.085);curl(m2,x,zz+3.4,F1+3.0,-1,.8,.7);m2.beam((x,F1+3.55,zz),(x,F1+3.05,zz+3.9),.06,.12,IR,0.,.008)
        m2.beam((x0,F1+3.05,zz+3.4),(x1,F1+3.05,zz+3.4),.09,.16,IR,0.,.01);m2.beam((x0-.05,F1+3.08,zz+3.93),(x1+.05,F1+3.08,zz+3.93),.07,.18,IR,0.,.012);AQ=np.linspace(0,PI,7);nn_=[np.array([0,-math.sin(a),math.cos(a)]) for a in AQ];m2.strip([[np.array([x,F1+3.13,zz+4.03])+v*.07 for v in nn_] for x in(x0-.05,x1+.05)],IR2,0.,[nn_,nn_]);p=np.array([0,.5,-3.9]);L=np.linalg.norm(p);n3=unit(np.array([0,3.9,.5]));k=round((x1-x0)/.5)
        for i in range(k):a,b=x0+(x1-x0)*i/k,x0+(x1-x0)*(i+1)/k;[m2.quad([(a,F1+3.13,zz+3.9),(b,F1+3.13,zz+3.9),(b,F1+3.63,zz),(a,F1+3.63,zz)],vary(col('#a9c9b6'),.03),0.,n3*q) for q in(1,)];m2.beam((a,F1+3.16,zz+3.9),(a,F1+3.66,zz),.02,.04,col('#93b8a4'),0.,0.)
# 东口：站在仓库街那么高，天桥平着通进来；底下是石拱墙，货场在墙脚
EX0,EX1,EZ0,EZ1=-14.,2.,-33.,-23.2;EC=-6.;EV2=F1+4.3;ER=F1+9.6
def swap(fn):          # 借用沿 x 的零件，改成沿 z
    old=dict(M);M.clear();fn();new=dict(M);M.clear();M.update(old)
    for k,q in new.items():
        t=mesh(k,q.shade)
        for v,n,c,uv,kd in zip(q.v,q.n,q.c,q.uv,q.kd):t.v.append(v[:,[2,1,0]]);t.n.append(n[:,[2,1,0]]);t.c.append(c);t.uv.append(uv);t.kd.append(kd)
swap(bbench)
def awal(z,o,r,h0,c,open_=False,holes=(),k=.9):         # 尖山墙：大拱窗，或者一直开到地面的大拱门
    m=mesh('east');n3=(0,0,o);A=np.linspace(PI,0,25);top=lambda x:EV2+(ER-EV2)*(1-abs(x-EC)/8.);Q=[(EX0,h0)]+[(EC+r*math.cos(t),h0+r*k*math.sin(t)) for t in A]+[(EX1,h0)]
    H=[(q0-EX0,q1-EX0,F1,q2) for q0,q1,q2 in holes]
    if open_:H=[(EC-r-EX0,EC+r-EX0,F1,h0)]
    panel(m,(EX0,z),(EX1,z),(0,o),F1,h0,c,0.,H)
    for (a,p),(b,q) in zip(Q,Q[1:]):m.quad([(a,p,z),(b,q,z),(b,top(b),z),(a,top(a),z)],c,0.,n3)
    for (a,p),(b,q) in zip(Q[1:-1],Q[2:-1]):m.quad([(a,p,z),(b,q,z),(b,q,z-o*.35),(a,p,z-o*.35)],WHITE*.92,0.,unit(np.array([EC-(a+b)/2,h0-(p+q)/2,0])))
    V=lambda f,t,q:(EC+r*f*math.cos(t),h0+r*k*f*math.sin(t),z+o*q)
    if open_:
        for s_ in(-1,1):m.quad([(EC+s_*r,F1,z),(EC+s_*r,h0,z),(EC+s_*r,h0,z-o*.35),(EC+s_*r,F1,z-o*.35)],WHITE*.92,0.,(-s_,0,0));m.beam((EC+s_*(r+.12),F1,z+o*.03),(EC+s_*(r+.12),h0,z+o*.03),.26,.10,STONE,.2,.02,up=(0,0,1))
        for i in range(24):p,q=np.array(V(1+.12/r,A[i],.03)),np.array(V(1+.12/r,A[i+1],.03));m.beam(p,q,.10,.26,STONE,.2,.0)
    else:
        for a,b in zip(Q[1:-1],Q[2:-1]):mesh('east_clear','clear').tri([(EC,h0,z-o*.2),(*a,z-o*.2),(*b,z-o*.2)],n3,LGLASS,np.zeros((3,2)),0.)
        m.tube([V(1.,t,.02) for t in A],.11,IR,0.,8,False);m.tube([V(.42,t,-.16) for t in A],.045,IR,0.,8,False);m.tube([V(.72,t,-.16) for t in A],.032,IR,0.,8,False)
        for i in range(1,10):m.tube([V(.42 if i%2 else .08,PI*i/10,-.16),V(1,PI*i/10,-.16)],.04,IR,0.,6,False)
        m.beam((EC-r-.3,h0-.05,z+o*.05),(EC+r+.3,h0-.05,z+o*.05),.30,.20,STONE,.2,.02)
    for s_ in(-1,1):m.beam((EC+s_*8.55,EV2-.36,z+o*.28),(EC,ER+.14,z+o*.28),.5,.30,CREAM,0.,.03);quoin(m,EC+s_*8.,z,s_,o,F1+.62,EV2-.40,seed=6+s_);m.beam((EC+s_*8.4,EV2-.30-.27,z+o*.15),(EC,ER+.14-.27,z+o*.15),.30,.12,CREAM*.99,0.,.018);m.beam((EC+s_*8.62,EV2-.28,z+o*.30),(EC,ER+.30,z+o*.30),.62,.07,CREAM,0.,.014)
for a_,b_,sd in((EX0,EC-5.3,11),(EC-2.5,EC-1.6,12),(EC+1.6,EC+2.5,13),(EC+5.3,EX1,14)):sfoot(mesh('east'),(a_,EZ0),(b_,EZ0),(0,-1),F1,seed=sd)
DO=[(EC-1.5,EC+1.5,F1+3.55),(EC-5.2,EC-2.6,F1+3.55),(EC+2.6,EC+5.2,F1+3.55)]
awal(EZ0,-1,3.7,F1+4.35,CREAM,holes=DO);awal(EZ1,1,3.1,F1+2.35,CREAM,open_=True,k=.86)
m=mesh('east')
for q0,q1,h_ in DO:          # 三扇玻璃大门，中间那扇开着
    cl=mesh('east_clear','clear');z=EZ0+.18
    for x_ in(q0+.05,q1-.05):m.box((.12,3.55,.34),(x_,F1+1.775,EZ0+.12),IR,0.,.012,None,1)
    m.box((q1-q0,.14,.34),((q0+q1)/2,h_-.02,EZ0+.12),IR,0.,.012);m.box((q1-q0,.08,.2),((q0+q1)/2,F1+2.42,EZ0+.14),IR,0.,.01);cl.quad([(q0,F1+2.45,z),(q1,F1+2.45,z),(q1,h_,z),(q0,h_,z)],LGLASS,0.,(0,0,-1))
    c_=(q0+q1)/2;R_=(q1-q0)/2-.05;hb=h_-1.02;AT=np.linspace(0,PI,17);pt=lambda t,f=1.:(c_+R_*f*math.cos(t),hb+.98*f*math.sin(t))
    for a_,b_ in zip(AT,AT[1:]):
        (u,h0_),(v,h1_)=pt(a_),pt(b_)
        for zz,oz in((EZ0-.004,-1),(EZ0+.16,1)):m.quad([(u,h0_,zz),(v,h1_,zz),(v,h_+.05,zz),(u,h_+.05,zz)],CREAM,0.,(0,0,oz))
        mm=(a_+b_)/2
        m.beam((u,h0_,EZ0+.10),(v,h1_,EZ0+.10),.32,.12,IR,0.,.004,up=(0,0,1))
    for t_ in(PI*.25,PI*.5,PI*.75):m.tube([(c_,hb-.1,EZ0+.14),(*pt(t_),EZ0+.14)],.022,IR,0.,6,False)
    for s_ in(-1,1):
        a=np.array([c_+s_*(q1-q0-.2)/2,F1,z]);b=np.array([c_,F1,z]) if q0!=DO[0][0] else a+np.array([0,0,1.22]);u=b-a;L_=np.linalg.norm(u);u=u/L_;nn=unit(np.cross(u,UP))
        for h0_,h1_,t_,mt in((.04,.75,.05,col('#c99562')),):m.beam(a+u*.02+UP*.40,a+u*(L_-.02)+UP*.40,.05,.72,mt,1.,.01)
        for d_ in(.05,L_-.05):m.beam(a+u*d_+UP*.03,a+u*d_+UP*2.38,.09,.05,IR,0.,.006,up=nn)
        m.beam(a+UP*2.34+u*.02,a+UP*2.34+u*(L_-.02),.05,.09,IR,0.,.006);cl.quad([a+UP*.76,a+u*L_+UP*.76,a+u*L_+UP*2.3,a+UP*2.3],LGLASS,0.,nn);m.tube([a+u*(L_-.16)+UP*.95-nn*.05,a+u*(L_-.16)+UP*1.35-nn*.05],.014,YELLOW*.8,0.,8)
for x,o in((EX0,-1),(EX1,1)):          # 两边：一整排大玻璃，看得见里面是候车厅，上面写站名
    L_=EZ1-EZ0;g0,g1=1.25,L_-1.25;P,d=panel(m,(x,EZ0),(x,EZ1),(o,0),F1,F1+4.3,CORAL,0.,[(g0,g1,F1+.55,F1+2.95)]);cl=mesh('east_clear','clear');nn=np.array([o,0,0.])
    sfoot(m,(x,EZ0),(x,EZ1),(o,0),F1,rows=(.24,.20),seed=20+o);cornice(m,(x,EZ0),(x,EZ1),(o,0),F1+4.0)
    cl.quad([P(g0,F1+.55,-.12),P(g1,F1+.55,-.12),P(g1,F1+2.95,-.12),P(g0,F1+2.95,-.12)],LGLASS,0.,nn)
    for h_ in(.55,2.25,2.95):m.beam(P(g0,F1+h_,-.08),P(g1,F1+h_,-.08),.16,.09,IR,0.,.008)
    for q_ in np.linspace(g0,g1,7):m.beam(P(q_,F1+.55,-.08),P(q_,F1+2.95,-.08),.09,.16,IR,0.,.008,up=nn)
    m.beam(P(g0-.12,F1+.47,.08),P(g1+.12,F1+.47,.08),.24,.12,STONE,.2,.02)
    for e_ in(g0-.14,g1+.14):m.beam(P(e_,F1+.5,.04),P(e_,F1+3.1,.04),.26,.10,STONE,.2,.015,up=nn)
    m.beam(P(g0-.27,F1+3.12,.04),P(g1+.27,F1+3.12,.04),.10,.24,STONE,.2,.015)
    for q_ in(.22,L_-.22):
        for i in range(10):w_=.22 if i%2 else .16;m.beam(P(q_-w_,F1+.3+i*.40,.02),P(q_+w_,F1+.3+i*.40,.02),.07,.37,vary(STONE,.03),.2,.01) if i else None
    m.beam(P(L_/2-2.9,F1+3.68,.07),P(L_/2+2.9,F1+3.68,.07),.10,.62,CREAM,0.,.02);[m.beam(P(L_/2-2.95,F1+3.68+h_,.09),P(L_/2+2.95,F1+3.68+h_,.09),.12,.06,IR,0.,.01) for h_ in(-.33,.33)]
swap(lambda:roof('east',EZ0,EZ1,EX0,EX1,EV2,ER,.55,.45))
ei=mesh('east_in');ei.quad([(EX0,F1,EZ0),(EX1,F1,EZ0),(EX1,F1,EZ1),(EX0,F1,EZ1)],col('#dcc3a0'),.4,UP);paving(ei,EX0+.1,EX1-.1,EZ0+.1,EZ1-.05,lambda x,z:F1+.01,.62,col('#e3cfae'))
for z in np.linspace(EZ0+1.6,EZ1-1.6,4):          # 屋架
    ei.beam((EX0+.1,EV2-.05,z),(EX1-.1,EV2-.05,z),.12,.2,RB,1.,.012)
    for s_ in(-1,1):ei.beam((EC+s_*7.9,EV2-.05,z),(EC,ER-.35,z),.12,.2,RB,1.,.012)
    ei.beam((EC,EV2,z),(EC,ER-.4,z),.10,.12,RB,1.,.01,up=(0,0,1))
for x_ in(EC-3.8,EC+3.8):p=np.array([x_,F1+3.35,-28.]);m.tube([p+UP*.2,p+UP*1.0],.014,IR,0.,8);m.lathe([(.05,.24),(.12,.20),(.27,.06),(.28,.03),(.0,.08)],p,IR,0.,18);glo.lathe([(0,-.12),(.09,-.09),(.13,0),(.09,.08),(0,.1)],p,col('#fff0cf'),0.,14)
bench(ei,(EC-5.2,-24.6),F1,face=-1);bench(ei,(EC+5.2,-24.6),F1,face=-1)
EL=.36;ye_=lambda x:EV2+(ER-EV2)*(1-abs(x-EC)/8.)-.10;xa_,xb_=EX0+EL,EX1-EL
def ingab(z,o,r,h0,k,holes=(),open_=False,dep=.2):
    A=np.linspace(PI,0,25);Q=[(xa_,h0)]+[(EC+r*math.cos(t),h0+r*k*math.sin(t)) for t in A]+[(xb_,h0)];H=[(EC-r-xa_,EC+r-xa_,F1-.01,h0)] if open_ else [(a-xa_,b-xa_,F1-.01,c) for a,b,c in holes]
    panel(ei,(xa_,z),(xb_,z),(0,o),F1-.01,h0,WI,0.,H)
    for (a,p),(b,q) in zip(Q,Q[1:]):
        if b-a>1e-6:ei.quad([(a,p,z),(b,q,z),(b,ye_(b),z),(a,ye_(a),z)],WI,0.,(0,0,o))
    for (a,p),(b,q) in zip(Q[1:-1],Q[2:-1]):ei.quad([(a,p,z),(b,q,z),(b,q,z-o*dep),(a,p,z-o*dep)],WHITE*.97,0.,unit(np.array([EC-(a+b)/2,h0-(p+q)/2,0])));ei.beam((a+(a-EC)*.02,p+(p-h0)*.02,z+o*.014),(b+(b-EC)*.02,q+(q-h0)*.02,z+o*.014),.05,.12,WHITE,0.,.0,up=(0,0,1))
    if open_:
        for s_ in(-1,1):ei.beam((EC+s_*(r+.06),F1,z+o*.014),(EC+s_*(r+.06),h0,z+o*.014),.12,.05,WHITE,0.,.008,up=(0,0,1))
    else:ei.beam((EC-r-.15,h0-.02,z+o*.05),(EC+r+.15,h0-.02,z+o*.05),.18,.05,WHITE,0.,.012)
    for a,b,c in holes:winrev('z',z,a,b,F1,c,o,dep,False,ei)
ingab(EZ0+EL,1,3.7,F1+4.35,.9,[(a,b,c) for a,b,c in DO]);ingab(EZ1-.37,-1,3.1,F1+2.35,.86,(),True,.04)
for x_,o_ in((xa_,1),(xb_,-1)):
    panel(ei,(x_,EZ0+EL),(x_,EZ1-.37),(o_,0),F1-.01,ye_(x_),WI,0.,[(1.25-EL,EZ1-EZ0-1.25-EL,F1+.55,F1+2.95)]);winrev('x',x_,EZ0+1.25,EZ1-1.25,F1+.55,F1+2.95,o_,.26,True,ei)
    _W=math.hypot(EC-x_,ye_(EC)-ye_(x_));bceil(ei,lambda u,z:(x_+(EC-x_)*u/_W,ye_(x_)+(ye_(EC)-ye_(x_))*u/_W,z),EZ0+EL,EZ1-.37,_W,(),(0.,_W),unit(np.array([(1 if x_<EC else -1)*.66,-1,0])))
    ei.beam((x_+o_*.05,ye_(x_)-.03,EZ0+EL),(x_+o_*.05,ye_(x_)-.03,EZ1-.37),.12,.16,RB,1.,.012)
ei.beam((EC,ye_(EC)-.08,EZ0+EL),(EC,ye_(EC)-.08,EZ1-.37),.14,.20,RB,1.,.014)
_li=li;li=ei
for a,b in((xa_,EC-5.35),(EC-2.45,EC-1.65),(EC+1.65,EC+2.45),(EC+5.35,xb_)):skirt((a,EZ0+EL),(b,EZ0+EL),(0,1))
for a,b in((xa_,EC-3.25),(EC+3.25,xb_)):skirt((a,EZ1-.37),(b,EZ1-.37),(0,-1))
li=_li
for x_,z_ in((EC-7.1,-32.1),(EC+7.1,-32.1)):f=Loc((x_,F1+.012,z_),0,ei);pot(f,0,0,.25,.42,CORL);palm(f,0,0,1.5,11,int(abs(x_)))
def ghood(x0,x1,z0,z1,y0,y1,k_='east'):          # 门前的玻璃雨棚
    m,g=mesh(k_),mesh(k_+'_clear','clear');n=round((x1-x0)/1.25);X=np.linspace(x0,x1,n+1);nn=unit(np.array([0,abs(z1-z0),(y0-y1)*(1 if z1>z0 else -1)]))
    g.quad([(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1)],LGLASS,0.,nn)
    for i,x in enumerate(X):m.beam((x,y0,z0),(x,y1,z1),.05 if i%3 else .08,.08 if i%3 else .13,IR,0.,.006)
    for f in(0,.33,.66,1):m.beam((x0,y0+(y1-y0)*f,z0+(z1-z0)*f),(x1,y0+(y1-y0)*f,z0+(z1-z0)*f),.05 if 0<f<1 else .10,.05 if 0<f<1 else .14,IR,0.,.006)
    w=.165;cnt=round((x1-x0)/w);w=(x1-x0)/cnt
    for i in range(cnt):
        x=x0+i*w;kk=vary(CREAM,.022);q=[(x+.004,y1),(x+w-.004,y1),(x+w-.004,y1-.20),(x+w*.5,y1-.27),(x+.004,y1-.20)]
        for o in(-1,1):
            for j in(1,2,3):m.tri([(a,b,z1+(-.07)+o*.011) for a,b in(q[0],q[j],q[j+1])],(0,0,o),kk,np.zeros((3,2)),0.)
ghood(EC-7.2,EC+7.2,EZ0,EZ0-3.3,F1+4.0,F1+3.55)
for x_ in(EC-6.9,EC-1.9,EC+1.9,EC+6.9):
    column(m,(x_,F1+.02,EZ0-3.0),F1+3.45,.085);curl(m,x_,EZ0-3.0,F1+3.45,1,.85,.7)
    for e in(-1,1):
        if abs(x_+e-EC)<7:curlx(m,x_,EZ0-3.0,F1+3.45,e,.8,.65)
ghood(-3.1,3.1,Z2,Z2+1.9,F1+3.66,F1+3.50,'hall')          # 正门的雨棚，挂在墙上，不落柱
mh=mesh('hall');mh.beam((-3.25,F1+3.62,Z2+.07),(3.25,F1+3.62,Z2+.07),.16,.26,IR2,0.,.018);mh.beam((-3.2,F1+3.46,Z2+1.90),(3.2,F1+3.46,Z2+1.90),.12,.22,IR,0.,.018)
for s_ in(-1,1):mh.beam((s_*3.14,F1+3.60,Z2),(s_*3.14,F1+3.44,Z2+1.94),.10,.22,IR,0.,.016)
AQ=np.linspace(0,PI,9);nn_=[np.array([0,-math.sin(a),math.cos(a)]) for a in AQ];mh.strip([[np.array([x,F1+3.58,Z2+2.03])+v*.085 for v in nn_] for x in(-3.25,3.25)],IR2,0.,[nn_,nn_])
for x_ in(-2.95,2.95):
    cast(mh,x_,[(Z2+.10,F1+2.45),(Z2+.16,F1+2.85),(Z2+.55,F1+3.24),(Z2+1.25,F1+3.40),(Z2+1.80,F1+3.42)],.075,[.085,.075,.065,.055,.05],IR);cast(mh,x_,[(Z2+.16,F1+3.30),(Z2+.40,F1+3.30),(Z2+.52,F1+3.14),(Z2+.43,F1+2.99),(Z2+.30,F1+3.02),(Z2+.32,F1+3.12)],.05,[.042,.038,.034,.03,.026,.02],IR);mh.beam((x_,F1+2.36,Z2+.08),(x_,F1+3.55,Z2+.08),.13,.12,IR,0.,.016,up=(0,0,1));mh.box((.20,.16,.20),(x_,F1+2.34,Z2+.08),STONE,.2,.02)
zq_=Z2+2.0;yq_=F1+4.13
mh.box((5.1,.86,.20),(0,yq_,zq_),IR2,0.,.03);mh.box((4.86,.66,.24),(0,yq_,zq_),CREAM,0.,.012)
for h_ in(-.40,.40):mh.box((5.24,.11,.30),(0,yq_+h_,zq_),IR,0.,.022)
for s_ in(-1,1):mh.box((.11,.91,.30),(s_*2.57,yq_,zq_),IR,0.,.022)
mh.box((5.44,.06,.40),(0,yq_+.49,zq_),IR2,0.,.018)
for h_ in(-.285,.285):[mh.box((4.62,.016,.01),(0,yq_+h_,zq_+e*.122),YELLOW*.82,0.,0.) for e in(-1,1)]
for s_ in(-1,1):[mh.box((.016,.586,.01),(s_*2.31,yq_,zq_+e*.122),YELLOW*.82,0.,0.) for e in(-1,1)]
for s_ in(-1,1):leafpair(mh,np.array([s_*1.86,yq_-.10,zq_+.13]),(1,0,0),.17,IR);[mh.beam((s_*q_,F1+3.5,zq_-.06),(s_*q_,yq_-.3,zq_-.06),.07,.07,IR,0.,.01,up=(0,0,1)) for q_ in(.9,2.3)]
# 站名：立在雨棚前沿的长牌
zs_=EZ0-3.35;m.box((7.4,.92,.20),(EC,F1+4.18,zs_),CREAM,0.,.02);[m.box((7.56,.10,.28),(EC,F1+4.18+h_,zs_),IR,0.,.02) for h_ in(-.47,.47)];[m.box((.10,1.0,.28),(EC+s_*3.73,F1+4.18,zs_),IR,0.,.02) for s_ in(-1,1)];m.box((7.7,.06,.36),(EC,F1+4.70,zs_),IR2,0.,.014)
clk_=(EC,F1+4.18)
# 底下的石墙，跟西边那面同一种拱
wte=lambda x:float(np.interp(x,[-60,-14,2,25,42],[5.5,4.98,4.98,4.4,3.7]))
awall(EX0,EX1,EZ1-.32,lambda x:4.98,'ewall',5.33,1)
for x_,s_ in((EX0,-1),(EX1,1)):masonry(mesh('ewall'),(x_,EZ0+.3),(x_,EZ1),lambda x,z:4.9,lambda x,z:.1,(s_,0),.42,STONE2,(.7,1.25));mesh('ewall').beam((x_+s_*.06,4.9,EZ0),(x_+s_*.06,4.9,EZ1+.1),.3,.24,STONE,.2,.02)
awall(-40.,EX0,-33.,wte,'ewall',5.2,1);awall(EX1,42.,-33.,wte,'ewall',5.2,1)
irail(mesh('erail'),[(-39.8,wte(-40),-33.05),(EX0-.3,5.,-33.05)],h=1.12);irail(mesh('erail'),[(EX1+.3,5.,-33.05),(25,wte(25),-33.05),(41.8,wte(42),-33.05)],h=1.12)
# 门口的小广场，平着接到仓库街的人行道
yp=lambda x,z:F1+.02+(hg(x,zst(x))+.10-F1-.02)*np.clip((EZ0-z)/(EZ0-zst(x)),0,1)
import pickle
from scipy.ndimage import map_coordinates as _mc,gaussian_filter as _gf
_R=pickle.load(open('/tmp/t/r_小叶镇.pkl','rb'));_G=_gf(np.maximum(_R['h'],-12),.8);hg=lambda x,z:float(np.interp(x,[-60,-40,-30,-20,-10,0,10,20,30,40],[70.95,70.9,70.9,70.8,70.6,70.3,69.9,69.6,69.2,68.8]))-65.1
from shapely.geometry import LineString as _L,box as _b
from shapely.ops import unary_union as _u
_K={k:_u([g for g,p in _R['路面'] if p.get('material')==k and g.intersects(_b(9360,7050,9400,7180))]).intersection(_b(9360,7050,9400,7180)) for k in('柏油（大街）','人行道石板')}
def _cut(k,x):q=_K[k].intersection(_L([(9362,x+7115),(9400,x+7115)]));return sorted([sorted((9333-c.bounds[0],9333-c.bounds[2])) for c in getattr(q,'geoms',[q]) if c.length>1],reverse=True)
_X=np.linspace(-44,40,69);_E=[]
for x in _X:
    w_=_cut('人行道石板',x);a_=_cut('柏油（大街）',x);_E.append((w_[0][1],w_[0][0]) if w_ else (np.nan,np.nan))
_E=np.array(_E);zst=lambda x:float(np.interp(x,_X[~np.isnan(_E[:,0])],_E[~np.isnan(_E[:,0]),0]));zkb=lambda x:float(np.interp(x,_X[~np.isnan(_E[:,1])],_E[~np.isnan(_E[:,1]),1]))
J_=lambda x:0
print('street',[(round(x),round(zst(x),1),round(zkb(x),1),round(hg(x,zst(x)),2)) for x in(-40,-20,-6,8,30)])
def flags(x0,x1,zo,z1,yf,c):          # 沿 z 收在斜的边上，角的高度和邻砖一样
    m=mesh('plaza')
    n=round((x1-x0)/.8);X=np.linspace(x0,x1,n+1);rows=9
    for i in range(n):
        a,b=X[i],X[i+1];nr=max(2,round(abs(z1-zo((a+b)/2))/.8))
        for j in range(nr):
            o=.5*(i%2);lo=lambda x,t:zo(x)+(z1-zo(x))*min(1,max(0,t));t0,t1=(j-o)/nr,(j+1-o)/nr
            if t0<0:t0=0
            if j==nr-1:t1=1.
            g=.004;q=[(x_,yf(x_,lo(x_,t)),lo(x_,t)+e*g) for x_,t,e in((a+g,t0,1),(b-g,t0,1),(b-g,t1,-1),(a+g,t1,-1))];m.quad(q,vary(c,.05),.4,UP)
    for i in range(n):a,b=X[i],X[i+1];m.quad([(a,yf(a,zo(a))-.012,zo(a)),(b,yf(b,zo(b))-.012,zo(b)),(b,yf(b,z1)-.012,z1),(a,yf(a,z1)-.012,z1)],c*.72,.4,UP)
Xp=np.linspace(-20,9.76,25)
flags(-20.,10.,zst,-33.02,yp,STONE*1.03)
Xs=np.linspace(-38,40,65)
for a,b in zip(Xs,Xs[1:]):          # 仓库街这边的人行道和路边石
    c_=(a+b)/2;yk=lambda x,z:hg(x,z)+.10
    mesh('walk').beam((a+.004,yk(a,zkb(a))-.10,zkb(a)+.09),(b-.004,yk(b,zkb(b))-.10,zkb(b)+.09),.2,.24,vary(STONE,.03),.2,.02)
flags(-44.,40.,lambda x:zkb(x)+.18,0,yk,col('#dccfb6')) if 0 else None
_f=lambda x:zkb(x)+.18
def walk(x0,x1):
    m=mesh('walk');n=round((x1-x0)/.8);X=np.linspace(x0,x1,n+1);c=col('#dccfb6')
    for i in range(n):
        a,b=X[i],X[i+1]
        for j in range(4):
            g=.004;q=[]
            for x_,t,e in((a+g,j/4,1),(b-g,j/4,1),(b-g,(j+1)/4,-1),(a+g,(j+1)/4,-1)):z_=_f(x_)+(zst(x_)-_f(x_))*t+e*g;q.append((x_,yk(x_,z_),z_))
            m.quad(q,vary(c,.04),.4,UP)
        m.quad([(x_,yk(x_,z_)-.012,z_) for x_,z_ in((a,_f(a)),(b,_f(b)),(b,zst(b)),(a,zst(a)))],c*.72,.4,UP)
walk(-38.,40.)
mesh('plaza')
for a_,b_ in zip(np.linspace(-40,42,83)[:-1],np.linspace(-40,42,83)[1:]):          # 墙头后面补平的草边
    if b_<EX0+.1 or a_>EX1-.1:mesh('lawn').quad([(a_,wte(a_)-.02,-35.2),(b_,wte(b_)-.02,-35.2),(b_,wte(b_)-.02,-33.05),(a_,wte(a_)-.02,-33.05)],col('#9cc06a'),.2,UP)
for x0_,x1_ in((-39.5,EX0-.8),(EX1+.8,41.5)):          # 栏杆前一排矮树篱
    n_=int((x1_-x0_)/.3)
    for i in range(n_):x_=x0_+(x1_-x0_)*i/n_;leafblob(mesh('plants','leaf'),(x_,wte(x_)+.42,-33.75),(.32,.48,.36),130,.06)
for x_,z_ in((-17.6,-36.2),(8.2,-38.4)):          # 两棵树的石边花坛
    y_=yp(x_,z_)
    for s_ in(-1,1):mesh('plaza').box((2.3,.92,.22),(x_,y_-.04,z_+s_*1.04),STONE,.2,.03);mesh('plaza').box((.22,.92,1.9),(x_+s_*1.04,y_-.04,z_),STONE,.2,.03)
    mesh('plaza').quad([(x_-1,y_+.34,z_-1),(x_+1,y_+.34,z_-1),(x_+1,y_+.34,z_+1),(x_-1,y_+.34,z_+1)],col('#8c6f55'),.2,UP)
    for i in range(16):a_=i*.39;leafblob(mesh('plants','leaf'),(x_+.7*math.cos(a_),y_+.44,z_+.7*math.sin(a_)),(.22,.14,.22),60,.05);leafblob(mesh('plants','leaf'),(x_+.7*math.cos(a_),y_+.5,z_+.7*math.sin(a_)),(.22,.12,.22),24,.036,FLO)
for s_ in(-1,1):mesh('walk').box((1.3,.30,1.3),(-4.4+s_*2.5,hg(-4.4,0)-.03,-49.9),STONE,.2,.05)          # 过街中间的安全岛
bench(mesh('plaza'),(-12.75,-33.55),F1+.02,face=-1);bench(mesh('plaza'),(.75,-33.55),F1+.02,face=-1)
for x_ in(EC-1.9,EC+1.9):planter(mesh('plaza'),x_,F1+.02,-33.6,1.1)
# 货棚：木墙、绿滑门、红瓦、伸到月台上的檐
def shed(x0,x1):
    m=mesh('shed');z0,z1=-31.4,-24.5;F=.3;P,d=panel(m,(x0,z1),(x1,z1),(0,1),F,F+3.2,col('#dcae7d'),1.3+.2,[],0.);n=round((x1-x0)/5.);n3=np.array([0,0,1.])
    for x,o in((x0,-1),(x1,1)):
        P2,d2=panel(m,(x,z0),(x,z1),(o,0),F,F+3.2,col('#dcae7d'),1.3+.2);gab(m,x,z0,z1,F+3.2,F+5.3,o,col('#dcae7d'),1.3+.2);nx=np.array([o,0,0.])
        for q_ in(.1,3.45,6.8):m.beam(P2(q_,F,.04),P2(q_,F+3.2+(1.9 if q_==3.45 else 0),.04),.2,.10,POST,1.,.01,up=nx)
        for h_ in(1.0,3.2):m.beam(P2(0,F+h_,.04),P2(6.9,F+h_,.04),.10,.18,POST,1.,.01)
        for c_ in(1.78,5.12):m.quad([P2(c_-.75,F+1.25,.02),P2(c_+.75,F+1.25,.02),P2(c_+.75,F+2.55,.02),P2(c_-.75,F+2.55,.02)],col('#8fa8bc')*.75,0.,nx);win(m,gg,lambda a_,b_,q=0.,P2=P2:P2(a_,b_,q+.17),d2,(o,0),(c_-.7,c_+.7,F+1.3,F+2.5),True)
    panel(m,(x0,z0),(x1,z0),(0,-1),F,F+3.2,col('#dcae7d'),1.3+.2)
    for i in range(n+1):s=(x1-x0)*i/n;m.beam(P(s,F,.05),P(s,F+3.2,.05),.2,.16,POST,1.,.012,up=n3);column(m,(x0+s*.98+.3,F,-22.9),F+2.65,.08);m.beam((x0+s*.98+.3,F+2.7,-22.3),(x0+s*.98+.3,F+3.1,z1),.08,.14,IR,0.,.008)
    for i in range(n):
        c=(x1-x0)*(i+.5)/n
        if i%2==0:
            for e in(-1,1):
                a,b=sorted((c,c+e*1.35));m.quad([P(a+.01,F+.05,.09),P(b-.01,F+.05,.09),P(b-.01,F+2.5,.09),P(a+.01,F+2.5,.09)],vary(IR,.02),1.3+.15,n3,grain=UP);[m.beam(P(a,F+h,.10),P(b,F+h,.10),.12,.05,IR2,0.,.008,up=n3) for h in(.15,1.3,2.4)];m.beam(P(a+.05,F+.15,.10),P(b-.05,F+1.5,.10),.12,.05,IR2,0.,.008,up=n3)
            m.beam(P(c-2.4,F+2.6,.12),P(c+2.4,F+2.6,.12),.10,.08,IR2,0.,.01)
        else:win(m,gg,P,d,(0,1),(c-.75,c+.75,F+1.3,F+2.5),False)
    roof('shed',x0,x1,z0,z1,F+3.2,F+5.3,.3,.5);p=.45/2.2;k=math.hypot(1,p);tiles(mesh('shed_tiles'),(x0-.5,F+2.75,-22.2),(x1+.5,F+2.75,-22.2),np.array([0,p,-1])/k,2.4*k);m.beam((x0-.5,F+2.65,-22.25),(x1+.5,F+2.65,-22.25),.06,.18,CREAM,0.,.01)
shed(5.,33.);shed(-32.,-17.)
for i in range(13):          # 货：木箱、麻袋、牛奶桶
    x=rng.choice([8,14,22,28,-20,-26])+rng.uniform(-1.2,1.2);s=rng.uniform(.5,.75);T_.box((s*1.3,s,s),(x,.3+s/2,-23.7+rng.uniform(-.2,.2)),vary(col('#cda06c'),.08),1.3+.16,.012)
# 南边的绿铁天桥
def fbridge(xa,xb,za,zb,y):
    m,r=mesh('fbr'),mesh('fbr')
    m.box((xb-xa,.10,zb-za),((xa+xb)/2,y-.05,(za+zb)/2),col('#d6b083'),1.3+.15,.0)
    for x in(xa,xb):
        q=np.linspace(za,zb,round((zb-za)/1.25)+1);u0,u1=(za,q[-4]) if x==xa else (q[3],zb);m.beam((x,y-.12,za),(x,y-.12,zb),.12,.14,IR,0.,.01);m.beam((x,y+1.25,u0),(x,y+1.25,u1),.12,.14,IR,0.,.01)          # 在楼梯口断开，走得过去
        q=[a for a in q if u0-.01<=a<=u1+.01]
        for a,b in zip(q,q[1:]):m.beam((x,y-.1,a),(x,y+1.25,b),.05,.04,IR,0.,.005);m.beam((x,y+1.25,a),(x,y-.1,b),.05,.04,IR,0.,.005)
        for a in q:m.beam((x,y-.1,a),(x,y+1.25,a),.07,.07,IR,0.,.006,up=(1,0,0))
        m.beam((x,y+1.36,u0),(x,y+1.36,u1),.08,.05,RAIL,1.05,.014)
        irail(r,[(x,y,.85),(x,y,u0)] if x==xb else [(x,y,u1),(x,y,15.65)],1.2,leaf=False,foot=False)
    for z in(za,zb):irail(r,[(xa,y,z),(xb,y,z)],1.2,leaf=False,foot=False)
    for z in(za+.4,za+3.0,zb-3.0,zb-.4):
        for x in(xa,xb):b=0. if z>8 else .15;column(m,(x,b,z),y-.18,.12)
    for z in(za+3.0,zb-3.):
        for x in(xa,xb):[curl(m,x,z,y-.18,s,1.2,1.,.06) for s in(-1,1)]
fbridge(56,59.4,-1.9,18.4,5.2)
def fst(zc,base,x0=59.4,d=1):          # 天桥的楼梯，不加玻璃。d=-1 往北下
    m=mesh('fbr');w=2.4;n=15;run=.30;rise=(5.2-base)/(2*n);x=x0;h=5.2;pts=[(x,h)]
    for f in range(2):
        for i in range(n):h-=rise;m.box((run+.03,.06,w-.12),(x+d*run/2,h-.03,zc),vary(STONE,.03),.2,.008,None,2);m.box((.05,.006,w-.16),(x+d*(run-.03),h+.001,zc),YELLOW*.97,0.,0.);m.box((.02,rise-.05,w-.16),(x+d*.005,h+rise/2-.01,zc),IR2,0.,.0);x+=d*run
        pts.append((x,h))
        if f==0:m.box((1.4,.12,w),(x+d*.7,h-.06,zc),STONE,.2,.01);x+=d*1.4;pts.append((x,h));[column(m,(x-d*.7,base,z),h-.2,.08) for z in(zc-w/2+.05,zc+w/2-.05)]
    for z in(zc-w/2+.05,zc+w/2-.05):
        for (a,p),(b,q) in zip(pts,pts[1:]):m.beam((a,p-.15,z),(b,q-.15,z),.09,.36,IR,0.,.01);irail(m,[(a+d*.03,p+.03,z),(b-d*.03,q+.03,z)],1.0,1.6,leaf=False,foot=False,last=b==pts[-1][0])
fst(16.9,0.,56.,-1);fst(-.4,.15)
# 轨道：三条
def track(z0,ry,a0,a1,sd,main=True):
    m=mesh('track');xs=np.arange(a0,a1+1,4.);Bc=col('#cdc3b6');prof=[(-2.9,-1.0),(-1.75,-.24),(1.75,-.24),(2.9,-1.0)]
    for a,b in zip(xs,xs[1:]):
        for (p,h),(q,j) in zip(prof,prof[1:]):m.quad([(a,ry+h,z0+p),(a,ry+j,z0+q),(b,ry+j,z0+q),(b,ry+h,z0+p)],Bc*.88,.2,unit((0,q-p,-(j-h))))
    for i in range(int((a1-a0)/.62)):
        x=a0+i*.62;m.box((.25,.16,2.5),(x,ry-.235,z0),vary(col('#a98d74'),.07),1.,.018,None,2,('-y',))
        if -65<x<95:
            for z in(-.7825,.7825):m.box((.17,.022,.30),(x,ry-.146,z0+z),IRON*.95,0.,.004)
    P=[(-.07,-.14),(-.07,-.125),(-.012,-.105),(-.012,-.045),(-.036,-.035),(-.036,-.006),(-.026,0),(.026,0),(.036,-.006),(.036,-.035),(.012,-.045),(.012,-.105),(.07,-.125),(.07,-.14)]
    for z in(-.7525,.7525):
        for a,b in zip(xs,xs[1:]):
            for (p,h),(q,j) in zip(P,P[1:]):m.quad([(a,ry+h,z0+z+p),(a,ry+j,z0+z+q),(b,ry+j,z0+z+q),(b,ry+h,z0+z+p)],col('#dfe3ea') if h==0 and j==0 else col('#a9a4a8') if h>-.04 and j>-.04 else col('#8a7468'),0.,unit((0,q-p,-(j-h))))
    s=mesh('stones');n=90000 if sd==1 else 30000
    x=np.where(rng.random(n)<.62,rng.uniform(-6,42,n),rng.uniform(-70,95,n)) if sd==1 else rng.uniform(-70,95,n);z=rng.uniform(-1.95,1.95,n);k=(x-a0)/.62;ok=~((np.abs(k-np.round(k))*.62<.14)&(np.abs(z)<1.24))&~(np.abs(np.abs(z)-.7525)<.09);x,z=x[ok],z[ok];n=len(x);r=rng.uniform(.026,.055,n);y=ry-.225+rng.uniform(-.005,.03,n)-np.maximum(0,np.abs(z)-1.7)*.4;a=rng.uniform(0,6.3,n)
    T=[np.stack([x+r*np.cos(a+t)*rng.uniform(.75,1.2,n),y+r*rng.uniform(-.1,.3,n),z0+z+r*np.sin(a+t)*rng.uniform(.75,1.2,n)],1) for t in(0,1.6,3.1,4.7)];p=np.stack([x+rng.uniform(-.3,.3,n)*r,y+r*rng.uniform(.6,.95,n),z0+z+rng.uniform(-.3,.3,n)*r],1);C=np.clip(Bc*rng.uniform(.80,1.10,n)[:,None],0,1)
    for j in range(4):q=np.stack([p,T[(j+1)%4],T[j]],1);N=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);N=unit(N*np.where(N[:,1:2]>0,1,-1));s.tri(q.reshape(-1,3),np.repeat(N,3,0),np.repeat(C,3,0),np.zeros((3*n,2)),0.)
track(8.0,-1.10,-190,210,1);track(-8.55,-.80,-190,210,2);track(-19.0,-.80,-60,70,3)
# 时刻表和路线图，挂在盲拱里，每个月台半边一块
def table(xc):
    z=21.93;m=T_;m.box((2.3,1.5,.08),(xc,1.75,z),IR,0.,.012);m.box((2.12,1.32,.02),(xc,1.75,z-.045),col('#fbf5e6'),0.,.0)
    m.box((2.12,.16,.006),(xc,2.33,z-.057),col('#8dbb74'),0.,0.)
    for r_ in range(9):
        h=2.16-r_*.118;m.box((1.22,.008,.004),(xc-.40,h-.05,z-.057),col('#cfc6b2'),0.,0.)
        for c_ in range(8):
            if rng.random()<.8:m.box((rng.uniform(.06,.10),.035,.004),(xc-.94+c_*.15,h,z-.057),col('#5b6a63'),0.,0.)
    for k,(c,pts_) in enumerate((('#d2705a',[(.35,.45),(.55,.2),(.55,-.2),(.85,-.45)]),('#5f9078',[(.32,-.1),(.6,-.1),(.9,.25)]))):
        q=[(xc+a,1.72+b,z-.06) for a,b in pts_];m.tube(q,.014,col(c),0.,6)
        for p in q:m.lathe([(0,-.03),(.03,0),(0,.03)],p,WHITE,0.,10)
_n=round((Wx1+3+59.8)/5.2);_b=(Wx1+3+59.8)/_n
for x in(20.,-24.):table(-59.8+_b*(math.floor((x+59.8)/_b)+.5))
for L_ in(SIGNS,CLOCKS):
    for q in L_:q[2]=float(warp(np.array([q[:3]],float))[0,2])
save('/tmp/t/leaf',dict(east=[EC,F1+4.18,float(warp(np.array([[EC,0,zs_-.055]]))[0,2])],trees=[(-17.6,float(yp(-17.6,-36.2))+.3,-36.2),(8.2,float(yp(8.2,-38.4))+.3,-38.4)],signs=SIGNS,clocks=CLOCKS),warp)

exec(open('/tmp/t/leafwalk.py').read())

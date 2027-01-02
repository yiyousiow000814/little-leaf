# 森林车站细模型：python3 forst.py -> forst.npz/json。x 沿轨道往南，z 往西（站房那边）为正，y=0 是月台边，海拔 76.80。原点 X 3988，Z 7840
import json,math,sys,numpy as np
from lkit import *
import lkit
exec(open('/tmp/t/calm.py').read())
WARP=lambda v:v
SG,SG2=col('#cfcfbb'),col('#b7b8a2')                       # 灰里带一点绿的石头
LOGC=[col(c) for c in('#c28f5e','#b98556','#c99a68')];BRD=col('#ab7c50');TRK=col('#a88463');DKW=col('#7a5a41');LTW=col('#d9b483');SH=[col('#8d7d66'),col('#978670'),col('#7f7561')];MOSS=col('#84935a')
FG=-3.9                                                    # 站房和站前木平台的地面 72.90
FERN=[col(c) for c in('#7fae5c','#8fbb60','#6a9a55')]
yp=lambda x,z:0.
DOT=mesh('dots','dots')
def shingles(m,a,b,up,L,moss=.35,w=.17,e=.21,c=None):       # 木瓦：一片片宽窄不一，有的长青苔
    a,b,up=[np.asarray(v,float) for v in(a,b,up)];ln=np.linalg.norm(b-a);d=(b-a)/ln;N=unit(np.cross(d,up));N=N if N[1]>0 else -N;base=SH[0] if c is None else c
    m.quad([a,b,b+up*L,a+up*L],base*.80,0.,N)
    if lkit.TMODE=='far':return
    nr=math.ceil(L/e);ph=rng.uniform(0,6,4)
    for j in range(nr):
        s0=j*e-.02;s1=min(s0+e*1.3,L);cuts=[0.]
        while cuts[-1]<ln-.01:q=cuts[-1]+rng.uniform(.6,1.4)*w;cuts.append(ln if ln-q<w*.5 else q)
        u0,u1=np.array(cuts[:-1])+.004,np.array(cuts[1:])-.004;n=len(u0);dy=rng.uniform(-.022,.022,n)
        P=lambda u,s,h:a+d*np.asarray(u)[:,None]+up*(np.asarray(s)*np.ones(n))[:,None]+N*h
        A,B,C_,D=P(u0,s0+dy,.050),P(u1,s0+dy,.050),P(u1,s1,.016),P(u0,s1,.016);E_,F_=P(u0,s0+dy,.024),P(u1,s0+dy,.024)
        k=np.array([SH[i] for i in rng.integers(0,3,n)]) if c is None else np.repeat(c[None],n,0)
        uu=(u0+u1)/2;g=np.sin(uu*.7+ph[0]+j*.21)*np.sin(j*.33+ph[1]+uu*.23)+.35*np.sin(uu*2.1+ph[2]);t=np.clip((g-1+2.*moss)*1.1+rng.normal(0,.12,n),0,.85)[:,None];k=k*(1-t)+MOSS*t;k=np.clip(k*(1+rng.normal(0,.05,n))[:,None],0,1)
        for p,q,r_,cc,nn in((A,B,C_,k,N),(A,C_,D,k,N),(E_,F_,B,k*.7,unit(-up+N*.3)),(E_,B,A,k*.7,unit(-up+N*.3))):m.tri(np.stack([p,q,r_],1).reshape(-1,3),nn,np.repeat(cc,3,0),np.zeros((3*n,2)),.35)
def log(m,a,b,r,c=None,n=10,cut=True):                      # 一根圆木，两头看得到锯口
    c=vary(LOGC[rng.integers(3)],.03) if c is None else c;a,b=np.asarray(a,float),np.asarray(b,float);m.tube([a,b],r,c,1.,n,False)
    if cut:
        d=unit(b-a);t=np.array([0,1.,0]) if abs(d[1])<.9 else np.array([1.,0,0]);u=unit(np.cross(d,t));v=np.cross(d,u)
        for p,s in((a,-1),(b,1)):
            for rr,k,o in((r,LTW*.82,0),(r*.82,LTW,.002),(r*.45,LTW*.93,.004)):
                R=[p+d*s*o+(u*math.cos(q)+v*math.sin(q))*rr for q in np.linspace(0,2*PI,n+1)]
                for x_,y_ in zip(R,R[1:]):m.tri([p+d*s*o,x_,y_],d*s,k,np.zeros((3,2)),0.)
def trunk(m,x,z,y0,y1,r=.19,fork=1.5,seed=0,base=True,arms=(1,1,1,1),spread=(.95,.8),tip=(.02,.02,.02,.02)):     # 整根树干做的柱子，上面自然分出几条枝托住梁
    R=np.random.RandomState(int(abs(x*31+z*17))+seed);k=TRK*(1+R.uniform(-.05,.05));n=7;t=np.linspace(0,1,n);bx,bz=R.uniform(-.035,.035,2)
    P=np.stack([x+bx*np.sin(t*PI)+.01*np.sin(t*9),y0+(y1-y0)*t,z+bz*np.sin(t*PI)],1);rr=r*(1.14-.34*t+.10*np.exp(-t*9));m.tube(P,list(rr),k,1.,14,False)
    if base:m.lathe([(0,0),(r*1.95,0),(r*1.9,.10),(r*1.65,.17),(0,.18)],(x,y0,z),SG*.98,.2,14)
    for i,(dx,dz) in enumerate(((1,0),(-1,0),(0,1),(0,-1))):
        if not arms[i]:continue
        L=spread[0] if dx else spread[1];h0=y1-fork*R.uniform(.62,.78)*(1 if dx else .85);s=np.linspace(0,1,7);Q=np.stack([x+dx*(r*.55+(L-r*.55)*s**1.35)+.02*np.sin(s*5),h0+(y1-h0+tip[i])*(s**.80),z+dz*(r*.55+(L-r*.55)*s**1.35)],1);m.tube(Q,list(np.linspace(r*.50,r*.34,7)),k*.97,1.,10,False)
        m.lathe([(0,0),(r*.2,.02),(0,.05)],(Q[2][0],Q[2][1]+r*.42,Q[2][2]),k*.8,1.,8)          # 树节
def lrail(m,path,h=1.12,bay=1.9,first=True,last=True,foot=0.):       # 圆木护栏：去皮小圆木，竖条很密
    path=[np.asarray(p,float) for p in path];c=TRK*1.04
    for si,(a,b) in enumerate(zip(path,path[1:])):
        L=np.linalg.norm(b-a);n=max(1,round(L/bay))
        for i in range(n+1):
            if (i==0 and not(first and si==0)) or (i==n and si==len(path)-2 and not last):continue
            p=a+(b-a)*i/n;m.tube([p-UP*foot,p+UP*(h+.06),p+UP*(h+.10)],[.068,.062,.03],vary(c,.04),1.,10,True)
        for y,r in((h-.04,.042),(.16,.032)):m.tube([a+UP*y,b+UP*y],r,vary(c,.03),1.,8,False)
        k=round(L/.128)
        for i in range(k):
            q=a+(b-a)*(i+.5)/k;j=rng.uniform(-.006,.006,2);m.tube([q+UP*.16,q+UP*(h-.04)+[j[0],0,j[1]]],.0165,vary(LTW*.93,.05),1.,6,False)
WINL=[];WTAG=['h'];DOORL=[]
def fwin(m,g,P,d,o,q,shut=False,box=False,sw=.46):                 # 木框十字窗；玻璃是透明的
    s0,s1,h0,h1=q;n3=np.array([o[0],0,o[1]]);WINL.append((P,o,q,WTAG[0],h0>F2 if 'F2' in globals() else False));mesh('win_clear','clear').quad([P(s0,h0,-.10),P(s1,h0,-.10),P(s1,h1,-.10),P(s0,h1,-.10)],LGLASS,0.,n3)
    for s,e in((s0,1),(s1,-1)):m.quad([P(s,h0,.12),P(s,h1,.12),P(s,h1,-.14),P(s,h0,-.14)],DKW,1.,d*e)
    B=lambda sa,ha,sb,hb,w,k,z,c=DKW:m.beam(P(sa,ha,z),P(sb,hb,z),w,k,vary(c,.03),1.,.008,up=n3)
    for s in(s0-.05,s1+.05):B(s,h0-.06,s,h1+.08,.13,.09,.13)
    B(s0-.16,h1+.10,s1+.16,h1+.10,.16,.13,.14);B(s0-.18,h0-.07,s1+.18,h0-.07,.09,.26,.16)
    c=(s0+s1)/2;B(c,h0,c,h1,.05,.05,-.08,LTW)
    if h1-h0>1.:hm=h0+(h1-h0)*.6;B(s0,hm,s1,hm,.05,.05,-.08,LTW)
    for s in(s0+.03,s1-.03):B(s,h0,s,h1,.06,.05,-.08,LTW)
    for h in(h0+.03,h1-.03):B(s0,h,s1,h,.06,.05,-.08,LTW)
    if shut:
        w=(s1-s0)*sw
        for e,s in((-1,s0-.13),(1,s1+.13)):
            a,b=sorted((s,s+e*w))
            for i in range(4):u=a+(b-a)*(i+.5)/4;B(u,h0-.02,u,h1+.02,(b-a)/4-.008,.035,.07,col('#7c8f5e'))
            for h in(h0+.18,h1-.18):B(a+.02,h,b-.02,h,.09,.03,.10,col('#6d8052'))
    if box:
        B(s0,h0-.30,s1,h0-.30,.24,.26,.28,DKW*1.1);f=mesh('plants','leaf')
        for i in range(5):p=P(s0+(s1-s0)*(i+.5)/5,h0-.10,.28);leafblob(f,p,(.17,.13,.14),110,.05,FERN);leafblob(f,p+UP*.05,(.18,.13,.15),24,.036,FLO2)
FLO2=[col(c) for c in('#fff3e6','#f6d27a','#f0a68c')]
def logwall(a,b,out,h0,h1,holes=(),r=.135,ends=(.26,.26),m=None,off=0.):       # 叠原木的墙，墙角的木头交叉伸出去
    m=m or mesh('logs');a,b=np.array(a,float),np.array(b,float);L=np.linalg.norm(b-a);d=(b-a)/L;o=np.array(out,float);n=round((h1-h0)/(2*r*.93));dh=(h1-h0)/n
    P=lambda s,h,q=0.:np.array([a[0]+d[0]*s+o[0]*q,h,a[1]+d[1]*s+o[1]*q])
    panel(m,a,b,out,h0,h1,DKW*.8,1.,-.03,holes) if 0 else panel(m,a,b,out,h0,h1,DKW*.8,1.,holes,-.03)
    for i in range(n):
        h=h0+dh*(i+.5)+off;cut=sorted([(q[0]-.02,q[1]+.02) for q in holes if q[2]-.02<h<q[3]+.02]);s=-ends[0]
        for x0,x1 in cut+[(L+ends[1],None)]:
            if x0-s>.06:log(m,P(s,h),P(x0,h),r*rng.uniform(.97,1.03),n=12,cut=s<0 or x1 is None)
            s=x1
    return P,np.array([d[0],0,d[1]])
def boardwall(a,b,out,h0,h1,holes=(),c=BRD,m=None):         # 竖木板
    m=m or mesh('logs');a,b=np.array(a,float),np.array(b,float);L=np.linalg.norm(b-a);d=(b-a)/L;o=np.array(out,float);n=round(L/.19);w=L/n;n3=np.array([o[0],0,o[1]])
    P=lambda s,h,q=0.:np.array([a[0]+d[0]*s+o[0]*q,h,a[1]+d[1]*s+o[1]*q]);panel(m,a,b,out,h0,h1,c*.55,1.,holes)
    for i in range(n):
        s=w*(i+.5);ys=[h0];k=vary(c,.06);z=.018+.006*(i%2)
        for q in sorted(holes,key=lambda q:q[2]):
            if q[0]<s<q[1]:ys+=[q[2],q[3]]
        ys.append(h1)
        for u,v in zip(ys[::2],ys[1::2]):
            if v-u>.02:m.beam(P(s,u,z),P(s,v,z),w-.012,.03,k,1.,.004,up=n3)
    return P,np.array([d[0],0,d[1]])
_ST=json.load(open('/tmp/t/roofseed_forest.json'))
def gable_(tag,x0,x1,z0,z1,ev,rg,over=.75,rake=.6,moss=.35,along='x',soff=True,g=(1,1)):         # 两面坡木瓦顶；along='z' 时把 x、z 对调
    _ST.get(tag) and setattr(rng.bit_generator,'state',_ST[tag])          # 屋顶每片瓦的深浅跟用户点过头的一样
    m,t=mesh(tag),mesh(tag+'_tiles');sw=(lambda p:np.array(p)) if along=='x' else (lambda p:np.array([p[2],p[1],p[0]]))
    zc=(z0+z1)/2;W=(z1-z0)/2;p=(rg-ev)/W;k=math.hypot(1,p);X0,X1=x0-rake*g[0],x1+rake*g[1]
    for s in(-1,1):
        E=lambda x,q,o=0.:sw((x,ev+(W-q)*p+o,zc+s*q));up=sw((0,p,-s))/k;shingles(t,E(X0,W+over,.12),E(X1,W+over,.12),up,(W+over)*k,moss)
        m.quad([E(X0,W+over),E(X1,W+over),E(X1,0),E(X0,0)],vary(LTW*.88),1.3+.16,sw((0,-1,0)),grain=sw((1,0,0)))
        m.quad([E(X0,W+over,.05),E(X1,W+over,.05),E(X1,0,.05),E(X0,0,.05)],SH[1]*.6,.35,up)          # 瓦下面再一层朝上的，太阳不从瓦缝漏下来
        q=W+over;m.beam(E(X0,q,.03),E(X1,q,.03),.05,.18,DKW,1.,.01);n=round((X1-X0)/1.1)
        for i in range(n+1):x=X0+.12+(X1-X0-.24)*i/n;m.tube([E(x,q-.05,-.09),E(x,W-.3,-.09)],.055,vary(TRK),1.,8,True)          # 露出来的椽子
        A=np.linspace(0,PI,7);nn=[sw((0,-math.sin(a),math.cos(a))) for a in A];m.strip([[E(x,q+.09,.05)+v*.07 for v in nn] for x in(X0,X1)],DKW*1.1,1.,[nn,nn])
        for x,e in((X0,-1),(X1,1)):m.beam(E(x+e*.02,q+.04,.04),E(x+e*.02,-.02,.04),.06,.26,vary(DKW),1.,.012,up=sw((0,1,0)))
    n=round((X1-X0)/.42)
    for i in range(n):
        for s in(-1,1):a_=X0+(X1-X0)*i/n;m.beam(sw((a_,rg+.13,zc+s*.07)),sw((a_+(X1-X0)/n+.04,rg+.15,zc+s*.07)),.18,.03,vary(SH[1],.06),.35,.004,up=sw((0,1,s*.55)))
def fern(m,p,r=.5,n=8,seed=None):                         # 蕨
    p=np.asarray(p,float);R=rng
    for i in range(n):
        a=i*2*PI/n+R.uniform(-.3,.3);L=r*R.uniform(.75,1.15);u=np.array([math.cos(a),0,math.sin(a)]);w=np.array([-u[2],0,u[0]]);k=vary(FERN[R.integers(3)],.05);S=np.linspace(0,1,10);Q=[p+u*L*s+UP*(L*(1.0*s-.92*s*s)*1.05) for s in S]
        for j in range(1,9):
            q=Q[j];t=unit(Q[j+1]-Q[j-1]);ln=L*.30*math.sin(PI*(.12+.80*S[j]))
            for e in(-1,1):tip=q+w*e*ln+t*ln*.45-UP*ln*.18;nn=unit(np.cross(t,w)*(1 if np.cross(t,w)[1]>0 else -1)+w*e*.2);m.tri([q-t*L*.045,q+t*L*.045,tip],nn,k*(.86+.18*S[j]),np.zeros((3,2)),0.)
# ---- 月台
PX0,PX1=-54.,66.;WB=8.45;IE,IW=-10.5,-1.9;SX0,SX1,SZ0=-24.5,.4,6.65       # 楼梯井：x 范围，z 从 6.65 到站房的墙
def plat(tag,x0,x1,z0,z1,edges,nx,skip=None):
    m=mesh(tag);xs=np.linspace(x0,x1,nx)
    for a,b in zip(xs,xs[1:]):
        lo,hi=z0,z1
        for ze,s in edges:
            coping(m,a,b,ze,s,yp,c=SG*1.04);z=ze-s*.555;tactile(m,DOT,a,b,z-s*.10,z-s*.40,yp,-s)
            _q=sorted((z-s*.02,z-s*.48));m.quad([(a,-.016,_q[0]),(a,-.016,_q[1]),(b,-.016,_q[1]),(b,-.016,_q[0])],YELLOW*.72,.4,UP)          # 黄砖下面垫一层
            for u,v,k in((0,.10,.90),(.40,.46,.84)):q=sorted((z-s*u,z-s*v));m.quad([(a,0,q[0]),(a,0,q[1]),(b,0,q[1]),(b,0,q[0])],SG*k,.4,UP)
            masonry(m,(a,ze-s*.13),(b,ze-s*.13),lambda x,z:-.15,lambda x,z:-1.62,(0,s),.33,SG2)
            if s>0:hi=z-.46
            else:lo=z+.46
        cells=[(a,b,lo,hi)]
        if skip:
            q0,q1,qz=skip;cells=[]
            for u,v in((a,min(b,q0)),(max(a,q0),min(b,q1)),(max(a,q1),b)):
                if v-u>.05:cells.append((u,v,lo,qz if u>=q0-1e-6 and v<=q1+1e-6 else hi))
        for u,v,p,q in cells:paving(m,u,v,p,q,yp,.62,SG)
plat('west',PX0,PX1,1.9,WB,[(1.9,-1)],7);plat('island',PX0,PX1,IE,IW,[(IE,-1),(IW,1)],7)
for tag,za,zb in(('west',2.0,WB),('island',IE+.1,IW-.1)):
    for x,s in((PX0,-1),(PX1,1)):
        masonry(mesh(tag),(x,za),(x,zb),lambda X,z:-.012,lambda X,z:-2.3,(s,0),.36,SG2)
for a,b in((PX0,-30.6),(-25.8,-24.4),(.4,PX1)):masonry(mesh('west'),(a,WB),(b,WB),lambda x,z:-.02,lambda x,z:FG-.2,(0,1),.36,SG2);mesh('west').beam((a,-.06,WB-.12),(b,-.06,WB-.12),.34,.14,SG,.2,.02)
R_=mesh('rail');rz=WB-.18
def gate(x,z0,z1):
    m=R_
    for h in(.18,1.02):m.beam((x,h,z0),(x,h,z1),.05,.05,vary(LTW),1.,.008)
    for i in range(8):z=z0+(z1-z0)*(i+.5)/8;m.beam((x,.12,z),(x,1.08,z),.07,.02,vary(LTW,.05),1.,.004,up=(1,0,0))
    m.box((.03,.20,.40),(x,.75,(z0+z1)/2),YELLOW,0.,.004)
[lrail(R_,[(a,0,rz),(b,0,rz)],foot=.05) for a,b in((PX0+.2,-33.45),(-31.35,-30.47),(-25.93,PX1-.2))]
# 站房背后不留深沟：填到跟月台一样平，种一排蕨
B_=mesh('west');B_.quad([(-24.4,-.12,WB),(.4,-.12,WB),(.4,-.12,9.62),(-24.4,-.12,9.62)],col('#8f8560'),.2,UP);[masonry(B_,(x,WB),(x,9.6),lambda X,z:-.02,lambda X,z:FG-.2,(e,0),.36,SG2) for x,e in((-24.4,-1),(.4,1))]
for x in np.arange(-24.0,.2,.52):fern(mesh('plants','leaf'),(x+rng.uniform(-.1,.1),-.12,8.98+rng.uniform(-.12,.12)),rng.uniform(.38,.58),8)
for x in(PX0+.2,PX1-.2):
    lrail(R_,[(x,0,rz),(x,0,4.7)],first=False);gate(x,4.6,3.6);lrail(R_,[(x,0,IE+2.7),(x,0,IW-2.7)]);gate(x,IE+2.6,IE+1.6);gate(x,IW-2.6,IW-1.6)
# ---- 上下月台的大石阶：在站房北边，正对月台，宽四米二，分两段，一直走下去就是站前木平台
STX0,STX1=-30.3,-26.1;STC=(STX0+STX1)/2;m=mesh('well');nst=26;rise=-FG/nst;run=.33;z=9.0;h=0.;prof=[(8.4,0.),(z,0.)]
paving(m,STX0-.3,STX1+.3,WB-.02,z+.02,yp,.62,SG)
for f in range(2):
    for i in range(13):
        h-=rise;last=f==1 and i==12
        if not last:m.box((STX1-STX0,.09,run+.03),(STC,h-.045,z+run/2),vary(SG*1.03,.03),.2,.012);m.box((STX1-STX0-.1,.006,.05),(STC,h+.002,z+run-.05),YELLOW*.97,0.,0.)
        m.box((STX1-STX0,rise+.02,.03),(STC,h+rise/2-.02,z+.01),SG2,.2,0.);z+=run
    prof.append((z,h))
    if f==0:
        paving(m,STX0,STX1,z,z+1.7,lambda x,q,_h=h:_h,.62,SG);z+=1.7;prof.append((z,h))
SZE=z;print('stair foot z',round(z,2),h)
PZ=[p[0] for p in prof];PH=[p[1] for p in prof];slp=lambda q:float(np.interp(q,PZ,PH))
for x_,s_ in((STX0,-1),(STX1,1)):          # 两边的石墙，一层层平的，上面压边
    h=-.42
    while h>FG-1.6:
        e=WB
        while e<SZE and slp(e)>h+.30:e+=.05
        q=WB-.1
        while q<e-.02:w=min(rng.uniform(.55,1.05),e-q);w=e-q if e-q-w<.25 else w;m.box((.34,.405,w-.015),(x_+s_*.17,h+.21-.10,q+w/2),vary(SG2,.05),.2,.014);q+=w
        h-=.42
    for (a,p),(b,q) in zip(prof[1:],prof[2:]):m.beam((x_+s_*.17,p-.03,a-.02),(x_+s_*.17,q-.03,b+.02),.44,.20,SG,.2,.02);lrail(R_,[(x_+s_*.17,p+.05,a),(x_+s_*.17,q+.05,b)],1.06,1.6,first=a==prof[1][0])
for (a,p),(b,q) in zip(prof[1:],prof[2:]):m.tube([(STC,p+.95,a),(STC,q+.95,b)],.036,LTW,1.,8,False);[m.tube([(STC,p+(q-p)*t,a+(b-a)*t),(STC,p+(q-p)*t+.95,a+(b-a)*t)],.03,TRK,1.,8,False) for t in(.02,.5,.98)]
# 电梯：木架玻璃井，站在楼梯井的南头
def wlift(tag,cx,cz,base,h1,h2,door=(0,-1),s=1.05,low=None):
    lkit.LIFT.update(frame=DKW,wood=LTW);lift(tag,cx,cz,base,h1,h2,s,low or door,door,False);lkit.LIFT.update(frame=None,wood=None);lkit.LIFT.pop('frame');m=mesh(tag)
    for a in(-1,1):
        for b in(-1,1):m.tube([(cx+a*(s+.03),base,cz+b*(s+.03)),(cx+a*(s+.03),h2+.05,cz+b*(s+.03))],.095,vary(TRK),1.,16,False)
    e=s+.42;T=np.array([cx,h2+1.0,cz]);C=[np.array(q) for q in((cx-e,h2+.02,cz-e),(cx+e,h2+.02,cz-e),(cx+e,h2+.02,cz+e),(cx-e,h2+.02,cz+e))]
    for i in range(4):
        a,b=C[i],C[(i+1)%4];nr=6
        for j in range(nr):
            t0,t1=j/nr,(j+1.15)/nr;t1=min(t1,1);A_,B_=a+(T-a)*t0,b+(T-b)*t0;D_,E_=a+(T-a)*t1,b+(T-b)*t1;nk=max(1,round(np.linalg.norm(B_-A_)/.18));nn=unit(np.cross(b-a,T-a));nn=nn if nn[1]>0 else -nn
            for k in range(nk):m.quad([A_+(B_-A_)*(k/nk+.01)+nn*.04,A_+(B_-A_)*((k+1)/nk-.01)+nn*.04,D_+(E_-D_)*((k+1)/nk)+nn*.012,D_+(E_-D_)*(k/nk)+nn*.012],vary(SH[(k*7+j)%3]*(1-.3)+MOSS*.3,.06),.35,nn)
        m.tri([a,b,T],nn,SH[1]*.6,np.zeros((3,2)),.35);dn=UP*.03;m.tri([T-dn,a-dn,b-dn],-nn,LTW*.75,np.zeros((3,2)),1.)      # 木瓦下面的实心底层，不漏光
        m.beam(a,b,.07,.14,DKW,1.,.01)
wlift('l1',-32.4,9.62,FG,0.,2.7,(0,-1),low=(0,1));mesh('west').box((2.0,.10,.34),(-32.4,-.05,8.5),SG,.2,.01)
def sroof(tag,z0,z1,ev,rg,feet):
    m=mesh(tag);xa,xb=STX0-.17,STX1+.17
    for x in(xa,xb):
        for z in feet:trunk(m,x,z,slp(z)-.05,ev-.02,.15,1.0,9,True,(0,0,z<feet[-1],z>feet[0]),(.7,.75))
        log(m,(x,ev+.08,z0-.3),(x,ev+.08,z1+.3),.11,TRK,12)
    for z in feet:log(m,(xa-.35,ev+.24,z),(xb+.35,ev+.24,z),.10,TRK,12);m.tube([(STC,ev+.3,z),(STC,rg-.15,z)],.08,TRK,1.,10,False);[m.tube([(e,ev+.3,z),(STC,rg-.18,z)],.07,TRK,1.,8,False) for e in(xa,xb)]
    gable_(tag,z0,z1,xa,xb,ev+.18,rg,.55,.35,.4,'z')
SR=[]
# ---- 整根树干的雨棚
def tcanopy(tag,xs,zc,half,ww,we,eh=3.0,pitch=.42,ends=1.15,moss=.3):   # ww/we：屋檐往西、往东伸出多远（从屋脊算）
    m=mesh(tag);X0,X1=xs[0]-ends,xs[-1]+ends;yr=lambda q:eh+(max(ww,we)-abs(q))*pitch;top=yr(half)-.30
    for i,x in enumerate(xs):
        for s in(-1,1):trunk(m,x,zc+s*half,0.,top,.185,1.35,3,True,(i<len(xs)-1,i>0,1,1),(1.05,.72),(.19,.19,-.22 if s>0 else .02,-.22 if s<0 else .02))
        log(m,(x,top+.09,zc-half-.20),(x,top+.09,zc+half+.20),.105,TRK*1.03,10)
        m.tube([(x,top+.18,zc),(x,yr(0)-.16,zc)],.075,vary(TRK),1.,10,False)
        for s in(-1,1):m.tube([(x,yr(half)-.10,zc+s*half),(x,yr(0)-.20,zc+s*.03)],.075,vary(TRK),1.,10,False)          # 斜的主椽，跟横梁和中间的短柱拼成三角架
    for s in(-1,1):log(m,(X0+.1,top+.27,zc+s*half),(X1-.1,top+.27,zc+s*half),.10,TRK*1.02,10)
    log(m,(X0+.05,yr(0)-.15,zc),(X1-.05,yr(0)-.15,zc),.095,TRK*1.02,10)
    for s in(-1,1):log(m,(X0+.1,yr(half+.70)-.185,zc+s*(half+.70)),(X1-.1,yr(half+.70)-.185,zc+s*(half+.70)),.07,TRK*1.02,10)          # 树枝托住的檩条
    k=math.hypot(1,pitch)
    for s,W in((-1,we),(1,ww)):
        P=lambda x,q,o=0.:np.array([x,yr(q)+o,zc+s*q]);nn=np.array([0,1,s*pitch])/k
        for a,b in zip(np.linspace(X0,X1,round((X1-X0)/3)+1)[:-1],np.linspace(X0,X1,round((X1-X0)/3)+1)[1:]):m.quad([P(a,W),P(b,W),P(b,0),P(a,0)],vary(LTW,.02),1.3+.15,-nn,uv=np.array([(a,W*k),(b,W*k),(b,0),(a,0)]))
        m.quad([P(X0,W,.02),P(X1,W,.02),P(X1,0,.02),P(X0,0,.02)],SH[1]*.6,.35,UP)
        n=round((X1-X0)/.93)
        for i in range(n+1):x=X0+.08+(X1-X0-.16)*i/n;m.tube([P(x,W-.04,-.065),P(x,0.05,-.065)],.05,vary(TRK),1.,8,True)
        shingles(mesh(tag+'_tiles'),P(X0,W+.06,.05),P(X1,W+.06,.05),np.array([0,pitch,-s])/k,(W+.06)*k,moss)
        m.beam(P(X0,W+.03,.0),P(X1,W+.03,.0),.045,.15,DKW,1.,.008)
        A=np.linspace(0,PI,7);v=[np.array([0,-math.sin(a),math.cos(a)]) for a in A];m.strip([[P(x,W+.11,.03)+u*.065 for u in v] for x in(X0,X1)],DKW*1.12,1.,[v,v])       # 木檐沟
        for x,e in((X0,-1),(X1,1)):m.beam(P(x+e*.02,W+.05,.02),P(x+e*.02,-.02,.02),.05,.22,vary(DKW),1.,.01)
    n=round((X1-X0)/.42)
    for i in range(n):
        for s in(-1,1):a_=X0+(X1-X0)*i/n;m.beam((a_,yr(0)+.055,zc+s*.07),(a_+(X1-X0)/n+.04,yr(0)+.075,zc+s*.07),.18,.028,vary(SH[1],.06),.35,.004,up=(0,1,s*.45))
    return top
sroof('sr1',9.0,14.2,2.75,4.25,(9.25,14.0));sroof('sr2',14.6,SZE+.2,.55,2.05,(14.85,SZE-.05))
CW,CI=5.15,-6.2
XW=[-31.0+5.5*i for i in range(8)];XIN=[-41.8+5.4*i for i in range(8)];XIS=[3.4+5.5*i for i in range(6)]
tcanopy('cw',XW,CW,1.3,3.75,2.55,2.95,.40);tcanopy('cin',XIN,CI,1.75,3.3,3.3);tcanopy('cis',XIS,CI,1.75,3.3,3.3)
T_=mesh('things');mid=lambda X:[(a+b)/2 for a,b in zip(X,X[1:])]
for i,x in enumerate(mid(XW)):
    if i in(1,4,6):bench(T_,(x,CW+.25),0.,face=-1)
for X,ks in((XIN,(1,3,5)),(XIS,(1,3))):
    for i,x in enumerate(mid(X)):
        if i in ks:bench(T_,(x,CI),0.)
SIGNS=[];CLOCKS=[]
def sign(x,z,h=2.40):
    c=np.array([x,h,z]);T_.box((2.1,.46,.06),c,col('#f3e6c8'),0.,.012)
    for s in(-1,1):T_.tube([c+[-1.2,s*.27,0],c+[1.2,s*.27,0]],.035,vary(TRK),1.,8,True);T_.tube([c+[s*1.08,-.27,0],c+[s*1.08,.27,0]],.028,vary(TRK),1.,8,True);T_.tube([c+[s*.8,.27,0],c+[s*.8,.85,0]],.012,DKW,0.,6);T_.box((2.02,.03,.004),c+[0,-.165,s*.032],col('#7d9a5c'),0.,0.);SIGNS.append([x,float(h),z+s*.035,s])
sign(mid(XW)[2],CW);sign(mid(XW)[5],CW);sign(mid(XIN)[2],CI);sign(mid(XIN)[6],CI);sign(mid(XIS)[2],CI)
EXIT=[STC,2.50,8.28];T_.box((2.5,.50,.06),EXIT,col('#f3e6c8'),0.,.012);[T_.tube([(STC-1.45,2.5+s*.29,8.28),(STC+1.45,2.5+s*.29,8.28)],.038,vary(TRK),1.,8,True) for s in(-1,1)];[T_.tube([(STC+s*1.0,2.78,8.28),(STC+s*1.0,3.25,8.28)],.013,DKW,0.,6) for s in(-1,1)]
def clockface(c,n,r,rim):         # 只有刻度没有字的钟
    c=np.asarray(c,float);n=np.asarray(n,float);u=np.array([-n[2],0,n[0]]);A=np.linspace(0,2*PI,37);R=lambda q,o=0.:[c+n*o+(UP*math.cos(t)+u*math.sin(t))*q for t in A];m=T_
    for a,b in zip(R(r),R(r)[1:]):m.tri([c,a,b],n,col('#fff8ea'),np.zeros((3,2)),0.)
    for a,b in zip(R(r+rim/2,.02),R(r+rim/2,.02)[1:]):m.tube([a,b],rim/2,DKW,1.,8,False)
    for k in range(12):t=k*PI/6;v=UP*math.cos(t)+u*math.sin(t);m.beam(c+v*r*.76+n*.006,c+v*r*.92+n*.006,r*(.07 if k%3 else .12),.008,col('#5a4636'),0.,0.,up=n)
    for t,l,w in((2.35+PI*4/3,.52,.055),(5.25,.80,.035)):v=UP*math.cos(t)+u*math.sin(t);m.beam(c-v*r*.1+n*.014,c+v*r*l+n*.014,r*w*1.6,.008,col('#4a3a2e'),0.,0.,up=n)
    CLOCKS.append([*[round(float(q),3) for q in c],float(r)])
for x,z in((mid(XW)[3],CW),(mid(XIN)[4],CI),(mid(XIS)[1],CI)):
    for s in(-1,1):clockface((x+s*.07,2.55,z),(s,0,0),.26,.05)
    T_.tube([(x,2.83,z),(x,3.5,z)],.018,DKW,0.,6)
def tub(x,z,y=0.,s=1.):          # 半截木桶，种蕨
    T_.lathe([(0,0),(.24*s,0),(.27*s,.2*s),(.28*s,.40*s),(.25*s,.40*s),(.24*s,.34*s),(0,.34*s)],(x,y,z),vary(DKW*1.15,.05),1.,16);[T_.lathe([(.262*s,h),(.275*s,h),(.278*s,h+.03),(.265*s,h+.03)],(x,y,z),col('#6b6f66'),0.,16) for h in(.10*s,.28*s)]
    f=mesh('plants','leaf');fern(f,(x,y+.36*s,z),.50*s,11);fern(f,(x,y+.40*s,z),.34*s,8)
for x,z in((XW[7]+2.2,7.5),(12.,7.6),(24.,7.6),(-36.,7.6),(-46.,7.6),(56.,7.6),(XIN[0]-2.6,CI),(XIS[-1]+2.9,CI) if 0 else (60.,CI)):tub(x,z)
# ---- 木天桥
BX=47.;BW=1.55;B5=5.55;m=mesh('bridge');Z0,Z1=-8.1,8.2
for x in(BX-BW,BX+BW):
    log(m,(x,B5-.32,Z0-.3),(x,B5-.32,Z1+.3),.19,TRK,14)
    for z in(IE+2.6,-3.9,3.9,8.08):
        tr=[(x,0,z)];trunk(m,x,z,0.,B5-.48,.20,1.7,5,True,(0,0,z in(3.9,IE+2.6),z in(-3.9,7.9)) if 0 else (0,0,0,0))
        for e in(-1,1):
            if (z==-3.9 and e>0) or (z==3.9 and e<0):Q=[(x,B5-1.75,z+e*.1),(x,B5-1.0,z+e*.75),(x,B5-.50,z+e*1.75)]
            else:Q=[(x,B5-1.3,z+e*.1),(x,B5-.85,z+e*.42),(x,B5-.48,z+e*.95)]
            m.tube(Q,[.10,.085,.075],TRK*.98,1.,10,False)
for z in np.arange(Z0,Z1+.01,1.02):m.tube([(BX-BW-.15,B5-.17,z),(BX+BW+.15,B5-.17,z)],.075,vary(TRK),1.,8,True)
z=Z0
while z<Z1-.05:m.box((2*BW-.06,.05,.17),(BX,B5-.05,z+.09),vary(LTW*.92,.05),1.,.006);z+=.18
m.quad([(BX-BW,B5-.078,Z0),(BX+BW,B5-.078,Z0),(BX+BW,B5-.078,Z1),(BX-BW,B5-.078,Z1)],LTW*.62,1.,UP)
SZW,SZI=7.15,CI;SW=1.85          # 两条楼梯的中心 z
for q_ in(SZW,SZI):m.box((.20,.06,SW+.02),(BX-BW-.03,B5-.031,q_),vary(LTW*.92,.03),1.,.006)          # 楼梯口和桥面之间的那块板
posts=list(np.linspace(Z0,Z1,8));ev=B5+2.35
for x,s in((BX-BW,-1),(BX+BW,1)):
    for z in posts:m.tube([(x,B5-.3,z),(x,ev,z)],.085,vary(TRK),1.,12,False)
    log(m,(x,ev+.04,Z0-.35),(x,ev+.04,Z1+.35),.095,TRK,12)
    for a,b in zip(posts,posts[1:]):
        op=[q for q in((SZW,s<0),(SZI,s<0),(7.15,s>0),(CI,s>0)) if q[1] and a-.2<q[0]<b+.2 or q[1] and (abs(q[0]-a)<1.0 or abs(q[0]-b)<1.0)]
        if op:
            q=op[0][0];lo_,hi_=q-SW/2-.02,q+SW/2+.02
            for u,v in((a,min(b,lo_)),(max(a,hi_),b)):
                if v-u>.25:lrail(m,[(x,B5,u),(x,B5,v)],first=False,last=False)
        else:lrail(m,[(x,B5,a),(x,B5,b)],first=False,last=False)
        c=(a+b)/2
        for u,v in((a,c-.0),(b,c)):t_=.75;m.tube([(x,ev-.72,u),(x,ev-.30,u+(v-u)*.28),(x,ev-.06,u+(v-u)*t_)],.045,TRK*.98,1.,8,False)
for z in(Z0,Z1):lrail(m,[(BX-BW,B5,z),(BX+BW,B5,z)],first=False,last=False)
gable_('bridge',Z0,Z1,BX-BW,BX+BW,ev+.1,ev+1.15,.6,.55,.45,'z')
for z in posts[1:-1]:m.tube([(BX-BW,ev+.05,z),(BX+BW,ev+.05,z)],.06,vary(TRK),1.,8,False)
def tstair(tag,zc,w=SW):
    m=mesh(tag);n=17;run=.30;land=1.35;rise=B5/(2*n);x=BX-BW-.1;h=B5;pts=[(x,h)]
    for f in range(2):
        for i in range(n):
            h-=rise
            if not(f==1 and i==n-1):m.box((run+.05,.07,w-.10),(x-run/2,h-.035,zc),vary(LTW*.95,.05),1.,.010);m.box((.045,.006,w-.14),(x-run+.04,h+.002,zc),YELLOW*.97,0.,0.)
            x-=run
        pts.append((x,h))
        if f==0:
            for i in range(8):m.box((land/8-.008,.06,w),(x-land*(i+.5)/8,h-.03,zc),vary(LTW*.92,.05),1.,.006)
            m.quad([(x-land,h-.055,zc-w/2),(x,h-.055,zc-w/2),(x,h-.055,zc+w/2),(x-land,h-.055,zc+w/2)],LTW*.62,1.,UP)
            x-=land;pts.append((x,h))
    for s in(-1,1):
        z=zc+s*(w/2)
        for (a,p),(b,q) in zip(pts,pts[1:]):log(m,(a+.05,p-.20,z),(b-.05,q-.20,z),.125,TRK,12,False)
        for (a,p),(b,q) in zip(pts,pts[1:]):lrail(m,[(a,p+.02,z),(b,q+.02,z)],1.02,1.5,first=False)
        for q in(pts[1][0]+.0,pts[2][0]):trunk(m,q,z,0.,pts[1][1]-.33,.13,.8,2,True,(0,0,0,0))
    print(tag,'foot x',round(x,2));return x
FX=tstair('st1',SZW);tstair('st2',SZI)
lkit.LIFT['side']=(-1,-1);wlift('l2',BX+BW+1.13,7.15,0.,B5,B5+2.6,(-1,0));wlift('l3',BX+BW+1.13,CI,0.,B5,B5+2.6,(-1,0));lkit.LIFT.pop('side')
# 天桥那一段的护栏已经连着；电梯从天桥东侧进，月台上从楼梯那边进
# ---- 站房
HX0,HX1,HZ0,HZ1=-24.,0.,9.5,19.5;hc=-12.;F2=FG+3.2;EVH=FG+6.2;RG=FG+9.7;L_=mesh('logs');GL=mesh('fglass','glass')
def hfront(x0,x1,z,c,h,bot):          # 正面的石脚：门口那一段只到门槛下面，门里门外接平
    for a,b,t in((x0-.10,c-h-.03,.42),(c-h-.03,c+h+.03,-.012),(c+h+.03,x1+.10,.42)):masonry(mesh('hbase'),(a,z+.10),(b,z+.10),lambda x,z_,t=t:FG+t,lambda x,z_:FG-bot,(0,1),.30,SG2)
    mesh('hbase').box((2*h+.02,.06,.26),(c,FG-.008,z+.075),DKW*1.15,1.,.008)          # 门槛：一条平的木板
hfront(HX0,HX1,HZ1,hc,1.2,1.6);[masonry(mesh('hbase'),(x+s*.10,HZ0),(x+s*.10,HZ1+.1),lambda X,z:FG+.42,lambda X,z:FG-1.6,(s,0),.30,SG2) for x,s in((HX0,-1),(HX1,1))]
def side(a,b,out,mirror,w1,w2,d1=(),shut2=True,sw=.46):       # w: (中,底,宽,高)
    Ln=math.dist(a,b);c0=Ln/2
    H1=[(c0+mirror*u-w/2,c0+mirror*u+w/2,FG+h,FG+h+t) for u,h,w,t in w1];D=[(c0+mirror*u-w/2,c0+mirror*u+w/2,FG,FG+t) for u,w,t in d1];H2=[(c0+mirror*u-w/2,c0+mirror*u+w/2,F2+h,F2+h+t) for u,h,w,t in w2]
    P,d=logwall(a,b,out,FG+.40,F2-.05,H1+[(q[0],q[1],FG+.4,q[3]) for q in D])
    for q in H1:fwin(L_,GL,P,d,out,q,False,False)
    o=np.array(out,float)*.14;P2,d=boardwall(np.array(a)+o,np.array(b)+o,out,F2-.05,EVH,H2);n3=np.array([out[0],0,out[1]])
    for i,q in enumerate(H2):fwin(L_,GL,P2,d,out,q,shut2 and q[1]-q[0]>1,q[1]-q[0]>1 and i%2==0,sw)
    log(L_,P(-.35,F2-.05,.10),P(Ln+.35,F2-.05,.10),.15,TRK,12);L_.beam(P2(0,EVH-.10,.05),P2(Ln,EVH-.10,.05),.16,.20,DKW,1.,.012)
    for s in(.0,Ln):L_.beam(P2(s,F2,.03),P2(s,EVH,.03),.20,.14,DKW,1.,.012,up=n3)
    return P,P2,d,H1,D
B=1.3;b_=1.6
Pf,P2f,df,_,Df=side((HX0,HZ1),(HX1,HZ1),(0,1),1,[(u,.8,B,b_) for u in(-9.4,-5.6,5.0,7.4,9.94)],[(u,.8,B,b_) for u in(-9.33,-4.79,4.68,7.47,10.26)],[(0,2.4,2.5)],sw=.42)          # 二楼：门廊屋顶挡住的地方不开窗，右边三扇让开瓦片
Pb,P2b,db,_,Db=side((HX0,HZ0),(HX1,HZ0),(0,-1),1,[],[(-9.6,1.45,.7,.75),(-6.24,1.45,.7,.75),(-3.76,1.45,.7,.75)]+[(u,.8,B,b_) for u in(-.65,2.85,6.35)],[],False)
Pn=side((HX0,HZ0),(HX0,HZ1),(-1,0),1,[(-2.3,1.45,.7,.75),(2.4,.8,B,b_)],[(-2.6,1.45,.7,.75),(2.0,.8,B,b_)]);Ps=side((HX1,HZ0),(HX1,HZ1),(1,0),1,[(-2.1,.8,B,b_),(2.3,.8,B,b_)],[(-2.3,.8,B,b_),(2.3,.8,B,b_)])
for x_,z_ in((HX0+.06,HZ0+.06),(HX0+.06,HZ1-.06),(HX1-.06,HZ0+.06),(HX1-.06,HZ1-.06)):L_.box((.62,EVH-F2+.10,.62),(x_,(EVH+F2)/2,z_),DKW,1.,.014)
def door(P,d,o,q,leaf=2,c=col('#5f7d50'),op=0.):
    s0,s1,h0,h1=q;n3=np.array([o[0],0,o[1]]);m=L_
    for s in(s0-.09,s1+.09):m.beam(P(s,h0,.10),P(s,h1+.1,.10),.22,.26,DKW,1.,.014,up=n3)
    m.beam(P(s0-.28,h1+.13,.12),P(s1+.28,h1+.13,.12),.24,.28,DKW,1.,.016)
    w=(s1-s0)/leaf;DOORL.append([[float(x) for x in P((s0+s1)/2,h0,0)],list(map(float,o)),float(s1-s0),float(h1-h0),leaf,op]);P0=P;GL_=mesh('win_clear','clear')
    for i in range(leaf):
        a,b=s0+w*i+.02,s0+w*(i+1)-.02;hg=a if i==0 else b;e=1 if i==0 else -1;ca,sa=math.cos(math.radians(op)),math.sin(math.radians(op))
        P=lambda s,h,q=0.,hg=hg,e=e:P0(hg+(s-hg)*ca+e*(q+.05)*sa,h,-.05-e*(s-hg)*sa+(q+.05)*ca);D_=P(b,0,0)-P(a,0,0);n3=unit(np.cross(D_,UP));n3=n3*(1 if n3@(P(a,0,1)-P(a,0,0))>0 else -1)
        for j in range(5):u=a+(b-a)*(j+.5)/5;m.beam(P(u,h0+.03,-.06),P(u,h0+1.0,-.06),(b-a)/5-.008,.05,vary(c,.04),1.,.005,up=n3)
        for u in(a+.05,b-.05):m.beam(P(u,h0+.03,-.05),P(u,h1-.03,-.05),.11,.07,vary(c,.03),1.,.008,up=n3)
        for h in(h0+1.02,h1-.09):m.beam(P(a,h,-.05),P(b,h,-.05),.11,.07,c,1.,.008)
        m.beam(P((a+b)/2,h0+1.05,-.05),P((a+b)/2,h1-.1,-.05),.04,.04,c,1.,.004,up=n3);GL_.quad([P(a+.1,h0+1.07,-.05),P(b-.1,h0+1.07,-.05),P(b-.1,h1-.13,-.05),P(a+.1,h1-.13,-.05)],LGLASS,0.,n3)
        m.tube([P((b-.14) if i==0 else a+.14,h0+.95,.02),P((b-.14) if i==0 else a+.14,h0+1.3,.02)],.016,YELLOW*.8,0.,8)
door(Pf,df,(0,1),Df[0],op=88.)
def gab_(x,s,z0,z1,ev_,rg_,clock=True,win_=None):         # 山墙：竖板
    zc=(z0+z1)/2;W=(z1-z0)/2;n=round(2*W/.19);w=2*W/n;q=x+s*.14;L_.tri([(q,ev_,z0),(q,ev_,z1),(q,rg_,zc)],(s,0,0),BRD*.55,np.zeros((3,2)),1.)
    for i in range(n):
        a=z0+w*(i+.5);t=rg_-abs(a-zc)/W*(rg_-ev_)-.02;L_.beam((q+s*(.02+.006*(i%2)),ev_-.05,a),(q+s*(.02+.006*(i%2)),max(ev_,t),a),w-.012,.03,vary(BRD,.06),1.,.004,up=(s,0,0))
    if clock:clockface((q+s*.09,ev_+1.35,zc),(s,0,0),.55,.12)
gab_(HX0,-1,HZ0,HZ1,EVH,RG);gab_(HX1,1,HZ0,HZ1,EVH,RG)
gable_('hroof',HX0,HX1,HZ0-.14,HZ1+.14,EVH,RG,.62,.75,.55)
m=L_;cx_,cz_=-19.2,15.9;m.box((.95,3.2,.8),(cx_,RG-.35,cz_),SG2,.2,.03);[m.box((.30,.20,.26),(cx_+rng.uniform(-.34,.34),RG-1.4+rng.uniform(0,2.3),cz_-.285*(1 if j%2 else -1)),vary(SG,.06),.2,.03) for j in range(18)];m.box((1.15,.14,1.0),(cx_,RG+1.28,cz_),SG,.2,.03)
# 正门的门廊：四根大树干，山形顶，站名
PZ1=23.6;pw=3.9;m=mesh('porch')
for x in(hc-pw,hc+pw):
    trunk(m,x,PZ1,FG,FG+3.05,.27,1.6,7,True,(x<hc,x>hc,0,1),(1.6,1.2));trunk(m,x,HZ1+.75,FG,FG+3.05,.22,1.3,8,True,(0,0,1,0),(1.,1.))
    log(m,(x,FG+3.2,HZ1-.1),(x,FG+3.2,PZ1+.65),.17,TRK,14)
log(m,(hc-pw-.7,FG+3.16,PZ1),(hc+pw+.7,FG+3.16,PZ1),.18,TRK,14)
gable_('porch',HZ1+.2,PZ1+.35,hc-pw,hc+pw,FG+3.36,FG+6.05,.85,.55,.5,'z',g=(0,1))
apx=FG+6.05
for s in(-1,1):m.tube([(hc+s*(pw-.5),FG+3.3,PZ1),(hc+s*.05,apx-.45,PZ1)],.10,TRK,1.,10,False)
m.tube([(hc,FG+3.3,PZ1),(hc,apx-.25,PZ1)],.11,TRK,1.,12,False)
for n_ in((0,0,1),(0,0,-1)):m.tri(np.array([(hc-pw,FG+3.33,PZ1-.25),(hc+pw,FG+3.33,PZ1-.25),(hc,apx-.07,PZ1-.25)][::n_[2]]),np.array(n_,float),BRD*.55,np.zeros((3,2)),1.)          # 山墙木板中间垫一片，太阳不从板缝漏到墙上
nb=round(2*pw/.19)
for i in range(nb):a=hc-pw+2*pw*(i+.5)/nb;t=apx-abs(a-hc)/pw*(apx-FG-3.36)-.06;m.beam((a,FG+3.33,PZ1-.25),(a,max(FG+3.36,t),PZ1-.25),2*pw/nb-.012,.03,vary(BRD*1.04,.06),1.,.004,up=(0,0,1))
SB=(hc,FG+3.80,PZ1+.30);m.box((4.6,.86,.10),SB,col('#f3e6c8'),0.,.02);[m.tube([(hc-2.45,SB[1]+s*.47,SB[2]),(hc+2.45,SB[1]+s*.47,SB[2])],.06,TRK,1.,10,True) for s in(-1,1)];[m.tube([(hc+s*2.32,SB[1]-.5,SB[2]),(hc+s*2.32,SB[1]+.5,SB[2])],.05,TRK,1.,10,True) for s in(-1,1)]
g=mesh('glow','paper')
def lant(m,p):
    p=np.asarray(p,float);m.tube([p+UP*.20,p+UP*.55],.012,DKW,0.,6);m.lathe([(0,.24),(.05,.23),(.17,.13),(.17,.11),(0,.12)],p,DKW,0.,12);g.lathe([(0,-.15),(.10,-.14),(.12,0),(.10,.11),(0,.12)],p,col('#ffe9b8'),0.,12);[m.tube([p+np.array([math.cos(a)*.125,-.15,math.sin(a)*.125]),p+np.array([math.cos(a)*.125,.12,math.sin(a)*.125])],.008,DKW,0.,5) for a in np.arange(4)*PI/2]
for x in(hc-2.,hc+2.):lant(m,(x,FG+2.55,PZ1-1.6))
lant(m,(STC,2.55,11.6));lant(m,(STC,.42,17.2))
for X,z in((XW,CW),(XIN,CI),(XIS,CI)):
    for i,x in enumerate(X):
        if i%2:lant(T_,(x+.0,2.42 if z==CW else 2.5,z+.0))
for z in(-4.,0.,4.):lant(T_,(BX,B5+1.95,z))
# 茶屋、行李房、信号小圆厅
def cabin(tag,x0,x1,z0,z1,ev_,rg_,front,back,ends_,dr,moss=.4,sh=False,g=(1,1)):
    hfront(x0,x1,z1,(x0+x1)/2+dr[0],dr[1]/2,2.2);[masonry(mesh('hbase'),(x+s*.10,z0),(x+s*.10,z1+.1),lambda X,z:FG+.42,lambda X,z:FG-2.2,(s,0),.30,SG2) for x,s in((x0,-1),(x1,1))]
    WTAG[0]=tag[0];c=(x1-x0)/2;W=lambda L:[(c+u-w/2,c+u+w/2,FG+h,FG+h+t) for u,h,w,t in L];D=[(c+dr[0]-dr[1]/2,c+dr[0]+dr[1]/2,FG,FG+dr[2])]
    P,d=logwall((x0,z1),(x1,z1),(0,1),FG+.4,ev_,W(front)+[(q[0],q[1],FG+.4,q[3]) for q in D]);[fwin(L_,GL,P,d,(0,1),q,sh,i%2==0) for i,q in enumerate(W(front))];door(P,d,(0,1),D[0],2 if dr[1]>1.5 else 1,col('#b98a4a') if tag=='tea' else col('#5f7d50'),op=88.)
    P,d=logwall((x0,z0),(x1,z0),(0,-1),FG+.4,ev_,W(back));[fwin(L_,GL,P,d,(0,-1),q) for q in W(back)]
    for x,s in((x0,-1),(x1,1)):
        c=(z1-z0)/2;Q=[(c+u-w/2,c+u+w/2,FG+h,FG+h+t) for u,h,w,t in ends_];P,d=logwall((x,z0),(x,z1),(s,0),FG+.4,ev_,Q);[fwin(L_,GL,P,d,(s,0),q) for q in Q];gab_(x,s,z0,z1,ev_,rg_,False)
    gable_(tag+'r',x0,x1,z0,z1,ev_,rg_,.75,.7,moss,g=g)
cabin('tea',1.9,16.3,9.0,22.2,FG+3.2,FG+6.7,[(-5.2,.8,1.4,1.6),(-2.9,.8,1.4,1.6),(2.9,.8,1.4,1.6),(5.2,.8,1.4,1.6)],[(u,.8,1.4,1.6) for u in(-5.3,-1.78,1.78,5.3)],[(u,.8,1.4,1.6) for u in(-4.5,-1.2,2.1,4.9)],(0,1.8,2.4),.25,g=(1,.3))          # 两间屋只隔 60 厘米，中间的山墙屋檐收短，不插进隔壁
cabin('lug',16.9,33.4,9.5,18.5,FG+3.2,FG+6.7,[(-6.75,1.3,1.,1.),(-4.05,1.3,1.,1.),(3.2,1.3,1.,1.),(6.35,1.3,1.,1.)],[(-6.75,1.3,1.,1.),(2.85,1.3,1.,1.),(4.85,1.3,1.,1.),(6.85,1.3,1.,1.)],[(-2.7,1.3,1.,1.),(2.7,1.3,1.,1.)],(0,2.2,2.4),.6,g=(.3,1))
WTAG[0]='s';cx,cz,r=36.1,15.2,2.15;m=L_;N8=10;V8=[(cx+r*math.cos(a),cz+r*math.sin(a)) for a in(np.arange(N8)+.5)*2*PI/N8]
for i in range(N8):
    a,b=np.array(V8[i]),np.array(V8[(i+1)%N8]);o=unit(np.append((a+b)/2-[cx,cz],0))[:2];Ln=np.linalg.norm(b-a);H=[(Ln/2-.42,Ln/2+.42,FG+.95,FG+2.35)] if i%2==0 or 1 else []
    if i==2:H=[(Ln/2-.45,Ln/2+.45,FG,FG+2.15)]
    P,d=logwall(a,b,o,FG+.4,FG+3.2,[(q[0],q[1],max(q[2],FG+.4),q[3]) for q in H],.125,(.10,.10));[fwin(m,GL,P,d,o,q) if i!=2 else door(P,d,o,q,1) for q in H];d_=(b-a)/Ln;A_=lambda s:tuple(a+d_*s+o*.1);e_=.036
    for u,v,t_ in(((-e_,Ln+e_,.42),) if i!=2 else ((-e_,Ln/2-.47,.42),(Ln/2-.47,Ln/2+.47,-.01),(Ln/2+.47,Ln+e_,.42))):masonry(mesh('hbase'),A_(u),A_(v),lambda x,z,t_=t_:FG+t_,lambda x,z:FG-1.5,tuple(o),.30,SG2)
rng.bit_generator.state=_ST['coner']
T8=np.array([cx,FG+6.6,cz])
for i in range(20):
    a0,a1=i*2*PI/20,(i+1)*2*PI/20;e=lambda a,t:T8+(np.array([max(33.52,cx+3.0*math.cos(a)),FG+2.95,cz+3.0*math.sin(a)])-T8)*(1-t)
    nn=unit(np.cross(e(a1,0)-e(a0,0),T8-e(a0,0)));nn=nn if nn[1]>0 else -nn;nr=17
    for j in range(nr):
        t0,t1=j/nr,min(1,(j+1.2)/nr);nk=max(1,round(np.linalg.norm(e(a1,t0)-e(a0,t0))/.17))
        for k in range(nk):A_,B_,C_,D_=[e(a0,t)+(e(a1,t)-e(a0,t))*q for t,q in((t0,k/nk+.02),(t0,(k+1)/nk-.02),(t1,(k+1)/nk),(t1,k/nk))];mesh('coner_tiles').quad([A_+nn*.05,B_+nn*.05,C_+nn*.014,D_+nn*.014],vary(SH[(k+j*3+i)%3]*.45+MOSS*.55,.07),.35,nn)
    mesh('coner_tiles').tri([e(a0,0),e(a1,0),T8],nn,SH[1]*.6,np.zeros((3,2)),.35);m.tri([T8-UP*.03,e(a0,0)-UP*.03,e(a1,0)-UP*.03],-nn,LTW*.7,np.zeros((3,2)),1.)
    m.tri([e(a0,0),e(a1,0),(cx,FG+3.3,cz)],(0,-1,0),LTW*.85,np.zeros((3,2)),1.)
m.lathe([(0,0),(.10,.02),(.07,.14),(.10,.24),(.03,.4),(0,.7)],T8-UP*.08,DKW,1.,10)
# ---- 站前木平台：跟站房地板一样高，宽楼梯下到站前路
DZ=28.2;DX0,DX1=-34.3,33.4;m=mesh('deck');sx0,sx1=-15.8,-8.2
def boards_(x0,x1,z0,z1,y):
    x=x0
    while x<x1-.02:w=min(.20,x1-x);m.box((w-.012,.05,z1-z0),(x+w/2,y-.025,(z0+z1)/2),vary(LTW*.90,.05),1.,.005,None,2);x+=.20
ZS=[(DX0,STX0-.36,10.75),(STX0-.36,STX1+.36,SZE-.02),(STX1+.36,HX0-.1,SZE-.02),(HX0-.1,HX1,HZ1+.05),(HX1,1.8,HZ1+.05),(1.8,16.42,22.35),(16.42,DX1,18.65)]
for a,b,z0 in ZS:
    for u,v in zip(np.linspace(z0,DZ,round((DZ-z0)/3.2)+1)[:-1],np.linspace(z0,DZ,round((DZ-z0)/3.2)+1)[1:]):boards_(a,b,u,v,FG+.02)
for z in(DZ-.15,DZ-3.2):log(m,(DX0,FG-.22,z),(DX1,FG-.22,z),.15,TRK,12)
for x in np.arange(DX0+.3,DX1,3.35):
    for z in(DZ-.15,DZ-3.2):m.tube([(x,FG-6.5,z),(x,FG-.2,z)],.15,vary(TRK),1.,12,False)
    m.tube([(x,FG-1.6,DZ-.15),(x,FG-.35,DZ-1.4)],.08,vary(TRK),1.,8,False)
for a,b in((DX0,sx0),(sx1,DX1)):lrail(m,[(a+.1,FG,DZ-.12),(b,FG,DZ-.12)])
def under_(m,x0,x1,z0,z1,y,c,k=1.):m.quad([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],c,k,UP)          # 垫在木板、地砖下面的一层，缝里看不到底下的地
for a,b,z0 in ZS:under_(m,a,b,z0-(.5 if abs(a-(STX0-.36))<.01 else .0),DZ,FG-.033,LTW*.62)
# 小圆厅门口的一小块平台：从木平台的南头接过去，门外有地方站
GX1,GZ1=37.25,20.45;_tz=lambda x:max(15.2+math.sqrt(max(0.,2.2**2-(x-36.1)**2)),18.66 if x<33.5 else 0.) if abs(x-36.1)<2.2 else 18.66 if x<33.5 else 16.6
x=DX1
while x<GX1-.02:
    w=min(.20,GX1-x);z0=min(_tz(x+w*.1),_tz(x+w*.9))-.20;m.box((w-.012,.05,GZ1-z0),(x+w/2,FG-.005,(z0+GZ1)/2),vary(LTW*.90,.05),1.,.005,None,2);under_(m,x,x+w,z0,GZ1,FG-.033,LTW*.62);x+=.20
for z in(GZ1-.15,18.95):log(m,(DX1-.2,FG-.22,z),(GX1,FG-.22,z),.13,TRK,12)
for x_ in(DX1+.2,GX1-.16):m.tube([(x_,FG-4.5,GZ1-.15),(x_,FG-.2,GZ1-.15)],.14,vary(TRK),1.,12,False)
lrail(m,[(DX1-.1,FG,DZ-.12),(DX1-.1,FG,GZ1-.12)],first=False);lrail(m,[(DX1-.1,FG,GZ1-.12),(GX1-.10,FG,GZ1-.12)],first=False);lrail(m,[(GX1-.10,FG,GZ1-.12),(GX1-.10,FG,17.25)],first=False);lrail(m,[(DX0+.1,FG,DZ-.12),(DX0+.1,FG,10.9)],first=False)
ns=22;rs=3.5/ns;z=DZ;y=FG
for i in range(ns):
    y-=rs
    if i==9:zz=1.5
    else:zz=.34
    if i<ns-1:m.box((sx1-sx0,.09,zz+.04),((sx0+sx1)/2,y-.045,z+zz/2),vary(SG*1.02,.03),.2,.014);m.box((sx1-sx0-.1,.006,.05),((sx0+sx1)/2,y+.002,z+zz-.05),YELLOW*.95,0.,0.)
    m.box((sx1-sx0,rs+.02,.05),((sx0+sx1)/2,y+rs/2-.03,z+.02),SG2,.2,.0)
    z+=zz
SE=z
# ---- 大石阶下面的小广场：照设计图一块一块铺。沿着站前路的方向，.62 米，一排错半块，每块深浅不一样
from shapely.geometry import Polygon as _Pg,box as _bx
PZU=np.array([-33.,21.])/39.115;PZP=lambda s,q:(6+PZU[0]*s-PZU[1]*q,32+PZU[1]*s+PZU[0]*q);PZY=FG-3.5;PZO=_Pg([PZP(-3,-9),PZP(23,-9),PZP(23,11.5),PZP(-3,11.5)]).intersection(_bx(-400,29.,400,400))
m=mesh('plaza');_r=np.random.RandomState(2);_L=[];_g=lambda i,j:(j*.62+(i%2)*.31,i*.62-1)
for i in range(-13,22):          # 种子跟设计图一样，所以每一块的深浅也一样
    for j in range(-16,60):
        s_,q_=_g(i,j)
        if -3<s_<22.4 and -9<q_<11 or 22.4<=s_<42 and 4<abs(q_)<7.3:_L.append((i,j,_r.uniform(.86,1.06)))
_d={k[:2] for k in _L};_r=np.random.RandomState(7);_L+=[(i,j,_r.uniform(.86,1.06)) for i in range(-16,24) for j in range(-16,60) if (i,j) not in _d]
def _face(P,y,c,u=.4):m.tri(np.array([(P[0][0],y,P[0][1])]+[(0,0,0)]*0+[(0,0,0)]*0)[:0] if 0 else np.array([v for k in range(1,len(P)-1) for v in((P[0][0],y,P[0][1]),(P[k][0],y,P[k][1]),(P[k+1][0],y,P[k+1][1]))]),UP,c,np.zeros((3*(len(P)-2),2)),u)
def _tile(i,j,v):
    s_,q_=_g(i,j);e=.011;g=_Pg([PZP(s_+a,q_+b) for a,b in((e,e),(.62-e,e),(.62-e,.62-e),(e,.62-e))]).intersection(PZO)
    if g.geom_type!='Polygon' or g.area<.012:return
    i_=g.buffer(-.006,join_style=2);A=np.array(i_.exterior.coords)[:-1];c=np.clip(col('#ccc8b8')*.975*v,0,1);_face(A,PZY,c);B=np.array(g.exterior.coords)[:-1]
    if len(A)!=len(B):return
    k0=np.argmin(np.hypot(*(B-A[0]).T));B=np.roll(B,-k0,0)
    for k in range(len(A)):
        k2=(k+1)%len(A);n=unit(np.append((A[k]+A[k2])/2-A.mean(0),0))[:2];m.quad([(*B[k][:1],PZY-.010,B[k][1]),(B[k2][0],PZY-.010,B[k2][1]),(A[k2][0],PZY,A[k2][1]),(A[k][0],PZY,A[k][1])],c*.95,.4,(n[0]*.5,.86,n[1]*.5))
for t_ in _L:_tile(*t_)
_E=np.array(PZO.exterior.coords)[:-1];_face(_E,PZY-.012,col('#b0ab98'))
for a,b in zip(_E,np.roll(_E,-1,0)):
    n=unit(np.append((a+b)/2-_E.mean(0),0))[:2];m.quad([(a[0],PZY-.15,a[1]),(b[0],PZY-.15,b[1]),(b[0],PZY-.012,b[1]),(a[0],PZY-.012,a[1])],col('#b0ab98')*.9,.4,(n[0],0,n[1]))
for x in(sx0,(sx0+sx1)/2,sx1):
    P0=[(x,FG,DZ+.05),(x,FG-10*rs+rs,DZ+9*.34),(x,FG-10*rs,DZ+9*.34+1.4),(x,FG-3.5+rs,SE-.2)]
    for a,b in zip(P0,P0[1:]):
        if x in(sx0,sx1):lrail(m,[a,b],1.02,1.5,first=False)
        else:
            m.tube([np.array(a)+UP*.95,np.array(b)+UP*.95],.036,LTW,1.,8,False);[m.tube([np.array(a)+(np.array(b)-a)*t,np.array(a)+(np.array(b)-a)*t+UP*.95],.03,TRK,1.,8,False) for t in(0,.5,1)]
STEPL=[]          # 大台阶中间扶手上的矮灯：柱子从扶手穿上来，离踏步 1.2 米
for z_,y_ in((DZ+4.5*.34,FG-4.6*rs),(DZ+9*.34+.75,FG-10*rs),(DZ+9*.34+1.5+2.0,FG-15.4*rs),(SE-.25,FG-21*rs)):
    p=np.array([(sx0+sx1)/2,y_+1.22,z_]);m.tube([p-UP*1.24,p-UP*.13],.042,TRK,1.,12,False);m.lathe([(0,-.15),(.095,-.15),(.095,-.125),(0,-.12)],p,DKW,0.,14);g.lathe([(0,-.12),(.070,-.12),(.085,-.02),(.072,.085),(0,.09)],p,col('#ffe9b8'),0.,14)
    m.lathe([(0,.20),(.03,.195),(.125,.10),(.125,.082),(0,.09)],p,DKW,0.,14);[m.tube([p+np.array([math.cos(q)*.088,-.13,math.sin(q)*.088]),p+np.array([math.cos(q)*.092,.09,math.sin(q)*.092])],.008,DKW,0.,6) for q in np.arange(4)*PI/2+PI/4];STEPL.append(list(p))
def treadz(h):          # 石阶在哪一段高过 h
    z=DZ;y=FG
    for i in range(ns):
        y-=rs
        if y<h:return z
        z+=1.5 if i==9 else .34
    return z
for x,s_ in((sx0,-1),(sx1,1)):          # 石阶两边的墙：一层一层平的石头，上面一条斜的压边
    h=FG-.12
    while h>FG-4.4:
        h0=h-.30;z1=treadz(max(h-.02,FG-3.05));z=DZ-.1
        while z<z1-.02:
            w=min(rng.uniform(.5,.95),z1-z);w=w if z1-z-w>.2 else z1-z;m.box((.30,.285,w-.015),(x+s_*.10,h-.15,z+w/2),vary(SG2,.05),.2,.014);z+=w
        h=h0
    for (a,p),(b,q) in(((DZ,FG-.02),(DZ+9*.34,FG-9*rs-.02)),((DZ+9*.34,FG-9*rs-.02),(DZ+9*.34+1.5,FG-10*rs-.0)),((DZ+9*.34+1.5,FG-10*rs),(SE,FG-ns*rs+.02))):m.beam((x+s_*.10,p-.06,a),(x+s_*.10,q-.06,b),.36,.20,SG,.2,.02)
print('step end z',SE)
for x in(-8.2,-15.8):tub(x,20.4,FG,1.25)
for x,z in((3.4,23.0),(14.6,23.0),(-25.6,21.),(24.,19.6)):tub(x,z,FG,1.2)
for x in(-21.6,-2.6):bench(T_,(x,20.5),FG+.02,face=1)
for x in(6.2,12.):bench(T_,(x,23.2),FG+.02,face=1)
# ---- 轨道
def track(z0,ry,a0,a1,sd,main=True):
    m=mesh('track');xs=np.arange(a0,a1+1,4.);Bc=col('#cdc3b6');prof=[(-2.9,-1.0),(-1.75,-.24),(1.75,-.24),(2.9,-1.0)]
    for a,b in zip(xs,xs[1:]):
        for (p,h),(q,j) in zip(prof,prof[1:]):m.quad([(a,ry+h,z0+p),(a,ry+j,z0+q),(b,ry+j,z0+q),(b,ry+h,z0+p)],Bc*.88,.2,unit((0,q-p,-(j-h))))
    for i in range(int((a1-a0)/.62)):
        x=a0+i*.62;m.box((.25,.16,2.5),(x,ry-.235,z0),vary(col('#a98d74'),.07),1.,.018,None,2,('-y',))
        if -65<x<95:
            for z in(-.7825,.7825):m.box((.17,.022,.30),(x,ry-.146,z0+z),col('#8b7d73'),0.,.004)
    P=[(-.07,-.14),(-.07,-.125),(-.012,-.105),(-.012,-.045),(-.036,-.035),(-.036,-.006),(-.026,0),(.026,0),(.036,-.006),(.036,-.035),(.012,-.045),(.012,-.105),(.07,-.125),(.07,-.14)]
    for z in(-.7525,.7525):
        for a,b in zip(xs,xs[1:]):
            for (p,h),(q,j) in zip(P,P[1:]):m.quad([(a,ry+h,z0+z+p),(a,ry+j,z0+z+q),(b,ry+j,z0+z+q),(b,ry+h,z0+z+p)],col('#dfe3ea') if h==0 and j==0 else col('#a9a4a8') if h>-.04 and j>-.04 else col('#8a7468'),0.,unit((0,q-p,-(j-h))))
    s=mesh('stones');n=90000 if sd==1 else 30000
    x=np.where(rng.random(n)<.62,rng.uniform(-6,42,n),rng.uniform(-70,95,n)) if sd==1 else rng.uniform(-70,95,n);z=rng.uniform(-1.95,1.95,n);k=(x-a0)/.62;ok=~((np.abs(k-np.round(k))*.62<.14)&(np.abs(z)<1.24))&~(np.abs(np.abs(z)-.7525)<.09);x,z=x[ok],z[ok];n=len(x);r=rng.uniform(.026,.055,n);y=ry-.225+rng.uniform(-.005,.03,n)-np.maximum(0,np.abs(z)-1.7)*.4;a=rng.uniform(0,6.3,n)
    T=[np.stack([x+r*np.cos(a+t)*rng.uniform(.75,1.2,n),y+r*rng.uniform(-.1,.3,n),z0+z+r*np.sin(a+t)*rng.uniform(.75,1.2,n)],1) for t in(0,1.6,3.1,4.7)];p=np.stack([x+rng.uniform(-.3,.3,n)*r,y+r*rng.uniform(.6,.95,n),z0+z+rng.uniform(-.3,.3,n)*r],1);C=np.clip(Bc*rng.uniform(.80,1.10,n)[:,None],0,1)
    for j in range(4):q=np.stack([p,T[(j+1)%4],T[j]],1);N=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);N=unit(N*np.where(N[:,1:2]>0,1,-1));s.tri(q.reshape(-1,3),np.repeat(N,3,0),np.repeat(C,3,0),np.zeros((3*n,2)),0.)
track(0.,-1.10,-230,230,1);track(-12.4,-1.10,-230,230,2);track(-17.,-1.10,-230,230,3)
exec(open('/tmp/t/forin.py').read())
# 东边山脚的矮石墙，长着青苔和蕨
m=mesh('ewall');EWZ=-20.6
masonry(m,(-75,EWZ),(88,EWZ),lambda x,z:.35,lambda x,z:-2.4,(0,1),.36,SG2)
for x in np.arange(-75,88,1.05):m.box((1.03,.16,.46),(x+.52,.40,EWZ-.12),vary(SG,.05),.2,.03)
exec(open('/tmp/t/forlife.py').read())
save('/tmp/t/forst',dict(sign3=SIGN3,lampin=LAMPIN,signs=SIGNS,clocks=CLOCKS,board=SB,stair=[sx0,sx1,DZ,SE],exit=EXIT,foot=FX),WARP)

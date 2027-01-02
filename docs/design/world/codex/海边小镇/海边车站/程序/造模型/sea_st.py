# 海边车站细模型：python3 sea_st.py -> sea_st.npz/json。x 沿轨道往南（尽头那边），z 往西（站房、广场那边）为正，y=0 是月台边，海拔 20.40。原点见 c_海边车站.py
import json,math,sys,numpy as np
from lkit import *
import lkit
exec(open('/tmp/t/calm.py').read())
_ir=lkit.irail
def irail(*a,**k):k['leaf']=False;return _ir(*a,**k)
_f=open('/tmp/t/forst.py').read();exec(_f[_f.index("WARP="):_f.index("def shingles")])
exec(_f[_f.index("def clockface"):_f.index("for x,z in((mid(XW)[2]")]) if 0 else None
IR=col('#5f9fb2');IR2=col('#508ea2');CALM['块差']=.62;lkit.LIFT['gap']=2.6;lkit.LSM.update(STEEL=col('#c3cfd0'),MIR2=1);TILE=col('#c38460');lkit.IR,lkit.IR2,lkit.TILE=IR,IR2,TILE;lkit.STONE=col('#dccfb4');lkit.STONE2=col('#c9bb9c');lkit.WHITE=WHITE=col('#fbf5e8')
SG,SG2=col('#cdc4b0'),col('#beb297');TR=col('#e9dcc2');PLA=col('#f4e9d3');PLB=col('#e8d8c2');WB_=col('#f6f1e4');SEAG=col('#a9c6c4');DKW=IR2
def column(m,foot,top,r=.095,st=None):          # 柱身多切几圈：两头插在座子和柱头里，那里的暗不会拖满整根
    x,y,z=foot;st=lkit.STONE if st is None else st;m.box((.38,.30,.38),(x,y+.12,z),vary(st,.03),.2,.03,None,0,('-y',))
    m.lathe([(r*1.7,.27),(r*1.75,.33),(r*1.35,.37),(r*1.30,.62),(r*1.42,.66),(r*1.1,.70),(r,.74)],foot,IR,0.,16);a,b=y+.74,top-.34;n=max(3,round((b-a)/.45));H=[a-.02,*np.linspace(a+.01,b-.01,n),b+.02];m.tube([(x,h,z) for h in H],[r-r*.12*min(1,max(0,(h-a)/(b-a))) for h in H],IR,0.,16,False)
    m.lathe([(r*.88,top-y-.34),(r*1.2,top-y-.31),(r*.95,top-y-.27),(r*1.05,top-y-.18),(r*1.6,top-y-.06),(r*1.7,top-y)],foot,IR,0.,16)
PG=-7.5;PM=-3.2;DOT=mesh('dots','dots');GL=mesh('fglass','glass');W=mesh('walls');T_=mesh('things')
V3=lambda o:np.array([o[0],0,o[1]],float)
import ast
def borrow(fn,names,ren={}):          # 从别的车站拿零件的做法
    t=open('/tmp/t/'+fn).read()
    for nd in ast.parse(t).body:
        if isinstance(nd,(ast.FunctionDef,ast.ClassDef)) and nd.name in names:
            q=ast.get_source_segment(t,nd)
            if nd.name in ren:q=q.replace('def '+nd.name+'(','def '+ren[nd.name]+'(',1)
            exec(compile(q,fn,'exec'),globals())
borrow('leafst.py',('sfoot','cornice','wlamp','board'))
FOOT=[col(c) for c in('#dccfb2','#cfc19f','#e5d9bf','#c9ba97','#d6c8aa')]
WINL=[];DOORL=[];LAMPIN=[]
# ---- 月台：西边一条、中间一条，在铁轨尽头连在一起
PX0,XE,HX=-52.,57.2,66.;WB=8.8;IE,IW=-10.5,-1.9;HZ=-19.4
def plat(tag,x0,x1,z0,z1,edges,nx):
    m=mesh(tag);xs=np.linspace(x0,x1,nx)
    for a,b in zip(xs,xs[1:]):
        lo,hi=z0,z1
        for ze,s in edges:
            coping(m,a,b,ze,s,yp,c=SG*1.04);z=ze-s*.555;tactile(m,DOT,a,b,z-s*.10,z-s*.40,yp,-s)
            for u,v,k in((0,.10,.92),(.40,.46,.88)):q=sorted((z-s*u,z-s*v));m.quad([(a,0,q[0]),(a,0,q[1]),(b,0,q[1]),(b,0,q[0])],SG*k,.4,UP)
            masonry(m,(a,ze-s*.13),(b,ze-s*.13),lambda x,z:-.15,lambda x,z:-1.62,(0,s),.33,SG2)
            if s>0:hi=z-.46
            else:lo=z+.46
        paving(m,a,b,lo,hi,yp,.62,SG)
CALM['块差']=1.15;plat('west',PX0,XE,1.9,WB,[(1.9,-1)],7);plat('island',PX0,XE,IE,IW,[(IE,-1),(IW,1)],7)
for tag,za,zb in(('west',2.0,WB),('island',IE+.1,IW-.1)):masonry(mesh(tag),(PX0,za),(PX0,zb),lambda X,z:-.012,lambda X,z:-2.3,(-1,0),.36,SG2)
m=mesh('head');paving(m,XE+.95,HX,HZ,WB,yp,.62,SG)
for za,zb in((IE-9.,IE),(IW,1.9)):          # 尽头对着铁轨的边
    n=round((zb-za)/1.);zs=np.linspace(max(za,HZ),zb,n+1)
    for a,b in zip(zs,zs[1:]):m.box((.55,.15,b-a-.008),(XE+.275,-.075,(a+b)/2),vary(SG*1.04,.035),.4,.025)
    masonry(m,(XE+.12,max(za,HZ)),(XE+.12,zb),lambda x,z:-.15,lambda x,z:-1.8,(-1,0),.33,SG2)
    for i in range(int((zb-max(za,HZ))/.3)):z=max(za,HZ)+.3*i;tactile(m,DOT,XE+.62,XE+.92,z,z+.3,yp,1)
    m.quad([(XE+.55,0,max(za,HZ)),(XE+.55,0,zb),(XE+.95,0,zb),(XE+.95,0,max(za,HZ))],SG*.9,.4,UP)
for za,zb in((IE,IW),(1.9,WB)):paving(m,XE,XE+.95,za,zb,yp,.62,SG)
CALM['块差']=.62;R_=mesh('rail');rz=WB-.16
def gate(x,z0,z1):
    m=R_
    for h in(.14,1.04):m.beam((x,h,z0),(x,h,z1),.035,.035,IR,0.,.006)
    for i in range(8):z=z0+(z1-z0)*(i+.5)/8;m.box((.016,.9,.016),(x,.59,z),IR,0.,.002)
    for z in(z0,z1):m.tube([(x,.02,z),(x,1.08,z)],.022,IR,0.,8)
    m.box((.03,.20,.40),(x,.75,(z0+z1)/2),YELLOW,0.,.004)
LX=34.6;TX0,TX1=54.35,56.75                       # 电梯，室外楼梯的上口
for a,b in((PX0+.15,-17.35),(24.0,LX-.85),(LX+.85,TX0),(TX1,HX-.2)):irail(R_,[(a,0,rz),(b,0,rz)])
irail(R_,[(HX-.2,0,rz),(HX-.2,0,HZ+.2)],first=False);irail(R_,[(HX-.2,0,HZ+.2),(XE+.3,0,HZ+.2)],first=False)
x=PX0+.15;irail(R_,[(x,0,rz),(x,0,4.6)],first=False);gate(x,4.5,3.5);irail(R_,[(x,0,IE+2.7),(x,0,IW-2.7)]);gate(x,IE+2.6,IE+1.6);gate(x,IW-2.6,IW-1.6)
# ---- 挡土墙：一格一个盲拱，像海堤
lkit.M,_K=M,None
awall(PX0,-17.3,8.9,lambda x:7.5,'wall',5.75,1);awall(23.5,HX,8.9,lambda x:7.5,'wall',5.3,1)
for k,(v) in enumerate(M['wall'].v):M['wall'].v[k]=np.asarray(v)+[0,-7.5,0]
S0=mesh('swall');masonry(S0,(HX+.05,HZ),(HX+.05,9.2),lambda x,z:-.24,lambda x,z:-7.,(1,0),.42,lkit.STONE2,(.7,1.25))
for z in np.arange(HZ,9.,1.2):S0.box((.60,.24,1.19),(HX+.02,-.13,z+.6),vary(lkit.STONE,.04),.2,.03)
masonry(S0,(PX0+.0,WB),(PX0+.0,9.25),lambda x,z:-.24,lambda x,z:-7.,(-1,0),.42,lkit.STONE2)
# ---- 雨棚：浅浅的弧，像浪；蓝铁柱、淡海绿的铁皮、白木板底、白木花边
def canopy(tag,xs,zc,half,Wd,eh=3.05,rise=.62,ends=1.3):
    m,t=mesh(tag),mesh(tag+'_roof');X0,X1=xs[0]-ends,xs[-1]+ends;y=lambda q:eh+rise*(1-(q/Wd)**2);sl=lambda q:-2*rise*q/Wd**2
    Q=np.linspace(-Wd,Wd,15);Nn=lambda q:unit(np.array([0,1.,-sl(q)]))
    for x in xs:
        for s in(-1,1):
            top=y(half)-.24;column(m,(x,0,zc+s*half),top,.088,lkit.STONE);curl(m,x,zc+s*half,y(half+.80)-.155,s,.80,.62+y(half+.80)-y(half));curl(m,x,zc+s*half,y(half-.95)-.155,-s,.95,.62)
            for e in(-1,1):
                if (x==xs[0] and e<0) or (x==xs[-1] and e>0):continue
                curlx(m,x,zc+s*half,top+.03,e,1.0,.72)
        for a,b in zip(Q,Q[1:]):m.beam((x,y(a)-.12,zc+a),(x,y(b)-.12,zc+b),.07,.15,IR,0.,.006)
        m.tube([(x,y(half)-.20,zc-half),(x,y(half)-.20,zc+half)],.022,IR,0.,8)
    for s in(-1,1):m.beam((X0+.05,y(half)-.17,zc+s*half),(X1-.05,y(half)-.17,zc+s*half),.08,.14,IR,0.,.008)
    nx=round((X1-X0)/2.75);xx=np.linspace(X0,X1,nx+1)
    for a,b in zip(xx,xx[1:]):
        for u,v in zip(Q,Q[1:]):
            m.quad([(a,y(u)-.026,zc+u),(b,y(u)-.026,zc+u),(b,y(v)-.026,zc+v),(a,y(v)-.026,zc+v)],WB_*.92,1.44,-Nn((u+v)/2),grain=(1,0,0))
            for k_ in range(3):
                u_,v_=u+(v-u)*k_/3+.002,u+(v-u)*(k_+1)/3-.002;yy=lambda q:y(u)+(y(v)-y(u))*(q-u)/(v-u)-.03;m.quad([(a,yy(u_),zc+u_),(b,yy(u_),zc+u_),(b,yy(v_),zc+v_),(a,yy(v_),zc+v_)],vary(col('#f3e7d0'),.02),1.44,-Nn((u+v)/2),grain=(1,0,0))
    ns=round((X1-X0)/.46);xs_=np.linspace(X0-.05,X1+.05,ns+1)
    for i in range(ns):
        a,b=xs_[i],xs_[i+1];k=vary(SEAG,.018)
        rows=[[(xx_,y(q)+.035,zc+q*1.012) for q in Q] for xx_ in(a,b)];t.strip(rows,k,0.,[[Nn(q) for q in Q]]*2)
        for u,v in zip(Q,Q[1:]):t.beam((a,y(u)+.05,zc+u*1.012),(a,y(v)+.05,zc+v*1.012),.028,.05,SEAG*.93,0.,.004)
    for s in(-1,1):
        m.beam((X0-.05,y(Wd)-.02,zc+s*Wd),(X1+.05,y(Wd)-.02,zc+s*Wd),.05,.12,IR,0.,.008);m.tube([(X0-.05,y(Wd)+.03,zc+s*(Wd+.08)),(X1+.05,y(Wd)+.03,zc+s*(Wd+.08))],.055,IR,0.,10)
        n=round((X1-X0)/.115)          # 白木花边，一长一短
        for i in range(n):x=X0+(X1-X0)*(i+.5)/n;fringe(m,(x,y(Wd)-.07,zc+s*(Wd-.01)),(1,0,0),(0,0,s),.105,.27 if i%2 else .20)
    for x,e in((X0,-1),(X1,1)):
        for u,v in zip(Q,Q[1:]):m.beam((x+e*.03,y(u)-.03,zc+u),(x+e*.03,y(v)-.03,zc+v),.05,.17,IR,0.,.006)
        n=round(2*Wd/.115)
        for i in range(n):q=-Wd+2*Wd*(i+.5)/n;fringe(m,(x+e*.0,y(q)-.09,zc+q),(0,0,1),(e,0,0),.105,.27 if i%2 else .20)
def fringe(m,p,u,n,w,h):
    p,u,n=np.array(p,float),np.array(u,float),np.array(n,float);k=vary(WB_,.02);r=w/2;A=[p-u*r,p+u*r,p+u*r-UP*(h-r)]+[p-UP*(h-r)+u*r*math.cos(t)-UP*r*math.sin(t) for t in np.linspace(0,PI,6)[1:-1]]+[p-u*r-UP*(h-r)]
    for s in(-1,1):
        B=[a+n*s*.009 for a in A]
        for i in range(1,len(B)-1):m.tri([B[0],B[i],B[i+1]],n*s,k,np.zeros((3,2)),0.)
CW,CI=5.3,-6.2;XW=[-27.5+5.5*i for i in range(11)];XI=[-41.25+5.5*i for i in range(16)]
canopy('cw',XW,CW,1.25,2.85);canopy('ci',XI,CI,1.75,3.55,3.05,.80)
mid=lambda X:[(a+b)/2 for a,b in zip(X,X[1:])]
for i,x in enumerate(mid(XW)):
    if i in(0,2,7,9):bench(T_,(x,CW+.25),0.,face=-1)
for i,x in enumerate(mid(XI)):
    if i in(1,3,6,8,11,13):bench(T_,(x,CI),0.)
SIGNS=[];CLOCKS=[]
def sign(x,z,h=2.52):
    c=np.array([x,h,z]);T_.box((2.1,.46,.05),c,WHITE,0.,.012)
    for s in(-1,1):T_.beam(c+[-1.09,s*.235,0],c+[1.09,s*.235,0],.05,.07,IR,0.,.01);T_.beam(c+[s*1.07,-.25,0],c+[s*1.07,.25,0],.05,.07,IR,0.,.01,up=(0,0,1));T_.tube([c+[s*.8,.25,0],c+[s*.8,.95,0]],.013,IR,0.,6);T_.box((2.02,.035,.004),c+[0,-.165,s*.027],IR,0.,0.);SIGNS.append([x,float(h),z+s*.030,s])
def clockface(c,n,r,rim):
    c=np.asarray(c,float);n=np.asarray(n,float);u=np.array([-n[2],0,n[0]]);A=np.linspace(0,2*PI,37);R=lambda q,o=0.:[c+n*o+(UP*math.cos(t)+u*math.sin(t))*q for t in A];m=T_
    for a,b in zip(R(r),R(r)[1:]):m.tri([c,a,b],n,col('#fff8ea'),np.zeros((3,2)),0.)
    for a,b in zip(R(r+rim/2,.02),R(r+rim/2,.02)[1:]):m.tube([a,b],rim/2,IR,0.,8,False)
    for k in range(12):t=k*PI/6;v=UP*math.cos(t)+u*math.sin(t);m.beam(c+v*r*.76+n*.006,c+v*r*.92+n*.006,r*(.07 if k%3 else .12),.008,col('#3a5a68'),0.,0.,up=n)
    for t,l,w in((2.35+PI*4/3,.52,.055),(5.25,.80,.035)):v=UP*math.cos(t)+u*math.sin(t);m.beam(c-v*r*.1+n*.014,c+v*r*l+n*.014,r*w*1.6,.008,col('#2f4854'),0.,0.,up=n)
    CLOCKS.append([*[round(float(q),3) for q in c],float(r)])
for i in(1,5,8):sign(mid(XW)[i],CW)
for i in(0,4,10,12):sign(mid(XI)[i],CI)
for x,z in((mid(XW)[3],CW),(mid(XI)[5],CI),(mid(XI)[9],CI)):
    for s in(-1,1):clockface((x+s*.07,2.66,z),(s,0,0),.27,.05)
    T_.lathe([(0,-.07),(.29,-.07),(.29,.07),(0,.07)],(0,0,0),IR,0.,4) if 0 else None;T_.box((.13,.36,.36),(x,2.66,z),IR,0.,.05);T_.tube([(x,2.95,z),(x,3.6,z)],.018,IR,0.,6)
G=mesh('glow','paper')
def pend(m,p,L=.5,s=1.):          # 白搪瓷罩小吊灯，码头上也用这种
    p=np.asarray(p,float);m.tube([p+UP*.12*s,p+UP*L],.011,IR2,0.,6);m.lathe([(0,.15*s),(.045*s,.14*s),(.06*s,.08*s),(.20*s,-.02*s),(.205*s,-.035*s),(.17*s,-.03*s),(0,.05*s)],p,IR,0.,18);m.lathe([(.16*s,-.026*s),(.05*s,.045*s),(0,.05*s)],p,WHITE,0.,14);G.lathe([(0,-.075*s),(.045*s,-.055*s),(.058*s,-.01*s),(.03*s,.03*s),(0,.03*s)],p,col('#ffe9b8'),0.,12)
for X,z,h in((XW,CW,2.75),(XI,CI,2.85)):
    for i,x in enumerate(X):
        if i%2:pend(T_,(x,h,z),.68)
# ---- 尽头：车挡、花
def track(*a):pass
exec(_f[_f.index("def track("):_f.index("track(0.,")].replace("rng.uniform(-70,95,n)","rng.uniform(-70,57,n)"))
for i,z in enumerate((0.,-12.4,-17.1)):track(z,-1.10,-118,54,i+1)
for z in(0.,-12.4,-17.1):
    m=mesh('buf');x=54.6;zb_=max(z-2.9,-19.4);pass
    for s in(-1,1):
        m.beam((x,-1.3,z+s*.75),(x,-.05,z+s*.75),.22,.20,IR2,0.,.015,up=(1,0,0));m.beam((x+1.1,-1.25,z+s*.75),(x+.05,-.30,z+s*.75),.16,.16,IR2,0.,.012)
        m.lathe([(0,0)],(0,0,0),IR,0.,4) if 0 else None;m.tube([(x-.12,-.42,z+s*.86),(x-.48,-.42,z+s*.86)],.075,IRON*.8,0.,14);m.tube([(x-.48,-.42,z+s*.86),(x-.55,-.42,z+s*.86)],.20,IRON*.9,0.,20)
    n=7
    for i in range(n):q=-1.3+2.6*(i+.5)/n;m.box((.20,.36,2.6/n),(x-.02,-.42,z+q),col('#b7583f') if i%2==0 else WHITE,0.,.004)
for za,zb in((-20.5,IE+.05),(IW-.05,1.95)):          # 整个轨道槽铺平的道砟
    for a in range(-54,57,6):mesh('track').quad([(a,-1.345,za),(min(a+6,XE+.1),-1.345,za),(min(a+6,XE+.1),-1.345,zb),(a,-1.345,zb)],col('#cdc3b6')*.88,.2,UP)
    n=int(1500*(zb-za));x_,z_=rng.uniform(-30,57,n),rng.uniform(za+.1,zb-.1,n);r_=rng.uniform(.025,.055,n)
    ok=(np.abs(z_)>1.9)&(np.abs(z_+12.4)>1.9)&(np.abs(z_+17.1)>1.9)|(x_>54);x_,z_,r_=x_[ok],z_[ok],r_[ok];n=len(x_);a_=rng.uniform(0,6.3,n);T4=[np.stack([x_+r_*np.cos(a_+t),np.full(n,-1.35),z_+r_*np.sin(a_+t)],1) for t in(0,1.6,3.1,4.7)];p_=np.stack([x_,-1.345+r_*.75,z_],1);C_=np.clip(col('#cdc3b6')*rng.uniform(.80,1.10,n)[:,None],0,1)
    for j in range(4):q=np.stack([p_,T4[(j+1)%4],T4[j]],1);N_=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);N_=unit(N_*np.where(N_[:,1:2]>0,1,-1));mesh('stones').tri(q.reshape(-1,3),np.repeat(N_,3,0),np.repeat(C_,3,0),np.zeros((3*n,2)),0.)
# ---- 灰泥房子的零件
def bandh(P,L,h,t=.18,o=.07,c=TR,m=None):          # 横的石线脚
    n=max(1,round(L/1.6));m=m or W
    for i in range(n):a,b=L*i/n,L*(i+1)/n;m.beam(P(a+.003,h,o/2),P(b-.003,h,o/2),o+.02,t,vary(c,.025),.2,.012)
_bh=bandh
def bandh(P,L,h,t=.18,o=.07,c=TR,m=None):
    if t<.7:return _bh(P,L,h,t,o,c,m)
    R=np.random.RandomState(int(abs(P(0,0,0)[0]*7+P(0,0,0)[2]*3+L*5))%9999);m=m or W;_bh(P,L,h-.03,t-.10,.03,TR*.74,m);b=h-t/2;rows=(.34,.28,t-.62-.08)
    for rr in rows:
        u=0.
        while u<L-1e-6:
            w=R.uniform(.45,.92);w=L-u if L-u-w<.36 else w
            for a,e in [(u,u+w)] if L<19.9 else [(u,u+w)]:k=np.clip(TR*.94*R.uniform(.985,1.015),0,1);z=.050+R.uniform(0,.004);m.beam(P(a+.004,b+rr/2,z),P(e-.004,b+rr/2,z),.11,rr-.009,k,.2,.012)
            u+=w
        b+=rr
    n=max(1,round(L/1.5))
    for i in range(n):m.beam(P(L*i/n+.003,b+.035,.055),P(L*(i+1)/n-.003,b+.035,.055),.17,.08,vary(TR,.02),.2,.02)
def arched(P,L,o,c,w,h,h0,wc,door=True,depth=.30,sur=.24,leaf=IR,key=True,clear=False,op=0.):     # 拱门、拱窗。墙上先留 (c±w/2, h0, h0+h) 的洞
    r=w/2;sp=h0+h-r;A=np.linspace(PI,0,19);m=W;n3=o(c) if callable(o) else V3(o);E=lambda t,q=0.:(c+(r+q)*math.cos(t),sp+(r+q)*math.sin(t))
    for t0,t1 in zip(A,A[1:]):
        a,b=E(t0),E(t1);m.quad([P(a[0],a[1],0),P(b[0],b[1],0),P(b[0],h0+h,0),P(a[0],h0+h,0)],wc,.2,n3)
        nn=unit(P(c,sp,0)-(P(a[0],a[1],0)+P(b[0],b[1],0))/2);m.quad([P(a[0],a[1],0),P(b[0],b[1],0),P(b[0],b[1],-depth),P(a[0],a[1],-depth)],TR*.96,.2,nn)
    for e in(-1,1):m.quad([P(c+e*r,h0,0),P(c+e*r,sp,0),P(c+e*r,sp,-depth),P(c+e*r,h0,-depth)],TR*.96,.2,unit(P(c-e,h0,0)-P(c,h0,0)))
    nv=13;B=np.linspace(PI,0,nv+1)
    for j in range(nv):
        q=sur+(.09 if key and j==nv//2 else 0);z=.05 if key and j==nv//2 else .032;F=[E(B[j]-.006),E(B[j+1]+.006),E(B[j+1]+.006,q),E(B[j]-.006,q)];k=vary(TR,.03);m.quad([P(u,v,z) for u,v in F],k,.2,n3)
        for i in range(4):u,v=F[i],F[(i+1)%4];cc=np.mean(F,0);m.quad([P(*u,z),P(*v,z),P(*v,-.02),P(*u,-.02)],k*.9,.2,unit((P(*u,0)+P(*v,0))/2-P(*cc,0)))
    h=h0
    while h<sp-.02:
        g=min(.34,sp-h);g=sp-h if sp-h-g<.12 else g
        for e in(-1,1):m.beam(P(c+e*(r+sur/2),h+.004,.0),P(c+e*(r+sur/2),h+g-.004,.0),sur+(.05 if round((h-h0)/.34)%2 else 0),.066,vary(TR,.03),.2,.006,up=n3)
        h+=g
    g=mesh('win_clear','clear') if clear else GL;gc=LGLASS if clear else None;zz=-depth*.75;WINL.append((P,tuple(float(v) for v in(n3[0],n3[2])),(c-r,c+r,h0,h0+h),'拱门' if door else '拱窗',clear));Fv=lambda pts,c_:[g.tri([P(c,sp,zz),P(*u,zz),P(*v,zz)],n3,c_,np.zeros((3,2)),0.) for u,v in zip(pts,pts[1:])]
    Fv([E(t) for t in A],col('#9fb8c4') if gc is None else gc);bb=lambda a,b,w_,k=.06,z=zz+.03,cc=leaf:m.beam(P(*a,z),P(*b,z),w_,k,cc,0.,.006,up=n3)
    bb((c-r,sp),(c+r,sp),.12);[bb((c,sp),E(t,-.02),.045) for t in np.linspace(PI,0,5)[1:-1]];[bb(E(t0,-.04),E(t1,-.04),.09) for t0,t1 in zip(A,A[1:])]
    if door:
        DOORL.append([[float(x) for x in P(c,h0,0)],[float(n3[0]),float(n3[2])],float(w),float(sp-h0),2,op]);P0_,n0_,bb0=P,n3,bb
        for s in(-1,1):
            ca_,sa_=math.cos(math.radians(op)),math.sin(math.radians(op));uh=c+s*(r-.02);P=(lambda u,h,q=0.,s=s,uh=uh:P0_(uh-s*((-s*(u-uh))*ca_+(q-zz)*sa_),h,zz-(-s*(u-uh))*sa_+(q-zz)*ca_)) if op else P0_;n3=unit(P(c,1.,1.)-P(c,1.,0.));bb=lambda a,b,w_,k=.06,z=zz+.03,cc=leaf,P=P,n3=n3:m.beam(P(*a,z),P(*b,z),w_,k,cc,0.,.006,up=n3)
            a,b=sorted((c+s*.012,c+s*(r-.02)));bb((a+.06,h0+.03),(a+.06,sp-.05),.12);bb((b-.06,h0+.03),(b-.06,sp-.05),.12)
            for h_,w_ in((h0+.13,.22),(h0+.95,.14),(sp-.12,.12)):bb((a,h_),(b,h_),w_)
            m.quad([P(a+.1,h0+.2,zz),P(b-.1,h0+.2,zz),P(b-.1,h0+.9,zz),P(a+.1,h0+.9,zz)],leaf*.92,0.,n3);m.quad([P(a+.1,h0+.2,zz-.02),P(b-.1,h0+.2,zz-.02),P(b-.1,h0+.9,zz-.02),P(a+.1,h0+.9,zz-.02)],leaf*.92,0.,-n3);[bb(((a+b)/2,h0+.25),((a+b)/2,h0+.88),(b-a)*.42,.04,z_,leaf*.97) for z_ in(zz+.015,zz-.03)]
            g.quad([P(a+.1,h0+1.,zz),P(b-.1,h0+1.,zz),P(b-.1,sp-.15,zz),P(a+.1,sp-.15,zz)],col('#a9bfc8') if gc is None else gc*.3,0.,n3);bb((a+.1,(h0+1.+sp-.15)/2),(b-.1,(h0+1.+sp-.15)/2),.035)
            hh=c+s*.11;[m.tube([P(hh,h0+.95,zz+k_),P(hh,h0+.97,zz+k_*1.9),P(hh,h0+1.33,zz+k_*1.9),P(hh,h0+1.35,zz+k_)],.014,YELLOW*.85,0.,8) for k_ in(.055,-.055)]
        P,n3=P0_,n0_
    else:
        g.quad([P(c-r,h0,zz),P(c+r,h0,zz),P(c+r,sp,zz),P(c-r,sp,zz)],col('#9fb8c4') if gc is None else gc,0.,n3);bb((c,h0),(c,sp),.05,cc=WHITE);bb((c-r,(h0+sp)/2),(c+r,(h0+sp)/2),.045,cc=WHITE)
        for e in(-1,1):bb((c+e*(r-.03),h0),(c+e*(r-.03),sp),.07,cc=WHITE)
        bb((c-r,h0+.03),(c+r,h0+.03),.07,cc=WHITE);m.beam(P(c-r-sur-.06,h0-.06,.08),P(c+r+sur+.06,h0-.06,.08),.24,.12,TR,.2,.012)
def shopwin(P,d,o,q,nx=2,clear=False):          # 大玻璃窗，蓝木框
    s0,s1,h0,h1=q;n3=V3(o);WINL.append((P,tuple(map(float,o)),q,'店窗',clear));(mesh('win_clear','clear') if clear else GL).quad([P(s0,h0,-.16),P(s1,h0,-.16),P(s1,h1,-.16),P(s0,h1,-.16)],LGLASS if clear else col('#9fb8c4'),0.,n3)
    for s,e in((s0,1),(s1,-1)):W.quad([P(s,h0,0),P(s,h1,0),P(s,h1,-.18),P(s,h0,-.18)],TR*.95,.2,d*e)
    W.quad([P(s0,h1,0),P(s1,h1,0),P(s1,h1,-.18),P(s0,h1,-.18)],TR*.9,.2,-UP);W.quad([P(s0,h0,0),P(s1,h0,0),P(s1,h0,-.18),P(s0,h0,-.18)],TR,.2,UP)
    b=lambda a,b_,w,k=.07,z=-.12,c=IR:W.beam(P(*a,z),P(*b_,z),w,k,c,0.,.006,up=n3)
    for s in np.linspace(s0+.04,s1-.04,nx+1):b((s,h0),(s,h1),.08)
    for h in(h0+.04,h0+(h1-h0)*.74,h1-.04):b((s0,h),(s1,h),.08)
    for s in(s0-.09,s1+.09):b((s,h0-.05),(s,h1+.05),.18,.07,.0,TR)
    b((s0-.18,h1+.10),(s1+.18,h1+.10),.20,.09,.01,TR);b((s0-.24,h0-.10),(s1+.24,h0-.10),.12,.22,.05,TR)
def quoin(x,z,ox,oz,h0,h1):          # 墙角石
    h=h0;i=0
    while h<h1-.1:
        g=min(.42,h1-h);a,b=(.62,.40) if i%2 else(.40,.62);k=np.clip((FOOT[(i*3+int(abs(x)))%5]*.35+TR*.62)*rng.uniform(.99,1.02),0,1);W.box((a,g-.012,.20),(x-ox*(a/2-.035),h+g/2,z-oz*(.10-.035)),k,.2,.022);W.box((.20,g-.012,b-.16),(x-ox*(.10-.035),h+g/2,z-oz*(.16+(b-.16)/2-.035)),k,.2,.022);h+=g;i+=1
# ---- 站房
HX0,HX1,HZ0,HZ1=-17.,17.,9.,18.5;EV=3.0
XC=[-14.8,-11.7,-8.6,-5.6,-2.8,0.,2.8,5.6,8.6,11.8];hw=.55
def wall(a,b,out,h0,h1,wins,arch=(),shop=(),c=PLA,shut=True,boxes=(),cl=lambda u,h:False,ops={}):
    L=math.dist(a,b);H=[(u-hw,u+hw,h,h+1.6) for u,h in wins]+[(u-w/2,u+w/2,h,h+t) for u,w,t,h,_ in arch]+[q[:4] for q in shop];P,d=panel(W,a,b,out,h0,h1,c,.2,H)
    for i,(u,h) in enumerate(wins):WINL.append((P,tuple(map(float,out)),(u-hw,u+hw,h,h+1.6),'窗',bool(cl(u,h))));win(W,mesh('win_clear','clear') if cl(u,h) else GL,P,d,out,(u-hw,u+hw,h,h+1.6),shut,(round(u,1),round(h,1)) in boxes)
    for u,w,t,h,dr in arch:arched(P,L,out,u,w,t,h,c,dr,clear=bool(cl(u,h)),op=ops.get(round(u,2),0.))
    for q in shop:
        if len(q)>4:continue
        shopwin(P,d,out,q,2,bool(cl((q[0]+q[1])/2,q[2])))
    return P,d,L
s=lambda x:x-HX0
FB=[(round(s(u),1),round(h+.95,1)) for u,h in((-5.6,PM),(5.6,PM),(-11.7,PM),(8.6,PM),(0.,0.),(-8.6,0.),(11.8,0.))]
Pf,df,_=wall((HX0,HZ1),(14.5,HZ1),(0,1),PG,EV,[(s(u),PG+.95) for u in(-14.8,-11.7,-8.6,8.6,11.8)]+[(s(u),h+.95) for u in XC for h in(PM,0.)],[(s(0.),2.4,3.1,PG,True),(s(-4.2),1.9,2.8,PG,True),(s(4.2),1.9,2.8,PG,True)],boxes=FB,cl=lambda u,h:(-7.6<u+HX0<9.6) or (u+HX0>9.6 and (h<PM or h>0)),ops={17.:88.,12.8:88.,21.2:88.})
Pt,dt,_=wall((14.5,HZ1),(HX1,HZ1),(0,1),0.,EV,[]);Pb,db,_=wall((HX0,HZ0),(HX1,HZ0),(0,-1),-.4,EV,[(s(u),.95) for u in(-14.8,-12.,-6.,0.,6.,8.8,11.8,14.6)],[(s(u),2.,2.5,0.,True) for u in(-9.,-3.,3.)],cl=lambda u,h:u+HX0>-7.6,ops={14.:88.,20.:88.})
Pn,dn,_=wall((HX0,HZ0),(HX0,HZ1),(-1,0),PG,EV,[(9.5-v,h+.95) for v in(1.9,4.75,7.6) for h in(PG,PM,0.)],boxes=[(round(9.5-4.75,1),round(PM+.95,1))]);Ps,ds,_=wall((HX1,HZ0),(HX1,HZ1),(1,0),-.2,EV,[(2.4,.95)],[(7.2,1.4,2.3,0.,True)],cl=lambda u,h:True,ops={7.2:88.})
for P,L in((Pf,31.5),(Pn,9.5)):
    bandh(P,L,PG+.42,.84,.09,TR*.95) if P is Pn else [bandh(lambda a,h,q,_a=a0:P(_a+a,h,q),a1-a0,PG+.42,.84,.09,TR*.95) for a0,a1 in((0,s(-5.45)),(s(5.45),L))];bandh(P,L,PM-.35,.20,.09)
for P,L in((Pf,31.5),(Pn,9.5)):bandh(P,L,-.32,.14,.06)
for P,L in((Pf,34.),(Pb,34.),(Pn,9.5),(Ps,9.5)):bandh(P,L,EV-.10,.14,.17);bandh(P,L,EV-.21,.10,.11);bandh(P,L,EV-.44,.07,.06);[W.box((.0,.0,.0),(0,0,0),TR) if 0 else W.beam(P(u_-.055,EV-.325,.05),P(u_+.055,EV-.325,.05),.10,.12,vary(TR,.02),.2,.012) for u_ in np.arange(.2,L-.1,.30)]
for x,z,ox,oz,h in((HX0,HZ1,-1,1,PG+.85),(HX0,HZ0,-1,-1,0.),(HX1,HZ0,1,-1,0.),(HX1,HZ1,1,1,1.0)):quoin(x,z,ox,oz,h,EV-.3)
def hip(tag,x0,x1,z0,z1,ev,pitch,over=.62):          # 四面坡的瓦顶
    m=mesh(tag+'_tiles');X0,X1,Z0,Z1=x0-over,x1+over,z0-over,z1+over;Wd=(Z1-Z0)/2;zc=(z0+z1)/2;ry=ev+Wd*pitch;k=math.hypot(1,pitch);A,B=np.array([X0+Wd,ry,zc]),np.array([X1-Wd,ry,zc]);C=[np.array(p,float) for p in((X0,ev,Z0),(X1,ev,Z0),(X1,ev,Z1),(X0,ev,Z1))]
    for a,b,up,poly in((C[0],C[1],(0,pitch,1),[C[0],C[1],B,A]),(C[2],C[3],(0,pitch,-1),[C[2],C[3],A,B]),(C[1],C[2],(-1,pitch,0),[C[1],C[2],B,B]),(C[3],C[0],(1,pitch,0),[C[3],C[0],A,A])):
        up=np.array(up,float)/k;N=unit(np.cross(b-a,up));N=N if N[1]>0 else -N;m.quad(poly,TILE*.62,0.,N);q=Mesh('q','trim') if 0 else type(m)('q','trim');tiles(q,a,b,up,Wd*k,TILE);v,n,c,uv,kd=q.arrays();v3=v.reshape(-1,3,3);ce=v3.mean(1);d=unit(b-a);L=np.linalg.norm(b-a);u=(ce-a)@d;w=np.linalg.norm((ce-a)*[1,0,1]-np.outer(u,d),axis=1);ar=np.linalg.norm(np.cross(v3[:,1]-v3[:,0],v3[:,2]-v3[:,0]),axis=1);ok=(u>w-.05)&(u<L-w+.05)&(ar<1);f=np.repeat(ok,3);kd=np.asarray(kd).reshape(len(v),-1)[:,0];m.tri(v[f]+N*.03,n[f],c[f],uv[f],.35)
    lkit.ridge(m,A,B,TILE*.97);[lkit.ridge(m,p+UP*.05,q+UP*.03,TILE*.97) for p,q in((C[0],A),(C[3],A),(C[1],B),(C[2],B))]
    m=W
    for a,b in zip(C,C[1:]+C[:1]):
        d=unit(b-a);o=np.cross(UP,d);o=o if (o@(a-np.array([(X0+X1)/2,ev,zc])))>0 else -o;m.beam(a-UP*.03,b-UP*.03,.05,.12,WHITE*.97,0.,.008);m.tube([a+o*.09+UP*.0,b+o*.09+UP*.0],.065,IR,0.,10);i=-o
        m.quad([a,b,b+i*over-d*over,a+i*over+d*over],WB_*.97,1.3+.14,-UP,grain=d);n=round(np.linalg.norm(b-a)/.85)
        for j in range(1,n):p=a+(b-a)*j/n;m.beam(p-UP*.075,p+i*(over-.02)-UP*.075,.075,.11,WHITE*.95,0.,.01)
    return ry
RY=hip('hr',HX0,HX1,HZ0,HZ1,EV+.03,.56)
for x,z in((-9.6,15.4),(10.2,12.2)):
    y=EV+.03+(5.37-abs(z-13.75))*.56;W.box((.95,2.3,.62),(x,y+.55,z),PLA*.98,.2,.02);W.box((1.12,.12,.79),(x,y+1.62,z),TR,.2,.02);W.box((1.02,.10,.69),(x,y+.95,z),TR,.2,.015)
    for e in(-1,1):W.box((.28,.26,.40),(x+e*.26,y+1.8,z),TILE*.95,.35,.02);W.box((.44,.05,.56),(x+e*.26,y+1.95,z),TILE,.35,.02)
# 南头的小店，屋顶是看海的平台
SX0,SX1,SZ0,SZ1=14.5,23.5,8.8,20.75;tp=0.;sf=lambda x:x-SX0
P,d,_=wall((SX0,SZ1),(SX1,SZ1),(0,1),PG,.95,[],[],[(sf(15.4),sf(17.6),PG+.75,PG+2.95),(sf(20.4),sf(22.6),PG+.75,PG+2.95),(sf(18.2),sf(19.8),PG,PG+2.95,'门')]+[(sf(u-.8),sf(u+.8),PM+.8,PM+2.45) for u in(16.5,19.,21.5)],PLB,cl=lambda u,h:h<PM);Psf=P
_z=-.12;_B=lambda a,b,w,k=.07,z=-.12,c=IR:W.beam(Psf(*a,z),Psf(*b,z),w,k,c,0.,.006,up=(0,0,1));d0,d1=sf(18.2),sf(19.8)
for s_,e in((d0,1),(d1,-1)):W.quad([Psf(s_,PG,0),Psf(s_,PG+2.95,0),Psf(s_,PG+2.95,-.18),Psf(s_,PG,-.18)],TR*.95,.2,(e,0,0))
W.quad([Psf(d0,PG+2.95,0),Psf(d1,PG+2.95,0),Psf(d1,PG+2.95,-.18),Psf(d0,PG+2.95,-.18)],TR*.9,.2,-UP)
for s_ in(d0+.04,d1-.04):_B((s_,PG),(s_,PG+2.95),.08)
for h in(PG+2.24,PG+2.91):_B((d0,h),(d1,h),.08)
_B((sf(19.),PG+2.24),(sf(19.),PG+2.95),.05);mesh('win_clear','clear').quad([Psf(d0,PG+2.24,-.13),Psf(d1,PG+2.24,-.13),Psf(d1,PG+2.95,-.13),Psf(d0,PG+2.95,-.13)],LGLASS,0.,(0,0,1))
for s_ in(d0-.09,d1+.09):_B((s_,PG),(s_,PG+3.0),.18,.07,.0,TR)
_B((d0-.18,PG+3.05),(d1+.18,PG+3.05),.20,.09,.01,TR);DOORL.append([[19.,PG,SZ1],[0.,1.],1.6,2.24,2,88.])
def gleaf(x,y,z,a,w,h,c=IR,m=None,cl='win_clear',k=0.):          # 一扇玻璃木门：(x,z) 门轴，a 门扇朝哪边（0 = 往 +x，90 = 往 -z），下面木板上面玻璃
    m=m or W;t=math.radians(a);d=np.array([math.cos(t),0,-math.sin(t)]);n=np.array([math.sin(t),0,math.cos(t)]);o=np.array([x,y,z],float);Q=lambda u,v,q=0.:o+d*u+UP*v+n*q
    for u in(.05,w-.05):m.beam(Q(u,.015),Q(u,h-.01),.10,.05,c,k,.008,up=n)
    for v,g_ in((.12,.20),(.92,.12),(h-.06,.10)):m.beam(Q(.02,v),Q(w-.02,v),.046,g_,c,k,.008)
    m.beam(Q(w/2,.2),Q(w/2,.88),w-.18,.024,c*.94,k,.004,up=n);m.beam(Q(w/2,.28),Q(w/2,.80),w-.34,.040,c*.98,k,.012,up=n)
    mesh(cl,'clear').quad([Q(.09,.97),Q(w-.09,.97),Q(w-.09,h-.1),Q(.09,h-.1)],LGLASS*.3,0.,n);m.beam(Q(w/2,.97),Q(w/2,h-.1),.035,.035,c,k,.005,up=n)
    for s_ in(-1,1):m.tube([Q(w-.07,1.0,s_*.025),Q(w-.07,1.02,s_*.075),Q(w-.07,1.32,s_*.075),Q(w-.07,1.34,s_*.025)],.013,YELLOW*.85,0.,8)
gleaf(18.27,PG+.01,SZ1-.14,88.,.72,2.18);gleaf(19.73,PG+.01,SZ1-.14,92.,.72,2.18)
wall((SX1,SZ0),(SX1,SZ1),(1,0),PG,.95,[],[],[(q-SZ0-.8,q-SZ0+.8,h,h+t) for q in(16.6,19.0) for h,t in((PG+.8,2.1),(PM+.8,1.65))],PLB,cl=lambda u,h:h<PM);P2,_,_=wall((SX0,HZ1),(SX0,SZ1),(-1,0),PG,.95,[],[],[],PLB);wall((SX1,SZ0),(HX1,SZ0),(0,-1),-.4,.95,[],[],[],PLB)
for P,L in((Psf,9.),(P2,2.25),(lambda a,h,q:np.array([SX1+q,h,SZ1-a]),11.95)):bandh(P,L,PG+.36,.72,.09,TR*.95) if L!=9. else [bandh(lambda a,h,q,_a=a0:P(_a+a,h,q),a1-a0,PG+.36,.72,.09,TR*.95) for a0,a1 in((0,sf(18.1)),(sf(19.9),9.))];bandh(P,L,PM-.12,.18,.09);bandh(P,L,-.12,.20,.11)
paving(W,HX1,SX1,SZ0+.1,SZ1-.1,yp,.55,SG);paving(W,SX0+.1,HX1,HZ1,SZ1-.1,yp,.55,SG)
for a,b,n in(((SX0,SZ1-.13),(SX1,SZ1-.13),(0,-1)),((SX1-.13,SZ0),(SX1-.13,SZ1),(-1,0)),((HX1,SZ0+.13),(SX1,SZ0+.13),(0,1)),((SX0+.13,HZ1),(SX0+.13,SZ1),(1,0))):
    q=np.array(n)*.13;panel(W,np.array(a)+q,np.array(b)+q,n,0.,.95,PLB,.2);W.beam((a[0],1.0,a[1]),(b[0],1.0,b[1]),.38,.12,TR,.2,.02)
for x,z in((15.6,20.0),(22.7,20.0),(22.7,9.7)):planter(T_,x,0.,z,1.25)
def parasol(x,z,y):
    m=T_;m.lathe([(0,0),(.26,0),(.26,.06),(.05,.10),(0,.10)],(x,y,z),lkit.STONE,.2,18);m.tube([(x,y+.05,z),(x,y+2.55,z)],.022,WHITE,0.,8);n=8
    for i in range(n*2):
        a0,a1=i*PI/n,(i+1)*PI/n;e=lambda a,r,h:np.array([x+r*math.cos(a),y+h,z+r*math.sin(a)]);k=WHITE if (i//2)%2 else IR
        for r0,h0,r1,h1 in((0,2.52,.62,2.38),(.62,2.38,1.3,2.10)):q=[e(a0,r0,h0),e(a0,r1,h1),e(a1,r1,h1),e(a1,r0,h0)];nn=unit(np.cross(q[2]-q[0],q[1]-q[0])+np.cross(q[3]-q[0],q[2]-q[0]));nn=nn if nn[1]>0 else -nn;m.quad(q,k,0.,nn);m.quad([p-UP*.012 for p in q],k*.9,0.,-nn)
        q=[e(a0,1.3,2.10),e(a1,1.3,2.10),e(a1,1.31,1.94),e(a0,1.31,1.94)];m.quad(q,k,0.,e((a0+a1)/2,1,0)-e(0,0,0));m.quad(q,k*.9,0.,-(e((a0+a1)/2,1,0)-e(0,0,0)))
    m.lathe([(0,.70),(.42,.70),(.42,.74),(0,.74)],(x,y,z),WHITE,0.,24);m.tube([(x,y+.1,z),(x,y+.7,z)],.04,IR,0.,8)
    for a in(.6,2.7,4.8):
        X,Z=x+.85*math.cos(a),z+.85*math.sin(a);m.lathe([(0,.44),(.19,.44),(.19,.47),(0,.47)],(X,y,Z),IR,0.,16);[m.tube([(X+.15*math.cos(b),y,Z+.15*math.sin(b)),(X+.10*math.cos(b),y+.44,Z+.10*math.sin(b))],.013,IR2,0.,6) for b in(0,1.57,3.14,4.71)]
parasol(20.2,18.3,0.);parasol(20.2,12.0,0.)
# 布棚：蓝白条
def awning(x0,x1,z,h,out=1.5,drop=.62):
    n=round((x1-x0)/.38);m=T_
    for i in range(n):
        a,b=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n;k=IR if i%2==0 else WHITE;nn=unit(np.array([0,out,drop]));q=[(a,h,z),(b,h,z),(b,h-drop,z+out),(a,h-drop,z+out)];m.quad(q,k,0.,nn);m.quad([np.array(p)-UP*.012 for p in q],k*.88,0.,-nn)
        fringe(m,((a+b)/2,h-drop+.01,z+out),(1,0,0),(0,0,1),b-a,.24)if 0 else None;c=(a+b)/2;r=(b-a)/2;A=[(a,h-drop),(b,h-drop),(b,h-drop-.12)]+[(c+r*math.cos(t),h-drop-.12-r*.6*math.sin(t)) for t in np.linspace(0,PI,7)[1:-1]]+[(a,h-drop-.12)]
        for s in(-1,1):
            for j in range(1,len(A)-1):m.tri([(*A[q],z+out+s*.006) for q in(0,j,j+1)],(0,0,s),k,np.zeros((3,2)),0.)
    for x in(x0+.05,x1-.05):m.tube([(x,h-drop+.0,z+out-.02),(x,h-drop-.35,z+.02)],.016,IR2,0.,6)
    m.tube([(x0,h-drop,z+out-.01),(x1,h-drop,z+out-.01)],.02,IR2,0.,8)
awning(15.1,22.9,SZ1+.06,PG+3.75)
T_.box((4.4,.50,.06),(19.,PG+4.42,SZ1+.10),WHITE,0.,.012);[T_.beam((19-2.2,PG+4.42+q*.25,SZ1+.11),(19+2.2,PG+4.42+q*.25,SZ1+.11),.07,.05,IR,0.,.008) for q in(-1,1)];SHOP=[19.,PG+4.42,SZ1+.135]
# 钟楼
TC=(28.05,13.25);TRd=3.2;PT=lambda s_,h,q=0.:np.array([TC[0]+(TRd+q)*math.sin(s_/TRd),h,TC[1]+(TRd+q)*math.cos(s_/TRd)]);TN=lambda s_:np.array([math.sin(s_/TRd),0,math.cos(s_/TRd)])
Lc=2*PI*TRd;ang=lambda a:a*TRd
AW=[(ang(a),1.2,1.75,h) for a,hs in((0.,(PG+1.1,PM+1.0)),(PI/2,(PG+1.1,PM+1.0)),(PI,()),(-PI/2,(PM+1.0,))) for h in hs]
def curved(P,N,s0,s1,h0,h1,holes,c,kind=.2,ds=.2):
    ss=sorted({*np.round(np.linspace(s0,s1,round((s1-s0)/ds)+1),4),*[v for q in holes for v in q[:2]]});hh=sorted({h0,h1,*[v for q in holes for v in q[2:]]})
    for a,b in zip(ss,ss[1:]):
        if b-a<1e-4:continue
        for u,v in zip(hh,hh[1:]):
            if any(q[0]<=a+1e-5 and b<=q[1]+1e-5 and q[2]<=u+1e-5 and v<=q[3]+1e-5 for q in holes):continue
            W.tri([P(a,u),P(b,u),P(b,v),P(a,u),P(b,v),P(a,v)],np.array([N(a),N(b),N(b),N(a),N(b),N(a)]),c,np.zeros((6,2)),kind)
TT=4.6;curved(PT,TN,-ang(PI),ang(PI),PG,TT,[(s_-w/2,s_+w/2,h,h+t) for s_,w,t,h in AW],PLA)
for s_,w,t,h in AW:arched(PT,Lc,TN,s_,w,t,h,PLA,False,.26,.20)
def ring(h,t,o,c=TR):n=36;[W.beam(PT(Lc*i/n-Lc/2,h,o/2),PT(Lc*(i+1)/n-Lc/2,h,o/2),o+.02,t,vary(c,.025),.2,.01) for i in range(n)]
ring(PG+.42,.84,.09,TR*.95);ring(PM-.35,.20,.09);ring(.55,.18,.09);ring(TT-.12,.24,.14);ring(TT-.34,.09,.07)
for a in(0.,PI/2,PI,-PI/2):n=np.array([math.sin(a),0,math.cos(a)]);clockface(np.array([TC[0],2.35,TC[1]])+n*(TRd+.10),n,.98,.15);W.beam(np.array([TC[0],2.35,TC[1]])+n*(TRd-.25),np.array([TC[0],2.35,TC[1]])+n*(TRd+.09),1.62,1.62,TR,.2,.25)
RT=3.2+.5;CT=np.array([TC[0],TT+3.0,TC[1]]);n=44;m=mesh('tower_tiles')
for i in range(n):
    a0,a1=i*2*PI/n,(i+1)*2*PI/n;e=lambda a,t:CT+(np.array([TC[0]+RT*math.sin(a),TT+.05,TC[1]+RT*math.cos(a)])-CT)*(1-t);nn=unit(np.cross(e(a1,0)-e(a0,0),CT-e(a0,0)));nn=nn if nn[1]>0 else -nn;nr=17;m.tri([e(a0,0),e(a1,0),CT],nn,TILE*.62,np.zeros((3,2)),0.)
    for j in range(nr):
        t0,t1=j/nr,min(1,(j+1.22)/nr);wd=np.linalg.norm(e(a1,t0)-e(a0,t0));nk=2 if wd>.36 else 1
        if wd<.09 and i%2:continue
        for k in range(nk):
            o=(.5/nk if j%2 else 0);f=lambda t,q:e(a0,t)+(e(a1,t)-e(a0,t))*q;A_,B_,C_,D_=f(t0,k/nk+.03),f(t0,(k+1)/nk-.03),f(t1,(k+1)/nk-.02),f(t1,k/nk+.02);kk=vary(TILE,.055)
            m.quad([A_+nn*.075,B_+nn*.075,C_+nn*.03,D_+nn*.03],kk,.35,nn);m.quad([A_+nn*.075,B_+nn*.075,B_+nn*.03,A_+nn*.03],kk*.8,.35,unit(e(a0,0)-CT))
    W.tri([e(a0,0),e(a1,0),(TC[0],TT-.0,TC[1])],(0,-1,0),WHITE*.93,np.zeros((3,2)),0.);W.tube([e(a0,0)-UP*.02,e(a1,0)-UP*.02],.07,IR,0.,8,False)
m.lathe([(0,0),(.22,0),(.16,.10),(.08,.16),(.05,.30),(0,.31)],CT-UP*.10,TILE*.95,.35,16);T_.tube([CT+UP*.1,CT+UP*1.7],.025,IR2,0.,8);T_.lathe([(0,0),(.09,.05),(.10,.10),(.07,.17),(0,.2)],CT+UP*.42,YELLOW*.95,0.,14)
v=CT+UP*1.35                                        # 风向标：一条鱼
fishp=[(-.55,.0),(-.42,.02),(-.30,.13),(-.05,.17),(.2,.13),(.36,.03),(.56,.16),(.50,0.),(.56,-.16),(.36,-.03),(.2,-.11),(-.05,-.14),(-.30,-.10)]
for s_ in(-1,1):
    for a,b in zip(fishp,fishp[1:]+fishp[:1]):T_.tri([v+[0,0,s_*.012],v+[a[0],a[1],s_*.012],v+[b[0],b[1],s_*.012]],(0,0,s_),IR2,np.zeros((3,2)),0.)
for a,b,o in(((23.5,14.2),(25.,14.2),(0,1)),((23.5,12.3),(25.,12.3),(0,-1))):P,_=panel(W,a,b,o,PG,-.35,PLB,.2);bandh(P,1.4,PG+.36,.72,.09,TR*.95)
W.box((1.7,.16,2.2),(24.2,-.30,13.25),TR,.2,.02)
# 正门的玻璃雨棚和站名
m,g=mesh('porch'),mesh('porch_clear','clear');AX=6.3;Z0,Z1=HZ1+.02,HZ1+3.5;hy=lambda z:PG+4.05-(z-Z0)*.10
for x in(-6.,-2.1,2.1,6.):
    column(m,(x,PG,Z1-.35),hy(Z1-.35)-.14,.095,lkit.STONE);curl(m,x,Z1-.35,hy(Z1-.35)-.14,-1,1.1,.8)
    for e in(-1,1):
        if abs(x+e)<6.2:curlx(m,x,Z1-.35,hy(Z1-.35)-.14,e,1.2,.75)
    mesh('porchr').beam((x,hy(Z0)-.08,Z0),(x,hy(Z1)-.08,Z1),.08,.14,IR,0.,.008);curl(m,x,Z0,hy(Z0)-.14,1,.8,.7)
for z in(Z1-.35,Z0+.05,Z1):mesh('porchr').beam((-AX,hy(z)-.06,z),(AX,hy(z)-.06,z),.08,.17 if z!=Z1 else .22,IR,0.,.008)
mr=mesh('porchr')
for x in np.linspace(-AX,AX,13):mr.beam((x,hy(Z0)+.01,Z0),(x,hy(Z1)+.01,Z1),.04,.06,IR,0.,.004)
g.quad([(-AX,hy(Z0)+.03,Z0),(AX,hy(Z0)+.03,Z0),(AX,hy(Z1)+.03,Z1),(-AX,hy(Z1)+.03,Z1)],LGLASS,0.,UP)
for i in range(110):x=-AX+2*AX*(i+.5)/110;fringe(mesh('porchr'),(x,hy(Z1)-.12,Z1+.05),(1,0,0),(0,0,1),.105,.27 if i%2 else .20)
SB=[0.,hy(Z1)+.62,Z1-.02];m=mesh('porchr');m.box((5.6,.92,.09),SB,WHITE,0.,.02)
for s_ in(-1,1):m.beam((-2.85,SB[1]+s_*.47,SB[2]),(2.85,SB[1]+s_*.47,SB[2]),.12,.09,IR,0.,.012);m.beam((s_*2.82,SB[1]-.5,SB[2]),(s_*2.82,SB[1]+.5,SB[2]),.12,.09,IR,0.,.012,up=(0,0,1));m.tube([(s_*2.1,SB[1]+.3,SB[2]-.05),(s_*2.1,hy(Z1-1.4)+.02,Z1-1.4)],.022,IR,0.,8)
for x in(-4.2,0.,4.2):pend(m,(x,PG+3.32,HZ1+1.9),.48,1.25)
_y0,_y1=PG-.055,PG+.006;W.box((2*AX+.4,.10,3.9),(0,_y1-.05,HZ1+1.9),lkit.STONE*1.0,.2,.004);_e=AX+.2;_z=HZ1+3.85          # 正门前的石板跟屋里一样平，三边各有一条很缓的斜边接到广场
for q_,n_ in(([(-_e,_y1,_z),(_e,_y1,_z),(_e+.62,_y0,_z+.62),(-_e-.62,_y0,_z+.62)],(0,1,.1)),([(_e,_y1,HZ1),(_e,_y1,_z),(_e+.62,_y0,_z+.62),(_e+.62,_y0,HZ1)],(.1,1,0)),([(-_e,_y1,HZ1),(-_e,_y1,_z),(-_e-.62,_y0,_z+.62),(-_e-.62,_y0,HZ1)],(-.1,1,0))):W.quad([(x,y+.004,z) for x,y,z in q_],lkit.STONE*.97,.2,unit(np.array(n_,float)))
for x0_,x1_,za_ in((18.1,19.9,20.75),(33.5,35.7,11.46)):W.quad([(x0_,PG+.004,za_),(x1_,PG+.004,za_),(x1_,_y0+.004,za_+.60),(x0_,_y0+.004,za_+.60)],lkit.STONE*.97,.2,UP)
for x in(-7.2,7.2):planter(T_,x,PG,HZ1+.75,1.5)
for x in(-10.1,-13.2,10.2):bench(T_,(x,HZ1+.95),PG,face=1)
for x in(-15.9,13.4):planter(T_,x,PG,HZ1+.7,1.3)
for x in(-16.2,-6.,0.,6.,15.9):planter(T_,x,0.,8.35,1.15)
for x,z in((61.6,7.7),(61.6,-18.3),(64.8,-6.2),(27.,7.9),(45.,7.9),(-24.,7.9),(-40.,7.9),):planter(T_,x,0.,z,1.3)
# 墙上的船形灯
# ---- 电梯、室外楼梯
lift('l1',LX,10.35,PG,0.,2.7,1.05,(0,1),(0,-1));T_.box((1.9,.10,.45),(LX,-.05,9.05),SG,.2,.01)
m=mesh('stair');nst=46;rs=7.5/nst;run=.31;ZA,ZB=9.25,11.75;x=TX0;y=0.;prof=[(TX1,0.),(x,0.)];fl=[15,15,16]
paving(m,TX0,TX1,8.75,ZB,yp,.62,SG)
for f,k in enumerate(fl):
    for i in range(k):
        y-=rs
        if f<2 or i<k-1:m.box((run+.03,.09,ZB-ZA),(x-run/2,y-.045,(ZA+ZB)/2),vary(SG*1.02,.03),.2,.012);m.box((.05,.006,ZB-ZA-.1),(x-run+.05,y+.002,(ZA+ZB)/2),YELLOW*.97,0.,0.)
        m.box((.03,rs+.02,ZB-ZA),(x-.01,y+rs/2-.02,(ZA+ZB)/2),SG2,.2,0.);x-=run
    prof.append((x,y))
    if f<2:m.box((1.42,.12,ZB-ZA),(x-.70,y-.06,(ZA+ZB)/2),SG,.2,.012);x-=1.4;prof.append((x,y))
FT_=x;print('stair foot',x,y)
def slope(xx):P_=sorted(prof);return float(np.interp(xx,[p[0] for p in P_],[p[1] for p in P_]))
h=-.42                                    # 楼梯外面的石墙，一层层平的
while h>PG-1.2:
    x0=FT_
    while x0<TX1 and slope(x0)<h+.42-.05:x0+=.1
    q=x0
    while q<TX1-.02:
        w_=min(rng.uniform(.6,1.1),TX1-q);w_=TX1-q if TX1-q-w_<.25 else w_;m.box((w_-.015,.405,.34),(q+w_/2,h+.21,ZB+.16),vary(lkit.STONE2,.05),.2,.014);q+=w_
    h-=.42
masonry(m,(TX1,8.9),(TX1,ZB+.3),lambda x,z:-.2,lambda x,z:PG-1.,(1,0),.42,lkit.STONE2)
Pp=sorted(prof)
for (a,p_),(b,q_) in zip(Pp,Pp[1:]):m.beam((a-.02,p_-.02,ZB+.16),(b+.02,q_-.02,ZB+.16),.44,.20,vary(lkit.STONE,.03),.2,.02);irail(R_,[(a,p_+.06,ZB+.16),(b,q_+.06,ZB+.16)],1.05,first=a==Pp[0][0],last=True)
irail(R_,[(TX1-.1,.05,ZB+.16),(TX1-.1,.05,rz)],first=False)
for (a,p_),(b,q_) in zip(Pp,Pp[1:]):m.tube([(a,p_+.92,ZA+.12),(b,q_+.92,ZA+.12)],.026,IR,0.,8,False)
# 山坡那边的矮石墙
m=mesh('ewall');EWZ=-20.6;masonry(m,(-75,EWZ),(74,EWZ),lambda x,z:.35,lambda x,z:-2.4,(0,1),.36,SG2)
for x in np.arange(-75,74,1.05):m.box((1.03,.16,.46),(x+.52,.40,EWZ-.12),vary(SG,.05),.2,.03)
# ---- 广场边的两间小屋：租单车和太阳伞、洗手间；墙角的三角梅
def placed(fn,cx,cz,rot,PG=PG):
    n0={k:len(q.v) for k,q in M.items()};fn();c,s_=math.cos(rot),math.sin(rot);R=np.array([[c,0,s_],[0,1,0],[-s_,0,c]])
    for k,q in M.items():
        for i in range(n0.get(k,0),len(q.v)):q.v[i]=np.asarray(q.v[i])@R.T+[cx,PG,cz];q.n[i]=np.asarray(q.n[i])@R.T
def hut(kind,w=3.1,d=2.4,ev=2.95):
    def f():
        c=PLA if kind=='wc' else PLB;fr=[(4.2,5.4,.0,2.25),(.7,3.5,.95,2.35)] if kind=='bike' else [(1.1,2.1,.0,2.2),(4.1,5.1,.0,2.2)]
        P,dd=panel(W,(-w,d),(w,d),(0,1),0.,ev,c,.2,fr)
        for q in fr:
            if q[2]>0:shopwin(P,dd,(0,1),q,3);continue
            a,b,_,h=q;W.quad([P(a,0,-.12),P(b,0,-.12),P(b,h,-.12),P(a,h,-.12)],IR*.93,0.,(0,0,1))
            for u in np.linspace(a,b,6)[1:-1]:W.beam(P(u,.05,-.11),P(u,h-.05,-.11),.02,.02,IR2*.9,0.,.002,up=(0,0,1))
            for u in(a-.08,b+.08):W.beam(P(u,0,.0),P(u,h+.08,.0),.16,.10,TR,.2,.008,up=(0,0,1))
            W.beam(P(a-.2,h+.10,.0),P(b+.2,h+.10,.0),.20,.12,TR,.2,.01);W.tube([P(b-.14,.95,-.04),P(b-.14,1.15,-.04)],.016,YELLOW*.85,0.,8)
        for a,b,o,L in(((-w,-d),(w,-d),(0,-1),2*w),((-w,-d),(-w,d),(-1,0),2*d),((w,-d),(w,d),(1,0),2*d)):
            hs_=[] if o==(0,-1) else [(d-.45,d+.45,1.55,2.3)] if kind=='wc' else [(d-.8,d+.8,.95,2.35)];Q,dd=panel(W,a,b,o,0.,ev,c,.2,hs_);[shopwin(Q,dd,o,q) for q in hs_];bandh(Q,L,.22,.44,.08,TR*.95)
        [bandh(lambda a,h,q,_a=a0:P(_a+a,h,q),a1-a0,.22,.44,.08,TR*.95) for a0,a1 in(((0,4.0),(5.6,6.2)) if kind=='bike' else ((0,.9),(2.3,3.9),(5.3,6.2)))]
        for x_ in(-w,w):
            for z_ in(-d,d):quoin(x_,z_,np.sign(x_),np.sign(z_),.44,ev-.1)
        hip(kind,-w,w,-d,d,ev,.50,.45)
        if kind=='bike':
            awning(-2.75,.75,d+.02,2.95,1.25,.45)
            for i in range(4):bike(-2.3+i*.72,d+2.0,(IR,WHITE,col('#c9604a'),IR2)[i])
            for x_,k in((1.75,IR),(1.95,col('#e3b45c')),(2.15,col('#c9604a'))):T_.lathe([(0,0),(.05,.02),(.075,.4),(.06,1.2),(.02,1.3),(.015,1.75),(0,1.76)],(x_-.0,0.02,d+.22),k,0.,10)          # 收起来的太阳伞靠墙放
    return f
def bike(x,z,c):          # 单车头朝墙停一排
    m=T_;ci=lambda zc,r,t:[m.tube([(x,r+.0+r*math.sin(a),zc+r*math.cos(a)),(x,r+r*math.sin(b),zc+r*math.cos(b))],t,k_,0.,6,False) for a,b in zip(np.linspace(0,2*PI,25),np.linspace(0,2*PI,25)[1:])]
    for zc in(z-.52,z+.52):
        k_=col('#4a4c4e');r=.33;A=np.linspace(0,2*PI,25)
        for a,b in zip(A,A[1:]):m.tube([(x,r+r*math.sin(a),zc+r*math.cos(a)),(x,r+r*math.sin(b),zc+r*math.cos(b))],.018,k_,0.,6,False)
        for a in np.arange(12)*PI/6:m.tube([(x,r,zc),(x,r+.31*math.sin(a),zc+.31*math.cos(a))],.003,col('#c9ccd0'),0.,3,False)
    F,Rr,BB,ST_,HD=(x,.33,z-.52),(x,.33,z+.52),(x,.30,z+.08),(x,.74,z+.24),(x,.80,z-.32)
    for a,b in((BB,ST_),(BB,HD),(ST_,HD),(BB,Rr),(ST_,Rr),(HD,F),(ST_,(x,.88,z+.28)),(HD,(x,1.0,z-.27))):m.tube([a,b],.016,c,0.,8,False)
    m.box((.14,.06,.25),(x,.91,z+.30),col('#8a5f42'),0.,.025);m.tube([(x-.28,1.0,z-.16),(x-.22,1.03,z-.27),(x+.22,1.03,z-.27),(x+.28,1.0,z-.16)],.013,col('#8b8f92'),0.,6);m.box((.32,.22,.24),(x,.94,z-.52),POST*1.1,1.,.02)
placed(hut('bike'),-31.,27.,PI/2,PG-.27);placed(hut('wc'),38.6,30.6,-PI/2,PG-.42)
HUT=dict(bike=[-31+2.4+.13,PG-.27+2.62,27-1.9+.0],wc=[38.6-2.4-.13,PG-.42+2.64,30.6])
T_.box((.05,.40,1.7),(-31+2.4+.10,PG-.27+2.64,27-1.72),WHITE,0.,.01);T_.box((.05,.36,1.7),(38.6-2.4-.10,PG-.42+2.66,30.6),WHITE,0.,.01)
PK=[col(c) for c in('#cf4f7f','#d9688f','#bf4274','#e07fa0')];f_=mesh('plants','leaf')
def _boug0(x,z,h0,h1,wd,n,out,m,f_):          # 旧画法：只用来把随机数走到一样的地方，后面的东西才不会跟着变
    m.tube([(x,PG,z),(x+.12,PG+1.2,z),(x-.05,PG+2.4,z),(x+.2,h0+.5,z)],[.045,.04,.034,.02],POST*.8,1.,8)
    for i in range(n):
        t=rng.random();h=h0+(h1-h0)*t;r_=wd*math.sin(PI*min(1,.18+t*.80))**.7;p=(x+rng.uniform(-r_,r_),h,z+out*rng.uniform(.0,.16));leafblob(f_,p,(.30,.24,.14),44,.055);leafblob(f_,(p[0],p[1]+.02,p[2]+out*.05),(.31,.25,.15),110 if rng.random()<.85 else 20,.055,PK)
def boug(z):          # 三角梅：贴着墙长成连着的一大片，轮廓照设计图；左边让开百叶，右边让开落水管
    st=rng.bit_generator.state;m=T_
    Y=[-6.1,-5.7,-5.2,-4.9,-4.4,-4.0,-3.7,-3.35,-3.05,-2.7,-2.35,-1.9,-1.3,-.8,-.5];Lf=[13.1,13.0,12.99,12.88,12.44,12.46,12.66,12.94,12.50,12.58,12.97,12.97,12.97,13.04,13.15];Rt=[13.85,14.10,14.20,14.25,14.26,14.26,14.20,13.95,14.24,14.24,14.05,14.16,14.14,14.02,13.85]
    for P_,r0 in(([(13.45,PG),(13.57,PG+1.2),(13.40,PG+2.4),(13.52,-4.2),(13.38,-3.4),(13.46,-2.5),(13.50,-1.2)],.048),([(13.57,PG+1.1),(13.30,-5.6),(13.05,-5.0),(12.72,-4.4)],.022),([(13.40,-5.0),(13.72,-4.5),(13.75,-3.9)],.020),([(13.38,-3.4),(13.1,-3.1),(12.78,-2.95)],.016)):m.tube([(a,b,z+max(0,min(.12,(-5.9-b)*.2))) for a,b in P_],[r0*(1-.6*i/(len(P_)-1)) for i in range(len(P_))],POST*.8,1.,8)
    C=[]
    for _ in range(6000):          # 一团挨着一团，疏密一样，不留洞
        y=rng.uniform(Y[0]+.1,Y[-1]-.12);r=rng.uniform(.19,.33);a,b=np.interp(y,Y,Lf)+r*.92,np.interp(y,Y,Rt)-r*.98
        if b-a<-.10:continue
        if a>b:a=b=(a+b)/2
        x=rng.uniform(a,b)
        if all((x-p[0])**2+(y-p[1])**2>(.60*(r+p[2]))**2 for p in C):C.append((x,y,r))
    DK=[col(c) for c in('#5d7f47','#678a4d','#547645')];LG=[col(c) for c in('#7aa257','#8db562','#a3c56f','#6f9852')];PK_=[col(c) for c in('#d8407c','#e0558c','#c5356e','#ee86ac','#b52d63')]
    for i,(x,y,r) in enumerate(C):          # 一团一团鼓出来，上面亮下面暗；每团里花再聚成几簇
        q=(r/.26)**2;d=rng.uniform(.10,.19);leafblob(f_,(x,y,z+.05),(r*1.12,r*1.10,.11),round(20*q),.10,DK,leaf=True);leafblob(f_,(x,y,z+d),(r*.98,r*.95,.20),round(52*q),.080,LG,leaf=True)
        for _ in range(rng.integers(5,9)):
            t,u=rng.uniform(0,6.283),rng.uniform(.15,.95);leafblob(f_,(x-.05+r*u*math.cos(t),y+r*u*math.sin(t)+.03,z+d+.17*math.sqrt(1-u*u)),(.15,.14,.085),round(16*q**.5),.060,PK_)
    print('三角梅',len(C),'团');rng.bit_generator.state=st
_q=type(f_)('q0','leaf');_boug0(13.45,HZ1+.16,PG+1.5,-.6,.85,64,1,type(T_)('q1','trim'),_q);boug(HZ1+.06)
# ---- 广场：树荫下的长椅、圆环边的短柱、停车场的太阳能棚
gz=lambda z:PG-.05-.85*min(1,max(0,(z-22)/16))
for x,z in((-16.7,26.9),(-16.7,33.5),(15.7,30.5),(22.3,30.1)):bench(T_,(x,z),gz(z),face=-1)
for a in np.arange(150,281,9.):
    a=math.radians(a);x,z=27.4+10.5*math.cos(a),44.8+10.5*math.sin(a);T_.lathe([(0,0),(.11,0),(.11,.08),(.075,.14),(.065,.72),(.085,.76),(.085,.82),(.05,.90),(0,.92)],(x,gz(z),z),IR,0.,14)
m=mesh('solar');U=lambda a,b:(43.0+a*.9927+b*.1205,25.4-a*.1205+b*.9927);CY=-8.75;SOL=col('#4a6484');uu=np.array([.9927,0,-.1205]);vv=np.array([.1205,0,.9927]);qh=lambda b:CY+3.25-(b-3.)*.10
P3=lambda a,b,h=0:np.array([U(a,b)[0],qh(b)+h,U(a,b)[1]])
for a in(.0,6.,12.,18.):
    x,z=U(a,1.2);m.tube([(x,CY-.6,z),(x,qh(1.2)-.1,z)],.085,IR,0.,14);m.beam(P3(a,-.3,-.12),P3(a,5.9,-.12),.10,.18,IR,0.,.01);m.tube([(x,CY+1.9,z),tuple(P3(a,3.6,-.2))],.045,IR,0.,10)
for b in(.4,2.9,5.4):m.beam(P3(-.4,b,-.01),P3(18.4,b,-.01),.08,.10,IR,0.,.008)
nu=unit(np.cross(vv+np.array([0,-.10,0]),uu))
for i in range(18):
    for j in range(3):
        a,b=-.2+i*1.03,-.35+j*2.12;q=[P3(a+.02,b+.02,.08),P3(a+1.01,b+.02,.08),P3(a+1.01,b+2.10,.08),P3(a+.02,b+2.10,.08)];m.quad(q,vary(SOL,.05),0.,nu);m.quad([v-UP*.05 for v in q],WHITE*.8,0.,-nu)
        m.beam(P3(a+1.02,b,.075),P3(a+1.02,b+2.12,.075),.035,.05,WHITE*.92,0.,.004)
for b in(-.35,6.01):m.beam(P3(-.25,b,.05),P3(18.4,b,.05),.07,.12,IR,0.,.008)
bad=[k for k,q in M.items() if q.v and any(not np.isfinite(np.asarray(v)).all() for v in q.v)];print('nan',bad)
exec(open('/tmp/t/seain.py').read())
save('/tmp/t/sea_st',dict(sign3=SIGN3,signs=SIGNS,clocks=CLOCKS,board=SB,shop=SHOP,hut=HUT,foot=FT_),lambda v:v)

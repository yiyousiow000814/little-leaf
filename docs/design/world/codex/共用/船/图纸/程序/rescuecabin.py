# 救援船的船舱和船尾整个重新设计（2027-01-02）：python3 rescuecabin.py 原来的模型夹 出来的夹
# 舱：下面橙色舱身，中间一圈深色窗带往里收，前窗往前倾（不反光、雨水不积），舱顶盖出来挡雨；前面矮一截是放担架和急救箱的前舱
# 看得进去：驾驶台、三个屏幕、舵轮、两张避震椅、两条给被救的人坐的长椅
# 舱顶：雷达、两盏蓝色警灯、两盏探照灯、天线、救生筏筒；船尾：三人座、机舱盖、拖桩、担架靠右边栏杆，左边走道留空
import sys,json,numpy as np
from fixbow3 import *
import fixbow3 as f3
O=lin('#e2701c');DK=lin('#232b36');WH=lin('#eceae3');IN=lin('#c9c9c2');SEAT=lin('#2a2e36');ST=lin('#b9c0c4');GY=lin('#5b636c');RE=lin('#c8372d');YE=lin('#f0b429');RO=lin('#d9cfa8');SC=lin('#3fa7b8');BL=lin('#2f7fe0');GLS=lin('#7d9aa8')   # 玻璃淡淡一点蓝灰：纯白会雾，看不进去
A_=np.array
def pt(Q,u,v):Q=A_(Q,float);return (1-u)*(1-v)*Q[0]+u*(1-v)*Q[1]+u*v*Q[2]+(1-u)*v*Q[3]
def nrm(Q):Q=A_(Q,float);return unit(np.cross(Q[1]-Q[0],Q[3]-Q[0]))
class Hole:   # 一块四边的板（从外面看：左下、右下、右上、左上）上开一个圆角的洞
  def __init__(s,Q,mg,r,m):
    Q=s.Q=A_(Q,float);s.n=nrm(Q);s.W=(np.linalg.norm(Q[1]-Q[0])+np.linalg.norm(Q[2]-Q[3]))/2;s.H=(np.linalg.norm(Q[3]-Q[0])+np.linalg.norm(Q[2]-Q[1]))/2;s.mg,s.r,s.m=mg,r,m
  def ring(s,off=0,grow=0):   # mg=(左,下,右,上) 边距
    l,b,r_,t=[x-grow for x in s.mg];r=max(s.r+grow,.004);u0,u1,v0,v1=l/s.W,1-r_/s.W,b/s.H,1-t/s.H;ru,rv=r/s.W,r/s.H;o=[]
    for k,(cu,cv) in enumerate(((u0+ru,v0+rv),(u1-ru,v0+rv),(u1-ru,v1-rv),(u0+ru,v1-rv))):
      for a in (np.linspace(180,270,s.m) if s.m>1 else [225])+90*k if s.m>1 else [0]:
        if s.m>1:w=np.radians(a);o.append(pt(s.Q,cu+ru*np.cos(w),cv+rv*np.sin(w)))
        else:o.append(pt(s.Q,(u0,u1,u1,u0)[k],(v0,v0,v1,v1)[k]))
    return A_(o)+s.n*off
  def face(s,off=0,Q=None):   # 洞外面的那块板
    R=s.ring(off);q=A_(s.Q if Q is None else Q,float)+s.n*off;V=np.r_[q,R];F=[];m=s.m
    for k in range(4):
      for j in range(m-1):F.append([k,4+k*m+j+1,4+k*m+j])
      a=4+k*m+m-1;b=4+((k+1)%4)*m;F+=[[k,(k+1)%4,b],[k,b,a]]
    return V,A_(F)
def strip(R1,R2):   # 两圈之间
  n=len(R1);V=np.r_[R1,R2];F=[]
  for a in range(n):b=(a+1)%n;F+=[[a,b,n+b],[a,n+b,n+a]]
  return V,A_(F)
def fan(R):return A_(R),A_([[0,k,k+1] for k in range(1,len(R)-1)])
def box(c,sz,R=np.eye(3)):   # 普通方块，12 面
  c=A_(c,float);h=A_(sz,float)/2;V=A_([c+R[0]*x*h[0]+R[1]*y*h[1]+R[2]*z*h[2] for x in(-1,1) for y,z in((-1,-1),(1,-1),(1,1),(-1,1))]);F=[[0,1,5],[0,5,4],[1,2,6],[1,6,5],[2,3,7],[2,7,6],[3,0,4],[3,4,7],[0,2,1],[0,3,2],[4,5,6],[4,6,7]];F=A_(F);X=V[F]-c;v=(X[:,0]*np.cross(X[:,1],X[:,2])).sum();return V,F if v>0 else F[:,::-1]
def rot(ax,d):   # 绕 x/y/z 转 d 度，给 box 用的三条边
  a=np.radians(d);c,s=np.cos(a),np.sin(a);M=dict(x=[[1,0,0],[0,c,-s],[0,s,c]],y=[[c,0,s],[0,1,0],[-s,0,c]],z=[[c,-s,0],[s,c,0],[0,0,1]])[ax];return A_(M).T
def cyl(a,b,r0,r1=None,k=10,cap=True):
  a,b=A_(a,float),A_(b,float);d=unit(b-a);u=unit(np.cross(d,[0,1,0] if abs(d[1])<.9 else [1,0,0]));v=np.cross(d,u);t=np.arange(k)*2*np.pi/k;r1=r0 if r1 is None else r1
  return loft([[p+(u*np.cos(w)+v*np.sin(w))*r for w in t] for p,r in((a,r0),(b,r1))],cap)
def turn(c,d,prof,k=12):   # 转出来的：prof=[(沿轴,半径)]
  c=A_(c,float);d=unit(A_(d,float));u=unit(np.cross(d,[0,1,0] if abs(d[1])<.9 else [1,0,0]));v=np.cross(d,u);t=np.arange(k)*2*np.pi/k;return loft([[c+d*h+(u*np.cos(w)+v*np.sin(w))*max(r,.002) for w in t] for h,r in prof])
# ── 字：笔画，格子 0–10
JIU=[((.1,7.9),(4.9,7.9)),((2.5,10),(2.5,.3)),((2.6,.3),(1.6,1.0)),((3.5,9.8),(4.5,8.8)),((.5,6.6),(1.7,5.1)),((.1,1.9),(2.3,4.0)),((4.5,6.7),(2.9,5.0)),((2.8,4.7),(4.8,2.3)),((6.5,10),(5.3,6.4)),((6.0,8.0),(9.9,8.0)),((9.0,8.0),(7.7,3.7)),((7.9,4.2),(5.0,.2)),((6.1,6.2),(7.5,3.4)),((7.3,3.8),(9.9,.3))]
YUAN=[((.1,7.9),(3.4,7.9)),((1.9,10),(1.9,.3)),((2.0,.3),(.9,1.0)),((.1,3.6),(3.5,5.1)),((9.3,10),(4.2,9.3)),((4.7,8.8),(5.3,7.6)),((6.7,8.8),(7.0,7.6)),((9.3,8.9),(8.5,7.6)),((4.3,6.9),(9.7,6.9)),((3.9,5.3),(9.9,5.3)),((6.3,6.8),(5.6,3.4)),((5.7,3.9),(3.8,.2)),((5.8,3.7),(9.1,3.7)),((8.9,3.8),(7.6,1.7)),((7.9,2.0),(5.1,.1)),((5.9,3.1),(7.5,1.4)),((7.2,1.7),(9.9,.1))]
N0=[((.6,2.4),(.6,7.6)),((.5,7.3),(2.3,9.5)),((2.0,9.4),(5.0,9.4)),((4.7,9.5),(6.5,7.3)),((6.4,7.6),(6.4,2.4)),((6.5,2.7),(4.7,.5)),((5.0,.6),(2.0,.6)),((2.3,.5),(.5,2.7))];N7=[((.6,9.4),(6.4,9.4)),((6,9.4),(2.6,.1))]
def text(G,o,ux,uy,h,w=.9,off=.004):   # G=[(笔画,横移)]；o 左下角，ux 往右，uy 往上
  ux,uy=A_(ux,float),A_(uy,float);n=np.cross(ux,uy);V=[];F=[];k=h/10
  for g,x0 in G:
    for a,b in g:
      a,b=A_(a,float),A_(b,float);d=unit(b-a);p=A_([-d[1],d[0]])*w/2
      for q in(a-p,b-p,b+p,a+p):V.append(A_(o)+ux*(q[0]+x0)*k+uy*q[1]*k+n*off)
      c=len(V)-4;F+=[[c,c+1,c+2],[c,c+2,c+3]]
  return A_(V),A_(F)
# ── 舱的四圈：船板 / 腰线 / 窗上边。从船尾右角绕到船头右角
LO,BE,TO=.93,1.72,2.62
A0=[(-1.70,1.02),(-1.60,1.12),(1.30,1.12),(1.80,.62)];B0=A0;C0=[(-1.70,.94),(-1.60,1.03),(1.50,1.03),(2.02,.55)]
V3=lambda L,y,k:A_([L[k][0],y,L[k][1]])
def old(a,c):return boxin(a,c,(-4.80,.90,-1.37),(2.35,5.1,1.37)) and not(a[0]<-4.7 and c[0]>4)
def cabin(b):
  g=b.g;near,mid,far=b.near,b.lod=='中',b.lod=='远';pa,me,gl,cl,li,ru=[b.q(x) for x in('paint','metal','glass','cloth','light','rubber')]
  # 旧的舱、窗、座位、拱架、救生圈、机舱盖、舱边的绳拿掉；栏杆留着
  for q in(pa,gl,cl,li):
    if q is not None:drop(g,q,lambda a,c:old(a,c) or boxin(a,c,(-2.3,1.55,-1.3),(1.6,2.1,-1.0)) )
  def E(q,nm,VF,col,mir=False,sm=0):
    V,F=VF;V=A_(V,float);F=A_(F);b.add(q,nm,V,F,None,col,sm)
    if mir:b.add(q,nm,V*[1,1,-1],F[:,::-1],None,col,sm)
  m=4 if near else 2 if mid else 1;T=.05
  # 舱身下半：一块一块的板，转角有棱
  for k in range(3):E(pa,'舱身',(A_([V3(A0,LO,k),V3(A0,LO,k+1),V3(B0,BE,k+1),V3(B0,BE,k)]),[[0,1,2],[0,2,3]]),O,True)
  p=V3(A0,LO,3);q=V3(B0,BE,3);M1=A_([1,1,-1]);E(pa,'舱身',(A_([p,p*M1,q*M1,q]),[[0,1,2],[0,2,3]]),O)
  if not far:   # 里面那层
    I0=[(-1.65,1.07),(1.28,1.07),(1.75,.60)]
    for k in range(2):E(pa,'舱里的墙',(A_([V3(I0,LO,k),V3(I0,LO,k+1),V3(I0,BE+.04,k+1),V3(I0,BE+.04,k)]),[[0,2,1],[0,3,2]]),IN,True)
  # 腰线：一圈凸出来的护条，窗带站在它里面
  if not far:
    L=[V3(B0,BE,k) for k in range(4)];L=L+[x*M1 for x in L[::-1]];R=[]
    for i,c in enumerate(L):
      d=unit((L[min(i+1,7)]-L[i])*[1,0,1]) if i<7 else unit((L[7]-L[6])*[1,0,1]);d0=unit((L[i]-L[max(i-1,0)])*[1,0,1]) if i else d;n=unit(np.cross(unit(d+d0),[0,1,0]));n=n if n@(c-A_([0,BE,0]))>0 else -n
      R.append([c+n*a+A_([0,y,0]) for a,y in((-.03,-.03),(.030,-.03),(.030,.02),(-.03,.045))])
    E(pa,'腰线护条',loft(R),WH)
  # 窗带：边上两块、斜角一块、正面一块，往里收、往前倾
  xd=-.36;t=lambda L,x:(x-L[1][0])/(L[2][0]-L[1][0]);B1=V3(B0,BE,1);B2=V3(B0,BE,2);C1=V3(C0,TO,1);C2=V3(C0,TO,2);bm=B1+(B2-B1)*.44;cm=C1+(C2-C1)*.43
  PN=[('侧窗',[B1,bm,cm,C1],True),('侧窗',[bm,B2,C2,cm],True),('斜角窗',[B2,V3(B0,BE,3),V3(C0,TO,3),C2],True),('前窗',[V3(B0,BE,3),V3(B0,BE,3)*M1,V3(C0,TO,3)*M1,V3(C0,TO,3)],False)]
  E(pa,'窗带',(A_([V3(B0,BE,0),B1,C1,V3(C0,TO,0)]),[[0,1,2],[0,2,3]]),DK,True)
  H=[]
  for nm,Q,mir in PN:
    h=Hole(Q,(.085,.10,.085,.075) if nm=='侧窗' else (.055,.10,.055,.075),.075,m);H.append((nm,h,mir))
    if far:   # 远处：窗带一块，玻璃是一块浅色的
      E(pa,'窗带',(h.Q,[[0,1,2],[0,2,3]]),DK,mir);E(pa,'窗玻璃',fan(h.ring(.012)),lin('#74868f'),mir);continue
    E(pa,'窗带',h.face(),DK,mir);E(pa,'窗洞边',strip(h.ring(0),h.ring(-T)),DK,mir);V,F=h.face(-T);E(pa,'舱里的墙',(V,F[:,::-1]),IN,mir)
    if near:E(ru,'窗边胶条',strip(h.ring(.006,.020),h.ring(.006,-.012)),GY,mir);E(ru,'窗边胶条',strip(h.ring(.0,.026),h.ring(.006,.020)),GY,mir)
    E(gl,'窗玻璃',fan(h.ring(-.018)),GLS,mir)
  # 后墙和舱门
  zd=.37;yb,yt=1.03,2.50;x=-1.70
  Z=lambda y:1.02-(0 if y<BE else (y-BE)/(TO-BE)*.08)
  QW=A_([[x,LO,-Z(LO)],[x,LO,Z(LO)],[x,TO,Z(TO)],[x,TO,-Z(TO)]]);o=A_([[x,yb,-zd],[x,yb,zd],[x,yt,zd],[x,yt,-zd]]);V=np.r_[QW,o,A_([[x,BE,-1.02],[x,BE,1.02]])];F=A_([[0,1,5],[0,5,4],[1,9,5],[9,6,5],[9,2,6],[2,3,7],[2,7,6],[3,8,7],[8,4,7],[8,0,4]])
  if far:E(pa,'后墙',(np.r_[QW,A_([[x,BE,-1.02],[x,BE,1.02]])],[[0,1,5],[0,5,4],[4,5,2],[4,2,3]]),O);E(pa,'舱门',(o+A_([-.01,0,0]),[[0,1,2],[0,2,3]]),WH)
  else:
    E(pa,'后墙',(V,F),O);E(pa,'舱里的墙',(V*[1,1,1]+A_([T,0,0]),F[:,::-1]),IN);E(pa,'门洞边',strip(o,o+A_([T,0,0])),WH)
    d=Hole(A_([[x+.012,yb+.01,-zd+.01],[x+.012,yb+.01,zd-.01],[x+.012,yt-.01,zd-.01],[x+.012,yt-.01,-zd+.01]]),(.11,.72,.11,.13),.07,m)
    E(pa,'舱门',d.face(),WH);E(pa,'舱门',strip(d.ring(0),d.ring(-.04)),WH);V,F=d.face(-.04);E(pa,'舱门',(V,F[:,::-1]),WH);E(gl,'舱门玻璃',fan(d.ring(-.02)),GLS)
    if near:
      E(ru,'舱门胶条',strip(d.ring(.006,.018),d.ring(.006,-.010)),GY)
      for y in(1.22,1.78,2.34):E(me,'门铰链',box([x-.008,y,zd-.005],(.03,.11,.05)),ST)
      E(me,'门把手',box([x-.008,1.74,-.285],(.045,.16,.05)),ST);E(me,'门把手',box([x-.055,1.78,-.235],(.022,.028,.15)),ST);E(me,'门把手',cyl([x-.01,1.78,-.285],[x-.06,1.78,-.285],.014,k=6),ST)
      E(pa,'门下踢板',box([x+.005,1.17,0],(.014,.20,.58)),ST)
    for s in(1,-1):
      z=.410*s;C=[[x+.01,1.35,z],[x-.065,1.38,z],[x-.065,2.07,z],[x+.01,2.10,z]];E(me,'门边扶手',tube(C,.016,6 if near else 3),ST)
  E(pa,'门槛',box([x-.06,1.0,0],(.16,.10,.86)),GY) if not far else None
  # 前舱：驾驶舱前面矮一截，里面放急救箱和担架垫，上面一个舱盖
  R=[]
  for X,w,y in((1.70,.90,1.66),(2.10,.74,1.56),(2.27,.64,1.42),(2.33,.60,1.16)):
    e=.07;y0=.95;R.append([[X,y0,-w],[X,y-e,-w],[X,y,-w+e],[X,y,w-e],[X,y-e,w],[X,y0,w]])
  E(pa,'前舱',loft(R),O,False,.0)
  if not far:
    a=-14;r=rot('z',a);E(pa,'前舱盖',box([1.95,1.617,0],(.36,.03,.62),r),WH)
    if near:
      for s in(1,-1):E(me,'舱盖铰链',box([1.79,1.668,.2*s],(.05,.02,.07),r),ST);E(me,'前舱扶手',tube([[1.84,1.60,.64*s],[1.86,1.70,.64*s],[2.10,1.64,.60*s],[2.12,1.53,.60*s]],.013,5),ST)
      E(me,'舱盖把手',tube([[2.08,1.58,-.09],[2.10,1.625,-.08],[2.10,1.625,.08],[2.08,1.58,.09]],.010,5),ST)
  # 舱顶：盖出来一圈，前面当雨檐
  P=[(-1.97,.90),(-1.87,1.02),(1.58,1.10),(2.16,.58)];P=P+[(a,-z) for a,z in P[::-1]];ce=A_([.05,0])
  def ol(y,i):
    o=[]
    for a,z in P:d=unit(A_([a-.05,z]));o.append([a-np.sign(a-.05)*i*(1 if abs(a)>1.7 else .55),y,z-np.sign(z)*i*(1 if abs(z)>.5 else .3)])
    return o
  LV=[(TO-.01,.07),(2.655,0),(2.72,0),(2.80,.13),(2.84,.30)] if not far else [(TO-.01,.05),(2.70,0),(2.84,.24)]
  V,F=loft([ol(y,i) for y,i in LV]);n=len(P);cc=V[F].mean(1);top=cc[:,1]>2.72
  E(pa,'舱顶',(V,F[top]),WH);E(pa,'舱顶边',(V,F[~top&(cc[:,1]>TO)]),O);E(pa,'舱顶里面',(V,F[cc[:,1]<=TO]),IN)
  # 舱顶 直升机从上面认船号
  if not far:E(pa,'舱顶船号',text([(N0,0),(N7,7.8)],[.05,2.842,-.34],[0,0,1],[1,0,0],.48,1.3),DK)
  # 舱身两边：救援 + 船号，下面一条反光带
  ht=.32;G=[(JIU,0),(YUAN,11.2),(N0,25),(N7,32.6)];wd=39.4*ht/10
  if not far:
    for s in(1,-1):
      o=A_([-.95 if s>0 else -.95+wd,1.245,1.12*s]);E(pa,'救援船号',text(G,o,[s,0,0],[0,1,0],ht,1.0 if near else 1.3),WH)
  for s in(1,-1):   # 反光带，前头斜切
    Q=A_([[-1.56,1.11,1.125*s],[1.16,1.11,1.125*s],[1.26,1.20,1.125*s],[-1.56,1.20,1.125*s]]);E(pa,'反光带',(Q,[[0,1,2],[0,2,3]] if s>0 else [[0,2,1],[0,3,2]]),WH)
  # 走道扶手：窗下面一条，人沿着船边走时抓
  if not far:
    for s in(1,-1):
      z=1.185;C=[[-1.45,1.64,z],[1.20,1.64,z]];E(me,'走道扶手',cyl(C[0][:2]+[z*s],C[1][:2]+[z*s],.017,k=6 if near else 3),ST)
      if near:
        for X in(-1.40,-.55,.30,1.15):E(me,'扶手座',box([X,1.64,1.15*s],(.03,.03,.07)),ST)
      C=[[-1.30,2.79,.90*s],[-1.28,2.93,.90*s],[1.02,2.93,.92*s],[1.04,2.79,.92*s]];E(me,'舱顶扶手',tube(C,.016,6 if near else 3),ST)
  roof(b,E,near,mid,far,pa,me,li,ru);aft(b,E,near,mid,far,pa,me,cl,ru)
  if not far:
    inside(b,E,near,mid,pa,me,li,cl);
    if near:   # 雨刷：每块前窗一支
      for nm,h,mir in H:
        if nm=='侧窗':continue
        q=h.Q;u=unit(q[1]-q[0]);v=unit(q[3]-q[0]);b0=pt(q,.5,.05)+h.n*.028;e=b0+unit(v*.9+u*.45)*.50;M=A_([unit(e-b0),np.cross(h.n,unit(e-b0)),h.n]);E(ru,'雨刷臂',box((b0+e)/2,(.50,.014,.014),M),DK,mir);w=unit(v*.98-u*.05);M=A_([w,np.cross(h.n,w),h.n]);E(ru,'雨刷片',box(e-h.n*.016+v*-.03,(.46,.012,.022),M),DK,mir);E(ru,'雨刷座',box(b0-h.n*.01,(.06,.05,.04),A_([u,v,h.n])),DK,mir)
def roof(b,E,near,mid,far,pa,me,li,ru):
  k=10 if near else 6
  # 拱架：两条往后倾的腿，上面一根横梁，放雷达、警灯、天线
  for s in(1,-1):
    R=[]
    for p,w,d in(((-1.30,2.74,.90),.20,.07),((-1.52,3.30,.76),.16,.06),((-1.70,3.70,.66),.13,.055)):p=A_(p)*[1,1,s];R.append([p+[a*w/2,-a*w*.18,c*d/2] for a,c in((-1,-1),(1,-1),(1,1),(-1,1))])
    E(pa,'拱架腿',loft(R),WH)
  E(pa,'拱架横梁',rbox([-1.73,3.73,0],(1.50,.10,.24),A_([[0,0,1.],[0,1,0],[1,0,0]]),.025) if not far else box([-1.73,3.73,0],(.24,.10,1.50)),WH)
  if not far:E(pa,'拱架横撑',box([-1.50,3.28,0],(.07,.05,1.50)),WH)
  # 雷达
  E(pa,'雷达座',cyl([-1.73,3.78,0],[-1.73,3.92,0],.12,.10,k),WH);E(pa,'雷达',rbox([-1.73,3.965,0],(1.16,.085,.11),A_([unit([.22,0,.97]),[0,1,0],unit([.97,0,-.22])]),.02) if near else box([-1.73,3.965,0],(1.16,.085,.11),A_([unit([.22,0,.97]),[0,1,0],unit([.97,0,-.22])])),WH)
  for s in(1,-1):   # 蓝色警灯
    z=.64*s;q=li if li is not None else pa;E(pa,'警灯座',cyl([-1.73,3.78,z],[-1.73,3.81,z],.075,k=k),DK) if near else None;E(q,'蓝色警灯',turn([-1.73,3.80,z],[0,1,0],[(0,.062),(.07,.060),(.105,.034)] if near else [(0,.062),(.10,.045)],k),BL)
  # 天线：一长一短，底下有座；中间桅杆顶上一盏白灯
  E(pa,'天线',cyl([-1.84,3.72,.72],[-2.02,5.0,.74],.010,.005,5 if near else 3),DK);
  if far:E(pa,'救生筏筒',box([-.62,3.01,0],(.36,.38,.86)),WH);return
  E(pa,'天线',cyl([-1.84,3.72,-.72],[-1.98,4.62,-.74],.010,.005,5 if near else 3),DK);E(me,'桅灯杆',cyl([-1.84,3.76,0],[-1.84,4.30,0],.018,k=6 if near else 4),ST)
  if li is not None:E(li,'桅灯',cyl([-1.84,4.30,0],[-1.84,4.40,0],.035,k=8 if near else 5),lin('#fff6dd'))
  # 探照灯：前面左右各一盏，能转
  for s in(1,-1):
    c=A_([1.28,3.02,.56*s]);E(me,'探照灯座',cyl([1.28,2.82,.56*s],[1.28,2.94,.56*s],.035,k=6),ST);d=unit(A_([1,-.06,.10*s]));E(pa,'探照灯',turn(c-d*.10,d,[(0,.06),(.04,.10),(.20,.115)] if near else [(0,.07),(.20,.115)],k),DK);V,F=turn(c+d*.101,d,[(0,.098),(.006,.098)],k);E(li,'探照灯面',(V,F),lin('#fff2c8')) if li is not None else None
  # 照船尾甲板的两盏灯
  for s in(1,-1):
    M=rot('z',35);E(pa,'甲板灯',box([-1.80,3.62,.34*s],(.10,.11,.20),M),DK)
    if li is not None and near:E(li,'甲板灯面',box(A_([-1.80,3.62,.34*s])-M[0]*.054,(.006,.08,.16),M),lin('#fff2c8'))
  # 救生筏：白筒，架子上两条绑带
  c=A_([-.62,3.055,0]);E(pa,'救生筏筒',turn(c-[0,0,.45],[0,0,1],[(0,.12),(.05,.19),(.44,.195),(.46,.195),(.85,.19),(.90,.12)] if near else [(0,.15),(.08,.19),(.82,.19),(.90,.15)],12 if near else 7),WH,False,.6)
  for s in(1,-1):
    E(me,'筏筒架',box([-.62,2.865,.27*s],(.44,.07,.05)),GY)
    if near:
      w=np.radians(np.linspace(-35,215,9));R=[[c+[r*np.cos(a),r*np.sin(a),(.27+e)*s] for r,e in((.190,-.022),(.203,-.022),(.203,.022),(.190,.022))] for a in w];E(ru,'筏筒绑带',loft(R),DK)
  if near:
    E(pa,'卫星定位',turn([.95,2.83,.70],[0,1,0],[(0,.035),(.06,.035),(.065,.07),(.10,.065),(.125,.03)],8),WH);E(pa,'夜视镜头',turn([1.62,2.80,0],[0,1,0],[(0,.07),(.07,.07),(.13,.055),(.155,.02)],10),DK)
    E(me,'喇叭',turn([1.10,2.90,-.20],[1,0,0],[(0,.018),(.16,.022),(.24,.055)],8),ST);E(me,'喇叭座',box([1.14,2.855,-.20],(.05,.06,.04)),ST)
def aft(b,E,near,mid,far,pa,me,cl,ru):
  # 机舱盖连三人座：座位背靠机舱盖、面朝舱门；中间空出一米半，担架抬得过去
  R=[]
  for X,y in((-4.42,1.34),(-4.34,1.42),(-3.72,1.42),(-3.66,1.38)):w=.72;e=.05;R.append([[X,.95,-w],[X,y-e,-w],[X,y,-w+e],[X,y,w-e],[X,y-e,w],[X,.95,w]])
  E(pa,'机舱盖',loft(R),O);E(pa,'座箱',box([-3.46,1.13,0],(.42,.36,1.40)),O)
  if not far:
    E(pa,'机舱盖板',box([-4.05,1.435,0],(.50,.03,1.14)),WH)
    for z in(-.46,0,.46):
      E(pa,'坐垫',rbox([-3.45,1.345,z],(.42,.08,.40),b=.025) if near else box([-3.45,1.345,z],(.42,.08,.40)),SEAT);E(pa,'靠背',rbox([-3.685,1.62,z],(.44,.075,.40),A_([unit([-.14,.99,0]),unit([.99,.14,0]),[0,0,1.]]),.025) if near else box([-3.685,1.62,z],(.075,.44,.40)),SEAT)
    C=[[-3.72,1.36,-.69],[-3.79,1.88,-.69],[-3.79,1.88,.69],[-3.72,1.36,.69]];E(me,'靠背架',tube(C,.018,6 if near else 3),ST)
    if near:
      for s in(1,-1):
        for i in range(3):E(pa,'通风口',box([-4.18+.17*i,1.20,.722*s],(.12,.20,.010)),DK)
        E(me,'舱盖扣',box([-4.05,1.44,.60*s],(.08,.03,.07)),ST)
      for z in(-.23,.23):E(ru,'安全带',box([-3.45,1.392,z],(.40,.012,.05)),RE)
  else:E(pa,'靠背',box([-3.70,1.60,0],(.07,.46,1.32)),SEAT)
  # 拖桩：拖别的船用
  for s in(1,-1):E(me,'拖桩',cyl([-4.56,.95,.20*s],[-4.56,1.50,.20*s],.045,k=8 if near else 4),GY) if not far else None
  E(me,'拖桩横杆',cyl([-4.56,1.34,-.34],[-4.56,1.34,.34],.035,k=8 if near else 4),GY) if not far else None
  # 担架：竖着靠在右边栏杆里侧，两条带子绑住
  def rim(y0,ins,z):   # 长八角
    L,W=.96-ins,.27-ins*.6;P=[(-L,-W*.45),(-L+.12,-W),(L-.20,-W),(L,-W*.40),(L,W*.40),(L-.20,W),(-L+.12,W),(-L,W*.45)];return [[-3.02+a,1.34+c,z(a)] for a,c in P]
  zz=lambda d:(lambda a:1.300-d-max(0,(-a-.1))*.09);E(pa,'担架',loft([rim(0,0,zz(.15)),rim(0,.03,zz(.02)),rim(0,.10,zz(0))]),YE)
  if not far:
    E(pa,'担架垫',(lambda V,F:(V,F))(*loft([rim(0,.05,zz(.149)),rim(0,.07,zz(.158))])),SEAT)
    if near:
      C=rim(0,0,zz(.15));C=C+C[:1];
      for a,c in zip(C,C[1:]):E(me,'担架边',cyl(a,c,.014,k=5),ST)
    if near:   # 担架壳上的提手孔
      for a in(-.62,-.31,0,.31,.62):
        for c0 in(-.155,.155):z=zz(-.004)(a);E(pa,'担架提手孔',(A_([[-3.02+a-.07,1.34+c0-.022,z],[-3.02+a+.07,1.34+c0-.022,z],[-3.02+a+.07,1.34+c0+.022,z],[-3.02+a-.07,1.34+c0+.022,z]]),[[0,1,2],[0,2,3]]),DK)
    for X in(-3.45,-2.55):
      z=zz(.168)(X+3.02);E(ru,'担架绑带',box([X,1.34,z],(.05,.62,.010)),RE);E(me,'担架托',box([X,1.02,1.22-max(0,-(X+3.02)-.1)*.09],(.05,.14,.22)),GY);
      if near:E(ru,'担架绑带',box([X,1.645,(z+1.385)/2],(.05,.012,1.395-z)),RE)
  # 后墙左边：救生圈挂在架上，下面一袋抛绳；右边灭火器
  x=-1.70;c=A_([x-.075,2.035,-.70]);n1,n2=(16,6) if near else (12,4) if mid else (6,3);R0,r0=.208,.057;V=[];F=[];
  for i in range(n1):
    a=2*np.pi*i/n1
    for j in range(n2):w=2*np.pi*j/n2;V.append(c+[-r0*np.sin(w)*.9,(R0+r0*np.cos(w))*np.sin(a),(R0+r0*np.cos(w))*np.cos(a)])
  w4=max(1,n1//4);Fo=[];Fw=[]
  for i in range(n1):
    for j in range(n2):
      p,q,r,s=i*n2+j,((i+1)%n1)*n2+j,((i+1)%n1)*n2+(j+1)%n2,i*n2+(j+1)%n2;(Fw if not far and i%w4==0 else Fo).extend([[p,q,r],[p,r,s]])
  V=A_(V);X=V[A_(Fo+Fw)];sg=(X[:,0]*np.cross(X[:,1],X[:,2])).sum();fl=(lambda F:A_(F) if sg>0 else A_(F)[:,::-1]);E(pa,'救生圈',(V,fl(Fo)),O,False,.3)
  if Fw:E(pa,'救生圈白带',(V,fl(Fw)),WH,False,.3)
  if far:return
  E(me,'救生圈架',box([x-.065,1.755,-.70],(.15,.03,.20)),ST);E(me,'救生圈架',box([x-.137,1.775,-.70],(.010,.07,.20)),ST)
  E(pa,'抛绳袋',rbox([x-.075,1.38,-.74],(.34,.13,.24),A_([[0,1.,0],[1,0,0],[0,0,1]]),.03) if near else box([x-.075,1.38,-.74],(.13,.34,.24)),YE);E(pa,'灭火器',turn([x-.085,1.32,.76],[0,1,0],[(0,.06),(.02,.07),(.36,.07),(.42,.035),(.47,.03)] if near else [(0,.07),(.40,.07)],9 if near else 5),RE)
  if near:E(me,'抛绳袋挂钩',box([x-.02,1.56,-.74],(.05,.03,.08)),ST);E(ru,'灭火器扎带',box([x-.05,1.52,.76],(.13,.035,.15)),DK);E(pa,'灭火器托',box([x-.07,1.305,.76],(.15,.03,.15)),GY)
  if near:E(ru,'防滑垫',box([-2.5,.950,0],(1.20,.016,1.50)),DK)
def inside(b,E,near,mid,pa,me,li,cl):
  # 驾驶台：斜面上三块屏幕，舵轮在右边
  R=[]
  for z in(-.84,-.60,.60,.84):
    w=.0 if abs(z)<.7 else .30;R.append([[1.02,.97,z],[1.06,1.50,z],[1.26,1.70,z],[1.74-w,1.74,z],[1.74-w,.97,z]])
  E(pa,'驾驶台',loft(R),GY)
  for z in(-.44,.02,.48):
    M=A_([unit([.97,.24,0]),unit([-.24,.97,0]),[0,0,1.]]);c=A_([1.36,1.855,z]);E(pa,'屏幕壳',box(c,(.05,.25,.38),M),SEAT);E(pa,'屏幕脚',box([1.38,1.72,z],(.06,.08,.10)),SEAT)
    if li is not None:V,F=box(c-M[0]*.0275,(.004,.20,.33),M);E(li,'屏幕',(V,F),SC if z!=.02 else lin('#4f9a6a'))
  if near:
    c=A_([.965,1.60,.40]);d=unit(A_([-.80,.60,0]));u=A_([0,0,1.]);v=np.cross(d,u);V,F=tube([c+(u*np.cos(a)+v*np.sin(a))*.17 for a in np.linspace(0,2*np.pi,13)],.014,5,False);E(pa,'舵轮',(V,F),SEAT)
    for a in(90,210,330):a=np.radians(a);E(me,'舵轮辐',cyl(c-d*.03,c+(u*np.cos(a)+v*np.sin(a))*.165,.010,k=4),ST)
    E(me,'舵轮轴',cyl(c-d*.02,c-d*.16,.022,k=6),ST)
    for z in(.02,.09):E(me,'油门杆',cyl([1.12,1.56,z],[1.06,1.70,z],.011,k=5),ST);E(pa,'油门头',box([1.055,1.715,z],(.04,.04,.04)),RE)
  # 避震椅两张：有高靠背和头枕
  for z in(-.46,.44):
    bx=(lambda c,s,M=np.eye(3):rbox(c,s,M,.025)) if near else (lambda c,s,M=np.eye(3):box(c,s,M));U=A_([unit([-.12,.99,0]),unit([.99,.12,0]),[0,0,1.]])
    E(pa,'避震椅',bx([.46,1.47,z],(.46,.11,.46)),SEAT);E(pa,'避震椅',bx([.215,1.80,z],(.62,.10,.44),U),SEAT);E(pa,'避震椅头枕',bx([.172,2.17,z],(.16,.09,.28),U),O)
    E(me,'避震柱',cyl([.44,.96,z],[.44,1.42,z],.055,k=8 if near else 4),ST);E(pa,'避震椅脚',box([.44,.985,z],(.40,.04,.36)),GY)
    if near:
      for s in(1,-1):E(pa,'椅扶手',box([.48,1.64,z+.235*s],(.34,.035,.05)),SEAT)
  # 两边长椅：给被救上来的人坐，靠背贴墙
  for s in(1,-1):
    E(pa,'长椅箱',box([-.98,1.16,.84*s],(1.10,.40,.42)),IN);E(pa,'长椅垫',box([-.98,1.40,.83*s],(1.10,.09,.44)),SEAT);E(pa,'长椅靠背',box([-.98,1.62,1.045*s],(1.10,.26,.05)),SEAT)
  if near:
    E(me,'舱顶抓杆',tube([[.05,2.61,0],[.03,2.52,0],[-1.25,2.52,0],[-1.27,2.61,0]],.014,5),ST)
    if li is not None:E(li,'舱里的灯',box([.35,2.600,0],(.30,.016,.14)),lin('#fff3d6'))
def run(A,D):
  n='共用_救援船';g=G(f'{A}/{n}.glb')
  for l in('近','中','远'):b=B(g,l,n);rescue(b);cabin(b)
  g.tidy();g.save(f'{D}/{n}.glb');json.dump(ADD,open(D+'/名字.json','w'),ensure_ascii=False)
if __name__=='__main__':run(*sys.argv[1:3])

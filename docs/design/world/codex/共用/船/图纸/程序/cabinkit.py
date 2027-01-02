# 做船舱用的一套零件（2027-01-02）：墙带窗洞、舱顶、门、椅子、驾驶台、雷达、灯、栏杆、梯子、救生圈。
# 每条船一个设计，写在 cabins4.py。坐标：船头 +X，上 +Y，右 +Z；轮廓只写右半边，从后往前
import sys,json,numpy as np
from rescuecabin import *   # Hole strip fan box rot cyl turn text lin 各种颜色
import rescuecabin as rc
XIAO=[((.5,9.7),(1.9,8.6)),((.1,6.8),(1.5,5.7)),((.2,.5),(1.9,4.0)),((6.6,10),(6.6,6.9)),((4.0,9.6),(4.9,7.8)),((9.4,9.6),(8.4,7.8)),((4.0,7.2),(4.0,.2)),((3.7,6.9),(9.6,6.9)),((9.3,7.2),(9.3,.3)),((9.4,.6),(8.1,.7)),((4.0,4.8),(9.3,4.8)),((4.0,2.8),(9.3,2.8))]
FANG=[((.6,9.8),(.6,0)),((.3,9.4),(3.3,9.4)),((3.1,9.6),(2.0,6.5)),((2.0,6.7),(3.3,4.3)),((3.2,4.6),(2.0,2.9)),((6.6,10),(7.3,8.5)),((3.9,7.9),(9.9,7.9)),((6.3,7.9),(5.9,3.5)),((6.1,4.0),(3.8,.2)),((6.2,5.2),(9.3,5.2)),((9.1,5.4),(8.6,.4)),((8.8,.7),(7.2,.9))]
TUO=[((.1,7.9),(3.4,7.9)),((1.9,10),(1.9,.3)),((2.0,.3),(.9,1.0)),((.1,3.6),(3.5,5.1)),((5.6,10),(4.1,6.9)),((5.0,8.4),(9.8,8.4)),((4.0,4.5),(9.3,6.3)),((9.1,6.4),(9.0,2.9)),((9.2,3.1),(8.0,3.4)),((7.0,7.5),(7.0,2.0)),((5.0,6.7),(5.0,.7)),((4.8,.9),(9.9,.9)),((9.7,.7),(9.8,2.4))]
N1=[((3.5,9.7),(3.5,.2)),((3.6,9.5),(1.7,7.9))];N2=[((.8,7.4),(2.0,9.3)),((1.8,9.4),(5.0,9.4)),((4.8,9.5),(6.3,7.7)),((6.2,8.0),(6.2,6.3)),((6.4,6.7),(.8,.5)),((.5,.6),(6.6,.6))];N3=[((.8,9.4),(6.3,9.4)),((6.3,9.6),(3.3,5.8)),((3.0,5.9),(5.0,5.9)),((4.8,6.0),(6.4,4.3)),((6.3,4.6),(6.3,2.3)),((6.4,2.6),(4.8,.5)),((5.0,.6),(2.0,.6)),((2.2,.5),(.4,2.1))]
NV=lin('#22344a');RD=lin('#c0392b');YO=lin('#e0a030');BR=lin('#b08a3c');GRN=lin('#5d8273');LGY=lin('#9aa3a8');CRM=lin('#efe9da');PANE=lin('#566b76');WARM=lin('#ffdca0')
def offs(P,d):   # 一圈点往里收 d（P 逆或顺都行）
  P=A_(P,float);n=len(P);a=sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n));s=1 if a>0 else -1;o=[]
  for i in range(n):
    e0=unit(P[i]-P[i-1]);e1=unit(P[(i+1)%n]-P[i]);n0=A_([-e0[1],e0[0]])*s;n1=A_([-e1[1],e1[0]])*s;m=n0+n1;m=m/max(m@n0,.35);o.append(P[i]+m*d)
  return A_(o)
full=lambda H:[tuple(p) for p in H]+[(a,-z) for a,z in H[::-1]]
class K(B):
  def __init__(k,g,lod,name):
    B.__init__(k,g,lod,name);k.mid,k.far=lod=='中',lod=='远';k.m=4 if k.near else 2 if k.mid else 1;k.n_=12 if k.near else 7 if k.mid else 5
  def w(k,mat):   # 没有这种材料的船，用漆面代替，不多一次绘制
    for a in {'metal':('metal','paint'),'rubber':('rubber','paint'),'light':('light','paint'),'cloth':('cloth','paint'),'glass':('glass',),'wood':('wood','paint')}.get(mat,('paint',)):
      q=k.q(a)
      if q is not None:return q
  def E(k,mat,nm,VF,col,mir=False,sm=0):
    V,F=VF;V=A_(V,float);F=A_(F);q=k.w(mat)
    if q is None:return
    k.add(q,nm,V,F,None,col,sm)
    if mir:k.add(q,nm,V*[1,1,-1],F[:,::-1],None,col,sm)
  def clear(k,*boxes,keep=None):   # 拿掉整块落在这些方块里的旧零件
    n=0
    for q in k.M:n+=drop(k.g,q,lambda a,c:any(boxin(a,c,lo,hi) for lo,hi in boxes) and not(keep and keep(a,c)))
    return n
  def quad(k,mat,nm,Q,col,mir=False):k.E(mat,nm,(Q,[[0,1,2],[0,2,3]]),col,mir)
  def plate(k,mat,nm,Q,mg,r,up,col,mir=False,down=0):   # 圆角的板，从墙上凸出来 up
    h=Hole(Q,mg,r,k.m);V,F=fan(h.ring(up));k.E(mat,nm,(V,F),col,mir)
    if up and not k.far:k.E(mat,nm,strip(h.ring(down),h.ring(up)),col,mir)
    return h
  def rim(k,mat,nm,h,w,up,col,mir=False,inn=.012):   # 窗边的框：宽 w、凸 up
    if k.far:return
    if k.near:k.E(mat,nm,strip(h.ring(0,w),h.ring(up,w*.8)),col,mir);k.E(mat,nm,strip(h.ring(up,w*.8),h.ring(up,-inn)),col,mir);k.E(mat,nm,strip(h.ring(up,-inn),h.ring(-.012,-inn)),col,mir)
    else:k.E(mat,nm,strip(h.ring(.004,w),h.ring(up,-inn)),col,mir)
  def facets(k,A,Bt,y0,y1):   # 右半边轮廓 → 每一面（左下、右下、右上、左上）；侧面左右都有
    P=lambda L,y,i:A_([L[i][0],y,L[i][1]]);M=A_([1,1,-1]);n=len(A);o=[(i,[P(A,y0,i),P(A,y0,i+1),P(Bt,y1,i+1),P(Bt,y1,i)],True) for i in range(n-1)]
    o.append(('F',[P(A,y0,n-1),P(A,y0,n-1)*M,P(Bt,y1,n-1)*M,P(Bt,y1,n-1)],False));o.append(('R',[P(A,y0,0)*M,P(A,y0,0),P(Bt,y1,0),P(Bt,y1,0)*M],False));return o
  def band(k,nm,A,Bt,y0,y1,col,win={},mg=(.06,.06,.06,.06),r=.07,lin_=None,frame=('rubber',GY,.026,.008),glass=GLS,skip=(),pane=None,wiper=(),solid=None,T=.05):
    # 一圈墙。win={面:[(从,到)…]} 0–1；pane=颜色：不开洞，贴一块不透明的窗（里面没东西的舱）
    out=[]
    for i,Q,mir in k.facets(A,Bt,y0,y1):
      if i in skip:continue
      if np.linalg.norm(A_(Q[1])-Q[0])<.02:continue
      W=sorted(win.get(i,[]))
      if pane is not None or not W:
        if col is not None:k.quad('paint',nm,Q,col,mir)
        if lin_ is not None and not k.far:n=nrm(Q);V=A_(Q)-n*T;k.E('paint','舱里的墙',(V,[[0,2,1],[0,3,2]]),lin_,mir)
        for a,b in W:
          q=[pt(Q,a,0),pt(Q,b,0),pt(Q,b,1),pt(Q,a,1)];h=Hole(q,mg,r,max(k.m-1,1))
          if not k.near and isinstance(pane,list):   # 远看：窗是两张叠着的方片，框只在中档
            q=A_(q);ux=unit(q[1]-q[0]);uy=unit(q[3]-q[0]);f=lambda d,o:A_([q[0]+ux*(mg[0]-d)+uy*(mg[1]-d),q[1]-ux*(mg[0]-d)+uy*(mg[1]-d),q[2]-ux*(mg[0]-d)-uy*(mg[1]-d),q[3]+ux*(mg[0]-d)-uy*(mg[1]-d)])+nrm(Q)*o
            if k.mid:k.quad(frame[0],'窗框',f(frame[2],.015),frame[1],mir)
            k.quad('paint','窗玻璃',f(0,.03),pane[len(out)%len(pane)],mir);out.append((i,h,mir));continue
          k.E('paint','窗玻璃',fan(h.ring(.006)),pane[(len(out))%len(pane)] if isinstance(pane,list) else pane,mir);out.append((i,h,mir))
          if k.near:k.E(frame[0],'窗框',strip(h.ring(0,frame[2]),h.ring(frame[3]+.01,frame[2]*.6)),frame[1],mir);k.E(frame[0],'窗框',strip(h.ring(frame[3]+.01,frame[2]*.6),h.ring(.006,-.004)),frame[1],mir)
          elif k.mid:k.E(frame[0],'窗框',strip(h.ring(.003,frame[2]),h.ring(.008,-.004)),frame[1],mir)
        continue
      c=0.
      for a,b in W+[(1.,1.)]:
        if a-c>.004:
          q=[pt(Q,c,0),pt(Q,a,0),pt(Q,a,1),pt(Q,c,1)];k.quad('paint',nm,q,col,mir)
          if lin_ is not None and not k.far:V=A_(q)-nrm(q)*T;k.E('paint','舱里的墙',(V,[[0,2,1],[0,3,2]]),lin_,mir)
        if b>a:
          q=[pt(Q,a,0),pt(Q,b,0),pt(Q,b,1),pt(Q,a,1)];h=Hole(q,mg,r,k.m if k.near or r<.2 else 3);out.append((i,h,mir))
          if k.far:k.quad('paint',nm,q,col,mir);k.E('paint','窗玻璃',fan(h.ring(.012)),lin('#74868f'),mir)
          else:
            k.E('paint',nm,h.face(),col,mir);k.E('paint','窗洞边',strip(h.ring(0),h.ring(-T)),col,mir) if k.near else None
            if lin_ is not None:V,F=h.face(-T);k.E('paint','舱里的墙',(V,F[:,::-1]),lin_,mir)
            k.rim(frame[0],'窗框',h,frame[2],frame[3],frame[1],mir);k.E('glass','窗玻璃',fan(h.ring(-.018)),glass,mir)
            if i in wiper and k.near:k.wipe(h,mir)
        c=b
    return out
  def wipe(k,h,mir,L=.46):
    q=h.Q;u=unit(q[1]-q[0]);v=unit(q[3]-q[0]);L=min(L*h.H,.62);b0=pt(q,.5,.05)+h.n*.03;e=b0+unit(v*.9+u*.45)*L;D=unit(e-b0);M=A_([D,np.cross(h.n,D),h.n]);k.E('rubber','雨刷臂',box((b0+e)/2,(L,.014,.014),M),DK,mir);w=unit(v*.98-u*.05);M=A_([w,np.cross(h.n,w),h.n]);k.E('rubber','雨刷片',box(e-h.n*.016+v*-.03,(L*.95,.012,.022),M),DK,mir);k.E('rubber','雨刷座',box(b0-h.n*.01,(.07,.05,.04),A_([u,v,h.n])),DK,mir)
  def belt(k,nm,A,y,h,up,col,mat='paint'):   # 绕一圈的护条
    if k.far:return
    P=full(A);O_=offs(P,-up);I=offs(P,.02);R=[]
    for i in range(len(P)):R.append([[I[i][0],y,I[i][1]],[O_[i][0],y,O_[i][1]],[O_[i][0],y+h*.75,O_[i][1]],[I[i][0],y+h,I[i][1]]])
    R.append(R[0]);k.E(mat,nm,loft(R,False),col)
  def slab(k,nm,A,LV,edge,top,under=None,keep=True):   # 一块板或舱顶：LV=[(高,收进)…] 从下往上；edge 边色，top 上面
    P=full(A);R=[]
    for y,i in LV:R.append([[a,y,z] for a,z in offs(P,i)])
    V,F=loft(R);n=len(P);X=V[F];N=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]);N/=np.linalg.norm(N,axis=1)[:,None]+1e-12;t=N[:,1]>.45;u=N[:,1]<-.45
    if under is None:u=u&False
    k.E('paint',nm+'上面' if (~t).any() else nm,(V,F[t]),top);k.E('paint',nm+'边',(V,F[~t&~u]),edge)
    if u.any():k.E('paint',nm+'下面',(V,F[u]),under)
  def rail(k,nm,C,y,h,n=3,sp=1.5,col=ST,r=.02,ends=True,close=False):   # 栏杆：C 一串 (x,z)，y 甲板高
    C=[A_(c,float) for c in C];C=C+[C[0]] if close else C;s=5 if k.near else 3;n=n if k.near else min(n,2) if k.mid else 1
    for j in range(n):
      yy=y+h*(1-j/n)
      for a,b in zip(C,C[1:]):k.E('metal',nm,cyl([a[0],yy,a[1]],[b[0],yy,b[1]],r if j==0 else r*.7,k=s,cap=False),col)
    for i,(a,b) in enumerate(zip(C,C[1:])):
      L=np.linalg.norm(b-a);m=max(1,int(round(L/(sp if k.near else sp*1.6 if k.mid else sp*4))))
      for t in np.arange(0,m+(1 if (i==len(C)-2 and not close) else 0))/m:p=a+(b-a)*t;k.E('metal',nm+'柱',cyl([p[0],y-.01,p[1]],[p[0],y+h,p[1]],r*.9,k=s,cap=False),col)
  def ladder(k,nm,a,b,n,w,u,col=ST,r=.02):   # 直梯：a 下 b 上（中线），u 横的方向
    a,b,u=A_(a,float),A_(b,float),A_(u,float)
    for s in(1,-1):k.E('metal',nm,cyl(a+u*w/2*s,b+u*w/2*s,r,k=5 if k.near else 3),col)
    if k.far:return
    for i in range(n):p=a+(b-a)*(i+.6)/n;k.E('metal',nm+'横档',cyl(p-u*w/2,p+u*w/2,r*.7,k=4 if k.near else 3,cap=False),col)
  def door(k,nm,Q,col,hole=.16,hs=1,dogs=False,mir=False,fr=LGY):   # 贴在墙上的舱门：门框、门板、圆窗、把手、铰链
    h=k.plate('paint',nm,Q,(.05,.05,.05,.05),.09,.035,col,mir)
    if k.far:return
    k.rim('paint',nm+'框',h,.05,.022,fr,mir) if k.near else None
    Q=A_(Q);u=unit(Q[1]-Q[0]);v=unit(Q[3]-Q[0]);n=nrm(Q);c=pt(Q,.5,.70);a=np.arange(12 if k.near else 7)*2*np.pi/(12 if k.near else 7);C=lambda r,o:A_([c+(u*np.cos(t)+v*np.sin(t))*r+n*o for t in a])
    if hole:
      k.E('paint',nm+'圆窗',fan(C(hole,.040)),PANE,mir)
      if k.near:k.E('paint',nm+'圆窗框',strip(C(hole+.03,.035),C(hole+.012,.055)),fr,mir);k.E('paint',nm+'圆窗框',strip(C(hole+.012,.055),C(hole-.006,.041)),fr,mir)
    if k.near:
      M=A_([u,v,n]);e=pt(Q,.5+.36*hs,.47)+n*.06;k.E('metal',nm+'把手',box(e-u*.06*hs,(.17,.03,.025),M),ST,mir);k.E('metal',nm+'把手',box(e-n*.015,(.05,.12,.03),M),ST,mir)
      for t in((.18,.80) if not dogs else (.14,.86)):k.E('metal',nm+'铰链',box(pt(Q,.5-.45*hs,t)+n*.04,(.05,.11,.03),M),ST,mir)
      if dogs:
        for x,y in((.5+.40*hs,.2),(.5+.40*hs,.8),(.5-.25*hs,.94),(.5-.25*hs,.05)):k.E('metal',nm+'压紧把',box(pt(Q,x,y)+n*.045,(.14,.035,.025),M),fr,mir)
  def shutter(k,nm,Q,col,n=7,mir=False):   # 卷帘门
    h=k.plate('paint',nm,Q,(.03,.03,.03,.03),.02,.02,col,mir)
    if k.near:
      Q=A_(Q);u=unit(Q[1]-Q[0]);v=unit(Q[3]-Q[0]);N=nrm(Q);M=A_([u,v,N]);W=np.linalg.norm(Q[1]-Q[0]);H=np.linalg.norm(Q[3]-Q[0])
      for i in range(1,n):k.quad('paint',nm+'横缝',[pt(Q,.05,i/n-.006)+N*.0235,pt(Q,.95,i/n-.006)+N*.0235,pt(Q,.95,i/n+.006)+N*.0235,pt(Q,.05,i/n+.006)+N*.0235],col*.55,mir)
      k.E('metal',nm+'拉手',box(pt(Q,.5,.09)+N*.035,(W*.30,.03,.03),M),DK,mir)
  def buoy(k,c,n,R=.25,r=.058,col=None):   # 救生圈：c 中心，n 朝外
    c,n=A_(c,float),unit(A_(n,float));u=unit(np.cross([0,1,0],n)) if abs(n[1])<.9 else A_([1.,0,0]);v=np.cross(n,u);a,b=(16,6) if k.near else (8,4) if k.mid else (6,3);V=[c+(u*np.cos(s)+v*np.sin(s))*(R+r*np.cos(w))+n*r*np.sin(w)*.9 for s in np.arange(a)*2*np.pi/a for w in np.arange(b)*2*np.pi/b];Fo,Fw=[],[]
    for i in range(a):
      for j in range(b):p,q,x,y=i*b+j,((i+1)%a)*b+j,((i+1)%a)*b+(j+1)%b,i*b+(j+1)%b;(Fw if k.near and i%4==0 else Fo).extend([[p,q,x],[p,x,y]])
    V=A_(V);X=V[A_(Fo+Fw)]-c;G=V.reshape(a,b,3).mean(1);s=np.sign(np.einsum('ij,ij->i',np.cross(V[A_(Fo)][:,1]-V[A_(Fo)][:,0],V[A_(Fo)][:,2]-V[A_(Fo)][:,0]),V[A_(Fo)].mean(1)-G[A_(Fo)[:,0]//b]).sum());f=lambda F:A_(F) if s>0 else A_(F)[:,::-1];k.E('paint','救生圈',(V,f(Fo)),O if col is None else col,False,.3)
    if Fw:k.E('paint','救生圈白带',(V,f(Fw)),WH,False,.3)
    if k.near:
      M=A_([u,v,n]);k.E('metal','救生圈架',box(c-v*(R+.005)-n*.01,(.20,.03,.15),M),ST)
  def beacon(k,c,col,r=.07,h=.12):k.E('paint','警灯座',cyl(c,A_(c)+[0,.03,0],r*1.25,k=k.n_),DK) if k.near else None;k.E('light','警灯',turn(A_(c)+[0,.02,0],[0,1,0],[(0,r),(h*.65,r*.96),(h,r*.55)] if k.near else [(0,r),(h,r*.7)],max(5,k.n_-3)),col)
  def search(k,c,d,r=.13,y=.12):   # 探照灯 c 灯心 d 朝向 y 座高
    if k.far:return
    c=A_(c,float);d=unit(A_(d,float));k.E('metal','探照灯座',cyl(c-[0,r+y,0],c-[0,r*.5,0],.035,k=6 if k.near else 4),ST);k.E('paint','探照灯',turn(c-d*r,d,[(0,r*.5),(r*.3,r*.88),(r*1.7,r)] if k.near else [(0,r*.6),(r*1.7,r)],k.n_),DK);k.E('light','探照灯面',turn(c+d*r*.72,d,[(0,r*.86),(.006,r*.86)],k.n_),lin('#fff2c8'))
  def flood(k,c,az,down=35,s=(.10,.13,.24)):   # 甲板灯：az 朝哪边（度，0 = 船头）
    if k.far:return
    M=(rot('z',-down)@rot('y',0));R=rot('y',az);M=A_([[sum(m[j]*R[j][i] for j in range(3)) for i in range(3)] for m in M]);k.E('paint','甲板灯',box(c,s,M),DK)
    if k.near:k.E('light','甲板灯面',box(A_(c)+M[0]*(s[0]/2+.003),(.006,s[1]*.75,s[2]*.85),M),lin('#fff2c8'))
  def radar(k,c,L=1.3,a=20,col=WH,ped=.16):   # 开口雷达
    c=A_(c,float);k.E('paint','雷达座',cyl(c,c+[0,ped,0],.13,.10,k.n_),col);R=rot('y',a+90);f=rbox if k.near else box;k.E('paint','雷达',f(c+[0,ped+.045,0],(L,.09,.12),A_([R[0],[0,1,0],R[2]]),*((.02,) if k.near else ())),col)
  def dome(k,c,r=.25,col=WH):c=A_(c,float);k.E('paint','天线罩',turn(c,[0,1,0],[(0,r*.55),(r*.25,r*.95),(r*.8,r),(r*1.35,r*.72),(r*1.6,r*.25)] if k.near else [(0,r*.6),(r*.6,r),(r*1.5,r*.4)],k.n_),col,False,.5)
  def whip(k,a,h,t=(0,0),r=.011):
    if not k.far:a=A_(a,float);k.E('paint','天线',cyl(a,a+[t[0],h,t[1]],r,r*.5,5 if k.near else 3),DK)
  def seat(k,c,y,az=0,col=SEAT,acc=None,h=.50):   # 驾驶椅：c=(x,z) y 地板；az 朝向
    R=rot('y',az);g=lambda v:A_([c[0],y,c[1]])+R[0]*v[0]+R[1]*v[1]+R[2]*v[2];f=(lambda p,s,M:rbox(p,s,M,.025)) if k.near else (lambda p,s,M:box(p,s,M));tl=A_([R[0]*-.12+R[1]*.99,R[0]*.99+R[1]*.12,R[2]])
    k.E('metal','椅柱',cyl(g((0,0,0)),g((0,h-.05,0)),.055,k=7 if k.near else 4),ST);k.E('paint','椅座',f(g((.02,h,0)),(.46,.11,.48),R),col);k.E('paint','椅背',f(g((-.23,h+.33,0)),(.62,.10,.46),tl),col);k.E('paint','椅头枕',f(g((-.27,h+.71,0)),(.16,.09,.28),tl),acc if acc is not None else col)
    if k.near:
      for s in(1,-1):k.E('paint','椅扶手',box(g((.05,h+.17,.25*s)),(.34,.035,.05),R),col);k.E('paint','扶手柱',box(g((.12,h+.09,.235*s)),(.045,.14,.035),R),col)
  def console(k,x,y,hw,az=0,scr=3,h=.95,d=.62,col=GY,wheel=None,cx=0):   # 驾驶台：x 靠窗那一边，hw 半宽；az=180 朝船尾
    s=1 if az==0 else -1;X=lambda a:x-s*a;sec=[[X(d),y],[X(d-.03),y+h*.72],[X(d*.62),y+h],[X(0),y+h+.03],[X(0),y]];k.E('paint','驾驶台',loft([[[a,b,cx+z] for a,b in sec] for z in(-hw,hw)]),col);M=rot('z',14 if s>0 else -14)
    for i in range(scr):
      z=cx+(i-(scr-1)/2)*min(.52,1.8*hw/max(scr,1));c=A_([X(d*.45),y+h+.16,z]);k.E('paint','屏幕壳',box(c,(.05,.25,.40),M),SEAT)
      if k.near:k.E('light','屏幕',box(c-M[0]*.0275*s,(.004,.20,.35),M),SC if i%2==0 else lin('#4f9a6a'));k.E('paint','屏幕脚',box([X(d*.42),y+h+.03,z],(.06,.08,.10)),SEAT)
    if wheel is not None and k.near:
      c=A_([X(d+.07),y+h*.82,cx+wheel]);D=unit(A_([-.8*s,.6,0]));u=A_([0,0,1.]);v=np.cross(D,u);V,F=tube([c+(u*np.cos(a)+v*np.sin(a))*.18 for a in np.linspace(0,2*np.pi,13)],.015,5,False);k.E('paint','舵轮',(V,F),SEAT);k.E('metal','舵轮轴',cyl(c-D*.02,c-D*.16,.022,k=6),ST)
      for a in(90,210,330):a=np.radians(a);k.E('metal','舵轮辐',cyl(c-D*.03,c+(u*np.cos(a)+v*np.sin(a))*.175,.010,k=4),ST)
  def bench(k,x0,x1,z0,z1,y,back=None,col=SEAT,base=IN):   # 长椅；back='z'：靠背贴 z1 那边
    cx,cz=(x0+x1)/2,(z0+z1)/2;k.E('paint','长椅箱',box([cx,y+.19,cz],(abs(x1-x0),.38,abs(z1-z0)*.92)),base);k.E('paint','长椅垫',box([cx,y+.42,cz],(abs(x1-x0),.09,abs(z1-z0))),col)
    if back=='z':k.E('paint','长椅靠背',box([cx,y+.65,z1],(abs(x1-x0),.38,.07)),col)
    if back=='x':k.E('paint','长椅靠背',box([x0,y+.65,cz],(.07,.38,abs(z1-z0))),col)
  def text(k,nm,G,o,ux,h,col,w=.95,uy=(0,1,0)):
    if not k.far:k.E('paint',nm,text(G,o,ux,uy,h,w if k.near else w*1.3),col)
def go(job,n,A,D):
  g=G(f'{A}/{n}.glb')
  for l in('近','中','远'):job(K(g,l,n))
  g.tidy();g.save(f'{D}/{n}.glb');json.dump({n:ADD.get(n,[])},open(f'{D}/名字_{n}.json','w'),ensure_ascii=False)

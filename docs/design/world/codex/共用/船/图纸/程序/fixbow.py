# 赏花船和湖尾村小渔船的船头重做（2027-01-01，用户说「船头好随便的样子」）：python3 fixbow.py 出来的夹
# 从没补板的那一版开始。赏花船：两边船板弯过去，收到一根船头柱上；小渔船：三块横板拼成的方船头，外面两根护木
import sys,numpy as np
import json
from fixlook import G,out,note,hit,lin,ADD
from scipy.interpolate import LinearNDInterpolator,NearestNDInterpolator
unit=lambda v:np.asarray(v,float)/np.linalg.norm(v)
def split(g,q,x0,L,t=0):   # x0 前面的长边从中间切开，好弯
  for _ in range(5):
    T=g.T(q);P=q['POSITION'][0].astype(float)+t;E=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1);ln=np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1);b=(ln>L)&(np.maximum(P[E[:,0],0],P[E[:,1],0])>x0)
    if not b.any():return
    e,i=np.unique(E[b],axis=0,return_inverse=True);n=len(P);mid={tuple(x):n+k for k,x in enumerate(e)}
    for a,(r,inf) in list(q.items()):
      if a=='I':continue
      v=(r[e[:,0]].astype(float)+r[e[:,1]].astype(float))/2
      if a=='NORMAL':v/=np.linalg.norm(v,axis=1,keepdims=True)+1e-9
      q[a]=(np.r_[r,(np.round(v) if r.dtype.kind=='u' else v).astype(r.dtype)],inf)
    o=[]
    for f in T:
      m=[mid.get(tuple(sorted((f[k],f[(k+1)%3])))) for k in range(3)];a,b_,c=f;k=sum(x is not None for x in m)
      if k==0:o.append(f);continue
      if k==3:o+=[[a,m[0],m[2]],[m[0],b_,m[1]],[m[2],m[1],c],[m[0],m[1],m[2]]];continue
      s=next(j for j in range(3) if m[j] is not None and (k==1 or m[(j+1)%3] is not None));a,b_,c=f[s],f[(s+1)%3],f[(s+2)%3];p=m[s]
      if k==1:o+=[[a,p,c],[p,b_,c]]
      else:z=m[(s+1)%3];o+=[[p,b_,z],[a,p,z],[a,z,c]]
    g.setT(q,np.array(o))
def warp(q,F,x0,t=0):   # 照 F 移点，法线跟着转
  P=q['POSITION'][0].astype(float)+t;k=np.where(P[:,0]>x0)[0]
  if not len(k):return
  X=P[k];Y=F(X);h=1e-3;J=np.stack([(F(X+h*np.eye(3)[a])-F(X-h*np.eye(3)[a]))/(2*h) for a in range(3)],2);N=q['NORMAL'][0][k].astype(float)
  N=np.einsum('nij,nj->ni',np.linalg.inv(J+1e-9*np.eye(3)).transpose(0,2,1),N);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9;q['POSITION'][0][k]=Y-t;q['NORMAL'][0][k]=N
def addm(g,q,V,F,uv,col=None,smooth=0):   # 加零件：uv(点,法线)；col 是线性颜色
  V=np.asarray(V,float);F=np.asarray(F);X=V[F];N=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]);A=np.linalg.norm(N,axis=1);ok=A>1e-10;X,N,F=X[ok],N[ok]/A[ok][:,None],F[ok];NN=np.repeat(N[:,None],3,1)
  if smooth:
    for i in range(len(F)):
      for j in range(3):
        d=(F==F[i,j]).any(1);w=N[d]@N[i];s=(N[d]*(A[ok][d]*(w>smooth))[:,None]).sum(0);NN[i,j]=s/np.linalg.norm(s)
  p=X.reshape(-1,3);nn=NN.reshape(-1,3);n0=len(q['POSITION'][0])
  for a,(r,i) in list(q.items()):
    if a=='I':continue
    if a=='POSITION':e=p
    elif a=='NORMAL':e=nn
    elif a=='TEXCOORD_0':e=uv(p,np.repeat(N,3,0)) if uv else np.zeros((len(p),2))
    elif a=='COLOR_0':
      c=np.ones((len(p),r.shape[1]))
      if col is not None:c[:,:3]=col
      e=c*(np.iinfo(r.dtype).max if r.dtype.kind=='u' else 1)
    else:e=np.zeros((len(p),r.shape[1]))
    q[a]=(np.r_[r,(np.round(e) if r.dtype.kind=='u' else e).astype(r.dtype)],i)
  g.setT(q,np.r_[g.T(q),np.arange(n0,n0+len(p)).reshape(-1,3)])
def loft(R,cap=True):   # 一圈一圈的点连成皮；R[k] 每圈点数一样
  R=np.asarray(R,float);n,m=R.shape[:2];V=R.reshape(-1,3).tolist();F=[]
  for a in range(n-1):
    for b in range(m):c=(b+1)%m;p,q,r,s=a*m+b,a*m+c,a*m+m+c,a*m+m+b;F+=[[p,q,r],[p,r,s]]
  if cap:
    for a,s in((0,1),(n-1,-1)):
      k=len(V);V.append(R[a].mean(0).tolist())
      for b in range(m):c=(b+1)%m;F.append([k,a*m+c,a*m+b][::s])
  V=np.array(V);F=np.array(F);X=V[F];vol=(X[:,0]*np.cross(X[:,1],X[:,2])).sum()
  return V,F if vol>0 else F[:,::-1]
def rbox(c,sz,ax=np.eye(3),b=.006):   # 倒角的木条：沿 ax[0] 长
  c=np.array(c,float);l,h,w=np.array(sz,float)/2;R=[]
  for x in(-l,l):
    a,d=h,w;R.append([c+ax[0]*x+ax[1]*y+ax[2]*z for y,z in((-a+b,-d),(a-b,-d),(a,-d+b),(a,d-b),(a-b,d),(-a+b,d),(-a,d-b),(-a,-d+b))])
  return loft(R)
def wood(ax,sc=.417,v0=0.):   # 木纹顺着 ax 走
  ax=unit(ax)
  def f(p,n):
    b=np.cross(n,ax);l=np.linalg.norm(b,axis=1,keepdims=True);b=np.where(l>.2,b/np.maximum(l,1e-6),[0,0,1]);return np.c_[p@ax*sc+v0,(p*b).sum(1)*1.1+v0*1.7]
  return f
def spl(P,n):   # 过点的光滑线
  from scipy.interpolate import PchipInterpolator,CubicSpline
  P=np.asarray(P,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];return CubicSpline(s,P)(np.linspace(0,s[-1],n))
def hana(g,lod):
  nd={nm:i for l,i,nm,t in g.nodes() if l==lod};m=g.j['nodes'][nd['船身']]['mesh'];M=g.M[m];X0=3.3
  tx=lambda i:next(k for k,p in enumerate(g.j['meshes'][m]['primitives']) if g.j['materials'][p['material']]['pbrMetallicRoughness'].get('baseColorTexture',{}).get('index',-1)==i)
  ix=tx(1);hull=M[ix]
  P0=hull['POSITION'][0].astype(float);a=P0[(P0[:,0]>2.2)];a=a[abs(a[:,2])>.04]
  # 原来的船壳在 (x,y) 有多宽
  o=a[a[:,0]>2.8];u=lambda x,y:np.stack([x**i*y**j for i in range(4) for j in range(3)],-1);wt=np.ones(len(o))
  for _ in range(6):   # 船壳外面那一层的宽，配一张光滑的面
    cf=np.linalg.lstsq(u(o[:,0]-4.5,o[:,1]-.5)*wt[:,None],abs(o[:,2])*wt,rcond=None)[0];r=abs(o[:,2])-u(o[:,0]-4.5,o[:,1]-.5)@cf;wt=np.where(r<-.012,.35,1.)
  w0=lambda x,y:np.maximum(u(x-4.5,np.clip(y,-.1,1.10)-.5)@cf,.06)
  xe=lambda y:np.interp(y,[-.3,.2,.507,.813,1.12,1.18],[5.40,5.40,5.664,5.884,6.028,6.05])
  def F(p):
    x,y,z=p.T;e=xe(y);t=np.clip((x-X0)/(e-X0),0,1.02);W=w0(x,y);S=np.clip(t,0,1)**2.6;V=W*(1-S)+.040*S;c=1-.55*np.clip(t,0,1)**4;az=abs(z);e1=np.minimum(.06,W*.6);I=W-e1;n=np.where(az>I,V+(az-W)*c,az/I*np.maximum(V-e1*c,.004));return np.c_[x-.085*t**4,y,np.sign(z)*np.maximum(n,0.)]
  for k,q in enumerate(M):
    P=q['POSITION'][0];cloth='TEXCOORD_0' in q and P[:,1].max()<1.0 and len(P)>500 and k!=ix and np.ptp(q['TEXCOORD_0'][0],0).max()<1e-6
    if cloth:continue   # 垫子和绳圈不动
    split(g,q,X0,.16 if lod=='近' else .5);warp(q,F,X0)
  dark=M[tx(4)]
  plain=M[0]
  # 船头柱：前缘这条线，侧面看是一条慢慢立起来的弯
  n=13 if lod=='近' else 8 if lod=='中' else 4
  C=spl([(5.225,.055),(5.34,.095),(5.48,.205),(5.67,.465),(5.845,.775),(5.962,1.09),(6.022,1.30),(6.046,1.47)],n);tg=np.gradient(C,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None];nm=np.c_[tg[:,1],-tg[:,0]]   # 朝前
  s=np.linspace(0,1,n);dep=np.interp(s,[0,.10,.5,.8,1],[.03,.13,.17,.16,.12]);hw=np.interp(s,[0,.15,.6,.85,1],[.045,.062,.066,.066,.054]);R=[]
  for c,f,d,w in zip(C,nm,dep,hw):
    f3=np.array([f[0],f[1],0]);o=np.array([c[0],c[1],0]);R.append([o+f3*a+np.array([0,0,z]) for a,z in((0,-.022*w/.06),(0,.022*w/.06),(-.045,w*.86),(-.07,w),(-d,w),(-d-.008,w*.8),(-d-.008,-w*.8),(-d,-w),(-.07,-w),(-.045,-w*.86))])
  V,Fc=loft(R);addm(g,dark,V,Fc,wood([.6,.8,0]),smooth=.9);N=lambda a,V:note('樱花小镇_赏花船',a,(V.min(0)+V.max(0))/2,np.ptp(V,0)) if lod=='近' else None
  N('船头柱',V)
  if lod=='远':return
  # 柱头包一圈旧铜皮，往下两道铜箍
  cu=lin('#5c7064')
  def band(i0,i1,e,nm_):
    r=[];
    for k in np.linspace(i0,i1,max(2,int((i1-i0)*n/3)+2)):
      x=[np.interp(k*(n-1),np.arange(n),q_) for q_ in(C[:,0],C[:,1],nm[:,0],nm[:,1],dep,hw)];f3=np.array([x[2],x[3],0]);f3/=np.linalg.norm(f3);o=np.array([x[0],x[1],0]);w=x[5]+e;d=x[4]+e;r.append([o+f3*a+np.array([0,0,z]) for a,z in((e,-.022*w/.06),(e,.022*w/.06),(-.045+e,w*.86),(-.07+e,w),(-d,w),(-d-.008,w*.8),(-d-.008,-w*.8),(-d,-w),(-.07+e,-w),(-.045+e,-w*.86))])
    if i1==1.0:r.append([p+np.array([tg[-1][0],tg[-1][1],0])*.012+(r[-1].mean(0)-p)*.12 if 0 else p+np.array([tg[-1][0],tg[-1][1],0])*.010+(np.mean(r[-1],0)-p)*.10 for p in r[-1]])
    V,F_=loft(r);addm(g,plain,V,F_,None,cu,smooth=.9);N(nm_,V)
  band(.905,1.0,.007,'柱头铜皮')
  if lod=='近':
    band(.775,.80,.004,'铜箍');band(.30,.325,.004,'铜箍')
    # 柱头两边各一朵五瓣的樱花，钉在铜皮上
    k=.952*(n-1);o=np.array([np.interp(k,np.arange(n),C[:,0]),np.interp(k,np.arange(n),C[:,1])])-np.array([np.interp(k,np.arange(n),nm[:,0]),np.interp(k,np.arange(n),nm[:,1])])*.088
    w=np.interp(k,np.arange(n),hw)+.007
    for sd in(1,-1):
      V=[];Fa=[]
      for j in range(5):
        a=np.pi/2+j*2*np.pi/5;b=len(V);V+=[[o[0]+r*np.cos(a+u),o[1]+r*np.sin(a+u),sd*(w+h)] for r,u,h in((.005,0,.006),(.024,-.50,.004),(.038,-.34,.003),(.033,0,.004),(.038,.34,.003),(.024,.50,.004))];V+=[[x,y,sd*(w-.002)] for x,y,_ in V[b:b+6]]
        for f in([0,1,2],[0,2,3],[0,3,4],[0,4,5]):Fa.append([b+z for z in(f if sd>0 else f[::-1])])
        for z in range(6):
          y=(z+1)%6;Fa+=[[b+z,b+z+6,b+y+6][::sd],[b+z,b+y+6,b+y][::sd]]
      addm(g,plain,V,Fa,None,lin('#d9a9a4'));N('樱花雕片',np.array(V))
  # 柱子后面一块三角的连接木，把两边船沿拉住；再一根横木搭在船沿上
  D=dark['POSITION'][0].astype(float);d=D[(D[:,0]>4.9)&(D[:,1]>.85)&(D[:,1]<1.2)&(abs(D[:,2])>.03)&(abs(D[:,2])<.75)];d=d[d[:,0]<5.93]
  rail=np.poly1d(np.polyfit(d[:,0],d[:,1],2))   # 船沿木条的中线
  def inner(x):
    r=[min(hit(g,[dark],[x,rail(x)+e,0],[0,0,sd],1.) or [9]) for sd in(1,-1) for e in(-.01,.01)];return min(r) if min(r)<1 else .05
  xs=[5.50,5.53,5.64,5.75,5.84];R=[]
  for k,x in enumerate(xs):
    y=rail(x)+.022;w=inner(x)+.012;x=x+(0 if k else 0);cv=-.05 if k<2 else 0;X=lambda z:x-cv*(1-(z/w)**2);R.append([[X(z),y+h,z] for z,h in((-w,0),(-w*.6,.006),(0,.010),(w*.6,.006),(w,0),(w,-.045),(0,-.045),(-w,-.045))])
  V,F_=loft(R);addm(g,dark,V,F_,wood([0,0,1]),smooth=.9);N('船头连接木',V)
  return dict(C=C)
def lake(g,lod):
  nd={nm:i for l,i,nm,t in g.nodes() if l==lod};m=g.j['nodes'][nd['船身']]['mesh'];M=g.M[m]
  tx=lambda i:next(k for k,p in enumerate(g.j['meshes'][m]['primitives']) if g.j['materials'][p['material']]['pbrMetallicRoughness'].get('baseColorTexture',{}).get('index',-1)==i)
  hull=M[tx(3)];rail=M[tx(0)];plain=M[0];N=lambda a,V:note('湖尾村_小渔船',a,(V.min(0)+V.max(0))/2,np.ptp(V,0)) if lod=='近' else None
  P=hull['POSITION'][0];e=np.where((P[:,0]>2.4)&(P[:,2]>.3))[0];u0=float(hull['TEXCOORD_0'][0][e,0].mean())
  xb=lambda y:np.interp(y,[.15,.20,.24,.43,.585,.62],[2.475,2.505,2.527,2.585,2.641,2.648]);hw=lambda y:np.interp(y,[.15,.24,.43,.585],[.345,.366,.410,.436]);B=lambda y,z,o=0:np.array([xb(y)+.024*(1-(z/hw(y))**2)+o,y,z])
  def uv(p,n):return np.c_[u0-.03-.07*abs(p[:,2])+.012*np.sin(p[:,2]*9),.75-.833*p[:,1]+.004*np.sin(p[:,1]*40)]
  ys=[.200,.338,.470,.604];nz=9 if lod=='近' else 5 if lod=='中' else 3
  for k in range(3):   # 三块横板，板边倒一点角，中间微微鼓出来
    a,b=ys[k]+.0015,ys[k+1]-.0015;R=[]
    for z in np.linspace(-1,1,nz):
      f=lambda y,o:B(y,z*hw(y),o);R.append([f(a,.0),f(a,.024),f(a+.006,.030),f((a+b)/2,.0325),f(b-.006,.030),f(b,.024),f(b,.0)])
    V,F=loft(R);addm(g,hull,V,F,uv,smooth=.93);N('船头横板',V)
  if lod=='远':return
  # 船底前段：简化过的底板和铺板互相戳穿；照船壳下边那条线重新贴平，铺板抬到底板上面
  Xe=np.array([1.20,1.316,1.395,1.557,1.679,1.882,2.05,2.25,2.473,2.53]);Ye=np.array([-.113,-.100,-.095,-.070,-.041,.018,.072,.146,.232,.256]);yb=lambda x:np.interp(x,Xe,Ye)
  for q,up in((plain,0),(M[tx(1)],.04)):
    split(g,q,1.3,.12);p=q['POSITION'][0];k=(p[:,0]>1.45)&(p[:,1]<yb(p[:,0])+(.095 if up else .045))&(abs(p[:,2])<.60)
    low_=p[k,1];t=yb(p[k,0])-.003+up;p[k,1]=np.maximum(low_,t) if up else t
    if up:p[k,2]*=.965   # 铺板两边收进船壳里
  q=M[tx(1)];p=q['POSITION'][0];k=(p[:,1]<.028)&(p[:,1]>-.06);p[k,1]=.028   # 铺板原来比水面低 2 厘米，船里会看到水，抬到水面上面
  for s in(1,-1):   # 两根护木：从船底翻上来，靠岸拖上滩的时候先磨它
    zc=.185*s;c=[(x,-.6+min(hit(g,M,[x,-.6,zc],[0,1,0],2.))-.006) for x in(1.95,2.12,2.30,2.44)]+[tuple(B(y,zc,.034)[:2]) for y in(.24,.34,.44,.53,.592)];n=18 if lod=='近' else 8;C=spl(c,n);t=np.gradient(C,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];nn=np.c_[t[:,1],-t[:,0]];R=[]
    for (x,y),(a,b) in zip(C,nn):o=np.array([x,y,zc]);f=np.array([a,b,0]);z=np.array([0,0,1]);R.append([o-f*.012-z*.027,o+f*.014-z*.027,o+f*.020-z*.019,o+f*.020+z*.019,o+f*.014+z*.027,o-f*.012+z*.027])
    V,F=loft(R);addm(g,rail,V,F,wood([.5,.85,0]),smooth=.9);N('护木',V)
  if lod!='近':return
  iron=lin('#3f4347')
  def disc(y,z,r=.0085,h=.004):
    o=B(y,z,.031);f=unit([1,-.33,0]);u=unit([.33,1,0]);a=np.arange(6)*np.pi/3;R=[[o+f*h1+(u*np.cos(q)+np.array([0,0,1])*np.sin(q))*r1 for q in a] for h1,r1 in((-.004,r),(h,r*.7))];return loft(R)
  for k in range(3):
    for s in(1,-1):
      for dy in(.28,.72):
        y=ys[k]+(ys[k+1]-ys[k])*dy;V,F=disc(y,s*(hw(y)-.028));addm(g,plain,V,F,None,iron);N('铁钉',V)
      y=(ys[k]+ys[k+1])/2;o=B(y,.185*s,.054);f=unit([1,-.33,0]);V,F=disc(y,.185*s);V=V+f*.0235;addm(g,plain,V,F,None,iron);N('铁钉',V)
  # 系绳的铁环
  o=B(.505,0,.034);f=unit([1,-.33,0]);V,F=rbox(o+f*.006,(.05,.012,.03),np.array([[0,1,0],f,[0,0,1]]),.003);addm(g,plain,V,F,None,iron);N('环座',V)
  c=o+f*.022-np.array([0,.034,0]);R=[]
  for a in np.arange(10)*np.pi/5:
    d=np.array([0,np.cos(a),np.sin(a)]);d=np.array([d[1]*.10,d[1],d[2]]);R.append([c+d*(.036+.0055*np.cos(b))+f*.0055*np.sin(b) for b in np.arange(5)*2*np.pi/5])
  R.append(R[0]);V,F=loft(R,False);addm(g,plain,V,F,None,iron,smooth=.3);N('系绳铁环',V)
def prims(g,lod):   # 节点名 → (节点号, 网格号, 材质贴图号 → 第几块)
  o={}
  for l,i,nm,t in g.nodes():
    if l==lod:
      m=g.j['nodes'][i]['mesh'];o[nm]=(i,m,[g.j['materials'][p['material']].get('pbrMetallicRoughness',{}).get('baseColorTexture',{}).get('index',-1) for p in g.j['meshes'][m]['primitives']],t)
  return o
def lay(q,T0,a0,b0,a1,b1,t1,keep=True):   # 一根杆从 a0-b0 搬到 a1-b1：长短照新的，粗细不变
  a0,b0,a1,b1=[np.array(x,float) for x in(a0,b0,a1,b1)];u0=unit(b0-a0);u1=unit(b1-a1);v=np.cross(u0,u1);c=u0@u1;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);R=np.eye(3)+K+K@K/(1+c);P=q['POSITION'][0].astype(float)+T0-a0;s=P@u0;r=P-np.outer(s,u0);q['POSITION']=((a1+np.outer(s/np.linalg.norm(b0-a0)*np.linalg.norm(b1-a1),u1)+r@R.T-t1).astype('<f4'),q['POSITION'][1]);q['NORMAL']=((q['NORMAL'][0]@R.T).astype('<f4'),q['NORMAL'][1])
def ends(P):
  V=np.unique(P.round(4),axis=0);c=V.mean(0);u=np.linalg.svd(V-c)[2][0];s=(V-c)@u;u,s=(u,s) if u[0]>0 else (-u,-s);return c+u*s.min(),c+u*s.max()
def coil(c,u,r,n,rr=.005,k=8):   # 绳子绕几圈
  c,u=np.array(c,float),unit(u);e=unit(np.cross(u,[0,1,0] if abs(u[1])<.9 else [1,0,0]));f=np.cross(u,e);R=[]
  for a in np.linspace(0,2*np.pi*n,k*n+1):
    d=e*np.cos(a)+f*np.sin(a);o=c+d*r+u*(a/(2*np.pi)-n/2)*rr*2;R.append([o+d*rr*np.cos(b)+u*rr*np.sin(b) for b in np.arange(4)*np.pi/2+.785])
  return loft(R)
def hanapole(g,lod):   # 竹篙：平放在右边舱柱外面的三个木托上；橹：下头接一片桨叶，伸进水里
  o=prims(g,lod);N=lambda a,V:note('樱花小镇_赏花船',a,(V.min(0)+V.max(0))/2,np.ptp(V,0)) if lod=='近' else None
  i,m,tx,t=o['竹篙'];q=g.M[m][0];a,b=ends(q['POSITION'][0].astype(float)+t);L=np.linalg.norm(b-a);y,z=.772,1.408;t1=np.array([.10,y,z]);lay(q,t,a,b,[.10-L/2,y,z],[.10+L/2,y,z],t1);g.j['nodes'][i]['translation']=t1.tolist()
  _,hm,ht,_=o['船身'];H=g.M[hm];dark=H[ht.index(4)];plain=H[0] if lod!='远' else None
  if lod!='远':
    for x in(-2.565,-.295,1.965):
      for c,sz,ax in(([x,.731,1.395],(.10,.034,.04),np.array([[0,0,1],[0,1,0],[1,0,0]])),([x,.752,1.443],(.075,.022,.04),np.array([[0,1,0],[0,0,1],[1,0,0]]))):V,F=rbox(c,sz,ax,.004);addm(g,dark,V,F,wood(ax[0]));N('竹篙木托',V)
  if lod=='近':
    for s in np.linspace(-.44,.44,8):   # 竹节
      c=np.array([.10+s*L,y,z]);a=np.arange(8)*np.pi/4+.39;V,F=loft([[c+[dx,r*np.cos(q_),r*np.sin(q_)] for q_ in a] for dx,r in((-.008,.0195),(0,.0245),(.008,.0195))],False);addm(g,q,V-t1,F,None if 'TEXCOORD_0' not in q else wood([1,0,0]));N('竹节',V)
  i,m,tx,t=o['橹'];q=g.M[m][0];P=q['POSITION'][0].astype(float)+t;k=P[:,1]<P[:,1].min()+.06;c=P[k].mean(0);d=unit([.10,-1,0]);w=np.array([1.,.10,0]);w=unit(w-d*(w@d));R=[]
  for s,hw,th in((-.10,.030,.030),(.0,.034,.028),(.07,.062,.018),(.20,.078,.013),(.42,.082,.010),(.47,.070,.007)):e=c+d*s;R.append([e+w*x*hw+np.array([0,0,1.])*zz*th for x,zz in((-1,0),(-.6,-1),(.6,-1),(1,0),(.6,1),(-.6,1))])
  R=R if lod!='远' else [R[0],R[3],R[-1]];V,F=loft(R);addm(g,q,V-t,F,wood(d),smooth=.6);N('橹叶',V)
  # 橹后面那根销子原来是白的，改成铁
  for hq in H:
    p=hq['POSITION'][0];k=(p[:,0]<-5.68)&(p[:,1]>.79)&(p[:,1]<.835)&(abs(p[:,2])<.06)
    if k.any() and 'COLOR_0' in hq:hq['COLOR_0'][0][k,:3]=np.round(lin('#4a4540')*65535)
def cabin(g,lod):   # 舱壁和舱柱原来停在 .62，下面空着，从外面看得到坐垫和榻榻米：接到船板上；船尾两个角包一根角柱
  o=prims(g,lod)['船身'];H=[{k:(v[0].copy(),v[1]) for k,v in q.items()} for q in g.M[o[1]]];W=g.M[o[1]];wall=W[o[2].index(3)];dark=W[o[2].index(4)]
  N=lambda a,V:note('樱花小镇_赏花船',a,(V.min(0)+V.max(0))/2,np.ptp(V,0)) if lod=='近' else None
  def floor(x,z):   # (x,z) 下面的船板有多高；那里已经贴着船壳就回 None
    w=[abs(z)+d for d in hit(g,H,[x,.60,z],[0,0,np.sign(z) or 1.],1.2)]
    h=hit(g,H,[x,.615,z],[0,-1,0],.6)
    return None if len([v for v in w if v>abs(z)+.004])<2 or not h else max(.615-min(h)-.006,.15)
  def drop(pts,z0,z1,q,nm,ax,along='x',top=.63):   # pts 一串位置，把 z0–z1 厚的一片往下接
    R=[]
    for p in pts:
      c=[(p,z0),(p,z1)] if along=='x' else [(z0,p),(z1,p)];y=[floor(*k) for k in c]
      if None in y:
        if len(R)>1:break
        R=[];continue
      R.append([[c[0][0],y[0],c[0][1]],[c[1][0],y[1],c[1][1]],[c[1][0],top,c[1][1]],[c[0][0],top,c[0][1]]])
    if len(R)>1:V,F=loft(R);addm(g,q,V,F,wood(ax));N(nm,V)
  n={'近':33,'中':13,'远':7}[lod]
  for q in W:   # 前舱柱脚原来从船沿下面穿出去一角，收上来；坐垫往矮桌边靠 14 厘米
    V=q['POSITION'][0];k=(abs(V[:,0]-3.1)<.06)&(abs(V[:,2])>1.25)&(abs(V[:,2])<1.35)&(V[:,1]>.61)&(V[:,1]<.63);k=k&(q is dark);V[k&(abs(V[:,2])>1.33),1]=.70
    k=(V[:,1]>.2285)&(V[:,1]<.31)&(abs(V[:,2])>.46)&(abs(V[:,2])<.97)&(V[:,0]>-2.95)&(V[:,0]<2.35);V[k,2]-=np.sign(V[k,2])*.14
  for s in(1,-1):
    drop(np.linspace(-3.66,3.06,n),1.28*s,1.32*s,wall,'舱壁下半',[1,0,0])
    for x in(-3.70,3.10):drop(np.linspace(.55*s,1.30*s,7 if lod=='近' else 3),x-.03,x+.03,wall,'前后舱壁下半',[0,1,0],'z')
    if lod!='远':
      for x in(-3.70,3.10):V,F=rbox([x,.625,.905*s],(.71,.055,.078),np.array([[0,0,1],[0,1,0],[1,0,0]]),.005);addm(g,dark,V,F,wood([0,0,1]));N('前后舱壁横木',V)
      for x in(-3.70,-2.567,-1.433,-.30,.833,1.967,3.10):drop([x-.045,x+.045],1.255*s,1.345*s,dark,'舱柱下半',[0,1,0])
    # 船尾角柱：顺着侧板和尾板碰头的那条斜线，盖住一级一级错开的板头
    R=[];t=unit([1,0,.30])
    for y in(.105,.30,.60,.850):
      c=np.array([-5.266-(y-.16)*.654,y,.966+(y-.16)*.124]);O=c+[-.020,0,.020];P=[O+t*.020,O+t*.125,c+t*.125+[0,0,-.06],c+[.03,0,-.095],O+[0,0,-.115],O+[0,0,-.020]];R.append([p*[1,1,s] for p in P])
    V,F=loft(R);addm(g,dark,V,F,wood([-.55,.83,0]));N('船尾角柱',V)
def lakepole(g,lod):   # 抄网：杆子一直下来，脚顶在船板上；前面两个叉子立在船沿上托住，绳子扎好
  o=prims(g,lod);N=lambda a,V:note('湖尾村_小渔船',a,(V.min(0)+V.max(0))/2,np.ptp(V,0)) if lod=='近' else None
  _,hm,ht,_=o['船身'];H=g.M[hm];i,m,tx,t=o['抄网'];net=g.M[m];wq=net[tx.index(4)]
  hk=max(k for k,x in enumerate(ht) if x==4);hq=H[hk];a,b=ends(hq['POSITION'][0].astype(float))   # 船身里那一截把手
  W=wq['POSITION'][0].astype(float)+t;A=np.array([1.35,.472,0.]);a1=np.array([.70,.052,0.]);u=unit(A-a1)   # 两根杆碰头的地方；脚顶在船板上
  lay(hq,0,a,b,a1,A+u*.05,t)
  for at in list(wq):
    if at=='I':continue
  n0=len(wq['POSITION'][0]);T=g.T(hq)
  for at,(r,inf) in list(wq.items()):
    if at!='I':wq[at]=(np.r_[r,hq[at][0].astype(r.dtype)],inf)
  g.setT(wq,np.r_[g.T(wq),T+n0]);g.setT(hq,T[:0])
  # 桨：后头原来离尾板 3.5 厘米，放下来；后头做成一片扁的桨叶，平放在尾板上，前头搁在船沿
  i,pm,ptx,pt=o['桨'];q=g.M[pm][0];a,b=ends(q['POSITION'][0].astype(float)+pt);tip=np.array([-2.20,.541,-.470]);fr=np.array([1.006,.4775,-.673]);d=unit(fr-tip);j=tip+d*.44
  lay(q,pt,a,b,j,fr,pt);w=unit(np.cross(d,[0,1,0]));n=np.cross(w,d);R=[]
  for x,hw,th in((0,.050,.005),(.03,.064,.007),(.25,.060,.009),(.38,.030,.014),(.46,.019,.019),(.52,.017,.017)):c=tip+d*x;R.append([c+w*u*hw+n*v*th for u,v in((-1,0),(-.6,-1),(.6,-1),(1,0),(.6,1),(-.6,1))])
  R=R if lod!='远' else [R[0],R[2],R[-1]];V,F=loft(R);addm(g,q,V-pt,F,wood(d),smooth=.6);N('桨叶',V)
  rail=H[ht.index(0)];plain=H[0]
  if lod=='远':return
  for s in(1,-1):
    p0,p1=np.array([2.215,.907,.413*s]),np.array([2.45,1.036,.525*s]);c=p0+(p1-p0)*.79;d=unit(p1-p0);h=unit([d[0],0,d[2]]);sd=np.cross(h,[0,1,0]);top=max(.9-x for x in hit(g,[rail],[c[0],.9,c[2]],[0,-1,0],.5)[:1]) if hit(g,[rail],[c[0],.9,c[2]],[0,-1,0],.5) else .68
    up=np.array([0,1.,0]);ax=np.array([up,sd,h]);y1=c[1]-.0215
    for cc,sz,nm in((np.array([c[0],(top-.02+y1)/2,c[2]]),(y1-.005-top+.02,.034,.034),'网叉柱'),(np.array([c[0],y1-.011,c[2]]),(.022,.092,.036),'网叉托'),(c+sd*.037+up*.006,(.062,.018,.034),'网叉耳'),(c-sd*.037+up*.006,(.062,.018,.034),'网叉耳')):V,F=rbox(cc,sz,ax,.004);addm(g,rail,V,F,wood(up));N(nm,V)
    V,F=rbox([c[0],top+.008,c[2]],(.10,.022,.06),np.array([h,up,sd]),.004);addm(g,rail,V,F,wood(h));N('网叉座',V)
    if lod=='近':V,F=coil(c+d*.035,d,.0225,3,.0045,7);addm(g,plain,V,F,None,lin('#cdb384'));N('扎绳',V)
  if lod=='近':V,F=coil(A+u*.0,u,.031,3,.006,7);addm(g,plain,V,F,None,lin('#cdb384'));N('扎绳',V)
if __name__=='__main__':
  O=sys.argv[2]   # python3 fixbow.py 原来的模型夹 出来的夹；原来的是提交 7b2af32 里这两个 glb
  for n,h in(('樱花小镇_赏花船',hana),('湖尾村_小渔船',lake)):
    g=G(f'{sys.argv[1]}/{n}.glb')
    for l in('近','中','远'):h(g,l);(hanapole if h is hana else lakepole)(g,l);h is hana and cabin(g,l)
    g.tidy();g.save(f'{O}/{n}.glb')
  B=json.load(open('boatadds.json'))   # 画图纸时照它起名
  for n,v in ADD.items():k={x[0] for x in v}|{'船头木板'};B[n]=[x for x in B.get(n,[]) if x[0] not in k]+v
  json.dump(B,open('boatadds.json','w'),ensure_ascii=False,indent=0)

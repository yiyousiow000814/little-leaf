# 稻船、冰海渔船、救援船的船头重新做（2027-01-02）：python3 fixbow3.py 原来的模型夹 出来的夹 船名…，再跑 python3 facing.py 出来的夹/船名.glb 存到。救援船用 rescuecabin.py，船头和船舱一起做
# 原来的是 Little Leaf 在 16a852e 翻好面的那一版。三条各照用途：
# 救援船：护舷一整条绕过船头，正面加四道顶推的胶棱，栏杆绕成一圈；冰海渔船：厚铁的船头柱、水线上下包铁皮、船沿和栏杆接起来；稻船：往上翘的船头板，底下包硬木护底，顶上一根横木
import sys,json,numpy as np
from fixlook import G,note,hit,lin,ADD
from fixbow import loft,rbox,wood,addm,spl,unit,prims,coil
from facing import comps
from scipy.spatial import cKDTree
def tri(g,q,t=0):return q['POSITION'][0][g.T(q)].astype(float)+t
def drop(g,q,sel):   # 拿掉整块零件：sel(最小角,最大角)
  P=tri(g,q);c=comps(P);k=np.ones(len(P),bool)
  for z in range(c.max()+1):
    m=c==z;R=P[m].reshape(-1,3)
    if sel(R.min(0),R.max(0)):k&=~m
  g.setT(q,g.T(q)[k]);return (~k).sum()
def cut(g,q,c0,d0,sel):   # 把选中的零件在 c0 那里垂直于 d0 切断，只留后面；两边一样切。回切口的大小：往外、往上的范围
  P=tri(g,q);c=comps(P);T=g.T(q);A={a:r.astype(float) for a,(r,_) in q.items() if a!='I'};n=len(q['POSITION'][0]);new={a:[] for a in A};out=[];c0=np.array(c0,float);d0=unit([d0[0],0,d0[2]]);S=[]
  hitc={z for z in range(c.max()+1) if sel(P[c==z].reshape(-1,3).min(0),P[c==z].reshape(-1,3).max(0))}
  for f,cc in zip(T,c):
    if cc not in hitc:out.append(f);continue
    X=A['POSITION'][f];m=np.array([1,1,-1. if X[:,2].mean()<0 else 1.]);D=(X*m-c0)@d0
    if X[:,0].max()<c0[0]-1.2*abs(d0[2])-.02 and abs(d0[2])>.3 and (abs(X[:,2])>abs(c0[2])+.9).all() or D.max()<=0:out.append(f);continue
    if D.min()>=0:continue
    po=[{a:A[a][i] for a in A} for i in f];o=[]
    for i in range(3):
      a,b=po[i],po[(i+1)%3];da,db=-D[i],-D[(i+1)%3]
      if da>=0:o.append(a)
      if da*db<0:w=da/(da-db);v={k:a[k]*(1-w)+b[k]*w for k in A};o.append(v);S.append(v['POSITION']*m)
    for k in range(1,len(o)-1):
      for v in(o[0],o[k],o[k+1]):
        for a in A:new[a].append(v[a])
      out.append([n,n+1,n+2]);n+=3
  for a in A:
    if new[a]:r,i=q[a];e=np.array(new[a]);q[a]=(np.r_[r,(np.round(e) if r.dtype.kind=='u' else e).astype(r.dtype)],i)
  g.setT(q,np.array(out))
  if not S:return None
  S=np.array(S);o=np.array([-d0[2],0,d0[0]]);o=o if o[2]>0 else -o;u=(S-c0)@o;k=abs(u)<.45;S,u=S[k],u[k];return u.min(),u.max(),S[:,1].min(),S[:,1].max(),o
def center(c0,b,back=.015):   # 切口的中心，往后搭一点，不留缝
  d=np.array([b[4][2],0,-b[4][0]]);d=d if d[0]>0 else -d;return (np.array(c0)+b[4]*(b[0]+b[1])/2)*[1,0,1]+[0,(b[2]+b[3])/2,0]-d*back
class Like:   # 贴图位置照旁边的船壳
  def __init__(s,g,q,x0):
    T=g.T(q);P=tri(g,q);k=P[...,0].max(1)>x0;P=P[k];U=q['TEXCOORD_0'][0][T][k].astype(float);W=np.random.default_rng(1).dirichlet([1,1,1],500);s.P=np.einsum('wi,tij->twj',W,P).reshape(-1,3);s.U=np.einsum('wi,tij->twj',W,U).reshape(-1,2);s.K=cKDTree(s.P)
  def __call__(s,p,n=None):p=np.array(p,float);return s.U[s.K.query(p)[1]]
def zout(g,M,x,y,d=0):   # 船壳外面在 (x,y) 离中线多远
  h=hit(g,M,[x,y,3],[0,0,-1],3);return (3-h[0] if h else None)
def tube(C,r,k=6,cap=True,a0=None):
  C=np.asarray(C,float);t=np.gradient(C,axis=0);R=[]
  for c,d in zip(C,t):d=unit(d);a=np.cross(d,[0,1,0]);a=np.array(a0,float) if a0 else unit(a) if np.linalg.norm(a)>.2 else np.array([0,0,1.]);b=unit(np.cross(a,d));R.append([c+a*r*np.cos(w)+b*r*np.sin(w) for w in np.arange(k)*2*np.pi/k])
  return loft(R,cap)
def mirror(P,n):   # 右半边的路 P（最后一点在中线）→ 光滑的一整条，n 点
  P=np.asarray(P,float);return spl(np.r_[P,(P[:-1]*[1,1,-1])[::-1]],n)
def sweep(C,sec,clampz=True):   # 横放的一条：sec(第几成)→[(往外,往上)…]
  C=np.asarray(C,float);t=np.gradient(C,axis=0);t[:,1]=0;R=[];n=len(C)
  for i,(c,d) in enumerate(zip(C,t)):
    d=unit(d);o=np.array([d[2],0,-d[0]]);o=o if o[0]>0 or o[2]*c[2]>0 else -o;r=[]
    for a,b in sec(i/(n-1)):
      p=c+o*a+np.array([0,b,0])
      if clampz and abs(c[2])>1e-6 and p[2]*c[2]<0:p[2]=0
      if clampz and abs(c[2])<=1e-6:p[2]=0
      r.append(p)
    R.append(r)
  return R
def seam(g,q,sel):   # 原来补的那条窄板：它的前缘就是船头的线 → y,x,半宽
  P=tri(g,q);c=comps(P)
  for z in range(c.max()+1):
    R=P[c==z].reshape(-1,3)
    if sel(R.min(0),R.max(0)):
      V=np.unique(R.round(3),axis=0);ys=np.unique(V[:,1].round(2));o=[]
      for y in ys:m=abs(V[:,1]-y)<.012;v=V[m];o.append((y,v[:,0].max(),abs(v[:,2]).max()))
      return np.array(o)
class B:
  def __init__(b,g,lod,name):
    b.g,b.lod,b.n=g,lod,name;nd=next((i,m) for l,i,nm,t in g.nodes() for m in[g.j['nodes'][i]['mesh']] if l==lod and nm=='船身');b.M=g.M[nd[1]];b.pr=g.j['meshes'][nd[1]]['primitives']
  def q(b,mat,tex=None):
    for k,p in enumerate(b.pr):
      m=b.g.j['materials'][p['material']];x=m.get('pbrMetallicRoughness',{}).get('baseColorTexture',{}).get('index')
      if m['name'].split('.')[0]==mat and x==tex:return b.M[k]
  def add(b,q,nm,V,F,uv=None,col=None,smooth=0):
    V=np.asarray(V,float);addm(b.g,q,V,F,uv,col,smooth)
    if b.lod=='近':note(b.n,nm,(V.min(0)+V.max(0))/2,np.ptp(V,0))
  @property
  def near(b):return b.lod=='近'
GREY=np.array([.485,.521,.539])
SE={}
# ───────────── 救援船
def rescue(b):
  g=b.g;near,far=b.near,b.lod=='远';hull=b.q('paint',0);anti=b.q('paint');rub=b.q('rubber');met=b.q('metal');RC=np.array([.024,.026,.037])
  if near:SE['r']=seam(g,hull,lambda a,c:a[0]>4.2 and c[1]>1.8)
  Y,X,HW=SE['r'].T;like=Like(g,hull,3.2)
  for q in(hull,anti):drop(g,q,lambda a,c:a[0]>4.2 and abs(a[2])<.07 and c[2]<.07)
  # 船头的棱：两边船壳收到一条圆的棱，颜色照旁边，不再看到补的板
  M=[hull,anti];ys=np.linspace(-.60,1.56,10 if near else 6 if not far else 3);R=[]
  for y in ys:
    x=np.interp(y,Y,X) if y>=Y[0] else Y[0]*0+X[0]+(y-Y[0])*.17;z=zout(g,M,x-.10,y) or .09;z2=zout(g,M,x-.03,y) or .06
    R.append([[x-.10,y,z+.001],[x+.012,y,max(z2*.80,.034)],[x+.052,y,.012],[x+.052,y,-.012],[x+.012,y,-max(z2*.80,.034)],[x-.10,y,-z-.001],[x-.16,y,0]])
  V,F=loft(R);b.add(hull,'船头棱',V,F,lambda p,n:like(np.array([[np.interp(a[1],Y,X)-.13,max(a[1],-.20),(.15 if a[2]>=0 else -.15)] for a in p])),smooth=.8)
  # 护舷：x 3.9 前面换成一整条，绕过船头
  c0=(3.90,1.45,.82);bx=cut(g,rub,c0,(.79,0,-.61),lambda a,c:c[0]>4.5);cc=center(c0,bx)
  P=[tuple(cc),(4.10,1.503,.668),(4.35,1.570,.473),(4.55,1.625,.285),(4.675,1.655,.125),(4.706,1.662,0)]
  C=mirror(P,23 if near else 13 if not far else 9);w,h,e=.178,.186,.065
  S=[(-w,-h+e),(-w+e,-h),(w-e,-h),(w,-h+e),(w,h-e),(w-e,h),(-w+e,h),(-w,h-e)] if not far else [(-w,-h),(w,-h+.03),(w,h+.012),(-w,h+.03)]
  S=np.array(S);W0=np.array([(bx[1]-bx[0])/2/w,(bx[3]-bx[2])/2/h])*1.004
  def fs(s):k=max(0,1-min(s,1-s)/.18);return S*(1+(W0-1)*k)
  V,F=loft(sweep(C,fs));b.add(rub,'船头护舷',V,F,None,RC,smooth=.86)
  if not far:
    for y in((-.105,-.035,.035,.105) if near else (-.07,.07)):   # 顶推用的胶棱
      D=C[abs(C[:,2])<.50];hh=.024 if near else .045
      def rs(s):k=min(1,min(s,1-s)*5+.02);o=w-.01+.040*k;return [(w-.02,y-hh),(o,y-hh*.75),(o,y+hh*.75),(w-.02,y+hh)]
      V,F=loft(sweep(D,rs,False));b.add(rub,'胶棱',V,F,None,RC*.55)
    # 拖缆眼：被拖、拖别人都用它
    y=.80;x=np.interp(y,Y,X)+.062
    a=np.linspace(-np.pi/2,np.pi/2,7 if near else 4);V,F=tube([[x-.03,y-.075,0]]+[[x+.055*np.cos(k),y+.075*np.sin(k),0] for k in a]+[[x-.03,y+.075,0]],.016,6,True,(0,0,1));b.add(met,'拖缆眼',V,F,None,GREY)
    V,F=rbox([x-.012,y,0],(.235,.022,.066),np.array([unit([.24,.97,0]),unit([.97,-.24,0]),[0,0,1]]),.008);b.add(met,'拖缆眼座',V,F,None,GREY)
  # 栏杆绕成一圈
  drop(g,met,lambda a,c:a[0]>4.6 and c[2]<.08 and a[2]>-.08)
  if far:drop(g,met,lambda a,c:c[0]>4.6 and c[1]-a[1]<.35)
  for y0,y1,r,nm in((2.230,2.352,.020,'船头上栏杆'),(1.927,2.049,.013,'船头中栏杆')):
    if far and r<.015:continue
    k=(y1-y0)
    if not far:c0=(4.14,y0,.48);bb=cut(g,met,c0,(.8,0,-.6),lambda a,c:c[0]>4.6 and abs(c[1]-(2.394 if r>.015 else 2.077))<.03);cc=center(c0,bb)
    Q=[tuple(cc) if not far else 0,(4.30,y0+k*.36,.341),(4.46,y0+k*.74,.19),(4.555,y0+k*.95,.075),(4.575,y1,0)] if not far else [(3.54,2.09,.90),(4.12,y0,.494),(4.50,y1-.02,.14),(4.57,y1,0)]
    V,F=tube(mirror(Q,17 if near else 9 if not far else 7),r,6 if near else 4 if not far else 3,not far);b.add(met,nm,V,F,None,GREY,smooth=.3)
  V,F=tube([[4.575,1.70,0],[4.575,2.35,0]],.017,6 if near else 4);b.add(met,'船头栏杆柱',V,F,None,GREY)
# ───────────── 极光湾 冰海渔船
def ice(b):
  g=b.g;near,far=b.near,b.lod=='远';hull=b.q('paint',2);anti=b.q('paint');rail=b.q('wood',0);met=b.q('metal');w0=b.q('wood');IR=np.array([.060,.066,.074]);IP=np.array([.105,.118,.130])
  if near:a=seam(g,anti,lambda a,c:a[0]>3.9 and c[0]>4.38 and abs(a[2])<.07);d=seam(g,hull,lambda a,c:a[0]>4.3);SE['i']=np.r_[a[a[:,0]<.1],d]
  Y,X,HW=SE['i'].T
  for q in(hull,anti):drop(g,q,lambda a,c:a[0]>3.9 and abs(a[2])<.11 and c[2]<.11)
  if w0:drop(g,w0,lambda a,c:a[0]>4.85 and c[2]<.13 and a[2]>-.13)
  M=[hull,anti];xs=lambda y:np.interp(y,Y,X)
  # 厚铁的船头柱：碰冰的地方最宽
  ys=np.r_[np.linspace(-.43,.9,6 if near else 4),np.linspace(1.25,2.035,3 if near else 2)] if not far else np.array([-.43,.35,1.1,1.6,2.035]);R=[]
  for y in ys:
    x=xs(y);z=np.interp(y,[-.43,.1,.6,1.25,2.035],[.085,.092,.104,.116,.132]);f=np.interp(y,[-.43,.3,.9,1.95],[.050,.066,.058,.034]);z=max(z,min((zout(g,M,x-.10,y) or 0)+.012,.2)) if far else z;w=z*.74
    R.append([[x-.10,y,z],[x-.002,y,z],[x+f*.72,y,w],[x+f,y,w*.55],[x+f,y,-w*.55],[x+f*.72,y,-w],[x-.002,y,-z],[x-.10,y,-z]])
  V,F=loft(R);b.add(met,'铁船头柱',V,F,None,IR)
  # 水线上下的铁皮：一张贴着船壳，上边顺着下面那道白护木
  top=lambda x:np.interp(x,[2.4,3.0,3.6,4.2,4.6],[.50,.575,.67,.79,.89])-.06
  nx,ny=(10,6) if near else (6,4) if not far else (5,3);G0={};of=.055 if far else .022
  for s in(1,-1):
    grid=[]
    for i in range(nx):
      c=[]
      for j in range(ny):
        v=j/(ny-1);y0=-.30;xe=lambda y:xs(y)-.004;u=i/(nx-1)
        xa=2.75+.12*v;y=y0+(top(xa+(xe(.5)-xa)*u)-y0)*v;x=xa+(xe(y)-xa)*u;z=zout(g,M,x,y)
        z=z or np.interp(y,Y,HW)+.01
        c.append([x,y,z*s+of*s])
      grid.append(c)
    Gd=np.array(grid);G0[s]=Gd;n=Gd.reshape(-1,3);inn=n-[0,0,.032*s];V=np.r_[n,inn];F=[];I=lambda i,j:i*ny+j;k=len(n)
    for i in range(nx-1):
      for j in range(ny-1):a,bb,c,d=I(i,j),I(i+1,j),I(i+1,j+1),I(i,j+1);F+=[[a,bb,c],[a,c,d]] if s>0 else [[a,c,bb],[a,d,c]]
    E=[(I(i,ny-1),I(i+1,ny-1)) for i in range(nx-1)]+[(I(0,j),I(0,j+1)) for j in range(ny-1)]+[(I(i,0),I(i+1,0)) for i in range(nx-1)]
    for a,c in E:F+=[[a,c,c+k],[a,c+k,a+k]]
    b.add(met,'护冰铁皮',V,F,None,IP,smooth=.9)
    if near:   # 铆钉一排，和一条竖的接缝压条
      D=np.array([Gd[:,-1]*[1,1,1]-[0,.045,0]])[0];L=np.linspace(0,1,13)[:-1]+.03
      for u in L:
        p=np.array([np.interp(u*(nx-1),np.arange(nx),D[:,a]) for a in range(3)]);z=zout(g,M,p[0],p[1]);p[2]=(z+.022)*s if z else p[2]
        r=.014;R=[[p+[r*q*np.cos(a),r*q*np.sin(a),h*s] for a in np.arange(5)*2*np.pi/5] for q,h in((1,-.004),(.6,.009))];V,F=loft(R);b.add(met,'铆钉',V,F,None,IR)
      for m in(0,nx//2+1):
        c=Gd[m];o=.007*s;R=[[p+[-.028,0,-.006*s],p+[-.022,0,o],p+[.022,0,o],p+[.028,0,-.006*s]] for p in c];V,F=loft(R);b.add(met,'铁皮压条',V,F,None,IR)
  # 两道白护木接到船头柱
  if not far:
    for x0,z0,ye,top1 in((4.12,.66,1.03,1.033),(4.10,.53,.655,.657)):
      c0=(x0,0,z0);bb=cut(g,met,c0,(.78,0,-.62),lambda a,c:c[0]>4.3 and a[0]<0 and abs(c[1]-top1)<.02)
      cc=center(c0,bb);hh=(bb[3]-bb[2])/2;wd=(bb[1]-bb[0])
      for s in(1,-1):
        xe=xs(ye)-.006;C=[];z1=zout(g,M,cc[0],cc[1]) or cc[2];off=cc[2]-z1
        for u in np.linspace(0,1,5 if near else 3):x=cc[0]+(xe-cc[0])*u;yy=cc[1]+(ye-cc[1])*u;C.append([x,yy,((zout(g,M,x,yy) or .1)+off)*s])
        C=np.array(C);o=bb[4]*[1,1,s];R=[[p-o*wd/2+[0,-hh,0],p+o*wd*k+[0,-hh*.8,0],p+o*wd*k+[0,hh*.8,0],p-o*wd/2+[0,hh,0]] for p,k in zip(C,[.5]*(len(C)-1)+[.12])];V,F=loft(R);b.add(met,'护木接头',V,F,None,GREY)
  # 木船沿绕过船头接成一条
  c0=(4.47,1.927,.655);bx=cut(g,rail,c0,(.755,0,-.655),lambda a,c:c[0]>4.9);cc=center(c0,bx)
  P=[tuple(cc),(4.60,1.958,.545),(4.76,1.994,.402),(4.875,2.027,.245),(4.935,2.060,.10),(4.948,2.068,0)]
  C=mirror(P,15 if near else 9 if not far else 7);w,h=.072,.034
  S=[(-w,-h+.012),(-w+.014,-h),(w-.014,-h),(w,-h+.012),(w,h-.012),(w-.014,h),(-w+.014,h),(-w,h-.012)] if near else [(-w,-h),(w,-h),(w,h),(-w,h)]
  S=np.array(S);W0=np.array([(bx[1]-bx[0])/2/w,(bx[3]-bx[2])/2/h])*1.004
  def fs(s):k=max(0,1-min(s,1-s)/.15);return S*(1+(W0-1)*k)
  V,F=loft(sweep(C,fs))
  def rw(p,n):   # 木纹顺着船沿走
    K=cKDTree(C[:,[0,2]]);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];i=K.query(p[:,[0,2]])[1];return np.c_[L[i]*.417,(p[:,1]+abs(p[:,2])*.3)*1.1]
  def rw2(p,n):t=unit([.6,.1,-.8]);return wood(t)(p,n)
  b.add(rail,'船头木船沿',V,F,rw2,smooth=.86)
  # 船沿下面、舷墙里面：补到中线，不再看穿
  top_=1.99;z=.16;x=xs(1.75)
  V,F=rbox([x-.055,1.86,0],(.34,.05,.30),np.array([[0,1,0],[1,0,0],[0,0,1]]));b.add(rail,'船头里的木块',V,F,wood([0,1,0]))
  for s in(1,-1):
    gd=[]
    for x in np.linspace(4.13,4.86,7 if near else 4):
      yb=1.60+(x-4.13)*.28;yt=1.86+(x-4.13)*.27;yh=1.775+(x-4.13)*.285;gd.append([[x-.04,y,((zout(g,M,x,yz) or .14)-.050)*s] for y,yz in((yb,yb),(yt,yh))])
    Gd=np.array(gd).reshape(-1,3);F=[]
    for i in range(len(gd)-1):a,d,c,e=2*i,2*i+2,2*i+3,2*i+1;F+=[[a,d,c],[a,c,e]] if s<0 else [[a,c,d],[a,e,c]]
    b.add(anti,'船头舷墙里面',Gd,F,None,np.array([.839,.791,.687]))
  # 栏杆绕成一圈
  drop(g,met,lambda a,c:a[0]>4.77 and c[0]<4.83 and c[1]-a[1]>.5)
  for x0,y0,z0,y1,r,nm in((4.60,2.490,.530,2.585,.0185,'船头上栏杆'),(4.60,2.190,.530,2.285,.012,'船头中栏杆')):
    c0=(x0-.05,y0,z0+.04);bb=cut(g,met,c0,(.75,0,-.66),lambda a,c:abs(c[0]-4.813)<.008 and (c[1]>2.5)==(r>.015) and c[0]-a[0]>1)
    if far and r<.015:continue
    Q=[tuple(center(c0,bb)) if bb and not far else 0,(4.74,y0+.045,.385),(4.845,y0+.08,.20),(4.875,y1,0)]
    if far:Q=[(2.55,1.935,1.48),(3.89,2.268,1.025),(4.36,2.41,.75)]+Q[1:]
    V,F=tube(mirror(Q,13 if near else 9 if not far else 11),r,6 if near else 4 if not far else 3,not far);b.add(met,nm,V,F,None,GREY,smooth=.3)
  for s in(1,-1):
    V,F=tube([[4.805,2.02,.27*s],[4.805,2.565,.27*s]],.016,6 if near else 4);b.add(met,'船头栏杆柱',V,F,None,GREY)
  # 前面那条钢绳的脚：甲板上一个眼板
  if not far:V,F=rbox([4.606,1.875,0],(.17,.10,.022),np.array([[0,1,0],[1,0,0],[0,0,1]]));b.add(met,'钢绳眼板',V,F,None,IR);V,F=rbox([4.606,1.806,0],(.16,.016,.12),np.array([[1,0,0],[0,1,0],[0,0,1]]));b.add(met,'钢绳底板',V,F,None,IR)
# ───────────── 千层湾 稻船
def rice(b):
  g=b.g;near,far=b.near,b.lod=='远';hull=b.q('paint',1);rail=b.q('wood',0);low=b.q('wood',2)
  if near:SE['c']=seam(g,hull,lambda a,c:a[0]>1.8 and abs(a[2])<.09)
  Y,X,HW=SE['c'].T;M=[hull]
  drop(g,hull,lambda a,c:a[0]>1.8 and abs(a[2])<.09 and c[2]<.09)
  if near:drop(g,b.q('wood'),lambda a,c:a[0]>2.8)
  cut(g,rail,(2.765,.92,.05),(1,0,0),lambda a,c:c[0]>2.80)
  # 船头板：一块往上翘的厚板，两边船板钉在它后面。下宽上窄再放宽，顶上一个圆头
  C=spl([(1.80,-.075),(1.99,-.040),(2.13,.072),(2.36,.285),(2.58,.535),(2.735,.775),(2.812,.935)],15 if near else 8 if not far else 5);n=len(C);d=np.gradient(C,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];nm=np.c_[d[:,1],-d[:,0]];s=np.linspace(0,1,n)
  def ww(i):
    z=max([zout(g,M,C[i,0]-.05-q,C[i,1]+.01) or 0 for q in(0,.02)]);return z
  base=np.interp(s,[0,.18,.55,.85,1],[.118,.112,.088,.086,.100]);th=np.interp(s,[0,.2,1],[.030,.040,.036]);R=[]
  for c,f,w,t in zip(C,nm,base,th):
    o=np.array([c[0],c[1],0]);f3=np.array([f[0],f[1],0]);e=.010;R.append([o+f3*a+np.array([0,0,z]) for a,z in((t-.004,-w*.45),(t,0),(t-.004,w*.45),(t-.016,w-.004),(t-.030,w),(-.028,w-.004),(-.028,-w+.004),(t-.030,-w),(t-.016,-w+.004))])
  ax=unit([.72,.70,0]);V,F=loft(R);b.add(rail,'船头板',V,F,wood(ax),smooth=.9)
  # 护底：搁上石阶时磨的是它。硬木，颜色深，包住下半截
  m=max(3,int(n*.56));R=[]
  for i_,(c,f,w,t) in enumerate(zip(C[:m],nm[:m],base[:m],th[:m])):
    o=np.array([c[0],c[1],0]);f3=np.array([f[0],f[1],0]);e=.018 if i_<m-1 else .004;k=w+.010;R.append([o+f3*a+np.array([0,0,z]) for a,z in((t+e,-k*.55),(t+e,k*.55),(t-.012+e,k),(-.020,k),(-.020,-k),(t-.012+e,-k))])
  V,F=loft(R);b.add(b.q('wood') if near else rail,'护底硬木',V,F,None if near else wood(ax),np.array([.085,.046,.026]),smooth=.9)
  # 船头顶上一个圆头，两边船沿插在里面
  R=[]
  for a,w,h0,h1 in((2.735,.098,-.045,.020),(2.80,.104,-.060,.030),(2.840,.100,-.060,.026),(2.852,.088,-.045,.010)):
    y=.950+(a-2.80)*.33;R.append([[a,y+h0,-w],[a,y+h1-.012,-w],[a,y+h1,-w+.014],[a,y+h1,w-.014],[a,y+h1-.012,w],[a,y+h0,w]])
  V,F=loft(R);b.add(rail,'船头圆头',V,F,wood([0,0,1]),smooth=.9)
  if far:return
  # 横木：穿过两边船沿，推船、提船头、系绳都用它
  x,y=2.63,.955;V,F=tube([[x,y,-.255],[x,y,-.20],[x,y,.20],[x,y,.255]],.027,8 if near else 5);b.add(rail,'船头横木',V,F,wood([0,0,1]),smooth=.5)
  # 两边船沿在船头用一块小板连起来
  V,F=rbox([2.690,.915,0],(.10,.026,.19),np.array([unit([.95,.33,0]),unit([-.33,.95,0]),[0,0,1]]),.005);b.add(rail,'船头连板',V,F,wood([0,0,1]))
  if near:
    iron=np.array([.05,.053,.058]);pl=b.q('wood')
    for i in(4,6,8,10,12):   # 船板钉在船头板上的铁钉
      for sg in(1,-1):
        c,f=C[i],nm[i];o=np.array([c[0]+f[0]*(th[i]-.006),c[1]+f[1]*(th[i]-.006),sg*(base[i]-.028)]);f3=np.array([f[0],f[1],0]);u=np.array([d[i][0],d[i][1],0]);R=[[o+f3*h+(u*np.cos(a)+np.array([0,0,1.])*np.sin(a))*r for a in np.arange(6)*np.pi/3] for h,r in((-.004,.010),(.005,.007))];V,F=loft(R);b.add(pl,'铁钉',V,F,None,iron)
    V,F=coil([x,y,-.016],[0,0,1],.033,3,.008,7);b.add(pl,'系在横木上的绳',V,F,None,np.array([.61,.451,.231]))
def move(g,q,sel,d):   # 把选中的整块零件挪一下
  P=tri(g,q);c=comps(P);T=g.T(q);r,i=q['POSITION'];r=r.copy();h=set()
  for z in range(c.max()+1):
    R=P[c==z].reshape(-1,3)
    if sel(R.min(0),R.max(0)):h|=set(T[c==z].ravel().tolist())
  h=sorted(h);r[h]=(r[h]+np.array(d)).astype(r.dtype);q['POSITION']=(r,i);return len(h)
def boxin(a,o,lo,hi):return (a>=np.array(lo)-.001).all() and (o<=np.array(hi)+.001).all()
def rescue2(b):   # 整条船：舱边那条悬空的绳改成挂在铁环上的扶手绳；前窗往外挪到看得见窗边
  g=b.g;near,far=b.near,b.lod=='远';cl=b.q('cloth');M=[q for q,p in zip(b.M,b.pr) if g.j['materials'][p['material']]['name']=='paint']
  if cl:drop(g,cl,lambda a,c:boxin(a,c,(-2.3,1.55,-1.3),(1.6,2.1,-1.0)))
  gl=b.q('glass');n=move(g,gl,lambda a,c:a[0]>1.1 and c[0]<1.8 and a[1]>1.7,unit([.84,.54,0])*.016)
  if not far:   # 前窗的玻璃边是毛的，跟侧窗一样包一圈深色窗框
    pa=b.q('paint');dn=unit([.857,.515,0]);up=unit([-.515,.857,0]);z3=np.array([0,0,1.]);DK=np.array([2169,3359,4992])/65535;Q=tri(g,gl).reshape(-1,3);Q=Q[(Q[:,0]>1.1)&(Q[:,1]>1.7)];DM=np.quantile(Q@dn,.9);print('前窗面',np.quantile(Q@dn,[0,.1,.5,.9,1]).round(3))
    for z0,z1 in((-1.0,-.40),(-.34,.34),(.40,1.0)):
      lo=np.array([1.684,1.800,0]);hi=np.array([1.256,2.512,0]);zc=(z0+z1)/2;w0=z1-z0
      for c,sz in(((lo+z3*zc),(.045,.034,w0+.034)),((hi-up*.016+z3*zc),(.045,.062,w0+.034)),(((lo+hi)/2+z3*(z0+.004)),(.045,np.linalg.norm(hi-lo),.034)),(((lo+hi)/2+z3*(z1-.004)),(.045,np.linalg.norm(hi-lo),.034))):
        V,F=rbox(c-dn*.004,sz,np.array([dn,up,z3]),.004 if near else 0);V=V+dn*(DM-lo@dn);b.add(pa,'前窗窗框',V,F,None,DK)
  if far:return
  w=lambda x,y:-(1.35-hit(g,M,[x,y,-1.35],[0,0,1],.5)[0]);X=(-1.52,-.72,.08,.88,1.34);E=[np.array([x,1.60,w(x,1.60)]) for x in X];met=b.q('metal')
  for e in E:
    if near:V,F=rbox(e+[0,.006,-.016],(.034,.044,.036),np.eye(3),.004);b.add(met,'扶手绳的铁环',V,F,None,np.array([.55,.57,.60]))
  C=[]
  for a,c in zip(E,E[1:]):
    k=5 if near else 3
    for t in np.linspace(0,1,k+1)[:-1]:p=a*(1-t)+c*t;p[1]-=.34*t*(1-t)*(c[0]-a[0])/.8;p[2]=w(p[0],p[1]);C.append(p+[0,0,-.030])
  C.append(E[-1]+[0,0,-.030]);V,F=tube(C,.011,5 if near else 3)
  if cl:b.add(cl,'舱边扶手绳',V,F,None,np.array([.61,.451,.231]))
def ice2(b):   # 前甲板上的绞盘原来埋在甲板下面，只露出两个半月：抬到甲板上
  for q in b.M:move(b.g,q,lambda a,c:boxin(a,c,(2.14,.49,-.43),(2.56,1.31,.43)) and c[0]-a[0]>.2,(0,.40,0))
  if b.near:   # 绞盘的筒是空心的，两头封起来
    for s in(1,-1):
      a=np.arange(10)*2*np.pi/10;V,F=loft([[[2.35+.105*np.cos(t),1.50+.105*np.sin(t),s*z] for t in a] for z in(.30,.345)]);b.add(b.q('paint'),'绞盘筒盖',V,F,None,np.array([.03,.035,.045]))
def rice2(b):   # 船尾两个角：侧板和尾板碰头的地方有缝，包一根角柱
  g=b.g;rail=b.q('wood',0)
  if b.lod!='远':   # 船头那块小甲板原来两边是直的，船壳是弯的，中间露一条：两边照船壳的弯做
    for q in b.M:drop(g,q,lambda a,c:boxin(a,c,(1.9,.67,-.39),(2.8,.91,.39)) and c[2]>.37 and a[2]<-.37)
    R=[]
    for x in np.linspace(1.92,2.75,6 if b.near else 4):y=.676+(x-1.92)*.2595;z=(zout(g,[b.q('paint',1)],x,y-.01) or .06)-.006;z=max(z,.05);R.append([[x,y,-z],[x,y,z],[x,y-.022,z],[x,y-.022,-z]])
    V,F=loft(R);b.add(rail,'船头小甲板',V,F,wood([1,0,0]),smooth=.5)
    for sg in(1,-1):   # 小甲板上面到船沿中间，里侧补一条木板，不露外面的漆
      R=[]
      for x in np.linspace(1.92,2.72,6 if b.near else 4):
        y=.676+(x-1.92)*.2595;hy=[yy for yy in np.arange(y,1.0,.008) if zout(g,[b.q('paint',1)],x,yy)];y1=max(hy);z0,z1=[zout(g,[b.q('paint',1)],x,v) for v in(y,y1)];R.append([[x,v,max(z-d,.02)*sg] for v,z,d in((y-.01,z0,.011),(y-.01,z0,.024),(y1,z1,.024),(y1,z1,.011))])
      V,F=loft(R);b.add(rail,'船头里侧木板',V,F,wood([1,0,0]))
  for s in(1,-1):
    R=[]
    for y in(-.10,.17,.44,.555):
      f=(y+.05)/.61;c=np.array([-2.504-.222*f,y,.50+.12*f]) if 0 else corner(b,y);R.append([(c+p)*[1,1,s] for p in([-.014,0,-.055],[-.014,0,.008],[-.004,0,.016],[.060,0,.016],[.060,0,-.02],[.02,0,-.055])])
    V,F=loft(R);b.add(rail,'船尾角柱',V,F,wood([-.3,.95,0]),smooth=.5)
def corner(b,y):   # 侧板后头在 y 这一高的最外最后一点（近的那一档量一次）
  if b.near and 'rc' not in SE:
    hull=b.q('paint',1);P=tri(b.g,hull).reshape(-1,3);P=P[(P[:,0]<-2.3)&(P[:,2]>.3)];o=[]
    for yy in np.linspace(-.13,.56,12):
      p=P[abs(P[:,1]-yy)<.06]
      if len(p):k=p[p[:,0]<p[:,0].min()+.03];j=k[:,2].argmax();o.append((k[j,1],k[j,0],k[j,2]))
    o=np.array(sorted(set(o)));A=np.polyfit(o[:,0],o[:,1],1);Z=np.polyfit(o[:,0],o[:,2],1);print('船尾角',o.round(3).tolist());SE['rc']=(A,Z)
  A,Z=SE['rc'];return np.array([np.polyval(A,y),y,np.polyval(Z,y)])
JOB={'共用_救援船':(rescue,rescue2),'极光湾_冰海渔船':(ice,ice2),'千层湾_稻船':(rice,rice2)}
if __name__=='__main__':
  A,O=sys.argv[1:3]
  for n in sys.argv[3:] or JOB:
    g=G(f'{A}/{n}.glb')
    for l in('近','中','远'):[f(B(g,l,n)) for f in JOB[n]]
    g.tidy();g.save(f'{O}/{n}.glb')
  json.dump(ADD,open(O+'/名字.json','w'),ensure_ascii=False)

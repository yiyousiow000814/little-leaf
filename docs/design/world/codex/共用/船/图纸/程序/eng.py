# 读 glb、分零件、画正投影和剖面、量尺寸。数字全部从模型来。
import os
os.environ.setdefault('OMP_NUM_THREADS','1');os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import json,struct,ctypes,re,numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
HERE=os.path.dirname(os.path.abspath(__file__))
_C=ctypes.CDLL(HERE+'/ras.so')
CT={5120:'b',5121:'B',5122:'h',5123:'H',5125:'I',5126:'f'};NC=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)
def quat(q):
  x,y,z,w=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
class Glb:
  def __init__(s,path):
    b=open(path,'rb').read();n=struct.unpack('<I',b[12:16])[0];s.j=json.loads(b[20:20+n]);s.b=b[28+n:];s.path=path
  def acc(s,i):
    a=s.j['accessors'][i];v=s.j['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);c=NC[a['type']];dt=np.dtype('<'+CT[a['componentType']]);st=v.get('byteStride') or dt.itemsize*c
    if st==dt.itemsize*c:r=np.frombuffer(s.b,dt,a['count']*c,o).reshape(-1,c)
    else:r=np.ndarray((a['count'],c),dt,s.b,o,(st,dt.itemsize)).copy()
    if a.get('normalized'):r=r/np.iinfo(dt).max
    return r
  def color(s,A):   # 颜色在哪一套顶点色里：第一套全白就看第二套
    c=None
    for k in('COLOR_0','COLOR_1'):
      if k in A:
        c=s.acc(A[k]).astype(float)
        if c[:,:3].min()<.995:return c
    return c
  def prims(s,root=None):
    # 每个网格：节点名、材质名、点、法线、顶点色、三角
    J=s.j;out=[]
    def go(i,M):
      n=J['nodes'][i];T=np.eye(4)
      if 'matrix' in n:T=np.array(n['matrix'],float).reshape(4,4).T
      else:
        R=quat(n['rotation']) if 'rotation' in n else np.eye(3);T[:3,:3]=R*np.array(n.get('scale',[1,1,1]));T[:3,3]=n.get('translation',[0,0,0])
      T=M@T
      if 'mesh' in n:
        for p in J['meshes'][n['mesh']]['primitives']:
          A=p['attributes'];P=s.acc(A['POSITION']).astype(float)@T[:3,:3].T+T[:3,3]
          N=s.acc(A['NORMAL']).astype(float)@np.linalg.inv(T[:3,:3]) if 'NORMAL' in A else None
          I=s.acc(p['indices']).reshape(-1,3).astype(int) if 'indices' in p else np.arange(len(P)).reshape(-1,3)
          m=J['materials'][p['material']] if 'material' in p else {}
          out.append(dict(node=n.get('name',''),mi=p.get('material'),mat=m.get('name',''),mj=m,P=P,N=N,I=I,C=s.color(A),UV=s.acc(A['TEXCOORD_0']).astype(float) if 'TEXCOORD_0' in A else None,UV2=s.acc(A['TEXCOORD_1']).astype(float) if 'TEXCOORD_1' in A else None))
      for c in n.get('children',[]):go(c,T)
    ch={c for n in J['nodes'] for c in n.get('children',[])}
    for i,n in enumerate(J['nodes']):
      if root is None and i not in ch:go(i,np.eye(4))
      elif root is not None and n.get('name')==root:go(i,np.eye(4))
    return out
def split(pr,tol=6e-5):
  # 一个网格按相连的点分成一件一件
  P,I=pr['P'],pr['I'];t=cKDTree(P);e=t.query_pairs(tol,output_type='ndarray')
  a=np.concatenate([I[:,0],I[:,1],e[:,0]]);b=np.concatenate([I[:,1],I[:,2],e[:,1]])
  _,l=connected_components(coo_matrix((np.ones(len(a)),(a,b)),(len(P),)*2),directed=False)
  L=l[I[:,0]];out=[]
  for k in np.unique(L):out.append(I[L==k])
  return out
class Part:pass
def bycol(pr,S):   # 连在一起、但是涂了两三种整块颜色的（舱身、窗带、舱顶边）：照颜色分开画
  for I in S:
    if pr['C'] is not None and len(I)>3:
      u,k=np.unique(pr['C'][I][:,:,:3].mean(1).round(3),axis=0,return_inverse=True);k=k.ravel()
      if 1<len(u)<=5 and np.bincount(k).min()>1:
        for j in range(len(u)):yield I[k==j]
        continue
    yield I
def parts(prims,tol=6e-5):
  out=[]
  for q,pr in enumerate(prims):
    for I in bycol(pr,split(pr,tol)):
      p=Part();p.q=q;p.node=pr['node'];p.mat=pr['mat'];p.mi=pr['mi'];p.I=I;p.V=pr['P'][np.unique(I)];p.lo=p.V.min(0);p.hi=p.V.max(0);p.size=p.hi-p.lo;p.c=(p.lo+p.hi)/2;p.pr=pr
      p.col=pr['C'][np.unique(I)][:,:3] if pr['C'] is not None else None;out.append(p)
  return out
def solid(T):  # 每条边都有两个面才算闭合
  return True
AX='XYZ'
def rbox(D,H,r):  # 到圆角长方形边线的距离
  q=np.abs(D)-(H-r);return np.hypot(np.maximum(q[:,0],0),np.maximum(q[:,1],0))+np.minimum(np.maximum(q[:,0],q[:,1]),0)-r
def shape(p):
  # 判断是哪种形状，给出能照着做的数（毫米）
  V=p.V;mm=lambda x:round(float(x)*1000,1)
  T=p.pr['P'][p.I];area=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1).sum()/2;best=None
  for a in np.argsort(-p.size):        # 方块、方板、方框：沿一个方向推出来，四角可以是圆的
    h=V[:,a];lo,hi=p.lo[a],p.hi[a];o=[i for i in range(3) if i!=a];D=V[:,o]-p.c[o];H=p.size[o]/2
    if H.min()<2e-4:continue
    t0=np.abs(np.abs(D[:,1])-H[1])<1e-4;t1=np.abs(np.abs(D[:,0])-H[0])<1e-4
    if not(t0.any() and t1.any()):continue
    ra=H[0]-np.abs(D[t0,0]).max();rb=H[1]-np.abs(D[t1,1]).max()
    if abs(ra-rb)>1.5e-3 or ra>.9*H.min():continue
    ra=max(ra,0);c=sum(((D[:,0]*i>H[0]-ra-1e-3)&(D[:,1]*j>H[1]-ra-1e-3)).any() for i in(-1,1) for j in(-1,1))
    if c<4:continue
    L=hi-lo;sd=rbox(D,H,ra);cap=(h-lo<1e-4)|(hi-h<1e-4);bev=(sd>-.012)&((h-lo<.012)|(hi-h<.012))
    full=2*(4*H[0]*H[1]-.858*ra*ra)+(4*H.sum()-1.717*ra)*L
    if ((np.abs(sd)<2.5e-4)|cap|bev).all() and (.9*full<area<1.03*full or L<3e-4):
      if best is None or ra>best[0]+5e-4:best=(ra,dict(形='方块' if L>3e-4 else '薄片',推的方向=AX[a],角圆=mm(ra)))
    elif cap.all() and L<.6*min(p.size[o]) :
      # 方框：里外两圈
      inn=sd<-5e-4
      if inn.sum()>=4:
        h2=np.abs(D[inn]).max(0)
        if (np.abs(sd[~inn])<2.5e-4).all():best=best or (ra,dict(形='方框',推的方向=AX[a],角圆=mm(ra),里面开口=[mm(x*2) for x in h2],边宽=[mm(x) for x in H-h2]))
  if best:return best[1]
  for a in (1,2,0):
    o=[i for i in range(3) if i!=a];D=V[:,o]-p.c[o]
    if abs(p.size[o[0]]-p.size[o[1]])>max(4e-4,.14*p.size[o].max()):continue
    R=np.hypot(D[:,0],D[:,1]);h=V[:,a];k=np.argsort(h,kind='stable');h,R2,Dk=h[k],R[k],D[k];g=np.cumsum(np.r_[0,np.diff(h)>8e-5]);ok=True;prof=[];q=Dk[R2>.5*R2.max()];na=len(np.unique(np.round(np.arctan2(q[:,1],q[:,0]),2)))
    for i in range(g[-1]+1):
      s=np.sort(R2[g==i]);b=np.cumsum(np.r_[0,np.diff(s)>max(3e-4,.012*s.max())])
      for w in range(b[-1]+1):
        q=s[b==w];rr=q.mean();n=len(q)
        if rr>1e-3 and (n<min(5,na) or n<.5*na or q[-1]-q[0]>max(5e-4,.03*rr)):ok=False;break
        prof.append((h[g==i].mean(),rr))
      if not ok:break
    if ok and 2<=len(prof)<400 and na>=4 and (na==6 or abs(p.size[o[0]]-p.size[o[1]])<=max(4e-4,.021*p.size[o].max())):
      H_=prof[-1][0];e_=[x for x in prof if x[0]>H_-1e-6];prof=[x for x in prof if x[0]<=H_-1e-6]+e_[::-1]
      if 1:return dict(形='旋转体',轴=AX[a],边数=int(na),中=[mm(x) for x in p.c[o]],剖线=[[mm(x),mm(r)] for x,r in prof])
  a=int(np.argmin(p.size));h=V[:,a]
  if (((h-p.lo[a]<.012)|(p.hi[a]-h<.012)).all() and p.size[a]<.4*np.sort(p.size)[1]):
    o=[i for i in range(3) if i!=a];D=V[:,o];an=np.arctan2(*(D-p.c[o]).T[::-1]);r=np.hypot(*(D-p.c[o]).T);pts=[]
    for t in np.arange(-180,180,10):
      k=np.abs((np.degrees(an)-t+180)%360-180)<6
      if k.any():j=np.where(k)[0][np.argmax(r[k])];pts.append([mm(x) for x in D[j]])
    return dict(形='板',厚向=AX[a],外线=pts)
  a=int(np.argmax(p.size));lo,hi=p.lo[a],p.hi[a];o=[i for i in range(3) if i!=a];st=[];T=p.pr['P'][p.I]
  for f in np.linspace(.02,.98,9):
    h=lo+(hi-lo)*f;q=cut(T,a,h)
    if len(q):q=q.reshape(-1,2);A,B=q.min(0),q.max(0);st.append([mm(h)]+[mm(x) for x in (A+B)/2]+[mm(x) for x in B-A])
  return dict(形='弯的',长向=AX[a],各处=st)
def cut(T,a,h,o=None):
  # 三角和平面相交的线段
  o=o or [i for i in range(3) if i!=a];h=h+1.3e-6;d=T[:,:,a]-h;s=d>0;k=s.sum(1);m=(k==1)|(k==2)
  if not m.any():return np.zeros((0,2,2))
  T,d,s=T[m],d[m],s[m];seg=[]
  E=[(0,1),(1,2),(2,0)];pts=np.zeros((len(T),3,len(o)));has=np.zeros((len(T),3),bool)
  for i,(x,y) in enumerate(E):
    w=s[:,x]!=s[:,y];f=np.where(w,d[:,x]/np.where(w,d[:,x]-d[:,y],1),0)[:,None];pts[:,i]=(T[:,x]+(T[:,y]-T[:,x])*f)[:,o];has[:,i]=w
  i=np.argsort(~has,1,kind='stable')[:,:2];return pts[np.arange(len(T))[:,None],i]
VIEWS=dict(前=((1,0,0),(0,1,0),(0,0,1)),后=((-1,0,0),(0,1,0),(0,0,-1)),右=((0,0,-1),(0,1,0),(1,0,0)),左=((0,0,1),(0,1,0),(-1,0,0)),上=((1,0,0),(0,0,-1),(0,1,0)),下=((1,0,0),(0,0,1),(0,-1,0)))
SS=2
def shade(N,V,col):
  L=np.array([.35,.62,.70]);L/=np.linalg.norm(L);l=np.clip(N@L,-1,1);return np.clip(col*(.80+.24*l)[...,None],0,1)
def render(ps,view,S,box,cutd=None,hatch=True,line=True,flat=False):
  gl=[i for i,p in enumerate(ps) if getattr(p,'glass',0)]
  if gl and len(gl)<len(ps):
    from PIL import Image
    a,ia=_render([p for p in ps if not getattr(p,'glass',0)],view,S,box,cutd,hatch,line,flat);b,ib=_render(ps,view,S,box,cutd,hatch,line,flat)
    A,B=np.asarray(a,float),np.asarray(b,float);m=np.isin(ib,gl);k=np.array([p.glass if getattr(p,'glass',0) else 1 for p in ps]+[1.])[ib][...,None];C=np.where(m[...,None],A*(1-k)+B*k,B)
    op=np.array([i for i in range(len(ps)) if i not in gl]+[-1]);return Image.fromarray(C.astype(np.uint8)),np.where(m&(ia>=0),op[ia],ib)
  return _render(ps,view,S,box,cutd,hatch,line,flat)
def _render(ps,view,S,box,cutd=None,hatch=True,line=True,flat=False):
  # ps 零件；S 像素每米；box=(r0,r1,u0,u1) 画面范围（米，右、上）；cutd 剖面位置（沿视线的坐标），切掉前面的
  R,U,W=[np.array(x,float) for x in VIEWS[view]];k=S*SS;r0,r1,u0,u1=box;w,h=int(round((r1-r0)*k)),int(round((u1-u0)*k));w-=w%SS;h-=h%SS
  T=[];NN=[];pid=[];
  for i,p in enumerate(ps):
    t=p.pr['P'][p.I];T.append(t);n=p.pr['N'][p.I] if p.pr['N'] is not None else np.repeat(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,None],3,1);NN.append(n);pid.append(np.full(len(t),i))
  T=np.concatenate(T);NN=np.concatenate(NN);pid=np.concatenate(pid)
  Q=np.stack([(T@R-r0)*k,(u1-T@U)*k,T@W],-1).astype(np.float32);Q=np.ascontiguousarray(Q)
  zb=np.full(w*h,-1e9,np.float32);ib=np.full(w*h,-1,np.int32);ub=np.zeros(w*h,np.float32);vb=np.zeros(w*h,np.float32);f=lambda x:x.ctypes.data_as(ctypes.c_void_p)
  _C.ras(f(Q),len(Q),w,h,ctypes.c_float(1e9 if cutd is None else cutd),f(zb),f(ib),f(ub),f(vb))
  m=ib>=0;im=np.ones((w*h,3))*np.array([250,248,242])/255.;al=np.zeros(w*h,bool);al[m]=1
  ii=ib[m];u,v=ub[m][:,None],vb[m][:,None];n=NN[ii,0]*(1-u-v)+NN[ii,1]*u+NN[ii,2]*v;n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
  n*=np.where((n@W)<0,-1,1)[:,None];nv=np.stack([n@R,n@U,n@W],1)
  P=np.array([p.rgb for p in ps]) ;c=P[pid[ii]]
  im[m]=shade(nv,None,c)
  im=im.reshape(h,w,3);z=zb.reshape(h,w);idp=np.where(ib>=0,pid[np.maximum(ib,0)],-1).reshape(h,w)
  if line:  # 零件之间和前后差很多的地方画一条细线
    e=np.zeros((h,w),bool);th=.006+2.5/k
    for ax in(0,1):
      a=[slice(None)]*2;b=[slice(None)]*2;a[ax]=slice(1,None);b[ax]=slice(None,-1);a,b=tuple(a),tuple(b)
      d=(np.abs(np.clip(z[a],-99,99)-np.clip(z[b],-99,99))>th)|(idp[a]!=idp[b])&(np.abs(z[a]-z[b])>1.2e-3);e[b]|=d
    im[e]=im[e]*.42
  if flat:im[:]=np.array([250,248,242])/255.
  if cutd is not None:
    a=int(np.argmax(np.abs(W)));sg=W[a];H=cutd*sg;order=sorted(range(len(ps)),key=lambda i:-np.prod(ps[i].size+1e-4))
    yy,xx=np.mgrid[0:h,0:w]
    for i in order:
      p=ps[i]
      if not(p.lo[a]<H<p.hi[a]):continue
      t=p.pr['P'][p.I];s=cut(t,a,H,[0,1,2]);  # 3D 点
      if not len(s):continue
      X=(s@R-r0)*k;Y=(u1-s@U)*k;dd=np.zeros((h,w+1),np.int32)
      # 每一行找交点，两两成对填满
      y0,y1=Y.min(1),Y.max(1);n0=np.clip(np.ceil(y0-.5),0,h).astype(int);n1=np.clip(np.ceil(y1-.5),0,h).astype(int);cnt=np.maximum(n1-n0,0);j=np.repeat(np.arange(len(s)),cnt)
      if len(j):
        row=n0[j]+(np.arange(len(j))-np.repeat(np.cumsum(cnt)-cnt,cnt));fr=(row+.5-Y[j,0])/(Y[j,1]-Y[j,0]);x=X[j,0]+(X[j,1]-X[j,0])*fr
        q=np.lexsort((x,row));row,x=row[q],x[q]
        # 去掉重复的交点
        keep=np.r_[True,~((np.diff(row)==0)&(np.diff(x)<1e-3))];row,x=row[keep],x[keep]
        c0=np.bincount(row,minlength=h);start=np.cumsum(c0)-c0;idx=np.arange(len(row))-start[row];ev=(c0[row]%2==0);A=ev&(idx%2==0);B=ev&(idx%2==1)
        xa=np.clip(np.round(x),0,w).astype(int);np.add.at(dd,(row[A],xa[A]),1);np.add.at(dd,(row[B],xa[B]),-1);M=np.cumsum(dd,1)[:,:w]>0
        if M.any() and (closed(s) or SOLID.search(getattr(p,'name',''))):
          base=np.clip(p.rgb*.55+np.array([.95,.90,.84])*.45,0,1);im[M]=base
          if hatch:hh=M&(((xx+yy)//SS)%18<1);im[hh]=p.rgb*.55
      # 切口的线
      from PIL import Image,ImageDraw
      ln=Image.new('L',(w,h));dr=ImageDraw.Draw(ln);[dr.line([X[q,0],Y[q,0],X[q,1],Y[q,1]],fill=255,width=SS+1) for q in range(len(s))];E=np.array(ln)>0;im[E]=np.array([.16,.14,.13])
  from PIL import Image
  g=Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).resize((w//SS,h//SS),Image.BOX);return g,idp[::SS,::SS]
SOLID=re.compile('柱|脚|箍|臂|杆|细圈|尖顶|灯筒托|绳|石|楔|木钉|陶|实心')
def closed(s):  # 切出来的线有没有接成圈
  q=np.round(s.reshape(-1,3)/4e-5).astype(int)
  d=np.linalg.norm(s[:,0]-s[:,1],axis=1)>1e-7;q=np.round(s[d].reshape(-1,3)/4e-5).astype(int)
  t=cKDTree(q);l=connected_components(t.sparse_distance_matrix(t,2.1)>0,directed=False)[1] if len(q)<6000 else np.unique(q,axis=0,return_inverse=True)[1].ravel()
  return (np.bincount(l)%2==0).all()
def cutbox(ps,a,h):   # 一刀切到的范围
  t=[cut(p.pr['P'][p.I],a,h,[0,1,2]).reshape(-1,3) for p in ps];t=np.concatenate([x for x in t if len(x)]);return t.min(0),t.max(0)
def group(ps,key=None,tol=.0015):
  # 一样的零件算一种：材质一样、三边大小一样
  G=[]
  for p in ps:
    s=p.size if key is None else key(p)
    for g in G:
      if g[0].mat==p.mat and g[0].name==p.name and np.abs(np.sort(g[0].size)-np.sort(p.size)).max()<tol and abs(len(g[0].I)-len(p.I))<=max(2,.1*len(p.I)):g.append(p);break
    else:G.append([p])
  return G
def merge(prims,key):   # 同一组的网格接在一起再分件（平滑面和平面在文件里是分开存的）
  G={}
  for p in prims:G.setdefault(key(p),[]).append(p)
  out=[]
  for k,g in G.items():
    q=dict(g[0]);n=0;I=[]
    for p in g:I.append(p['I']+n);n+=len(p['P'])
    q['I']=np.concatenate(I)
    for f in('P','N','C','UV','UV2'):q[f]=np.concatenate([p[f] for p in g]) if all(p[f] is not None for p in g) else None
    out.append(q)
  return out
def srgb(c):c=np.clip(np.asarray(c,float),0,1);return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
def hexc(c):return '#%02x%02x%02x'%tuple(int(round(x*255)) for x in c)

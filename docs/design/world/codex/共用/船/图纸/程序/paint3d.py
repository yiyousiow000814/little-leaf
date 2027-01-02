# 带木纹、颜色、太阳和影子的透视图（照 程序/boat.gdshader 的光；不是 Godot 拍的）
import ctypes,io,numpy as np
from fixlook import G
from PIL import Image
_C=ctypes.CDLL('./ras.so');fp=lambda x:x.ctypes.data_as(ctypes.c_void_p);KIND=dict(paint=0,wood=1,cloth=2,metal=3,rubber=4,glass=5,light=6)
s2l=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
l2s=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,1e-9,None)**(1/2.4)-.055)
unit=lambda v:np.asarray(v,float)/np.linalg.norm(v)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def _h(p):p=np.mod(p*.1031,1);p=p+(p*(p[...,[2,1,0]]+31.32)).sum(-1,keepdims=True);return np.mod((p[...,0]+p[...,1])*p[...,2],1)
def noise(p):
  i=np.floor(p);f=p-i;f=f*f*(3-2*f);o=0
  for a in(0,1):
    for b in(0,1):
      for c in(0,1):o=o+_h(i+[a,b,c])*np.where(a,f[...,0],1-f[...,0])*np.where(b,f[...,1],1-f[...,1])*np.where(c,f[...,2],1-f[...,2])
  return o
class S:
  def __init__(s,f,lod='近',hide=()):
    g=G(f);s.tex=[s2l(np.asarray(Image.open(io.BytesIO(x)).convert('RGB'),float)/255) for x in g.im];P=[];N=[];C=[];U=[];M=[];s.mat=[]
    for m in g.j['materials']:
      r=m.get('pbrMetallicRoughness',{});t=r.get('baseColorTexture');s.mat.append((KIND.get(m.get('name'),0),np.array(r.get('baseColorFactor',[1]*4)[:3]),g.j['textures'][t['index']]['source'] if t else -1))
    for l,i,nm,t in g.nodes():
      if l!=lod or nm in hide:continue
      m=g.j['nodes'][i]['mesh']
      for p,q in zip(g.j['meshes'][m]['primitives'],g.M[m]):
        T=g.T(q);P.append(q['POSITION'][0][T]+t);N.append(q['NORMAL'][0][T]);n=len(q['POSITION'][0]);c=q['COLOR_0'][0].astype(float) if 'COLOR_0' in q else np.ones((n,4))
        if c.max()>2:c/=65535. if c.max()>255 else 255.
        C.append(c[:,:3][T]);U.append(q['TEXCOORD_0'][0][T] if 'TEXCOORD_0' in q else np.zeros((len(T),3,2)));M.append(np.full(len(T),p['material']))
    s.P,s.N,s.C,s.U,s.M=[np.concatenate(x).astype(float) if x is not M else np.concatenate(x) for x in(P,N,C,U,M)]
def split(s):   # 玻璃分出来，后面半透明地盖上去（GLASS）
  import copy;k=np.isin(s.M,[j for j,m in enumerate(s.mat) if m[0]==5]);a,b=copy.copy(s),copy.copy(s)
  for o,m in((a,~k),(b,k)):o.P,o.N,o.C,o.U,o.M=s.P[m],s.N[m],s.C[m],s.U[m],s.M[m]
  return a,b if k.any() else None
def ras(Q,w,h):
  Q=np.ascontiguousarray(Q.astype(np.float32));zb=np.full(w*h,-1e9,np.float32);ib=np.full(w*h,-1,np.int32);ub=np.zeros(w*h,np.float32);vb=np.zeros(w*h,np.float32)
  _C.ras(fp(Q),len(Q),w,h,ctypes.c_float(1e9),fp(zb),fp(ib),fp(ub),fp(vb));return zb,ib,ub,vb
def ortho(P,d,res):   # 从 d 方向看的深度
  d=unit(d);r=unit(np.cross(d,[0,1,0] if abs(d[1])<.95 else [1,0,0]));u=np.cross(r,d);a=P.reshape(-1,3);lo=np.array([(a@r).min(),(a@u).min()])-.05;hi=np.array([(a@r).max(),(a@u).max()])+.05;k=res/(hi-lo).max();w,h=[int(x)+2 for x in(hi-lo)*k]
  zb=ras(np.stack([(P@r-lo[0])*k,(P@u-lo[1])*k,P@d],-1),w,h)[0].reshape(h,w);return r,u,d,lo,k,zb
def lit(X,N,sh,bias,soft=1):
  r,u,d,lo,k,zb=sh;x=(X@r-lo[0])*k;y=(X@u-lo[1])*k;z=X@d+max(bias,2.2/k);o=0;c=0;h,w=zb.shape
  for i in range(-soft,soft+1):
    for j in range(-soft,soft+1):o=o+(zb[np.clip((y+j).astype(int),0,h-1),np.clip((x+i).astype(int),0,w-1)]<=z);c+=1
  return o/c
def cam(eye,to,fov,w,h):
  eye=np.array(eye,float);f=unit(np.array(to,float)-eye);r=unit(np.cross(f,[0,1,0]));u=np.cross(r,f);k=h/2/np.tan(np.radians(fov)/2);return eye,f,r,u,k,w,h
FRONT=False   # 真：背面不画，跟游戏共用的材质一样
def view(s,c,clipw=False):
  eye,f,r,u,k,w,h=c;V=s.P-eye;z=V@f;ok=(z>.05).all(1)
  if clipw:ok&=(s.P[...,1]>-.02).any(1)
  if FRONT:
    n=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);ok&=(n*V[:,0]).sum(1)<0
  ix=np.where(ok)[0];V=V[ix];z=z[ix];q=np.stack([w/2+V@r/z*k,h/2-V@u/z*k,1/z],-1);zb,ib,ub,vb=ras(q,w,h);m=ib>=0;i=ib[m];a=np.stack([1-ub[m]-vb[m],ub[m],vb[m]],1)/z[i];a/=a.sum(1,keepdims=True);return m,ix[i],a
def shade(s,i,a,eye,sun,shs,aos,flip=False):
  I=lambda A:(A[i]*a[...,None]).sum(1)
  X=I(s.P);N=I(s.N);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9;E=eye-X;E/=np.linalg.norm(E,axis=1,keepdims=True);N*=np.where((N*E).sum(1)<0,-1,1)[:,None];c=I(s.C);U=I(s.U);mt=s.M[i];kd=np.zeros(len(i),int)
  for k,(kk,t,tx) in enumerate(s.mat):
    m=mt==k
    if not m.any():continue
    kd[m]=kk;c[m]*=t
    if tx>=0:
      T=s.tex[tx];h,w=T.shape[:2];x=np.mod(U[m,0],1)*w-.5;y=np.mod(U[m,1],1)*h-.5;x0=np.floor(x).astype(int);y0=np.floor(y).astype(int);fx,fy=(x-x0)[:,None],(y-y0)[:,None];g=lambda yy,xx:T[yy%h,xx%w];c[m]*=(g(y0,x0)*(1-fx)+g(y0,x0+1)*fx)*(1-fy)+(g(y0+1,x0)*(1-fx)+g(y0+1,x0+1)*fx)*fy
  na=noise(X*2.3)-.5;nb=noise(X*[9.,26.,26.])-.5;ng=noise(X*[3.,60.,60.])-.5
  c*=np.select([kd==0,kd==1],[1+.09*na+.05*nb,1+.16*na+.2*ng],1+.12*na)[:,None]
  wet=1-sm(.03,.10+.05*na,X[:,1]);c*=(1-.28*wet*(1-abs(N[:,1])))[:,None]
  l=N@sun;t=np.where(np.isin(kd,(0,3,5)),sm(.10,.34,l)*(.9+.1*sm(.58,.66,l)),sm(-.02,.62,l));sh=lit(X+N*.012,N,shs,.02,1)
  ao=0;wt=0
  for o in aos:
    k=np.clip(N@o[2],0,1);ao=ao+k*lit(X+N*.015,N,o,.02,0);wt=wt+k
  ao=ao/np.maximum(wt,.2);up=N[:,1]*.5+.5;amb=np.array([.42,.47,.60])*(.55+.45*up)[:,None]+np.array([.16,.17,.12])*(1-up)[:,None]
  L=amb*(.25+.75*ao)[:,None]+np.array([1.0,.93,.80])*(t*sh*.98)[:,None];hv=sun+E;hv/=np.linalg.norm(hv,axis=1,keepdims=True);nh=np.clip((N*hv).sum(1),0,1)
  c=c*L*1.08+(np.where(kd==3,sm(.93,1,nh)*.25,sm(.93,1,nh)*.03)*sh*t)[:,None];c[kd==6]=np.clip(c[kd==6]*1.4,0,1);return c,X
SUN=unit([.55,.75,.62]);_cache={}
def light(s):
  rng=np.random.default_rng(3);D=[]
  for k in range(26):y=(k+.5)/26;a=k*2.399963;D.append([np.sqrt(1-y*y)*np.cos(a),y*.98-.06,np.sqrt(1-y*y)*np.sin(a)])
  return SUN,ortho(s.P,SUN,2600),[ortho(s.P,d,700) for d in D]
def chop(s,eye,to):   # 镜头后面伸过来的大三角：切小，不然整块不见
  import copy;f=unit(np.array(to,float)-np.array(eye,float));s=copy.copy(s)
  for _ in range(7):
    z=(s.P-np.array(eye,float))@f;E=np.linalg.norm(s.P-np.roll(s.P,1,1),axis=2).max(1);m=(z<.05).any(1)&(z>.05).any(1)&(E>.25)
    if not m.any():break
    def q(A):
      a=A[m];b=(a+np.roll(a,-1,1))/2;return np.concatenate([A[~m],np.stack([a[:,0],b[:,0],b[:,2]],1),np.stack([b[:,0],a[:,1],b[:,1]],1),np.stack([b[:,2],b[:,1],a[:,2]],1),b])
    M=np.concatenate([s.M[~m]]+[s.M[m]]*4);s.P,s.N,s.C,s.U=[q(A) for A in(s.P,s.N,s.C,s.U)];s.M=M
  return s
def picture(s,eye,to,fov=28,w=900,h=640,scene='湖',ss=2,li=None):
  li=li or light(split(s)[0]);s,gs=split(chop(s,eye,to));W,H=w*ss,h*ss;c=cam(eye,to,fov,W,H);eye,f,r,u,k=c[:5];yy,xx=np.mgrid[0:H,0:W];D=f+((xx+.5-W/2)/k)[...,None]*r-((yy+.5-H/2)/k)[...,None]*u;D/=np.linalg.norm(D,axis=2,keepdims=True)
  def sky(D,blur=0):
    e=D[...,1];az=np.arctan2(D[...,2],D[...,0]);c=s2l(np.array([.80,.89,.96]))*(1-sm(0,.5,e))[...,None]+s2l(np.array([.42,.66,.90]))*sm(0,.5,e)[...,None];n=noise(np.stack([az*9,e*14,e*0+3],-1));top=.085+.03*n
    tr=s2l(np.array([.86,.62,.74])) if scene=='樱花' else s2l(np.array([.47,.63,.34]));tt=tr*(.72+.5*noise(np.stack([az*40,e*60,e*0],-1)))[...,None];m=sm(top+.012+blur,top-.012-blur,e)[...,None];c=c*(1-m)+tt*m
    gr=s2l(np.array([.55,.72,.35]));m=sm(.03+blur,.022-blur,e)[...,None];c=c*(1-m)+gr*m;m=sm(.007+blur,.003-blur,e)[...,None];return c*(1-m)+s2l(np.array([.78,.70,.55]))*m
  im=sky(D).reshape(-1,3)
  wm=(D[...,1]<-1e-4);t=np.where(wm,-eye[1]/np.minimum(D[...,1],-1e-4),0);Xw=eye+D*t[...,None]
  c2=cam(eye*[1,-1,1],np.array(to,float)*[1,-1,1],fov,W,H);e2=c2[0];   # 倒影：把船翻下去看
  m2,i2,a2=view(s,(eye*[1,-1,1],f*[1,-1,1],r*[1,-1,1],u*[1,-1,1],-k*-1,W,H),True);col,X2=shade(s,i2,a2,eye*[1,-1,1],*li);rf=sky(D*[1,-1,1],.01).reshape(-1,3);mm=np.where(m2)[0];ab=X2[:,1]>-.01;rf[mm[ab]]=col[ab];rf=rf.reshape(H,W,3)
  wob=noise(np.stack([Xw[...,0]*1.4,Xw[...,2]*5,Xw[...,0]*0],-1))-.5;wob2=noise(np.stack([Xw[...,0]*4,Xw[...,2]*13,Xw[...,0]*0+7],-1))-.5;dy=np.clip(yy+((wob*26+wob2*9)*ss*H/1300/np.maximum(t,2)*6).astype(int),0,H-1);dx=np.clip(xx+(wob*16*ss/np.maximum(t,2)*4).astype(int),0,W-1);rf=rf[dy,dx]
  fr=(.34+.5*(1-np.clip(-D[...,1],0,1))**3)[...,None];deep=s2l(np.array([.25,.47,.52]));sl=lit(Xw.reshape(-1,3),None,li[1],.02,1).reshape(H,W,1);wa=rf*fr+deep*(1-fr)*(.62+.38*sl)*(1+.10*wob)[...,None];im=np.where(wm.reshape(-1,1),wa.reshape(-1,3),im)
  m,i,a=view(s,c);col,X=shade(s,i,a,eye,*li);q=np.where(m)[0];uw=X[:,1]<0;tc=wa.reshape(-1,3)[q];g=np.clip(-X[:,1]/.5,0,1)[:,None]*.35+.62;im[q]=np.where(uw[:,None],tc*g+col*(1-g),col)
  # 零件边上细细一条深线
  Z=np.full(W*H,1e3);Z[q]=np.linalg.norm(X-eye,axis=1);Z=Z.reshape(H,W);e=np.zeros((H,W));
  for ax in(0,1):d=np.abs(np.diff(Z,axis=ax));d=np.pad(d,[(0,1) if k==ax else (0,0) for k in(0,1)]);e=np.maximum(e,sm(.02,.05,d))
  if gs is not None:   # 玻璃：35% 白，斜着看反一点天空
    mg,ig,ag=view(gs,c);cg,Xg=shade(gs,ig,ag,eye,*li);qg=np.where(mg)[0];dg=np.linalg.norm(Xg-eye,axis=1);o=dg<Z.reshape(-1)[qg]+.002;qg,cg,ig,ag=qg[o],cg[o],ig[o],ag[o];Ng=(gs.N[ig]*ag[...,None]).sum(1);Ng/=np.linalg.norm(Ng,axis=1,keepdims=True)+1e-9;Dg=D.reshape(-1,3)[qg];fz=.06+.45*(1-np.clip(np.abs((Ng*Dg).sum(1)),0,1))**4;Rg=Dg-2*(Dg*Ng).sum(1)[:,None]*Ng;im[qg]=im[qg]*(1-.35)+cg*.35;im[qg]=im[qg]*(1-fz[:,None])+sky(Rg[None])[0]*fz[:,None]
  im=im.reshape(H,W,3)*(1-.35*e)[...,None];im=l2s(np.clip(im,0,1));return Image.fromarray((im*255).astype(np.uint8)).resize((w,h),Image.LANCZOS)

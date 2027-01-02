"""共用的小工具：把东西放到沿线的位置上。T.k = -1 左洞、+1 右洞"""
from lay import *
from mk import *
import mk,triangle as TR
up=np.array([0,1.,0]);jr=np.random.default_rng(7)
SAND=cfg.Q.get('沙',False);GM='沙地' if SAND else '草地'          # 沙漠红岩：地面是沙，不盖草
C=dict(石=['#c6c0ae','#bdb7a5','#cfc9b8','#b7b1a0','#c9c2ae'],压顶='#d6d0bf',墙板='#e9e0ca',腰线='#6f8f72',墙脚='#a9a08f',拱顶='#e4dfd2',石圈='#e2dccd',柏油='#8b898a',水沟='#b3ab9a',路缘='#cfc3a6',走道='#c8bea9',标线='#f3eee0',铁='#4b5a55',灯槽='#a7aea4',栏杆='#6f8f72',箅子='#77746d',消防='#b9483a',电话='#2f7f76',反光='#f0a93a',灰缝='#a39a8a',草='#83aa58',土='#b5aa92',玻璃='#b9d0cc',白='#ece6d8',护墙='#dcd6c8',逃生='#2f8a5f')
if SAND:C['草']='#d3a878'
class T:k=-1;n='左'          # 现在做哪个洞
NC=max(4,int(round(LEN/48)));CH=lambda s:min(NC-1,max(0,int(s//(LEN/NC))))
COL=[]
RIN=lambda e:TCU-RI if e==-T.k else RO-TCU          # 洞中线到路边：里边 5.35、外边 4.85
def X3(s,x,h):          # x：离这个洞的中线多远（右正）
    s=np.asarray(s,float);c,n,_=at(s);x=np.asarray(x,float)+T.k*TCU;p=c[...,:2]+n*x[...,None];return np.stack([p[...,0]-OX,c[...,2]+np.asarray(h,float),p[...,1]-OZ],-1)
def Y3(s,x,h):          # x：离高速中线（右正）
    s=np.asarray(s,float);c,n,_=at(s);x=np.asarray(x,float);p=c[...,:2]+n*x[...,None];return np.stack([p[...,0]-OX,c[...,2]+np.asarray(h,float),p[...,1]-OZ],-1)
at_=lambda s,x,h:X3(np.array([float(s)]),np.array([float(x)]),np.array([float(h)]))[0]
yt_=lambda s,x,h:Y3(np.array([float(s)]),np.array([float(x)]),np.array([float(h)]))[0]
def frame(s):
    a,b=at_(s-.5,0,0),at_(s+.5,0,0);t=b-a;t[1]=0;t/=np.linalg.norm(t);return t,np.array([-t[2],0,t[0]])
def slope(s):return (at(s+.5)[0][2]-at(s-.5)[0][2])
def put(ob,mat,V,F,uv,col,nd,smooth=False,N=None):
    V=np.asarray(V,float);F=np.asarray(F,int);nn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);d=np.broadcast_to(np.asarray(nd,float),nn.shape);f=(nn*d).sum(1)<0;F=F.copy();F[f]=F[f][:,::-1];add(ob,mat,V,F,uv,col,smooth,N)
def quad(ob,mat,V,col,nd,uv=None):put(ob,mat,V,[(0,1,2),(0,2,3)],uv,col,nd)
def D3_(a):return np.stack([a[:,0],0*a[:,0],a[:,1]],-1)
def strip(ob,mat,prof,s,col,nd,uv0=0.,smooth=False,hole=None,coll=False,uvx=False,f3=None,nc=True):
    """沿线扫一条：prof 是 (右边多远, 高)；nd 是断面里朝哪边 (右, 上)；hole(s,x,h) 为真就留空"""
    f3=f3 or X3;prof=np.asarray(prof,float);m=len(prof);n=len(s);V=f3(np.repeat(s,m),np.tile(prof[:,0],n),np.tile(prof[:,1],n));q=uv0+np.r_[0,np.cumsum(np.hypot(*np.diff(prof,axis=0).T))]
    if uvx=='h':q=prof[:,1]
    elif uvx:q=prof[:,0]
    U=np.c_[np.repeat(s,m),np.tile(q,n)];_,nr,_=at(s);i,j=np.meshgrid(np.arange(n-1),np.arange(m-1),indexing='ij');i,j=i.ravel(),j.ravel()
    if hole is not None:k=~hole((s[i]+s[i+1])/2,(prof[j,0]+prof[j+1,0])/2,(prof[j,1]+prof[j+1,1])/2);i,j=i[k],j[k]
    a=i*m+j;F=np.r_[np.c_[a,a+m+1,a+1],np.c_[a,a+m,a+m+1]];nd=np.asarray(nd,float)
    if nd.ndim==1:nd=np.tile(nd,(m-1,1))
    j2=np.r_[j,j];i2=np.r_[i,i];D=D3_(nr[i2])*nd[j2,0:1]+up*nd[j2,1:2];c_=hexs(col) if isinstance(col,str) else col
    if nc:
        ck=np.clip(s[i2]//(LEN/NC),0,NC-1).astype(int)
        for k in range(NC):
            b=ck==k
            if b.any():put(f'{ob}{T.n}_{k+1}',mat,V,F[b],U,c_,D[b],smooth)
    else:put(ob,mat,V,F,U,c_,D,smooth)
    if coll:COL.append(V[F].reshape(-1,3))
    return V
def slab(ob,mat,a,b,x0,x1,h0,h1,col,bev=.012):
    z=np.array([(s,x,h) for s,x,h in [(a,x0,h0),(b,x0,h0),(b,x1,h0),(a,x1,h0),(a,x0,h1-bev),(b,x0,h1-bev),(b,x1,h1-bev),(a,x1,h1-bev),(a+bev,x0+bev,h1),(b-bev,x0+bev,h1),(b-bev,x1-bev,h1),(a+bev,x1-bev,h1)]]);V=X3(z[:,0],z[:,1],z[:,2]);ct=V.mean(0);u=jr.uniform(0,7,2);U=z[:,:2]+u;U2=np.c_[z[:,0]+z[:,1],z[:,2]]+u;nm=f'{ob}{T.n}_{CH(a)+1}'
    put(nm,mat,V,[(8,9,10),(8,10,11)],U,col,up)
    for i in range(4):
        j=(i+1)%4;e=(V[i]+V[j])/2-ct;e[1]=0;put(nm,mat,V,[(4+i,4+j,8+j),(4+i,8+j,8+i)],U2,np.minimum(np.asarray(col)*1.05,1),e+up*.3);put(nm,mat,V,[(i,j,4+j),(i,4+j,4+i)],U2,col,e)
def run(a,b,l):n=max(1,int(round((b-a)/l)));g=np.linspace(a,b,n+1);return zip(g[:-1],g[1:])
VH=lambda x:SPR+RISE*math.sqrt(max(1-(x/W)**2,0))
def ell(t,o=0.):d=np.hypot(np.cos(t)/W,np.sin(t)/RISE);return np.c_[W*np.cos(t)+o*np.cos(t)/W/d,SPR+RISE*np.sin(t)+o*np.sin(t)/RISE/d]
def arch(o=0.,z0=-.3,n=49):t=np.linspace(0,np.pi,n);return np.r_[[(W+o,z0)],ell(t,o),[(-W-o,z0)]]          # 洞口外形往外放 o
IR=hexs(C['铁']);GY=hexs('#a3aaa0')
SS=hexs('#c3c7c0')          # 不锈钢
def extr(ob,mat,rings,P,d0,d1,col,b=.003,back=True):
    """一块板，可以有洞：rings[0] 外形，后面是洞（横, 高）；P(横,高,往外)→位置；从 d0 到 d1，朝外那面倒一点角"""
    P0=lambda a,h,d:np.array(P(a,h,d),float);o=P0(0,0,1.)-P0(0,0,0.);ex=P0(1.,0,0)-P0(0,0,0.);ey=P0(0,1.,0)-P0(0,0,0.);col=np.asarray(col,float)
    R=[fix(np.array(rings[0],float))]+[fix(np.array(r,float))[::-1] for r in rings[1:]];I=[inset(r,b) for r in R]
    for g,d,n in((Polygon(I[0],I[1:]),d1,o),)+(((Polygon(R[0],R[1:]),d0,-o),) if back else ()):
        for t in sh.get_parts(sh.constrained_delaunay_triangles(g)):q=sh.get_coordinates(t)[:3];put(ob,mat,[P0(x,y,d) for x,y in q],[(0,1,2)],q,col,n)
    for r,i in zip(R,I):
        for a in range(len(r)):
            c=(a+1)%len(r);t=r[c]-r[a];L=np.hypot(*t)
            if L<1e-6:continue
            n=ex*t[1]/L-ey*t[0]/L;q=[P0(*r[a],d0),P0(*r[c],d0),P0(*r[c],d1-b),P0(*r[a],d1-b)];put(ob,mat,q,[(0,1,2),(0,2,3)],np.array([(0,d0),(L,d0),(L,d1),(0,d1)]),col*.97,n);put(ob,mat,[q[3],q[2],P0(*i[c],d1),P0(*i[a],d1)],[(0,1,2),(0,2,3)],None,np.minimum(col*1.06,1),n+o)
RC=lambda x0,x1,y0,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
Uu=lambda w0,h0,w1,h1,y=0.:[(-w1,y),(-w0,y),(-w0,h0),(w0,h0),(w0,y),(w1,y),(w1,h1),(-w1,h1)]          # 倒 U：里口半宽 w0、高 h0，外口 w1、h1


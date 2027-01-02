# 建模工具：P 位置 N 法线 C 颜色(sRGB 0-1) U 贴图坐标(米) S 石板大小；按 (件, 料) 收起来
import numpy as np,math,shapely,json,sys
from shapely.geometry import Polygon,Point,box as sbox,LineString
from shapely.ops import unary_union
rng=np.random.default_rng(411)
G={}
hexc=lambda h:np.array([int(h.lstrip('#')[i:i+2],16)/255 for i in(0,2,4)])
I4=np.eye(4)
def mv(x,y,z):m=np.eye(4);m[:3,3]=(x,y,z);return m
def rx(a):m=np.eye(4);c,s=math.cos(a),math.sin(a);m[1:3,1:3]=[[c,-s],[s,c]];return m
def ry(a):m=np.eye(4);c,s=math.cos(a),math.sin(a);m[0,0]=c;m[0,2]=s;m[2,0]=-s;m[2,2]=c;return m
def rz(a):m=np.eye(4);c,s=math.cos(a),math.sin(a);m[:2,:2]=[[c,-s],[s,c]];return m
def add(key,P,N,C,U=None,T=I4,S=None):
    """P,N: (n,3) 每三个一片；自动把绕向对到法线"""
    P=np.asarray(P,float).reshape(-1,3);N=np.broadcast_to(np.asarray(N,float),P.shape).copy();C=np.broadcast_to(np.asarray(C,float),P.shape).copy()
    if len(P)==0:return
    if U is None:
        f=np.cross(P[1::3]-P[::3],P[2::3]-P[::3]);a=np.repeat(np.abs(f).argmax(1),3)
        U=np.where((a==0)[:,None],P[:,[2,1]],np.where((a==1)[:,None],P[:,[0,2]],P[:,[0,1]]))
    P=P@T[:3,:3].T+T[:3,3];N=N@T[:3,:3].T;N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
    f=np.cross(P[1::3]-P[::3],P[2::3]-P[::3]);bad=(f*(N[::3]+N[1::3]+N[2::3])).sum(1)<0
    i=np.arange(len(P)).reshape(-1,3);i[bad]=i[bad][:,[0,2,1]];i=i.ravel()
    U=np.asarray(U,float).reshape(-1,2);S=np.zeros((len(P),2)) if S is None else np.broadcast_to(np.asarray(S,float),(len(P),2))
    G.setdefault(key,[]).append((P[i],N[i],C[i],U[i],S[i]))
def quad(key,a,b,c,d,n,col,T=I4,U=None,S=None):
    i=[0,1,2,0,2,3];P=np.array([a,b,c,d],float)[i];add(key,P,n,col,None if U is None else np.array(U,float)[i],T,S)
def _bx():
    V=[];N=[];F=[]
    idx={}
    for sx in(-1,1):
        for sy in(-1,1):
            for sz in(-1,1):
                for ax in range(3):idx[(sx,sy,sz,ax)]=len(V);V.append((sx,sy,sz,ax))
    for ax in range(3):
        a,b=[q for q in range(3) if q!=ax]
        for s in(-1,1):
            r=[]
            for sa,sb in((-1,-1),(1,-1),(1,1),(-1,1)):t=[0,0,0];t[ax]=s;t[a]=sa;t[b]=sb;r.append(idx[(*t,ax)])
            F+=[(r[0],r[1],r[2]),(r[0],r[2],r[3])]
            # 棱
    for ax in range(3):
        a,b=[q for q in range(3) if q!=ax]
        for sa in(-1,1):
            for sb in(-1,1):
                def g(s,f):t=[0,0,0];t[ax]=s;t[a]=sa;t[b]=sb;return idx[(*t,f)]
                F+=[(g(-1,a),g(1,a),g(1,b)),(g(-1,a),g(1,b),g(-1,b))]
    for sx in(-1,1):
        for sy in(-1,1):
            for sz in(-1,1):F.append(tuple(idx[(sx,sy,sz,q)] for q in range(3)))
    return np.array(V),np.array(F)
_V,_F=_bx()
def box(key,size,at,col,T=I4,bev=.012,jit=0.):
    """磨圆棱边的方块；at 是中心"""
    h=np.array(size,float)/2;b=min(bev,h.min()*.45);s=_V[:,:3];ax=_V[:,3]
    P=s*h-s*b;P[np.arange(24),ax]+=(s*b)[np.arange(24),ax]
    if jit:P=P+np.repeat(rng.normal(0,jit,(8,3)),3,0)
    N=np.zeros((24,3));N[np.arange(24),ax]=s[np.arange(24),ax]
    f=_F.ravel();p=P[f]+np.array(at,float)
    # 贴图坐标：长边当 U
    L=int(np.argmax(size));o=[q for q in range(3) if q!=L];n=N[f];k=np.where(np.abs(n[:,o[0]])>.5,o[1],o[0]);u=np.c_[P[f][:,L]+rng.uniform(0,40),P[f][np.arange(len(f)),k]+rng.uniform(0,40)]
    add(key,p,n,col,u,T)
def beam(key,a,b,w,h,col,T=I4,up=(0,1,0),bev=.01):
    a,b=np.array(a,float),np.array(b,float);d=b-a;L=np.linalg.norm(d);d/=L;u=np.array(up,float)
    if abs(d@u)>.98:u=np.array((0,0,1.)) if abs(d[2])<.9 else np.array((1.,0,0))
    s=np.cross(d,u);s/=np.linalg.norm(s);t=np.cross(s,d);M=np.eye(4);M[:3,0]=d;M[:3,1]=t;M[:3,2]=s;M[:3,3]=(a+b)/2;box(key,(L,h,w),(0,0,0),col,T@M,bev)
def tri2(poly):
    out=[]
    for g in getattr(poly,'geoms',[poly]):
        if g.geom_type!='Polygon' or g.area<1e-7:continue
        for t in shapely.constrained_delaunay_triangles(g).geoms:out.append(np.array(t.exterior.coords)[:3])
    return np.array(out).reshape(-1,2)
def grid2(poly,g,ox=0,oy=0):
    """照格子切开，软影才细"""
    if g is None:return tri2(poly)
    x0,y0,x1,y1=poly.bounds;out=[];shapely.prepare(poly)
    for i in range(math.floor((x0-ox)/g),math.ceil((x1-ox)/g)):
        for j in range(math.floor((y0-oy)/g),math.ceil((y1-oy)/g)):
            c=sbox(ox+i*g,oy+j*g,ox+i*g+g,oy+j*g+g)
            if poly.contains(c):a=np.array(c.exterior.coords);out.append(a[[0,1,2,0,2,3]])
            elif poly.intersects(c):
                t=tri2(poly.intersection(c))
                if len(t):out.append(t)
    return np.concatenate(out) if out else np.zeros((0,2))
def prism(key,poly,w0,w1,col,T=I4,bev=0.,grid=None,back=False,side=True,sidecol=None,crease=35,ucol=None):
    """(u,v) 平面里的形状，从 w0 拉到 w1（正面在 w1），正面的边磨圆 bev"""
    for g in getattr(poly,'geoms',[poly]):
        if g.geom_type!='Polygon' or g.area<1e-6:continue
        g=shapely.geometry.polygon.orient(g.simplify(1e-5));rings=[g.exterior,*g.interiors];ins=[]
        sc=col if sidecol is None else sidecol
        for r in rings:
            p=np.array(r.coords)[:-1];e=np.roll(p,-1,0)-p;e/=np.linalg.norm(e,axis=1,keepdims=True)+1e-12;n=np.c_[e[:,1],-e[:,0]];n0=np.roll(n,1,0);m=n+n0;m/=np.maximum((m*n).sum(1,keepdims=True),.35);q=p-m*bev;ins.append(q)
            if not side:continue
            L=np.r_[0,np.cumsum(np.linalg.norm(np.roll(p,-1,0)-p,axis=1))];k=len(p)
            sm=(n*n0).sum(1)>math.cos(math.radians(crease));na=np.where(sm[:,None],(n+n0),n);na/=np.linalg.norm(na,axis=1,keepdims=True);nb=np.roll(np.where(sm[:,None],(n+n0),n0),-1,0);nb/=np.linalg.norm(nb,axis=1,keepdims=True)
            z0=np.zeros(k);W0,W1,Wf=np.full(k,w0),np.full(k,w1-bev),np.full(k,w1);p2=np.roll(p,-1,0);q2=np.roll(q,-1,0);A=np.c_[p,W0];B=np.c_[p2,W0];C_=np.c_[p2,W1];D=np.c_[p,W1];NA=np.c_[na,z0];NB=np.c_[nb,z0]
            ua,ub=L[:-1],L[1:];f=lambda *a:np.stack(a,1).reshape(-1,a[0].shape[1])
            add(key,f(A,B,C_,A,C_,D),f(NA,NB,NB,NA,NB,NA),sc,f(np.c_[ua,W0],np.c_[ub,W0],np.c_[ub,W1],np.c_[ua,W0],np.c_[ub,W1],np.c_[ua,W1]),T)
            if bev>0:
                E=np.c_[q2,Wf];F=np.c_[q,Wf];Z=np.tile([0,0,1.],(k,1));add(key,f(D,C_,E,D,E,F),f(NA,NB,Z,NA,Z,Z),sc,f(np.c_[ua,W1],np.c_[ub,W1],np.c_[ub,Wf],np.c_[ua,W1],np.c_[ub,Wf],np.c_[ua,Wf]),T)
        fg=Polygon(ins[0],ins[1:]) if bev>0 else g
        if not fg.is_valid:fg=fg.buffer(0)
        t=grid2(fg,grid)
        if len(t):
            add(key,np.c_[t,np.full(len(t),w1)],(0,0,1),col,t+(rng.uniform(0,30) if grid is None else 0),T)
            if back:t=grid2(g,grid);add(key,np.c_[t,np.full(len(t),w0)],(0,0,-1),col,t,T)
def lathe(key,prof,col,T=I4,n=24,crease=40):
    """prof: [(半径, 高)…] 从下往上"""
    p=np.array(prof,float);e=np.diff(p,axis=0);e/=np.linalg.norm(e,axis=1,keepdims=True)+1e-12;nn=np.c_[e[:,1],-e[:,0]];a=np.linspace(0,2*np.pi,n+1);k=len(nn)
    for i in range(k):
        nA=nn[i]+(nn[i-1] if i and nn[i]@nn[i-1]>math.cos(math.radians(crease)) else 0);nB=nn[i]+(nn[i+1] if i<k-1 and nn[i]@nn[i+1]>math.cos(math.radians(crease)) else 0)
        def ring(r,y,m):return np.c_[r*np.cos(a),np.full(n+1,y),r*np.sin(a)],np.c_[m[0]*np.cos(a),np.full(n+1,m[1]),m[0]*np.sin(a)]
        A,NA=ring(*p[i],nA);B,NB=ring(*p[i+1],nB);f=lambda x,y:np.stack([x[:-1],x[1:],y[1:],x[:-1],y[1:],y[:-1]],1).reshape(-1,3)
        P=f(A,B);N=f(NA,NB);ok=np.linalg.norm(np.cross(P[1::3]-P[::3],P[2::3]-P[::3]),axis=1)>1e-10;ok=np.repeat(ok,3);add(key,P[ok],N[ok],col,None,T)
def tube(key,pts,r,col,T=I4,n=8,closed=False,cap=True):
    p=np.array(pts,float);m=len(p);r=np.broadcast_to(np.asarray(r,float),(m,))
    t=(np.roll(p,-1,0)-np.roll(p,1,0)) if closed else np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True)
    u=np.array((0,1.,0)) if abs(t[0][1])<.9 else np.array((1.,0,0));R=[];NR=[];a=np.linspace(0,2*np.pi,n+1)
    for i in range(m):
        u=u-(u@t[i])*t[i];u/=np.linalg.norm(u);v=np.cross(t[i],u);d=np.cos(a)[:,None]*u+np.sin(a)[:,None]*v;R.append(p[i]+d*r[i]);NR.append(d)
    if closed:R.append(R[0]);NR.append(NR[0])
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1)),0]
    for i in range(len(R)-1):
        f=lambda x,y:np.stack([x[:-1],x[1:],y[1:],x[:-1],y[1:],y[:-1]],1).reshape(-1,3);la,lb=L[i],L[i+1] if i+1<m else L[i]+.1
        ua=np.c_[np.full(n+1,la),a*r[i]];ub=np.c_[np.full(n+1,lb),a*r[i]];g=lambda x,y:np.stack([x[:-1],x[1:],y[1:],x[:-1],y[1:],y[:-1]],1).reshape(-1,2)
        add(key,f(R[i],R[i+1]),f(NR[i],NR[i+1]),col,g(ua,ub),T)
    if cap and not closed:
        for i,s in((0,-1),(-1,1)):
            q=R[i];c=np.tile(p[i],(n,1));add(key,np.stack([c,q[:-1],q[1:]],1).reshape(-1,3),t[i]*s,col,None,T)
def arch(w,v0,spring,rise=None,n=14,u=0.):
    """拱形洞：宽 w，底 v0，直边到 spring，上面拱高 rise（默认半圆）"""
    rise=w/2 if rise is None else rise;a=np.linspace(0,np.pi,n+1);return Polygon([(u-w/2,v0),(u+w/2,v0),*[(u+w/2*math.cos(q),spring+rise*math.sin(q)) for q in a]])
def vary(c,s=.03,t=.012):return np.clip(np.array(c)*(1+rng.normal(0,s))+rng.normal(0,t,3)*.5,0,1)
def arch_stones(key,w,v0,spring,rise,wd,w0,w1,col,T,n=9,bev=.014,key_=True,jambh=.42,gap=.005,u=0.,back=False):
    """石头门框：两边的直石和拱石，中间一块大一点的拱心石"""
    rise=w/2 if rise is None else rise
    w-=.014;wd+=.007
    m=max(1,round((spring-v0)/jambh));h=(spring-v0)/m
    for s in(-1,1):
        for j in range(m):
            ww=wd+(.10 if j%2==0 else 0.);a,b=sorted((u+s*w/2,u+s*(w/2+ww)));prism(key,sbox(a,v0+j*h+gap,b,v0+(j+1)*h-gap),w0,w1,vary(col),T,bev,back=back)
    for i in range(n):
        a0,a1=np.pi*i/n,np.pi*(i+1)/n;k=key_ and i==n//2;q=np.linspace(a0,a1,5);R=wd
        inn=[(u+w/2*math.cos(x),spring+rise*math.sin(x)) for x in q];o=[(u+(w/2+R)*math.cos(x),spring+(rise+R)*math.sin(x)) for x in q]
        if k:o=[(b[0]+(b[0]-a[0])*.09/wd,b[1]+(b[1]-a[1])*.09/wd) for a,b in zip(inn,o)]   # 拱心石顺着两边的缝往外长，缝是一条直线
        prism(key,Polygon(inn+o[::-1]).buffer(-gap,join_style=2),w0,w1+(.05 if k else 0.),vary(col),T,bev,back=back)

# 软家具的零件：鼓的坐垫、抱枕、滚边、圈椅的壳、卷扶手、布钮、木脚、补丁；做好存成 glb（跟共用/家具 一样：UV 是米，贴图在 tex/，正面朝 +Z）。
# 坐标：x 左右，y 前后（负数是前），z 高，米。
import numpy as np,json,struct,hashlib,os,io
from math import pi,sin,cos
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
sgp=lambda x,p:np.sign(x)*np.abs(x)**p
def rot(ax,deg):
    a=np.radians(deg);c,s=cos(a),sin(a);return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax])
class Part:
    def __init__(s,V,F,U,m,crease=50): s.V=np.asarray(V,float);s.F=np.asarray(F,int);s.U=np.asarray(U,float);s.m=m;s.crease=crease;s.n=''
    def at(s,p=(0,0,0),*R):
        for r in R: s.V=s.V@r.T
        s.V=s.V+np.asarray(p,float);return s
    def bend(s,f): s.V=f(s.V);return s
    def named(s,n): s.n=n;return s
def grid(R,U,closed=True,flip=False):
    "一圈一圈的点 R[i][j] 接成面；closed：每圈首尾相接（U 每圈多一个点）"
    R=np.asarray(R,float);U=np.asarray(U,float);n,k=R.shape[:2]
    if closed: R=np.concatenate([R,R[:,:1]],1);k+=1
    F=[]
    for i in range(n-1):
        for j in range(k-1):
            a,b,c,d=i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j;F+=[(a,b,c),(a,c,d)] if not flip else [(a,c,b),(a,d,c)]
    return R.reshape(-1,3),np.array(F),U.reshape(-1,2)
def clean(P):
    V,F=P.V,P.F;A=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1);P.F=F[A>1e-9];return P
def rrect(w,d,r,n=6,e=4):
    "圆角长方形一圈：每个角 n 段，长边 e 段"
    C=[]
    for sx,sy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for i in range(n+1): a=np.radians(a0+90*i/n);C.append((sx*(w/2-r)+r*cos(a),sy*(d/2-r)+r*sin(a)))
    C=np.array(C);O=[]
    for i in range(len(C)):
        a,b=C[i],C[(i+1)%len(C)];L=np.hypot(*(b-a));k=e if L>2.2*r*pi/2/n else 1
        for t in range(k): O.append(a+(b-a)*t/k)
    return np.array(O)
def arclen(P,closed=True):
    Q=np.vstack([P,P[:1]]) if closed else P;return np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]
def tube(path,r,m,closed=True,k=4,up=None):
    P=np.asarray(path,float);n=len(P);T=np.roll(P,-1,0)-np.roll(P,1,0)
    if not closed: T[0]=P[1]-P[0];T[-1]=P[-1]-P[-2]
    T/=np.linalg.norm(T,axis=1)[:,None]+1e-12;ref=np.array([0,0,1.]) if up is None else np.asarray(up,float);N=np.cross(T,ref);b=np.linalg.norm(N,axis=1)<.2;N[b]=np.cross(T[b],[1,.3,0]);N/=np.linalg.norm(N,axis=1)[:,None]
    for i in range(1,n):
        if N[i]@N[i-1]<0:N[i]*=-1
    B=np.cross(T,N);a=np.arange(k)*2*pi/k;rr=np.broadcast_to(np.asarray(r,float),(n,));R=P[:,None]+(N[:,None]*np.cos(a)[None,:,None]+B[:,None]*np.sin(a)[None,:,None])*rr[:,None,None]
    s=arclen(P,closed)[:n]
    if closed: R=np.concatenate([R,R[:1]]);s=arclen(P)
    U=np.stack([np.repeat(s[:,None],k+1,1),np.repeat(np.linspace(0,2*pi*np.max(rr),k+1)[None],len(s),0)],-1);return clean(Part(*grid(R,U),m,80))
def cushion(w,d,h,m,pipe=None,O=None,crown=.03,r=.07,bulge=.018,pr=.006,rings=(1,.95,.84,.60,.30,0),n=4,e=3,wr=.004,bottom=True,seed=1,wallk=3):
    "坐垫：上下两片布、四面一圈边，缝的地方压下去、中间鼓起来；原点在底面中心"
    O=rrect(w,d,r,n,e) if O is None else np.asarray(O,float);rng=np.random.default_rng(seed);ph=rng.uniform(0,6,4);parts=[];L=arclen(O);ang=np.arctan2(O[:,1]/d,O[:,0]/w)
    cor=np.abs(np.sin(2*ang))**3
    def lid(z0,sg,cr):
        R=[];U=[]
        for s in rings if sg>0 or bottom=='全' else (1,.9,0):
            p=O*s;z=z0+sg*cr*(1-s**2.6)**.62+(0 if s in(0,1) else sg*wr*cor*np.sin(9*ang+ph[0])*s**3);R.append(np.c_[p,np.broadcast_to(z,len(p))]);U.append(np.vstack([p,p[:1]]))
        return clean(Part(*grid(R,U,flip=sg<0),m))
    parts.append(lid(h,1,crown))
    if bottom: parts.append(lid(0,-1,crown*.25))
    nrm=np.roll(O,-1,0)-np.roll(O,1,0);nrm=np.c_[nrm[:,1],-nrm[:,0]];nrm/=np.linalg.norm(nrm,axis=1)[:,None];R=[];U=[]
    for i in range(wallk+1):
        t=i/wallk;b=bulge*sin(pi*t)**.8;b=b*(1+.25*np.sin(L[:-1]*23+ph[1]));R.append(np.c_[O+nrm*np.reshape(b,(-1,1)) ,np.full(len(O),h*t)]);U.append(np.c_[L,np.full(len(L),h*t)])
    parts.append(clean(Part(*grid(R,U),m)))
    if pipe is not None:
        parts.append(tube(np.c_[O,np.full(len(O),h)],pr,pipe))
        if bottom is not False: parts.append(tube(np.c_[O,np.zeros(len(O))],pr,pipe))
    return parts
def pillow(w,h,t,m,pipe=None,seed=0,rings=(1,.94,.82,.62,.36,.15,0),e=6,pull=.05,wr=.004,round_=False,button=None,pr=.005):
    "抱枕：两片布缝起来，四角尖、四边往里收、中间鼓，角上有几道褶；立着放，厚在 y，原点在正中"
    rng=np.random.default_rng(seed);ph=rng.uniform(0,6,3)
    if round_: a=np.arange(28)*2*pi/28;O=np.c_[np.cos(a)*w/2,np.sin(a)*h/2]
    else:
        q=np.linspace(-1,1,e+1)[:-1];S=np.vstack([np.c_[q,-np.ones(e)],np.c_[np.ones(e),q],np.c_[-q,np.ones(e)],np.c_[-np.ones(e),-q]]);O=np.c_[S[:,0]*(1-pull*(1-S[:,1]**2)*(np.abs(S[:,0])>.99)),S[:,1]*(1-pull*(1-S[:,0]**2)*(np.abs(S[:,1])>.99))]*[w/2,h/2]
        c=(np.abs(S).min(1)>.99);O[c]*=.965
    ang=np.arctan2(O[:,1]/h,O[:,0]/w);cor=np.ones(len(O))*.5 if round_ else np.abs(np.sin(2*ang))**2;parts=[]
    for sg in(-1,1):
        R=[];U=[]
        for s in rings:
            p=O*s;f=(1-s**2.2)**.72;y=sg*t/2*f
            if 0<s<1: y=y+sg*wr*cor*np.sin((16 if round_ else 12)*ang+ph[0]+sg)*s**4*(1-s)*12
            if button is not None: y=y-sg*t*.16*np.exp(-(s*min(w,h)/2/.035)**2)
            R.append(np.c_[p[:,0],np.broadcast_to(y,len(p)),p[:,1]]);U.append(np.vstack([p,p[:1]])+[.5*sg,0])
        parts.append(clean(Part(*grid(R,U,flip=sg>0),m,75)))
    if pipe is not None: parts.append(tube(np.c_[O[:,0],np.zeros(len(O)),O[:,1]],pr,pipe,up=(0,1,0),k=4))
    if button is not None: parts.append(knob((0,-t*.34+.003,0),.015,button))
    return parts
def knob(p,r,m,n=(0,-1,0),k=8,flat=.55):
    n=np.asarray(n,float)/np.linalg.norm(n);a=np.cross(n,[0,0,1.]) if abs(n[2])<.9 else np.array([1.,0,0]);a/=np.linalg.norm(a);b=np.cross(n,a);R=[];U=[]
    for q in(0,40,75,90):
        c,s=cos(np.radians(q)),sin(np.radians(q));an=np.arange(k)*2*pi/k;R.append(np.asarray(p)+r*c*(np.cos(an)[:,None]*a+np.sin(an)[:,None]*b)+n*r*flat*s);U.append(np.c_[np.linspace(0,.05,k+1),np.full(k+1,q/2000)])
    return fixout(clean(Part(*grid(R,U),m,80)),np.asarray(p)-n*.05)
def fixout(P,c):
    "面都朝外（从 c 看出去）"
    V,F=P.V,P.F;N=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);b=((V[F].mean(1)-c)*N).sum(1)<0;P.F[b]=P.F[b][:,::-1];return P
def leg(top,foot,r0,r1,m,k=8,turn=None):
    "木脚：上粗下细，可以有车出来的圆肚。turn=[(0..1,半径倍数)…]"
    top,foot=np.asarray(top,float),np.asarray(foot,float);T=turn or [(0,1),(1,1)];P=[];r=[]
    for t,q in T: P.append(top+(foot-top)*t);r.append((r0+(r1-r0)*t)*q)
    a=np.arange(k)*2*pi/k+pi/k;R=[np.c_[p[0]+q*np.cos(a),p[1]+q*np.sin(a),np.full(k,p[2])] for p,q in zip(P,r)];R.append(np.repeat(foot[None],k,0));U=[np.c_[np.linspace(0,2*pi*r0,k+1),np.full(k+1,p[2])] for p in P]+[np.c_[np.linspace(0,.1,k+1),np.zeros(k+1)]]
    return clean(Part(*grid(R,U,flip=True),m,40))
def caps(prof,front,axis,n,rc,zlo,zhi,cx):
    "把一个截面往前收成圆头：往截面的骨头（一条竖线）收"
    R=[]
    for i in range(1,n+1):
        a=pi/2*i/n;q=prof.copy();zc=np.clip(q[:,2],zlo,zhi);q[:,0]=cx[0]+(q[:,0]-cx[0])*cos(a);q[:,1]=cx[1]+(q[:,1]-cx[1])*cos(a);q[:,2]=zc+(q[:,2]-zc)*cos(a);q=q+np.asarray(axis)*rc*sin(a);R.append(q)
    return R
class Shell:
    "圈起来的壳（两边扶手连着靠背）：沿一条 U 形线走，每一点有高、厚、往外倒多少"
    def __init__(s,w,d,front,top,thick,m,z0=.12,p=3.2,nt=36,lean=.0,pad=.02,chan=0,chd=.008,capn=3,rc=None,ys=None,inner=None,top_r=1.0):
        # 中线：x=±(w/2-th/2) 往后绕成超椭圆
        t=np.linspace(-1,1,nt+1);s.t=t;hw,bk=w/2-thick(0)/2 if callable(thick) else w/2,0
        a=np.linspace(-pi/2,pi/2,241);yb=d/2;ym=front
        th0=thick(1.);xa=w/2-th0/2;yback=d/2-thick(0.)/2;y1=yback-min(xa,yback-front)*1.0
        C=np.array([(xa*sgp(sin(q),2/p),y1+(yback-y1)*abs(cos(q))**(2/p)) for q in a]);C=np.vstack([[-xa,front],C,[xa,front]]);L=arclen(C,False);L/=L[-1];u=(t+1)/2;s.C=np.c_[np.interp(u,L,C[:,0]),np.interp(u,L,C[:,1])]
        T=np.gradient(s.C,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];s.N=np.c_[-T[:,1],T[:,0]] # 往外
        s.len=arclen(s.C,False);R=[];U=[];s.th=np.array([thick(q) for q in t]);s.top=np.array([top(q) for q in t])
        for i in range(len(t)): R.append(s.prof(i,z0,lean,pad,chan,chd,top_r))
        K=len(R[0]);pl=arclen(R[len(t)//2]);
        for i in range(len(t)): U.append(np.c_[np.full(K+1,s.len[i]),pl])
        rc=rc or th0*.42;s.R=R
        def end(i,sg):
            q=R[i];c=s.C[i];return caps(q,0,(0,-1,0),capn,rc,z0+.03,s.top[i]-s.th[i]*.45,c)
        A=end(0,-1)[::-1];B=end(-1,1);ua=[np.c_[np.full(K+1,-rc*(capn-j)/capn),pl] for j in range(capn)];ub=[np.c_[np.full(K+1,s.len[-1]+rc*(j+1)/capn),pl] for j in range(capn)]
        s.part=clean(Part(*grid(A+R+B,ua+U+ub),m,70));s.K=K
        V,F=s.part.V,s.part.F
        vol=np.einsum('ij,ij->i',V[F[:,0]],np.cross(V[F[:,1]],V[F[:,2]])).sum()
        if vol<0: s.part.F=F[:,::-1]
    def prof(s,i,z0,lean,pad,chan,chd,tr):
        "一个截面：里面从下往上（鼓），绕过圆的顶，外面从上往下"
        th,zt,c,n=s.th[i],s.top[i],s.C[i],s.N[i];r=th/2;zs=zt-r-z0;ch=chd*(1-abs(sin(pi*chan*(s.t[i]+1)/2))**.5) if chan else 0;P=[]
        for f,b in((0,0),(.3,.45),(.55,.9),(.78,1),(.94,.6)): P.append((-r-pad*b+ch*(f>.1),z0+zs*f))
        for q in(162,135,108,81,54,24): a=np.radians(q);P.append((r*cos(a)+(ch if q>100 else 0)-pad*.3*(q>150),zt-r+r*tr*sin(a)-(ch*.7 if 60<q<150 else 0)))
        for f in(.85,.5,.18,0): P.append((r+.007*sin(pi*f),z0+zs*f))
        P=np.array(P);o=P[:,0]+lean*np.clip((P[:,1]-z0)/.7,0,2)**1.4*float(ss(.62,.25,abs(s.t[i])));return np.c_[c[0]+n[0]*o,c[1]+n[1]*o,P[:,1]]
    def surf(s,side=1):
        "给补丁用：u 是 -1..1 沿着走，v 是 0..1 从下到上；side=1 外面"
        R=np.array(s.R);rows=list(range(14,10,-1)) if side>0 else list(range(0,5))
        def at(u,v):
            x=(np.clip(u,-1,1)+1)/2*(len(R)-1);i=min(int(x),len(R)-2);f=x-i;y=np.clip(v,0,1)*(len(rows)-1);j=min(int(y),len(rows)-2);g=y-j;q=lambda a,b:R[a,rows[b]]
            return (q(i,j)*(1-f)+q(i+1,j)*f)*(1-g)+(q(i,j+1)*(1-f)+q(i+1,j+1)*f)*g
        def f(u,v):
            p=at(u,v);e=.01;a=at(u+e,v)-at(u-e,v);b=at(u,min(v+e,1))-at(u,max(v-e,0));n=np.cross(a,b);n/=np.linalg.norm(n)+1e-12;k=int(round((np.clip(u,-1,1)+1)/2*(len(s.N)-1)));o=np.r_[s.N[k],0]*side;return p,n if n@o>0 else -n
        return f
def panel(w,h,m,crown=.05,btn=(),bm=None,r=.09,nx=12,ny=12,pit=.030,pr=.034,sq=.55):
    "一片包着海绵的面（靠背里面那一面）：中间鼓，有钮的地方凹下去，钮和钮之间一道浅浅的折。x 左右、z 高、往 -y 鼓；原点在正中"
    def lines(n,c):
        L=sorted({round(q+k,4) for q in c for k in(-.15,-.07,0,.07,.15)});return sorted(L+[q for q in np.linspace(-1,1,n+1) if all(abs(q-l)>.06 for l in L)])
    X=lines(nx,{round(p[0]*2/w,4) for p in btn});Y=lines(ny,{round(p[1]*2/h,4) for p in btn});R=[];U=[]
    for v in Y:
        a=[];b=[]
        for u in X:
            x=u*w/2*(1-(1-sq)*.22*abs(v)**4);z=v*h/2*(1-(1-sq)*.22*abs(u)**4);f=((1-abs(u)**3)*(1-abs(v)**3))**.5;y=-crown*f
            for p in btn: d=np.hypot(x-p[0],z-p[1]);y+=pit*np.exp(-(d/pr)**2)+pit*.30*np.exp(-(d/(pr*2.6))**2)
            for i,p in enumerate(btn):
                for q in btn[i+1:]:
                    L=np.hypot(p[0]-q[0],p[1]-q[1])
                    if L<.27: g=np.clip(((x-p[0])*(q[0]-p[0])+(z-p[1])*(q[1]-p[1]))/L**2,0,1);d=np.hypot(x-p[0]-g*(q[0]-p[0]),z-p[1]-g*(q[1]-p[1]));y+=.008*np.exp(-(d/.016)**2)
            a.append((x,min(y,.0),z));b.append((x,z))
        R.append(a);U.append(b)
    P=[clean(Part(*grid(R,U,False),m,80))]
    for p in btn: q=P[0].V;q=q[np.argsort(np.hypot(q[:,0]-p[0],q[:,2]-p[1]))[:1]];P.append(knob((p[0],q[0,1]-.002,p[1]),.018,bm or m))
    return P
def patch(surf,u0,u1,v0,v1,m,th,thm,nu=5,nv=5,off=.003,r=.25,stitch=5):
    "补丁：贴着曲面一小片圆角的布，边上一针一针的线。surf(u,v) 给位置和朝外"
    a=np.linspace(0,2*pi,29)[:-1];E=np.c_[sgp(np.cos(a),.55),sgp(np.sin(a),.55)];E/=np.abs(E).max();R=[];U=[];g=lambda q,o:np.array([(lambda p,n:p+n*o)(*surf(u0+(u1-u0)*(x+1)/2,v0+(v1-v0)*(y+1)/2)) for x,y in q])
    for s,o in((1.0,-.002),(.985,off),(.6,off*1.3),(.25,off*1.3),(0,off*1.3)): q=g(E*s,o);R.append(q);U.append(np.vstack([E*s,E[:1]*s])*.05)
    P=clean(Part(*grid(R,U),m,60));c=surf((u0+u1)/2,(v0+v1)/2);P=fixout(P,c[0]-c[1]*.2);S=[]
    L=arclen(R[1]);n=max(8,int(L[-1]/.022))
    for i in range(n):
        s=L[-1]*i/n;k=np.searchsorted(L,s,'right')-1;f=(s-L[k])/(L[k+1]-L[k]);q=E[k]*(1-f)+E[(k+1)%len(E)]*f;A=g([q*.86],off*1.9)[0];B=g([q*1.10],.0015)[0];M=g([q*.985],off*2.6)[0];S.append(tube([A,M,B],.0016,thm,False,k=4))
    return [P]+S
# ---------- 布和木头的贴图（一格 128 或 256，连着贴没有接口）
def _noise(n,s,seed):
    r=np.random.default_rng(seed).normal(size=(n,n));f=np.fft.fftfreq(n)[:,None]**2+np.fft.fftfreq(n)[None]**2;q=np.fft.ifft2(np.fft.fft2(r)*np.exp(-f*(s*n)**2*2)).real;return q/q.std()
rgb=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],float)/255
def cloth(c,kind='平',c2=None,c3=None,n=256,seed=3):
    "平：细细的织纹；人字：斜纹；条、格、宽条：抱枕；绒：只有软的深浅"
    c=rgb(c);y,x=np.mgrid[:n,:n];A=np.ones((n,n,3))*c;f=.007*_noise(n,.07,seed)+.006*_noise(n,.012,seed+1)
    w=(np.sin(x*2*pi/8)*np.sin(y*2*pi/8))*.014
    if kind=='人字': q=((x//32)%2)*2-1;w=.020*np.sin((x*q+y)*2*pi/16)
    if kind=='绒': w=0*w
    if kind in('条','宽条'):
        k=(x*(4 if kind=='条' else 2)//n)%2;A[k==1]=rgb(c2)
        if c3: q=(x*(4 if kind=='条' else 2)/n)%1;A[(k==1)&(abs(q-.5)<.09)]=rgb(c3)
    if kind=='格':
        a=((x*4//n)%2+(y*4//n)%2)/2;A=A*(1-a[...,None])+rgb(c2)*a[...,None]
    if kind=='点': 
        for i in range(4):
            for j in range(4): cx,cy=(i+.5+.5*(j%2))%4*n/4,(j+.5)*n/4;d=np.hypot((x-cx+n/2)%n-n/2,(y-cy+n/2)%n-n/2);A[d<n*.035]=rgb(c2)
    if kind=='叶':
        for i in range(3):
            for j in range(3):
                cx,cy=(i+.5*(j%2)+.25)*n/3,(j+.5)*n/3;dx,dy=(x-cx+n/2)%n-n/2,(y-cy+n/2)%n-n/2;an=.6*(1 if (i+j)%2 else -1);u,v=dx*cos(an)+dy*sin(an),-dx*sin(an)+dy*cos(an);L=n*.115;k=np.abs(u)<L;e=.42*L*np.sqrt(np.clip(1-(u/L)**2,0,1))*(1-.35*u/L);A[k&(abs(v)<e)]=rgb(c2);A[k&(abs(v)<n*.005)]=c
    if kind=='细条': k=((x*10//n)%5)==0;A[k]=rgb(c2)
    if kind=='格线': k=((x*4%n)<n*.05)|((y*4%n)<n*.05);A[k]=rgb(c2)
    if kind=='横':
        for i,(a,b) in enumerate(((.10,.035),(.35,.02),(.60,.035),(.85,.02))): q=np.abs(((y/n-a-.022*np.sin(x*2*pi/n*2+i*1.7)+.5)%1)-.5);A[q<b]=rgb(c2)
    if kind=='菱':
        q=np.abs((x*3/n)%1-.5)+np.abs((y*3/n)%1-.5);A[(q>.34)&(q<.42)]=rgb(c2);A[q<.13]=rgb(c2)
    if kind=='花':
        for cx,cy,r in((.25,.25,.085),(.75,.72,.085),(.70,.22,.05),(.22,.74,.05)):
            dx,dy=(x/n-cx+.5)%1-.5,(y/n-cy+.5)%1-.5;d=np.hypot(dx,dy);an=np.arctan2(dy,dx);A[d<r*(.62+.38*np.abs(np.cos(2.5*an)))]=rgb(c2);A[d<r*.2]=c
    if kind=='织带':
        u=np.abs(x/n-.5)*2
        for a,b,cc in((.545,.565,c3 or c2),(.60,.72,c2),(.755,.775,c3 or c2)): A[(u>a)&(u<b)]=rgb(cc)
        k=(u>.60)&(u<.72)&(np.abs(u-.66)/.05+np.abs((y*10/n)%1-.5)/.42<1);A[k]=rgb(c3 or '#ffffff')
    return np.clip(A*(1+f+w)[...,None],0,1)
def wood(c,n=128,seed=5):
    y,x=np.mgrid[:n,:n];q=_noise(n,.02,seed);g=np.sin(x*2*pi/16+1.6*np.sin(y*2*pi/n+1)+.5*q)*.035+.02*_noise(n,.06,seed+1);return np.clip(rgb(c)*(1+g)[...,None],0,1)
def tex(A,folder):
    from PIL import Image
    b=io.BytesIO();Image.fromarray((A*255+.5).astype('u1')).save(b,'JPEG',quality=90,subsampling=0);b=b.getvalue();h=hashlib.sha1(b).hexdigest()[:10]+'.jpg';os.makedirs(folder+'/tex',exist_ok=True);p=folder+'/tex/'+h
    if not os.path.exists(p): open(p,'wb').write(b)
    return 'tex/'+h
# ---------- 存
def normals(V,F,crease):
    "同一个位置的点，面和面夹角小的才一起平滑"
    fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);A=np.linalg.norm(fn,axis=1,keepdims=True);un=fn/np.maximum(A,1e-12);_,inv=np.unique(np.round(V,5),axis=0,return_inverse=True);inv=inv.ravel();at=[[] for _ in range(inv.max()+1)]
    for i,f in enumerate(F):
        for v in f: at[inv[v]].append(i)
    c=cos(np.radians(crease));N=np.zeros((len(F),3,3))
    for i,f in enumerate(F):
        for j,v in enumerate(f): k=at[inv[v]];q=un[k]@un[i]>c;s=fn[k][q].sum(0);N[i,j]=s/max(np.linalg.norm(s),1e-12)
    return N
def load(f):
    "读一个 glb：[(点, 面, 法线, UV(米), 贴图路径或 None, 一格几米, 颜色)]，坐标换成 z 朝上"
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=b[28+n:];out=[]
    def acc(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];t={5121:'u1',5123:'u2',5125:'u4',5126:'f4'}[a['componentType']];c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride') or np.dtype(t).itemsize*c
        return np.stack([np.frombuffer(B,t,c,o+st*k) for k in range(a['count'])]).astype(float)
    def mat(n):
        if 'matrix' in n: return np.array(n['matrix']).reshape(4,4).T
        M=np.eye(4);x,y,z,w=n.get('rotation',[0,0,0,1]);M[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])@np.diag(n.get('scale',[1,1,1]));M[:3,3]=n.get('translation',[0,0,0]);return M
    def im(i):
        q=j['images'][j['textures'][i]['source']]
        if 'uri' in q: return os.path.join(os.path.dirname(os.path.abspath(f)),q['uri'])
        v=j['bufferViews'][q['bufferView']];return B[v.get('byteOffset',0):][:v['byteLength']]
    def walk(i,M):
        q=j['nodes'][i];M=M@mat(q)
        if 'mesh' in q:
            for p in j['meshes'][q['mesh']]['primitives']:
                A=p['attributes'];V=acc(A['POSITION'])@M[:3,:3].T+M[:3,3];N=acc(A['NORMAL'])@np.linalg.inv(M[:3,:3]);F=acc(p['indices']).ravel().astype(int).reshape(-1,3) if 'indices' in p else np.arange(len(V)).reshape(-1,3);m=j['materials'][p['material']]['pbrMetallicRoughness'];t=m.get('baseColorTexture');U=acc(A['TEXCOORD_0']) if 'TEXCOORD_0' in A else np.zeros((len(V),2));g=lambda a:np.c_[a[:,0],-a[:,2],a[:,1]]
                out.append((g(V),F,g(N),U,im(t['index']) if t else None,1/t['extensions']['KHR_texture_transform']['scale'][0] if t and 'extensions' in t else 1,m.get('baseColorFactor')))
        for k in q.get('children',[]): walk(k,M)
    for r in j['scenes'][j.get('scene',0)]['nodes']: walk(r,np.eye(4))
    return out
def save(path,name,parts,mats):
    "mats：{名：(贴图 或 None, 一格几米, 颜色 或 None)}"
    flat=[]
    def walk(x):
        for p in x: walk(p) if isinstance(p,(list,tuple)) else flat.append(p)
    walk(parts);B=b'';acc=[];bv=[];pr=[];M=[];im=[];tri=0
    def put(a,t,ty,mm=False):
        nonlocal B
        a=np.ascontiguousarray(a);bv.append(dict(buffer=0,byteOffset=len(B),byteLength=a.nbytes,target=34963 if t==5125 or t==5123 else 34962));d=dict(bufferView=len(bv)-1,componentType=t,count=a.size if ty=='SCALAR' else len(a),type=ty)
        if mm: d['min'],d['max']=[float(q) for q in a.min(0)],[float(q) for q in a.max(0)]
        B+=a.tobytes();B+=b'\0'*(-len(B)%4);acc.append(d);return len(acc)-1
    G={}
    for mn,q in mats.items(): G.setdefault(q,set()).add(mn)   # 一样的料并成一种，少画几次
    for (t,sz,col),mn in G.items():
        ps=[p for p in flat if p.m in mn]
        if not ps: continue
        X=[];NN=[];UU=[]
        for p in ps: N=getattr(p,'N',None);N=normals(p.V,p.F,p.crease) if N is None else N[p.F];X.append(p.V[p.F].reshape(-1,3));NN.append(N.reshape(-1,3));UU.append(p.U[p.F].reshape(-1,2))
        X,NN,UU=map(np.concatenate,(X,NN,UU));tri+=len(X)//3;g=lambda a:np.c_[a[:,0],a[:,2],-a[:,1]];K=np.c_[np.round(g(X),5),np.round(g(NN),3),np.round(UU,5)];Q,inv=np.unique(K,axis=0,return_inverse=True);inv=inv.ravel();nn=Q[:,3:6];nn=nn/np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9)
        at=dict(POSITION=put(Q[:,:3].astype('f4'),5126,'VEC3',True),NORMAL=put(nn.astype('f4'),5126,'VEC3'))
        pb=dict(metallicFactor=0,roughnessFactor=.85)
        if t:
            at['TEXCOORD_0']=put(Q[:,6:8].astype('f4'),5126,'VEC2')
            if t not in im: im.append(t)
            pb['baseColorTexture']=dict(index=im.index(t),texCoord=0,extensions=dict(KHR_texture_transform=dict(scale=[1/sz,1/sz])))
        if col: c=rgb(col);pb['baseColorFactor']=[*np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4).tolist(),1]
        pr.append(dict(attributes=at,indices=put(inv.astype('u2') if len(Q)<65536 else inv.astype('u4'),5123 if len(Q)<65536 else 5125,'SCALAR'),material=len(M)));M.append(dict(pbrMetallicRoughness=pb,doubleSided=True))
    J=dict(asset=dict(version='2.0',generator='little-leaf'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name=name,mesh=0)],meshes=[dict(primitives=pr)],materials=M,accessors=acc,bufferViews=bv,buffers=[dict(byteLength=len(B))])
    if im: J.update(textures=[dict(source=i,sampler=0) for i in range(len(im))],samplers=[dict(wrapS=10497,wrapT=10497,magFilter=9729,minFilter=9987)],images=[dict(uri=q) for q in im],extensionsUsed=['KHR_texture_transform'])
    j=json.dumps(J,ensure_ascii=False,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(path,'wb').write(struct.pack('<4sIIII',b'glTF',2,28+len(j)+len(B),len(j),0x4E4F534A)+j+struct.pack('<II',len(B),0x004E4942)+B);V=np.concatenate([p.V[np.unique(p.F)] for p in flat]);return tri,V.min(0),V.max(0)

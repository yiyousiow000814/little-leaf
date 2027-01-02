# 天竺葵、窗帘、玻璃、房间暗处。坐标同 build.py（x 右 y 往里 z 上）
import numpy as np,json,math
R=np.random.default_rng(1745);pi=np.pi
def unit(a):return a/np.maximum(1e-9,np.linalg.norm(a,axis=-1,keepdims=True))
class B:
    def __init__(s):s.v=[];s.n=[];s.c=[];s.uv=[]
    def tri(s,v,n,c,uv):s.v.append(v);s.n.append(n);s.c.append(c);s.uv.append(uv)
    def save(s,f):
        np.savez(f,v=np.concatenate(s.v).astype('f'),n=np.concatenate(s.n).astype('f'),c=np.concatenate(s.c).astype('f'),uv=np.concatenate(s.uv).astype('f'));print(f,sum(len(q) for q in s.v)//3)
def lin(h):c=np.array([int(h[i:i+2],16)/255 for i in(0,2,4)]);return np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
def basis(n,spin):
    n=unit(np.asarray(n,float));a=np.cross(n,[0,0,1.]);a=unit(a) if np.linalg.norm(a)>.05 else np.array([1.,0,0]);b=np.cross(n,a)
    return np.cos(spin)*a+np.sin(spin)*b,-np.sin(spin)*a+np.cos(spin)*b,n
# 叶片：近圆形，七个浅裂，边上小圆齿，叶柄处有缺口，中间一圈深色的带
NA=22;RI=[0,.42,.72,1.]
def leaf_shape():
    a=np.linspace(-pi*.93,pi*.93,NA)
    r=1+.075*np.cos(7*a)+.028*np.cos(21*a);r*=1-.42*np.exp(-((pi-np.abs(a))/.34)**2)
    P=[];C=[]
    for q in RI:
        rr=r*q if q>.5 else q*(1-.25*np.exp(-((pi-np.abs(a))/.5)**2))
        z=.20*q*q-.10*q+.075*np.cos(7*a+pi)*q*q           # 杯形，加叶脉之间的鼓起
        P.append(np.c_[rr*np.cos(a),rr*np.sin(a),z]);C.append(np.c_[np.full(NA,q),a/pi])
    P=np.array(P);C=np.array(C);T=[]
    for i in range(len(RI)-1):
        for k in range(NA-1):
            T+=[(i*NA+k,(i+1)*NA+k,(i+1)*NA+k+1)]
            if i:T+=[(i*NA+k,(i+1)*NA+k+1,i*NA+k+1)]
    return P.reshape(-1,3),C.reshape(-1,2),np.array(T)
LP,LC,LT=leaf_shape()
L=B();F=B()
def smooth_n(P,T):
    n=np.zeros_like(P);f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])
    for k in range(3):np.add.at(n,T[:,k],f)
    return unit(n)
LN=smooth_n(LP,LT)
G0,G1,G2,ZONE=lin('3a6b45'),lin('76a04f'),lin('abc06c'),lin('46553c')
def leaf(at,n,size,spin,vol,lit,young=0.):
    # 弯一点、折一点，每片都不一样
    P=LP.copy();b=R.uniform(-.25,.35);P[:,2]+=b*P[:,0]**2+R.uniform(-.12,.12)*P[:,0]*P[:,1]-abs(R.normal(0,.10))*np.abs(P[:,1])
    N=smooth_n(P,LT);x,y,z=basis(n,spin);M=np.array([x,y,z])
    W=P@M*size+at;Nn=unit(unit(N@M)*.62+vol*.55)
    q=LC[:,0];base=G0*(1-lit)+G1*lit;base=base*(1-young)+G2*young;base=base*R.uniform(.88,1.12)*np.array([R.uniform(.92,1.12),1,R.uniform(.85,1.1)])
    zone=np.exp(-((q-.60)/.10)**2)*.42*(1-young)
    vein=np.exp(-(np.abs(((LC[:,1]*pi*7/(2*pi)+.5)%1)-.5)/.10)**2)*(q>.05)*(1-.5*q)*.30
    c=base[None]*(1-zone[:,None])+ZONE[None]*zone[:,None];c=c*(1+vein[:,None])*(.90+.16*q[:,None])
    ao=np.clip(lit*1.0,.0,1);C=np.c_[c,np.full(len(c),ao)]
    t=LT.ravel();L.tri(W[t],Nn[t],C[t],np.c_[LC[t,0],np.full(len(t),R.random())])
def stem(p,r,col,ao=.6,bk=None,n=5):
    bk=bk or L;p=np.array(p);t=unit(np.gradient(p,axis=0));u=np.cross(t,[.31,.2,.93]);u=unit(u);w=np.cross(t,u);r=np.broadcast_to(r,len(p))
    a=np.arange(n)*2*pi/n;d=u[:,None]*np.cos(a)[None,:,None]+w[:,None]*np.sin(a)[None,:,None];q=p[:,None]+d*r[:,None,None]
    V=[];N=[]
    for i in range(len(p)-1):
        for k in range(n):
            j=(k+1)%n
            for (e,f) in((i,k),(i+1,k),(i+1,j),(i,k),(i+1,j),(i,j)):V.append(q[e,f]);N.append(d[e,f])
    bk.tri(np.array(V),np.array(N),np.tile(np.r_[col,ao],(len(V),1)),np.zeros((len(V),2)))
def bez(a,b,c,n=8):
    t=np.linspace(0,1,n)[:,None];return (1-t)**2*a+2*t*(1-t)*b+t*t*c
STEM=lin('7f9a55')
# 五棵，大小不同；前面两棵的枝条垂下来
plants=[(-.42,.115,.19,.9),(-.21,.135,.235,1.05),(.02,.12,.18,.9),(.23,.14,.25,1.1),(.43,.11,.18,.85)]
y0=-.19;tops=[]
for px,rx,hh,k in plants:
    root=np.array([px,y0,-.05]);cen=np.array([px,y0-.02,.02])
    n=int(78*k)
    for i in range(n):
        u=(i+.5)/n;el=np.arcsin(1-1.32*u);az=i*2.39996+R.uniform(-.3,.3)
        d=np.array([np.cos(az)*np.cos(el),np.sin(az)*np.cos(el),np.sin(el)]);rr=R.uniform(.60,1.06)
        at=cen+d*np.array([rx*1.12,.135,hh*.80])*rr
        if at[1]>-.05:at[1]=-.05-R.uniform(0,.03)      # 不穿过玻璃
        if at[2]<-.035:at[2]=-.035+R.uniform(0,.03)
        vol=unit(d*np.array([1,1.1,.9])+np.array([0,-.15,.25]))
        nn=unit(vol*.8+np.array([0,-.35,.55])+R.normal(0,.28,3))
        lit=np.clip(.30+.55*(rr-.6)/.46+.30*d[2],.08,1.)
        s=R.uniform(.026,.043)*(1 if rr<.98 else .82)
        leaf(at,nn,s,R.uniform(0,2*pi),vol,lit,young=max(0,R.uniform(-.7,.55)) if rr>.9 else 0)
        if rr>.8 or i%3==0:stem(bez(root+R.normal(0,.02,3)*[1,1,0],(root+at)/2+[0,0,.05],at-nn*.004,6),np.linspace(.0022,.0013,6),STEM*.8,.3)
    tops.append((cen,rx,hh))
def trail(x,ln,sw):
    a=np.array([x,-.25,.0]);p=bez(a,a+[sw*.4,-.115,.035],a+[sw,-.085,-ln],14);stem(p,np.linspace(.003,.0014,14),STEM,.6)
    for i in range(3,14):
        for q in range(2 if i%3==0 else 1):
            d=unit(np.array([R.uniform(-1,1),-1.1,R.uniform(-.1,.7)]));at=p[i]+d*R.uniform(.010,.030)
            leaf(at,unit(d+[0,-.2,.35]),R.uniform(.019,.031)*(1.2-.055*i),R.uniform(0,6),d,.75,young=max(0,(i-8)*.09))
for a in((-.45,.17,-.03),(-.36,.09,.02),(.13,.12,.03),(.30,.20,.02),(.37,.13,.05),(-.10,.07,-.02)):trail(*a)
# 花：伞形的一团，由许多五瓣小花组成，有几颗还没开的苞
PINK=[lin('f0644f'),lin('f4806a'),lin('ee5a55'),lin('f79a86')];SOFT=[lin('f7b7ac'),lin('fbcabd'),lin('f5a49b')]
def petal():
    u=np.linspace(0,1,5);w=np.array([.10,.34,.47,.42,.16]);P=[];T=[]
    for i,(q,h) in enumerate(zip(u,w)):
        for s in(-1,0,1):P.append([q*(1 if s==0 else .97),s*h,.16*q*q+(.10*abs(s)*q)])
    for i in range(4):
        for k in range(2):a=i*3+k;T+=[(a,a+3,a+4),(a,a+4,a+1)]
    return np.array(P,float),np.array(T)
PP,PT=petal();PN=smooth_n(PP,PT)
def floret(at,n,size,pal,vol,ao):
    x,y,z=basis(n,R.uniform(0,6));col=pal[R.integers(len(pal))]*R.uniform(.93,1.07)
    for k in range(5):
        a=k*2*pi/5+R.normal(0,.07);c,s=np.cos(a),np.sin(a);M=np.array([x*c+y*s,-x*s+y*c,z]);sz=size*(.92 if k in(0,1) else 1.05)
        P=PP.copy();P[:,2]+=R.uniform(-.1,.12)*P[:,0]**2;W=P@M*sz+at+z*R.uniform(0,.0006);N=unit(PN@M*.45+vol*.7);q=PP[:,0:1]
        cc=col*(.80+.30*q)+(1-q)**3*np.array([.35,.02,.05])*.5
        t=PT.ravel();F.tri(W[t],N[t],np.c_[cc,np.full(len(cc),ao)][t],np.zeros((len(t),2)))
    stem([at-z*.001,at+z*.0035],[.0016,.0009],lin('f6e3a6'),ao,F,5)
def ball(at,r,col,ao,bk,sq=1.4,ax=np.array([0,0,1.])):
    x,y,z=basis(ax,0);V=[];N=[]
    for i in range(5):
        for k in range(7):
            for a,b in((0,0),(1,0),(1,1),(0,0),(1,1),(0,1)):
                t=(i+a)/5*pi;p=(k+b)/7*2*pi;d=x*np.cos(p)*np.sin(t)+y*np.sin(p)*np.sin(t)+z*np.cos(t)*sq;V.append(at+d*r);N.append(unit(d))
    bk.tri(np.array(V),np.array(N),np.tile(np.r_[col,ao],(len(V),1)),np.zeros((len(V),2)))
def umbel(base,at,r,pal,n,open_=1.):
    stem(bez(base,(base+at)/2+[0,-.015,.03],at-[0,0,r*.5],10),np.linspace(.0027,.0021,10),STEM*1.05,.7)
    c=at-[0,0,r*.45]
    for i in range(n):
        u=(i+.5)/n;el=np.arcsin(1-1.28*u);az=i*2.39996+R.uniform(-.2,.2);d=np.array([np.cos(az)*np.cos(el),np.sin(az)*np.cos(el),np.sin(el)])
        p=at+d*r*R.uniform(.88,1.06)*[1,1,.82];stem([c,p-d*.003],[.0009,.0008],STEM,.35,n=3)
        if R.random()<open_:floret(p,unit(d+R.normal(0,.16,3)),R.uniform(.0125,.0155),pal,d,np.clip(.62+.4*d[2],.3,1))
        else:ball(p,.0035,pal[0]*.6+STEM*.4,.7,F,1.6,d)
heads=[(0,-.03,-.03,.215,.040,0,34,.95),(0,.06,-.10,.115,.033,0,26,.9),(1,-.07,-.07,.20,.043,0,38,.97),(1,.05,-.01,.285,.040,0,34,.92),(1,.075,-.11,.13,.036,0,28,.95),
 (2,-.02,-.05,.175,.036,1,30,.95),(2,.06,-.09,.10,.030,1,22,.85),(3,-.065,-.03,.27,.044,0,38,.97),(3,.055,-.08,.205,.041,0,36,.95),(3,.01,-.13,.11,.031,0,24,.9),(4,-.01,-.04,.20,.038,0,32,.93),(4,.055,-.11,.10,.030,0,20,.6),(1,-.01,.01,.33,.018,0,12,.1)]
for p,dx,dy,z,r,pal,n,o in heads:
    px=plants[p][0];umbel(np.array([px,y0,.0]),np.array([px+dx,y0+dy+.02,z]),r,SOFT if pal else PINK,n,o)
L.save('out/leaves.npz');F.save('out/flowers.npz')
# 窗帘：上面打褶，下面松开，两边不一样宽
K=B();cloth=lin('c8694f')
def curtain(x0,w0,w1,s,seed):
    nu,nv=90,34;u=np.linspace(0,1,nu);v=np.linspace(0,1,nv);rr=np.random.default_rng(seed);ph=rr.uniform(0,6,4)
    P=np.zeros((nv,nu,3))
    for j,t in enumerate(v):
        w=w0+(w1-w0)*(t**1.5)-.02*np.sin(pi*t);f=np.sin(u*2*pi*5.5+ph[0]+.5*np.sin(t*2+ph[1]))+.35*np.sin(u*2*pi*9+ph[2]+t*1.3)
        P[j,:,0]=x0+s*(u*w);P[j,:,1]=.285+f*(.010+.012*t);P[j,:,2]=1.50-t*1.66
    du=np.gradient(P,axis=1);dv=np.gradient(P,axis=0);N=unit(np.cross(du,dv));N*=np.sign(-N[...,1:2]+1e-9)
    sh=np.clip(.62-(P[...,1:2]-.285)*16,.30,1.);C=np.concatenate([np.broadcast_to(cloth,P.shape)*(.75+.5*sh),sh],-1);U=np.stack(np.broadcast_arrays(u[None],v[:,None]),-1)
    I=np.arange(nu*nv).reshape(nv,nu);q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,:-1],I[1:,1:],I[:-1,1:]],-1).ravel()
    K.tri(P.reshape(-1,3)[q],N.reshape(-1,3)[q],C.reshape(-1,4)[q],U.reshape(-1,2)[q])
curtain(-.53,.27,.24,1,3);curtain(.53,.22,.255,-1,8);K.save('out/curtain.npz')
# 玻璃：每块稍微有一点不同的角度；后面一张暗处
S=B()
for cx,y,z,w,h,a,b in json.load(open('out/glass.json')):
    x0,x1,z0,z1=cx-w/2,cx+w/2,z+.04-.004,z+.04+h+.004;x0-=.004;x1+=.004
    q=np.array([[x0,y,z0],[x1,y,z0],[x1,y,z1],[x0,y,z0],[x1,y,z1],[x0,y,z1]]);n=unit(np.array([a*3,-1,b*3]));e=np.array([[0,0],[w,0],[w,h],[0,0],[w,h],[0,h]])
    S.tri(q,np.tile(n,(6,1)),np.tile([w,h,0,1.],(6,1)),e)
S.save('out/glass.npz')
if __name__=='__main__' and __import__('os').path.exists('out/glass_shop.json'):
    S=B()
    for cx,y,z,w,h,a,b in json.load(open('out/glass_shop.json')):
        x0,x1,z0,z1=cx-w/2-.006,cx+w/2+.006,z+.016,z+.044+h;q=np.array([[x0,y,z0],[x1,y,z0],[x1,y,z1],[x0,y,z0],[x1,y,z1],[x0,y,z1]]);S.tri(q,np.tile(unit(np.array([a*3,-1,b*3])),(6,1)),np.tile([w,h,1,1.],(6,1)),np.array([[0,0],[w,0],[w,h],[0,0],[w,h],[0,h]]))
    S.save('out/glass_shop.npz')
    # 布棚：绷紧又有一点下坠，前面垂边剪成圆弧，边上一道缝线
    A=B();xa,xb=-.15,2.55;nu,nv,ne=145,18,8;cols=[lin('c8553d'),lin('f6eedd')];u=np.linspace(0,1,nu);X=xa+(xb-xa)*u
    P=np.zeros((nv+ne,nu,3));shade=np.ones((nv+ne,nu));k=np.abs(np.sin(u*pi*9))
    for j in range(nv):
        t=j/(nv-1);P[j]=np.c_[X,np.full(nu,-.105-1.295*t),2.998-.548*t-.040*np.sin(pi*t)*(.72+.28*np.sin(u*pi))-.006*np.sin(u*pi*9)*np.sin(pi*t)]
    for j in range(ne):
        t=(j+1)/ne;d=(.135+.075*k**.8)*t;P[nv+j]=np.c_[X,-1.412-.018*np.sin(t*pi)-.012*np.sin(u*pi*18+.6)*t-.010*t,2.440-d];shade[nv+j]=.95-(.10 if j==ne-2 else 0)
    du=np.gradient(P,axis=1);dv=np.gradient(P,axis=0);N=unit(np.cross(du,dv));N*=np.sign(N[...,2:3]-N[...,1:2]*.5+1e-9)
    ci=((X[:-1]-xa+1e-6)/.6).astype(int)%2
    for i in range(nu-1):
        for j in range(nv+ne-1):
            f=[(j,i),(j+1,i),(j+1,i+1),(j,i),(j+1,i+1),(j,i+1)];c=cols[ci[i]];A.tri(np.array([P[q] for q in f]),np.array([N[q] for q in f]),np.array([np.r_[c*shade[q],.90] for q in f]),np.array([[X[q[1]],q[0]/nv] for q in f]))
    A.save('out/awning.npz')
D=B();q=np.array([[-.56,.40,-.1],[.56,.40,-.1],[.56,.40,1.55],[-.56,.40,-.1],[.56,.40,1.55],[-.56,.40,1.55]]);D.tri(q,np.tile([0,-1.,0],(6,1)),np.ones((6,4)),np.c_[q[:,0],q[:,2]]);D.save('out/dark.npz')

K=B()
for x0,x1,z0,z1 in((-3.42,-2.02,.3,2.9),(-2.1,-.9,2.25,2.9),(-.93,-.01,.3,2.9),(-.05,2.45,.3,.5),(-.05,2.45,2.53,2.9),(2.41,3.36,.3,2.9)):
    q=np.array([[x0,.016,z0],[x1,.016,z0],[x1,.016,z1],[x0,.016,z0],[x1,.016,z1],[x0,.016,z1]]);K.tri(q,np.tile([0,-1.,0],(6,1)),np.tile(np.r_[lin('4a3d58'),.4],(6,1)),np.zeros((6,2)))
K.save('out/back.npz')

D=B()
for x0,x1,z0,z1 in((-.05,2.45,.45,2.6),(-2.02,-.94,.0,2.25)):
    q=np.array([[x0,.37,z0],[x1,.37,z0],[x1,.37,z1],[x0,.37,z0],[x1,.37,z1],[x0,.37,z1]]);D.tri(q,np.tile([0,-1.,0],(6,1)),np.ones((6,4)),np.zeros((6,2)))
D.save('out/dark_shop.npz')

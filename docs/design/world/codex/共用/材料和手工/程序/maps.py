"""做法的凹凸图：每层 512，四边接得上。RG 坡度，B 高低（0.5 是平均），A 颜色深浅（一块料一个数）"""
import sys,numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from scipy import ndimage as nd
N=512
def noise(seed,lo,hi,aniso=(1,1)):
    """只留每边 lo 到 hi 个波的随机起伏，天生接得上"""
    r=np.random.default_rng(seed);f=np.fft.fft2(r.normal(size=(N,N)));k=np.fft.fftfreq(N)*N;ky,kx=np.meshgrid(k*aniso[1],k*aniso[0],indexing='ij');q=np.hypot(kx,ky)
    w=np.exp(-(q/hi)**2)*(1-np.exp(-(q/max(lo,.01))**2));a=np.fft.ifft2(f*w).real;return a/a.std()
Y,X=np.mgrid[0:N,0:N]/N
def cells(pts,warp=0,seed=1,sx=1,sy=1):
    P=np.stack([X*sx,Y*sy],-1)
    if warp:P=P+np.stack([noise(seed,2,9),noise(seed+1,2,9)],-1)*warp
    P=P%[sx,sy];t=cKDTree(pts%[sx,sy],boxsize=[sx,sy]);d,i=t.query(P,k=2);return (d[...,1]-d[...,0]),i[...,0]
def courses(rows,mean,seed,jit=.25,hjit=.12,joint=.012,warp=.002):
    """一皮一皮砌：每皮高低不同，每块长短不同。返回 到缝的距离、每块编号"""
    r=np.random.default_rng(seed);h=1+r.uniform(-hjit,hjit,rows);y=np.r_[0,np.cumsum(h)/h.sum()];y[-1]=1.0001
    wx=X+noise(seed+5,2,12)*warp;wy=(Y+noise(seed+6,2,12)*warp)%1;row=np.searchsorted(y,wy,side='right')-1;row=np.clip(row,0,rows-1)
    d=np.minimum(wy-y[row],y[row+1]-wy);idn=np.zeros((N,N),int)
    for a in range(rows):
        m=max(2,int(round(1/mean)));w=1+r.uniform(-jit,jit,m);x=np.r_[0,np.cumsum(w)/w.sum()];x[-1]=1.0001;off=r.random();s=row==a
        u=(wx[s]+off)%1;c=np.clip(np.searchsorted(x,u,side='right')-1,0,m-1);d[s]=np.minimum(d[s],np.minimum(u-x[c],x[c+1]-u));idn[s]=a*97+c
    return d,idn
def perid(i,seed,n=9999):return np.random.default_rng(seed).normal(size=n)[i%n]
def step(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def arcs(seed,n,r0,r1,w=.02,depth=1):
    """抹刀划过的弧：一道一道，后来的盖住前面的"""
    r=np.random.default_rng(seed);h=np.zeros((N,N))
    for _ in range(n):
        cx,cy=r.random(2);R=r.uniform(r0,r1);a=r.uniform(0,6.28);W=r.uniform(.03,.08)
        dx=(X-cx+.5)%1-.5;dy=(Y-cy+.5)%1-.5;ox,oy=R*np.cos(a),R*np.sin(a);q=np.hypot(dx-ox,dy-oy)-R;l=np.hypot(dx,dy)
        m=np.exp(-(q/W)**2)*np.exp(-(l/(R*.9))**4);h=h*(1-m*.7)+m*(q/W)*depth*r.uniform(.4,1)
    return h
def finish(h,size,mm,tint):
    """h 随便的单位；mm 是起伏的总深度；size 是这张图铺几米"""
    h=h-h.mean();lo,hi=np.percentile(h,[1,99]);hm=h/(hi-lo)*mm/1000;p=size/N
    gx=(np.roll(hm,-1,1)-np.roll(hm,1,1))/(2*p);gy=(np.roll(hm,-1,0)-np.roll(hm,1,0))/(2*p)
    b=np.clip(.5+(h/(hi-lo))*.9,0,1);t=np.clip(.5+tint*.16,0,1)
    return np.dstack([np.clip(.5+gx*1.,0,1),np.clip(.5+gy*1.,0,1),b,t])
def rounded(d,w):return step(0,w,d)**.6
L=[]
def add(name,size,mm,h,t):L.append((name,size,mm,finish(h,size,mm,t)))
n=noise
add('抹平',3.,3.,n(1,.5,3)*1.+arcs(2,60,.15,.5,depth=.9)*.55+n(3,30,90)*.05,n(4,.5,4)*.35)
add('木抹灰泥',2.,8.,n(11,1,5)*.9+arcs(12,130,.06,.22,depth=1.)*.55+n(13,40,150)*.28,n(14,1,6)*.5)
pt=np.random.default_rng(21).random((2600,2));d,i=cells(pt,.002,22);add('甩灰',1.6,14.,rounded(d,.012)*(1+.45*perid(i,23))*1.1+n(24,1,5)*.5+n(25,50,160)*.15,n(26,1,8)*.45+perid(i,27)*.25)
r=np.random.default_rng(31);pt=np.stack([(np.arange(54)%6+r.uniform(-.34,.34,54)+(np.arange(54)//6%2)*.5)/6,(np.arange(54)//6+r.uniform(-.3,.3,54))/9],1);d,i=cells(pt,.006,32)
stone=rounded(d,.045)*(1+.18*perid(i,33));add('石墙刷白灰',2.6,26.,nd.gaussian_filter(stone,5,mode='wrap')*1.+n(34,20,70)*.05+n(35,1,4)*.12,n(36,1,6)*.4)
add('露石',2.6,40.,step(.004,.035,d)*(1+.25*perid(i,33))+n(37,14,60)*.09,perid(i,38)*1.1-(1-step(.004,.018,d))*1.2+n(39,8,40)*.25)
d,i=courses(8,1/5,41,.3,.16);add('方石',3.2,16.,step(.001,.012,d)*(1+.12*perid(i,42))+n(43,10,60)*.08,perid(i,44)*.9-(1-step(.0012,.004,d))*1.1+n(45,3,20)*.25)
d,i=courses(24,1/8,51,.07,.05,warp=.0012);add('清水砖',1.92,9.,step(.0015,.007,d)*(1+.16*perid(i,52))+n(53,30,120)*.1,perid(i,54)*.95-(d<.0032)*-1.6+n(55,2,9)*.3)
rows=5;rr=np.random.default_rng(61);ln=np.abs(((Y+n(62,1,5,(1,4))*.006)*rows)%1-.5);band=(np.floor((Y+n(62,1,5,(1,4))*.006)*rows)%rows).astype(int)
sub=np.sin((Y*rows*5+n(65,1,4)*.05)*6.283)*.12;add('夯土',2.8,14.,-step(.44,.5,ln)*1.2+sub+n(63,8,50)*.22-step(1.9,2.6,n(64,20,60))*.9,perid(band,66)*.9+n(67,2,30,(1,3))*.5)
add('手抹泥',2.4,22.,n(71,1,4)*1.+arcs(72,120,.05,.16,depth=1.2)*.8+n(73,50,150)*.12,n(74,1,7)*.7)
add('拉毛',1.2,9.,np.maximum(n(81,14,34),-.4)*1.+n(82,40,110)*.35+n(83,1,4)*.4,n(84,2,9)*.4)
g=n(91,1,40,(5,.55));g2=n(92,2,90,(9,.5));kn=np.zeros((N,N));kr=np.random.default_rng(93)
ring=np.sin((Y*9+n(94,.5,3,(3,1))*.22)*6.283);add('木纹',1.6,3.5,g*.5+g2*.45+ring*.4,g*.55+ring*.45)
d,i=courses(10,1/12,101,.05,.03,warp=.0008);yy=(Y*10)%1;add('瓦',3.,45.,(1-yy)*1.6+np.cos(((X*12+perid((np.floor(Y*10)).astype(int),102)*.2)%1-.5)*6.283)*.5+perid(i,103)*.18,perid(i,104)*1.-step(.86,1.,yy)*1.5)
d,i=courses(6,1/4,111,.34,.2,warp=.0014);add('石板地',3.6,14.,step(.001,.009,d)*(1+.12*perid(i,112))+n(113,6,40)*.12,perid(i,114)*.9-(1-step(.0015,.0045,d))*1.3+n(115,2,14)*.3)
add('雪',4.,34.,n(121,1,5,(1,2.2))*1.+n(122,6,18,(1,3))*.3+n(123,60,170)*.05,n(124,1,8)*.4)
add('路面',3.,8.,n(131,1,6)*.5+n(132,40,140)*.45,n(133,1,5)*.7+n(134,30,120)*.35)
def planks(n,size,mm,seed):
    """一片一片的板：宽窄差一点，纹路各走各的，接头高低不齐，颜色从同一批木头里来"""
    r=np.random.default_rng(seed);w=1+r.uniform(-.16,.16,n);x=np.r_[0,np.cumsum(w)/w.sum()];x[-1]=1.0001;c=np.clip(np.searchsorted(x,X,side='right')-1,0,n-1);d=np.minimum(X-x[c],x[c+1]-X)*size
    jo=r.random(n);two=r.random(n)<.55;end=np.abs((Y-jo[c]+.5)%1-.5)*size;end=np.where(two[c],end,9);half=np.where(two[c]&((Y-jo[c])%1>.5),n,0);ide=c+half*0
    sh=(r.integers(0,N,n)[c]+np.arange(N)[:,None])%N;xs=(np.arange(N)[None]+c*61)%N
    g=noise(seed+1,1,46,(.55,4))[sh,xs];g2=noise(seed+2,3,100,(.4,7))[sh,xs]
    cup=((X-x[c])/(x[c+1]-x[c])-.5)**2*-.8*r.uniform(-.6,1,n)[c]
    gap=step(.001,.006,np.minimum(d,end));h=gap*1.6+cup+g*.10+g2*.07+r.normal(size=n)[c]*.12
    return h,r.normal(size=n)[c]*.75+g*.42+g2*.2-(1-gap)*1.6
h,t=planks(12,2.4,7.,141);add('木板墙',2.4,7.,h,t)
out=sys.argv[1]
im=np.concatenate([a for *_,a in L],0);Image.fromarray((im*255).round().astype(np.uint8),'RGBA').save(out)
print([(k,s,mm) for k,s,mm,_ in L])
# 看样子：打一束斜光
T=[]
for k,s,mm,a in L:
    nx,ny=-(a[...,0]-.5),-(a[...,1]-.5);nz=1/np.sqrt(1+nx*nx+ny*ny);lum=(nx*-.62+ny*-.45+.64)*nz/.64;c=np.clip(200*lum*(.72+.56*a[...,3]),0,255);T.append(c.astype(np.uint8)[:360,:360])
while len(T)%5:T.append(T[0]*0)
Image.fromarray(np.concatenate([np.concatenate(T[i:i+5],1) for i in range(0,len(T),5)],0)).save(out[:-4]+'_look.png')

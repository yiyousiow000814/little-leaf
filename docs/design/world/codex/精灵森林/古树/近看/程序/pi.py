"""树皮:4 米宽 8 米长,可以接着铺。红=高低 绿=每一片的深浅和木丝 蓝=受光的边"""
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
W,H=1024,2048;g=np.random.default_rng(4);yy,xx=np.mgrid[0:H,0:W];x=xx/W*4.;y=yy/H*8.
def nz(sy,sx,sd):
    a=gaussian_filter(np.random.default_rng(sd).normal(size=(H,W)),(sy,sx),mode='wrap');return a/a.std()
wx=x+.075*nz(60,22,1)+.02*nz(14,6,2);wy=y+.22*nz(50,40,3)
def vor(n,sq,wx,wy,sd):
    r=np.random.default_rng(sd);B=np.array([4.,8.*sq]);P=r.uniform(0,1,(n*6,2))*B;K=[]
    # 疏密差不多但不整齐
    for p in P:
        if len(K)>=n:break
        if not K or np.min(np.linalg.norm((np.array(K)-p+B/2)%B-B/2,axis=1))>.62*np.sqrt(B.prod()/n):K.append(p)
    K=np.array(K);q=np.stack([wx%4.,(wy*sq)%B[1]],-1).reshape(-1,2);d,i=cKDTree(K,boxsize=B).query(q,k=2);return (d[:,1]-d[:,0]).reshape(H,W),i[:,0].reshape(H,W),len(K)
c1,i1,n1=vor(95,.24,wx,wy,5);c2,i2,n2=vor(620,.20,wx+.02*nz(20,5,8),wy,6)
p1=np.clip(c1/.13,0,1)**.55;p2=np.clip(c2/.045,0,1)**.7;fib=nz(26,1.1,11)*.6+nz(60,2.6,12)*.5
lift=np.random.default_rng(7).uniform(-1,1,n1+1)[i1]
h=p1*(.72+.10*lift)+.13*p2*p1+.035*fib*p1;h=(h-h.min())/(h.max()-h.min());h=gaussian_filter(h,.7,mode='wrap')
tone=.5+.16*lift*p1+.07*np.random.default_rng(9).uniform(-1,1,n2+1)[i2]+.055*fib+.07*nz(90,60,14)
hs=gaussian_filter(h,2.2,mode='wrap');gx=np.roll(hs,-2,1)-np.roll(hs,2,1);gy=np.roll(hs,-2,0)-np.roll(hs,2,0);rim=np.clip((gx*.9+gy*.5)*7,0,1)*np.clip((h-.35)*3,0,1)
im=np.stack([h,np.clip(tone,0,1),rim],-1);Image.fromarray((im*255).astype('u1')).save('elder_bark.png');Image.fromarray((im*255).astype('u1')).save('/tmp/rigz/town/elder_bark.png')
c=np.array([150,114,78.])*(.42+.75*h[...,None])*(.6+.8*tone[...,None])+rim[...,None]*np.array([60,50,34.]);Image.fromarray(np.clip(np.hstack([c,c]),0,255).astype('u1')).resize((1024,1024)).save('pi.jpg');print(n1,n2)

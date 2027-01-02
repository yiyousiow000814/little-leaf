import numpy as np,json
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
M={}
def nz(n,sx,sy,sd):
    a=gf(np.random.default_rng(sd).normal(0,1,(n,n)),(sy,sx),mode='wrap');return a/a.std()
def out(k,f,h,st):
    f=np.clip(f,0,1);a=np.where(f<=.0031308,f*12.92,1.055*f**(1/2.4)-.055);Image.fromarray((a*255+.5).astype('u1')).convert('RGB').save(f'/tmp/w/xtex/mq_{k}_a.png');M[k]=float(f.mean())
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*st;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*st;n=np.stack([-dx,dy,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);Image.fromarray(((n*.5+.5)*255+.5).astype('u1')).save(f'/tmp/w/xtex/mq_{k}_n.png')
N=1024
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def dents(n,num,r0,r1,sd,ax=1.5):
    """手绘的小凹坑：上边一道暗，下边一道亮"""
    r=np.random.default_rng(sd);o=np.zeros((n,n));y,x=np.mgrid[-28:29,-28:29].astype(float)
    for _ in range(num):
        q=r.uniform(r0,r1);t=r.normal(0,.35);u=(x*np.cos(t)+y*np.sin(t))/(q*ax*r.uniform(.8,1.5));v=(-x*np.sin(t)+y*np.cos(t))/q;d=np.hypot(u,v)+.12*np.sin(3*np.arctan2(v,u)+r.uniform(0,6))
        k=(1-ss(d,.75,1.05))*np.clip(-.25-v,-1,1)-0;k=np.where(v>.35,(1-ss(abs(d-.95),.05,.28))*.55,k*.9);py,px=r.integers(0,n,2);iy=(np.arange(-28,29)+py)%n;ix=(np.arange(-28,29)+px)%n;o[np.ix_(iy,ix)]+=k*r.uniform(.5,1)
    return o
# 抹灰：很淡的抹刀印，边清楚，不是一团糊
a,b,c,d=nz(N,110,110,1),nz(N,70,16,2),nz(N,26,60,3),nz(N,7,5,21)
out('plaster',.955+.008*a+.012*(ss(b,.75,.95)-.2)-.010*(ss(c,1.0,1.2)-.15)+.016*dents(N,26,3,7,31),b*.5+d*.2,.05)
# 石头：大块平涂，叠两层笔触和几个小坑
a,b,c,d=nz(N,95,70,4),nz(N,30,13,5),nz(N,15,34,15),nz(N,8,3.2,25)
out('stone',.925+.016*a+.036*(ss(b,.55,.72)-.28)-.034*(ss(c,.80,.98)-.2)+.016*(ss(d,1.3,1.6)-.1)+.060*dents(N,70,3,8,41),a+b*.4,.05)
N=512
a,b=nz(N,70,2.6,6),nz(N,90,14,7);out('wood',.88+.050*a+.040*b,a,.07)
a,b=nz(N,70,2.6,8),nz(N,90,14,9);out('paint',.94+.018*a+.016*b,a,.04)
a,b=nz(N,30,30,10),nz(N,8,8,11);out('tile',.92+.040*a+.012*b,b,.07)
json.dump(M,open('/tmp/w/xtex/mean.json','w'));print(M)

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,gaussian_filter1d
D='/tmp/tn/gd/枫林隧道28/贴图/';import os;os.makedirs(D,exist_ok=True);g=np.random.default_rng(5);N=512
n=lambda s,sy=None:(lambda q:(q-q.mean())/q.std())(gaussian_filter(g.normal(size=(N,N)),(sy or s,s),mode='wrap'))
def sv(a,nm):a=.5+a;print(nm,round(a.mean(),3),round(a.std(),3));Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(D+nm+'.png')
q=np.floor(1.6*(n(16,7)+.6*n(7,3.5)));q=(q-q.mean())/q.std();sv(.16*gaussian_filter(q,1.2,mode='wrap')+.05*n(1.5),'石')
sv(.12*n(9)+.10*n(3)+.06*n(1),'土');N=1024;sv(.13*n(5,16)+.11*n(1.6,7)+.07*n(.9,3.5)+.05*n(50),'草');N=512
q=gaussian_filter(g.normal(size=(N,N)),(1.2,40),mode='wrap');sv(.18*q/q.std()+.08*n(50,4),'木')
# 道砟：一颗一颗的石子
from scipy.spatial import cKDTree
m=420;P=g.uniform(0,N,(m,2));Q=np.concatenate([P+[a,b] for a in(-N,0,N) for b in(-N,0,N)]);t=cKDTree(Q);Y,X=np.mgrid[0:N,0:N];d,i=t.query(np.c_[Y.ravel(),X.ravel()],k=2);e=(d[:,1]-d[:,0]).reshape(N,N);c=g.normal(size=m)[i[:,0]%m].reshape(N,N);dy=(Y.ravel()-Q[i[:,0],0]).reshape(N,N);sv(.09*c-.34*np.exp(-e/2.6)-.010*dy+.08,'道砟')
# 洞壁：每 2.4 米 6 层石头，缝细，越远越淡由着色器管
a=np.zeros((N,N));R=6;h=N/R
for r in range(R):
    x=g.uniform(0,40);xs=[]
    L=g.uniform(.75,1.25,4);L=np.cumsum(L/L.sum()*N);off=g.integers(0,N)
    y0,y1=int(r*h),int((r+1)*h)
    for k in range(4):
        x0,x1=int(L[k-1]) if k else 0,int(L[k]);xx=(np.arange(x0,x1)+off)%N;w=np.minimum(np.arange(x1-x0),x1-x0-1-np.arange(x1-x0))[None];v=np.minimum(np.arange(y1-y0),y1-y0-1-np.arange(y1-y0))[:,None];e=np.minimum(w,v);a[np.ix_(range(y0,y1),xx)]=.05+.09*g.normal()-.30*np.exp(-(e/2.2)**2)+.06*np.exp(-((v+0*w-5)/3.)**2)*(np.arange(y1-y0)[:,None]>(y1-y0)/2)
sv(a+.05*n(12,5)+.02*n(2),'洞壁')

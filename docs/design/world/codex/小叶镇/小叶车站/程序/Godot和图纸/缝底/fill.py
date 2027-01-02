# 在石板和墙脚的细缝下面垫一层深色灰浆：先从上往下看哪里是空的，再在那里放比旁边最低处低 1 厘米的小片
import numpy as np, json
from scipy import ndimage as nd
T=np.fromfile('/tmp/x/tri.bin','f4').reshape(-1,3,3).astype(float);C=np.load('/tmp/x/cov.npy');r=.01;z0=-45.;H,W=C.shape
hole=nd.binary_fill_holes(C)&~C;ring=nd.binary_dilation(hole,iterations=7);top=np.full((H,W),-99.)
P=T[:,:,[0,2]].copy();P[:,:,0]/=r;P[:,:,1]=(P[:,:,1]-z0)/r
for p,t in zip(P,T):
  lo=np.maximum(np.floor(p.min(0)).astype(int),0);hi=np.ceil(p.max(0)).astype(int);x1=min(hi[0],W-1);y1=min(hi[1],H-1)
  if x1<lo[0] or y1<lo[1] or not ring[lo[1]:y1+1,lo[0]:x1+1].any():continue
  d=(p[1,0]-p[0,0])*(p[2,1]-p[0,1])-(p[1,1]-p[0,1])*(p[2,0]-p[0,0])
  if abs(d)<.02:continue
  X,Y=np.meshgrid(np.arange(lo[0],x1+1)+.5,np.arange(lo[1],y1+1)+.5)
  b=((X-p[0,0])*(p[2,1]-p[0,1])-(Y-p[0,1])*(p[2,0]-p[0,0]))/d;c=((p[1,0]-p[0,0])*(Y-p[0,1])-(p[1,1]-p[0,1])*(X-p[0,0]))/d
  m=(b>=-1e-6)&(c>=-1e-6)&(b+c<=1+1e-6);h=t[0,1]+b*(t[1,1]-t[0,1])+c*(t[2,1]-t[0,1])
  v=top[lo[1]:y1+1,lo[0]:x1+1];v[m]=np.maximum(v[m],h[m])
U,n=nd.label(hole,np.ones((3,3)));Q=[]
for i,b in enumerate(nd.find_objects(U)):
  if (U[b]==i+1).sum()<2:continue
  y0,y1,a0,a1=b[0].start,b[0].stop,b[1].start,b[1].stop
  for y in range(y0,y1,12):
    for x in range(a0,a1,12):
      s=(slice(y,min(y+12,y1)),slice(x,min(x+12,a1)));m=U[s]==i+1
      if not m.any():continue
      yy,xx=np.where(m);q=(y+yy.min()-3,y+yy.max()+4,x+xx.min()-3,x+xx.max()+4)
      w=top[max(q[0]-3,0):q[1]+3,max(q[2]-3,0):q[3]+3];w=w[w>-50]
      if not len(w):continue
      Q.append([q[2]*r-43,w.min()-.01+4.9,q[0]*r+z0,q[3]*r-43,q[1]*r+z0])
print(len(Q),min(q[1] for q in Q)+65.1,max(q[1] for q in Q)+65.1);json.dump(Q,open('/tmp/x/fill.json','w'))

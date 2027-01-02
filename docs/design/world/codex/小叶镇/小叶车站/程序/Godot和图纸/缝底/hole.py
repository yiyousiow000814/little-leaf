import numpy as np
from scipy import ndimage as nd
T=np.fromfile('/tmp/x/tri.bin','f4').reshape(-1,3,3).astype(float);r=.01;W,H=900,9200;z0=-45.
C=np.zeros((H,W),bool)
P=T[:,:,[0,2]].copy();P[:,:,0]/=r;P[:,:,1]=(P[:,:,1]-z0)/r
lo=np.floor(P.min(1)).astype(int);hi=np.ceil(P.max(1)).astype(int)
ok=(hi[:,0]>=0)&(lo[:,0]<W)&(hi[:,1]>=0)&(lo[:,1]<H)
ar=np.abs((P[:,1,0]-P[:,0,0])*(P[:,2,1]-P[:,0,1])-(P[:,1,1]-P[:,0,1])*(P[:,2,0]-P[:,0,0]));ok&=ar>.02
for p,l,h in zip(P[ok],lo[ok],hi[ok]):
  x0,x1=max(l[0],0),min(h[0],W-1);y0,y1=max(l[1],0),min(h[1],H-1)
  if x1<x0 or y1<y0:continue
  X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5);e=[]
  for i in range(3):
    a,b=p[i],p[(i+1)%3];e.append((b[0]-a[0])*(Y-a[1])-(b[1]-a[1])*(X-a[0]))
  C[y0:y1+1,x0:x1+1]|=((e[0]>=0)&(e[1]>=0)&(e[2]>=0))|((e[0]<=0)&(e[1]<=0)&(e[2]<=0))
np.save('/tmp/x/cov.npy',C);F=nd.binary_fill_holes(C);U,n=nd.label(F&~C);S=nd.sum(F&~C,U,range(1,n+1));B=nd.find_objects(U)
print(n,S.sum()*r*r)
for i in np.argsort(-S)[:25]:
  b=B[i];print(int(S[i]),'cm2 x',round(9290+b[1].start*r,2),round(9290+b[1].stop*r,2),'z',round(7115+z0+b[0].start*r,2),round(7115+z0+b[0].stop*r,2))
from PIL import Image
Image.fromarray((C*255).astype('u1')).resize((450,4600)).save('/tmp/x/cov.png')

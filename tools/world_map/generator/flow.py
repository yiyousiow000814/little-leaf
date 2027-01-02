# natural ground -> where water runs: priority flood with memory of the way out, and the area that drains through every cell
import sys;sys.path.insert(0,'/tmp/h')
import heapq,numpy as np,numba as nb,pickle,scipy.ndimage as ndi
from wl import *
C=6.;G=np.asarray(H,np.float32).copy();sea=~(np.asarray(SD)<0)
c=pickle.load(open('/tmp/h/cany.pkl','rb'));ix=np.ix_(c['gy'],c['gx']);G[ix]=np.where(c['m'],c['z'],G[ix])
G=ndi.gaussian_filter(np.where(sea,-3,G).astype(np.float32),1.2)
@nb.njit
def flood(G,sea):
    h,w=G.shape;n=h*w;to=np.full(n,-1,np.int64);done=np.zeros(n,nb.uint8);order=np.empty(n,np.int64);m=0

    q=[(np.float32(0),np.int64(0))];q.pop()
    for y in range(h):
        for x in range(w):
            if sea[y,x]:
                i=y*w+x;done[i]=1;e=False
                for a in(-1,0,1):
                    for b in(-1,0,1):
                        yy,xx=y+a,x+b
                        if 0<=yy<h and 0<=xx<w and not sea[yy,xx]: e=True
                if e: heapq.heappush(q,(np.float32(-5),np.int64(i)))
    fill=G.copy()
    while q:
        z,i=heapq.heappop(q);order[m]=i;m+=1;y,x=i//w,i%w
        for a in(-1,0,1):
            for b in(-1,0,1):
                yy,xx=y+a,x+b
                if 0<=yy<h and 0<=xx<w:
                    j=yy*w+xx
                    if not done[j]: done[j]=1;to[j]=i;f=G[yy,xx];heapq.heappush(q,(f,np.int64(j)))     # breach: goes on with the true height
    acc=np.ones(n,np.float32)
    for k in range(m-1,-1,-1):
        i=order[k]
        if to[i]>=0: acc[to[i]]+=acc[i]
    return to,acc.reshape(h,w)
to,acc=flood(G,sea);np.savez('/tmp/w/flow.npz',to=to,acc=acc.astype(np.float32),G=G,sea=sea);print(acc.max())

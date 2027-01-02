# no snow-covered lots where the land around is green
import numpy as _np81
from PIL import Image as _Im81
_I81=_np81.asarray(_Im81.open('/tmp/x/site/land.jpg').convert('RGB')).astype(int);_n81=[]
for a in AR:
    if a['k']!='snowlot': continue
    m=_np81.array([_I81[min(_I81.shape[0]-1,int(y/6)),min(_I81.shape[1]-1,int(x/6))] for x,y in a['g'].buffer(14).exterior.coords]).mean(0)
    if m[1]-m[2]>28: a['k']='yard';_n81.append((round(a['g'].centroid.x),round(a['g'].centroid.y)))
print('snow lots on green land now earth',len(_n81),_n81)
def _green81(x,y): m=_np81.mean([_I81[min(_I81.shape[0]-1,int((y+b)/6)),min(_I81.shape[1]-1,int((x+a)/6))] for a in(-14,0,14) for b in(-14,0,14)],0);return m[1]-m[2]>28
_c81=len(PT);PT[:]=[p for p in PT if p[0] not in('snowheap','sled') or not _green81(p[1],p[2])];print('snow heaps and sledges on grass taken away',_c81-len(PT))

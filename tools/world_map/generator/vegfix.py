# wild trees that stand on a carriageway, pavement or path go: vegfix.py wN.pkl site/veg.png
import numpy as np,pickle,shapely,sys
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
im=Image.open(sys.argv[2]);a=np.array(im);v=a[...,0];np.seterr(over='ignore')
def h(i,j,k):
    i=i.astype(np.uint32);j=j.astype(np.uint32);x=i*np.uint32(374761393)+j*np.uint32(668265263)+np.uint32((k*1274126177)&0xffffffff);x=(x^(x>>np.uint32(13)))*np.uint32(1274126177);return (x^(x>>np.uint32(16)))/4294967296
J,I=np.nonzero(v);q=v[J,I];m=h(I,J,1)<np.array([.85,.10,.26,.5])[q&3];I,J=I[m],J[m];T=shapely.STRtree(shapely.points((I+.15+.7*h(I,J,2))*6,(J+.15+.7*h(I,J,3))*6))
S=pickle.load(open(sys.argv[1],'rb'))['surf'];G=[g for u in S['m'].values() for g in u]+list(S['w'])+list(S['f']);b=np.unique(T.query(np.array(G,dtype=object),predicate='dwithin',distance=.4)[1])
a[J[b],I[b],0]=0;Image.fromarray(a).save(sys.argv[2]);print('wild trees off the roads',len(b))

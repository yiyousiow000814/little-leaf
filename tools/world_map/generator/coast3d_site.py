# the page's height picture (12 m grid) takes the coast of the finished 16-bit height map, so the height view and the 3D world agree. Run after gdh.py
import numpy as np,shutil
from PIL import Image;Image.MAX_IMAGE_PIXELS=None
P='/tmp/h/site/height.png'
def run():
    im=Image.open(P);a=np.asarray(im).astype(int).copy();v=np.asarray(Image.open('/tmp/h/gamedata/高度图_16位.png')).astype(float)/50-200
    c=np.loadtxt('/tmp/h/coast3d_heights.csv',delimiter=',',skiprows=1,dtype=int);q=c[(c[:,0]%2==0)&(c[:,1]%2==0)];x,y=q[:,0]//2,q[:,1]//2
    ok=(y<a.shape[0])&(x<a.shape[1]);x,y,h=x[ok],y[ok],v[q[ok,1],q[ok,0]];sea=h<0
    L=np.round(np.maximum(0,h)*20).astype(int);n=a.copy();n[y,x,0]=np.where(sea,0,L//256);n[y,x,1]=np.where(sea,0,L%256);n[y,x,2]=np.where(sea,np.clip(np.round(-h*2),1,255),0)
    Image.fromarray(n.astype(np.uint8),im.mode).save(P);shutil.copy(P,'/tmp/h/gamedata/height.png')
    e=(n[...,0]*256+n[...,1])/20-n[...,2]/2;e=e[y,x]-h;print('page heights: coast posts',len(x),'changed',int((n!=a).any(2).sum()),'sea',int(sea.sum()),'off by p99',np.percentile(abs(e),99),'max',abs(e).max(),'land/sea unlike',int((sea!=(h<0)).sum()))
if __name__=='__main__': run()

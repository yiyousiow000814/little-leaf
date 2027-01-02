"""高速沿线每 20 米是哪个地区、地面什么颜色"""
import os,sys,json,numpy as np
os.environ.setdefault('TUN','高速_6330');sys.path.insert(0,'工作目录/高速/mk')
import shapely as sh
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
W='工作目录/资料/';R=json.load(open(W+'wd/地区和解锁.json'))['地区'];PG=[]
for r in R:
    for ring in r['边界']:
        try:PG.append((r['地区'],sh.Polygon(ring)))
        except Exception:pass
im=np.array(Image.open(W+'page/land.jpg').convert('RGB')).astype(float);K=28008/im.shape[1]
def reg(x,y):
    p=sh.Point(x,y);a=[(g.distance(p),n) for n,g in PG];return min(a)
def col(x,y,w=2):
    i,j=int(y/K),int(x/K);return im[max(0,i-w):i+w+1,max(0,j-w):j+w+1].reshape(-1,3).mean(0)
if __name__=='__main__':
    from lay import cs,_s
    s=np.arange(0,_s[-1],20.);c=cs(s);last=None
    for a,p in zip(s,c):
        d,n=reg(*p)
        if n!=last:print(int(a),n,'%.0f'%d,col(*p).round());last=n
    import colorsys
    print('沙地',[int(a) for a,p in zip(s,c) if (lambda q:q[0]-q[1]>32)(col(*p))][::12])

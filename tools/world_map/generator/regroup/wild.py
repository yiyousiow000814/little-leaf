import numpy as np,pickle
from PIL import Image,ImageDraw
from scipy import ndimage as ndi
from shapely.geometry import box
veg=np.asarray(Image.open('veg.png').convert('RGB'))[...,0]
def I(a):return np.array(a,dtype=np.int64)
def hsh(i,j,k):
    M=0xffffffff;h=(i*374761393+j*668265263+k*1274126177)&M;h=((h^(h>>13))*1274126177)&M;return ((h^(h>>16))&M)/4294967296
Pp=np.array([0,.10,.26,.5]);Rr=np.array([0,4.1,3.4,3.6,5.0,4.2,4.0,3.6,3.0,3.1,4.2,4.3,3.9]+[4]*60)
def trees(x0,y0,x1,y1):
    i,j=np.meshgrid(np.arange(int(x0/6),int(x1/6)+1),np.arange(int(y0/6),int(y1/6)+1));i=i.astype(np.int64);j=j.astype(np.int64);v=veg[j,i];k=(v>0)&(hsh(i,j,1)<Pp[v&3]);i,j,v=i[k],j[k],v[k];t=v>>2
    return np.c_[(i+.15+.7*hsh(i,j,2))*6,(j+.15+.7*hsh(i,j,3))*6,Rr[t]*(.72+.5*hsh(i,j,4)),t]
TK={'round':4,'pine':3.4,'orange_t':3,'palm':4,'sakura':3.8,'redmaple':4,'ginkgo':3.8,'bamboo_t':2.5,'willow':4.5,'birch':3}
G=None
def ours(cx,cy,H,S=1):
    global G
    if G is None:G=pickle.load(open('g.pkl','rb'))
    n=int(2*H*S);im=Image.new('L',(n,n),0);d=ImageDraw.Draw(im);T=trees(cx-H,cy-H,cx+H,cy+H);B=box(cx-H,cy-H,cx+H,cy+H)
    L=[(x,y,r) for x,y,r,t in T]+[(g.x,g.y,TK[p['kind']]*(p.get('scale')or 1)) for g,p in G['小物件'] if p['kind'] in TK and abs(g.x-cx)<H and abs(g.y-cy)<H]
    for x,y,r in L:X,Y,q=(x-cx+H)*S,(y-cy+H)*S,r*S;d.ellipse([X-q,Y-q,X+q,Y+q],fill=1)
    return np.asarray(im),len(L),len(T)
def stat(n,a):
    a=a.astype(bool);a=ndi.binary_opening(a,iterations=1);l,k=ndi.label(ndi.binary_dilation(a,iterations=2));sz=ndi.sum(a,l,range(1,k+1));sz=sz[sz>12];T=sz.sum()
    print('==',n,'cover %.1f%%'%(100*a.mean()),'clumps',len(sz),'per km2 %.0f'%(len(sz)/(a.size/1e6)));print('   树冠面积落在哪种大小的群里%',{k:round(100*sz[(sz>=lo)&(sz<hi)].sum()/T) for k,lo,hi in(('单棵<80',0,80),('小丛80-500',80,500),('树带/小林500-5千',500,5000),('林5千-5万',5000,50000),('大林>5万',50000,1e12))})
    q=a[:a.shape[0]//100*100,:a.shape[1]//100*100].reshape(a.shape[0]//100,100,-1,100).mean((1,3));d=ndi.distance_transform_edt(~a)
    print('   1公顷格 全无树%.0f%% 1-10%%:%.0f%% >60%%:%.0f%% CV %.2f'%(100*(q<.005).mean(),100*((q>=.01)&(q<.1)).mean(),100*(q>.6).mean(),q.std()/q.mean()),'最大空地半径 %.0f'%d.max(),'空地离树中位 %.0f'%np.median(d[d>0]))
if __name__=='__main__':
    for n in('c_cots','c_cots2'):stat(n,np.load(n+'.npy')>3)
    for n,x,y in(('麦丘一带',7403,8556),('南坡/东岔口',10728,7300),('旧城北 田野',10100,8900),('鹿鸣原',26000,9500),('风草',16000,9000)):
        a,k,w=ours(x,y,1500);stat(f'{n} n={k} wild={w}',a);np.save('o_'+n[:2]+'.npy',a)

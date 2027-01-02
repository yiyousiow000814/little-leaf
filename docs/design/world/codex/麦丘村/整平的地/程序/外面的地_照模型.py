# 外面的地_半米一格.png 照模型里的「外面的地」重新算，种草放树跟看到的地一样高
import json,math;import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
src=open('院门能开几度.py').read().split("T=[]")[0];exec(src)
J=d['外面的地'];x0,y0=J['左上角'];st=J['一格'];mn=J['最低'];f=P+J['文件'];im=np.array(Image.open(f)).astype(int);H,W=im.shape;print(im.shape,im.max(),(im>0).sum())
Z=np.full((H,W),-1e9)
cnt=0
for x in N:
    if not x['name'].startswith('外面的地_'):continue
    M=g['meshes'][x['mesh']]
    for p in M['primitives']:
        V=acc(p['attributes']['POSITION'])+np.array(x.get('translation',[0,0,0]));I=acc(p['indices'])[:,0].reshape(-1,3);T=V[I]
        nrm=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);T=T[np.abs(nrm[:,1])>1e-7]
        for t in T:
            cnt+=1;X=(t[:,0]-x0)/st;Y=(t[:,2]-y0)/st
            a,b_=max(0,math.ceil(X.min()-1e-6)),min(W-1,math.floor(X.max()+1e-6));c,e=max(0,math.ceil(Y.min()-1e-6)),min(H-1,math.floor(Y.max()+1e-6))
            if a>b_ or c>e:continue
            gx,gy=np.meshgrid(np.arange(a,b_+1),np.arange(c,e+1));D=(Y[1]-Y[2])*(X[0]-X[2])+(X[2]-X[1])*(Y[0]-Y[2])
            if abs(D)<1e-12:continue
            u=((Y[1]-Y[2])*(gx-X[2])+(X[2]-X[1])*(gy-Y[2]))/D;v=((Y[2]-Y[0])*(gx-X[2])+(X[0]-X[2])*(gy-Y[2]))/D;w=1-u-v
            ok=(u>-1e-4)&(v>-1e-4)&(w>-1e-4);h=u*t[0,1]+v*t[1,1]+w*t[2,1];q=Z[c:e+1,a:b_+1];q[ok]=np.maximum(q[ok],h[ok])
old=np.where(im>0,mn+(im-1)/100,np.nan);have=Z>-1e8
dd=(Z-old)[have&(im>0)];print('三角',cnt,'格',have.sum(),'旧图有而模型没有',((im>0)&~have).sum(),'模型有而旧图没有',(have&(im==0)).sum());print('差>5cm',(abs(dd)>.05).sum(),'最大',abs(dd).max(),'中位',np.median(abs(dd)))
new=im.copy();new[have]=np.round((Z[have]-mn)*100).astype(int)+1
assert new.max()<65536
Image.fromarray(new.astype('u2')).save(f,optimize=True)
k=lambda x,y:mn+(new[round((y-y0)/st),round((x-x0)/st)]-1)/100
print('例',k(7297.11275,8663.31786))

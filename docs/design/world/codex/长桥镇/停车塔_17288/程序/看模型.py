# 直接从 17288.glb 画平行投影的立面图：python3 看模型.py glb 输出.npy文件夹
import sys,numpy as np,rg
def view(T,ax,sx,ay,az,sz,ppm,box,light=(.35,.75,.55)):      # ax 图上往右的轴、sx 方向；ay 往上；az 朝观众
    x0,x1,y0,y1=box;W,H=int((x1-x0)*ppm),int((y1-y0)*ppm);Z=np.full((H,W),-1e9);I=np.ones((H,W,3))*np.array([1,1,1.]);L=np.array(light)/np.linalg.norm(light)
    for V,c in T:
        n=np.cross(V[1]-V[0],V[2]-V[0]);l=np.linalg.norm(n)
        if l<1e-12:continue
        n/=l
        if n[az]*sz<0:n=-n
        if abs(n[az])<1e-6:continue
        nn=np.array([n[ax]*sx,n[ay],n[az]*sz]);k=.74+.30*max(0,nn@np.array([-.45,.55,.7]))
        p=np.c_[(V[:,ax]*sx-x0)*ppm,(y1-V[:,ay])*ppm,V[:,az]*sz];a,b=np.floor(p[:,:2].min(0)).astype(int),np.ceil(p[:,:2].max(0)).astype(int)
        a=np.maximum(a,0);b=np.minimum(b,[W-1,H-1])
        if (b<a).any():continue
        X,Y=np.meshgrid(np.arange(a[0],b[0]+1)+.5,np.arange(a[1],b[1]+1)+.5);d=(p[1,1]-p[2,1])*(p[0,0]-p[2,0])+(p[2,0]-p[1,0])*(p[0,1]-p[2,1])
        if abs(d)<1e-9:continue
        u=((p[1,1]-p[2,1])*(X-p[2,0])+(p[2,0]-p[1,0])*(Y-p[2,1]))/d;v=((p[2,1]-p[0,1])*(X-p[2,0])+(p[0,0]-p[2,0])*(Y-p[2,1]))/d;w=1-u-v
        z=u*p[0,2]+v*p[1,2]+w*p[2,2];S=(slice(a[1],b[1]+1),slice(a[0],b[0]+1));m=(u>=-1e-6)&(v>=-1e-6)&(w>=-1e-6)&(z>Z[S]+1e-4);Z[S]=np.where(m,z,Z[S]);I[S]=np.where(m[...,None],np.clip(c*k,0,1),I[S])
    return I,Z
def load(p):
    T=[]
    for n,m,C,V in rg.tris(p):
        c=np.array(m['pbrMetallicRoughness']['baseColorFactor'][:3]);c=np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055);T+=[(v,c,n) for v in V]
    return T
if __name__=='__main__':
    from PIL import Image
    T=load(sys.argv[1]);P=100;s=2;out=sys.argv[2]
    for nm,ax,sx,az,sz,x in(('正面',0,1,2,1,(-5.3,5.3)),('右面',2,-1,0,1,(-6.2,9.4)),('后面',0,-1,2,-1,(-5.3,5.3))):
        I,Z=view([(v,c) for v,c,_ in T],ax,sx,1,az,sz,P,(*x,-.05,25.1));e=np.zeros(Z.shape)
        for a in(0,1):e=np.maximum(e,np.abs(np.roll(Z,1,a)+np.roll(Z,-1,a)-2*Z)>.03)
        e[:3]=e[-3:]=0;e[:,:3]=e[:,-3:]=0;I=I*(1-.55*e[...,None]);Image.fromarray((I*255).astype('uint8')).save(f'{out}/立面_{nm}.png')

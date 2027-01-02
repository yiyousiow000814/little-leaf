# 各车站共用：把碰撞用的面、栏杆、盒子、盲道、碎石写成 碰撞.glb 和 pack.json（已经转成游戏方向，原点是车站原点）
# 用的人先定义 TR(v)：设计坐标 -> 站内坐标（+X 东，+Z 南），支持 (n,3)
import numpy as np,json,math,os
from scipy import ndimage as nd
CT=[]
def cq(*p):          # 一个四边形的面
    p=np.array(p,float);CT.extend([p[[0,1,2]],p[[0,2,3]]])
def strip(xs,z0,z1,y):          # 一条地面，y(x,z)
    for a,b in zip(xs,xs[1:]):
        f=lambda v,x:v(x) if callable(v) else v
        cq((a,y(a,f(z0,a)),f(z0,a)),(b,y(b,f(z0,b)),f(z0,b)),(b,y(b,f(z1,b)),f(z1,b)),(a,y(a,f(z1,a)),f(z1,a)))
def wall(a,b,y0,y1):cq((a[0],y0,a[1]),(b[0],y0,b[1]),(b[0],y1,b[1]),(a[0],y1,a[1]))
def slope(p,q,w):          # 从 p 到 q 的斜面或平面，宽 w
    if np.hypot(p[0]-q[0],p[2]-q[2])<.01:return
    p,q=np.array(p,float),np.array(q,float);d=q-p;n=np.array([-d[2],0,d[0]]);n/=np.linalg.norm(n);cq(p-n*w/2,q-n*w/2,q+n*w/2,p+n*w/2)
def fence(P,h):
    for a,b in zip(P,P[1:]):a,b=np.array(a,float),np.array(b,float);cq(a,b,b+[0,h,0],a+[0,h,0])
def boxes(M,names,floor,TR,lo=.12,hi=1.7,cell=.10,maxa=6.,inside=None):
    P=[]
    for k in names:
        v=M[k].arrays()[0];t=v.reshape(-1,3,3);n=np.maximum(1,np.ceil(np.abs(t-t[:,[1,2,0]]).max((1,2))/cell)).astype(int).clip(1,40)
        for q in np.unique(n):
            s=t[n==q]
            for i in range(q+1):
                for j in range(q+1-i):P.append(s[:,0]*(i/q)+s[:,1]*(j/q)+s[:,2]*(1-(i+j)/q))
    P=np.concatenate(P);h=P[:,1]-np.array([floor(x,z) for x,z in P[:,[0,2]]]) if len(P)<4e5 else P[:,1]-np.vectorize(floor)(np.round(P[:,0],1),np.round(P[:,2],1));P=P[(h>lo)&(h<hi)]
    if inside is not None:P=P[inside(P)]
    o=np.floor(P[:,[0,2]]/cell).astype(int);mn=o.min(0);g=np.zeros(o.max(0)-mn+1,bool);g[tuple((o-mn).T)]=True;L,n=nd.label(g,np.ones((3,3)));l=L[tuple((o-mn).T)];B=[]
    w=TR(P)
    for i in range(1,n+1):
        q=w[l==i];a,b=q.min(0),q.max(0)
        if (b[0]-a[0])*(b[2]-a[2])>maxa or b[1]-a[1]<.1:continue
        a[1]-=lo;B.append([np.round(a,3).tolist(),np.round(b,3).tolist()])
    return B
def blobs(M,k,TR):
    v=M[k].arrays()[0].reshape(-1,3);o=np.floor(v/.25).astype(int);mn=o.min(0);g_=np.zeros(o.max(0)-mn+1,bool);g_[tuple((o-mn).T)]=True;L_,n_=nd.label(g_,np.ones((3,3,3)));l_=L_[tuple((o-mn).T)];r=[]
    for i in range(1,n_+1):
        q=v[l_==i];a,b=q.min(0),q.max(0);c=TR(np.array([(a+b)/2]))[0]
        if (b-a).max()<1.2:r.append([*np.round(c,3).tolist(),round(float((b-a).max()),2)])
    return r
def along(f,x0,x1,step,TR,mid=True):          # 沿着边每 step 一件：[x,y,z,绕Y转多少度]，零件的长边是 +X
    R=[];n=int(round((x1-x0)/step));x=x0+(x1-x0-n*step)/2
    for i in range(n):
        a,b=TR(np.array([f(x+i*step),f(x+(i+1)*step)],float));c=(a+b)/2 if mid else a;d=b-a;R.append([round(float(c[0]),3),round(float(c[1]),3),round(float(c[2]),3),round(math.degrees(math.atan2(-d[2],d[0])),2)])
    return R
def gray(CT,TR,path):          # 碰撞面写成 glb
    import struct
    v=TR(np.array(CT,float).reshape(-1,3)).astype('f4');b=v.tobytes();J=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0)],meshes=[dict(primitives=[dict(attributes=dict(POSITION=0))])],accessors=[dict(bufferView=0,componentType=5126,count=len(v),type='VEC3',min=v.min(0).tolist(),max=v.max(0).tolist())],bufferViews=[dict(buffer=0,byteLength=len(b))],buffers=[dict(byteLength=len(b))])
    j=json.dumps(J).encode();j+=b' '*(-len(j)%4);open(path,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(b))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\0')+b)

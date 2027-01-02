# 软的家具：鼓起来的坐垫、靠垫，和从沙发新款模型读进来的沙发（furniture/沙发/新款模型）。后面的车站都可以用
import json,struct,math,numpy as np
import os;SOFA_DIR=os.environ.get('SOFA','沙发/新款模型/')
def _tri(m,V,N,I,c,k=0.):
    Z=np.zeros((3,2))
    for t in I:m.tri(V[t],N[t],c,Z,k)
def puff(f,x0,x1,y0,y1,z0,z1,c,n=7,flat=.16,seam=True):          # 鼓的坐垫：中间高、四边收圆，腰上一圈滚边
    V,N,I=[],[],[];X,Y,Z_=(x1-x0)/2,(y1-y0)/2,(z1-z0)/2;cx,cy,cz=(x0+x1)/2,(y0+y1)/2,(z0+z1)/2;r=min(X,Z_)*.34
    q=np.r_[-1.,np.linspace(-1+.5*r/X,-1+r/X,2),np.linspace(-1+r/X,1-r/X,n)[1:-1],np.linspace(1-r/X,1-.5*r/X,2),1.]
    w=np.r_[-1.,np.linspace(-1+.5*r/Z_,-1+r/Z_,2),np.linspace(-1+r/Z_,1-r/Z_,n)[1:-1],np.linspace(1-r/Z_,1-.5*r/Z_,2),1.]
    def P(u,v):          # 角上收圆
        x,z=u*X,v*Z_;dx,dz=max(0,abs(x)-(X-r)),max(0,abs(z)-(Z_-r));d=math.hypot(dx,dz)
        if dx and dz and d:s=max(dx,dz)/d;x,z=math.copysign(X-r+dx*s,x),math.copysign(Z_-r+dz*s,z);d=max(dx,dz)
        e=min(1,d/r);h=math.sqrt(max(0,1-e**2.4));return x,z,h*(1-flat)+flat*h*(1-(u*u)**1.5)*(1-(v*v)**1.5)
    for s in(1,-1):
        b=len(V);G=[[P(u,v) for v in w] for u in q];A=np.array([[(cx+x,cy+s*Y*h,cz+z) for x,z,h in g] for g in G])
        du,dv=np.gradient(A,axis=0),np.gradient(A,axis=1);nn=np.cross(dv,du)*s;nn/=np.linalg.norm(nn,axis=2)[:,:,None]+1e-9
        edge=np.array([[h<.02 for _,_,h in g] for g in G]);out=A-[cx,cy,cz];out[:,:,1]=0;out/=np.linalg.norm(out,axis=2)[:,:,None]+1e-9;nn[edge]=out[edge]
        V+=[f.p(*p) for p in A.reshape(-1,3)];N+=[f.d(*p) for p in nn.reshape(-1,3)];k=len(w)
        for i in range(len(q)-1):
            for j in range(k-1):
                a=b+i*k+j;I+=[(a,a+1,a+k+1),(a,a+k+1,a+k)] if s>0 else [(a,a+k+1,a+1),(a,a+k,a+k+1)]
    _tri(f.m,np.array(V),np.array(N),np.array(I),np.clip(c,0,1))
    if seam:
        R=[(u,-1.) for u in q]+[(1.,v) for v in w[1:]]+[(u,1.) for u in q[::-1][1:]]+[(-1.,v) for v in w[::-1][1:]];f.tb([(cx+P(u,v)[0],cy,cz+P(u,v)[1]) for u,v in R],.0055,np.clip(c*.78,0,1),0.,5,False)
def pillow(f,w,h,t,c,c2=None):          # 靠垫：四个尖角、中间鼓；c2 = 两道宽条
    n=10;q=np.linspace(-1,1,n+1)
    for s in(1,-1):
        A=np.array([[(u*w/2*(1-.07*(1-v*v)*0-.06*(1-v*v)),h/2+v*h/2*(1-.06*(1-u*u)),s*t/2*((1-u*u)*(1-v*v))**.42) for v in q] for u in q]);du,dv=np.gradient(A,axis=0),np.gradient(A,axis=1);nn=np.cross(du,dv)*s;nn/=np.linalg.norm(nn,axis=2)[:,:,None]+1e-9
        V=np.array([f.p(*p) for p in A.reshape(-1,3)]);N=np.array([f.d(*p) for p in nn.reshape(-1,3)])
        for i in range(n):
            I=[]
            for j in range(n):a=i*(n+1)+j;I+=[(a,a+n+2,a+1),(a,a+n+1,a+n+2)] if s>0 else [(a,a+1,a+n+2),(a,a+n+2,a+n+1)]
            _tri(f.m,V,N,np.array(I),np.clip(c if c2 is None or i%5 not in(1,2) else c2,0,1))
def sofa_new(f,name,cols,scale=1.,z=.42):          # cols：按模型里材质的顺序给颜色；没给的用原来的
    b=open(SOFA_DIR+name+'.glb','rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[28+n:]
    def acc(i):a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];t={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']];k={'VEC3':3,'SCALAR':1,'VEC2':2}[a['type']];return np.frombuffer(B,t,a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
    for i,p in enumerate(J['meshes'][0]['primitives']):
        if i>=len(cols) or cols[i] is None:continue
        P=acc(p['attributes']['POSITION'])*scale;N=acc(p['attributes']['NORMAL']);I=acc(p['indices']).reshape(-1,3).astype(int);V=np.array([f.p(x,y,q+z*scale) for x,y,q in P]);M=np.array([f.d(*q) for q in N])
        c=cols[i]
        if callable(c):
            U=P[I].mean(1)
            for t,u in zip(I,U):f.m.tri(V[t],M[t],np.clip(c(u),0,1),np.zeros((3,2)),0.)
        else:_tri(f.m,V,M,I,np.clip(c,0,1))

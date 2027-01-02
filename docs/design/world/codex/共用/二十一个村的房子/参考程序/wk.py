# 不用 Blender 的小工具：把面收进 M，再写成 GLB。坐标：u 沿门面往右，v 往街，z 往上
import math,random,json,struct
import numpy as np
M={}
def reset():M.clear()
def face(m,P,uv=None,sm=False):M.setdefault(m,[]).append([tuple(map(float,p)) for p in P])
def puff(*a,**k):pass
class Fr:
    def __init__(s,x,y,a,z=0):s.x,s.y,s.a,s.z=x,y,a,z;s.c,s.s=math.cos(a),math.sin(a)
    def __call__(s,u,v,z):return(s.x+u*s.c-v*s.s,s.y+u*s.s+v*s.c,s.z+z)
    def box(s,m,u0,v0,z0,u1,v1,z1,skip=''):
        q=s
        face(m,[q(u1,v1,z0),q(u0,v1,z0),q(u0,v1,z1),q(u1,v1,z1)]);face(m,[q(u0,v0,z0),q(u1,v0,z0),q(u1,v0,z1),q(u0,v0,z1)]);face(m,[q(u0,v1,z0),q(u0,v0,z0),q(u0,v0,z1),q(u0,v1,z1)]);face(m,[q(u1,v0,z0),q(u1,v1,z0),q(u1,v1,z1),q(u1,v0,z1)]);face(m,[q(u0,v0,z1),q(u1,v0,z1),q(u1,v1,z1),q(u0,v1,z1)])
    def quad(s,m,P,uv=None):face(m,[s(*p) for p in P])
    def cyl(s,m,p,q,r,n=10,r2=None,cap=True):cyl(m,s(*p),s(*q),r,n,r2,cap)
    def ball(s,m,p,r,sq=1,n=10):ball(m,s(*p),r,sq,n)
def cyl(m,a,b,r,n=10,r2=None,cap=True):
    d=[b[i]-a[i] for i in range(3)];l=math.sqrt(sum(x*x for x in d))
    if l<1e-6:return
    d=[x/l for x in d];t=(1,0,0) if abs(d[0])<.8 else (0,1,0);X=lambda p,q:(p[1]*q[2]-p[2]*q[1],p[2]*q[0]-p[0]*q[2],p[0]*q[1]-p[1]*q[0]);u=X(d,t);k=math.sqrt(sum(x*x for x in u));u=[x/k for x in u];w=X(d,u);r2=r if r2 is None else r2
    R=lambda c,r:[tuple(c[j]+(u[j]*math.cos(math.tau*i/n)+w[j]*math.sin(math.tau*i/n))*r for j in range(3)) for i in range(n)]
    A,B=R(a,r),R(b,r2)
    for i in range(n):face(m,[A[i],A[(i+1)%n],B[(i+1)%n],B[i]])
    if cap:face(m,B);face(m,A[::-1])
def ball(m,c,r,sq=1,n=10,jit=0):
    k=max(4,n//2+1);R=[[(c[0]+r*math.sin(math.pi*j/k)*math.cos(math.tau*i/n),c[1]+r*math.sin(math.pi*j/k)*math.sin(math.tau*i/n),c[2]+r*sq*math.cos(math.pi*j/k)) for i in range(n)] for j in range(k+1)]
    for j in range(k):
        for i in range(n):face(m,[R[j][i],R[j+1][i],R[j+1][(i+1)%n],R[j][(i+1)%n]])
def glb(path,col,o=(0,0,0)):       # y 往上，北是 -z；原点在 o
    bv,ac,pr,mt=[],[],[],[];B=bytearray()
    for m,F in M.items():
        T=[t for f in F for i in range(1,len(f)-1) for t in(f[0],f[i],f[i+1])];V=np.array(T,float)-np.array(o);V=np.stack([V[:,0],V[:,2],V[:,1]],1).astype('<f4');N=np.cross(V[1::3]-V[::3],V[2::3]-V[::3]);l=np.linalg.norm(N,axis=1);ok=l>1e-9
        V=V.reshape(-1,3,3)[ok].reshape(-1,3);N=np.repeat(N[ok]/l[ok][:,None],3,0).astype('<f4')
        if not len(V):continue
        for A,mm in((V,True),(N,False)):
            bv.append(dict(buffer=0,byteOffset=len(B),byteLength=A.nbytes,target=34962));a=dict(bufferView=len(bv)-1,componentType=5126,count=len(A),type='VEC3')
            if mm:a.update(min=[float(x) for x in A.min(0)],max=[float(x) for x in A.max(0)])
            ac.append(a);B+=A.tobytes()
        h=col.get(m,'#b0a898').lstrip('#');c=[(int(h[i:i+2],16)/255)**2.2 for i in(0,2,4)];mt.append(dict(name=m,doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=c+[1],metallicFactor=0,roughnessFactor=.9),**({'emissiveFactor':c} if m[:3]=='glo' else {})));pr.append(dict(attributes=dict(POSITION=len(ac)-2,NORMAL=len(ac)-1),material=len(mt)-1))
    J=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0)],meshes=[dict(primitives=pr)],materials=mt,accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(B))]);j=json.dumps(J,ensure_ascii=False,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
    open(path,'wb').write(struct.pack('<4sII',b'glTF',2,12+8+len(j)+8+len(B))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(B),b'BIN\0')+bytes(B))

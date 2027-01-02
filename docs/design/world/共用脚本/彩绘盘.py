# python3 彩绘盘.py 出的.glb    墙_圆号志：原来是圆圈加一条横杠，像禁止通行；改成手绘的花盘。名字、大小（.42 米）、挂法、三个换色位不变
import numpy as np,json,struct,sys
from math import pi,cos,sin
CREAM=(.9131,.8632,.7454);C1=(.2542,.2542,.0782);C2=(.6,.2,.1);C3=(.75,.45,.06);T=[]   # 每个三角：三点、颜色、换色位、深浅
def add(P,F,c,s,k=1.): [T.append(([P[i] for i in f],c,s,k)) for f in F]
def ring(r0,z0,r1,z1,c,s,k=1.,n=36,wave=0.):
    a=np.arange(n)*2*pi/n;q=lambda r,z,w:[(r*(1+w*cos(12*t))*cos(t),r*(1+w*cos(12*t))*sin(t),z) for t in a];P=q(r0,z0,0)+q(r1,z1,wave);F=[]
    for i in range(n): j=(i+1)%n;F+=[(i,n+i,n+j),(i,n+j,j)]
    add(P,F,c,s,k)
def disc(cx,cy,r,z,c,s,n=10,dome=.002,k=1.): P=[(cx,cy,z+dome)]+[(cx+r*cos(t),cy+r*sin(t),z) for t in np.arange(n)*2*pi/n];add(P,[(0,1+i,1+(i+1)%n) for i in range(n)],c,s,k)
def petal(a,r0,r1,w,z,c,s,k=1.):
    t=np.linspace(0,1,6);L=[(r0+(r1-r0)*q,w*sin(pi*q**.8)) for q in t];P=[(x,-y) for x,y in L]+[(x,y) for x,y in L[-2:0:-1]];m=((r0+r1)/2,0);R=lambda p,z:(p[0]*cos(a)-p[1]*sin(a),p[0]*sin(a)+p[1]*cos(a),z);V=[R(m,z+.0016)]+[R(p,z) for p in P];n=len(P);add(V,[(0,1+i,1+(i+1)%n) for i in range(n)],c,s,k)
# 盘身：背、外边、斜的盘沿、盘心
ring(.0001,.005,.150,.005,CREAM,0,.86);ring(.150,.005,.2085,.021,CREAM,0,.86);ring(.2085,.021,.2095,.0255,C1,1,.9)
ring(.2095,.0255,.172,.0215,C1,1);ring(.172,.0215,.140,.0125,CREAM,0);ring(.140,.0125,.0001,.0115,CREAM,0)
for i in range(16): t=(i+.5)*2*pi/16;disc(.1905*cos(t),.1905*sin(t),.0075,.0262,CREAM,0,8,.001)     # 盘沿一圈小白点
for i in range(8): petal(i*pi/4,.030,.122,.021,.0168,C2,2)
for i in range(8): petal((i+.5)*pi/4,.062,.136,.0095,.0158,C1,1)
for i in range(8): t=(i+.5)*pi/4;disc(.048*cos(t),.048*sin(t),.0062,.0162,C3,3,7,.001)
disc(0,0,.027,.0205,C3,3,16,.004);ring(.0255,.0205,.027,.0120,C3,3,.9,16)
# 写 glb：正面朝 +z
K={};X=[];I=[]
for P,c,s,k in T:
    P=np.array(P,float);n=np.cross(P[1]-P[0],P[2]-P[0]);l=np.linalg.norm(n)
    if l<1e-10: continue
    n/=l
    if (n[2]<0)!=(P[:,2].max()<.0052 or (k==.86)): P=P[::-1];n=-n
    for p in P:
        q=(*np.round(p,5),*np.round(n,2),*c,float(s),k)
        if q not in K: K[q]=len(X);X.append(q)
        I.append(K[q])
X=np.array(X,'f4');I=np.array(I,'u2');B=b'';bv=[];ac=[]
def put(a,ty,ct,tg,mm=False):
    global B
    bv.append(dict(buffer=0,byteOffset=len(B),byteLength=a.nbytes,target=tg));d=dict(bufferView=len(bv)-1,componentType=ct,count=len(a),type=ty)
    if mm: d['min'],d['max']=[float(v) for v in a.min(0)],[float(v) for v in a.max(0)]
    B+=a.tobytes();B+=b'\0'*(-len(B)%4);ac.append(d);return len(ac)-1
c_=lambda a:np.ascontiguousarray(a);at=dict(POSITION=put(c_(X[:,:3]),'VEC3',5126,34962,True),NORMAL=put(c_(X[:,3:6]),'VEC3',5126,34962),COLOR_0=put(c_(X[:,6:9]),'VEC3',5126,34962),TEXCOORD_0=put(c_(X[:,9:11]),'VEC2',5126,34962));i=put(I,'SCALAR',5123,34963)
J=dict(asset=dict(version='2.0',generator='little-leaf'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(children=[1]),dict(name='换色',mesh=0)],materials=[dict(pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.9),doubleSided=True,name='换色')],meshes=[dict(primitives=[dict(mode=4,attributes=at,indices=i,material=0)])],accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(B))])
j=json.dumps(J,ensure_ascii=False).encode();j+=b' '*(-len(j)%4);open(sys.argv[1],'wb').write(struct.pack('<4sIIII',b'glTF',2,28+len(j)+len(B),len(j),0x4E4F534A)+j+struct.pack('<II',len(B),0x004E4942)+B);print(len(I)//3,'面',X[:,:3].min(0),X[:,:3].max(0))

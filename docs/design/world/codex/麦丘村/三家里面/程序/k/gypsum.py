# 平石膏天花板，按房间大小自动生成。只要 numpy，不用 Blender。单位米；x、y 是平面，z 往上，地板 z=0
#   from 平天花板 import *
#   R=room([(0,0),(4.2,0),(4.2,3.6),(0,3.6)], h=2.60, lamps=[(2.1,1.8)], pipes=[(3.9,3.3,.07)], notches=[[(1.2,3.6),(1.2,3.2),(2.2,3.2),(2.2,3.6)]])
#   write_glb('顶_客厅.glb',R)        # 或 R['V'],R['F'],R['N'],R['UV'],R['C'] 自己拿去用
# 轮廓：墙面里面这一圈，逆时针，可以有缺角；notches：一直到顶、贴着墙的东西（烟道、柜子），从墙上开始、逆时针走进屋里再回到墙上；不贴墙的烟管放 pipes
import math,json,struct
import numpy as np
COLOR='#f9f4e8';ROUGH=.92;TEX=1.9          # 石膏本色；粗糙；一张抹痕图几米
CORNICE=.062;ROSE=.118;ROSE_H=.0225        # 线脚离墙和往下都是这么多；灯座半径；灯座厚（灯的挂点 = h-.0215，绳子照这个剪短）
_t=np.linspace(.18,math.pi/2,7)
PROFILE=[(-.004,-.062),(.006,-.062),(.009,-.060),(.0102,-.056),(.0102,-.050),(.015,-.0475)]+[(.053-.038*math.cos(t),-.0475+.0355*math.sin(t)) for t in _t]+[(.059,-.0115),(.0625,-.009),(.064,-.005),(.064,.004)]
ROSE_P=[(.118,.002),(.118,-.006),(.1165,-.0095),(.112,-.011),(.096,-.0115),(.092,-.0125),(.089,-.016),(.080,-.0205),(.066,-.0225),(0,-.0225)][::-1]
def collar(q):return [(q+.038,.002),(q+.038,-.008),(q+.036,-.012),(q+.030,-.0145),(q+.006,-.0165),(q-.004,-.0165)][::-1]       # 烟管的套圈，q=烟管半径
def profile(size=CORNICE):k=size/CORNICE;return [(d*k if d>0 else d,z*k if z<0 else z) for d,z in PROFILE]
def clean(P):       # 去掉重复的点和在一条直线上的点
    P=[np.array(p,float) for p in P];Q=[]
    for p in P:
        if not Q or np.linalg.norm(p-Q[-1])>1e-4:Q.append(p)
    if np.linalg.norm(Q[0]-Q[-1])<1e-4:Q.pop()
    cr=lambda a,b:a[0]*b[1]-a[1]*b[0]
    Q=[q for i,q in enumerate(Q) if abs(cr(q-Q[i-1],Q[(i+1)%len(Q)]-q))>1e-7]
    if sum(cr(Q[i-1],Q[i]) for i in range(len(Q)))<0:Q=Q[::-1]
    return Q
def put_notch(P,n):       # 把贴墙的东西接进轮廓
    P=clean(P);n=[np.array(q,float) for q in n]
    for i in range(len(P)):
        a,b=P[i],P[(i+1)%len(P)];t=(b-a)/np.linalg.norm(b-a);m=np.array([-t[1],t[0]]);L=np.linalg.norm(b-a);d=[(q-a)@m for q in n];u=[(q-a)@t for q in n]
        if min(d)<.09 and min(d)>-.5 and min(u)>-.02 and max(u)<L+.02 and max(d)>.03:
            if u[0]>u[-1]:n,d,u=n[::-1],d[::-1],u[::-1]
            k=[j for j in range(len(n)) if d[j]>.03];c=[a+t*u[k[0]]]+[n[j] for j in k]+[a+t*u[k[-1]]];return clean(P[:i+1]+c+P[i+1:])
    raise ValueError('这个东西没有贴着哪一面墙：%s'%[q.round(2).tolist() for q in n])
def sweep(P,pr,h):       # 线脚沿轮廓走一圈，转角斜接。回传 点, 四边形
    P=clean(P);n=len(P);V=[];m=len(pr)
    for i in range(n):
        a,b,c=P[i-1],P[i],P[(i+1)%n];t1=(b-a)/np.linalg.norm(b-a);t2=(c-b)/np.linalg.norm(c-b);n1=np.array([-t1[1],t1[0]]);n2=np.array([-t2[1],t2[0]]);k=(n1+n2)/max(.25,1+n1@n2);V+=[(*(b+k*d),h+z) for d,z in pr]
    return V,[(i*m+j+1,((i+1)%n)*m+j+1,((i+1)%n)*m+j,i*m+j) for i in range(n) for j in range(m-1)]
def inside(P,x,y):
    r=np.zeros(np.shape(x),bool)
    for i in range(len(P)):
        a,b=P[i-1],P[i]
        if abs(a[1]-b[1])>1e-9:r^=((a[1]>y)!=(b[1]>y))&(x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])
    return r
def wall_dist(P,x,y):
    d=np.full(np.shape(x),9.)
    for i in range(len(P)):a,b=P[i-1],P[i];t=b-a;u=np.clip(((x-a[0])*t[0]+(y-a[1])*t[1])/(t@t),0,1);d=np.minimum(d,np.hypot(x-a[0]-u*t[0],y-a[1]-u*t[1]))
    return d
def room(outline,h=2.60,lamps=(),pipes=(),notches=(),size=CORNICE,shadow=.16):
    P=clean(outline)
    for n in notches:P=put_notch(P,n)
    V=[];F=[];N=[];UV=[];C=[]
    def add(v,f,smooth=40):       # 每个面自己的点；夹角小的连着算法线
        v=np.array(v,float);fs=[q for q in f if len(set(q))>2];fn=[]
        for q in fs:
            e=np.zeros(3)
            for i in range(len(q)):e+=np.cross(v[q[i-1]],v[q[i]])
            fn.append(e/max(np.linalg.norm(e),1e-12))
        at={}
        for i,q in enumerate(fs):
            for j in q:at.setdefault(j,[]).append(i)
        for i,q in enumerate(fs):
            b=len(V)
            for j in q:
                s=sum(fn[k] for k in at[j] if fn[k]@fn[i]>math.cos(math.radians(smooth)));s=s/np.linalg.norm(s);V.append(v[j]);N.append(s);ax=int(np.argmax(abs(fn[i])));o=[k for k in range(3) if k!=ax];UV.append((v[j][o[0]]/TEX,v[j][o[1]]/TEX))
            F.extend((b,b+k,b+k+1) for k in range(1,len(q)-1))
    # 板：每 15 厘米一格，靠墙一圈细；边藏在线脚后面
    x0,y0=np.min(P,0);x1,y1=np.max(P,0);e=np.array([0,.066,.10,.15,.22])*max(1,size/CORNICE)
    def line(a,b,cs):
        L=set()
        for c in cs:L|={c,*[c+q for q in e],*[c-q for q in e]}
        L|=set(np.linspace(a,b,max(2,int((b-a)/.15)+1)));L=sorted(q for q in L if a-1e-9<=q<=b+1e-9);K=[L[0]]
        for q in L[1:]:
            if q-K[-1]>.004:K.append(q)
        K[-1]=b;return K
    X=line(x0,x1,[p[0] for p in P]);Y=line(y0,y1,[p[1] for p in P]);v=[(x,y,h) for x in X for y in Y];ny=len(Y);f=[]
    for i in range(len(X)-1):
        cx=np.full(ny-1,(X[i]+X[i+1])/2);cy=(np.array(Y[:-1])+Y[1:])/2;ok=inside(P,cx,cy)|(wall_dist(P,cx,cy)<size*.9)
        f+=[((i+1)*ny+j,i*ny+j,i*ny+j+1,(i+1)*ny+j+1) for j in range(ny-1) if ok[j]]
    add(v,f);nb=len(V);add(*sweep(P,profile(size),h));nc=len(V)
    for x,y,pr in [(x,y,ROSE_P) for x,y in lamps]+[(x,y,collar(q)) for x,y,q in pipes]:
        s=56;m=len(pr);v=[(x+r*math.cos(2*math.pi*i/s),y+r*math.sin(2*math.pi*i/s),h+z) for i in range(s) for r,z in pr];add(v,[tuple((i*m+j,i*m+j+1,((i+1)%s)*m+j+1,((i+1)%s)*m+j)[::-1]) if pr[j][0]>1e-6 else (((i+1)%s)*m+j+1,i*m+j+1,i*m+j) for i in range(s) for j in range(m-1)])
    V=np.array(V);d=wall_dist(P,V[:,0],V[:,1]);q=shadow*np.exp(-np.maximum(d-size*.6,0)/.13);q[nc:]=0;q[nb:nc]=shadow*(.55+.45*np.clip((h-V[nb:nc,2])/size,0,1))       # 墙边一圈淡淡的影子
    C=np.stack([1-q,1-1.05*q,1-.97*q],1);return dict(V=V,F=np.array(F,int),N=np.array(N),UV=np.array(UV),C=C,outline=[p.round(4).tolist() for p in P],h=h)
def write_glb(path,R,name='顶',mat='gyp'):       # y 往上（Godot、glTF）；颜色在顶点里，只有影子，材质另外给
    T=lambda a:np.stack([a[:,0],a[:,2],-a[:,1]],1).astype('<f4');B=[T(R['V']),T(R['N']),R['UV'].astype('<f4'),np.concatenate([R['C'],np.ones((len(R['C']),1))],1).astype('<f4'),R['F'].astype('<u4').ravel()];b=b'';vw=[];ac=[]
    for i,a in enumerate(B):
        vw.append(dict(buffer=0,byteOffset=len(b),byteLength=a.nbytes,target=34962 if i<4 else 34963));d=dict(bufferView=i,componentType=5126 if i<4 else 5125,count=len(a),type=['VEC3','VEC3','VEC2','VEC4','SCALAR'][i])
        if i==0:d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        ac.append(d);b+=a.tobytes()
    lin=[((int(COLOR[i:i+2],16)/255+.055)/1.055)**2.4 for i in(1,3,5)]
    J=json.dumps(dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name=name)],meshes=[dict(name=name,primitives=[dict(attributes=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2,COLOR_0=3),indices=4,material=0)])],materials=[dict(name=mat,pbrMetallicRoughness=dict(baseColorFactor=[*lin,1],metallicFactor=0,roughnessFactor=ROUGH))],accessors=ac,bufferViews=vw,buffers=[dict(byteLength=len(b))]),ensure_ascii=False).encode()
    J+=b' '*(-len(J)%4);open(path,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(J)+len(b))+struct.pack('<I4s',len(J),b'JSON')+J+struct.pack('<I4s',len(b),b'BIN\0')+b)
if __name__=='__main__':       # 试一间：python3 平天花板.py 4.2 3.6 2.60 出来.glb
    import sys
    w,d,h=map(float,sys.argv[1:4]);R=room([(0,0),(w,0),(w,d),(0,d)],h,lamps=[(w/2,d/2)]);write_glb(sys.argv[4],R);print('点',len(R['V']),'三角形',len(R['F']))

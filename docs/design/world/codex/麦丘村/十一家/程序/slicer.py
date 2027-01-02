# 把 glb 按一个平面切开，得到真实的剖线。cut(路径, 轴 0/2, 位置) 返回 [(a,y),(b,y)] 线段，a 是另一根横轴
import json,struct,numpy as np
def tris(p):
    b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[28+n:];T=[]
    def acc(i):
        a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];dt={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];s=v.get('byteStride',0);o=v.get('byteOffset',0)+a.get('byteOffset',0);w=np.dtype(dt).itemsize*k
        if s and s!=w:return np.stack([np.frombuffer(B,dt,k,o+j*s) for j in range(a['count'])])
        return np.frombuffer(B,dt,a['count']*k,o).reshape(-1,k)
    def walk(i,M):
        q=J['nodes'][i];N=np.eye(4)
        if 'matrix' in q:N=np.array(q['matrix']).reshape(4,4).T
        else:
            x,y,z,w=q.get('rotation',[0,0,0,1]);R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]);N[:3,:3]=R*np.array(q.get('scale',[1,1,1]));N[:3,3]=q.get('translation',[0,0,0])
        M=M@N
        if 'mesh' in q:
            for r in J['meshes'][q['mesh']]['primitives']:
                P=acc(r['attributes']['POSITION'])@M[:3,:3].T+M[:3,3];I=acc(r['indices']).ravel() if 'indices' in r else np.arange(len(P));T.append(P[I.astype(int)].reshape(-1,3,3))
        for c in q.get('children',[]):walk(c,M)
    for i in J['scenes'][J.get('scene',0)]['nodes']:walk(i,np.eye(4))
    return np.concatenate(T)
def cut(p,ax,at,off=(0,0,0)):
    t=tris(p)+np.array(off);d=t[:,:,ax]-at-1e-6;s=d>0;t,d,s=[q[(s.any(1))&(~s.all(1))] for q in(t,d,s)];o=2-ax;out=[]
    for P,D_,S_ in zip(t,d,s):
        e=[P[i]+(P[j]-P[i])*D_[i]/(D_[i]-D_[j]) for i,j in((0,1),(1,2),(2,0)) if S_[i]!=S_[j]]
        out.append([(e[0][o],e[0][1]),(e[1][o],e[1][1])])
    return out

def side_colours(p):
    """门扇外面、里面各自的颜色（按面积平均，sRGB #RRGGBB）；只算木和漆，街在 +Z"""
    b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[28+n:];S={1:[],-1:[]}
    def acc(i):
        a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];dt={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];s=v.get('byteStride',0);o=v.get('byteOffset',0)+a.get('byteOffset',0);w=np.dtype(dt).itemsize*k
        q=np.stack([np.frombuffer(B,dt,k,o+j*s) for j in range(a['count'])]) if s and s!=w else np.frombuffer(B,dt,a['count']*k,o).reshape(-1,k)
        return q.astype(float)/({'<u2':65535,'u1':255}[dt] if a.get('normalized') else 1)
    for m in J['meshes']:
        for r in m['primitives']:
            nm=J['materials'][r['material']]['name'] if 'material' in r else ''
            if not any(z in nm for z in('wood','paint','boards')) or 'COLOR_0' not in r['attributes']:continue
            P=acc(r['attributes']['POSITION']);C=acc(r['attributes']['COLOR_0'])[:,:3];I=acc(r['indices']).ravel().astype(int).reshape(-1,3);N=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);A=np.linalg.norm(N,axis=1)+1e-12
            zc=P[I][:,:,2].mean(1).round(3)
            for g in S:
                k=N[:,2]/A*g>.9
                for z_ in np.unique(zc[k]):S[g].append((z_,A[k&(zc==z_)].sum()/2,C[I[k&(zc==z_)]].mean(1),A[k&(zc==z_)],np.ptp(P[:,0])*np.ptp(P[:,1])))
    o=[]
    for g in(1,-1):
        big=max(q[4] for q in S[g]);_,_,C,A,_=sorted([q for q in S[g] if q[1]>.55*big],key=lambda q:-g*q[0])[0]  # 从外往里数，第一层盖住大半扇门的木板，里面的夹层不算
        c=(A[:,None]*C).sum(0)/A.sum();c=np.where(c<=.0031308,c*12.92,1.055*np.clip(c,0,1)**(1/2.4)-.055);o.append('#'+''.join('%02x'%int(round(q*255)) for q in c))
    return o

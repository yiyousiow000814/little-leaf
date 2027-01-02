import json,struct,sys,numpy as np
def load(p):
    b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[20+n+8:];return J,B
CT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'};NC=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)
def acc(J,B,i):
    a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);d=np.dtype(CT[a['componentType']]);c=NC[a['type']];st=v.get('byteStride')or d.itemsize*c
    r=np.ndarray((a['count'],c),d,B,o,(st,d.itemsize)).copy()
    return r.astype('f8')/np.iinfo(d).max if a.get('normalized') else r
def M(n):
    if 'matrix' in n:return np.array(n['matrix']).reshape(4,4).T
    m=np.eye(4);x,y,z,w=n.get('rotation',[0,0,0,1]);R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
    m[:3,:3]=R*np.array(n.get('scale',[1,1,1]));m[:3,3]=n.get('translation',[0,0,0]);return m
def tris(p):                                # 每个：名字、材料、顶点颜色、三角 (n,3,3)
    J,B=load(p);out=[]
    def go(i,P):
        n=J['nodes'][i];T=P@M(n)
        if 'mesh' in n:
            for q in J['meshes'][n['mesh']]['primitives']:
                V=acc(J,B,q['attributes']['POSITION']).astype('f8');V=(T@np.c_[V,np.ones(len(V))].T).T[:,:3]
                I=acc(J,B,q['indices'])[:,0].astype(int) if 'indices' in q else np.arange(len(V));C=acc(J,B,q['attributes']['COLOR_0'])[:,:3] if 'COLOR_0' in q['attributes'] else None
                out.append((n.get('name'),J['materials'][q['material']] if 'material' in q else {},C[I].reshape(-1,3,3) if C is not None else None,V[I].reshape(-1,3,3)))
        for c in n.get('children',[]):go(c,T)
    for i in J['scenes'][J.get('scene',0)]['nodes']:go(i,np.eye(4))
    return out
if __name__=='__main__':
    R=tris(sys.argv[1]);A=np.concatenate([r[3].reshape(-1,3) for r in R]);print('范围',A.min(0).round(2),A.max(0).round(2))
    for n,m,C,V in R:print(n,m.get('name'),m.get('pbrMetallicRoughness',{}).get('baseColorFactor'),'贴图' if 'baseColorTexture' in m.get('pbrMetallicRoughness',{}) else '',None if C is None else len(np.unique(C.reshape(-1,3).round(3),axis=0)),len(V))

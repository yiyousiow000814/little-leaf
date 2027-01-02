# 找出模型里的火：自己发光的橙、红、黄色材料，一团一团量形状。python3 firescan.py 夹 出.json
import sys,glob,json,struct,os,collections,numpy as np
from multiprocessing import Pool
CT={5121:('u1',1),5123:('<u2',2),5125:('<u4',4),5126:('<f4',4)}
def read(f):
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];return json.loads(b[20:20+n]),bytearray(b[28+n:])
def acc(j,B,i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];t,s=CT[a['componentType']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride') or s*k
    if st==s*k: return np.frombuffer(B,t,a['count']*k,o).reshape(-1,k) if k>1 else np.frombuffer(B,t,a['count'],o)
    return np.stack([np.frombuffer(B,t,k,o+q*st) for q in range(a['count'])])
def mats(j):
    M=[np.eye(4) for _ in j['nodes']];P={c:i for i,n in enumerate(j['nodes']) for c in n.get('children',[])}
    def L(n):
        if 'matrix' in n: return np.array(n['matrix'],float).reshape(4,4).T
        m=np.eye(4);x,y,z,w=n.get('rotation',[0,0,0,1]);R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]);m[:3,:3]=R*np.array(n.get('scale',[1,1,1]));m[:3,3]=n.get('translation',[0,0,0]);return m
    def W(i): m=L(j['nodes'][i]);return W(P[i])@m if i in P else m
    return [W(i) for i in range(len(j['nodes']))]
def hot(m):
    e=m.get('emissiveFactor');return e and e[0]>.6 and e[0]>e[1]*1.1 and e[2]<.45 and e[1]<.85
def comps(f):
    j,B=read(f);out=[]
    if not any(hot(m) for m in j.get('materials',[])): return f,out
    W=mats(j)
    for ni,n in enumerate(j['nodes']):
        if 'mesh' not in n: continue
        for pi,p in enumerate(j['meshes'][n['mesh']]['primitives']):
            if 'material' not in p or not hot(j['materials'][p['material']]): continue
            V=acc(j,B,p['attributes']['POSITION']).astype(float);I=acc(j,B,p['indices']).astype(int).reshape(-1,3) if 'indices' in p else np.arange(len(V)).reshape(-1,3);V=V@W[ni][:3,:3].T+W[ni][:3,3]
            _,u=np.unique(np.round(V,4),axis=0,return_inverse=True);u=u.ravel();par=np.arange(u.max()+1)
            def fd(a):
                while par[a]!=a: par[a]=par[par[a]];a=par[a]
                return a
            for t in u[I]: a=fd(t[0]);par[fd(t[1])]=a;par[fd(t[2])]=a
            r=np.array([fd(a) for a in u[I][:,0]])
            for q in np.unique(r):
                F=I[r==q];X=V[np.unique(F)];out.append((ni,pi,len(F),X.min(0).round(3).tolist(),X.max(0).round(3).tolist(),len(np.unique(np.round(X,4),axis=0))))
    return f,out
if __name__=='__main__':
    L=sorted(glob.glob(sys.argv[1]+'/*.glb'))
    with Pool(4) as p: R=[r for r in p.imap_unordered(comps,L,chunksize=20) if r[1]]
    json.dump({os.path.basename(f):c for f,c in R},open(sys.argv[2],'w'),ensure_ascii=False)
    C=collections.Counter()
    for f,c in R:
        for x in c:
            d=np.array(x[4])-np.array(x[3]);C[(os.path.basename(f).split('_')[0].split('@')[0].split('·')[0][:8],x[2],x[5])]+=1
    print(len(L),'有火的',len(R));print('; '.join(f'{k[0]}:{k[1]}面{k[2]}点×{n}' for k,n in C.most_common(150)))

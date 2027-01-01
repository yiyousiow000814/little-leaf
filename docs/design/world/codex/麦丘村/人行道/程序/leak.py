# 门板后面加一块薄板，木板缝不再透光；库房右边的门框柱原来跟左门扇连在一起，拆成单独的 house_51_store_post.glb
from gate import box,new
import json,struct,numpy as np,sys,glob,os
D='/tmp/pv/src/'
CT={5126:'<f4',5123:'<u2',5125:'<u4',5121:'<u1'};K={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}
def fix(p,part=0):
    b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=bytearray(b[28+n:])
    def rd(i):
        a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];assert 'byteStride' not in v or v['byteStride']==K[a['type']]*np.dtype(CT[a['componentType']]).itemsize,v
        s=v.get('byteOffset',0)+a.get('byteOffset',0);k=K[a['type']];return np.frombuffer(bytes(B[s:s+a['count']*k*np.dtype(CT[a['componentType']]).itemsize]),CT[a['componentType']]).reshape(-1,k).copy()
    def wr(i,arr):
        while len(B)%4:B.append(0)
        a=J['accessors'][i];by=arr.astype(CT[a['componentType']]).tobytes();v=dict(J['bufferViews'][a['bufferView']],byteOffset=len(B),byteLength=len(by));J['bufferViews'].append(v);B.extend(by)
        a=dict(a,bufferView=len(J['bufferViews'])-1,byteOffset=0,count=len(arr))
        if 'min' in a:a['min']=arr.min(0).tolist();a['max']=arr.max(0).tolist()
        J['accessors'].append(a);return len(J['accessors'])-1
    for r in J['meshes'][0]['primitives']:
        if J['materials'][r['material']]['name']!='mq_wood':continue
        A=r['attributes'];P=rd(A['POSITION']);f=rd(r['indices']).ravel();ba=P[:,0]>1.4 if 'store_a' in p else np.zeros(len(P),bool)
        N=rd(A['NORMAL']);U=rd(A['TEXCOORD_0']);C=rd(A['COLOR_0'])
        if ba.any():
            keep=ba if part else ~ba;ix=np.cumsum(keep)-1;f=f.reshape(-1,3);f=ix[f[keep[f].all(1)]].ravel();P,N,U,C=P[keep],N[keep],U[keep],C[keep]
        q=P;lo=q.min(0)+(.004,.006,0);hi=q.max(0)-(.004,.006,0);lo[2],hi[2]=-.004,.004
        V2,N2,F2=[],[],[]
        for ax in range(3):
            for s in(0,1):
                u,w=[(1,2),(2,0),(0,1)][ax];k=len(V2);nn=np.zeros(3);nn[ax]=2*s-1
                for x,y in((0,0),(1,0),(1,1),(0,1)):
                    v=np.zeros(3);v[ax]=(lo,hi)[s][ax];v[u]=(lo,hi)[x][u];v[w]=(lo,hi)[y][w];V2.append(v);N2.append(nn)
                F2+=[k,k+1,k+2,k,k+2,k+3] if s else [k,k+2,k+1,k,k+3,k+2]
        c=np.median(C,0);c[:3]*=.5;i=np.full(24,0);V2=np.array(V2)
        if 'store_a' in p and not part:      # 压缝条，盖住两扇门中间 6 毫米的缝
            S=new();box(S,.716,.784,.012,1.988,.0165,.034,.004,[1,1,1],gr="y");m=len(S['v']);f=np.r_[f,np.array(S['f'])+len(P)]
            P=np.r_[P,np.array(S['v'])];nn=np.array(S['n']);N=np.r_[N,nn/np.linalg.norm(nn,axis=1)[:,None]];U=np.r_[U,np.array(S['u'])];C=np.r_[C,np.tile(np.median(C,0),(m,1))]
        T={k:A[k] for k in A}
        if part:V2,N2,F2,c=np.zeros((0,3)),np.zeros((0,3)),[],c;z=0
        else:z=24
        T['POSITION']=wr(A['POSITION'],np.r_[P,V2]);T['NORMAL']=wr(A['NORMAL'],np.r_[N,np.array(N2).reshape(-1,3)]);T['TEXCOORD_0']=wr(A['TEXCOORD_0'],np.r_[U,np.c_[V2[:,0]+V2[:,2],-V2[:,1]]]);T['COLOR_0']=wr(A['COLOR_0'],np.r_[C,np.tile(c,(z,1))])
        r['attributes']=T;r['indices']=wr(r['indices'],np.r_[f,np.array(F2,int)+len(P)][:,None])
    nm=os.path.basename(p)
    if part:
        nm='house_51_store_post.glb';J['nodes'][0]['name']=J['meshes'][0]['name']='house_51_store_post';J['meshes'][0]['primitives']=[r for r in J['meshes'][0]['primitives'] if J['materials'][r['material']]['name']=='mq_wood']
    while len(B)%4:B.append(0)
    J['buffers'][0]['byteLength']=len(B);js=json.dumps(J,ensure_ascii=False).encode();js+=b' '*(-len(js)%4)
    o='/tmp/pv/doors/'+nm;open(o,'wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(B))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(B),0x004E4942)+B);return o
os.makedirs('/tmp/pv/doors',exist_ok=True)
for p in sorted(glob.glob(D+'*store_?.glb')+glob.glob(D+'*_door_*.glb')):fix(p)
fix(D+'house_51_store_a.glb',1)

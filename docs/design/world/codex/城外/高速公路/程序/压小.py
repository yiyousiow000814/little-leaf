"""把隧道的大模型压小，样子不变：位置换 int16（节点带平移和缩放，缩放不要改回 1）、法线和颜色 8 位、重复的点合起来。python3 压小.py 进.glb 出.glb"""
import sys,json,struct,numpy as np
CT={5126:np.float32,5125:np.uint32,5123:np.uint16,5121:np.uint8,5122:np.int16,5120:np.int8};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def rd(f):
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];return json.loads(b[20:20+n]),b[28+n:]
def squeeze(a,b):
    J,B=rd(a)
    def A(i):
        q=J['accessors'][i];v=J['bufferViews'][q['bufferView']];c=NC[q['type']];assert not v.get('byteStride') or v['byteStride']==c*CT[q['componentType']]().itemsize
        x=np.frombuffer(B,CT[q['componentType']],q['count']*c,v.get('byteOffset',0)+q.get('byteOffset',0)).reshape(-1,c)
        return x.astype(float)/np.iinfo(x.dtype).max if q.get('normalized') else x
    o=dict(J);o['bufferViews']=[];o['accessors']=[];bf=bytearray();cache={}
    def acc(x,t,ct,tg=34962,norm=False,st=None,mm=False):
        x=np.ascontiguousarray(x)
        while len(bf)%4:bf.append(0)
        o['bufferViews'].append(dict(buffer=0,byteOffset=len(bf),byteLength=x.nbytes,target=tg,**({'byteStride':st} if st else {})));bf.extend(x.tobytes());d=dict(bufferView=len(o['bufferViews'])-1,componentType=ct,count=len(x),type=t)
        if norm:d['normalized']=True
        if mm:d['min']=x[:,:3].min(0).tolist();d['max']=x[:,:3].max(0).tolist()
        o['accessors'].append(d);return len(o['accessors'])-1
    nd=[n for n in J['nodes'] if 'mesh' in n];assert all(not(set(n)&{'scale','rotation','matrix'}) for n in nd) and len({n['mesh'] for n in nd})==len(nd)
    R={n['mesh']:[A(p['attributes']['POSITION']) for p in J['meshes'][n['mesh']]['primitives']] for n in nd};LO={k:np.min([x.min(0) for x in v],0) for k,v in R.items()};HI={k:np.max([x.max(0) for x in v],0) for k,v in R.items()}
    st=np.maximum(np.max([HI[k]-LO[k] for k in R],0)/64000,2e-5);err=0.;nv=[0,0]
    for n in nd:
        k=n['mesh'];t0=np.array(n.get('translation',(0,0,0)),float);ct=np.round(((LO[k]+HI[k])/2+t0)/st)*st-t0          # 全部物件落在同一个格子上，接缝才不会裂
        for p,P in zip(J['meshes'][k]['primitives'],R[k]):
            at=p['attributes'];q=np.round((P-ct)/st).astype(np.int16);err=max(err,float(np.abs(q*st+ct-P).max()));N=np.round(A(at['NORMAL'])*127).astype(np.int8);X=[q,N]
            uv={a:A(at[a]).astype(np.float32) for a in('TEXCOORD_0','TEXCOORD_1') if a in at};C=np.round(A(at['COLOR_0'])*255).astype(np.uint8) if 'COLOR_0' in at else None
            K=np.concatenate([q,N//2]+[np.round(v*1000) for v in uv.values()]+([C] if C is not None else []),1).astype(np.int64);_,ix,inv=np.unique(K,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();i=A(p['indices']).ravel().astype(int) if 'indices' in p else np.arange(len(P));t=inv[i].reshape(-1,3);t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
            u,t2=np.unique(t.ravel(),return_inverse=True);r=np.full(u.max()+1,-1);f=np.full(len(u),len(t2));np.minimum.at(f,t2.ravel(),np.arange(len(t2)));od=np.argsort(f);rk=np.empty(len(u),int);rk[od]=np.arange(len(u));ix=ix[u[od]];t=rk[t2.ravel()];nv[0]+=len(P);nv[1]+=len(ix)          # 点照用到的次序排
            z=lambda x:np.c_[x[ix],np.zeros(len(ix),x.dtype)];a2=dict(POSITION=acc(z(q),'VEC3',5122,st=8,mm=True),NORMAL=acc(z(N),'VEC3',5120,norm=True,st=4))
            for a,v in uv.items():a2[a]=acc(v[ix],'VEC2',5126)
            if C is not None:a2['COLOR_0']=acc(C[ix],'VEC4',5121,norm=True)
            s=len(ix)<65535;p['attributes']=a2;p['indices']=acc(t.astype(np.uint16 if s else np.uint32),'SCALAR',5123 if s else 5125,34963)
        n['translation']=(ct+t0).tolist();n['scale']=st.tolist()
    while len(bf)%4:bf.append(0)
    o['buffers']=[dict(byteLength=len(bf))];j=json.dumps(o,ensure_ascii=False,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
    open(b,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(bf))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(bf),0x004E4942)+bytes(bf));return err,nv
if __name__=='__main__':print(squeeze(*sys.argv[1:3]))

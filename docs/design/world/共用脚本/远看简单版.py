# 远看版：把一件 glb 的点并到一格一格（同方向的面才并），石缝和小倒角就没了。python3 远看简单版.py 夹 格宽米 件名…，读 夹/站_件名.glb，出 夹/站_远看_件名.glb
import sys,json,struct,os,numpy as np
D,C=sys.argv[1],float(sys.argv[2])
for k in sys.argv[3:]:
    b=open(f'{D}/站_{k}.glb','rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=b[28+n:]
    def acc(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];t={5126:np.float32,5123:np.uint16,5125:np.uint32}[a['componentType']];w={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        return np.frombuffer(B,t,a['count']*w,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,w)
    out=[];T0=T1=0;buf=b'';BV=[];AC=[];PR=[]
    def put(x,tp,ty,tgt,mm=False):
        global buf
        x=np.ascontiguousarray(x);q=dict(bufferView=len(BV),componentType=tp,count=len(x),type=ty)
        if mm:q['min']=[float(v) for v in x.min(0)];q['max']=[float(v) for v in x.max(0)]
        if tp==5123 and ty=='VEC4':q['normalized']=True
        r=x.tobytes();BV.append(dict(buffer=0,byteOffset=len(buf),byteLength=len(r),target=tgt));buf+=r+b'\0'*(-len(r)%4);AC.append(q);return len(AC)-1
    for p in j['meshes'][0]['primitives']:
        A={a:acc(i).astype(np.float64) for a,i in p['attributes'].items()};I=acc(p['indices']).ravel().astype(np.int64).reshape(-1,3);P,N=A['POSITION'],A['NORMAL']
        ax=np.abs(N).argmax(1);sg=np.take_along_axis(N,ax[:,None],1)[:,0]>0;key=np.c_[np.round(P/C).astype(np.int64),ax,sg]
        u,inv=np.unique(key,axis=0,return_inverse=True);inv=inv.ravel();m=len(u)
        # 按面的大小平均，大石头的颜色才算数
        ar=np.linalg.norm(np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]),axis=1)+1e-6;w=np.zeros(len(P));[np.add.at(w,I[:,q],ar) for q in range(3)]
        top=np.full(m,-1e9);np.maximum.at(top,inv,P[:,1]);lo=(N[:,1]>.995)&((d_:=top[inv]-P[:,1])>.004)&(d_<.09)          # 石板下面压着的那层底，并到一起会跟石板打架，拿掉
        I=I[~lo[I].all(1)];ar=np.linalg.norm(np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]),axis=1)+1e-6;w=np.zeros(len(P));[np.add.at(w,I[:,q],ar) for q in range(3)]
        W=np.bincount(inv,w,m)+1e-12;mean=lambda X:np.stack([np.bincount(inv,w*X[:,c],m)/W for c in range(X.shape[1])],1)
        J=inv[I];J=J[(J[:,0]!=J[:,1])&(J[:,1]!=J[:,2])&(J[:,0]!=J[:,2])];J=J[np.unique(np.sort(J,1),axis=0,return_index=True)[1]];T0+=len(I);T1+=len(J)
        if not len(J):continue
        use=np.unique(J);mp=np.zeros(m,np.int64);mp[use]=np.arange(len(use));J=mp[J];nn=mean(N);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9;a={}
        for q,X in A.items():
            X=(nn if q=='NORMAL' else mean(X))[use];a[q]=put(np.round(X).astype(np.uint16),5123,'VEC4',34962) if q=='COLOR_0' else put(X.astype(np.float32),5126,'VEC%d'%X.shape[1],34962,q=='POSITION')
        PR.append(dict(attributes=a,indices=put(J.ravel().astype(np.uint32)[:,None],5125,'SCALAR',34963),material=p['material']))
    IM=[]
    for q in j.get('images',[]):          # 木纹贴图照样带着
        q=dict(q)
        if 'bufferView' in q:v=j['bufferViews'][q['bufferView']];r=B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']];q['bufferView']=len(BV);BV.append(dict(buffer=0,byteOffset=len(buf),byteLength=len(r)));buf+=r+b'\0'*(-len(r)%4)
        IM.append(q)
    g=dict(j,nodes=[dict(mesh=0,name='站_远看_'+k)],meshes=[dict(primitives=PR)],accessors=AC,bufferViews=BV,buffers=[dict(byteLength=len(buf))],**({'images':IM} if IM else {}))
    s=json.dumps(g,ensure_ascii=False).encode();s+=b' '*(-len(s)%4);open(f'{D}/站_远看_{k}.glb','wb').write(struct.pack('<4sII',b'glTF',2,28+len(s)+len(buf))+struct.pack('<II',len(s),0x4E4F534A)+s+struct.pack('<II',len(buf),0x004E4942)+buf);print(k,T0,'->',T1)

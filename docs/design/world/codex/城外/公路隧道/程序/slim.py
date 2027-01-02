"""瘦身用的：认重复零件（分组、比形状）、写压过的 glb、读回来。mod.py 和 bake.py 会用"""
import json,struct,numpy as np
LK=8.          # 灯光存 0..1，乘回 8（着色器里 UV2.x 也乘 8）
TOL=dict(灯=.012,灯线=.012,风机=.012)          # 脚、线长短差一点点看不出
GI=[];CUR=[-1]
def grp(name=None,c=None,x=None,y=None,z=None):          # 后面加的零件都算进这一组，直到 grp()
    if name is None:CUR[0]=-1;return
    x=np.asarray(x,float);y=np.array([0,1.,0]) if y is None else np.asarray(y,float);z=np.cross(x,y) if z is None else np.asarray(z,float)
    if np.linalg.det(np.array([x,y,z]))<0:z=-z
    GI.append((name,np.asarray(c,float),np.stack([x,y,z],1)));CUR[0]=len(GI)-1
def save(path,objs,org={},quant=True):
    """objs: {物件:{材质:(P,N,U,UV2(灯,天),C(rgb,软影))}}。位置 int16（每个文件三个方向各一个格距，节点上有平移和缩放）、法线 int8、颜色 8 位、UV2 16 位"""
    J=dict(asset=dict(version='2.0',generator='公路隧道 slim.py'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],accessors=[],bufferViews=[],buffers=[],materials=[]);bf=bytearray();mi={}
    def acc(a,t,ct,tg=34962,norm=False,stride=None,mm=None):
        a=np.ascontiguousarray(a)
        while len(bf)%4:bf.append(0)
        J['bufferViews'].append(dict(buffer=0,byteOffset=len(bf),byteLength=a.nbytes,target=tg,**({'byteStride':stride} if stride else {})));bf.extend(a.tobytes());d=dict(bufferView=len(J['bufferViews'])-1,componentType=ct,count=len(a),type=t)
        if norm:d['normalized']=True
        if mm is not None:d['min']=mm.min(0).tolist();d['max']=mm.max(0).tolist()
        J['accessors'].append(d);return len(J['accessors'])-1
    B={o:(np.min([m[0].min(0) for m in ms.values()],0),np.max([m[0].max(0) for m in ms.values()],0)) for o,ms in objs.items()}
    st=np.maximum(np.max([b-a for a,b in B.values()],0)/64000,2e-5) if quant else None
    for o,ms in objs.items():
        pr=[];ct=(B[o][0]+B[o][1])/2
        if quant:ct=np.round(ct/st)*st if o not in org else np.array(org[o],float)
        if quant and o in org:so=np.maximum(np.max(np.abs([B[o][0]-ct,B[o][1]-ct]),0)/32000,2e-5)
        else:so=st
        for m,(P,N,U,U2,C) in ms.items():
            if m not in mi:mi[m]=len(mi);J['materials'].append(dict(name=m,pbrMetallicRoughness=dict(metallicFactor=0.,roughnessFactor=1.)))
            q=np.round((P-ct)/so).astype(np.int16) if quant else P.astype(np.float32);n=np.round(N*127).astype(np.int8);u=np.asarray(U,np.float32);l=np.round(np.clip(U2*[1/LK,1],0,1)*65535).astype(np.uint16);c=np.round(np.clip(C,0,1)*255).astype(np.uint8)
            K=np.c_[np.round(P*2000) if not quant else q,n//3,np.round(u*500),l//160,c//2].astype(np.int64);_,ix,inv=np.unique(K,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();z=lambda a:np.c_[a[ix],np.zeros(len(ix),a.dtype)]
            t=inv.reshape(-1,3);t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
            if not len(t):continue
            at=dict(POSITION=acc(z(q),'VEC3',5122,stride=8,mm=q[ix].astype(int)) if quant else acc(q[ix],'VEC3',5126,mm=q[ix].astype(float)),NORMAL=acc(z(n),'VEC3',5120,norm=True,stride=4))
            if np.ptp(u,0).max()>0:at['TEXCOORD_0']=acc(u[ix],'VEC2',5126)
            if m!='影':at['TEXCOORD_1']=acc(l[ix],'VEC2',5123,norm=True);at['COLOR_0']=acc(c[ix],'VEC4',5121,norm=True)
            s=len(ix)<65535;pr.append(dict(attributes=at,indices=acc(t.ravel().astype(np.uint16 if s else np.uint32),'SCALAR',5123 if s else 5125,34963),material=mi[m]))
        if not pr:continue
        J['meshes'].append(dict(name=o,primitives=pr));J['nodes'].append(dict(name=o,mesh=len(J['meshes'])-1,translation=np.asarray(ct,float).tolist(),scale=np.asarray(so,float).tolist()) if quant else dict(name=o,mesh=len(J['meshes'])-1));J['scenes'][0]['nodes'].append(len(J['nodes'])-1)
    while len(bf)%4:bf.append(0)
    J['buffers']=[dict(byteLength=len(bf))];j=json.dumps(J,ensure_ascii=False,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(path,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(bf))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(bf),0x004E4942)+bytes(bf))
def read(f):          # [(物件, 材质, 每个三角形 n×3×3)]
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=b[28+n:];R=[]
    def A(i):
        q=j['accessors'][i];v=j['bufferViews'][q['bufferView']];t={5126:np.float32,5125:np.uint32,5123:np.uint16,5122:np.int16}[q['componentType']];c={'VEC3':3,'SCALAR':1}[q['type']];o=v.get('byteOffset',0);w=v.get('byteStride',0)//np.dtype(t).itemsize or c;return np.frombuffer(B,t,q['count']*w,o).reshape(-1,w)[:,:c]
    for nd in j['nodes']:
        if 'mesh' not in nd:continue
        o=np.array(nd.get('translation',(0,0,0)));s=np.array(nd.get('scale',(1,1,1)))
        for p in j['meshes'][nd['mesh']]['primitives']:R.append((nd['name'],j['materials'][p['material']]['name'],(A(p['attributes']['POSITION'])*s+o)[A(p['indices']).ravel().astype(int)].reshape(-1,3,3)))
    return R
def cluster(G):
    """G: {(组,材质):{第几组:(段,P,N,U,UV2,C)}} → 模板列表，和凑不够 3 个、要放回原来模型的"""
    T=[];back=[];err=[]
    for (nm,mat),D in G.items():
        cl=[]
        for g,(ob,P,N,U,L,C) in D.items():
            _,c,M=GI[g];MI=np.linalg.inv(M);p=(P-c)@MI.T;n=N@M;n/=np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None]
            for q in cl:
                if len(q['p'])==len(p) and np.abs(q['p']-p).max()<TOL.get(nm,.004) and np.abs(q['c'][:,:3]-C[:,:3]).max()<.06 and (mat!='牌' or np.abs(q['u']-U).max()<1e-3):q['i'].append((g,ob,L,C));break
            else:cl.append(dict(p=p,n=n,u=U,c=C,i=[(g,ob,L,C)]))
        for q in cl:
            if len(q['i'])<3:back+=[(mat,g) for g,*_ in q['i']];continue
            L=np.stack([i[2] for i in q['i']]);a=np.maximum(L.mean(1),1e-3);r=(L/a[:,None]).mean(0);C=np.mean([i[3] for i in q['i']],0);err.append((float(np.abs(r*a[:,None]-L).mean()),nm,mat))
            k=np.maximum(r.max(0)/np.array([LK,1.]),1.)          # 比例也要存得进 0..1
            T.append(dict(名=nm,材质=mat,p=q['p'],n=q['n'],u=q['u'],l=r/k,c=C,件=[(int(o.split('_')[-1]),np.c_[GI[g][2],GI[g][1]],a[j]*k) for j,(g,o,*_) in enumerate(q['i'])]))
    return T,back,sorted(err)[::-1]

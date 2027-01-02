"""把船的面都翻到朝外。用法：python3 转面.py 模型夹子 参考夹子 出来的夹子
参考夹子是同一批船、面已经朝对的一份，只拿它的朝向，不拿它的形状。零件连成一块的，先让一块里的面一致，再跟参考里最近的面比方向；参考里没有的（后来补的零件）看封闭体积。再从四面八方看一遍：哪一边看得到天空多，哪一边就是外面；两边都看得到的薄片补背面。要 numpy、scipy、embreex。"""
import sys,json,struct,os,glob
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as cc
from scipy.spatial import cKDTree
CT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def load(p):
    b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];return json.loads(b[20:20+n]),bytearray(b[28+n:])
def acc(j,B,i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];c=NC[a['type']];assert 'byteStride' not in v
    return np.frombuffer(bytes(B),CT[a['componentType']],a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c).copy()
def nodes(j):
    """每个节点的世界平移和属于哪一档"""
    out={};
    def go(i,t,l):
        n=j['nodes'][i];t=t+np.array(n.get('translation',[0,0,0]));nm=n.get('name','');l=nm[0] if nm.split('_')[0] in('近','中','远') else l
        if 'mesh' in n:out[i]=(t,l)
        for c in n.get('children',[]):go(c,t,l)
    for r in j['scenes'][0]['nodes']:go(r,np.zeros(3),'近')
    return out
def tri(P):
    return P.reshape(-1,3,3)
def ref(p):
    j,B=load(p);C=[];N=[];A=[]
    for i,(t,l) in nodes(j).items():
        if l!='近':continue
        for q in j['meshes'][j['nodes'][i]['mesh']]['primitives']:
            P=(acc(j,B,q['attributes']['POSITION'])+t)[acc(j,B,q['indices'])[:,0]].reshape(-1,3,3).astype('f8');c=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);a=np.linalg.norm(c,axis=1);k=a>1e-10;P,c,a=P[k],c[k],a[k];n=c/a[:,None]
            e=np.linalg.norm(P-np.roll(P,1,1),axis=2).max(1)
            for w in [(1/3,1/3,1/3)]:C.append(P.mean(1));N.append(n)
            big=e>.08          # 大三角形多取几点
            m=np.minimum((e[big]/.08).astype(int)+2,24)
            for T,nn,s in zip(P[big],n[big],m):
                u=np.array([(x,y) for x in range(s+1) for y in range(s+1-x)])/s;C.append(T[0]+u[:,:1]*(T[1]-T[0])+u[:,1:]*(T[2]-T[0]));N.append(np.repeat(nn[None],len(u),0))
    return np.vstack(C),np.vstack(N)
def pieces(P):
    n=len(P)//3;_,g=np.unique(np.round(P,4),axis=0,return_inverse=True);t=g.reshape(-1,3).astype('i8');m=int(t.max())+1
    a=t.ravel();b=np.roll(t,-1,1).ravel();f=np.repeat(np.arange(n),3);ok=a!=b;a,b,f=a[ok],b[ok],f[ok];lo=np.minimum(a,b);hi=np.maximum(a,b);k=lo*m+hi;d=a<b;o=np.argsort(k,kind='stable');k,f,d=k[o],f[o],d[o]
    st=np.r_[0,np.flatnonzero(np.diff(k))+1];c=np.diff(np.r_[st,len(k)]);s2=st[c==2];A,B=f[s2],f[s2+1];same=d[s2]==d[s2+1]
    r=np.r_[A,A+n];q=np.r_[np.where(same,B+n,B),np.where(same,B,B+n)];_,l=cc(coo_matrix((np.ones(len(r)),(r,q)),shape=(2*n,2*n)),directed=False);l0,l1=l[:n],l[n:];fl=l0>l1;_,i=np.unique(np.minimum(l0,l1),return_inverse=True);return i.ravel(),fl
R=np.random.default_rng(3);DIR=R.normal(size=(64,3));DIR[:,1]*=.6;DIR/=np.linalg.norm(DIR,axis=1)[:,None]
def look(j,B):
    """每一档一个场景，回一个函数：点、法线 → 正面、背面各有几成方向看得到外面"""
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    S={}
    for i,(t,l) in nodes(j).items():
        for q in j['meshes'][j['nodes'][i]['mesh']]['primitives']:
            if j['materials'][q['material']]['name']=='glass':continue
            S.setdefault(l,[]).append((acc(j,B,q['attributes']['POSITION'])+t)[acc(j,B,q['indices'])[:,0]].reshape(-1,3,3).astype('f4'))
    O={}
    for l,v in S.items():O[l]=rs.EmbreeScene();TriangleMesh(O[l],np.concatenate(v))
    def f(l,ce,n):
        r=[np.zeros(len(ce)),np.zeros(len(ce))]
        for d in DIR:
            k=n@d;side=np.where(k>0,1.,-1.);o=(ce+n*side[:,None]*.003).astype('f4');h=O[l].run(o,np.repeat(d[None],len(ce),0).astype('f4'))<0
            r[0]+=h&(k>.1);r[1]+=h&(k<-.1)
        return r[0]/32,r[1]/32
    return f
def run(src,rf,dst):
    j,B=load(src);C,N=ref(rf);T=cKDTree(C);inside='里面' in os.path.basename(src);see=None if inside else look(j,B);BV=[];out=bytearray();rep=[0,0,0]
    def put(arr,target=None):
        while len(out)%4:out.append(0)
        v={'buffer':0,'byteOffset':len(out),'byteLength':arr.nbytes};
        if target:v['target']=target
        BV.append(v);out.extend(arr.tobytes());return len(BV)-1
    AC=[]
    for i,(t,l) in nodes(j).items():
        for q in j['meshes'][j['nodes'][i]['mesh']]['primitives']:
            assert q.get('mode',4)==4
            ix=acc(j,B,q['indices'])[:,0].astype('i8');at={k:acc(j,B,v) for k,v in q['attributes'].items()};meta={k:j['accessors'][v] for k,v in q['attributes'].items()}
            P=(at['POSITION'][ix]+t).astype('f8');id_,fl=pieces(P);F=P.reshape(-1,3,3).copy();F[fl]=F[fl][:,::-1]
            c=np.cross(F[:,1]-F[:,0],F[:,2]-F[:,0]);a=np.linalg.norm(c,axis=1);n=c/np.maximum(a,1e-12)[:,None];nc=id_.max()+1;ce=F.mean(1)
            mat=j['materials'][q['material']]['name'];sheet=mat in('cloth','glass')
            d,w=T.query(ce,k=12,distance_upper_bound=.06 if l=='近' else .25,workers=8)
            ok=np.isfinite(d);w=np.where(ok,w,0);dt=np.einsum('ijk,ik->ij',N[w],n);ok&=abs(dt)>.6
            g=np.where(ok,1/(d+.002)**2,0);pos=(g*(dt>0)).sum(1);neg=(g*(dt<0)).sum(1);z=pos+neg;s=np.where(z>0,(pos-neg)/np.maximum(z,1e-30),0)
            V=np.bincount(id_,s*a,nc);cov=np.bincount(id_,(z>0)*a,nc);ar=np.bincount(id_,a,nc)+1e-15
            lo=np.full((nc,3),1e9);hi=-lo;np.minimum.at(lo,id_,F.min(1));np.maximum.at(hi,id_,F.max(1));m=(lo+hi)/2;vol=np.bincount(id_,np.einsum('ij,ij->i',F[:,0]-m[id_],c),nc)
            flip=np.where((cov>.3*ar)&(abs(V)>.15*ar),V<0,np.where(abs(vol)/6>.02*np.prod(hi-lo+1e-9,1),vol<0,False))
            both2=np.zeros(nc,bool)
            if see is not None:
                su,sv=see(l,ce,n);U=np.bincount(id_,su*a,nc)/ar;W=np.bincount(id_,sv*a,nc)/ar;flip=np.where((W>1.3*U)&(W>.02),True,np.where((U>1.3*W)&(U>.02),False,flip));both2=(np.minimum(U,W)>.08)&(abs(vol)/6<.02*np.prod(hi-lo+1e-9,1))
            f=fl^flip[id_];I=ix.reshape(-1,3).copy();I[f]=I[f][:,::-1]
            # 法线跟绕向一致：用到同一个顶点的面有翻有不翻时，分成两份顶点
            cr=c*np.where(flip[id_],-1,1)[:,None];vn=at['NORMAL'][I];neg3=np.einsum('ijk,ik->i',vn,cr)<0
            key=I*2+neg3[:,None];u,inv=np.unique(key.ravel(),return_inverse=True);src_=u//2;sg=np.where(u%2,-1.,1.)
            na={k:v[src_] for k,v in at.items()};na['NORMAL']=(na['NORMAL']*sg[:,None]).astype('<f4');J=inv.ravel()
            # 一片薄的，参考里两面都有：背面补一片
            if not sheet:
                both=(np.minimum(pos,neg)>.25*z)&(z>0);bc=(np.bincount(id_,both*a,nc)>.5*ar)&(l!='远')|both2;add=bc[id_]&(abs(vol)[id_]/6<.02*np.prod(hi-lo+1e-9,1)[id_])
                if see is not None:add|=(np.where(flip[id_],su,sv)>(.10 if l=='近' else .05))&(a>1e-7)          # 单片、从外面看得到背面的
                if add.any():
                    K=J.reshape(-1,3)[add];u2,i2=np.unique(K.ravel(),return_inverse=True);base=len(na['POSITION'])
                    ext={k:v[u2].copy() for k,v in na.items()};ext['NORMAL']=-ext['NORMAL'];na={k:np.vstack([v,ext[k]]) for k,v in na.items()};J=np.r_[J,(i2.ravel().reshape(-1,3)[:,::-1]+base).ravel()];rep[2]+=int(add.sum())
            rep[0]+=a[f].sum();rep[1]+=a.sum()
            for k,v in na.items():
                e={'bufferView':put(np.ascontiguousarray(v),34962),'componentType':meta[k]['componentType'],'count':len(v),'type':meta[k]['type']}
                if meta[k].get('normalized'):e['normalized']=True
                if k=='POSITION':e['min']=v.min(0).tolist();e['max']=v.max(0).tolist()
                AC.append(e);q['attributes'][k]=len(AC)-1
            J=J.astype('<u4' if len(na['POSITION'])>65535 else '<u2');AC.append({'bufferView':put(J,34963),'componentType':5125 if J.dtype==np.dtype('<u4') else 5123,'count':len(J),'type':'SCALAR'});q['indices']=len(AC)-1
    for im in j.get('images',[]):
        v=j['bufferViews'][im['bufferView']];im['bufferView']=put(np.frombuffer(bytes(B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]),'u1'))
    while len(out)%4:out.append(0)
    j['accessors']=AC;j['bufferViews']=BV;j['buffers']=[{'byteLength':len(out)}];h=json.dumps(j,ensure_ascii=False,separators=(',',':')).encode();h+=b' '*(-len(h)%4)
    open(dst,'wb').write(struct.pack('<III',0x46546C67,2,28+len(h)+len(out))+struct.pack('<II',len(h),0x4E4F534A)+h+struct.pack('<II',len(out),0x4E4942)+bytes(out));print(os.path.basename(dst),'翻了 %.0f%%'%(100*rep[0]/rep[1]),'补背面',rep[2],flush=True)
if __name__=='__main__':
    os.makedirs(sys.argv[3],exist_ok=True)
    for p in sorted(glob.glob(sys.argv[1]+'/*.glb')):
        b=os.path.basename(p);run(p,sys.argv[2]+'/'+b,sys.argv[3]+'/'+b)

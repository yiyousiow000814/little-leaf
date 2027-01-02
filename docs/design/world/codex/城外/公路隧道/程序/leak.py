"""查洞口漏不漏光：人在洞外、洞里的很多位置往洞口石圈边上看，视线要先碰到隧道，不能从石墙和洞身中间穿出去。TUN=名字 python3 leak.py"""
from lay import *
import struct
import embreex.rtcore_scene as _rs
from embreex.mesh_construction import TriangleMesh as _TM
def glb(f):
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=b[28+n:];T=[]
    def A(i):q=j['accessors'][i];v=j['bufferViews'][q['bufferView']];t={5126:np.float32,5125:np.uint32,5123:np.uint16}[q['componentType']];c={'VEC3':3,'SCALAR':1}[q['type']];return np.frombuffer(B,t,q['count']*c,v.get('byteOffset',0)).reshape(-1,c)
    for nd in j['nodes']:
        if 'mesh' not in nd:continue
        o=np.array(nd.get('translation',(0,0,0)))
        for p in j['meshes'][nd['mesh']]['primitives']:T.append((A(p['attributes']['POSITION'])+o)[A(p['indices']).ravel()].reshape(-1,3,3))
    return np.concatenate(T)
S=_rs.EmbreeScene();_TM(S,np.concatenate([glb(OUT+f) for f in('洞身.glb','洞口和翼墙.glb','灯和牌子.glb')]).astype(np.float32))
up=np.array([0,1.,0]);n_=0;bad=[]
for p in PO:
    o3=np.array([p.o[0],0,p.o[1]]);r3=np.array([p.r[0],0,p.r[1]]);c=np.array([p.c[0]-OX,p.z,p.c[1]-OZ]);a=np.linspace(0,np.pi,73)
    rim=np.concatenate([np.c_[(W-d)*np.cos(a),SPR+(RISE-d)*np.sin(a)] for d in(.02,.06,.12,.2,.3)]+[np.c_[e*(W-d)*np.ones(8),np.linspace(.3,SPR,8)] for d in(.02,.06,.12) for e in(-1,1)])
    for t,T0 in((2,0),(4,0),(8,0),(14,0),(22,0),(-5,-TH),(-10,-TH),(-16,-TH)):
        for x in(-.6,0,.6):
            for h in(1.3,1.7,3.2):
                if t>0:E=c+o3*t+r3*x*W+up*h
                else:
                    q,n,_=at(p.s-p.sg*t);E=np.array([q[0]+n[0]*x*W-OX,q[2]+h,q[1]+n[1]*x*W-OZ])
                R=c+o3*T0+rim[:,:1]*r3+rim[:,1:]*up-E;L=np.linalg.norm(R,axis=1);D=(R/L[:,None]).astype(np.float32);d=S.run(np.tile(E,(len(D),1)).astype(np.float32),D,query='DISTANCE')
                P=E+D*np.minimum(d,L+4.)[:,None];s_,x_,z_=sx(P[:,0]+OX,P[:,2]+OZ);hh=P[:,1]-z_
                # 走了 4 米还没碰到东西：人在洞外时，如果点已经跑到洞身外面，就是漏
                out=(np.abs(x_)>W+.05)|((np.hypot(x_/W,np.maximum(hh-SPR,0)/RISE)-1)*RISE>.05)
                inn=(s_>TH+.1)&(s_<LEN-TH-.1)
                k=(d>L+4.)&out&inn;n_+=len(D)
                if k.any():bad.append((p.nm,t,x,h,int(k.sum())))
print('洞口漏光',sum(b[-1] for b in bad),'条，共看',n_,bad[:4])
# 整条洞身：每 3 米站一个点，往四面八方看，看出去一定要碰到墙、顶、路，不能穿出去
DBG=[];g=np.random.default_rng(3);D0=g.normal(size=(1500,3));D0/=np.linalg.norm(D0,axis=1)[:,None];hole=[]
for s in np.arange(3,LEN-2,3.):
    q,n,_=at(s);E=np.array([q[0]-OX,q[2]+2.4,q[1]-OZ]);d=S.run(np.tile(E,(len(D0),1)).astype(np.float32),D0.astype(np.float32),query='DISTANCE')
    P=E+D0*np.minimum(d,300)[:,None];s_,x_,z_=sx(P[:,0]+OX,P[:,2]+OZ)
    # 两头洞口出去的不算：沿视线走，先离开断面的那一点在洞里才算
    for i in np.where(d>1e5)[0]:
        R=E+D0[i]*np.arange(.5,140,.25)[:,None];a,b,c=sx(R[:,0]+OX,R[:,2]+OZ);h=R[:,1]-c;o=(np.abs(b)>W+.1)|(h<-.3)|((np.hypot(b/W,np.maximum(h-SPR,0)/RISE)-1)*RISE>.1)
        if o.any() and TH+.2<a[o.argmax()]<LEN-TH-.2:hole.append(round(float(a[o.argmax()]),1));DBG.append([round(float(v),2) for v in(s,a[o.argmax()],b[o.argmax()],h[o.argmax()])])
print('洞身有洞',len(hole),DBG[:3],sorted(set(round(v) for v in hole))[:20])
# 盖土的面、草，有没有跑进洞里
V=glb(OUT+'盖土.glb');g=np.random.default_rng(1);B=g.dirichlet((1,1,1),12);P=np.einsum('kj,njm->nkm',B,V).reshape(-1,3);s_,x_,z_=sx(P[:,0]+OX,P[:,2]+OZ);h=P[:,1]-z_
k=(s_>TH)&(s_<LEN-TH)&(np.abs(x_)<W-.02)&(h>.3)&((np.hypot(x_/W,np.maximum(h-SPR,0)/RISE)-1)*RISE<.02);print('盖土进到洞里',int(k.sum()),sorted({(round(float(a)),round(float(b),1),round(float(c),1)) for a,b,c in zip(s_[k],x_[k],h[k])})[:5])
k=(s_>TH)&(s_<LEN-TH)&(np.abs(x_)<W+1.2);z=(h-SPR-RISE*np.sqrt(np.maximum(1-(x_/W)**2,0)))[k&(np.abs(x_)<W)];print('盖土离洞顶最近',round(float(z.min()),2) if len(z) else None)

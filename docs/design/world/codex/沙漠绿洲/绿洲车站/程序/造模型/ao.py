# 角落的明暗：烘进顶点颜色的 A。大面先切细，不然角落的深浅出不来
import numpy as np
LOFF=.02;_S=None;_B=None;BIG=.6;ROOM=False;SOFT=1.;POST=None          # ROOM：房间的墙只看大面，家具、牌子、壁柱不在墙上留脏影
def split(A,L=.5,amin=.12):          # A=(v,n,c,uv,kd)，长的边从中间切开
    if not len(A[0]):return A
    done=[];cur=[a.reshape(len(a)//3,3,-1) for a in A]
    for _ in range(40):
        v=cur[0];e=np.linalg.norm(v[:,[1,2,0]]-v,axis=2);w=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)/np.maximum(e.max(1),1e-9);go=(e.max(1)>L)&(w>amin*.5)
        done.append([a[~go] for a in cur])
        if not go.any():break
        cur=[a[go] for a in cur];k=e[go].argmax(1);r=np.arange(len(k));o=[]
        for a in cur:
            p,q,s=a[r,k],a[r,(k+1)%3],a[r,(k+2)%3];m=(p+q)/2;o.append(np.concatenate([np.stack([p,m,s],1),np.stack([m,q,s],1)]))
        cur=o
    return [np.concatenate([d[i] for d in done]).reshape(-1,A[i].shape[-1]) if A[i].ndim>1 else np.concatenate([d[i] for d in done]).ravel() for i in range(len(A))]
def _embree(t):
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    s=rs.EmbreeScene();TriangleMesh(s,t.astype('f4'));return s
def scene(tris,small=None):          # _B 只有大面（墙、顶、地）。大面上的点只看大面，画框、木梁、线脚就不会在墙上洇出脏影
    global _S,_B
    e=np.linalg.norm(tris[:,[1,2,0]]-tris,axis=2).max(1);w=np.linalg.norm(np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0]),axis=1)/np.maximum(e,1e-9)
    _B=_embree(tris[(w>BIG)&(True if small is None else ~small)])
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    _S=rs.EmbreeScene();TriangleMesh(_S,tris.astype('f4'))
def _run(S,o,d,R):return np.asarray(S.run(o.astype('f4'),d.astype('f4'),query='DISTANCE',dists=np.full(len(o),R,'f4')))
def ao(P,N,n=40):
    if _S is None or not len(P):return np.ones(len(P),'f4')
    P=np.asarray(P,'f8');N=np.asarray(N,'f8');o=np.ones(len(P),'f4')
    big=(_run(_B,P+N*.01,-N,.03)<.029)|ROOM;up=N[:,1]>.9
    for k,S,R in((big&~up,_B,1.5),(~big&~up,_S,1.5),(up,_S,1.9)):o[k]=_ao(S,P[k],N[k],R,n)
    o[up]=np.maximum(o[up],.42)
    if ROOM:o[~up]=1-(1-o[~up])*SOFT
    return o if POST is None else POST(P,o)
def _ao(_S,P,N,R,n):
    g=np.random.RandomState(3);i=np.arange(n)+.5;r=np.sqrt(i/n);t=i*2.399963;D=np.c_[r*np.cos(t),r*np.sin(t),np.sqrt(1-i/n)]
    out=np.zeros(len(P),'f4')
    for a in range(0,len(P),60000):
        p,q=P[a:a+60000].astype('f8'),N[a:a+60000].astype('f8');h=np.where(np.abs(q[:,1:2])<.9,[[0,1.,0]],[[1.,0,0]]);u=np.cross(h,q);u/=np.linalg.norm(u,axis=1)[:,None]+1e-9;w=np.cross(q,u)
        d=(u[:,None]*D[None,:,0:1]+w[:,None]*D[None,:,1:2]+q[:,None]*D[None,:,2:3]);o=np.repeat((p+q*.012)[:,None],n,1)
        x=_S.run(o.reshape(-1,3).astype('f4'),d.reshape(-1,3).astype('f4'),query='DISTANCE',dists=np.full(len(p)*n,R,'f4')) if True else None
        x=np.minimum(np.asarray(x).reshape(len(p),n),R);out[a:a+60000]=1-np.mean((1-x/R)**1.0,1)
    return np.clip(out,0,1)

def split2(A,L,amin,Lf=None):          # 地面可以切得更细，家具脚下的影子才圆
    if not Lf:return split(A,L,amin)
    f=np.repeat(A[1].reshape(-1,3,3)[:,:,1].mean(1)>.9,3);p=split([a[~f] for a in A],L,amin);q=split([a[f] for a in A],Lf,.02)
    return [np.concatenate(z) for z in zip(p,q)]

def lamps(P,N,L):          # 晚上灯照多亮，烘进第二套 UV 的 x。L=[(x,y,z,强,远)]，有东西挡着就没有
    P=np.asarray(P,'f8');N=np.asarray(N,'f8');o=np.zeros(len(P));big=((_run(_B,P+N*.01,-N,.03)<.029)|ROOM)&(N[:,1]<.9)          # 大墙面只看大面挡不挡，线脚、墙角石不会切出一块一块的光
    for x,y,z,I,R in L:
        d=np.array([x,y,z])-P;r=np.linalg.norm(d,axis=1);k=np.where(r<R)[0]
        if not len(k):continue
        u=d[k]/np.maximum(r[k],.05)[:,None];c=np.einsum('ij,ij->i',u,N[k]);h=np.clip((P[k,1]-y+.5)/1.6,0,1);e=I*np.clip(c*.7+.3,0,1)*(1-(r[k]/R)**2)**2/(1+(r[k]/(R*.35))**2)*(1-.72*h*h*(3-2*h))
        q=k[e>.002];e=e[e>.002]
        for S,w in((_B,big[q]),(_S,~big[q])):
            j=q[w]
            if len(j):t=np.maximum(r[j]-.42,.02);o[j]+=e[w]*(np.asarray(S.run((P[j]+N[j]*LOFF).astype('f4'),(d[j]/np.maximum(r[j],.05)[:,None]).astype('f4'),query='DISTANCE',dists=t.astype('f4')))>=t-.01)
    return np.c_[np.clip(o,0,1.5),np.zeros(len(o))].astype('<f4')

def windows(P,N,W,k=.9):          # 白天窗光照多亮：每扇窗当一块发光的面，九个点。W=[(四角, 朝外的法线)]，返回 0 到 .98
    P=np.asarray(P,'f8');N=np.asarray(N,'f8');o=np.zeros(len(P));big=((_run(_B,P+N*.01,-N,.03)<.029)|ROOM)&(N[:,1]<.9)
    for Q,n in W:
        Q=np.asarray(Q,'f8');n=np.asarray(n,'f8');A=np.linalg.norm(Q[1]-Q[0])*np.linalg.norm(Q[3]-Q[0]);s=[(a,b) for a in(.17,.5,.83) for b in(.17,.5,.83)]
        for a,b in s:
            w=Q[0]+(Q[1]-Q[0])*a+(Q[3]-Q[0])*b-n*.32;d=w-P;r=np.linalg.norm(d,axis=1);i=np.where((r<9.)&(d@n>-.05))[0]
            if not len(i):continue
            u=d[i]/np.maximum(r[i],.05)[:,None];e=A/9*np.clip(np.einsum('ij,ij->i',u,N[i])*.85+.15,0,1)*np.clip(u@n,0,1)**.7/np.maximum(r[i]**1.5,.5);q=i[e>.0006];e=e[e>.0006]
            for S,m in((_B,big[q]),(_S,~big[q])):
                j=q[m]
                if len(j):t=np.maximum(r[j]-.05,.02);o[j]+=e[m]*(np.asarray(S.run((P[j]+N[j]*LOFF).astype('f4'),(d[j]/np.maximum(r[j],.05)[:,None]).astype('f4'),query='DISTANCE',dists=t.astype('f4')))>=t-.01)
    return .98*(1-np.exp(-o*k))

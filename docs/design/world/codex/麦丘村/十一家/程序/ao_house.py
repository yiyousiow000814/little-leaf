# 脚下、屋檐下、角落的软影，烤在顶点颜色的 A（1 亮，0 暗）。固定的东西都算；窗里的房间、玻璃、叶子不算
from mathutils.bvhtree import BVHTree as _BV
AOR=1.15;AON=36                     # 看多远（米）、每点看几个方向
_P=[]
for g_,o_ in G_.items():
    if g_=='window_rooms' or g_.startswith('flyer'):continue
    for k_,(p_,n_,c_,u_) in arrays(o_,HX).items():
        if k_ in('glass','leaf'):continue
        _P.append(p_)
_gz=globals().get('GZ') or (lambda u:YD)   # 门前的地面
_q=[(-30,-20,_gz(-30)),(30,-20,_gz(30)),(30,0,_gz(30)),(-30,0,_gz(-30)),(-30,0,YD),(30,0,YD),(30,40,YD),(-30,40,YD)]
_P.append(np.array([_q[i] for i in(0,1,2,0,2,3,4,5,6,4,6,7)],'f4'))
_P=np.concatenate(_P);_T=_BV.FromPolygons(_P.tolist(),np.arange(len(_P)).reshape(-1,3).tolist(),all_triangles=True)
_i=np.arange(AON)+.5;_r=np.sqrt(_i/AON);_a=_i*2.399963;DIR_=np.c_[_r*np.cos(_a),_r*np.sin(_a),np.sqrt(1-_r*_r)]
def _split(P,N,C,U,mi,L):
    """长边从中间切开，两边的三角切在同一点，不会裂"""
    for _ in range(9):
        T=P.reshape(-1,3,3);e=np.linalg.norm(T-T[:,[1,2,0]],axis=2)>L[mi][:,None];n=e.sum(1)
        if not n.any():break
        A=np.concatenate([P,N,C,U],1).reshape(-1,3,A_:=P.shape[1]+N.shape[1]+C.shape[1]+U.shape[1]);out=[A[n==0]];mo=[mi[n==0]]
        for c in(1,2,3):
            w=np.nonzero(n==c)[0]
            if not len(w):continue
            s_=np.argmax(e[w],1) if c==1 else (np.argmin(e[w],1)+1)%3 if c==2 else np.zeros(len(w),int);r=(s_[:,None]+[0,1,2])%3;B=A[w[:,None],r];a,b,d=B[:,0],B[:,1],B[:,2];m1,m2,m3=(a+b)/2,(b+d)/2,(d+a)/2
            for t in {1:((a,m1,d),(m1,b,d)),2:((a,m1,m2),(m1,b,m2),(a,m2,d)),3:((a,m1,m3),(m1,b,m2),(m3,m2,d),(m1,m2,m3))}[c]:out.append(np.stack(t,1));mo.append(mi[w])
        A=np.concatenate(out).reshape(-1,A_);mi=np.concatenate(mo);P,N,C,U=A[:,:3],A[:,3:6],A[:,6:9],A[:,9:11]
    return P,N,C,U,mi
def _grid(A,mi,g):
    """三角照固定的格子线切开（世界位置每 g 米一条），相邻的三角切在同一条线上；软影就不会顺着细长三角拉成放射状"""
    done=[];dm=[]
    for ax in(0,1,2):
        for _ in range(16):
            x=A[:,:,ax]/g;lo,hi=x.min(1),x.max(1);a,b=np.floor(lo+1e-3)+1,np.ceil(hi-1e-3)-1;w=b>=a
            if not w.any():break
            d=np.floor((a+b)/2)[w]*g;T=A[w];v=T[:,:,ax]-d[:,None];v[np.abs(v)<1e-5]=0;sg=np.sign(v);out=[A[~w]];mo=[mi[~w]];M_=mi[w];n=len(T);I=np.arange(n)
            ok=(sg>0).any(1)&(sg<0).any(1)
            if (~ok).any():out.append(T[~ok]);mo.append(M_[~ok]);T,v,sg,M_=T[ok],v[ok],sg[ok],M_[ok]
            z=(sg==0).any(1);o=~z
            if z.any(): # 线穿过一个角
                k=np.argmin(np.abs(sg[z]),1);r=(k[:,None]+[0,1,2])%3;B=T[z][np.arange(z.sum())[:,None],r];q=v[z][np.arange(z.sum())[:,None],r];t=q[:,1]/(q[:,1]-q[:,2]);m=B[:,1]+(B[:,2]-B[:,1])*t[:,None]
                for h in((B[:,0],B[:,1],m),(B[:,0],m,B[:,2])):out.append(np.stack(h,1));mo.append(M_[z])
            if o.any(): # 一个角在一边，两个角在另一边
                so=sg[o];k=np.argmax(so*np.sign(so.sum(1))[:,None]<0,1);r=(k[:,None]+[0,1,2])%3;J=np.arange(o.sum())[:,None];B=T[o][J,r];q=v[o][J,r]
                m=B[:,0]+(B[:,1]-B[:,0])*(q[:,0]/(q[:,0]-q[:,1]))[:,None];h_=B[:,0]+(B[:,2]-B[:,0])*(q[:,0]/(q[:,0]-q[:,2]))[:,None]
                for h in((B[:,0],m,h_),(m,B[:,1],B[:,2]),(m,B[:,2],h_)):out.append(np.stack(h,1));mo.append(M_[o])
            A=np.concatenate(out);mi=np.concatenate(mo)
    return A,mi
def soft(name,P,N,C,U,mi,ks,tf):
    if name in('window_rooms','far','wall_shadow','roof_shadow','rail_shadow') or name.startswith('flyer'):return P,N,C,U,mi,np.ones(len(P))
    if name=='house_body':
        P,N,C,U,mi=_split(P,N,C,U,mi,np.array([{'stone':.42,'joint':.42,'wood':.42}.get(k,99.) for k in ks]))
        A=np.concatenate([P,N,C,U],1).reshape(-1,3,11).astype('f8');w=np.array([k=='plaster' for k in ks])[mi];G_a,G_m=_grid(A[w],mi[w],.19)
        A=np.concatenate([A[~w],G_a]);mi=np.concatenate([mi[~w],G_m]);e=np.linalg.norm(np.cross(A[:,1,:3]-A[:,0,:3],A[:,2,:3]-A[:,0,:3]),axis=1)>1e-9;A=A[e].reshape(-1,11);mi=mi[e];P,N,C,U=A[:,:3],A[:,3:6],A[:,6:9],A[:,9:11]
    q_=np.round(P*2e4).astype('i8').reshape(-1,3,3);k_=(q_[:,0]!=q_[:,1]).any(1)&(q_[:,1]!=q_[:,2]).any(1)&(q_[:,0]!=q_[:,2]).any(1);r_=np.repeat(k_,3);P,N,C,U,mi=P[r_],N[r_],C[r_],U[r_],mi[k_] # 切完以后两个角并在一起的细三角拿掉
    N0=N;N=N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-9);pl=np.array([k=='plaster' for k in ks])[np.repeat(mi,3)]
    if pl.any(): # 灰泥墙照三角自己的朝向算，磨圆的法线会把软影带歪
        T=P.reshape(-1,3,3);f=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);f/=np.linalg.norm(f,axis=1,keepdims=True)+1e-12;f=np.repeat(f,3,0);f*=np.sign((f*N).sum(1,keepdims=True)+1e-9);N=np.where(pl[:,None],f,N)
        fl=pl&(np.abs(f).max(1)>.99);print('平墙法线歪',int((fl&((f*N0).sum(1)<.995*np.linalg.norm(N0,axis=1))).sum()),'/',int(fl.sum()));C=C.copy();m3=np.repeat(mi,3)
        for k in np.unique(m3[fl]): # 顶点颜色也一样：大墙面只留一个颜色，深浅交给软影
            for ax in(0,1,2):
                w=fl&(m3==k)&(np.abs(f).argmax(1)==ax)
                if w.sum()>3000:print('墙色散',C[w].std(0).round(4));C[w]=np.median(C[w],0)
        N0=np.where(fl[:,None],f,N0) # 平的墙面一律朝正前方，不让边角的圆法线顺着细长三角拉成斜影
    jo=np.array([k=='joint' for k in ks])[np.repeat(mi,3)];skip=np.array([k in('glass','leaf') for k in ks])[np.repeat(mi,3)]
    R=np.array(tf);W=P@R[:3,:3].T+R[:3,3];Q=N@R[:3,:3].T
    key=np.round(np.c_[W/.025,Q*3,jo]).astype('i8');_,i0,iv=np.unique(key,axis=0,return_index=True,return_inverse=True);iv=iv.reshape(-1);o=np.ones(len(i0))
    for j,i in enumerate(i0):
        if skip[i]:continue
        n=Q[i]
        if not np.isfinite(n).all() or n@n<.5:continue
        h=np.array((0,0,1.)) if abs(n[2])<.9 else np.array((1.,0,0));x=np.cross(h,n);x/=np.linalg.norm(x);D=DIR_@np.array((x,np.cross(n,x),n));b=(W[i]+n*(.06 if jo[i] else .022)).tolist();s=0.
        for d in D.tolist():
            t=_T.ray_cast(b,d,AOR)[3]
            if t is not None:s+=1-t/AOR
        o[j]=1-s/AON
    A=o[iv];A=np.where(pl,np.maximum(A,.5),A);N=N0;print('软影',name,len(i0),round(float(A.mean()),3));return P,N,C,U,mi,A

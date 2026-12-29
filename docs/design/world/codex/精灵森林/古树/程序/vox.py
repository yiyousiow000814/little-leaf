# ---- 自动找路:在离树皮不远的地方,一步最多升三分之一,不急转弯,不穿过木头和别的路
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
def voxroute(box,src,dst,nm,w=2.,band=(2.1,6.),kinds=('主路','台','树根','枝路','侧路','家路','木桥'),near=9.,kind='主路',maxd=900,steep=1):
    x0,x1,y0,y1,z0,z1=box;H=3.;nx,ny,nz=int((x1-x0)/H)+1,int((y1-y0)/H)+1,int(z1-z0)+1;D_=np.full((nx,ny,nz),50.,'f4');DE=D_.copy();gx=x0+H*np.arange(nx);gy=y0+H*np.arange(ny);gz=z0+np.arange(nz)
    pad=band[1]+2.
    for cx,cy,cz,r,f in WOODP:
        if not(x0-r-pad<cx<x1+r+pad and y0-r-pad<cy<y1+r+pad and z0-r*f-pad<cz<z1+r+pad):continue
        i0,i1=np.searchsorted(gx,[cx-r-pad,cx+r+pad]);j0,j1=np.searchsorted(gy,[cy-r-pad,cy+r+pad]);k0,k1=np.searchsorted(gz,[cz-(r+pad)*f,cz+r+pad])
        if i0>=i1 or j0>=j1 or k0>=k1:continue
        dz=gz[k0:k1]-cz;dz=np.where(dz<0,dz/f,dz);d=np.sqrt(((gx[i0:i1]-cx)**2)[:,None,None]+((gy[j0:j1]-cy)**2)[None,:,None]+(dz**2)[None,None,:]).astype('f4')-.97*r;b=D_[i0:i1,j0:j1,k0:k1];np.minimum(b,d,out=b);b=DE[i0:i1,j0:j1,k0:k1];np.minimum(b,d+.1*r,out=b)
    up=np.minimum(np.roll(D_,-1,2),np.roll(D_,-2,2));ok=(D_>band[0])&(up>1.2);nearw=D_<band[1]
    G2=np.stack(np.meshgrid(gx,gy,indexing='ij'),-1);gr=ground(G2.reshape(-1,2)).reshape(nx,ny);ok&=gz[None,None,:]>gr[:,:,None]+.0;nearw|=gz[None,None,:]<gr[:,:,None]+1.6
    S_=np.array([p for p,_ in src]);ends=np.vstack([S_]+[np.asarray(d)[None] for d in dst.values()]);KE=cKDTree(ends)
    # 别的路和台子要让开
    ok0=ok;ok=np.ones(ok0.shape,bool)&(gz[None,None,:]>gr[:,:,None])
    for Y in PATHS:
        if Y['kind'] not in kinds:continue
        q=Y['P'];q=q[(q[:,0]>x0-5)&(q[:,0]<x1+5)&(q[:,1]>y0-5)&(q[:,1]<y1+5)&(q[:,2]>z0-6)&(q[:,2]<z1+6)]
        if not len(q):continue
        q=q[KE.query(q)[0]>near] if Y['kind']!='台' else q;rad=(6. if Y['kind']=='台' else Y['w']/2+w/2+.7)
        for p in q[::2]:
            i0,i1=np.searchsorted(gx,[p[0]-rad,p[0]+rad]);j0,j1=np.searchsorted(gy,[p[1]-rad,p[1]+rad]);k0,k1=np.searchsorted(gz,[p[2]-(4.6 if Y['kind']=='台' else 3.3),p[2]+(2.9 if Y['kind']!='台' else 2.9)]);ok[i0:i1,j0:j1,k0:k1]=False
    for b,bw in BODY:
        i0,i1=np.searchsorted(gx,[b[0]-bw-2,b[0]+bw+2]);j0,j1=np.searchsorted(gy,[b[1]-bw-2,b[1]+bw+2]);k0,k1=np.searchsorted(gz,[b[2]-4,b[2]+bw*1.6+3])
        if i0<i1 and j0<j1:ok[i0:i1,j0:j1,k0:k1]=False
    FR=ok;ok=ok0&ok;F_=ok&nearw
    def bk(M,v0):
        c=np.argwhere(M);P=np.column_stack([gx[c[:,0]],gy[c[:,1]],gz[c[:,2]]]);a=np.minimum(inbark(P+[0,0,1.]),inbark(P+[0,0,2.]));d,i=KQ.query(P);k=(a<v0)|((QN[i,2]<-.55)&(P[:,2]>ground(P[:,:2])+4.)&(d<band[1]+3));M[tuple(c[k].T)]=False;return M
    F_=bk(F_,.7)
    # 起点和终点附近放宽一点
    def cells(p,R=4.5,out=None):
        i0,i1=np.searchsorted(gx,[p[0]-R,p[0]+R]);j0,j1=np.searchsorted(gy,[p[1]-R,p[1]+R]);k=int(np.clip(round(p[2]-z0),0,nz-1));r_=[(i,j,min(k+q_,nz-1)) for q_ in(0,1) for i in range(i0,i1) for j in range(j0,j1) if np.hypot(gx[i]-p[0],gy[j]-p[1])<R and DE[i,j,k]>-1.2 and (out is None or (np.array([gx[i],gy[j]])-p[:2])@out[:2]>.3)];return r_
    for p in ends:
        i0,i1=np.searchsorted(gx,[p[0]-15,p[0]+15]);j0,j1=np.searchsorted(gy,[p[1]-15,p[1]+15]);k0,k1=np.searchsorted(gz,[p[2]-7,p[2]+7]);k1=min(k1,nz-3);b=DE[i0:i1,j0:j1,k0:k1];F_[i0:i1,j0:j1,k0:k1]|=(b>.1)&(DE[i0:i1,j0:j1,k0+2:k1+2]>1.)&FR[i0:i1,j0:j1,k0:k1]&(b<9)
    sc_=[];tc={}
    for p,o in src:
        for c in cells(p,5.,o):F_[c]=True;sc_.append((c,p))
    for k,p in dst.items():
        tc[k]=cells(np.asarray(p))
        for c in tc[k]:F_[c]=True
    idx=np.full(F_.shape,-1,np.int32);C_=np.argwhere(F_);idx[tuple(C_.T)]=np.arange(len(C_));n=len(C_);MV=[(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)];Rr=[];Cc=[];Vv=[]
    for d2,(a,b) in enumerate(MV):
        for dz in(-1,0,1):
            t=C_+[a,b,dz];m=(t[:,0]>=0)&(t[:,0]<nx)&(t[:,1]>=0)&(t[:,1]<ny)&(t[:,2]>=0)&(t[:,2]<nz);f=np.flatnonzero(m);j=idx[tuple(t[f].T)];f=f[j>=0];j=j[j>=0];ln=H*np.hypot(a,b)
            for tr in(-1,0,1):Rr.append(f*8+(d2+tr)%8);Cc.append(j*8+d2);Vv.append(np.full(len(f),ln+(1.2 if tr else 0)+.4*abs(dz),'f4'))
    A=coo_matrix((np.concatenate(Vv),(np.concatenate(Rr),np.concatenate(Cc))),shape=(n*8,n*8)).tocsr();so={}
    for c,p in sc_:
        for d in range(8):so[int(idx[c])*8+d]=p
    if not so:print('找路 没有起点',nm);return list(dst)
    ds,pr,_=dijkstra(A,indices=list(so),min_only=True,return_predecessors=True);par={};miss=[];endp={}
    pos=lambda c:np.array([gx[C_[c][0]],gy[C_[c][1]],gz[C_[c][2]]])
    kids={};roots={}
    for k,p in sorted(dst.items(),key=lambda t:min([ds[int(idx[c])*8+d] for c in tc[t[0]] for d in range(8)] or [1e9])):
        b=min([(ds[int(idx[c])*8+d],int(idx[c])*8+d) for c in tc[k] for d in range(8)] or [(np.inf,0)])
        if not b[0]<maxd:miss.append(k);continue
        s_=b[1];endp[k]=s_//8;L_=[]
        while s_>=0 and s_ not in so:
            q=int(pr[s_]);L_.append((s_//8,q//8));s_=q
        # 已经有路的格子就并进去
        for a,q in L_:
            if a in par:break
            par[a]=q
        roots[s_//8]=so.get(s_,None)
    for a,q in par.items():kids.setdefault(q,[]).append(a)
    jn={c for c,v in kids.items() if len(v)>1}|set(endp.values())|{q for q in kids if q not in par};E_=[]
    for a in list(jn):
        if a not in par:continue
        L_=[a];q=par[a]
        while q not in jn:L_.append(q);q=par[q]
        L_.append(q);E_.append(L_)
    out=[]
    for L_ in E_:
        P=np.array([pos(c) for c in L_[::-1]]);h=[]
        if L_[-1] in roots and roots[L_[-1]] is not None:P=np.vstack([roots[L_[-1]],P])
        for k,c in endp.items():
            if c==L_[0]:P=np.vstack([P,np.asarray(dst[k])]);break
        u0=np.r_[0,np.cumsum(np.maximum(np.hypot(*np.diff(P[:,:2],axis=0).T),1e-3))];u=np.linspace(0,u0[-1],max(int(u0[-1]),4)+1);Q=np.column_stack([np.interp(u,u0,P[:,j]) for j in range(3)]);a,b=Q[0].copy(),Q[-1].copy();e=np.minimum(1,np.minimum(u,u[-1]-u)/6.)[:,None];Q=Q*(1-e)+np.column_stack([gaussian_filter1d(Q[:,j],3.2,mode='nearest') for j in range(3)])*e;Q[0]=a;Q[-1]=b;Q=pushout(Q,w)
        uu=np.r_[0,np.cumsum(np.hypot(*np.diff(Q[:,:2],axis=0).T))];z=maj(uu,Q[:,2],.36);
        if abs(z[0]-a[2])<.02 and abs(z[-1]-b[2])<.02:Q[:,2]=z
        X=strip(Q,w,nm,kind,UPS,lampd=15,fix=False)[0];strut(X);CLIMB.append(X[::2]);out.append(X)
    for k in miss:print('  不通',k,'起步的格子',len(tc[k]),'周围',round(float(DE[tuple(np.array(tc[k]).T)].max()),1) if tc[k] else '')
    print('找路',nm,'格子',n,'段',len(E_),'总长',round(sum(float(np.hypot(*np.diff(q[:,:2],axis=0).T).sum()) for q in out)),'到不了',miss);return miss
def strut(Q,st=17):
    # 路下面的弯木撑,从树皮长出来
    for j in range(6,len(Q)-3,st):
        v=Q[j]-[0,0,1.8]-WOODP[:,:3];d=np.linalg.norm(v,axis=1)-WOODP[:,3];i=int(np.argmin(d))
        if d[i]>16 or d[i]<.5:continue
        e=Q[j]-[0,0,1.8]-v[i]/np.linalg.norm(v[i])*(d[i]+WOODP[i,3]*.12+1.)-np.array([0,0,min(d[i]*.6,4.)]);tube(np.array([Q[j]-[0,0,.35],(Q[j]*.45+e*.55)-[0,0,.3],e]),[.24,.34,.55],5,0,'6b5136')

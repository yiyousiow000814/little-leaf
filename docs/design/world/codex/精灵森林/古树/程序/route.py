def route(pts,w,sm=.375,tail=.6):
    P=[list(map(float,p)) for p in pts];a0,h0=P[0];a1,h1=P[-1];R=abs(h1-h0);sg0=np.sign(a1-a0) or 1.
    for it in range(80):
        A=[p[0] for p in P];ph=[];lg=[]
        for i in range(len(A)-1):n=max(int(abs(A[i+1]-A[i])*2.9/.8),3);x=np.linspace(0,1,n,endpoint=i==len(A)-2);ph.append(A[i]+(A[i+1]-A[i])*x);lg.append(np.full(n,i))
        ph=np.concatenate(ph);lg=np.concatenate(lg)
        if it==0:hh=np.interp(np.r_[0,np.cumsum(np.abs(np.diff(ph)))],np.r_[0,np.cumsum(np.abs(np.diff(A)))],np.linspace(h0,h1,len(A))) if len(A)>1 else np.full(len(ph),h0)
        else:hh=np.interp(np.linspace(0,1,len(ph)),np.linspace(0,1,len(hh)),hh)
        for _ in range(3):
            e=np.max([env(ph+d,hh+k) for d in(-.7,0,.7) for k in(-1,1,3)],0);r=np.maximum(gaussian_filter1d(e,5,mode='nearest'),gaussian_filter1d(maximum_filter1d(e,7),4,mode='nearest')-1)+.2
            for _2 in range(6):
                q=cyl(r+w/2,ph,hh);d=np.minimum(inbark(q+[0,0,1.1]),inbark(q+[0,0,2.]));p_=np.clip(w/2+.35-d,0,6)
                if p_.max()<.05:break
                r=r+gaussian_filter1d(maximum_filter1d(p_,5),1.5,mode='nearest')
            cen=cyl(r+w/2,ph,hh);u=np.r_[0,np.cumsum(np.maximum(np.hypot(*np.diff(cen[:,:2],axis=0).T),1e-3))]
            T_=[i for i in range(1,len(A)-1) if (A[i]-A[i-1])*(A[i+1]-A[i])<0];ut=[float(u[np.argmax(lg==i)]) for i in T_]
            fl_=[(0,.6)]+[(t-1.4,t+1.4) for t in ut]+[(u[-1]-tail,u[-1])];k=[(0,0.)];c=0.
            for (p0,p1),(q0,q1) in zip(fl_[:-1],fl_[1:]):k.append((p1,c));c+=max(q0-p1,.01);k.append((q0,c))
            k.append((u[-1],c));k=np.array(k);hh=h0+(h1-h0)*np.interp(u,k[:,0],k[:,1])/c
        if R<=sm*c-.3 or R<.05:break
        if len(P)==2:P.insert(1,[a1+sg0*1.2,0])
        else:
            i=1+it%(len(P)-2);P[i][0]+=(np.sign(P[i][0]-P[i-1][0]) or sg0)*1.1
    else:return None
    segs=prof(u,hh,UPS,'上树 %s'%(pts[0],));z=zc(u,segs);ex=np.zeros(len(u));lane=np.zeros(len(u));up=1 if h1>=h0 else -1
    for t in ut:
        d=u-t;low=(d<0) if up>0 else (d>=0);e=(w+.15)*(1-ease((np.abs(d)-3)/7.));e=np.where(np.abs(d)<10,e,0);lane=np.maximum(lane,np.where(low,e,0));ex=np.maximum(ex,np.where(low,e,np.where(np.abs(d)<1.4,w+.15,0)))
    s1=np.sign(A[-1]-A[-2])
    if h1>h0+3 and w>1.8:
        for D in DECKS:
            for k,sd in((0,1),(-1,-1)):
                if abs((D.PH[k]-a1+180)%360-180)<3 and abs(D.HH[k]-h1)<3 and s1!=sd:
                    q=D.WW[:13] if k==0 else D.WW[-13:];off=float(min(q.max(),6.))+.3;d=u[-1]-u;e=off*(1-ease((d-8)/8.));lane=np.maximum(lane,e);ex=np.maximum(ex,e)
    return SimpleNamespace(ph=ph,h=z,u=u,r=r,ro=r+w+ex,segs=segs,cen=cyl(r+w/2+lane,ph,z),w=w,ut=ut,R=R,ends=(tuple(pts[0]),tuple(pts[-1])))
def clash(X,skip=5.):
    m=(X.u>skip)&(X.u<X.u[-1]-3);p,z=X.ph,X.h
    for a,b,w2,h2 in SPOT:
        if (m&(np.abs((a+.31*(z-b)-p+180)%360-180)*2.9<w2/2+1.)&(z>b-3.)&(z<b+h2+.8)).any():return True
    C_=X.cen[m]
    if len(C_)<2:return False
    for Y in PATHS:
        if Y['kind'] not in('主路','家路','台'):continue
        Q=Y['P'];
        if np.abs(Q-C_.mean(0)).min(0).max()>60:continue
        k=cKDTree(Q[:,:2]);d,i=k.query(C_[:,:2]);dz=np.abs(Q[i,2]-C_[:,2])
        if ((d<(X.w+Y['w'])/2+.4)&(dz<2.9)).any():return True
    if (inbark(X.cen[2:-6]+[0,0,1.2])<.25).any():return True
    return not all(clearO(q+[0,0,1.2],1.6) for q in C_[::3])
def gapto(p):
    b=1e9
    for Y in PATHS:
        if Y['kind'] in('台','主路'):
            q=Y['P'];m=np.abs(q[:,2]-p[2])<.12
            if m.any():b=min(b,float(np.hypot(*(q[m][:,:2]-p[:2]).T).min()))
    return b
def joinup(p,skip,w=2.,lim=21.,ks=('台','主路'),kd='接头'):
    # 两段路的头差几步的地方,补一块平的
    b=(1e9,None)
    for Y in PATHS:
        if Y['kind'] not in ks or Y is skip:continue
        q=Y['P'];m=np.abs(q[:,2]-p[2])<.12
        if m.any():d=np.hypot(*(q[m][:,:2]-p[:2]).T);k=int(np.argmin(d));b=min(b,(float(d[k]),tuple(q[m][k])))
    if b[1] is None or b[0]>lim:print('头接不上',p.round(1),b[0]);return
    if b[0]>.6:
        a=np.array(p);q=np.array(b[1]);v=q-a;v[2]=0;v/=np.linalg.norm(v);n=max(int(b[0]/.6),2)+1;P=np.linspace(a-v*.8,q+v*.8,n+2);P[:,2]=np.linspace(a[2],q[2],n+2);strip(P,w,kd,kd,rail=0,lampd=0,fix=False)
def drawroute(X,nm,kind):
    ri=cyl(X.r-2.5,X.ph,X.h);ro=cyl(X.ro,X.ph,X.h);SF=[[a,b,p+F,q+F,n_] for a,b,p,q,n_ in X.segs];walkmesh(X.u,ri[:,:2],ro[:,:2],SF,'b99a68','937650',.7);n=len(X.u);sheet_(np.stack([cyl(X.ro,X.ph,X.h-.45),cyl(X.ro-.1,X.ph,X.h-.8),cyl(X.r+X.w*.4,X.ph,X.h-1.7),cyl(np.minimum(env(X.ph,X.h-3)-1,X.r),X.ph,X.h-3.4)],1),'6f5538','ElderBark');tube(cyl(X.ro-.1,X.ph,X.h+1.1)[::2],.11,5,0,'6f8f4a')
    for k in range(5,n-3,int(g.integers(12,20))):lamp(cyl(np.array([X.ro[k]-.15]),X.ph[k:k+1],X.h[k:k+1]+1.9)[0],.42)
    for k in range(2,n-1,4):tube(cyl(np.full(2,X.ro[k]-.1),np.full(2,X.ph[k]),X.h[k]+np.array([-.1,1.1])),.06,4,0,'7a5c3b')
    CLIMB.append(X.cen);CQ.append(np.column_stack([X.ph,X.h,flat_(X.u,X.segs)]));rec(nm,X.w,X.u,X.cen,SF,kind);Y_=PATHS[-1];joinup(X.cen[0],Y_,min(X.w,2.));kind=='主路' and joinup(X.cen[-1],Y_)
def climb(pts,w=2.2,say=True,nm='主路',kind='主路'):
    X=route(pts,w)
    if X is None:print('台阶排不下',pts);return
    cl_=clash(X);drawroute(X,nm,kind);
    if say:print('台阶',pts[0],pts[-1],'高',round(X.R),'长',round(float(X.u[-1])),'撞' if cl_ else '')
    return X
def WPTS():return np.vstack([np.column_stack([D.PH,D.HH,D.FLAT]) for D in DECKS]+CQ[:NC])
def homelink(ph,h,wd,tries=14):
    # 找一条走得到这间屋的小路:从主路的平台出发
    W=WPTS();W=W[W[:,2]>.5];du=((W[:,0]-ph+180)%360-180)*2.9;dh=W[:,1]-h;d=np.hypot(du,dh);tl=wd*.5+.8;m=(np.abs(du)>tl+1.5)&(np.abs(du)<66)&(np.abs(dh)<=.36*(np.abs(du)-tl)-.3);k=np.flatnonzero(m);k=k[np.argsort(d[k])]
    n=0;seen=[]
    for j in k:
        if any(abs(du[j]-a)<4 and abs(dh[j]-b)<4 for a,b in seen):continue
        seen.append((du[j],dh[j]));n+=1
        if n>tries:return None
        X=route([(ph+du[j]/2.9,W[j,1]),(ph,h)],1.5,tail=tl)
        if X is not None and gapto(X.cen[0])<8 and not clash(X):return X
    return None

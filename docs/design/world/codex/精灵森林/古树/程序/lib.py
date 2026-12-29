# ---- 能走的路:平地、最多 8% 的斜坡、台阶(每级最高 0.17,踏面 0.30,最多 12 级一个平台)
RIS,TRD=.17,.30;PATHS=[];BAD=[]
def mono(u,z,order,segs,tag):
    n0=len(BAD);s0=len(segs);mono_(u,z,order,segs,tag)
    if len(BAD)>n0:
        L=float(u[-1]-u[0]);N=int(np.ceil(abs(z[-1]-z[0])/RIS-1e-6));nf=int(np.ceil(N/12));fl=(L-TRD*N)/(nf+1)
        if nf and fl*(nf+1)>=1.2*max(nf-1,0)+1.2:
            del BAD[n0:];del segs[s0:];e=float(np.clip((L-TRD*N-1.22*(nf-1))/2,.2,.8)) if nf>1 else fl;m=(L-TRD*N-2*e)/max(nf-1,1);p=float(u[0]);c=float(z[0]);rs=(float(z[-1])-c)/N;k=0
            for i in range(nf):
                a=e if i==0 else m;segs.append([p,p+a,c,c,0]);p+=a;n=N//nf+(i<N%nf);segs.append([p,p+TRD*n,c,c+rs*n,n]);p+=TRD*n;c+=rs*n
            segs.append([p,float(u[-1]),c,c,0])
def mono_(u,z,order,segs,tag):
    sg=1. if z[-1]>=z[0] else -1.;y=np.minimum(np.maximum.accumulate(sg*(z-z[0])),sg*(z[-1]-z[0]));R=float(y[-1]);uE=float(u[-1]);pos=float(u[0]);cur=0.;Z0=float(z[0])
    def add(a,b,p,q,n):
        if b-a>1e-6 or n:segs.append([a,b,Z0+sg*p,Z0+sg*q,n])
    while pos<uE-1e-6:
        rem=R-cur
        if rem<1e-3:add(pos,uE,cur,R,0);return
        q=pos+4. if uE-pos>6 else uE;yq=R if q==uE else max(cur,float(np.interp(q,u,y)))
        if yq-cur<=.08*(q-pos):add(pos,q,cur,yq,0);pos=q;cur=yq;continue
        N=int(np.ceil(rem/RIS-1e-6));rs=rem/N;ch=None
        for n in order:
            if n>N:continue
            uq=float(u[min(np.searchsorted(y,cur+n*rs-1e-6),len(u)-1)])
            if n==N and uE-uq<2.5:uq=uE
            if n<N and uq>=uE-.3:continue
            if uq-pos>=TRD*n+1.2-1e-6:ch=(n,uq);break
        if ch is None:
            n=min(N,12);uq=pos+TRD*n+1.2
            if uq>uE+1e-6 or (n==N and uE-uq<2.5):
                if uE-pos<TRD*n+.6 or n<N:BAD.append((tag,round(rem,2),round(uE-pos,2)));
                if n<N or uE-pos<TRD*n:segs.append([pos,uE,Z0+sg*cur,Z0+sg*R,N]);return
                uq=uE
            ch=(n,uq)
        n,uq=ch
        if 0<N-n<3 and N<=12 and uE-pos>=TRD*N+1.2 and uE-uq<4:n,uq=N,uE
        f=pos+(uq-pos-TRD*n)/2;add(pos,f,cur,cur,0);add(f,f+TRD*n,cur,cur+n*rs,n);cur+=n*rs;add(f+TRD*n,uq,cur,cur,0);pos=uq
def prof(u,z,order=tuple(range(12,2,-1))+(2,1),tag='',hy=.5):
    u=np.asarray(u,float);z=np.asarray(z,float);K=[0];lo=hi=0;dr=0
    for i in range(1,len(z)):
        if z[i]>z[hi]:hi=i
        if z[i]<z[lo]:lo=i
        if dr>=0 and z[hi]-z[i]>hy and hi>K[-1]:K.append(hi);dr=-1;lo=i;hi=i
        elif dr<=0 and z[i]-z[lo]>hy and lo>K[-1]:K.append(lo);dr=1;hi=i;lo=i
        elif dr==0 and abs(z[i]-z[0])>hy:dr=1 if z[i]>z[0] else -1
    K.append(len(z)-1);K=sorted(set(K));S_=[]
    for a,b in zip(K[:-1],K[1:]):mono(u[a:b+1],z[a:b+1],order,S_,tag)
    O_=[]
    for s in S_:
        if O_ and not s[4] and not O_[-1][4] and abs(s[2]-s[3])+abs(O_[-1][2]-O_[-1][3])<1e-6:O_[-1][1]=s[1]
        else:O_.append(list(s))
    return O_
def zc(u,segs):k=np.array([[segs[0][0],segs[0][2]]]+[[s[1],s[3]] for s in segs]);return np.interp(u,k[:,0],k[:,1])
def flat_(u,segs):
    m=np.zeros(len(u),bool)
    for a,b,p,q,n in segs:
        if not n:m|=(u>=a+.3)&(u<=b-.3)
    return m
def maj(u,z,s=.345):
    z=np.array(z,float);d=np.diff(u)*s
    for i in range(1,len(z)):z[i]=max(z[i],z[i-1]-d[i-1])
    for i in range(len(z)-2,-1,-1):z[i]=max(z[i],z[i+1]-d[i])
    return z
def walkmesh(u,I,O,segs,ca,cb,skirt=.9,both=False,dk='6b5238'):
    us=[];zs=[];cs=[];ca,cb,dk=[np.array(mesh.rgb(c),float) for c in(ca,cb,dk)]
    for a,b,p,q,n in segs:
        if not n:
            k=max(int((b-a)/1.3),1);x=np.linspace(0,1,k+1)
            for i in range(k+1):us.append(a+(b-a)*x[i]);zs.append(p+(q-p)*x[i]);cs.append(ca)
        else:
            t=(b-a)/n;h=(q-p)/n
            for j in range(n):us+=[a+t*j,a+t*(j+1)];zs+=[p+h*(j+1)]*2;cs+=[cb if j%2 else ca,dk]
    us=np.array(us);zs=np.array(zs);J=lambda X:np.column_stack([np.interp(us,u,X[:,0]),np.interp(us,u,X[:,1]),zs]);A=J(I);B=J(O);c=np.array(cs)[:-1,None].repeat(2,1);sheet_(np.stack([A,B],1),c,'Props')
    for X in((A,B) if both else (B,)):sheet_(np.stack([X,X-[0,0,skirt]],1),'7a5f40','Props')
def rec(nm,w,u,P,segs,kind):PATHS.append(dict(nm=nm,w=float(w),u=np.asarray(u,float),P=np.asarray(P,float),segs=segs,kind=kind))
UPS=(8,9,7,10,6,11,5,12,4,3,2,1);LOWS=(3,4,5,6,7,8,9,10,11,12,2,1)
def strip(P,w,nm,kind,order=LOWS,rail=2,lampd=14,fix=True,skirt=.9,drop=True,lift=False):
    # 沿一条线铺路。P 是中线(表面高度);返回踩得到的中线
    P=np.asarray(P,float);u0=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))];u=np.linspace(0,u0[-1],max(int(u0[-1]/.6),4)+1);Q=np.column_stack([np.interp(u,u0,P[:,k]) for k in range(3)])
    if lift:
        d=gaussian_filter1d(np.gradient(Q[:,:2],axis=0),2,axis=0,mode='nearest');d/=np.maximum(np.hypot(*d.T),1e-6)[:,None];o_=np.column_stack([-d[:,1],d[:,0],0*u])*(float(np.mean(w))/2);Q[:,2]=gaussian_filter1d(maximum_filter1d(np.max([barktop(Q+o_*k) for k in(-1,0,1)],0),5),1.5,mode='nearest')+.1
    if fix:Q[:,2]=maj(u,Q[:,2])
    segs=prof(u,Q[:,2],order,nm);z=zc(u,segs);d=gaussian_filter1d(np.gradient(Q[:,:2],axis=0),2,axis=0,mode='nearest');d/=np.maximum(np.hypot(*d.T),1e-6)[:,None];nn=np.column_stack([-d[:,1],d[:,0]]);W=np.broadcast_to(np.asarray(w,float) if np.ndim(w)==0 else np.interp(u,np.linspace(0,u[-1],len(w)),w),(len(u),));walkmesh(u,Q[:,:2]-nn*W[:,None]/2,Q[:,:2]+nn*W[:,None]/2,segs,'cdb283','a98c5e',skirt,True);Q[:,2]=z;N3=np.column_stack([nn,0*u]);m=np.arange(0,len(u),2)
    if rail:
        for sg in(-1,1)[:rail]:
            if len(m)>2:tube((Q+N3*sg*(W/2+.08)[:,None]+[0,0,1.1])[m],.1,4,0,'6f8f4a')
            for k in range(1,len(u)-1,5):tube(Q[k]+N3[k]*sg*(W[k]/2+.05)+np.array([[0,0,-.1],[0,0,1.1]]),.06,4,0,'7a5c3b')
    if lampd:
        for j,k in enumerate(range(5,len(u)-3,int(lampd/.6))):lamp(Q[k]+N3[k]*(W[k]/2+.1)*(1 if j%2 else -1)+[0,0,1.8],.42)
    rec(nm,W.min(),u,Q,segs,kind);return Q,N3,W,u
WOODP=None
def woodpts():
    global WOODP
    L_=[]
    for nm,p,r_,lv in TUBE:
        if nm=='s':continue
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];x=np.linspace(0,s[-1],max(int(s[-1]/5),2));
        c=np.column_stack([np.interp(x,s,p[:,k]) for k in range(3)]);R_=np.interp(x,s,r_);f=np.ones(len(x))
        if nm[0] not in 'sb' and nm not in('oL','of') and nm[-1]!='x' and len(x)>2:
            d=np.gradient(c,axis=0);d/=np.maximum(np.linalg.norm(d,axis=1)[:,None],1e-6);gz=c[:,2]-ground(c[:,:2]);f=1+(np.clip((gz+4)/np.maximum(R_,.5),1,3.2)-1)*ease((95-(c[:,2]-F))/60)*ease((np.hypot(*c[:,:2].T)-108)/40)*ease(np.hypot(d[:,0],d[:,1])/.6)
        L_.append(np.column_stack([c,R_,f]))
    WOODP=np.vstack(L_)
def inwood(P,k=.93):
    # 点到木头的距离,里面是负的
    P=np.atleast_2d(P);c=P.mean(0);R=np.linalg.norm(P-c,axis=1).max();W=WOODP[np.linalg.norm(WOODP[:,:3]-c,axis=1)-WOODP[:,3]*WOODP[:,4]<R+12]
    if not len(W):return np.full(len(P),12.)
    out=np.empty(len(P))
    for i in range(0,len(P),400):v=P[i:i+400,None]-W[None,:,:3];v[:,:,2]=np.where(v[:,:,2]<0,v[:,:,2]/W[None,:,4],v[:,:,2]);out[i:i+400]=(np.linalg.norm(v,axis=2)-k*W[None,:,3]).min(1)
    return out
QC=[];QI=[];QN=[]
for gi,(G_,c_) in enumerate(GRID):
    a_=np.roll(G_,-1,1);q=(G_[:-1]+G_[1:]+a_[:-1]+a_[1:])/4;QC.append(q.reshape(-1,3));m_,n_=q.shape[:2];QI.append(np.column_stack([np.full(m_*n_,gi),np.repeat(np.arange(m_),n_),np.tile(np.arange(n_),m_)]));v_=np.cross(a_[:-1]-G_[:-1],G_[1:]-G_[:-1])+np.cross(a_[1:]-G_[1:],a_[1:]-a_[:-1]);v_/=np.maximum(np.linalg.norm(v_,axis=2)[:,:,None],1e-9);o_=q-q.mean(1)[:,None];v_*=np.sign((v_*o_).sum(2))[:,:,None];QN.append(v_.reshape(-1,3))
QC=np.concatenate(QC);QI=np.concatenate(QI);QN=np.concatenate(QN);KQ=cKDTree(QC)
def inbark(P,far=9.):
    P=np.atleast_2d(P);d,i=KQ.query(P);v=((P-QC[i])*QN[i]).sum(1);return np.where(d>far,np.where(v<0,-1,1)*d if 0 else d,v)
def barktop(P,up=.9,cap=9.):
    # 往上抬,直到露在树皮外面
    P=np.array(P,float);z0=P[:,2].copy();on=np.ones(len(P),bool)
    for _ in range(int(cap/.3)):
        k=np.flatnonzero(on);on[k]=inbark(P[k]+[0,0,up])<up-.25
        if not on.any():break
        P[on,2]+=.3
    P[on,2]=z0[on];return P[:,2]
def pushout(P,w,it=5):
    # 往旁边推,直到露在树皮外面;两头不动
    P=np.array(P,float);n=len(P);e=np.minimum(1,np.minimum(np.arange(n),n-1-np.arange(n))/5.)
    for _ in range(it):
        q=np.vstack([P+[0,0,1.1],P+[0,0,2.]]);d,i=KQ.query(q);v=((q-QC[i])*QN[i]).sum(1);v=np.where(d>9,d,v).reshape(2,-1);j=v.argmin(0);N_=QN[i].reshape(2,-1,3)[j,np.arange(n)];h=N_[:,:2];l=np.hypot(*h.T);m=np.clip(w/2+.4-v.min(0),0,3.)
        if (m*e).max()<.06:break
        s_=(h/np.maximum(l,.35)[:,None])*(m*e)[:,None];P[:,:2]+=np.column_stack([gaussian_filter1d(s_[:,k],1.5,mode='nearest') for k in(0,1)])*1.2
    return P
ROOMS=[];LAST={};WHY={};MIND=[None]
def no(k):WHY[k]=WHY.get(k,0)+1;return False
def solid(o,tn,out,B,fw,far=10.):
    # 墙后面有多深是整块木头,又没有别的屋
    h=B[:,1].max();U=[];V=[]
    for v in(.6,min(2.2,h*.5),h*.62):
        i=np.flatnonzero(np.diff(np.sign(B[:,1]-v)));x=[float(np.interp(0,sorted((B[j,1]-v,B[j+1,1]-v)),(B[j,0],B[j+1,0]) if B[j,1]<B[j+1,1] else (B[j+1,0],B[j,0]))) for j in i]
        if len(x)>1:
            for t in(.12,.5,.88):U.append(min(x)+(max(x)-min(x))*t);V.append(v)
    U=np.array(U);V=np.array(V);D=np.arange(1.,far+.01,.5);P=(o+tn*U[:,None]+np.array([0,0,1.])*V[:,None])[:,None]+out*(fw-D)[None,:,None];bad=(inwood(P.reshape(-1,3))>-.4).reshape(len(U),-1)
    for o2,t2,u2,w2,h2,f2,d2 in ROOMS:
        if np.linalg.norm(o2-o)>45:continue
        q=P-o2;x=q@t2;y=q@u2;bad|=(np.abs(x)<w2/2+.6)&(y<f2+.6)&(y>f2-d2-.6)&(q[:,:,2]>-1.)&(q[:,:,2]<h2+1)
    b=bad.any(0);return float(D[np.argmax(b)]-.5) if b.any() else far
def wat(B,v):
    i=np.flatnonzero(np.diff(np.sign(B[:,1]-v-1e-4)));x=[float(np.interp(0,sorted((B[j,1]-v,B[j+1,1]-v)),(B[j,0],B[j+1,0]) if B[j,1]<B[j+1,1] else (B[j+1,0],B[j,0]))) for j in i];return max(x)-min(x) if len(x)>1 else 0.
def fitB(B,h,cat,fl,slim):
    two=fl>1 and h>=6.2;nd=lambda t:9.1 if cat=='公共' else 6.1 if cat=='店' or t else 5.1
    for t in((1,0) if two else (0,)):
        n=4.1 if slim and cat=='住家' else nd(t);mw=min(wat(B,v) for v in(.02,.7,1.4,2.1));k=max(1.,n/max(mw,.1));B2=B*[k,1.]
        if k<1.45 and (not t or wat(B2,5.)>=3.05):return B2,1+t
    return None,1
def linkto(a,b,w,nm,kind,draw=True,sm=.36):
    # 两点之间一小段路
    ln=np.hypot(*(b-a)[:2]);n=max(int(ln/.6),3)+1;x=np.linspace(0,1,n)[:,None]
    if abs(b[2]-a[2])>sm*ln:return False
    if draw:strip(a+(b-a)*x,w,nm,kind,rail=0,lampd=0,fix=False)
    return True

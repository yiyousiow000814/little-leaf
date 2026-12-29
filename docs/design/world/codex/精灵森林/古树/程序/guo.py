# ==== 地图上的小路和新的树根:浅的地方让树根钻进土里,深的地方在树根底下留一条能走的空(活的树根拱过去,木头是完整的)
PASS=[]
def _road():
    from scipy.ndimage import label
    out=[]
    for a,wd_ in ROAD:
        a=np.asarray(a)[:,:2]
        if np.hypot(*a.T).min()>950:continue
        L=np.r_[0,np.cumsum(np.hypot(*np.diff(a,axis=0).T))];u=np.arange(0,L[-1]+.01,1.);q=np.column_stack([np.interp(u,L,a[:,k]) for k in(0,1)]);out.append((q,float(wd_)))
    return out
def _cross(q,z):
    tp=np.zeros(len(q));who=np.full(len(q),-1)
    for t,(n,P,r,l) in enumerate(TUBE):
        m=P[:,2]-F<150
        if not m.any():continue
        Pt=P[m];rt=np.asarray(r)[m];d,k=cKDTree(Pt[:,:2]).query(q);h=np.sqrt(np.maximum(rt[k]**2*1.1-d**2,0));top=Pt[k,2]+h-z;bot=Pt[k,2]-h-z;hit=(d<rt[k]*1.05)&(top>-.25)&(bot<5.);w_=hit&(top>tp);tp[w_]=top[w_];who[w_]=t;tp[hit]=np.maximum(tp[hit],.01)
    return tp,who
RQ=_road();_nl=0
for it in range(4):
    ch=0
    for q,wd_ in RQ:
        z=ground(q);tp,who=_cross(q,z);k=np.flatnonzero(tp>0)
        if not len(k):continue
        for g_ in np.split(k,np.flatnonzero(np.diff(k)>6)+1):
            if tp[g_].max()>8:continue
            for t in set(who[g_][who[g_]>=0]):
                n,P,r,l=TUBE[t];c=q[g_].mean(0);d=np.hypot(*(P[:,:2]-c).T);r=np.asarray(r);P=P.copy();P[:,2]-=(tp[g_].max()+.9)*np.exp(-(np.maximum(d-len(g_)*.5,0)/(24+3*tp[g_].max()))**2)*(P[:,2]-F<150);TUBE[t]=(n,P,r,l);ch+=1
    _nl+=ch
    if not ch:break
for q,wd_ in RQ:
    z=ground(q);tp,who=_cross(q,z);k=np.flatnonzero(tp>0)
    if not len(k):continue
    for g_ in np.split(k,np.flatnonzero(np.diff(k)>9)+1):
        if tp[g_].max()<=1.2:continue
        a,b=max(g_[0]-3,0),min(g_[-1]+3,len(q)-1)
        if b-a<3:continue
        p=q[a:b+1];p=np.column_stack([gaussian_filter1d(p[:,0],2.,mode='nearest'),gaussian_filter1d(p[:,1],2.,mode='nearest')]);PASS.append(np.column_stack([p,ground(p)]));print('根下的路',(p[0]+C).round(),(p[-1]+C).round(),'长',b-a,'根高',round(float(tp[g_].max()),1))
print('压低的树根次数',_nl,'根下的路',len(PASS))
for n_,p_ in SPOT:
    p_=np.asarray(p_,float)[None,:2];t_,_=_cross(p_,ground(p_))
    if t_[0]>.3:print('设施被树根压到',n_,(p_[0]+C).round(),round(float(t_[0]),1))

# ==== 树冠里的路:挖出能走的空,路边补小叶子,有些地方留一层叶子或藤要拨开
GATES=[]
def leafy():
    r2=np.random.default_rng(77);O_=O3;pts=[];wid=[];runs=[]
    for Y in PATHS:
        if Y['kind'] in('台','树根','门阶'):continue
        P=np.asarray(Y['P'],float);k=np.linspace(0,len(P)-1,max(int(Y['u'][-1]/1.5),2)).astype(int)
        if P[:,2].max()-F<520:continue
        q=P[k];m=np.array([incr(p+[0,0,1.5],.12) for p in q]);pts.append(q[m]);wid+= [Y['w']]*int(m.sum());runs.append((Y,k,m))
    pts=np.vstack(pts);wid=np.array(wid);Tp=cKDTree(pts*[1,1,.5]);HB=[(np.array(h['地板中心'])-O_,max(h['宽'],h.get('最大深',0),6)*.62,h['高']) for h in HOME if h.get('树冠里')]
    n0=n1=dr=0
    for i,(v,n,f,c) in enumerate(E.canopy):
        w=v-O_;core=len(v)==_NU
        if core:
            if not len(f):continue
            d=Tp.query(w*[1,1,.5])[0].min();hb=min([np.linalg.norm(w-o-[0,0,3],axis=1).min()-r for o,r,_ in HB] or [99])
            ins=any(True for p in pts[::6] if np.linalg.norm(p-w.mean(0))<np.ptp(w,axis=0).min()*.5) if d<60 else False
            if d<14 or hb<12 or ins:E.canopy[i]=(v[:0],n[:0],f[:0],c[:0]);dr+=1
            continue
        if not len(f):continue
        m=w[f].mean(1);j=Tp.query(m*[1,1,.5])[1];e=m-pts[j];lat=np.hypot(e[:,0],e[:,1]);bad=(lat<wid[j]/2+3.6)&(e[:,2]>-1.5)&(e[:,2]<6.5)
        for o,r,h in HB:e=m-o;bad|=(np.hypot(e[:,0],e[:,1])<r+3.6)&(e[:,2]>-3)&(e[:,2]<h+4.5)
        n1+=len(f);n0+=int(bad.sum())
        if bad.any():
            E.canopy[i]=(v,n,f[~bad],c)
    def leaves(q,sz,al=None):
        m=len(q);al=r2.normal(0,.5,(m,3))+[0,0,-.7] if al is None else al;al/=np.linalg.norm(al,axis=1)[:,None];sd=np.cross(al,r2.normal(size=(m,3)));sd/=np.linalg.norm(sd,axis=1)[:,None];sz=np.asarray(sz).reshape(-1,1);nn=np.cross(al,sd);nn*=np.sign(nn[:,2:]+1e-6)
        v=np.stack([q-al*sz*.8,q+sd*sz*.36,q+al*sz,q-sd*sz*.36],1);I=np.arange(m)[:,None]*4;col=np.array([[138,186,92],[152,192,90],[112,170,88],[164,196,90]],float)[r2.integers(0,4,m)]/255*r2.uniform(.85,1.1,(m,1))
        E.canopy.append((v.reshape(-1,3)+O_,np.repeat(nn,4,0),np.concatenate([I+[0,1,2],I+[0,2,3]]),np.repeat(np.column_stack([col,r2.uniform(.42,.8,m)]),4,0)))
    allq=np.vstack([np.asarray(Y['P'],float)[::2] for Y,_,_ in runs]);Ta=cKDTree(allq*[1,1,.6]);S_=[]
    for Y,k,m in runs:
        q=np.asarray(Y['P'],float)[k]
        if len(q)<4 or not m.any():continue
        d=np.gradient(q,axis=0);d/=np.maximum(np.hypot(*d[:,:2].T),1e-6)[:,None]
        for a in np.flatnonzero(m):
            for sg in(-1,1):
                if r2.random()<.45:continue # 有些地方敞开,看得到外面
                c=q[a]+np.r_[-d[a,1],d[a,0],0]*sg*(Y['w']/2+r2.uniform(1.6,4.5))+[0,0,r2.uniform(-1.2,4.)];z=r2.normal(0,[.8,.8,.7],(int(r2.integers(8,20)),3))+c;S_.append(z)
    if S_:
        q=np.vstack(S_);dd=Ta.query(q*[1,1,.6])[0];q=q[dd>1.75]
        for o,r,h in HB:q=q[~((np.hypot(*(q-o)[:,:2].T)<r+1.4)&(q[:,2]>o[2]-2)&(q[:,2]<o[2]+h+1.5))]
        leaves(q,r2.uniform(.35,.8,len(q)));print('路边小叶',len(q))
    doors=np.array([np.array(h['门前的点'])-O_ for h in HOME])
    def flat(Y,u):
        for a_,b_,z0,z1,n_ in Y['segs']:
            if a_<=u<=b_:return not n_ and abs(z1-z0)<.12 and u-a_>.35 and b_-u>.35
        return False
    def addg(Y,j,kind,q,H=2.6):
        P=np.asarray(Y['P'],float);p=P[j]
        if any(np.linalg.norm(np.array(v[:3])-O_-p)<20 for v in GATES) or np.linalg.norm(doors-p,axis=1).min()<6:return False
        a,b=P[max(j-2,0)],P[min(j+2,len(P)-1)];t=(b-a)[:2];t=t/np.hypot(*t);s_=np.r_[-t[1],t[0],0];w=float(Y['w'])
        if kind=='叶':
            m=330;x=r2.uniform(-.5,.5,m)*(w+1.6);z=r2.uniform(0,1,m)**.8*H+.25;leaves(p+np.outer(x,s_)+np.outer(r2.normal(0,.22,m),np.r_[t,0])+np.outer(z,[0,0,1]),r2.uniform(.28,.55,m),np.column_stack([r2.normal(0,.3,(m,2)),-np.ones(m)]))
            for x in(-.5,.5):c=p+s_*x*(w+1.8);tube(np.array([c+[0,0,-.4],c+[0,0,1.6],c*.5+(p+[0,0,H*2.])*.5+[0,0,.5]]),[.11,.09,.04],5,0,'6b5136')
        else:
            top=q
            for x in np.linspace(-.5,.5,15)+r2.normal(0,.02,15):
                b=p+s_*x*(w+1.4)+np.r_[t,0]*r2.normal(0,.2);lo=p[2]+r2.uniform(.25,1.3);u=np.linspace(0,1,9);tube(np.column_stack([b[0]+.12*np.sin(u*7+x*9),b[1]+.12*np.cos(u*6+x*5),top+(lo-top)*u]),.055*(1-u*.5),4,0,'6f7a4e');n_=int((min(top,p[2]+5)-lo)*7);zz=r2.uniform(lo,min(top,p[2]+5),max(n_,2));leaves(np.column_stack([np.full(len(zz),b[0]),np.full(len(zz),b[1]),zz])+r2.normal(0,.08,(len(zz),3)),r2.uniform(.12,.24,len(zz)))
        GATES.append([*(p+O_).round(2).tolist(),round(float(np.arctan2(t[1],t[0])),3),round(w,2),H,kind]);return True
    # 叶门:走进叶团的地方先放,里面隔一段不一样的距离再放
    for Y,k,m in sorted(runs,key=lambda t:-t[2].sum()):
        u=np.asarray(Y['u'],float);nxt=-1.
        for a in range(1,len(k)-1):
            if not m[a]:nxt=-1.;continue
            if nxt<0:nxt=u[k[a]]+(3 if r2.random()<.55 else 70)
            if u[k[a]]>=nxt and flat(Y,u[k[a]]) and addg(Y,k[a],'叶',None):nxt=u[k[a]]+r2.uniform(95,240)
    # 藤门:头顶有大枝、藤能垂下来的地方
    for Y,k,m in runs:
        u=np.asarray(Y['u'],float);nxt=r2.uniform(15,60)
        for a in range(2,len(k)-2):
            if u[k[a]]<nxt or not flat(Y,u[k[a]]):continue
            p=np.asarray(Y['P'],float)[k[a]];e=np.hypot(*(WOODP[:,:2]-p[:2]).T);b=WOODP[:,2]-np.sqrt(np.maximum(WOODP[:,3]**2-e**2,0));z=b[(e<WOODP[:,3]*.92)&(b>p[2]+3.2)]
            if len(z) and z.min()<p[2]+24 and sum(v[6]=='藤' for v in GATES)<16 and addg(Y,k[a],'藤',float(z.min())+.8):nxt=u[k[a]]+r2.uniform(90,170)
    print('拿掉叶子',n0,'/',n1,'叶团芯',dr,'叶门',Counter(v[6] for v in GATES),'树冠里的路',round(sum(1.5*t[2].sum() for t in runs)),'屋',len(HB))
if PATHS:leafy()

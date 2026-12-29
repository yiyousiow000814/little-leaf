# ==== 树根底下能走的空:洞口往里凹,里面有光
_PS=np.array([(3.0,-.9),(3.05,1.6),(2.5,3.4),(1.2,4.6),(-.5,4.9),(-2.1,3.9),(-2.95,2.),(-3.0,-.9)])
def _pd(p):d=np.gradient(p[:,:2],axis=0);d=np.column_stack([gaussian_filter1d(d[:,0],2,mode='nearest'),gaussian_filter1d(d[:,1],2,mode='nearest')]);return d/np.maximum(np.hypot(*d.T),1e-6)[:,None]
PASSI=[]
for pi_,p in enumerate(PASS):
    d=_pd(p);inn=inwood(np.column_stack([p[:,:2],p[:,2]+2.2]),.97)<.6
    for k in range(0,len(p),5):
        out_=np.r_[d[k],0.];tn_=np.array([-d[k][1],d[k][0],0.]);CARVE.append((np.r_[p[k,:2],p[k,2]],tn_,out_,_PS*(1+.03*np.sin(k+np.arange(8)*2.))[:,None],-3.4,3.4))
    u=np.linspace(0,1,15);L_=np.r_[0,np.cumsum(np.hypot(*np.diff(_PS,axis=0).T))]/np.hypot(*np.diff(_PS,axis=0).T).sum();S_=np.column_stack([np.interp(u,L_,_PS[:,j]) for j in(0,1)])
    G_=[]
    for k in range(len(p)):
        s_=S_*(1.02+.035*np.sin(k*.55+np.arange(15)*1.1)+.03*np.sin(k*.21+pi_))[:,None];tn_=np.array([-d[k][1],d[k][0],0.]);G_.append(p[k]+tn_*s_[:,:1]+np.array([0,0,1.])*s_[:,1:])
    G_=np.array(G_);iw=inwood(((G_[:-1,:-1]+G_[1:,1:])/2).reshape(-1,3),.96).reshape(len(p)-1,14)<-.15;cs2=[mesh.rgb(c) for c in('6b5136','75593b','5d472f','66703a')]
    for k in range(len(p)-1):
        for j in range(14):
            if not iw[k,j]:continue
            w9=.5+.28*np.sin(j*1.9+.05*k)+.2*np.sin(j*.8+k*.13);v=[(G_[a_]+O3) for a_ in((k,j),(k,j+1),(k+1,j+1),(k+1,j))];cc=tuple(np.array(mesh.rgb('5a4530'))*(1-w9)+np.array(mesh.rgb('8a6c48'))*w9)
            for t in((0,1,2),(0,2,3),(0,2,1),(0,3,2)):mesh.groups['Props'].append((v[t[0]],v[t[1]],v[t[2]],cc))
    for n_,k in enumerate(range(4,len(p)-3,11)):
        if inn[k]:sg=1 if n_%2 else -1;lamp(np.r_[p[k,:2]+np.array([-d[k][1],d[k][0]])*2.55*sg,p[k,2]+2.5],.5)
    PASSI.append(dict(中线=(p+[C[0],C[1],0]).round(2).tolist(),宽=5.4,高=4.6))

# 中间的绿篱：一节 2 米，叶子一片一片，顺着路摆（+X 沿线）。篱0 全绿，篱1 开粉红花
def hedge(nm,seed,fl):
    g=np.random.default_rng(seed);V=[];F=[];Cc=[];N_=[];pr=np.array([(1.04,.15),(1.12,.42),(1.08,.68),(.92,.85),(.56,.92),(0,.94)]);pr=np.r_[pr,(pr*[-1,1])[::-1][1:]];q=np.r_[0,np.cumsum(np.hypot(*np.diff(pr,axis=0).T))]
    for _ in range(1050):
        t=g.uniform(0,q[-1]);z,y=np.interp(t,q,pr[:,0]),np.interp(t,q,pr[:,1]);i=min(np.searchsorted(q,t),len(pr)-1);i=max(i,1);d=pr[i]-pr[i-1];n=np.array([0,-d[0],d[1]])/np.hypot(*d);n=n if n[1]*1.+n[2]*np.sign(z)>0 else -n
        x=g.uniform(-1.04,1.04);b_=.03*math.sin(x*3.1+seed)+.03*math.sin(z*5+x*7);p_=np.array([x,y,z])+n*(g.uniform(-.03,.07)+b_);j=n+up*.35+g.normal(0,.5,3);j/=np.linalg.norm(j);a=np.cross(j,[.3,1,.2]);a/=np.linalg.norm(a);b=np.cross(j,a);r=g.uniform(0,6.28);a,b=a*math.cos(r)+b*math.sin(r),-a*math.sin(r)+b*math.cos(r);s=g.uniform(.080,.125);o=len(V);V+=[p_+(a*u+b*w)*s for u,w in((0,-.6),(.36,-.12),(.27,.36),(0,.75),(-.27,.36),(-.36,-.12))];F+=[(o,o+k,o+k+1) for k in range(1,5)]
        k=fl is not None and g.uniform()<.20*(.3+y);c=hexs(fl[int(g.integers(len(fl)))]) if k else hexs(['#4f7c3c','#5f8f49','#72a354','#8ab965'][min(3,max(0,int(g.normal(.3+y*2.6,.6))))]);Cc+=[np.clip(c*g.uniform(.94,1.07),0,1)]*6;N_+=[n*.7+up*.5]*6
    add(nm,'叶',V,F,None,np.array(Cc),N=np.array(N_)/np.linalg.norm(N_,axis=1)[:,None])
hedge('篱0',21,None);hedge('篱1',22,['#e8739a','#f09ab5','#e35f8b'])

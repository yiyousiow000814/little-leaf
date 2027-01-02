def tree(ob,seed,h,rad,cols,core,q):
    g=np.random.default_rng(seed);bark=hexs('#6f5847');tr=[np.array([0,-.5,0]),np.array([.05,1.3,.02]),np.array([.2,2.6,-.05]),np.array([.1,3.7,.1])];tube(ob,'木',tr,[.38,.27,.22,.17],bark,10 if q>.5 else 6,False);cl=[]
    for k in range(10):
        a=k*2.4+g.uniform(-.3,.3);r=rad*(.25+.75*((k+.5)/10)**.5)*g.uniform(.85,1.);y=h*.50+(1-(r/rad)**2)*h*.34+g.uniform(-.3,.4);e=np.array([math.cos(a)*r*.82,y,math.sin(a)*r*.82]);s=tr[2+k%2];m=(s+e)/2+up*-.25;cl.append((e,g.uniform(1.45,2.0)))
        if q>.2:tube(ob,'木',[s,(s+m)/2+up*.1,m,(m+e)/2,e],[.12,.10,.08,.05,.03],bark,6,False)
    cl.append((np.array([0,h*.88,0]),1.9));V=[];F=[];C=[];N_=[]
    for e,r in cl:
        for _ in range(int(150*r*r*q)):
            v=g.normal(size=3);v/=np.linalg.norm(v);p=e+v*np.array([r*1.1,r*.66,r*1.1])*(g.uniform(.6,1.)**.5)*(1+.14*math.sin(v[0]*7+e[0])*math.cos(v[2]*6));n_=v*np.array([.8,1.2,.8])+(p-np.array([0,h*.55,0]))/rad*.7;n_/=np.linalg.norm(n_);j=n_+g.normal(0,.45,3);j/=np.linalg.norm(j);a=np.cross(j,[.2,1,.1]);a/=np.linalg.norm(a);b=np.cross(j,a);t=g.uniform(0,6.28);a,b=a*math.cos(t)+b*math.sin(t),-a*math.sin(t)+b*math.cos(t);s=g.uniform(.24,.38)*q**-.42;o=len(V)
            V+=[p+(a*x+b*y)*s for x,y in((0,-.55),(.42,-.1),(.3,.3),(0,.62),(-.3,.3),(-.42,-.1))];F+=[(o,o+1,o+2),(o,o+2,o+3),(o,o+3,o+4),(o,o+4,o+5)];f_=(p[1]-h*.5)/(h*.5);c=hexs(cols[min(4,max(0,int(g.normal(1.4+2.*f_,.7))))])*g.uniform(.96,1.04);C+=[c]*6;N_+=[n_]*6
        from scipy.spatial import ConvexHull
        P=g.normal(size=(20,3));P/=np.linalg.norm(P,axis=1)[:,None];hl=ConvexHull(P);Fh=hl.simplices.copy();f=np.cross(P[Fh[:,1]]-P[Fh[:,0]],P[Fh[:,2]]-P[Fh[:,0]]);s=(f*hl.equations[:,:3]).sum(1)<0;Fh[s]=Fh[s][:,::-1];add(ob,'叶',e+P*np.array([r*.88,r*.46,r*.88]),Fh,None,hexs(core),smooth=True)
    add(ob,'叶',V,F,None,np.clip(np.array(C),0,1),N=np.array(N_))
G1=['#4f7a45','#5f8d4c','#6f9d55','#82ad5f','#95bb6b'];G2=['#416b4a','#4e7b50','#5c8a57','#6d9a60','#7fa86b']
for l,q in enumerate((1.,.16,.045)):
    tree(f'树0_{l}',1,8.6,4.4,G1,'#47693f',q);tree(f'树1_{l}',2,9.6,4.2,G2,'#3c5f42',q);tree(f'树2_{l}',3,7.8,4.5,G1,'#4b6d40',q)

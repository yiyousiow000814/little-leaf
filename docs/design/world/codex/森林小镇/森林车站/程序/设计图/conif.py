# 高针叶树和蕨：做几个样子，摆很多份。法线照一层一层的枝条给，上面亮、底下暗
import bpy,math,random,numpy as np,tk,anime
PR={}
def _me(name,parts):
    VV=[];NN=[];FM=[];mats=[]
    for kind,V,N in parts:VV.append(V.reshape(-1,3));NN.append(N.reshape(-1,3));FM.append(np.full(len(V),len(mats)));mats.append(kind)
    V=np.concatenate(VV)*[1,-1,1];N=np.concatenate(NN)*[1,-1,1];N/=np.maximum(np.linalg.norm(N,axis=1),1e-6)[:,None];F=np.arange(len(V)).reshape(-1,4)[:,::-1];me=bpy.data.meshes.new(name);me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype('f').ravel());me.loops.add(len(V));me.loops.foreach_set('vertex_index',F.ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,len(V),4));me.polygons.foreach_set('material_index',np.concatenate(FM).astype('i'));me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    for k in mats:me.materials.append(tk.mkmat(k))
    me.update();me.normals_split_custom_set_from_vertices(N.tolist());return me
def _tube(P,r,n):
    P=np.asarray(P,float);A=np.linspace(0,2*math.pi,n+1);V=[];N=[]
    for i in range(len(P)-1):
        d=P[i+1]-P[i];d/=np.linalg.norm(d);t=np.array([1.,0,0]) if abs(d[2])>.8 else np.array([0,0,1.]);u=np.cross(d,t);u/=np.linalg.norm(u);v=np.cross(d,u);c=lambda a:u*math.cos(a)+v*math.sin(a)
        for a,b in zip(A,A[1:]):V.append([P[i]+c(a)*r[i],P[i]+c(b)*r[i],P[i+1]+c(b)*r[i+1],P[i+1]+c(a)*r[i+1]]);N.append([c(a),c(b),c(b),c(a)])
    return np.array(V),np.array(N)
def conifer(seed,lod,H=17.,bare=.30,Rm=2.5):
    k=('c',seed,lod)
    if k in PR:return PR[k]
    R=np.random.RandomState(seed);T=[];TN=[];D=[];DN=[];L=[];LN=[];bx,by=R.uniform(-.25,.25,2);tr=lambda t:np.array([bx*math.sin(t*2.4),by*math.sin(t*2.1),H*t])
    n=10;v,m=_tube([tr(t)-np.array([0,0,.5*(t==0)]) for t in np.linspace(0,.985,n)],list(np.interp(np.linspace(0,1,n),[0,.06,.4,1],[.36,.27,.19,.02])),(12,7,5)[lod]);T.append(v);TN.append(m)
    for _ in range((7,4,0)[lod]):          # 下面几根枯枝
        t=R.uniform(bare*.45,bare);a=R.uniform(0,6.28);l=R.uniform(.4,1.1);p=tr(t);v,m=_tube([p,p+np.array([math.cos(a)*l,math.sin(a)*l,-.12*l])],[.035,.01],5);T.append(v);TN.append(m)
    z=bare*H;NC=(1.,.36,.10)[lod];SZ=(1.,1.62,3.0)[lod];i=0
    while z<H*.975:
        t=z/H;q=(1-t)/(1-bare);rad=Rm*(q**.82)*R.uniform(.80,1.12)*min(1,.55+(t-bare)*5)+.12;nb=int(R.uniform(6,8.6)) if q>.12 else 5;a0=R.uniform(0,6.28);c0=tr(t)
        for j in range(nb):
            a=a0+j*2*math.pi/nb+R.uniform(-.22,.22);l=rad*R.uniform(.74,1.12);u=np.array([math.cos(a),math.sin(a),0]);w=np.array([-u[1],u[0],0]);rise=R.uniform(.05,.22)*(1-q)+.02;dr=R.uniform(.34,.52)*q+.12
            P=lambda s:c0+u*l*s+np.array([0,0,1.])*l*(rise*s*1.5-dr*s*s*1.15)
            if lod<2:v,m=_tube([P(0),P(.5),P(.95)],[.045*q+.012,.03*q+.008,.008],4);T.append(v);TN.append(m)
            # 一枝是一片垂下来的扇面，叶簇铺在上面
            M=max(3,int(l*105*NC));s=R.uniform(.12,1.,M)**.75;ww=(.36*np.sin(np.pi*np.clip(s*.86+.12,0,1))+.05)*l*.95;e=R.uniform(-1,1,M);p=np.stack([P(x) for x in s])+w*(e*ww)[:,None]-np.array([0,0,1.])*(np.abs(e)**1.5*ww*.55+R.uniform(0,.13,M)*q)[:,None]
            di=u*.8+w*(e*.75)[:,None]-np.array([0,0,1.])*(.35+.35*np.abs(e)+.25*s)[:,None]+R.normal(0,.13,(M,3));di/=np.linalg.norm(di,axis=1)[:,None];sd=np.cross(di,np.array([0,0,1.])+R.normal(0,.35,(M,3)));sd/=np.linalg.norm(sd,axis=1)[:,None]
            ln=(R.uniform(.20,.34,M)*SZ)[:,None];wd=(R.uniform(.045,.075,M)*SZ*1.15)[:,None];V=np.stack([p-di*ln*.35,p+sd*wd,p+di*ln*.75,p-sd*wd],1)
            no=np.array([0,0,1.])*.60+u*(.30+.75*s)[:,None]+w*(e*.45)[:,None];no=no-np.array([0,0,1.])*((s<.42)*.55)[:,None];L.append(V);LN.append(np.repeat(no[:,None],4,1))
            m=max(2,M//4);ix=R.choice(M,m,replace=False);D.append(V[ix]*1.-np.array([0,0,.11])*min(SZ,1.6));DN.append(np.repeat((no[ix]*.6-np.array([0,0,.75]))[:,None],4,1))
        z+=(.46*(.55+.62*q))*(1,1.12,1.5)[lod]*R.uniform(.85,1.15);i+=1
    L=np.concatenate(L);LN=np.concatenate(LN);c=np.random.RandomState(1).rand(len(L));kd='lfn%d'%(seed%3)
    PR[k]=_me('conif%d_%d'%(seed,lod),[('tkc',np.concatenate(T),np.concatenate(TN)),(kd+'d',np.concatenate(D),np.concatenate(DN)),(kd,L[c<.72],LN[c<.72]),(kd+'h',L[c>=.72],LN[c>=.72])]);return PR[k]
def put(me,x,y,z,s,a,sz=1.):
    o=bpy.data.objects.new('t',me);o.location=(x,-y,z);o.rotation_euler=(0,0,a);o.scale=(s,s,s*sz);bpy.context.scene.collection.objects.link(o)
def tree(E,x,y,z,s=1.,seed=None):
    r=random.Random(int(x*13+y*7) if seed is None else seed);D=E['dc'](x,y);put(conifer(r.randrange(6),0 if D<34 else 1 if D<105 else 2),x,y,z-.1,s*r.uniform(.86,1.14),r.uniform(0,6.28),r.uniform(.94,1.12))
def fern(E,x,y,z,s=1.,seed=None):
    r=random.Random(int(x*131+y*71) if seed is None else seed);i=r.randrange(4);k=('f',i)
    if k not in PR:
        R=np.random.RandomState(50+i);V=[];N=[];nb=10
        for j in range(nb):
            a=j*2*math.pi/nb+R.uniform(-.3,.3);L=.55*R.uniform(.7,1.15);u=np.array([math.cos(a),math.sin(a),0]);w=np.array([-u[1],u[0],0]);up=np.array([0,0,1.]);S=np.linspace(0,1,13);Q=[u*L*q+up*L*1.1*(q-.88*q*q) for q in S]
            for m in range(1,12):
                t=Q[m+1]-Q[m-1];t/=np.linalg.norm(t);ln=L*.30*math.sin(math.pi*(.10+.82*S[m]))
                for e in(-1,1):b=Q[m];tip=b+w*e*ln+t*ln*.4-up*ln*.2;V.append([b-t*L*.03,b+(tip-b)*.5-t*L*.028,tip,b+(tip-b)*.45+t*L*.045]);nn=np.cross(u,w)*0+up+w*e*.25+u*.3*S[m];N.append([nn]*4)
        V=np.array(V);N=np.array(N);PR[k]=_me('fern%d'%i,[('lff%d'%(i%2),V,N)])
    put(PR[k],x,y,z-.02,s*r.uniform(.8,1.25),r.uniform(0,6.28))
def mats(E):
    m=E['mat']
    for n,c,d,h in(('lfn0','#5f9a62','#3f7054','#7fb56c'),('lfn1','#6ba267','#46775a','#8fc074'),('lfn2','#578f64','#3a6852','#74aa6b')):m(n,c,var=0);m(n+'d',d,var=0);m(n+'h',h,var=0)
    m('lff0','#9ccf70',var=0);m('lff1','#b0d97c',var=0);m('tkc','#8d6d5e',var=.05)

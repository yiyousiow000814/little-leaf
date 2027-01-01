# 月台的层次和生气：石阶旁一棵大树（枝叶在镜头边上，影子真的落在月台上）、灯旁的花、落叶、行李。由 forst.py 最后执行
rng_=np.random.default_rng(7);OAKG=[col(q) for q in('#6f9a45','#7fa84c','#8fb457','#a3bf62','#658f45')]
def oak(x,y,z,H=7.5,R=(4.7,2.9,4.7),n=46,m=None,f=None):          # 树干分叉，枝头一团团叶子；x,y,z 是树根，H 是树冠中心比月台高多少
    m=m or mesh('oak');f=f or mesh('oak_leaf','leaf');C=np.array([x,H,z]);b=np.array([x,y,z]);T0=np.array([x+.15,H-R[1]-.9,z-.1]);BK=col('#7a5c45')
    m.tube([b+UP*-.3,b+UP*.5+[.05,0,0],(b+T0)/2+[.12,0,.08],T0],[.46,.34,.28,.25],BK,1.,12,False)
    for a in range(6):A=a*1.05+.3;m.tube([b+[.95*math.cos(A),-.25,.95*math.sin(A)],b+[.5*math.cos(A),.06,.5*math.sin(A)],b+[.2*math.cos(A),.55,.2*math.sin(A)]],[.07,.14,.12],BK*.96,1.,8,False)
    P=[]
    for i in range(n):          # 叶团均匀分在树冠壳上，里面留空，看得到枝
        h=1-2*(i+.5)/n;A=i*2.39996;q=np.array([math.sqrt(1-h*h)*math.cos(A),h,math.sqrt(1-h*h)*math.sin(A)]);k=rng_.uniform(.70,1.);P.append(C+q*np.array(R)*k)
    K_=[T0+np.array([math.cos(A)*R[0]*.5,R[1]*.9+.3*math.sin(3*A),math.sin(A)*R[2]*.5]) for A in np.arange(5)*1.2566+.4]
    for q in K_:m.tube([T0-UP*.3,T0*.55+q*.45+UP*.25,q],[.19,.14,.10],BK,1.,10,False)
    for i,p in enumerate(P):
        q=min(K_,key=lambda q:np.linalg.norm(q-p));m.tube([q,(p+q)/2+UP*.15,p],[.075,.05,.02],BK,1.,6,False)
        r=rng_.uniform(1.0,1.45);S_K=mesh('oak_shade','leaf')          # 只投影子的粗树冠：实心一团，边上大叶子，影子才是整片
        for j in range(7):
            e=[np.array([math.cos(j*.898+d_),0,math.sin(j*.898+d_)]) for d_ in(0,.898)];S_K.tri([p,p+e[0]*r*.86,p+e[1]*r*.86],UP,OAKG[0],np.zeros((3,2)),0.)
        for j in range(26):A=rng_.uniform(0,6.28);e=np.array([math.cos(A),rng_.uniform(-.3,.3),math.sin(A)]);u=e*.30;v=np.array([-math.sin(A),0,math.cos(A)])*.17;c0=p+e*r*rng_.uniform(.72,1.);S_K.tri([c0-u,c0+v,c0+u],UP,OAKG[0],np.zeros((3,2)),0.);S_K.tri([c0-u,c0+u,c0-v],UP,OAKG[0],np.zeros((3,2)),0.)
        t=(p[1]-C[1])/R[1];leafblob(f,p,(r,r*.72,r),int(135*r),.155,[OAKG[j] for j in((2,3,1) if t>.25 else (0,1,2) if t>-.35 else (4,0,1))],.45)
oak(-45.4,-2.5,12.9,6.2)
L_=mesh('life_leaf','leaf')
def fallen(x0,x1,z0,z1,n,y=.006,C_=[col('#a9b85a'),col('#c9a94e'),col('#8fae52')]):          # 落叶：平躺在地上，朝一个方向吹拢
    for _ in range(n):
        x,z=rng_.uniform(x0,x1),z1-(z1-z0)*rng_.random()**2.2;a=rng_.uniform(0,6.28);s=rng_.uniform(.05,.085);u=np.array([math.cos(a),.10,math.sin(a)]);v=np.array([-math.sin(a),.05,math.cos(a)]);p=np.array([x,y+.012,z]);c=C_[rng_.integers(3)]*rng_.uniform(.9,1.08)
        Q=[p-u*s,p-u*s*.2+v*s*.52,p+u*s*.5+v*s*.4,p+u*s,p+u*s*.5-v*s*.4,p-u*s*.2-v*s*.52];[L_.tri([Q[i] for i in t],UP,c,np.zeros((3,2)),0.) for t in((0,1,5),(1,2,5),(2,4,5),(2,3,4))]
fallen(-44.5,-37.,6.2,9.35,34);fallen(-43.,-38.,3.5,6.5,7)
def flowerbox(x,z,s,F):          # 木桶种花：叶子一团，花一种颜色
    tb_=mesh('life');tb_.lathe([(0,0),(.24*s,0),(.28*s,.2*s),(.29*s,.38*s),(.26*s,.38*s),(.25*s,.33*s),(0,.33*s)],(x,0,z),vary(DKW*1.25,.04),1.,18)
    for h in(.08,.28):tb_.lathe([(.268*s,h*s),(.290*s,h*s),(.293*s,h*s+.03),(.27*s,h*s+.03)],(x,0,z),col('#6b6f66'),0.,18)
    leafblob(L_,(x,.50*s,z),(.34*s,.22*s,.34*s),int(300*s),.055*s);leafblob(L_,(x,.60*s,z),(.35*s,.20*s,.35*s),int(120*s),.05*s,F)
flowerbox(-34.9,7.65,1.25,[col('#fff3e2'),col('#ffe9c4')]);flowerbox(-34.1,8.15,.95,[col('#f2a58f'),col('#f7bda6')]);flowerbox(-35.75,8.2,.9,[col('#ffd777'),col('#fbe3a0')])
f=Loc((-36.3,0,5.05),200,mesh('life'));case(f,0,0,0,.62,.44,.24,CASEC[0],6);case(f,.02,.475,0,.44,.17,.30,CASEC[2],-10,True)
f=Loc((-36.75,0,4.72),170,mesh('life'));case(f,0,0,0,.40,.32,.18,CASEC[1],-14)

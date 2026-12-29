# 树冠里面：拨开树叶和藤的一刻
_t5=things
def spray(E,p,d,L,dr,sd,lf=.34,m=None,n=None):      # 一根带叶的细枝：p 根，d 方向，L 长，dr 垂多少；叶子两边长
    R=random.Random(sd);p=np.array(p,float);d=np.array(d,float);d/=np.linalg.norm(d);K=9;P=[p+d*L*t+np.array([R.uniform(-.04,.04),0,-dr*L*t*t]) for t in np.linspace(0,1,K)]
    jing.tube(E,'bk1',P,[.024*(1-.75*t)*max(1,L/1.6) for t in np.linspace(0,1,K)],5);n=n or int(L/.13)
    for i in range(1,n+1):
        t=.12+.88*i/n;k=min(K-2,int(t*(K-1)));f=t*(K-1)-k;q=P[k]*(1-f)+P[k+1]*f;v=P[k+1]-P[k];a=math.atan2(v[1],v[0]);w=lf*(1.1-.45*t)*R.uniform(.8,1.2)
        for e in(-1,1):leaf(E,m or 'lv%d'%R.randrange(3),q,v,e,w,R)
    leaf(E,m or 'lv1',P[-1],P[-1]-P[-2],0,lf*.8,R)
def leaf(E,m,q,v,e,w,R):      # 一片尖叶，中间折一点
    v=v/np.linalg.norm(v);s=np.cross(v,[0,0,1.]);s=s/np.linalg.norm(s) if np.linalg.norm(s)>.2 else np.array([math.cos(R.uniform(0,6.3)),math.sin(R.uniform(0,6.3)),0]);u=np.cross(s,v)
    a=v*(.55 if e else 1)+s*e*.85+u*R.uniform(-.15,.35);a/=np.linalg.norm(a);b=np.cross(a,u);b/=np.linalg.norm(b);g=np.array([0,0,-1.])
    A=q;M=q+a*w*.5+g*w*.02;T=q+a*w*1.05+g*w*.22
    for k in(-1,1):S1=q+a*w*.28+b*k*w*.24+g*w*.05;S2=q+a*w*.65+b*k*w*.21+g*w*.12;two(E,m,[tuple(x) for x in(A,M,S2,S1)]);two(E,m,[tuple(x) for x in(M,T,S2)])
def twig(E,P,r0,lf,sd,mat='bk1',gap=.13,both=True):     # 一根活枝：粗细从根到梢，叶子疏密不一
    R=random.Random(sd);Q=np.array(curve([np.array(p) for p in P],4));jing.tube(E,mat,Q,[max(.004,r0*(1-.8*k/len(Q))) for k in range(len(Q))],5);S=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];u=S[-1]*R.uniform(.12,.4)
    while u<S[-1]:
        k=min(len(Q)-2,int(np.searchsorted(S,u)-1));v=Q[k+1]-Q[k];t=u/S[-1];w=lf*(1.15-.5*t)*R.uniform(.55,1.2)
        if R.random()<.86:leaf(E,'lv%d'%R.randrange(3),Q[k],v,1 if int(u/gap)%2 else -1,w,R)
        u+=gap*R.uniform(.35,1.1)
    leaf(E,'lv1',Q[-1],Q[-1]-Q[-2],0,lf*.6,R)
def moved(d,q,s):      # 让开以后的线
    P=[list(p) for p in q['线']]
    if not s:return P
    e=q['边'];n=len(P)
    if '接在' in q:o=d['细枝'][q['接在']];g=max(q['接处']**2,.2);D=[o.get('让多少',0)*g]*n
    else:o=q;D=[q.get('让多少',0)*((j/(n-1))**2 if '粗' not in q and '垂下' not in q else ym.hang(q['线'],q['线'][j])) for j in range(n)]
    if abs(o['线'][-1][1]+.6-s)>.55+o.get('v范围',0)+.4:return P
    return [[p[0]+e*k,p[1]+.35*k,p[2]-.1*k] for p,k in zip(P,D)]
def gate(E,d,s,y0=.6,z0=.12):
    w=lambda P:[(p[0],p[1]+y0,Z0+p[2]+z0) for p in P]
    for i,m in enumerate(d['母枝']):twig(E,w(m['线']),m['根粗'],.2,i+900,'bk0',.3)
    for i,q in enumerate(d['细枝']):twig(E,w(moved(d,q,s)),q['根粗'],q['叶长'],i,'bk1',.058)
    for i,q in enumerate(d['藤']):twig(E,w(moved(d,q,s)),q['粗'],q['叶长'],i+500,'vn',.09/q['叶密'])
    for i,c in enumerate(d['两边不动的叶团']):
        R=random.Random(i*7);p=np.array(w([c['心']])[0])
        for _ in range(c['叶数']):
            u=np.array([R.gauss(0,1) for _ in range(3)]);u/=np.linalg.norm(u);leaf(E,'lv%d'%R.randrange(3),p+u*np.array(c['半径'])*R.uniform(.3,1)**.6,u*[1,1,.3]+np.array([R.uniform(-.5,.5),R.uniform(-.5,.5),-.35]),0,R.uniform(.13,.27),R)
sys.path.insert(0,'/tmp/t');import yemen as ym
def vine(E,P,sd,lf=.2):
    R=random.Random(sd);Q=curve(P,6);jing.tube(E,'vn',Q,.022,5)
    for i,q in enumerate(Q[1:]):
        for e in(0,1):petal(E,'lv%d'%R.randrange(3),tuple(q+np.array([R.uniform(-.03,.03),0,R.uniform(-.1,.1)])),R.uniform(0,6.28),0,0,lf*R.uniform(.7,1.2),-lf*.8,lf*.45,.2,3)
def things(E):
    _t5(E);g=HO['冠'];gate(E,g['门'],0 if g.get('闭') else .001);w=lambda p:(p[0],p[1],Z0+p[2])
    for i,(p,d,L,dr,lf) in enumerate(g['枝']):spray(E,w(p),d,L,dr,i+3,lf)
    for i,(p,r,n,sz) in enumerate(g['团']):      # 一团细叶
        R=random.Random(i*7);p=np.array(w(p))
        for _ in range(n):
            u=np.array([R.gauss(0,1) for _ in range(3)]);u/=np.linalg.norm(u);q=p+u*np.array(r)*R.uniform(.35,1)**.6;leaf(E,'lv%d'%R.randrange(3),q,u*[1,1,.3]+np.array([R.uniform(-.5,.5),R.uniform(-.5,.5),-.35]),0,sz*R.uniform(.7,1.3),R)
    for P,r in g['粗']:Q=curve([w(p) for p in P],7);jing.tube(E,'bk0',Q,[r*(1-.75*k/len(Q)) for k in range(len(Q))],9)
    for x_,y_,z_,r_ in HO['林']:E['ball']('lv2',(x_,y_,Z0+z_),r_*.62,.6,10)
    for i,P in enumerate(g['藤']):vine(E,[w(p) for p in P],i+50)
    x,y,z,a,c=g['拨的人'];z+=Z0;f=lambda u,v,h:(x+math.cos(a)*u-math.sin(a)*v,y+math.sin(a)*u+math.cos(a)*v,z+h);C=E['cyl'];B=E['ball']
    for e,st in((-.1,.16),(.1,-.14)):C('pc4',f(e,st,0),f(e,0,.62),.08,8)
    C(c,f(0,0,.55),f(0,.03,1.14),.25,12,.15);B('sk1',f(0,.05,1.38),.22,1.02,14)
    for e in(-1,1):
        C('sk1',f(e*.17,.04,1.42),f(e*.40,-.02,1.52),.055,6,.008)
        s,el,ha=(f(e*.17,.02,1.06),f(e*.27,0,.82),f(e*.29,.1,.6)) if g.get('闭') else (f(e*.17,.02,1.06),f(e*.42,.16,1.0+.08*(e>0)),f(e*.62,.42,1.22+.12*(e>0)));C(c,s,el,.065,7);C(c,el,ha,.055,7);B('sk1',ha,.06,1,8)
    B('gd6b4226',f(0,-.03,1.44),.235,1.0,14);C('gd6b4226',f(0,-.16,1.4),f(0,-.2,1.05),.11,9,.05)
    for p in g['落叶']:petal(E,'lv1',w(p),p[0]*9,0,0,.16,.05,.07,.2,3)
    for p,q,a_,b_,s in g['光']:anime.SHAFT.append((w(p),w(q),a_,b_,s,'#fff0c0'))
_mg5=MATS
def MATS(E):_mg5(E);E['mat']('gd6b4226','#6b4226')

# 细节零件（各车站共用）：花砖、线脚、雕花拱边、木格、铜吊灯。在车站程序里 exec；先有 lkit 的东西和 PI、UP、unit、vary、col
# 每个面都用一把尺子 put(u,h,t)：u 沿墙，h 高，t 往外。颜色在 KC 里，换一座车站只换颜色
KC=dict(deep=col('#3f7c8f'),teal=col('#62aaa6'),cream=col('#f4ead2'),sand=col('#e6cfa6'),clay=col('#cf8a62'),gold=col('#dcae63'),plas=col('#f5e8cf'),carv=col('#ecdab8'))
_O=lambda put:unit(put(0,0,1)-put(0,0,0));_Z3=np.zeros((3,2))
def fan(m,put,P,t,c,k=0.,ctr=None):          # 凸的（给 ctr 就是星形）小块
    n=_O(put);Q=[put(*q,t) for q in P]
    if ctr is None:[m.tri([Q[0],Q[i],Q[i+1]],n,c,_Z3,k) for i in range(1,len(Q)-1)]
    else:C=put(*ctr,t);[m.tri([C,Q[i],Q[(i+1)%len(Q)]],n,c,_Z3,k) for i in range(len(Q))]
def bar(m,put,a,b,w,t0,t1,c,k=0.):          # 扁条：四个面，省面
    a,b=np.array(a,float),np.array(b,float);d=b-a;L=np.hypot(*d);d/=L;s=np.array([-d[1],d[0]])*w/2;n=_O(put);S=unit(put(*(s/(w/2)),0)-put(0,0,0));p=lambda q,t:put(*q,t)
    m.quad([p(a-s,t1),p(b-s,t1),p(b+s,t1),p(a+s,t1)],c,k,n);m.quad([p(a-s,t0),p(b-s,t0),p(b+s,t0),p(a+s,t0)],c,k,-n);m.quad([p(a+s,t0),p(b+s,t0),p(b+s,t1),p(a+s,t1)],c,k,S);m.quad([p(a-s,t0),p(b-s,t0),p(b-s,t1),p(a-s,t1)],c,k,-S)
st8=lambda u,h,r,ri=.765,ph=0.,n=8:[(u+(r if i%2==0 else r*ri)*math.cos(ph+i*PI/n),h+(r if i%2==0 else r*ri)*math.sin(ph+i*PI/n)) for i in range(2*n)]
def startile(m,put,u,h,e,t,i=0):          # 一块花砖：两种花轮流
    q=e/2-.003;bg,a,b=((KC['deep'],KC['cream'],KC['clay']) if i%2 else (KC['cream'],KC['teal'],KC['gold']));fan(m,put,[(u-q,h-q),(u+q,h-q),(u+q,h+q),(u-q,h+q)],t,vary(bg,.03),.35)
    if i%2:fan(m,put,st8(u,h,q*.84),t+.0008,a,0.,(u,h));fan(m,put,st8(u,h,q*.60),t+.0016,KC['teal'],0.,(u,h));fan(m,put,st8(u,h,q*.26,.765,0,4),t+.0024,b,0.,(u,h))
    else:
        for k in range(4):
            g=k*PI/2;R=lambda x,y:(u+x*math.cos(g)-y*math.sin(g),h+x*math.sin(g)+y*math.cos(g));fan(m,put,[R(0,0),R(q*.42,-q*.24),R(q*.92,0),R(q*.42,q*.24)],t+.0008,a);fan(m,put,[R(q,q),R(q*.45,q),R(q*.62,q*.62),R(q,q*.45)],t+.0008,KC['deep'])
        fan(m,put,st8(u,h,q*.24,.765,0,4),t+.0016,b,0.,(u,h))
def tband(m,put,u0,u1,h,e,t=.012,ends=True,line=True,ph=0):          # 一排花砖，上下一条细线
    n=max(1,round((u1-u0)/e));w=(u1-u0)/n
    for i in range(n):startile(m,put,u0+w*(i+.5),h+e/2,min(e,w),t,i+ph)
    fan(m,put,[(u0,h-.002),(u1,h-.002),(u1,h+e+.002),(u0,h+e+.002)],t-.001,KC['cream']*.93)
def vband(m,put,u,h0,h1,e,t=.012,ph=0):
    n=max(1,round((h1-h0)/e));w=(h1-h0)/n
    for i in range(n):startile(m,put,u,h0+w*(i+.5),min(e,w),t,i+ph)
    fan(m,put,[(u-e/2-.002,h0),(u+e/2+.002,h0),(u+e/2+.002,h1),(u-e/2-.002,h1)],t-.001,KC['cream']*.93)
def starcross(m,put,u0,u1,h0,h1,e,t=.010,A=None,B=None,LN=None,IN=None):          # 整面「星星和十字」的拼砖
    A=KC['teal'] if A is None else A;B=KC['sand'] if B is None else B;LN=KC['cream'] if LN is None else LN;IN=KC['deep'] if IN is None else IN;nu,nh=max(1,round((u1-u0)/e)),max(1,round((h1-h0)/e));w,g=(u1-u0)/nu,(h1-h0)/nh;r=min(w,g)/2
    for i in range(nu):
        for j in range(nh):
            u,h=u0+w*(i+.5),h0+g*(j+.5);fan(m,put,[(u-w/2,h-g/2),(u+w/2,h-g/2),(u+w/2,h+g/2),(u-w/2,h+g/2)],t,vary(B,.03),.2);fan(m,put,st8(u,h,r),t+.0008,LN,0.,(u,h));fan(m,put,st8(u,h,r*.87),t+.0016,vary(A,.05),.35,(u,h));fan(m,put,[(u+r*.34*math.cos(q*PI/3),h+r*.34*math.sin(q*PI/3)) for q in range(6)] if r<.095 else st8(u,h,r*.36),t+.0024,IN if (i+j)%2 else KC['gold'],0.,None if r<.095 else (u,h))
SKIRT=[(0,.0),(.030,0),(.030,.085),(.022,.100),(.014,.112),(.0,.112)]
CAPM=[(0,0),(.010,0),(.018,.010),(.030,.016),(.038,.026),(.050,.034),(.056,.046),(.056,.058),(.048,.064),(0,.066)]
CORN=[(0,0),(.016,0),(.022,.014),(.022,.030),(.040,.044),(.066,.056),(.086,.078),(.094,.100),(.094,.126),(0,.126)]
def mould(m,put,u0,u1,h,prof,c,s=1.,k=.2,caps=True,seg=.9,mit=(0,0)):          # 一条线脚，沿着 u 走
    n=max(1,round(abs(u1-u0)/seg));U=np.linspace(u0,u1,n+1);O=put(0,0,0);T=unit(put(0,0,1)-O);H=unit(put(0,1,0)-O);P=[(a*s,b*s) for a,b in prof];E=[unit(np.array([q[0]-p[0],q[1]-p[1]])) for p,q in zip(P,P[1:])];N=[np.array([e[1],-e[0]]) for e in E]
    nn=lambda v:unit(T*v[0]+H*v[1])
    for i,(p,q) in enumerate(zip(P,P[1:])):
        a=N[i] if i==0 or N[i]@N[i-1]<.80 else N[i]+N[i-1];b=N[i] if i==len(E)-1 or N[i]@N[i+1]<.80 else N[i]+N[i+1];a,b=nn(a),nn(b)
        for j,(x,y) in enumerate(zip(U,U[1:])):m0,m1=(mit[0] if j==0 else 0),(mit[1] if j==n-1 else 0);m.quad([put(x-m0*p[0],h+p[1],p[0]),put(y+m1*p[0],h+p[1],p[0]),put(y+m1*q[0],h+q[1],q[0]),put(x-m0*q[0],h+q[1],q[0])],c,k,[a,a,b,b])
    if caps:
        D=unit(put(1,0,0)-O)
        for x,g,mm_ in((u0,-1,mit[0]),(u1,1,mit[1])):
            if mm_:continue
            Q=[put(x,h+b,a) for a,b in P];g=g*(1 if u1>u0 else -1)
            for i in range(1,len(Q)-1):m.tri([Q[0],Q[i],Q[i+1]],D*g,c,_Z3,k)
def dado(m,put,u0,u1,y,top,e=.165,band=.13,cap=True,field=True):          # 整面墙裙：踢脚、拼砖、花砖带、收边；top 是收边的上沿
    if u1-u0<.05:return
    mould(m,put,u0,u1,y,SKIRT,KC['deep']);h1=y+top-.064*.8;hb=h1-band
    if field and hb-y-.11>.12:n=max(1,round((hb-.004-y-.108)/e));starcross(m,put,u0,u1,y+.108,hb-.016,(hb-.016-y-.108)/n);bar(m,put,(u0,hb-.008),(u1,hb-.008),.016,0,.016,KC['deep'])
    tband(m,put,u0,u1,hb,band)
    if cap:mould(m,put,u0,u1,h1,CAPM,KC['carv'],.8)
def along_(P):          # 折线按长度取点
    P=np.array(P,float);S=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    def f(s):
        i=min(max(np.searchsorted(S,s)-1,0),len(P)-2);d=unit(P[i+1]-P[i]);return P[i]+d*(s-S[i]),d
    return f,S[-1]
archl=lambda c,w,y0,sp,e=0.,rise=None,n=None:(lambda n:[(c-w/2-e,y0)]+[(c-(w/2+e)*math.cos(t),sp+((rise or w/2)+e)*math.sin(t)) for t in np.linspace(0,PI,n+1)]+[(c+w/2+e,y0)])(n or int(min(40,max(16,14+w*7))))
rectl=lambda c,w,y0,y1,e=0.:[(c-w/2-e,y0),(c-w/2-e,y1+e),(c+w/2+e,y1+e),(c+w/2+e,y0)]
def trim(m,put,line,wd=.13,c=None,t=0.,roll=.017,step=.135,motif=True,lip=(.006,.05)):          # 雕花边：里外两条圆线，中间一颗颗菱形和小圆点。line(e) 给出往外 e 的折线
    c=KC['carv'] if c is None else c;n=_O(put);I,O_=line(0.),line(wd)
    for a,b,p,q in zip(I,I[1:],O_,O_[1:]):
        m.quad([put(*a,t+.012),put(*b,t+.012),put(*q,t+.012),put(*p,t+.012)],c,.2,n);m.quad([put(*p,t-.005),put(*q,t-.005),put(*q,t+.012),put(*p,t+.012)],c,.2,unit((put(*p,0)-put(*a,0))+(put(*q,0)-put(*b,0))));m.quad([put(*a,t-.005),put(*b,t-.005),put(*b,t+.012),put(*a,t+.012)],c,.2,-unit((put(*p,0)-put(*a,0))+(put(*q,0)-put(*b,0))))
    if lip:          # 雕边里口一圈薄边，包进洞里去，盖住洞边的缝；转向洞中间
        J=line(-lip[0]);mid=np.mean(np.array(J,float),0)
        for a,b,p,q in zip(J,J[1:],I,I[1:]):
            m.quad([put(*a,t+.012),put(*b,t+.012),put(*q,t+.012),put(*p,t+.012)],c,.2,n);d=np.array(b,float)-np.array(a,float)
            if d@d<1e-9:continue
            v=np.array([-d[1],d[0]]);v=v if v@(mid-np.array(a,float))>0 else -v;o=put(*a,0)
            m.quad([put(*a,t+.012),put(*b,t+.012),put(*b,-lip[1]),put(*a,-lip[1])],c,.2,unit(put(a[0]+v[0],a[1]+v[1],0)-o))
    for e,r in((roll*.8,roll),(wd-roll*.8,roll)):m.tube([put(*p,t+.012) for p in line(e)],r,c*1.03,.2,6)
    if motif:
        f,L=along_(line(wd/2));k=max(2,round(L/step));z=(wd-4*roll)*.5
        for i in range(k):
            p,d=f((i+.5)*L/k);s=np.array([-d[1],d[0]]);l=L/k*.40;top=put(*p,t+.032);Q=[p+d*l,p+s*z,p-d*l,p-s*z];Q=[put(*q,t+.0125) for q in Q]
            for a,b in zip(Q,Q[1:]+Q[:1]):nn=unit(np.cross(b-a,top-a));nn=nn if nn@n>0 else -nn;m.tri([a,b,top],nn,c*(1.05 if i%2 else .98),_Z3,.2)
def colon(m,at,h,r,c=None):          # 细柱：柱础、柱身、柱头
    c=KC['carv'] if c is None else c;m.lathe([(0,0),(r*1.7,0),(r*1.7,r*.6),(r*1.25,r*.9),(r*1.35,r*1.3),(r,r*1.8),(r*.94,h-r*3.6),(r*1.2,h-r*3.4),(r,h-r*3.0),(r*1.25,h-r*2.0),(r*1.75,h-r*1.0),(r*1.75,h),(0,h)],at,c,0.,16)
def starlat(m,put,u0,u1,h0,h1,t,e,c,w=.015,d=.022):          # 星星木格
    nu,nh=max(1,round((u1-u0)/e)),max(1,round((h1-h0)/e));a,g=(u1-u0)/nu,(h1-h0)/nh
    for i in range(nu):
        for j in range(nh):
            u,h=u0+a*(i+.5),h0+g*(j+.5);S=[(u+(x-u)*a/min(a,g),h+(y-h)*g/min(a,g)) for x,y in st8(u,h,min(a,g)/2)]
            for p,q in zip(S,S[1:]+S[:1]):bar(m,put,p,q,w,t-d/2,t+d/2,c)
            fan(m,put,st8(u,h,min(a,g)*.10,.765,0,4),t+d/2+.001,c*1.1,0.,(u,h));fan(m,put,st8(u,h,min(a,g)*.10,.765,0,4),t-d/2-.001,c*1.1,0.,(u,h)) if 0 else None
def fret(m,put,c_,r,sp,t,c,inner=.56,N=9,w=.018,d=.024):          # 拱顶里的木格扇：外圈、里圈、放射的条、一圈小拱
    A=np.linspace(0,PI,25);E=lambda q,a:(c_+q*math.cos(a),sp+q*math.sin(a));ri=r*inner
    for q,ww in((r-.016,.036),(ri,w*1.15)):
        for a,b in zip(A,A[1:]):bar(m,put,E(q,a),E(q,b),ww,t-d/2,t+d/2,c)
    for i in range(N+1):a=i*PI/N;bar(m,put,E(ri,a),E(r*.80,a),w,t-d/2,t+d/2,c)
    for i in range(N):          # 条和条之间一个小拱
        a0,a1=i*PI/N,(i+1)*PI/N;K=[E(r*(.80+.13*math.sin(x*PI)),a0+(a1-a0)*x) for x in np.linspace(0,1,7)]
        for p,q in zip(K,K[1:]):bar(m,put,p,q,w*.9,t-d/2,t+d/2,c)
def lantern(mt,mg,x,y,z,top,s=1.,c=None):          # 镂空铜吊灯：八面，肚子大两头小；y 是灯肚子中间
    c=COP if c is None else c;B=[(.075,-.17),(.145,-.04),(.150,.03),(.095,.15)];n=8;A=[i*2*PI/n for i in range(n)];p=lambda r,h,a:(x+r*s*math.cos(a),y+h*s,z+r*s*math.sin(a))
    for (r0,h0),(r1,h1) in zip(B,B[1:]):
        for a,b in zip(A,A[1:]+[2*PI]):
            am=(a+b)/2;nn=unit((math.cos(am),(r0-r1)/max(h1-h0,.01)*.9,math.sin(am)));mg.quad([p(r0,h0,a),p(r0,h0,b),p(r1,h1,b),p(r1,h1,a)],col('#ffe2a8'),0.,nn)
    for a in A:mt.tube([p(r*1.015,h,a) for r,h in B],.0062*s,c,0.,5,False)
    for r,h in B:mt.tube([p(r*1.015,h,a) for a in A+[2*PI]],.0070*s,c,0.,5,False)
    for a in A:          # 每面一颗镂空的小星
        am=a+PI/n;C=np.array([math.cos(am),0,math.sin(am)]);T=np.array([-math.sin(am),0,math.cos(am)]);Q=np.array([x,y-.005*s,z])+C*.140*s
        for k in range(4):g=k*PI/2+PI/4;mt.tube([Q+(T*math.cos(g)*.050+UP*math.sin(g)*.034)*s,Q+(T*math.cos(g+PI/2)*.050+UP*math.sin(g+PI/2)*.034)*s],.0036*s,c,0.,4,False)
    mt.lathe([(0,.15),(.100,.15),(.118,.158),(.104,.172),(.080,.205),(.046,.235),(.022,.252),(.026,.268),(.014,.285),(0,.290)] if 0 else [(.0*s,.150*s),(.100*s,.150*s),(.120*s,.158*s),(.104*s,.172*s),(.080*s,.205*s),(.046*s,.235*s),(.020*s,.252*s),(.026*s,.268*s),(.012*s,.288*s),(0,.290*s)],(x,y,z),c,0.,16)
    mt.lathe([(0,-.235*s),(.012*s,-.225*s),(.018*s,-.205*s),(.040*s,-.190*s),(.082*s,-.172*s),(.060*s,-.165*s),(0,-.165*s)],(x,y,z),c,0.,16);mt.tube([(x,y+.285*s,z),(x,top,z)],.007,c,0.,6);mt.lathe([(0,-.045),(.020,-.045),(.030,-.030),(.062,-.012),(.066,0),(0,0)],(x,top,z),c,0.,18)
def octfloor(m,x0,x1,z0,z1,y,e=.30,c=None,dot=None):          # 八角砖加小方块
    c=KC['sand'] if c is None else c;dot=KC['teal'] if dot is None else dot;nx,nz=max(1,round((x1-x0)/e)),max(1,round((z1-z0)/e));a,g=(x1-x0)/nx,(z1-z0)/nz;q=lambda P,yy,cc,k=.35:[m.tri([P[0],P[i],P[i+1]],UP,cc,_Z3,k) for i in range(1,len(P)-1)];k_=.27;j_=.0035
    m.quad([(x0,y-.003,z0),(x1,y-.003,z0),(x1,y-.003,z1),(x0,y-.003,z1)],KC['cream']*.86,.2,UP)
    for i in range(nx):
        for j in range(nz):X,Z=x0+a*i,z0+g*j;f=lambda u,v:(X+a*u,y,Z+g*v);o=j_/a;k=k_;q([f(k,o),f(1-k,o),f(1-o,k),f(1-o,1-k),f(1-k,1-o),f(k,1-o),f(o,1-k),f(o,k)],y,vary(c,.045))
    for i in range(nx+1):
        for j in range(nz+1):
            X,Z=x0+a*i,z0+g*j;r=k_-.022;P=[(X+a*r,y,Z),(X,y,Z+g*r),(X-a*r,y,Z),(X,y,Z-g*r)];P=[(min(max(p[0],x0),x1),y,min(max(p[2],z0),z1)) for p in P];q(P,y,vary(dot,.04))
def fstrip(m,x0,x1,z0,z1,y,c,k=.35):m.quad([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],c,k,UP)
def fborder(m,x0,x1,z0,z1,y):          # 地面的花边：深线、两排小方格、深线；回到里面那块的四边
    def fr(a,b,c):[fstrip(m,*q,y,c) for q in((x0+a,x1-a,z0+a,z0+b),(x0+a,x1-a,z1-b,z1-a),(x0+a,x0+b,z0+b,z1-b),(x1-b,x1-a,z0+b,z1-b))]
    fr(0,.05,KC['cream']);fr(.05,.085,KC['deep']);w0,w1=.085,.205;h=(w1-w0)/2
    for ax in(0,1):
        L=(x1-x0-2*w0) if ax==0 else (z1-z0-2*w1);n=max(2,2*round(L/h/2));g=L/n
        for i in range(n):
            for j in(0,1):
                c=KC['teal'] if (i+j)%2 else KC['cream']
                for s in(0,1):
                    if ax==0:a=x0+w0+g*i;b0=(z0+w0+h*j) if s==0 else (z1-w0-h*(j+1));fstrip(m,a,a+g,b0,b0+h,y,vary(c,.03))
                    else:a=z0+w1+g*i;b0=(x0+w0+h*j) if s==0 else (x1-w0-h*(j+1));fstrip(m,b0,b0+h,a,a+g,y,vary(c,.03))
    fr(.205,.24,KC['deep']);return x0+.24,x1-.24,z0+.24,z1-.24
def medal(m,cx,cz,r,y):          # 地上的大星盘
    D=lambda q,c,dy,n=40:[m.tri([(cx,y+dy,cz),(cx+q*math.cos(a),y+dy,cz+q*math.sin(a)),(cx+q*math.cos(b),y+dy,cz+q*math.sin(b))],UP,c,_Z3,.35) for a,b in zip(np.linspace(0,2*PI,n+1),np.linspace(0,2*PI,n+1)[1:])]
    D(r,KC['deep'],.0010);D(r*.95,KC['cream'],.0018);D(r*.90,KC['teal'],.0026)
    for n,q,ri,c,dy,ph in((16,.88,.80,KC['cream'],.0034,0),(8,.74,.68,KC['deep'],.0042,0),(8,.66,.68,KC['sand'],.0050,0),(8,.47,.62,KC['teal'],.0058,PI/8),(8,.40,.62,KC['cream'],.0066,PI/8),(8,.20,.66,KC['clay'],.0074,0)):
        S=[(cx+r*q*(1 if i%2==0 else ri)*math.cos(ph+i*PI/n),y+dy,cz+r*q*(1 if i%2==0 else ri)*math.sin(ph+i*PI/n)) for i in range(2*n)]
        for a,b in zip(S,S[1:]+S[:1]):m.tri([(cx,y+dy,cz),a,b],UP,c,_Z3,.35)
def planter(mf,ml,f,w,d=.27,h=.40,seed=0,fl=None):          # 长花槽：陶土槽，花砖腰带；f 是 Loc（z 朝外，背靠墙）
    c=KC['clay'];put=lambda u,y,t:f.p(u,y,t);f.bx(-w/2+.03,w/2-.03,0,.05,.03,d-.03,c*.80,0.,.008);f.bx(-w/2,w/2,.045,h-.05,.012,d,c,.2,.022);f.bx(-w/2-.018,w/2+.018,h-.06,h,.0,d+.018,c*1.07,.2,.016);tband(mf,lambda u,y,t:put(u,y,d+t),-w/2+.03,w/2-.03,.135,.125,.004);f.bx(-w/2+.03,w/2-.03,h-.01,h+.004,.03,d-.03,col('#8a6a48'),0.,0.)
    R=np.random.RandomState(seed);n=max(2,round(w/.26))
    for i in range(n):
        u=-w/2+(i+.5)*w/n;k=R.uniform(.85,1.15);leafblob(ml,f.p(u,h+.10*k,d/2),(.15,.12*k,.115),110,.042)
        if i%2==0 and fl is not None:leafblob(ml,f.p(u+.04,h+.17*k,d/2+.03),(.11,.07,.09),22,.026,[fl,fl*1.06])
def starpanel(m,put,c,w,y0,sp,e=.25,t=.0045):          # 拱形的一整面花砖
    r=w/2;n=round(w/e);a=w/n;fan(m,put,archl(c,w,y0,sp),t,KC['cream'],.2)
    for i in range(n):
        for j in range(40):
            u,h=c-r+a*(i+.5),y0+a*(j+.5)
            if h+a*.45<sp or math.hypot(u-c,h-sp)<r-a*.62:fan(m,put,st8(u,h,a/2),t+.0012,vary(KC['teal'] if (i+j)%2 else KC['deep'],.04),.35,(u,h));fan(m,put,st8(u,h,a*.24),t+.0022,KC['cream'],0.,(u,h));fan(m,put,st8(u,h,a*.12),t+.0032,KC['gold'],0.,(u,h))
            if i<n-1 and(h+a<sp or math.hypot(u+a/2-c,h+a/2-sp)<r-a*.48):x,y,q=u+a/2,h+a/2,a*.185;fan(m,put,[(x-q,y),(x,y-q),(x+q,y),(x,y+q)],t+.0012,KC['clay'])
def starround(m,put,c,h,r,t=.006,fr=None):          # 圆的花砖星：墙上的小点缀
    C=lambda q,n=32:[(c+q*math.cos(a),h+q*math.sin(a)) for a in np.linspace(0,2*PI,n+1)[:-1]];fan(m,put,C(r),t,KC['deep']);fan(m,put,C(r*.90),t+.001,KC['cream']);fan(m,put,st8(c,h,r*.84,.80,0,12),t+.002,KC['teal'],0.,(c,h));fan(m,put,st8(c,h,r*.60,.72),t+.003,KC['cream'],0.,(c,h));fan(m,put,st8(c,h,r*.46,.72),t+.004,KC['deep'],0.,(c,h));fan(m,put,st8(c,h,r*.20,.66),t+.005,KC['gold'],0.,(c,h));m.tube([put(c+r*1.03*math.cos(a),h+r*1.03*math.sin(a),t) for a in np.linspace(0,2*PI,33)],r*.07,fr if fr is not None else KC['carv'],.2,6,False)
def wlamp(mt,mg,put,u,h,s=.8,out=.24):          # 墙上伸出来的铜吊灯
    c=COP;mt.beam(put(u,h+.06,.010),put(u,h+.34,.010),.055,.020,c,0.,.004,up=_O(put));mt.tube([put(u,h+.10,.02),put(u,h+.16,.10),put(u,h+.26,out*.7),put(u,h+.30,out)],.009,c,0.,8);mt.tube([put(u,h+.30,.02),put(u,h+.30,out+.02)],.009,c,0.,8);p=put(u,h-.0,out);lantern(mt,mg,p[0],p[1],p[2],p[1]+.30,s)

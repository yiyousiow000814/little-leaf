# 海边车站的里面（由 sea_st.py 最后执行）：大厅三层通高，楼梯在里面来回上到月台层；寄物走廊；看海的候车室；明信片和旧书店
WTAG=['里面'];OW=col('#d9b27c');OWD=col('#a97a4e');WIN_=col('#f8f1e2');SGT=[col(c) for c in('#93c0ba','#86b5b1','#9fc9c1','#8bbab8')];CORL=col('#d98a66');SUNY=col('#ecc067');NAVY=col('#39687c');SAND=col('#e7d8b6')
LTW,LBR,TRK,MOS,MOS2,CRM,RUST,DGR,BRS,INKC,IRN=OW,col('#dcb98a'),OWD,col('#8fbcb4'),col('#b5d4cb'),col('#fbf3e0'),CORL,IR,YELLOW*.85,col('#3a4a50'),col('#565b5c')
_dk=DKW;DKW=col('#8a6446');CLR=LGLASS;SIGN3=[];FLC=[col('#d6b184'),col('#d3ae80'),col('#d9b589')]
borrow('forin.py',('Loc','cushion','shelf','jar','cup','saucer','teapot','books','case','crate','basket','planks','lanternx'))
CASEC=[IR,col('#c9704f'),col('#d9b27c'),col('#8fb3a2'),col('#a8694e'),col('#e4d3ac')]
HA,HB_,ZA_,ZB_,CE=-7.6,9.6,9.3,18.2,2.95;GF=PG
hi=mesh('hin');hf=mesh('hallf');cl_=mesh('hallf_clear','clear')
# ---- 底子：墙、窗洞、拱洞
def inw(m,a,b,out,h0,h1,H,c=None):return panel(m,a,b,out,h0,h1,WIN_ if c is None else c,0.,H)
def Tm(m):return mesh(m.name+'_t') if not m.name.endswith('_t') else m
def reveal(m,P,d,o,q,dep=.16,sill=True):          # 窗洞朝屋里的那一截
    s0,s1,h0,h1=q
    for s_,e in((s0,1),(s1,-1)):m.quad([P(s_,h0,0),P(s_,h1,0),P(s_,h1,-dep),P(s_,h0,-dep)],WIN_*.97,0.,d*e)
    m.quad([P(s0,h1,0),P(s1,h1,0),P(s1,h1,-dep),P(s0,h1,-dep)],WIN_*.95,0.,-UP);m.quad([P(s0,h0,0),P(s1,h0,0),P(s1,h0,-dep),P(s0,h0,-dep)],WIN_*.97,0.,UP)
    n3=np.array([o[0],0,o[1]],float)
    for s_ in(s0-.05,s1+.05):Tm(m).beam(P(s_,h0,.012),P(s_,h1+.09,.012),.10,.035,WHITE,0.,.008,up=n3)
    Tm(m).beam(P(s0-.10,h1+.05,.014),P(s1+.10,h1+.05,.014),.04,.10,WHITE,0.,.008)
    if sill:Tm(m).beam(P(s0-.14,h0-.02,.05),P(s1+.14,h0-.02,.05),.17,.045,WHITE,0.,.010)
def inarch(m,P,o,q):          # 拱洞朝屋里的那一圈
    s0,s1,h0,h1=q;c=(s0+s1)/2;r_=(s1-s0)/2;sp=h1-r_;A=np.linspace(PI,0,19);n3=np.array([o[0],0,o[1]],float);E=lambda t,k=0.:(c+(r_+k)*math.cos(t),sp+(r_+k)*math.sin(t))
    for t0,t1 in zip(A,A[1:]):
        a,b=E(t0),E(t1);m.quad([P(*a),P(*b),P(b[0],h1),P(a[0],h1)],WIN_,0.,n3);Tm(m).beam(P(*E(t0,.07),.015),P(*E(t1,.07),.015),.14,.05,WHITE,0.,.006,up=n3)
    for e in(-1,1):Tm(m).beam(P(c+e*(r_+.07),h0,.015),P(c+e*(r_+.07),sp,.015),.14,.05,WHITE,0.,.008,up=n3)
def room(m,x0,x1,z0,z1,y0,y1,H):          # 四面墙，H=dict(前,后,左,右)=[(世界坐标的两头,底,顶,拱?)]
    R=[('前',(x0,z1),(x1,z1),(0,-1),lambda v:v-x0),('后',(x0,z0),(x1,z0),(0,1),lambda v:v-x0),('左',(x0,z0),(x0,z1),(1,0),lambda v:v-z0),('右',(x1,z0),(x1,z1),(-1,0),lambda v:v-z0)];out={}
    for k,a,b,o,f in R:
        hs=[(f(q[0]),f(q[1]),q[2],q[3]) for q in H.get(k,())];P,d=inw(m,a,b,o,y0,y1,hs);out[k]=(P,d)
        for q,h in zip(H.get(k,()),hs):
            t=q[4] if len(q)>4 else '窗'
            if t=='窗':reveal(m,P,d,o,h)
            elif t=='拱':inarch(m,P,o,h)
            elif t=='店':reveal(m,P,d,o,h,.14,False)
            elif t=='洞':
                n3=np.array([o[0],0,o[1]],float)
                for s_ in(h[0]-.06,h[1]+.06):Tm(m).beam(P(s_,h[2],.02),P(s_,h[3]+.12,.02),.12,.05,WHITE,0.,.01,up=n3)
                Tm(m).beam(P(h[0]-.14,h[3]+.07,.025),P(h[1]+.14,h[3]+.07,.025),.06,.14,WHITE,0.,.01)
    return out
w6=lambda x,h:(x-hw,x+hw,h+.95,h+2.55);ar=lambda x,w,h,t:(x-w/2,x+w/2,h,h+t,'拱')
HW=room(hi,HA,HB_,ZA_,ZB_,PG,CE,dict(前=[ar(-4.2,1.9,PG,2.8),ar(0,2.4,PG,3.1),ar(4.2,1.9,PG,2.8),w6(8.6,PG)]+[w6(x,h) for h in(PM,0.) for x in(-5.6,-2.8,0.,2.8,5.6,8.6)],后=[w6(x,0.) for x in(-6.,0.,6.,8.8)]+[ar(-3.,2.,0.,2.5),ar(3.,2.,0.,2.5)],
    左=[(14.35,15.75,PG+1.0,PG+2.55,'洞'),(16.25,17.65,PG+1.0,PG+2.55,'洞')],右=[(14.9,16.9,PG,PG+2.7,'洞'),(9.6,11.4,0.,2.35,'洞')]))
def thick(m,x0,x1,z0,z1,y0,y1):          # 墙上门洞的两侧和顶（墙沿 z 走）
    for z,e in((z0,1),(z1,-1)):m.quad([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],WIN_*.97,0.,(0,0,e))
    m.quad([(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)],WIN_*.95,0.,-UP)
# 天花：白木板、蓝木梁
def ceilw(m,x0,x1,z0,z1,h,beams=(),c=None):
    n=max(1,round((x1-x0)/2.9));xx=np.linspace(x0,x1,n+1)
    m.quad([(x0,h+.004,z0),(x1,h+.004,z0),(x1,h+.004,z1),(x0,h+.004,z1)],WB_*.80,0.,-UP);nb=round((x1-x0)/.17);w_=(x1-x0)/nb
    for i in range(nb):m.quad([(x0+w_*i+.004,h,z0),(x0+w_*(i+1)-.004,h,z0),(x0+w_*(i+1)-.004,h,z1),(x0+w_*i+.004,h,z1)],vary(WB_*.985,.012),0.,-UP)
    for x in beams:Tm(m).beam((x,h-.11,z0),(x,h-.11,z1),.18,.22,c if c is not None else WHITE*.985,0.,.022)          # 横梁跟天花同一个白，靠影子和边上的小圆角看得出来
    for z,e in((z0,1),(z1,-1)):Tm(m).beam((x0,h-.05,z+e*.045),(x1,h-.05,z+e*.045),.09,.10,WHITE,0.,.012)
ceilw(hi,HA,HB_,ZA_,ZB_,CE,[HA+(HB_-HA)*i/6 for i in range(1,6)]);Tm(hi).beam((HA,CE-.28,13.75),(HB_,CE-.28,13.75),.22,.28,WHITE*.985,0.,.026)
# 地：八角砖和小方砖，四周一圈花边
def cement(m,x0,x1,z0,z1,y,s_=.60,c1=None,c2=None,dot=None,edge=True):
    b=.44 if edge else 0.;c1=CRM*.97 if c1 is None else c1;c2=col('#cddcd2') if c2 is None else c2;dot=col('#7db0ab') if dot is None else dot
    nx,nz=max(1,round((x1-x0-2*b)/s_)),max(1,round((z1-z0-2*b)/s_));sx,sz=(x1-x0-2*b)/nx,(z1-z0-2*b)/nz;g=.003;k=.20
    m.quad([(x0,y-.004,z0),(x1,y-.004,z0),(x1,y-.004,z1),(x0,y-.004,z1)],col('#dccfb4'),.2,UP)
    for i in range(nx):
        for j in range(nz):
            X,Z=x0+b+sx*i,z0+b+sz*j;P=lambda u,v:(X+g+(sx-2*g)*u,y,Z+g+(sz-2*g)*v);O=[P(k,0),P(1-k,0),P(1,k),P(1,1-k),P(1-k,1),P(k,1),P(0,1-k),P(0,k)];cc=vary(c1 if (i+j)%2 else c2,.018)
            for q in range(1,7):m.tri([O[0],O[q],O[q+1]],UP,cc,np.zeros((3,2)),.0)
            for a,b_,c_ in(((0,0),(k-.02,0),(0,k-.02)),((1,0),(1,k-.02),(1-k+.02,0)),((1,1),(1-k+.02,1),(1,1-k+.02)),((0,1),(0,1-k+.02),(k-.02,1))):m.tri([P(*a),P(*b_),P(*c_)],UP,vary(dot,.03),np.zeros((3,2)),0.)
    if not edge:return
    def strip_(ax,a0,a1,o,e):          # 花边：蓝线、赤陶三角、蓝线
        n=max(1,round((a1-a0)/.22));d=(a1-a0)/n;V=lambda u,v:(u,y,o+e*v) if ax=='x' else (o+e*v,y,u)
        for v0,v1,c in((.0,.14,CRM*.97),(.14,.38,SGT[0]),(.38,.44,CRM*.97)):m.quad([V(a0,v0),V(a1,v0),V(a1,v1),V(a0,v1)],c,.0,UP)
        for i in range(0):
            u=a0+d*i;cc=vary(CORL,.03);m.tri([V(u,.15),V(u+d,.15),V(u+d/2,.39)],UP,cc,np.zeros((3,2)),0.)
            m.tri([V(u+d,.15),V(u+d,.39),V(u+d/2,.39)],UP,CRM*.97,np.zeros((3,2)),0.);m.tri([V(u,.15),V(u+d/2,.39),V(u,.39)],UP,CRM*.97,np.zeros((3,2)),0.)
    strip_('x',x0,x1,z0,1);strip_('x',x0,x1,z1,-1);strip_('z',z0+b,z1-b,x0,1);strip_('z',z0+b,z1-b,x1,-1)
yf0=PG+.006;cement(hi,HA,HB_,ZA_,ZB_,yf0)
# 墙裙：海绿色的釉面砖，木线压顶
def dado(m,a,b,o,y,h=1.16,tw=.30,th=.145):
    a,b,o=np.array(a,float),np.array(b,float),np.array(o,float);L=np.linalg.norm(b-a)
    if L<.12:return
    d=(b-a)/L;Q=lambda u,v,t:np.array([a[0]+d[0]*u+o[0]*t,y+v,a[1]+d[1]*u+o[1]*t]);n3=np.array([o[0],0,o[1]]);nr=int((h-.14)/th);m.quad([Q(0,.0,.004),Q(L,.0,.004),Q(L,h,.004),Q(0,h,.004)],SGT[1]*.93,0.,n3)
    Tm(m).beam(Q(0,.065,.018),Q(L,.065,.018),.036,.13,NAVY,0.,.010)
    for j in range(nr):
        u=-(tw/2 if j%2 else 0.)
        while u<L-.01:
            p,q=max(u,0.)+.004,min(u+tw,L)-.004;u+=tw
            if q-p>.02:Tm(m).beam(Q(p,.14+th*(j+.5),.011),Q(q,.14+th*(j+.5),.011),.020,th-.008,SGT[0]*rng.uniform(.99,1.01),0.,.005)
    hh=.14+th*nr+.02;Tm(m).beam(Q(0,hh,.024),Q(L,hh,.024),.05,.045,WHITE*.97,0.,.012)
DS=lambda a,b,holes:[q for q in [(p,r_) for p,r_ in zip([a]+[h[1] for h in sorted(holes)],[h[0] for h in sorted(holes)]+[b])] if q[1]-q[0]>.1]
for p,q in DS(HA,HB_,[(-5.29,-3.11),(-1.34,1.34),(3.11,5.29)]):
    if p<8<q:
        dado(hi,(p,ZB_),(7.9,ZB_),(0,-1),PG);dado(hi,(9.3,ZB_),(q,ZB_),(0,-1),PG);dado(hi,(7.9,ZB_),(9.3,ZB_),(0,-1),PG,.88)
    else:dado(hi,(p,ZB_),(q,ZB_),(0,-1),PG)
dado(hi,(4.6,ZA_),(HB_,ZA_),(0,1),PG);dado(hi,(HA,ZA_),(-4.2,ZA_),(0,1),PG)
for p,q in DS(ZA_,ZB_,[(14.72,17.08)]):dado(hi,(HB_,p),(HB_,q),(-1,0),PG)
for p,q in DS(ZA_,ZB_,[(9.95,11.05),(14.1,17.9)]):dado(hi,(HA,p),(HA,q),(1,0),PG)
for x_ in(-9.,-3.,3.):W.box((2.02,.07,.56),(x_,-.031,9.06),SG,.2,.01)          # 月台门的门槛：墙有多厚就铺多厚
for i_ in range(28):W.box((1.205,.06,.24),(-17.+34*(i_+.5)/28,-.033,8.90),vary(SG,.03),.2,.008)          # 月台跟站房墙脚边之间补平
W.box((.66,.07,1.42),(17.0,-.031,16.2),SG,.2,.01)
# ---- 楼梯：靠后墙往北上到中层，转身贴着走廊往南上到月台层
ST_=mesh('hstair');HR=mesh('hrail');GA=(ZA_,11.72);F2Z=(11.84,14.04);LM=(HA,-4.2);RN=.30
def riser(m,x,y,h,z0,z1,e):          # 踢脚面：一块蓝一块白的小花砖
    n=max(1,round((z1-z0)/.24));w=(z1-z0)/n;m.box((.03,h,z1-z0),(x-e*.016,y+h/2,(z0+z1)/2),col('#eadfc8'),0.,0.)          # 米白底，淡淡的菱形花砖
    for i in range(n):
        a=z0+w*i;zc=a+w/2;yc_=y+h/2;q=x+e*.0015;r1,r2=w*.44,h*.42;c=col('#7fb3b6') if i%2 else col('#dfa78e');P4=[(q,yc_-r2,zc),(q,yc_,zc+r1),(q,yc_+r2,zc),(q,yc_,zc-r1)];m.quad(P4,c,0.,(e,0,0));r1*=.45;r2*=.45;q+=e*.001;m.quad([(q,yc_-r2,zc),(q,yc_,zc+r1),(q,yc_+r2,zc),(q,yc_,zc-r1)],CRM,0.,(e,0,0))
def flight(m,x,y,z0,z1,ns,d,rs_,land):          # 从上往下走，d=+1 往南下。返回转折点
    P=[(x,y)]
    for f,n in enumerate(ns):
        for i in range(n):
            riser(m,x,y-rs_,rs_-.045,z0,z1,d);y-=rs_
            if i<n-1:
                m.box((RN+.03,.055,z1-z0),(x+d*RN/2-d*.012,y-.0275,(z0+z1)/2),vary(SG*1.08,.01),.2,.012);m.box((.05,.005,z1-z0-.1),(x+d*(RN-.045),y+.001,(z0+z1)/2),BRS*.95,0.,0.);x+=d*RN
        P.append((x,y))
        if f<len(ns)-1:m.box((land,.055,z1-z0),(x+d*land/2,y-.0275,(z0+z1)/2),SG*1.02,.2,.010);m.box((.05,.005,z1-z0-.1),(x+d*(land-.03),y+.001,(z0+z1)/2),BRS*.95,0.,0.);x+=d*land;P.append((x,y))
    return P
Z1F=(ZA_+.02,11.55)
FP1=flight(ST_,LM[1],PM,*Z1F,(13,13),1,(PM-PG)/26,1.4);XT=LM[1]+2*9*RN+1.3
FP2=[(2*LM[1]-a+(XT-LM[1]) -LM[1]*0,b) for a,b in []];FP2=flight(ST_,XT,0.,*F2Z,(10,10),-1,-PM/20,1.3);print('里面楼梯',FP1,FP2)
def soffit(m,P,z0,z1,th,c):          # 梯段底面和两边的梁
    for (a,p),(b,q) in zip(P,P[1:]):
        n=unit(np.array([q-p,-(b-a),0]));n=n if n[1]<0 else -n
        m.quad([(a,p-th,z0),(b,q-th,z0),(b,q-th,z1),(a,p-th,z1)],WIN_*.97,0.,n)
soffit(ST_,FP2,F2Z[0],F2Z[1],.30,WHITE)
for (a,p),(b,q) in zip(FP2,FP2[1:]):          # 底面一条条木板
    n=max(1,round(math.dist((a,p),(b,q))/1.25))
    for i in range(1,n):x,y=a+(b-a)*i/n,p+(q-p)*i/n-.315;Tm(hi).beam((x,y,F2Z[0]+.04),(x,y,F2Z[1]-.04),.05,.03,WIN_*.92,0.,.008)
for z in F2Z:
    for (a,p),(b,q) in zip(FP2,FP2[1:]):ST_.beam((a,p-.13,z),(b,q-.13,z),.07,.40,IR,0.,.012)
# 第一段底下封起来：竖木板，留一个小柜门
def under(z,e):
    P=sorted(FP1);f_=lambda x:float(np.interp(x,[a for a,_ in P],[b for _,b in P]));x=LM[1]
    while x<P[-1][0]-.05:
        w=.155;h=f_(x+w)-PG-.20
        if h>.1:Tm(hi).beam((x+w/2,PG+.10,z),(x+w/2,PG+.10+h-.1,z),w-.006,.03,vary(SGT[0]*1.03,.018),0.,.006,up=(0,0,1))
        x+=w
    for (a,p),(b,q) in zip(P,P[1:]):Tm(hi).beam((a,p-.10,z+.02),(b,q-.10,z+.02),.08,.26,WHITE,0.,.012)
    Tm(hi).beam((LM[1],PG+.07,z+.01),(P[-1][0],PG+.07,z+.01),.05,.14,NAVY,0.,.01)
under(11.57,1)
for x in(-3.3,-2.0):Tm(hi).beam((x,PG+.14,11.60),(x,PG+2.1,11.60),.07,.03,WHITE,0.,.006,up=(0,0,1))
Tm(hi).beam((-3.33,PG+2.1,11.60),(-1.97,PG+2.1,11.60),.03,.07,WHITE,0.,.006);Tm(hi).beam((-2.65,PG+.14,11.60),(-2.65,PG+2.1,11.60),.02,.02,WHITE,0.,.004,up=(0,0,1));[hi.lathe([(0,0),(.02,0),(.018,.02),(0,.028)],(x,PG+1.05,11.625),BRS,0.,10) for x in(-2.75,-2.55)]
# 中层平台和走廊的板
def slab(m,x0,x1,z0,z1,y,t,edge=()):
    m.quad([(x0,y-t,z0),(x1,y-t,z0),(x1,y-t,z1),(x0,y-t,z1)],WIN_*.97,0.,-UP)
    for a,b in edge:m.beam((a[0],y-t/2,a[1]),(b[0],y-t/2,b[1]),.07,t+.04,IR,0.,.012);m.beam((a[0],y-.015,a[1]),(b[0],y-.015,b[1]),.13,.05,OW,1.,.012)
slab(hi,LM[0],LM[1],ZA_,14.04,PM,.26,[((LM[0],14.04),(LM[1],14.04)),((LM[1],ZA_),(LM[1],11.57))]);cement(hi,LM[0],LM[1],ZA_,14.04,PM+.002,.42,None,None,None,True)
slab(hi,HA,HB_,ZA_,GA[1],0.,.28,[((HA,GA[1]),(HB_,GA[1]))]);slab(hi,XT,7.28,GA[1],14.04,0.,.28,[((XT,14.04),(7.28,14.04)),((7.28,GA[1]),(7.28,14.04)),((XT,GA[1]),(XT,14.04))])
cement(hi,HA,HB_,ZA_,GA[1],.002);cement(hi,XT,7.28,GA[1],14.04,.002,.42,None,None,None,False)
for x in np.arange(HA+1.2,HB_,1.43):Tm(hi).beam((x,-.32,ZA_),(x,-.32,GA[1]),.10,.12,WHITE*.985,0.,.016)
def pole(x,z,y0,y1,r_=.075):          # 细铁柱：石座、收腰的头、四片弯铁
    column(Tm(hi),(x,y0,z),y1,r_,lkit.STONE)
pole(LM[1]-.12,13.9,PG,PM-.26);pole(HA+.35,13.9,PG,PM-.26) if 0 else None;pole(XT+.1,13.9,PG,-.28);pole(7.15,13.9,PG,-.28) if 0 else None;pole(XT+.1,11.72,PG,-.28)
for x,z,y in((XT+.1,13.9,-.28),):
    for e in(-1,1):curlx(Tm(hi),x,z,y,e,.8,.7)
# 栏杆
hr=lambda P,**k:irail(HR,P,1.08,1.5,leaf=False,**k)
hr([(HA+.03,0,GA[1]),(XT-.02,0,GA[1])]);hr([(XT,0,14.0),(7.25,0,14.0)]);hr([(7.25,0,14.0),(7.25,0,11.9)],first=False)
hr([(HA+.03,PM,14.0),(LM[1]-.05,PM,14.0)])
for (a,p),(b,q) in zip(FP2,FP2[1:]):hr([(a,p,F2Z[1]-.04),(b,q,F2Z[1]-.04)],first=(a,p)!=FP2[0],last=(b,q)==FP2[-1] and False)
for (a,p),(b,q) in zip(FP1,FP1[1:]):hr([(a,p,11.52),(b,q,11.52)],last=(b,q)==FP1[-1])
def grab(P,z,o):          # 靠墙的木扶手
    Q=[(a,p+.92,z) for a,p in P];HR.tube(Q,.024,OW,1.,10)
    for (a,p),(b,q) in zip(P,P[1:]):
        for k in(.2,.8):x=a+(b-a)*k;y=p+(q-p)*k+.92;HR.tube([(x,y-.02,z),(x,y-.07,z-o*.04),(x,y-.07,z-o*.085)],.009,IR,0.,6)
grab(FP1,ZA_+.09,1)
grab([(a,p) for a,p in FP2 if p<-.2]+[(XT-.35,-.22)],GA[1]+.19,1) if 0 else None
# 电梯：贴着走廊，下面朝大厅开，上面朝走廊开
LC2=(8.42,12.96);_rf=LFD if 0 else None;lift('l2',*LC2,PG,0.,2.84,1.05,(0,1),(0,-1),False);hi.box((1.3,.05,.16),(LC2[0],-.02,11.78),SG,.2,.008)
Tm(hi).beam((9.56,PG,11.84),(9.56,CE,11.84),.10,.10,IR,0.,.01,up=(0,0,1)) if 0 else None
exec(open('/tmp/t/seafurn.py').read())
DKW=_dk

# 森林车站的房间和家具（由 forst.py 最后执行）。每间屋子用自己的尺子：u 从正门中间往右，v 从正门往里，h 从地板往上（米）
CLR=LGLASS;MOS=col('#8fa368');MOS2=col('#a7b87d');CRM=col('#f3e6c8');RUST=col('#c77d4f');LBR=col('#d8bb8c');DGR=col('#5f7d50');BRS=YELLOW*.85;INKC=col('#4a3a2e');IRN=col('#55584f')
FLC=[col('#cda973'),col('#c59f69'),col('#d4b17d')]
class Loc:          # 一件家具自己的尺子：x 右，y 上，z 朝外；a=0 朝正门，90 朝屋子右边
    def __init__(s,o,a=0.,m=None):t=math.radians(a);s.o=np.asarray(o,float);s.A=np.array([[math.cos(t),0,-math.sin(t)],[0,1.,0],[math.sin(t),0,math.cos(t)]]);s.m=m;s.a=a
    def p(s,x,y,z):return s.o+np.array([x,y,z],float)@s.A
    def d(s,x,y,z):return np.array([x,y,z],float)@s.A
    def bx(s,x0,x1,y0,y1,z0,z1,c,k=1.,b=.007,g=None):
        z=(abs(x1-x0),abs(y1-y0),abs(z1-z0));g=int(np.argmax(z)) if g is None else g;s.m.box(z,s.p((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),c,k,b,s.A,g)
    def tb(s,P,r,c,k=1.,n=8,caps=True):s.m.tube([s.p(*q) for q in P],r,c,k,n,caps)
    def lt(s,prof,x,y,z,c,k=0.,n=16):s.m.lathe(prof,s.p(x,y,z),c,k,n)
    def sub(s,x,y,z,a=0.):return Loc(s.p(x,y,z),s.a+a,s.m)
    def flat(s,P,c,n=(0,0,1),k=0.):Q=[s.p(*q) for q in P];nn=s.d(*n);[s.m.tri([Q[0],Q[i],Q[i+1]],nn,c,np.zeros((3,2)),k) for i in range(1,len(Q)-1)]
def ring(f,x,y,z,r,c=LTW,n=20,bark=True,k=.0):          # 锯开的木头截面：树皮、木色、两圈年轮、木心
    L=[(r,c*.97)]+[(r*q,cc) for q,cc in((.80,c*1.03),(.77,c*.88),(.74,c*1.03),(.50,c*.90),(.47,c*1.02),(.20,c*.86))]
    for i,(q,cc) in enumerate(L):f.flat([(x+q*math.cos(t),y+.0007*i,z-q*math.sin(t)) for t in np.linspace(0,2*PI,n+1)[:-1]],np.clip(cc,0,1),(0,1,0))
    if bark:f.tb([(x+r*math.cos(t),y-.018,z+r*math.sin(t)) for t in np.linspace(0,2*PI,n+1)],.018,DKW*1.15,1.,6,False)
def pine(f,x,y,z,s,c=DGR,tr=DKW):          # 板上的小松树，三层
    f.flat([(x-.04*s,y,z),(x+.04*s,y,z),(x+.04*s,y+.2*s,z),(x-.04*s,y+.2*s,z)],tr)
    for i,(w,h,t) in enumerate(((.34,.16,.50),(.27,.38,.34+.34),(.19,.60,.98))):f.flat([(x-w*s,y+h*s,z+.001*(i+1)),(x+w*s,y+h*s,z+.001*(i+1)),(x,y+t*s,z+.001*(i+1))],np.clip(c*(1+.08*i),0,1))
def cushion(f,x0,x1,y,z0,z1,c,h=.07):
    f.bx(x0+.006,x1-.006,y,y+h,z0,z1,vary(c,.03),.2,.028);f.tb([(x0+.02,y+h*.5,z1),(x1-.02,y+h*.5,z1)],.008,c*.8,0.,6)
def settle(f,w=2.4,both=True,cu=MOS):          # 圆木候车椅：背靠背，扶手板上刻一棵小树
    for s in((1,-1) if both else (1,)):
        g=f if s>0 else f.sub(0,0,0,180)
        for i in range(4):g.bx(-w/2+.07,w/2-.07,.355,.395,.085+.115*i,.19+.115*i,vary(LTW,.05),1.,.012)
        n=3
        for i in range(n):cushion(g,-w/2+.09+(w-.18)*i/n,-w/2+.09+(w-.18)*(i+1)/n,.395,.10,.535,cu if (i+(s>0))%2 else np.clip(cu*1.10,0,1))
        for h,zz in((.56,.050),(.70,.040),(.84,.028)):g.tb([(-w/2+.06,h,zz+.012),(w/2-.06,h,zz+.012)],.052,vary(LTW,.04),1.,10)
        g.tb([(-w/2+.05,.33,.50),(w/2-.05,.33,.50)],.032,TRK,1.,8)
    f.tb([(-w/2-.03,.965,0),(w/2+.03,.965,0)],.058,TRK*1.05,1.,12)
    for e in(-1,1):
        x=e*(w/2);z1=.56;z0=-.56 if both else -.03;f.bx(x-.025,x+.025,.14,.60,z0+.05,z1-.05,vary(LTW*.93,.03),1.,.012)
        for z in((z0,z1) if both else (z1,)):f.tb([(x,0,z),(x,.60,z*.985)],[.055,.045],vary(TRK),1.,10)
        f.tb([(x,0,0),(x,.97,0)],.055,TRK,1.,10);f.tb([(x,.635,z0-.03),(x,.635,z1+.03)],.045,TRK*1.06,1.,10)
        g=f.sub(x+e*.027,.20,0,90*e)
        for q in((-.29,.29) if both else (.27,)):pine(g,-e*q,0,0,.36)
def shelf(f,w,h,d,ys,c=LBR,back=True,top=True):          # 架子：侧板、背板、隔板
    for e in(-1,1):f.bx(e*(w/2)-.02,e*(w/2)+.02,0,h,0,d,vary(c*.9,.03),1.,.008)
    if back:
        n=round(w/.16)
        for i in range(n):f.bx(-w/2+w*i/n+.002,-w/2+w*(i+1)/n-.002,.06,h-.02,.0,.018,vary(c*.82,.05),1.,.002)
    for y in ys:f.bx(-w/2+.02,w/2-.02,y-.03,y,.015,d-.01,vary(c,.03),1.,.006)
    if top:f.bx(-w/2-.05,w/2+.05,h,h+.05,-.0,d+.04,c*.86,1.,.014)
def jar(f,x,y,z,r,h,c,lid=DKW,n=14):f.lt([(0,0),(r*.86,0),(r,h*.12),(r,h*.70),(r*.74,h*.84),(r*.74,h*.88),(0,h*.88)],x,y,z,c,0.,n);f.lt([(0,0),(r*.82,0),(r*.82,h*.12),(0,h*.14)],x,y+h*.86,z,lid,1. if lid is DKW else 0.,n)
def cup(f,x,y,z,c=CRM,s=1.):f.lt([(0,.004),(.026*s,0),(.040*s,.03*s),(.043*s,.075*s),(.037*s,.075*s),(.034*s,.03*s),(0,.018*s)],x,y,z,c,0.,14);f.tb([(x+(.040+.024*math.sin(t))*s,y+(.038+.022*math.cos(t))*s,z) for t in np.linspace(.15,PI-.15,7)],.0055*s,c,0.,6,False)
def saucer(f,x,y,z,c=CRM):f.lt([(0,0),(.04,0),(.075,.012),(.072,.016),(.03,.006),(0,.006)],x,y,z,c,0.,16)
def teapot(f,x,y,z,c=col('#7d9a6a'),s=1.):
    f.lt([(0,0),(.06*s,0),(.095*s,.05*s),(.09*s,.10*s),(.05*s,.14*s),(0,.145*s)],x,y,z,c,0.,18);f.lt([(0,0),(.018*s,.01*s),(.014*s,.03*s),(0,.035*s)],x,y+.143*s,z,DKW,0.,10);f.tb([(x+.08*s,y+.05*s,z),(x+.14*s,y+.08*s,z),(x+.165*s,y+.135*s,z)],[.018*s,.013*s,.009*s],c,0.,8);f.tb([(x-.07*s+.0,y+.13*s,z),(x-.05*s,y+.215*s,z),(x+.05*s,y+.215*s,z),(x+.07*s,y+.13*s,z)],.007*s,LTW,1.,6)
def books(f,x0,x1,y,z,seed=0,hh=.24):
    R=np.random.RandomState(seed);x=x0;C=[MOS,RUST,CRM,DGR,col('#8fa8ae'),col('#d9a860'),col('#a8694e')]
    while x<x1-.05:
        w=R.uniform(.022,.05);h=hh*R.uniform(.72,1.);c=C[R.randint(7)];f.bx(x,x+w-.002,y,y+h,z-.14,z,c,0.,.004);f.bx(x+.003,x+w-.005,y+h*.72,y+h*.76,z,z+.001,CRM,0.,0.);x+=w
def lockers(f,w=1.8,h=1.9,d=.48,nx=4,ny=3):          # 寄物柜
    f.bx(-w/2,w/2,.06,h,0,d-.03,LBR*.8,1.,.012);f.bx(-w/2-.05,w/2+.05,h,h+.06,0,d+.03,DKW*1.15,1.,.016);f.bx(-w/2+.03,w/2-.03,0,.08,.02,d-.05,DKW,1.,.006)
    cw,ch=(w-.10)/nx,(h-.18)/ny
    for i in range(nx):
        for j in range(ny):
            x0=-w/2+.05+cw*i;y0=.11+ch*j;f.bx(x0+.012,x0+cw-.012,y0+.012,y0+ch-.012,d-.035,d,vary(LBR,.035),1.,.010,1);f.bx(x0+.055,x0+cw-.055,y0+.07,y0+ch-.20,d-.004,d+.006,vary(LBR*1.05,.03),1.,.010,1)
            f.bx(x0+cw/2-.045,x0+cw/2+.045,y0+ch-.125,y0+ch-.065,d,d+.007,BRS,0.,.004);f.lt([(0,0),(.016,.0),(.018,.018),(0,.03)],x0+cw-.075,y0+ch*.5,d+.012,BRS,0.,10);f.bx(x0+cw-.085,x0+cw-.065,y0+ch*.5-.05,y0+ch*.5-.005,d,d+.005,BRS*.8,0.,.002)
            if (i*3+j)%4!=1:f.tb([(x0+cw-.075,y0+ch*.5+.005,d+.03),(x0+cw-.075,y0+ch*.5-.06,d+.034)],.004,RUST,0.,5);f.bx(x0+cw-.095,x0+cw-.055,y0+ch*.5-.12,y0+ch*.5-.06,d+.030,d+.038,CRM,0.,.003)
def wscale(f):          # 行李秤：台板、立柱、圆表盘
    f.bx(-.33,.33,.03,.13,-.26,.34,DGR,0.,.02);f.bx(-.30,.30,.13,.150,-.14,.32,vary(LTW),1.,.006)
    for i in range(5):f.bx(-.30+.12*i+.004,-.18+.12*i-.004,.15,.158,-.14,.32,vary(LTW,.05),1.,.002)
    for x in(-.28,.28):[f.lt([(0,0),(.03,0),(.03,.03),(0,.03)],x,0,z,IRN,0.,10) for z in(-.2,.28)]
    f.tb([(0,.13,-.2),(0,1.02,-.2)],[.045,.036],DGR,0.,12);f.lt([(0,0),(.075,.0),(.065,.03),(.045,.04)],0,.13,-.2,BRS,0.,14)
    g=f.sub(0,1.18,-.2);A=np.linspace(0,2*PI,33)
    for z,n in((.05,1),(-.05,-1)):g.flat([(.19*math.cos(t),.19*math.sin(t)*n,z) for t in A[:-1]],CRM if n>0 else DGR,(0,0,n))
    g.tb([(.19*math.cos(t),.19*math.sin(t),0) for t in A],.052,DGR,0.,10,False);g.tb([(.165*math.cos(t),.165*math.sin(t),.052) for t in A],.006,BRS,0.,6,False)
    for k in range(20):t=k*PI/10;q0=.125 if k%5==0 else .138;g.m.beam(g.p(q0*math.cos(t),q0*math.sin(t),.052),g.p(.15*math.cos(t),.15*math.sin(t),.052),.008 if k%5 else .013,.003,INKC,0.,0.,up=g.d(0,0,1))
    g.m.beam(g.p(.02,-.03,.055),g.p(-.07,.10,.055),.012,.004,col('#c4503f'),0.,0.,up=g.d(0,0,1));g.lt([(0,0),(.014,.0),(.0,.012)],0,-.005,.056,BRS,0.,10)
def case(f,x,y,z,w,h,d,c,a=0.,lay=False):          # 皮箱：包角、皮带、提手
    g=f.sub(x,y,z,a);h_,d_=(d,h) if lay else (h,d);g.bx(-w/2,w/2,0,h_,-d_/2,d_/2,c,0.,.022);k=c*.72
    for e in(-1,1):
        g.bx(e*w*.28-.016,e*w*.28+.016,-.001,h_+.005,-d_/2-.005,d_/2+.005,k,0.,.004);g.bx(e*w*.28-.022,e*w*.28+.022,h_*.60,h_*.60+.035,d_/2+.003,d_/2+.011,BRS,0.,.003)
        for q in(-1,1):
            for zz in(-1,1):g.bx(e*w/2-.03,e*w/2+.006*1,(0 if q<0 else h_-.035)-.004,(.035 if q<0 else h_)+.004,zz*d_/2-.03*(zz>0)-.004,zz*d_/2+.03*(zz<0)+.004,k,0.,.008) if e>0 else g.bx(-w/2-.006,-w/2+.03,(0 if q<0 else h_-.035)-.004,(.035 if q<0 else h_)+.004,zz*d_/2-.03*(zz>0)-.004,zz*d_/2+.03*(zz<0)+.004,k,0.,.008)
    if lay:g.tb([(-.06,h_*.5,d_/2),(-.05,h_*.5,d_/2+.03),(.05,h_*.5,d_/2+.03),(.06,h_*.5,d_/2)],.010,k,0.,6)
    else:g.tb([(-.07,h_,0),(-.055,h_+.035,0),(.055,h_+.035,0),(.07,h_,0)],.011,k,0.,6)
CASEC=[col('#a8694e'),col('#8a9a63'),col('#c99a5f'),col('#7f8f98'),col('#b9814f'),col('#d8c29a')]
def crate(f,x,y,z,w,h,d,a=0.,c=LTW):          # 木箱
    g=f.sub(x,y,z,a);n=max(2,round(h/.14))
    g.bx(-w/2+.02,w/2-.02,.01,h-.02,-d/2+.02,d/2-.02,c*.55,1.,.004)
    for i in range(n):
        y0=h*i/n+.006;y1=h*(i+1)/n-.006
        for s in(-1,1):g.bx(-w/2,w/2,y0,y1,s*d/2-.018*(s>0),s*d/2+.018*(s<0),vary(c,.05),1.,.005);g.bx(s*w/2-.018*(s>0),s*w/2+.018*(s<0),y0,y1,-d/2,d/2,vary(c,.05),1.,.005)
    k=max(2,round(w/.15))
    for i in range(k):g.bx(-w/2+w*i/k+.004,-w/2+w*(i+1)/k-.004,h-.018,h,-d/2,d/2,vary(c,.05),1.,.005)
    for ex in(-1,1):
        for ez in(-1,1):g.bx(ex*w/2-.045*(ex>0)-.006,ex*w/2+.045*(ex<0)+.006,0,h+.004,ez*d/2-.02*(ez>0)-.012*(ez<0),ez*d/2+.02*(ez<0)+.012*(ez>0),vary(c*.85,.03),1.,.006)
def stump(f,x,z,r=.19,h=.43,cu=None):          # 树墩凳
    f.lt([(0,0),(r*1.08,0),(r*1.0,h*.25),(r*.96,h*.7),(r,h-.02),(0,h-.02)],x,0,z,vary(TRK,.04),1.,16);ring(f,x,h-.004,z,r*.98,LTW,18)
    if cu is not None:f.lt([(0,.0),(r*.86,.0),(r*.93,.022),(r*.86,.045),(0,.05)],x,h+.002,z,cu,.2,18)
def rtable(f,r=.72,h=.76):          # 年轮圆桌
    f.lt([(0,0),(.30,0),(.27,.05),(.15,.16),(.12,.40),(.16,.62),(.28,.70),(0,.70)],0,0,0,TRK,1.,18);f.lt([(0,0),(r-.02,0),(r,.02),(r,.05),(0,.05)],0,h-.06,0,DKW*1.15,1.,30);ring(f,0,h-.008,0,r*.99,LTW*1.02,32,False)
def stove(f,top,w=.55):          # 小铁炉，烟管到天花
    for x in(-.18,.18):[f.tb([(x*1.15,0,z*1.15),(x,.14,z)],.02,IRN*.8,0.,8) for z in(-.15,.15)]
    f.bx(-.25,.25,.13,.68,-.21,.21,IRN,0.,.03);f.bx(-.28,.28,.68,.72,-.24,.24,IRN*.9,0.,.012);f.bx(-.15,.15,.26,.52,.205,.228,IRN*.82,0.,.012)
    mesh('glow3','paper').box((.20,.15,.008),f.p(0,.39,.232),col('#ffb45e'),0.,.0,f.A)
    for x in(-.05,0.,.05):f.tb([(x,.31,.238),(x,.47,.238)],.006,IRN*.7,0.,6)
    f.tb([(.12,.36,.235),(.12,.42,.26)],.008,BRS,0.,6);f.tb([(0,.72,-.08),(0,top,-.08)],.062,IRN*.92,0.,16);f.lt([(0,0),(.11,0),(.10,.03),(.065,.04)],0,top-.045,-.08,IRN*.85,0.,16);f.lt([(.062,0),(.075,.0),(.075,.03),(.062,.03)],0,1.5,-.08,IRN*.8,0.,16)
    f.lt([(0,0),(.09,0),(.115,.05),(.10,.11),(.04,.15),(0,.15)],.06,.72,.07,col('#7d9a6a'),0.,16);f.tb([(.155,.79,.07),(.20,.83,.07),(.215,.87,.07)],[.014,.011,.008],col('#7d9a6a'),0.,6);f.tb([(-.03,.84,.07),(.0,.93,.07),(.12,.93,.07),(.15,.84,.07)],.007,IRN,0.,6)
def counter(f,w,d=.6,h=1.0,c=LTW):          # 柜台：竖板、整块厚木台面
    n=round(w/.15);f.bx(-w/2+.03,w/2-.03,.05,h-.06,-d/2+.03,d/2-.045,c*.6,1.,.004)
    for i in range(n):f.bx(-w/2+w*i/n+.004,-w/2+w*(i+1)/n-.004,.08,h-.06,d/2-.05,d/2-.02,vary(c*.93,.05),1.,.006,1)
    for e in(-1,1):f.tb([(e*(w/2-.01),0,d/2-.03),(e*(w/2-.01),h-.05,d/2-.03)],.05,vary(TRK),1.,10);f.bx(e*(w/2-.03),e*(w/2-.005),.05,h-.06,-d/2+.02,d/2-.03,c*.85,1.,.004)
    f.bx(-w/2,w/2,.0,.09,-d/2+.02,d/2-.015,DKW,1.,.01);f.bx(-w/2-.08,w/2+.08,h-.06,h,-d/2-.02,d/2+.06,vary(LTW*1.03,.02),1.,.022)
def basket(f,x,y,z,r=.2,h=.24,c=col('#c9a063'),handle=True):
    for i in range(6):q=r*(.80+.20*math.sin(PI*(.15+.6*i/5)));f.tb([(x+q*math.cos(t),y+.02+(h-.03)*i/5,z+q*math.sin(t)) for t in np.linspace(0,2*PI,21)],h*.105,vary(c*(1 if i%2 else .88),.02),1.,6,False)
    f.lt([(0,0),(r*.85,0),(r*.9,h*.5),(r*.8,h*.5),(0,h*.45)],x,y+.01,z,c*.6,1.,16)
    if handle:f.tb([(x+r*.95*math.cos(t),y+h*.9+r*1.0*math.sin(t),z) for t in np.linspace(0,PI,13)],.012,c*.85,1.,6)
def lanternx(f,x,y,z,s=1.,lit=True):          # 小提灯
    f.lt([(0,0),(.075*s,0),(.075*s,.03*s),(.05*s,.04*s)],x,y,z,BRS*.9,0.,14);(mesh('glow3','paper') if lit else f.m).lathe([(.045*s,0),(.066*s,.05*s),(.06*s,.12*s),(.035*s,.15*s),(0,.15*s)],f.p(x,y+.035*s,z),col('#ffe3a6') if lit else col('#e4ead8'),0.,14);f.lt([(0,0),(.07*s,0),(.03*s,.05*s),(.015*s,.07*s),(0,.07*s)],x,y+.18*s,z,BRS*.9,0.,14)
    for t in np.arange(4)*PI/2+.4:f.tb([(x+.072*s*math.cos(t),y+.03*s,z+.072*s*math.sin(t)),(x+.068*s*math.cos(t),y+.185*s,z+.068*s*math.sin(t))],.004*s,BRS*.8,0.,5)
    f.tb([(x+.07*s*math.cos(t),y+.20*s+.085*s*math.sin(t),z) for t in np.linspace(0,PI,11)],.004*s,IRN,0.,5)
def hang(mn,o,u,v,cx,zf,h=2.28,top=2.72,s=1.25):          # 天花吊灯：木顶、铁箍、奶白灯罩
    p=np.array([cx+u,FG+h,zf-v]);m=mesh(mn);G3=mesh('glow2','paper')
    m.tube([p+UP*.24*s,[p[0],FG+top,p[2]]],.010,DKW,0.,6);m.lathe([(0,.27*s),(.05*s,.26*s),(.22*s,.13*s),(.225*s,.105*s),(0,.12*s)],p,DKW*1.1,1.,18);m.lathe([(.222*s,.10*s),(.232*s,.10*s),(.232*s,.13*s),(.222*s,.13*s)],p,IRN,0.,18)
    G3.lathe([(0,-.16*s),(.09*s,-.15*s),(.135*s,-.04*s),(.125*s,.08*s),(.09*s,.12*s),(0,.12*s)],p,col('#ffeec4'),0.,18)
    for t in np.arange(6)*PI/3:m.tube([p+np.array([math.cos(t)*r_,h_,math.sin(t)*r_])*s for r_,h_ in((.19,.12),(.155,-.02),(.10,-.16))],.007*s,IRN,0.,6)
    m.lathe([(0,-.19*s),(.03*s,-.18*s),(.105*s,-.165*s),(.105*s,-.15*s),(0,-.15*s)],p,IRN,0.,16);LAMPIN.append([*(p-UP*.05),s])
LAMPIN=[]
# ---- 屋子的底：地板、天花、木梁、隔墙
def planks(m,x0,x1,z0,z1,y,c=FLC,w=.24,ln=2.6,k=1.,hole=None):          # 宽木板地，长短错开
    i=0;z=z0
    while z<z1-.01:
        q=min(z+w,z1);x=x0-rng.uniform(0,ln)
        while x<x1:
            a,b=max(x,x0),min(x+ln*rng.uniform(.8,1.2),x1);x+=ln;x=b if b<x1 else x1
            if b-a<.02:continue
            for u,v in([(a,b)] if not(hole and z<hole[3]-.02 and q>hole[2]+.02) else [(a,min(b,hole[0])),(max(a,hole[1]),b)]):
                if v-u>.02:m.box((v-u-.003,.03,q-z-.004),((u+v)/2,y-.015,(z+q)/2),vary(c[rng.integers(len(c))],.035),k,.003,None,0,('-y',))
        z=q
    m.quad([(x0,y-.005,z0),(x1,y-.005,z0),(x1,y-.005,z1),(x0,y-.005,z1)],c[0]*CALM['木缝'],k,UP)          # 垫板只低 5 毫米，板缝不会黑
def rounds(m,x0,x1,z0,z1,y,seed=3):          # 门口一块圆木片地：一圈圈年轮，中间填深色的土灰
    m.quad([(x0,y-.010,z0),(x1,y-.010,z0),(x1,y-.010,z1),(x0,y-.010,z1)],T_FL*.94,.2,UP);R=np.random.RandomState(seed);P=[]
    for r,n in((.24,2500),(.17,5000),(.115,12000),(.07,22000),(.042,16000)):
        for _ in range(n):
            x,z=R.uniform(x0+r+.01,x1-r-.01),R.uniform(z0+r+.01,z1-r-.01)
            if all((x-a)**2+(z-b)**2>(r+q+.012)**2 for a,b,q in P):P.append((x,z,r))
    for x,z,r in P:f=Loc((0,0,0),0,m);ring(f,x,y-.004,z,r*.98,vary(T_TO*.84*R.uniform(.96,1.02),.015),14 if r<.12 else 20,False)
def ceil_(m,x0,x1,z0,z1,h,n=3.,hole=None):
    for a,b in zip(np.linspace(x0,x1,max(1,round((x1-x0)/n))+1)[:-1],np.linspace(x0,x1,max(1,round((x1-x0)/n))+1)[1:]):m.quad([(a,h,z0),(b,h,z0),(b,h,z1),(a,h,z1)],vary(col('#d3ae80'),.02),1.3+.16,(0,-1,0),grain=(0,0,1))
def joists(m,x0,x1,z0,z1,h,st=1.15,r=.07):
    n=max(1,round((x1-x0)/st))
    for i in range(1,n):x=x0+(x1-x0)*i/n;m.tube([(x,h-r*.75,z0),(x,h-r*.75,z1)],r,vary(TRK,.04),1.,10,False)
def parti(m,cx,zf,u0,v0,u1,v1,holes=(),c=LBR,H=2.98):          # 隔墙：两面竖木板，门洞四周有木框
    al=u1-u0>v1-v0;a,b=((cx+u0,zf-(v0+v1)/2),(cx+u1,zf-(v0+v1)/2)) if al else ((cx+(u0+u1)/2,zf-v1),(cx+(u0+u1)/2,zf-v0));L=u1-u0 if al else v1-v0
    HH=[(q0,q1,FG+h0,FG+h1) for q0,q1,h0,h1 in holes]          # 沿墙从 a 算起
    for s in(-1,1):o=np.array((0,s) if al else (s,0),float);boardwall(np.array(a)+o*.035,np.array(b)+o*.035,tuple(o),FG+.0,FG+H,HH,c,m)
    P=lambda s,h,q=0.:np.array([a[0]+(s if al else q),FG+h,a[1]+(q if al else s)])
    for s in(-1,1):m.beam(P(0,.07,s*.075),P(L,.07,s*.075),.03,.14,DKW*1.1,1.,.006) if not any(q[2]<.05 for q in holes) else [m.beam(P(x,.07,s*.075),P(y,.07,s*.075),.03,.14,DKW*1.1,1.,.006) for x,y in((0,min(q[0] for q in holes if q[2]<.05)-.08),(max(q[1] for q in holes if q[2]<.05)+.08,L)) if y-x>.1]
    up=(0,0,1) if al else (1,0,0)
    for q0,q1,h0,h1 in holes:
        for s in(q0-.02,q1+.02):m.beam(P(s,h0,0),P(s,h1+.06,0),.12 if not al else .12,.22 if al else .22,DKW*1.12,1.,.010,up=up) if 0 else m.box((.12,h1-h0+.06,.20) if al else (.20,h1-h0+.06,.12),P(s,(h0+h1)/2+.03,0),DKW*1.12,1.,.012,None,1)
        m.box((q1-q0+.24,.13,.23) if al else (.23,.13,q1-q0+.24),P((q0+q1)/2,h1+.06,0),DKW*1.12,1.,.014)
        if h0>.1:m.box((q1-q0+.16,.10,.20) if al else (.20,.10,q1-q0+.16),P((q0+q1)/2,h0-.05,0),DKW*1.12,1.,.012)
    return P
def idoor2(m,o,a,w,H=2.10,c=DGR,op=0.,tr=True):          # 屋里的木门：五块竖板、两条横档、小松树；o=门轴那边的下角，a=门扇朝向，op=开多少度
    f=Loc(o,a+op,m);n=5
    for i in range(n):f.bx(w*i/n+.003,w*(i+1)/n-.003,.012,H-.01,-.018,.018,vary(c,.04),1.,.005,1)
    for h in(.22,1.02,1.86):[f.bx(.01,w-.01,h-.055,h+.055,s*.018,s*.034,vary(c*.9,.02),1.,.006) for s in(-1,1)]
    for s in(-1,1):f.tb([(w-.07,1.0,s*.03),(w-.07,1.0,s*.075),(w-.17,1.0,s*.08)],.011,BRS,0.,8);f.bx(w-.095,w-.045,.93,1.07,s*.036,s*.042,BRS*.95,0.,.003)
    if tr:pine(f,w*.5,1.28,.021,.42,MOS2);g=f.sub(w*.5,0,-.021,180);pine(g,0,1.28,0,.42,MOS2)
def pict(f,w,h,kind):          # 沿线风景，平涂几层
    k=[.006];X=lambda u:u*w/2;Y=lambda v:v*h/2
    def poly(P,c):k[0]+=.0012;f.flat([(X(a),Y(b),k[0]) for a,b in P],c)
    def hill(y0,amp,ph,c,fq=2.):
        u=np.linspace(-1,1,17);k[0]+=.0012
        for a,b in zip(u,u[1:]):ya,yb=[y0+amp*math.sin(t*fq+ph)+amp*.4*math.sin(t*fq*2.3+ph*2) for t in(a,b)];f.flat([(X(a),Y(-1),k[0]),(X(b),Y(-1),k[0]),(X(b),Y(yb),k[0]),(X(a),Y(ya),k[0])],c)
    sk=[col('#bfe0e6'),col('#f6d6ae'),col('#a9d6ea'),col('#cfd8ea')][kind%4];poly([(-1,-1),(1,-1),(1,1),(-1,1)],sk);c_=[(.45,.52),(-.4,.45),(.3,.6),(.1,.55)][kind%4];poly([(c_[0]+.13*math.cos(t),c_[1]+.13*w/h*math.sin(t)) for t in np.linspace(0,2*PI,17)[:-1]],col('#fff4d2'))
    hill(.10,.20,kind,col(['#9cc4b4','#c98f86','#8fbfc4','#a9b6d2'][kind%4]));hill(-.18,.13,kind*2+1,col(['#7ba868','#a8705f','#6fa37c','#e6ecf2'][kind%4]),3.);hill(-.55,.10,kind+2,col(['#5a8a4c','#7d8c52','#4f8a5c','#cfdbe6'][kind%4]),2.4)
    for i,u in enumerate((-.75,-.45,-.1,.35,.7)):
        b=-.62-.12*(i%2);s=.5+.14*((i*3)%4);poly([(u-.02,b),(u+.02,b),(u+.02,b+.12),(u-.02,b+.12)],col('#7a5a41'));[poly([(u-q*s,b+.08+j*s),(u+q*s,b+.08+j*s),(u,b+.08+(j+.5)*s)],col(['#3f7a4c','#4c8a55','#5a9860'][i3])) for i3,(q,j) in enumerate(((.24,0),(.19,.26),(.13,.52)))]
    for e in(-1,1):f.bx(e*(w/2+.03)-.035,e*(w/2+.03)+.035,-h/2-.07,h/2+.07,0,.045,DKW*1.15,1.,.010,1);f.bx(-w/2,w/2,e*(h/2+.03)-.035,e*(h/2+.03)+.035,0,.045,DKW*1.15,1.,.010)
def flapboard(f,w=2.6,h=1.5,rows=7,seed=2):          # 翻牌时刻表：木框、上面一条木瓦小檐
    Rr=np.random.RandomState(seed);f.bx(-w/2,w/2,-h/2,h/2,0,.20,col('#3a4438'),0.,.012)
    for e in(-1,1):f.tb([(e*(w/2+.05),-h/2-.14,.12),(e*(w/2+.05),h/2+.30,.12)],.085,vary(TRK),1.,12)
    f.tb([(-w/2-.16,-h/2-.06,.12),(w/2+.16,-h/2-.06,.12)],.075,TRK,1.,12);f.bx(-w/2-.02,w/2+.02,h/2,h/2+.34,0,.20,LTW,1.,.014)
    a,b=f.p(-w/2-.22,h/2+.34,.34),f.p(w/2+.22,h/2+.34,.34);shingles(f.m,a,b,unit(f.d(0,.24,-.34)),.42,.15,.13,.15);f.bx(-w/2-.22,w/2+.22,h/2+.315,h/2+.35,.30,.35,DKW,1.,.008)
    Y=h/2-.08;rh=(h-.14)/rows;zf=.20
    for r in range(rows):
        yy=Y-rh*(r+.5);u=-w/2+.12
        for c_,(k,fr_) in enumerate(((4,.2),(8,.47),(2,.1),(4,.23))):
            cw=(w-.24-.21)*fr_;fw=cw/k
            for q in range(k):
                xx=u+fw*(q+.5);f.bx(xx-fw/2+.006,xx+fw/2-.006,yy-rh/2+.022,yy+rh/2-.022,zf-.01,zf+.014,col('#222b22'),0.,.004);f.bx(xx-fw/2+.006,xx+fw/2-.006,yy-.002,yy+.002,zf+.013,zf+.016,col('#10160f'),0.,0.)
                if not((c_==1 and q>=3+(r*5)%5) or r==rows-1 or (c_==3 and q>=2+r%3)):
                    cc=CRM if c_!=3 else col('#f2c66a');S_=lambda x0,x1,y0,y1:f.bx(xx+x0*fw,xx+x1*fw,yy+y0*rh,yy+y1*rh,zf+.014,zf+.017,cc,0.,0.)
                    S_(-.25,.25,.12,.20);o_=((q*7+r)%3-1)*.12
                    if (q+r)%3:S_(o_-.08,o_+.08,-.16,.16)
                    else:S_(-.25,.25,-.05,.05)
                    if (q+r)%2:S_(-.25,.25,-.22,-.14)
            u+=cw+.07
def casing(m,P,o,q,sill=True):          # 窗在屋里那面的木框和窗台
    s0,s1,h0,h1=q;n3=np.array([o[0],0,o[1]]);B=lambda sa,ha,sb,hb,w,k,z:m.beam(P(sa,ha,z),P(sb,hb,z),w,k,vary(DKW*1.2,.02),1.,.010,up=n3)
    for s in(s0-.05,s1+.05):B(s,h0-.06,s,h1+.06,.07,.13,-.16) if 0 else m.beam(P(s,h0-.05,-.165),P(s,h1+.05,-.165),.13,.06,vary(DKW*1.2,.02),1.,.010,up=n3)
    m.beam(P(s0-.14,h1+.07,-.165),P(s1+.14,h1+.07,-.165),.07,.15,vary(DKW*1.2,.02),1.,.012);m.beam(P(s0-.14,h0-.05,-.20),P(s1+.14,h0-.05,-.20),.17,.06,vary(LTW*.95,.02),1.,.014)
def curtain(m,P,o,q,c=MOS2,half=1.):          # 拉开在两边的布帘
    s0,s1,h0,h1=q;n3=np.array([o[0],0,o[1]]);m.tube([P(s0-.16,h1+.10,-.27),P(s1+.16,h1+.10,-.27)],.014,BRS,0.,8)
    for e,s in((1,s0-.12),(-1,s1+.12)):
        w=(s1-s0)*.25*half;t=np.linspace(0,1,13);rows=[]
        for h,k in((h1+.09,1.),(h0+.45,.80),(h0+.32,.55),(h0+.10,.72),(h0-.12,.78)):rows.append([P(s+e*w*k*q_,h,-.27+.022*math.sin(q_*6*PI)) for q_ in t])
        nn=[-n3*1.]*13;cs=np.array([[np.clip(c*(1+.07*math.sin(q_*6*PI)),0,1) for q_ in t] for _ in rows])
        m.strip(rows,cs,0.,[nn]*5);m.strip([[v+n3*.004 for v in r] for r in rows],cs*.95,0.,[[n3]*13]*5);m.tube([P(s-e*.02,h0+.32,-.255),P(s+e*w*.56,h0+.32,-.245)],.02,RUST,0.,8)
# ================= 四间屋子的颜色 =================
def skirtb(m,cx,zf,S):
    for (u0,v0),(u1,v1),(ou,ov) in S:m.beam((cx+u0+ou*.02,FG+.22,zf-v0-ov*.02),(cx+u1+ou*.02,FG+.22,zf-v1-ov*.02),.04,.44,DKW*1.18,1.,.010);m.beam((cx+u0+ou*.035,FG+.46,zf-v0-ov*.035),(cx+u1+ou*.035,FG+.46,zf-v1-ov*.035),.08,.05,DKW*1.05,1.,.010)
# 分层：天花最浅最安静，墙退后，地板一种深浅，家具比地板浅一截。主角是泥炉
T_CE,T_BE,T_WA,T_FL,T_PO=[col(c) for c in('#efe5d0','#cdb798','#dccaa9','#9b7859','#8f6f52')]          # 天花、梁、墙、地板、柱子
T_TO,T_LE=col('#e3c898'),col('#b98f63')          # 家具的台面、腿
_K0=dict(LTW=LTW,TRK=TRK,DKW=DKW,LBR=LBR,RUST=RUST,MOS2=MOS2,MOS=MOS);PAL=dict(LTW=T_TO,TRK=T_LE,DKW=T_LE*.92,LBR=T_TO*.97);globals().update(PAL);FLC[:]=[T_FL,T_FL*.975,T_FL*1.02]
def tceil(m,x0,x1,z0,z1,h,w=.30):          # 刷白的木板天花：缝只深一点点
    m.quad([(x0,h+.004,z0),(x1,h+.004,z0),(x1,h+.004,z1),(x0,h+.004,z1)],T_CE*.90,0.,(0,-1,0));n=round((x1-x0)/w)
    for i in range(n):a,b=x0+(x1-x0)*i/n+.004,x0+(x1-x0)*(i+1)/n-.004;m.quad([(a,h,z0),(b,h,z0),(b,h,z1),(a,h,z1)],T_CE*rng.uniform(.992,1.008),0.,(0,-1,0))
def tjoist(m,x0,x1,z0,z1,h,st=1.9,r=.075):
    n=round((x1-x0)/st)
    for i in range(1,n):x=x0+(x1-x0)*i/n;m.tube([(x,h-r*.7,z0),(x,h-r*.7,z1)],r,T_BE,0.,12,False)
def tpost(m,n0):          # 柱子：一种颜色，比墙深，比家具沉
    for _q in range(n0,len(m.v)):
        _c=np.asarray(m.c[_q],float);_w=(_c[...,0]-_c[...,2])>.12;m.c[_q]=np.where(_w[...,None],T_PO*(_c.mean(-1,keepdims=True)/max(1e-6,_c[_w].mean() if _w.any() else 1.))**.35,_c)
def skirt_(m,cx,zf,S):
    global TRK,DKW
    TRK=DKW=T_WA*.90;skirtb(m,cx,zf,S);globals().update(PAL)
T_PA=col('#ddd0b2')          # 隔墙：比圆木墙再浅一点
# ================= 候车大厅 =================
cx_,zf_=hc,HZ1;hm=mesh('hin');hf=mesh('hallf');hp=mesh('hallpl','leaf');G=lambda u,v,h=0.,a=0.,m=hf:Loc((hc+u,FG+.015+h,HZ1-v),a,m);YF=FG+.015
IN=.135;U0,U1,V0,V1=-12+IN,12-IN,IN,10-IN
# 地面：门口一块圆木片，其余宽木板
ex0,ex1,ev1=-2.3,2.3,2.35
planks(hm,hc-7.14,hc+ex0-.12,HZ0+.1,HZ1+.02,YF);planks(hm,hc+ex1+.12,hc+9.04,HZ0+.1,HZ1+.02,YF);planks(hm,hc+ex0-.12,hc+ex1+.12,HZ0+.1,HZ1-ev1-.12,YF)
rounds(hm,hc+ex0,hc+ex1,HZ1-ev1,HZ1+.05,YF)
for a,b in(((ex0-.06,0),(ex0-.06,ev1+.12)),((ex1+.06,0),(ex1+.06,ev1+.12)),((ex0,ev1+.06),(ex1,ev1+.06))):hm.beam((hc+a[0],YF-.02,HZ1-a[1]),(hc+b[0],YF-.02,HZ1-b[1]),.12,.05,DKW*1.1,1.,.006)
planks(hm,hc-11.95,hc-7.14,HZ1-4.86,HZ1+.02,YF);planks(hm,hc-11.95,hc-7.14,HZ1-6.14,HZ1-4.86,YF);planks(hm,hc+9.04,hc+11.95,HZ0+.1,HZ1+.02,YF)
hm.quad([(hc-11.95,YF-.012,HZ0+.1),(hc-7.14,YF-.012,HZ0+.1),(hc-7.14,YF-.012,HZ1-6.14),(hc-11.95,YF-.012,HZ1-6.14)],col('#8c9588'),.3,UP)          # 砖缝下面垫一层
for i in range(16):          # 洗手间：青石板
    for j in range(12):
        x0=hc-11.95+.3*i;z0=HZ0+.1+.32*j;x1,z1=min(x0+.3,hc-7.14),min(z0+.32,HZ1-6.14)
        if x1-x0>.02 and z1-z0>.02:hm.box((x1-x0-.006,.03,z1-z0-.006),((x0+x1)/2,YF-.015,(z0+z1)/2),vary(col('#a9b3a2'),.04),.3,.003,None,0,('-y',))
tceil(hm,HX0+.05,HX1-.05,HZ0+.05,HZ1-.05,FG+2.98)
tjoist(hm,hc-7.1,hc+9.,HZ0+.1,HZ1-.1,FG+2.98,1.6);tjoist(hm,hc-11.9,hc-7.14,HZ0+.1,HZ1-.1,FG+2.98,1.6);tjoist(hm,hc+9.04,hc+11.9,HZ0+.1,HZ1-.1,FG+2.98,1.5)
TV=(4.01,7.2)
_n0=len(hm.v)
for v in TV:log(hm,(hc-7.08,FG+2.74,HZ1-v),(hc+8.98,FG+2.74,HZ1-v),.125,T_PO,14,False)          # 横梁跟柱子一个颜色
for v in TV:
    for u in(-2.05,2.05,6.4):trunk(hm,hc+u,HZ1-v,YF,FG+2.64,.155,1.0,int(v*3+u*7)%50+2,True,(1,1,0,0),(.62,.62),(-.0,-.0,0,0))
tpost(hm,_n0)
# 踢脚板：四面圆木墙下面
skirt_(hm,hc,HZ1,[((U0,V0),(-1.35,V0),(0,1)),((1.35,V0),(U1,V0),(0,1)),((U0,V1),(U1,V1),(0,-1)),((U0,V0),(U0,V1),(1,0)),((U1,V0),(U1,V1),(-1,0))])
# 隔墙
TWN=(1.05,2.75,.98,2.15)          # 售票窗：v 从 1.05 到 2.75
parti(hm,hc,HZ1,-7.2,V0,-7.08,4.92,[(4.92-TWN[1],4.92-TWN[0],TWN[2],TWN[3])],T_PA)
parti(hm,hc,HZ1,U0,4.8,-7.2,4.92,[(-10.9-U0,-9.95-U0,0.,2.13)],T_PA);parti(hm,hc,HZ1,U0,6.08,-7.2,6.2,(),T_PA)
parti(hm,hc,HZ1,-7.2,6.08,-7.08,V1,[(V1-7.5,V1-6.5,0.,2.13)],T_PA);parti(hm,hc,HZ1,8.98,4.43,9.1,V1,[(V1-5.65,V1-4.65,0.,2.13)],T_PA);parti(hm,hc,HZ1,9.1,4.43,U1,4.55,(),T_PA)
idoor2(hm,(hc-10.9,YF,HZ1-4.86),0,.95);idoor2(hm,(hc+9.04,YF,HZ1-4.65),90,1.0);idoor2(hm,(hc-7.14,YF,HZ1-7.5),90+180,1.0,op=-0) if 0 else idoor2(hm,(hc-7.14,YF,HZ1-6.5),90,1.0,op=92)
def cpost(m,cx,zf,u,v,w=.20,H=2.98):m.box((w,H,w),(cx+u,FG+H/2,zf-v),DKW*1.12,1.,.014,None,1)          # 隔墙转角的木柱
for u,v in((-7.14,6.14),(9.04,4.49)):cpost(hm,hc,HZ1,u,v)
# 石壁炉：正好在屋顶那支烟囱底下
fm=mesh('hin');fx=hc-7.08;fz0,fz1=HZ1-4.90,HZ1-3.12;Rk=np.random.RandomState(8)
hv0,hv1,hh=fz0+.42,fz1-.42,.92          # 炉口
def stones_face(ax,q,a0,a1,h0,h1,out,hole=None):
    h=h0
    while h<h1-.02:
        t=min(Rk.uniform(.17,.27),h1-h);t=h1-h if h1-h-t<.10 else t;a=a0
        while a<a1-.01:
            w=min(Rk.uniform(.22,.46),a1-a);w=a1-a if a1-a-w<.14 else w;seg=[(a,a+w)]
            if hole and h<hole[2]-.02:seg=[(x,y) for x,y in((a,min(a+w,hole[0])),(max(a,hole[1]),a+w)) if y-x>.05]
            for x,y in seg:
                c=vary([SG,SG2,SG*.97,col('#c6bfa4')][Rk.randint(4)],.04);d=Rk.uniform(.0,.018)
                if ax=='x':fm.box((.10,t-.016,y-x-.016),(q+out*(d-.03),h+t/2,(x+y)/2),c,.2,.022)
                else:fm.box((y-x-.016,t-.016,.10),((x+y)/2,h+t/2,q+out*(d-.03)),c,.2,.022)
            a+=w
        h+=t
fxx=fx+.47
fm.box((.42,2.98,fz1-fz0-.10),(fxx-.61,FG+1.49,(fz0+fz1)/2),SG2*.72,.2,.02)
for a,b,c,d in((fz0+.05,hv0,0.,2.98),(hv1,fz1-.05,0.,2.98),(hv0,hv1,hh,2.98)):fm.box((.40,d-c,b-a),(fxx-.245,FG+(c+d)/2,(a+b)/2),SG2*.80,.2,.0)
stones_face('x',fxx,fz0,fz1,YF,FG+2.98,1,(hv0,hv1,YF+hh+.02));stones_face('z',fz1,fx,fxx,YF,FG+2.98,1);stones_face('z',fz0,fx,fxx,YF,FG+2.98,-1)
fm.box((.12,.24,hv1-hv0+.36),(fxx+.01,YF+hh+.13,(hv0+hv1)/2),SG*1.04,.2,.03)          # 过梁石
hb=mesh('hallf');fi=fxx-.375
for a,b,n in(((fi,hv0),(fi,hv1),(1,0,0)),((fi,hv0),(fxx,hv0),(0,0,1)),((fxx,hv1),(fi,hv1),(0,0,-1))):fm.quad([(a[0],YF,a[1]),(b[0],YF,b[1]),(b[0],YF+hh,b[1]),(a[0],YF+hh,a[1])],col('#5d544c'),.2,n)
fm.quad([(fi,YF+.07,hv0),(fxx,YF+.07,hv0),(fxx,YF+.07,hv1),(fi,YF+.07,hv1)],col('#6b6056'),.2,UP);fm.quad([(fi,YF+hh,hv0),(fxx,YF+hh,hv0),(fxx,YF+hh,hv1),(fi,YF+hh,hv1)],col('#4a443f'),.2,(0,-1,0))
fm.box((.62,.07,1.95),(fxx+.27,YF+.035,(fz0+fz1)/2),SG*1.02,.2,.02)
f=Loc((fxx-.20,YF+.07,(hv0+hv1)/2),90,hb)          # 柴架和火
for e in(-1,1):f.tb([(e*.26,0,.16),(e*.26,.26,.16)],.014,IRN,0.,8);f.tb([(e*.26,.10,-.14),(e*.26,.10,.16)],.014,IRN,0.,8);f.lt([(0,0),(.026,.0),(.03,.02),(0,.045)],e*.26,.26,.16,BRS,0.,10)
for a,b,r in(((-.36,.15,.06),(.35,.16,.02),.055),((-.34,.15,-.08),(.36,.15,-.05),.06),((-.24,.25,.0),(.28,.27,-.04),.05)):log(hb,f.p(*a),f.p(*b),r,TRK*.72,10)
gl=mesh('glow3','paper')
for x,z,h,w,c in((-.16,.03,.34,.10,'#ff9a42'),(.02,.0,.46,.13,'#ffad4e'),(.19,.02,.30,.09,'#ff9a42'),(.0,.05,.28,.075,'#ffe08a'),(-.12,.07,.19,.05,'#ffe08a'),(.15,.07,.17,.05,'#ffe08a')):gl.lathe([(0,0),(w*.75,.03),(w,h*.28),(w*.62,h*.58),(w*.22,h*.84),(0,h)],f.p(x,.16,z),col(c),0.,10)
f=Loc((fxx,YF,(fz0+fz1)/2),90,hb);log(hb,f.p(-1.04,1.42,.07),f.p(1.04,1.42,.07),.115,TRK*1.05,16);[f.tb([(e*.72,1.05,.02),(e*.72,1.24,.10),(e*.72,1.33,.16)],[.05,.055,.06],TRK*.95,1.,10) for e in(-1,1)]
f.bx(-1.02,1.02,1.50,1.535,-.02,.20,LTW,1.,.010)
lanternx(f,-.80,1.535,.10,1.1);lanternx(f,.80,1.535,.10,1.1);jar(f,-.52,1.535,.09,.055,.17,col('#8fa8ae'));jar(f,.55,1.535,.09,.05,.14,CRM)
mp_=mesh('hallpl','leaf');fern(mp_,f.p(-.28,1.56,.08),.20,7);f.lt([(0,0),(.06,0),(.075,.07),(.065,.07),(0,.05)],-.28,1.535,.08,RUST,0.,14);f.lt([(0,0),(.03,0),(.035,.06),(.018,.10),(.02,.12),(0,.11)],.28,1.535,.08,col('#7d9a6a'),0.,12)
_T=T_;T_=hb;clockface(f.p(0,2.16,.04),(1,0,0),.27,.055);T_=_T
# 柴堆和火钳
f=Loc((fx+.10,YF,HZ1-5.06),90,hb) if 0 else Loc((fxx+.36,YF,fz1+.30),0,hb)
for j in range(4):
    for i in range(4-j%2):x=-.25+.15*i+.075*(j%2);log(hb,f.p(x-.14,.075+.125*j,-.19),f.p(x-.14,.075+.125*j,.19),.066,vary(TRK,.08),9)
for e in(-.44,.28):f.tb([(e,0,0),(e,.62,0)],.02,IRN,0.,8)
# 售票窗：台面中间那一段磨浅了；对着大厅，也就是朝右
TC=-(TWN[0]+TWN[1])/2;f=Loc((hc-7.08,YF,HZ1+TC),90,hf);tw=TWN[1]-TWN[0];c0,c1=TWN[2],TWN[3];hcL=mesh('hallf_clear','clear')
f.bx(-tw/2-.22,tw/2+.22,c0-.07,c0,-.30,.34,LTW*1.02,1.,.022)
for x,w,k in((0,.62,.90),(0,.48,.96),(0,.30,1.02)):f.bx(x-w/2,x+w/2,c0+.000,c0+.0012+.0006*k,.02,.33,np.clip(col('#e9cfa0')*k*1.02,0,1),1.,0.)          # 磨浅的地方
n=round((tw+.3)/.17)
for i in range(n):x=-tw/2-.15+(tw+.3)*i/n;f.bx(x+.003,x+(tw+.3)/n-.003,.14,c0-.07,.03,.06,vary(DGR,.05),1.,.006,1)
for e in(-1,1):f.tb([(e*(tw/2+.17),0,.08),(e*(tw/2+.17),c1+.38,.08)],.075,vary(TRK),1.,12);f.tb([(e*(tw/2-.05),c0-.40,.05),(e*(tw/2-.05),c0-.14,.17),(e*(tw/2-.05),c0-.07,.28)],[.03,.035,.04],TRK,1.,8)
f.bx(-tw/2-.1,tw/2+.1,c1+.03,c1+.30,.02,.10,CRM,0.,.014);f.tb([(-tw/2-.30,c1+.33,.09),(tw/2+.30,c1+.33,.09)],.05,TRK*1.04,1.,10);shingles(hf,f.p(-tw/2-.34,c1+.38,.36),f.p(tw/2+.34,c1+.38,.36),unit(f.d(0,.20,-.34)),.42,.25,.13,.15);f.bx(-tw/2-.34,tw/2+.34,c1+.345,c1+.385,.31,.37,DKW,1.,.008)
hcL.quad([f.p(-tw/2,c0+.14,-.02),f.p(tw/2,c0+.14,-.02),f.p(tw/2,c1,-.02),f.p(-tw/2,c1,-.02)],CLR,0.,f.d(0,0,1))
for x in(-tw/2+.02,0,tw/2-.02):f.bx(x-.022,x+.022,c0,c1,-.05,.02,DKW*1.1,1.,.006)
f.bx(-tw/2,tw/2,c0+.12,c0+.155,-.045,.015,BRS,0.,.005)
for x in(-tw/4,tw/4):
    f.tb([(x+.095*math.cos(t),c0+.58+.095*math.sin(t),-.01) for t in np.linspace(0,2*PI,25)],.010,BRS,0.,6,False);[f.bx(x-.065,x+.065,c0+.58+q-.005,c0+.58+q+.005,-.018,-.006,BRS,0.,0.) for q in(-.045,0,.045)]
f.lt([(0,0),(.045,.0),(.05,.012),(.035,.035),(.012,.05),(.012,.062),(0,.064)],.58,c0,.20,BRS,0.,14)          # 按铃
f.bx(-.78,-.56,c0,c0+.012,.10,.26,DGR,0.,.004);[f.bx(-.76,-.58,c0+.012+.002*i,c0+.014+.002*i,.115,.245,CRM if i%2 else MOS2,0.,0.) for i in range(6)]
SIGN3=[['售票',*[round(float(q),3) for q in f.p(0,c1+.165,.104)],'x',.17]]
# 翻牌时刻表、路线图、画
TBV=V1-.02;f=G(4.35,TBV,1.72,0);flapboard(f,2.6,1.36);SIGN3.append(['时刻表   Departures',*[round(float(q),3) for q in f.p(0,.85,.206)],'z',.17])
f=G(0,TBV,1.62,0,hf);w,h=2.3,1.25          # 路线图：森林在中间，两条线
for i in range(12):
    for j in range(7):x0,x1,y0,y1=-w/2+w*i/12,-w/2+w*(i+1)/12,-h/2+h*j/7,-h/2+h*(j+1)/7;f.flat([(x0,y0,.015),(x1,y0,.015),(x1,y1,.015),(x0,y1,.015)],col('#f6efdd'))
for e in(-1,1):f.tb([(e*(w/2+.03),-h/2-.12,.03),(e*(w/2+.03),h/2+.12,.02)],.038,TRK,1.,10);f.tb([(-w/2-.14,e*(h/2+.02),.035),(w/2+.14,e*(h/2+.02),.022)],.036,TRK*1.05,1.,10)
for x,y,s in((-.85,-.48,.34),(-.62,-.52,.26),(.80,.16,.30),(.62,.12,.24),(-.15,-.55,.22),(.95,-.5,.3)):pine(f,x,y,.016,s,MOS2,col('#b99a72'))
for c,P in((col('#5c9d6c'),[(-1.0,.28),(-.62,.30),(-.30,.10),(0.,.0),(.42,-.03),(.75,-.26),(1.05,-.30)]),(col('#d98a4e'),[(-1.02,-.20),(-.55,-.16),(-.22,-.06),(0.,.0),(.28,.24),(.66,.38),(1.02,.36)])):
    for (a,b),(d,e) in zip(P,P[1:]):hf.beam(f.p(a,b,.024),f.p(d,e,.024),.036,.006,c,0.,0.,up=f.d(0,0,1))
    for a,b in P:
        for r_,q_,k_ in((.045 if a else .085,.029,c if a else col('#c4503f')),(.026 if a else .05,.031,WHITE)):f.flat([(a+r_*math.cos(t),b+r_*math.sin(t),q_) for t in np.linspace(0,2*PI,17)[:-1]],k_)
SIGN3.append(['线路图',*[round(float(q),3) for q in f.p(0,h/2-.14,.021)],'z',.11])
for u,k in((6.65,0),(7.95,1)):pict(G(u,TBV,1.68,0),.95,1.15,k)
pict(Loc((hc+8.98-.055,YF+1.68,HZ1-7.9),-90,hf),1.5,1.05,3)
pict(Loc((hc+U1-.02,YF+1.7,HZ1-4.05),-90,hf),.7,.55,2) if 0 else None
# 茶柜、寄物柜、秤、蕨台、窗边长凳
f=G(-2.55,TBV,0,0);shelf(f,1.5,2.02,.42,(.10,.86,1.22,1.56));[f.bx(e*.37-.35,e*.37+.35,.13,.80,.39,.425,vary(DGR,.03),1.,.012,1) or f.lt([(0,0),(.018,0),(0,.03)],e*.06,.5,.43,BRS,0.,8) for e in(-1,1)];f.bx(-.80,.80,.82,.87,-.0,.52,LTW*1.03,1.,.018)
for i in range(6):jar(f,-.6+.24*i,1.225,.18,.075,.24,[MOS,CRM,RUST,col('#8fa8ae'),MOS2,col('#d9a860')][i]);jar(f,-.6+.24*i,1.565,.18,.066,.20,[col('#d9a860'),MOS2,CRM,MOS,RUST,CRM][i])
for i in range(5):cup(f,-.58+.13*i,.872,.14,[CRM,MOS2,CRM,RUST,CRM][i]);
teapot(f,.18,.872,.28);teapot(f,.50,.872,.26,RUST,.9);basket(f,-.42,.872,.33,.13,.08,handle=False);[f.lt([(0,0),(.03,.01),(.034,.03),(0,.045)],-.42+.06*math.cos(t),.925,.33+.06*math.sin(t),col('#c98f5a'),1.,8) for t in np.arange(5)*1.25]
SIGN3.append(['松针茶 自取',*[round(float(q),3) for q in f.p(0,1.93,.424)],'z',.10]);f.bx(-.45,.45,1.86,2.0,.40,.422,CRM,0.,.006)
lockers(G(-4.75,TBV,0,0));wscale(G(-6.55,8.75,0,90))
f=G(6.0,.55,0,0);log(hf,f.p(-.78,.50,0),f.p(.78,.50,0),.0001,TRK,4,False) if 0 else None
def trough(f,w,hp_,ferns=5):          # 掏空的半截圆木，种蕨
    A=np.linspace(-PI*.02,-PI*.98,13);P=lambda r,x:[f.p(x,.62+r*math.sin(t),r*math.cos(t)) for t in A];nn=[f.d(0,math.sin(t),math.cos(t)) for t in A];f.m.strip([P(.30,-w/2),P(.30,w/2)],TRK,1.,[nn,nn])
    for e in(-1,1):f.flat([(e*w/2,.62+.30*math.sin(t),e*.30*math.cos(t)*-1) for t in A],LTW*.95,(e,0,0),1.);[f.tb([(e*(w/2-.22),.44,0),(e*(w/2-.22),.18,z*.55),(e*(w/2-.22),0,z)],[.05,.042,.04],TRK*.92,1.,8) for z in(-.26,.26)]
    f.flat([(-w/2,.58,.28),(w/2,.58,.28),(w/2,.58,-.28),(-w/2,.58,-.28)],col('#6f5a44'),(0,1,0),.2);[f.tb([(-w/2,.62,z*.285),(w/2,.62,z*.285)],.022,TRK*1.1,1.,8) for z in(-1,1)]
    for i in range(ferns):x=-w/2+w*(i+.5)/ferns;fern(hp_,f.p(x,.60,.06*(-1)**i),.34,9);leafblob(hp_,f.p(x+.1,.63,.12*(-1)**(i+1)),(.13,.06,.10),60,.035,[MOSS,MOS,MOS2])
trough(f,1.5,hp)
def winseat(f,w,cu=MOS2):
    f.bx(-w/2,w/2,.36,.40,0,.44,LTW,1.,.014);[f.tb([(e*(w/2-.12),0,z),(e*(w/2-.12),.36,z)],.035,TRK,1.,8) for e in(-1,1) for z in(.08,.36)];cushion(f,-w/2+.03,w/2-.03,.40,.02,.42,cu);[f.bx(x-.17,x+.17,.47,.78,.04,.14,c,.2,.05) for x,c in((-w*.32,RUST),(w*.30,CRM))]
winseat(G(-4.6,V0+.06,0,180),1.5)
# 背靠背的长椅四张
for u in(-3.95,4.15):
    for v in(3.3+.0,6.35) if u<0 else (2.95,6.35):settle(G(u,v,0,0),2.3)
def rug(f,a,b,C):          # 编出来的椭圆地毯，一圈一圈。C='a'：米色一片，外面一圈绿，里面一圈浅绿
    if C in('a','b'):A_,B_=(MOS,MOS2*1.05) if C=='a' else (RUST,MOS2);C=[CRM*.95 if i not in(1,2,7) else (A_ if i<3 else B_) for i in range(13,0,-1)];C=C[1:]+C[:1];n=13
    else:n=len(C)*3
    for i in range(n,0,-1):
        q=i/n;P=[(a*q*math.cos(t) if 0 else (a-b)*math.copysign(1,math.cos(t))*(1 if abs(math.cos(t))>1e-6 else 0)+b*q*math.cos(t),.008+.0011*(n-i),b*q*math.sin(t)) for t in np.r_[np.linspace(-PI/2,PI/2,15)+1e-4*0,np.linspace(PI/2,PI*1.5,15)]]
        f.flat([(x if 0 else x,y,z) for x,y,z in P][::-1],vary(C[i%len(C)],.03),(0,1,0),.2)
        f.tb(P+[P[0]],.008,C[i%len(C)]*.93,.2,5,False)
rug(G(-3.95,4.83),1.45,.62,'b');rug(G(4.15,4.72),1.45,.60,'b')
# 伞桶、小桌上的报纸、植物
f=G(1.75,.45,0,0);f.lt([(0,0),(.13,0),(.15,.45),(.13,.45),(.12,.1),(0,.08)],0,0,0,DKW*1.15,1.,16);[f.tb([(.05*math.cos(t),.1,.05*math.sin(t)),(.09*math.cos(t),.78,.09*math.sin(t)),(.10*math.cos(t),.86,.10*math.sin(t)),(.13*math.cos(t+.5),.87,.13*math.sin(t+.5))],[.03,.022,.012,.012],c,0.,8) for t,c in((.3,MOS),(2.2,RUST),(4.3,col('#8fa8ae')))]
for u,v in((-6.75,.55),(8.55,.6),(8.5,9.35)):
    f=G(u,v,0,0);tb0=[(0,0),(.20,0),(.23,.2),(.235,.36),(.21,.36),(.20,.30),(0,.30)];f.lt(tb0,0,0,0,vary(DKW*1.15),1.,16);[f.lt([(.215,h_),(.232,h_),(.235,h_+.03),(.22,h_+.03)],0,0,0,IRN,0.,16) for h_ in(.08,.26)];fern(hp,f.p(0,.33,0),.45,11);fern(hp,f.p(0,.38,0),.30,8)
for u,v in((-4,3.3),(-4,7.9),(0,5.1),(4.2,3.3),(4.2,7.9),(7.7,5.2)):hang('hin',0,u,v if v!=3.3 else 4.75,hc,HZ1) if 0 else None
for u,v in((-4.6,1.75),(-4.6,5.0),(-4.0,8.1),(0,5.0),(0,8.3),(4.3,1.5),(4.3,4.8),(4.3,8.1),(7.7,5.1),(7.6,1.7)):hang('hin',0,u,v,hc,HZ1,2.30,2.95)
hang('hin',0,-9.4,2.5,hc,HZ1,2.30,2.95);hang('hin',0,-9.4,5.5,hc,HZ1,2.42,2.95,.9);hang('hin',0,-9.0,8.0,hc,HZ1,2.30,2.95);hang('hin',0,10.5,2.4,hc,HZ1,2.30,2.95);hang('hin',0,9.75,6.6,hc,HZ1,2.30,2.95)
# ---- 大厅右前角：安静看书的角落（9.1 到 11.9 那块，楼梯间前面）
f=G(11.35,2.35,0,-90);settle(f,2.3,False,RUST);rtb=G(9.95,2.35,0,0);rtable(rtb,.42,.55);books(rtb,-.22,.10,.55,.05,5,.2);cup(rtb,.18,.552,.12,MOS2)
f=G(10.5,4.40,0,0);shelf(f,2.0,1.85,.30,(.10,.48,.86,1.24,1.60));[books(f,-.93,-.1 if j%2 else .55,y,.24,j*7+1,.26) for j,y in enumerate((.10,.48,.86,1.24))];[books(f,.2,.93,y,.24,j+40,.25) for j,y in enumerate((.48,1.24))];[jar(f,x,1.60,.15,.05,.14,c) for x,c in((-.6,MOS),(-.35,CRM),(.5,RUST))];lanternx(f,.0,1.60,.15,1.,False);basket(f,.72,.10,.16,.12,.14);basket(f,.75,.86,.16,.12,.14)
pict(Loc((hc+U1-.03,YF+1.66,HZ1-.95),-90,hf),.55,.65,1) if 0 else None
# ---- 售票室
f=G(-9.35,V0+.10,0,180)
def desk(f,w=1.2,d=.58):
    f.bx(-w/2,w/2,.71,.76,0,d,LTW,1.,.014);f.bx(-w/2+.03,w/2-.03,.58,.71,.03,d-.05,LTW*.88,1.,.006)
    for e in(-1,1):[f.tb([(e*(w/2-.07),0,z),(e*(w/2-.07),.60,z)],[.032,.042],TRK,1.,8) for z in(.07,d-.07)];f.bx(e*w*.24-w*.19,e*w*.24+w*.19,.60,.69,d-.055,d-.035,LBR,1.,.006);f.lt([(0,0),(.016,.0),(0,.02)],e*w*.24,.64,d-.03,BRS,0.,8)
def chair(f,cu=MOS):
    f.bx(-.21,.21,.42,.455,-.20,.21,LTW,1.,.014);cushion(f,-.19,.19,.455,-.17,.19,cu,.04)
    for x in(-.18,.18):f.tb([(x,0,.17),(x,.42,.16)],.022,TRK,1.,8);f.tb([(x,0,-.20),(x,.45,-.18),(x,.92,-.24)],.022,TRK,1.,8)
    for h_ in(.62,.76,.90):f.tb([(-.18,h_,-.205-(h_-.6)*.1),(.18,h_,-.205-(h_-.6)*.1)],.018,LTW,1.,8)
desk(f);books(f,-.5,-.2,.76,.18,3,.22);lanternx(f,.42,.76,.16,1.2);f.bx(-.12,.18,.76,.766,.22,.44,CRM,0.,0.);cup(f,.30,.762,.40,RUST);chair(G(-9.35,1.15,0,0))
f=G(-9.0,4.79,0,0);shelf(f,1.5,2.05,.42,(.10,.50,.90,1.30,1.68));[books(f,-.7,.7,y,.34,j*3+9,.30) for j,y in enumerate((.50,.90,1.30))];[crate(f,x,.10,.22,.40,.28,.30) for x in(-.45,.02,.48)];[jar(f,x,1.68,.2,.06,.18,c) for x,c in((-.5,CRM),(0,MOS),(.45,RUST))]
f=Loc((hc-7.20,YF,HZ1+TC),-90,hf);f.bx(-1.0,1.0,.80,.85,.02,.55,LTW,1.,.014);[f.tb([(e*.92,0,.48),(e*.92,.80,.48)],.04,TRK,1.,8) for e in(-1,1)];chair(f.sub(0,0,1.0,180),RUST)
for k in range(9):f.bx(-.86+k*.2-.055,-.86+k*.2+.055,.85,.90+Rk.uniform(0,.09),.10,.24,[CRM,MOS2,RUST,col('#e8c987')][k%4],0.,.006)
f.bx(.55,.85,.85,1.06,.24,.46,DGR,0.,.02);f.bx(.58,.82,1.0,1.03,.46,.48,BRS,0.,.004)          # 售票机
f=G(U0+.04,3.0,0,90);trough(f.sub(0,0,.32),1.1,hp,4)
# ---- 洗手间：长木台三个盆、圆镜、两个隔间
f=Loc((hc-7.2-.02,YF,HZ1-8.75),-90,hf);f.bx(-.95,.95,.78,.84,0,.50,LTW,1.,.018);[f.tb([(e*.85,0,.42),(e*.85,.78,.42)],.045,TRK,1.,10) for e in(-1,1)];f.tb([(-.85,.25,.42),(.85,.25,.42)],.028,TRK,1.,8)
mg=mesh('hallf_mirror','glass')
for x in(-.60,0,.60):
    f.lt([(0,.02),(.06,.0),(.15,.05),(.185,.115),(.17,.12),(.13,.06),(0,.035)],x,.835,.26,CRM,0.,20);f.tb([(x,.84,.07),(x,1.06,.07),(x,1.10,.12),(x,1.06,.18)],.013,BRS,0.,8);[f.lt([(0,0),(.018,0),(.018,.03),(0,.035)],x+e*.10,.84,.07,BRS,0.,8) for e in(-1,1)]
    A=np.linspace(0,2*PI,29);mg.tri(np.concatenate([[f.p(x,1.55,.03),f.p(x+.21*math.cos(a),1.55+.21*math.sin(a),.03),f.p(x+.21*math.cos(b),1.55+.21*math.sin(b),.03)] for a,b in zip(A,A[1:])]),f.d(0,0,1),col('#cfdde0'),np.zeros((84,2)),0.);f.tb([(x+.225*math.cos(a),1.55+.225*math.sin(a),.03) for a in A],.030,TRK*1.05,1.,8,False)
def stall(f,w=1.2,d=1.55,op=0.):
    for e in(-1,1):f.bx(e*w/2-.02,e*w/2+.02,.12,2.05,0,d,vary(LBR,.03),1.,.008,1);f.tb([(e*w/2,0,d),(e*w/2,2.12,d)],.035,TRK,1.,8)
    f.tb([(-w/2,2.08,d),(w/2,2.08,d)],.032,TRK,1.,8);g=f.sub(-w/2+.05,0,d,op);dw=w-.10
    for i in range(5):g.bx(dw*i/5+.003,dw*(i+1)/5-.003,.14,1.98,-.015,.015,vary(DGR,.04),1.,.005,1)
    g.bx(.01,dw-.01,.40,.48,.015,.03,DGR*.9,1.,.005);g.bx(.01,dw-.01,1.65,1.73,.015,.03,DGR*.9,1.,.005);g.lt([(0,0),(.018,0),(0,.03)],dw-.07,1.05,.02,BRS,0.,8);pine(g,dw/2,1.05,.0165,.34,MOS2)
    f.bx(-.20,.20,.38,.80,.02,.20,WHITE,0.,.03);f.lt([(0,0),(.14,0),(.12,.15),(.17,.30),(.205,.39),(0,.39)],0,0,.42,WHITE,0.,18);f.lt([(0,0),(.205,0),(.20,.03),(0,.035)],0,.39,.42,LTW,1.,18)
for u in(-11.15,-9.85):stall(G(u,V1-.06,0,0),1.25)
f=G(-8.7,V1-.04,0,0);f.bx(-.3,.3,1.55,1.60,0,.14,LTW,1.,.008);[f.tb([(x,1.50,.04),(x,1.50,.11)],.014,BRS,0.,6) for x in(-.2,0,.2)];f.bx(-.28,-.12,.95,1.48,.06,.085,CRM,.2,.01);f.lt([(0,0),(.13,0),(.15,.32),(.14,.32),(0,.05)],.15,0,.2,LTW*.9,1.,14)
# ---- 楼梯间
m_=hf;ns_=16
for i in range(ns_):h_=3.18*(i+1)/ns_;z=HZ1-9.55+i*.275;m_.box((1.25,.05,.30),(hc+11.15,YF+h_-.025,z),vary(LTW*.95,.04),1.,.008);m_.box((1.25,3.18/ns_,.02),(hc+11.15,YF+h_-.05-.08,z-.14),LTW*.8,1.,.003)
for x in(hc+10.52,hc+11.78):m_.beam((x,YF+.05,HZ1-9.70),(x,YF+3.10,HZ1-5.25),.06,.30,DKW*1.1,1.,.008)
m_.tube([(hc+10.52,YF+1.05,HZ1-9.6),(hc+10.52,YF+2.5,HZ1-7.4)],.03,LTW,1.,8);[m_.tube([(hc+10.52,YF+.15+.69*q,HZ1-9.6+q),(hc+10.52,YF+1.05+.66*q,HZ1-9.6+q)],.025,TRK,1.,8) for q in(0,.75,1.5,2.2)]
crate(G(9.7,9.2,0,0),0,0,0,.6,.45,.5);crate(G(9.7,9.2,0,0),.02,.45,0,.45,.35,.4,12)
# 楼上：还没有里面，先铺地板、天花和布帘
um=mesh('hin');um.quad([(HX0+.1,F2+.02,HZ0+.1),(HX1-.1,F2+.02,HZ0+.1),(HX1-.1,F2+.02,HZ1-.05),(HX0+.1,F2+.02,HZ1-.05)],col('#a5825a'),1.3+.2,UP,grain=(1,0,0));um.quad([(HX0,EVH-.05,HZ0),(HX1,EVH-.05,HZ0),(HX1,EVH-.05,HZ1),(HX0,EVH-.05,HZ1)],col('#d3ae80'),1.3+.2,(0,-1,0),grain=(0,0,1))
for a,b,o in(((HX0,14.6),(HX1,14.6),(0,1)),((HX0,14.4),(HX1,14.4),(0,-1))):um.quad([(a[0],F2,a[1]),(b[0],F2,b[1]),(b[0],EVH,b[1]),(a[0],EVH,a[1])],col('#bd9060'),1.3+.2,(0,0,o[1]),grain=(0,1,0))
# ---- 窗的里面
globals().update(_K0)
for k,(P,o,q,tg,up) in enumerate(WINL):
    casing(mesh(dict(h='hin',t='tin',l='lin_',s='sin_')[tg]),P,o,q)
    if tg=='h' and up and q[1]-q[0]>1:curtain(mesh('hallf'),P,o,q,CRM,1.6)
    elif tg=='h' and not up and q[1]-q[0]>1:curtain(mesh('hallf'),P,o,q,MOS2,.8)
    elif tg=='t':curtain(mesh('teaf'),P,o,q,col('#e9dcbf'),.8)
# ================= 茶屋 =================
globals().update(PAL)
tm=mesh('tin');tf=mesh('teaf');tp=mesh('teapl','leaf');tc,tz=9.1,22.2;T=lambda u,v,h=0.,a=0.,m=tf:Loc((tc+u,YF+h,tz-v),a,m);TU,TV0,TV1=7.2-IN,IN,13.2-IN
planks(tm,tc-7.15,tc+7.15,9.1,tz+.02,YF,[T_FL,T_FL*.975,T_FL*1.02],.26,3.4);tceil(tm,1.95,16.25,9.05,tz-.05,FG+2.98);tjoist(tm,1.95,16.25,9.1,tz-.1,FG+2.98)
for v in(4.6,8.8):log(tm,(2.,FG+2.74,tz-v),(16.2,FG+2.74,tz-v),.125,T_BE*.96,14,False)
_n0=len(tm.v)
for u,v in((-2.4,4.6),(2.4,4.6),(-2.4,8.8),(2.9,8.8)):trunk(tm,tc+u,tz-v,YF,FG+2.64,.15,1.0,int(v*3+u*7)%40+3,True,(1,1,0,0),(.6,.6),(0,0,0,0))
tpost(tm,_n0)
skirt_(tm,tc,tz,[((-TU,TV0),(-1.05,TV0),(0,1)),((1.05,TV0),(TU,TV0),(0,1)),((-TU,TV1),(TU,TV1),(0,-1)),((-TU,TV0),(-TU,TV1),(1,0)),((TU,TV0),(TU,TV1),(-1,0))])
parti(tm,tc,tz,3.38,9.6,3.5,TV1,[(TV1-10.95,TV1-10.0,0.,2.13)],col('#d6d8c2'));parti(tm,tc,tz,3.5,9.6,TU,9.72,(),col('#d6d8c2'));idoor2(tm,(tc+3.44,YF,tz-10.0),90,.95,c=col('#b98a4a'))
cpost(tm,tc,tz,3.44,9.66)
def teaset(f,y,n,r):
    teapot(f,0,y,.02);[(saucer(f,r*math.cos(t),y,r*math.sin(t)),cup(f,r*math.cos(t),y+.006,r*math.sin(t),[CRM,MOS2,RUST][i%3])) for i,t in enumerate(np.arange(n)*2*PI/n+.5)]
for u,v in((-4.3,2.9),(4.4,2.9)):
    f=T(u,v);rtable(f);teaset(f,.755,4,.42);[stump(f,1.03*math.cos(t),1.03*math.sin(t),.20,.42,MOS2) for i,t in enumerate(np.arange(4)*PI/2+.78)]
f=T(0.1,6.5);rtable(f,.60);teaset(f,.755,3,.34);[chair(f.sub(.95*math.sin(a),0,.95*math.cos(a),math.degrees(a)+180),c) for a,c in((.3,MOS2),(2.4,MOS2),(4.5,MOS2))]
f=T(-4.1,6.9);f.bx(-1.1,1.1,.70,.76,-.36,.36,LTW,1.,.02);[f.tb([(e*.85,0,z),(e*.80,.70,z*.8)],.045,TRK,1.,8) for e in(-1,1) for z in(-.28,.28)];[(log(tf,f.p(-1.0,.37,s*.72),f.p(1.0,.37,s*.72),.0001,LTW,4,False) if 0 else None,f.bx(-1.0,1.0,.38,.45,s*.72-.17,s*.72+.17,vary(LTW*1.03),1.,.02),[f.tb([(e*.75,0,s*.72+z),(e*.72,.39,s*.72+z*.7)],.032,TRK,1.,8) for e in(-1,1) for z in(-.12,.12)]) for s in(-1,1)];teaset(f.sub(-.5,0,0),.76,2,.2);basket(f,.5,.76,0,.16,.10,handle=False);[f.lt([(0,0),(.045,.01),(.05,.035),(.0,.06)],.5+.07*math.cos(t),.83,.07*math.sin(t),col('#d9a05c'),0.,10) for t in np.arange(4)*1.57]
def hood(f):          # 藤篷对坐椅：两边坐，上面编出来的篷
    for s in(-1,1):
        f.bx(-.62,.62,.34,.40,s*.95-.28,s*.95+.28,LTW,1.,.014);cushion(f,-.58,.58,.40,s*.95-.25,s*.95+.25,MOS);f.bx(-.58,.58,.47,.95,s*1.20-.045,s*1.20+.045,MOS2,.2,.04)
        for x in(-.62,.62):f.tb([(x,0,s*1.28),(x,1.2,s*1.28)],.035,TRK,1.,8);f.tb([(x,0,s*.70),(x,.36,s*.70)],.03,TRK,1.,8)
    A=np.linspace(0,PI,17);C=col('#c9a063')
    for x in np.linspace(-.62,.62,9):f.tb([(x,1.2+.62*math.sin(t),1.28*math.cos(t)) for t in A],.020 if abs(x)>.6 else .012,vary(C,.04),1.,6,False)
    for t in np.linspace(0,PI,27):f.tb([(-.62,1.2+.628*math.sin(t),1.29*math.cos(t)),(.62,1.2+.628*math.sin(t),1.29*math.cos(t))],.011,vary(C*.93,.04),1.,6,False)
    f.bx(-.42,.42,.66,.71,-.36,.36,LTW,1.,.016);f.tb([(0,0,0),(0,.66,0)],.06,TRK,1.,10);f.lt([(0,0),(.22,0),(.18,.05),(.06,.08)],0,0,0,TRK*.95,1.,16);teaset(f,.71,2,.24)
hood(T(5.9,6.6,0,0))
f=T(.1,9.9);f.bx(-.75,.75,.30,.36,-.45,.45,LTW,1.,.02);[f.tb([(e*.6,0,z),(e*.6,.30,z)],.05,TRK,1.,8) for e in(-1,1) for z in(-.33,.33)];teaset(f,.36,3,.28);[(f.bx(x-.24,x+.24,.0,.05,z-.24,z+.24,c,.2,.02),[f.bx(x-.24,x+.24,.05,.052,z-.2+.1*i,z-.17+.1*i,c*.85,.2,0.) for i in range(5)]) for x,z,c in((-.45,-.80,RUST),(.45,-.80,MOS),(-.45,.80,MOS2),(.45,.80,RUST))] if 0 else None
[f.bx(x-.24,x+.24,.0,.06,z-.22,z+.22,c,.2,.025) for x,z,c in((-1.12,0,MOS2),(1.12,0,MOS2),(0,.78,MOS2))]
f=T(-.5,11.45);counter(f,1.9,.62,1.02,col('#c9975e'));teapot(f,-.55,1.02,0,col('#7d9a6a'),1.25);[cup(f,-.15+.13*(i%3),1.02+.0*i,-.1+.12*(i//3)) for i in range(6)];f.lt([(0,0),(.16,0),(.17,.02),(.02,.03)],.58,1.02,.02,LTW,1.,18);f.lt([(0,0),(.11,.0),(.11,.07),(0,.09)],.58,1.045,.02,col('#c98f5a'),0.,18);f.bx(.22,.40,1.02,1.20,-.2,-.06,DGR,0.,.01)
f=T(-.3,TV1-.04);shelf(f,2.2,2.1,.42,(.10,.50,.90,1.30,1.70))
for j,y in enumerate((.50,.90,1.30,1.70)):
    for i in range(8):jar(f,-.95+.27*i,y,.2,.075-.008*(j%2),.24-.03*(j%2),[CRM,MOS2,CRM,CRM*.94,MOS2,CRM,CRM*.94,MOS][(i+j*3)%8])
[basket(f,x,.10,.2,.15,.22) for x in(-.7,-.25,.25,.7)]
def kiln(f,top):          # 泥炉：圆鼓鼓的抹泥炉子，木柴口、烟道
    C=col('#cf8a64');f.lt([(0,0),(.82,0),(.84,.10),(.80,.14),(.78,.50),(.72,.82),(.55,1.10),(.34,1.26),(.24,1.34)],0,0,.62,C,.2,30);f.lt([(0,0),(.86,0),(.86,.10),(.80,.12)],0,0,.62,SG,.2,24);f.tb([(0,1.28,.62),(0,top,.62)],.20,C*.97,.2,18);f.lt([(.20,0),(.27,.0),(.27,.07),(.20,.08)],0,1.36,.62,RUST,0.,20)
    A=np.linspace(0,PI,13);f.flat([(.24*math.cos(t),.40+.24*math.sin(t),1.405) for t in A]+[(-.24,.22,1.405),(.24,.22,1.405)],col('#4f443c'));P=[(.25,.20,1.41)]+[(.25*math.cos(t),.40+.25*math.sin(t),1.41) for t in A]+[(-.25,.20,1.41)];f.tb(P,.045,SG2,.2,10);f.bx(-.33,.33,.13,.20,1.28,1.60,SG,.2,.02)
    for x,h,w,c in((-.08,.20,.06,'#ff9a42'),(.06,.25,.07,'#ffad4e'),(0,.14,.04,'#ffe08a')):mesh('glow3','paper').lathe([(0,0),(w*.8,.02),(w,h*.3),(w*.4,h*.7),(0,h)],f.p(x,.23,1.42),col(c),0.,10)
    for i in range(7):t=i*PI/3.5;f.lt([(0,-.03),(.03,0),(0,.03)],.795*math.sin(t),.62,.62+.795*math.cos(t),RUST,0.,4) if 0 else None
kiln(T(-4.6,TV1-.02),2.98);f=T(-6.3,12.5,0,0)
for j in range(5):
    for i in range(4-j%2):x=-.22+.15*i+.075*(j%2);log(tf,f.p(x,.07+.125*j,-.2),f.p(x,.07+.125*j,.2),.066,vary(TRK,.08),9)
winseat(T(-5.95,TV0+.05,0,180),1.6,RUST) if 0 else winseat(T(0-2.0,TV0+.05,0,180),1.2,MOS2)
def moss(f,hp_):          # 苔藓景台：石头、苔、小松树、一弯小水
    f.bx(-.90,.90,.50,.68,-.55,.55,vary(TRK*1.05),1.,.03);f.bx(-.84,.84,.66,.685,-.49,.49,col('#6f5a44'),.2,0.);[f.tb([(e*.7,0,z),(e*.7,.52,z)],.055,TRK,1.,10) for e in(-1,1) for z in(-.4,.4)]
    for i in range(26):x,z=Rk.uniform(-.75,.75),Rk.uniform(-.42,.42);leafblob(hp_,f.p(x,.69,z),(.15,.055,.13),70,.030,[MOSS,MOS,MOS2])
    for x,z,r in((-.45,.1,.11),(.35,-.15,.14),(.50,-.02,.08),(-.1,-.25,.07)):f.lt([(0,0),(r,0),(r*.95,r*.5),(r*.55,r*.9),(0,r)],x,.68,z,vary(SG,.05),.2,9)
    for x,z,s in((-.60,-.20,.42),(-.30,-.32,.30),(.65,.20,.36),(.10,.05,.26)):
        f.tb([(x,.68,z),(x,.68+s*.9,z)],[.014,.005],DKW,1.,6)
        for j in range(4):r=s*(.30-.06*j);f.lt([(0,s*.05),(r,0),(r*.5,s*.16),(0,s*.24)],x,.70+s*(.18+.18*j),z,DGR*(1+.07*j),0.,9)
moss(T(-5.35,9.6,0,90),tp)
trough(T(6.55,3.2,0,-90),1.3,tp,4) if 0 else trough(T(6.6,.75,0,0),.9,tp,3)
# 小厨房
f=T(5.6,TV1-.04);counter(f.sub(0,0,.32),2.2,.6,.90);f.bx(-.5,.0,.905,.93,.12,.5,IRN,0.,.01);f.lt([(0,0),(.12,0),(.13,.12),(.125,.14),(0,.13)],-.25,.93,.3,RUST,0.,18);f.lt([(0,.0),(.15,.0),(.19,.01),(.17,.012),(0,.006)],.5,.905,.32,CRM,0.,18);shelf(f.sub(0,1.45,0),2.,.62,.28,(.04,.34),top=False);[jar(f,-.85+.24*i,1.49,.14,.06,.18,[CRM,MOS,RUST][i%3]) for i in range(8)];[cup(f,-.85+.2*i,1.79,.14,[CRM,MOS2,RUST][i%3]) for i in range(9)]
for x in(-1.,0,1.):pass
for u,v in((-4.3,2.9),(4.4,2.9),(0.1,6.5),(-4.1,6.9),(5.9,6.6),(.1,9.9),(-.5,11.45),(5.4,11.4)):hang('tin',0,u,v,tc,tz,2.25 if v!=6.6 else 2.42,2.95,1.25 if v!=6.6 else .9)
pict(Loc((tc+3.38-.055,YF+1.7,10.1),-90,tf),.9,1.1,2)          # 挂在柜台旁边那面白墙上，不挡窗
pict(Loc((tc+5.3,YF+1.7,tz-9.55),0,tf),1.5,1.0,0)
# ================= 行李房 =================
lm_=mesh('lin_');lf=mesh('lugf');lc,lz=25.15,18.5;K=lambda u,v,h=0.,a=0.,m=lf:Loc((lc+u,YF+h,lz-v),a,m);LU,LV0,LV1=8.25-IN,IN,9-IN
paving(lm_,lc-8.2,lc+8.2,9.55,lz+.02,lambda x,z:YF,.62,col('#a9ab9b')) ;tceil(lm_,16.95,33.35,9.55,lz-.05,FG+2.98);tjoist(lm_,16.95,33.35,9.6,lz-.1,FG+2.98,1.8);_n0=len(lm_.v);log(lm_,(17.,FG+2.74,lz-4.5),(33.3,FG+2.74,lz-4.5),.125,T_PO,14,False)
for u in(-4.9,-.9,5.0):trunk(lm_,lc+u,lz-4.5,YF,FG+2.64,.15,1.0,int(u*7)%40+3,True,(1,1,0,0),(.6,.6),(0,0,0,0))
tpost(lm_,_n0)
skirt_(lm_,lc,lz,[((-LU,LV0),(-1.25,LV0),(0,1)),((1.25,LV0),(LU,LV0),(0,1)),((-LU,LV1),(LU,LV1),(0,-1)),((-LU,LV0),(-LU,LV1),(1,0)),((LU,LV0),(LU,LV1),(-1,0))])
parti(lm_,lc,lz,2.0,LV0,2.12,4.32,(),T_PA);parti(lm_,lc,lz,2.12,4.2,LU,4.32,[(.55,1.5,0.,2.13)],T_PA);idoor2(lm_,(lc+2.67,YF,lz-4.26),0,.95)
cpost(lm_,lc,lz,2.06,4.26)
def rack(f,w=1.8,seed=0):
    R=np.random.RandomState(seed);YS=(.14,.74,1.34) if seed!=1 else (.14,.56,.98);shelf(f,w,2.0 if seed!=1 else 1.27,.66,YS,back=False,top=False)          # 靠窗那一架矮一点，不挡窗
    for y in YS:
        x=-w/2+.06
        while x<w/2-.3:
            cw=R.uniform(.36,.62);cw=min(cw,w/2-.05-x);ch=R.uniform(.28,.44);ch=ch if seed!=1 else min(ch,.34);case(f,x+cw/2,y,.34,cw-.03,ch,R.uniform(.20,.30),vary(CASEC[R.randint(6)],.04),R.uniform(-5,5));x+=cw
            if cw<.3:break
for i,u in enumerate((-7.1,-5.15,-3.2)):rack(K(u,LV1-.03),1.8,i+1)
f=K(-3.2,4.5+.9);f=K(-3.1,5.0);counter(f,3.2,.62,1.02);case(f,-.9,1.02,0,.55,.36,.22,CASEC[0],8);f.lt([(0,0),(.045,.0),(.05,.012),(.035,.035),(.012,.05),(0,.055)],.3,1.02,.15,BRS,0.,14);books(f,.6,.9,1.02,.05,4,.2);lanternx(f,1.3,1.02,0,1.2);f.bx(-.1,.18,1.02,1.032,-.12,.10,CRM,0.,.002)
wscale(K(-6.6,3.0,0,90));lockers(K(-.9,LV1-.03));lockers(K(1.1,LV1-.03))
f=K(5.6,7.0);[crate(f,*q) for q in((-.75,0,0,.85,.70,.75,4),(.20,0,.1,.80,.62,.70,-6),(1.10,0,-.1,.75,.75,.80,3),(-.45,.70,0,.70,.55,.62,-8),(.55,.66,-.05,.66,.52,.60,10),(.05,1.25,0,.55,.42,.50,4))]
lf.tube([f.p(-.45+.37*math.cos(t),.98+.30*math.sin(t),.33) for t in np.linspace(0,2*PI,17)],.012,CRM*.9,0.,6) if 0 else None
def cart(f):          # 手推车：两只铁箍轮，平板上放箱子
    for i in range(5):f.bx(-.30+.12*i+.004,-.18+.12*i-.004,.34,.375,-.55,.55,vary(LTW,.05),1.,.006,2)
    for x in(-.28,.28):f.tb([(x,.32,-.55),(x,.32,.55)],.03,TRK,1.,8);f.tb([(x,.34,-.52),(x,1.05,-.70)],.024,TRK,1.,8)
    for h_,z in((.62,-.59),(.84,-.645),(1.04,-.695)):f.tb([(-.28,h_,z),(.28,h_,z)],.022,LTW,1.,8)
    for x in(-.37,.37):
        for zc_,r in((.32,.17),(-.32,.17)):
            A=np.linspace(0,2*PI,25);f.tb([(x,r+r*.92*math.cos(t),zc_+r*.92*math.sin(t)) for t in A],.020,IRN,0.,8,False);f.tb([(x-.03,r,zc_),(x+.03,r,zc_)],.035,DKW,1.,10);[f.tb([(x,r,zc_),(x,r+r*.9*math.cos(t),zc_+r*.9*math.sin(t))],.011,LTW,1.,6) for t in np.arange(6)*PI/3]
    for zc_ in(.32,-.32):f.tb([(-.37,.17,zc_),(.37,.17,zc_)],.014,IRN,0.,6)
f=K(.95,2.6,0,14);cart(f);case(f,0,.375,.10,.52,.34,.24,CASEC[2],4,True);case(f,0,.62,.10,.46,.30,.20,CASEC[1],-8,True);case(f,0,.375,-.32,.5,.40,.20,CASEC[3])
crate(K(-7.1,.75),0,0,0,1.15,.65,.6);case(K(-7.1,.75),-.15,.65,0,.7,.46,.26,CASEC[4],0,True);crate(K(-5.5,.75),0,0,0,.9,.50,.55,5);crate(K(-5.5,.75),.05,.50,0,.6,.42,.45,-8);winseat(K(-3.4,LV0+.05,0,180),1.5)
f=K(6.9,LV0+.06,0,180)          # 修提灯的工作台
def bench_work(f):
    f.bx(-1.0,1.0,.84,.90,0,.68,LTW,1.,.018);[f.tb([(e*.9,0,z),(e*.9,.84,z)],.05,TRK,1.,10) for e in(-1,1) for z in(.08,.60)];f.bx(-.92,.92,.22,.25,.06,.62,LTW*.9,1.,.008);[lanternx(f,x,.90,z,s,l) for x,z,s,l in((-.72,.28,1.3,True),(-.42,.36,1.2,False),(.15,.25,1.3,False),(.70,.30,1.4,True))];f.bx(-.15,.0,.90,.96,.38,.52,RUST,0.,.01);f.tb([(.35,.91,.45),(.60,.91,.50)],.010,IRN,0.,6);[lanternx(f,-.6+.4*i,.25,.3,1.2,False) for i in range(4)];basket(f,.45,.90,.18,.10,.10,handle=False)
bench_work(f);stump(K(6.9,1.35),0,0,.18,.50,MOS);f=K(6.4,4.18);shelf(f,2.2,1.95,.40,(.12,.55,.98,1.41));[[lanternx(f,-.9+.3*i,y,.2,1.25,(i+j)%3==0) for i in range(7)] for j,y in enumerate((.55,.98,1.41))];[crate(f,x,.12,.2,.5,.30,.30) for x in(-.7,-.1,.5)];stove(K(2.55,.60,0,180),2.96)
for u,v in((-5.6,2.3),(-5.6,6.4),(-1.2,2.3),(-1.0,6.4),(3.6,6.2),(6.5,6.2),(5.0,2.3)):hang('lin_',0,u,v,lc,lz,2.30,2.95)
# ================= 看信号的小圆厅 =================
sm=mesh('sin_');sf=mesh('sigf');sc=(36.1,15.2);S=lambda x,z,h=0.,a=0.:Loc((sc[0]+x,YF+h,sc[1]+z),a,sf)
VV=[(sc[0]+2.1*math.cos(a),sc[1]+2.1*math.sin(a)) for a in(np.arange(10)+.5)*2*PI/10]
for w in np.arange(-2.1,2.1,.24):
    hw=math.sqrt(max(.0,2.08**2-max(abs(w),abs(w+.24))**2));
    if hw>.1:sm.box((2*hw,.03,.235),(sc[0],YF-.015,sc[1]+w+.12),vary(T_FL,.02),1.,.003,None,0,('-y',))
for i in range(10):a,b=VV[i],VV[(i+1)%10];sm.tri([(sc[0],YF-.02,sc[1]),(a[0],YF-.02,a[1]),(b[0],YF-.02,b[1])],UP,T_FL*.84,np.zeros((3,2)),1.);c=(np.array(a)+b)/2;q=unit(np.append(np.array(sc)-c,0))[:2];(lambda d_:sm.beam((a[0]+q[0]*.09-d_[0]*.03,FG+.22,a[1]+q[1]*.09-d_[1]*.03),(b[0]+q[0]*.09+d_[0]*.03,FG+.22,b[1]+q[1]*.09+d_[1]*.03),.04,.44,T_WA*1.02,1.,.01))((np.array(b)-a)/np.linalg.norm(np.array(b)-a)) if i!=2 else None
for i in range(10):          # 墙脚板后面垫一条，不然最下面那根圆木底下看得到外面
    if i!=2:a,b=VV[i],VV[(i+1)%10];c=(np.array(a)+b)/2;q=unit(np.append(np.array(sc)-c,0))[:2];sm.quad([(a[0],FG+.38,a[1]),(b[0],FG+.38,b[1]),(b[0],FG+.66,b[1]),(a[0],FG+.66,a[1])],T_WA*.86,1.,(q[0],0,q[1]))
f=S(1.25,-.1,0,-90);desk(f.sub(0,0,-.45),1.2,.55) ;books(f,-.5,-.25,.76,-.3,8,.2);lanternx(f,.42,.76,-.25,1.2);f.bx(-.15,.15,.76,.766,-.22,0,CRM,0.,0.);stump(f,0,.55,.18,.44,MOS)
def scope(f):          # 望远镜：三脚架、黄铜镜筒
    for t in(0.5,2.6,4.7):f.tb([(.30*math.cos(t),0,.30*math.sin(t)),(.03*math.cos(t),1.10,.03*math.sin(t))],.018,LTW,1.,8)
    f.lt([(0,0),(.05,0),(.05,.05),(.03,.08),(0,.08)],0,1.08,0,BRS,0.,14);f.tb([(0,1.20,-.34),(0,1.25,.05)],.032,BRS,0.,14);f.tb([(0,1.25,.05),(0,1.31,.48)],.042,DGR,0.,14);f.tb([(0,1.305,.44),(0,1.315,.52)],.050,BRS,0.,14);f.tb([(0,1.195,-.38),(0,1.20,-.33)],.038,BRS*.9,0.,14)
scope(S(.15,-1.05,0,180));stove(S(-1.1,-1.0,0,45),2.96);winseat(S(-1.45,.55,0,90).sub(0,0,-.35),1.1,MOS2)
f=S(-.9,1.30,0,0);f.tb([(0,0,0),(0,.55,0)],.10,DKW*1.15,1.,14);[(f.tb([(.05*math.cos(t),.3,.05*math.sin(t)),(.10*math.cos(t),1.05,.10*math.sin(t))],.011,LTW,1.,6),f.tb([(.085*math.cos(t),.85,.085*math.sin(t)),(.10*math.cos(t),1.04,.10*math.sin(t))],.032,c,.2,8)) for t,c in((.4,col('#c4503f')),(2.4,col('#e0b04f')),(4.4,DGR))]          # 信号旗
for i in range(10):t=(i+.5)*2*PI/10;sm.tube([(sc[0]+.06*math.cos(t),FG+3.26,sc[1]+.06*math.sin(t)),(sc[0]+2.1*math.cos(t),FG+3.10,sc[1]+2.1*math.sin(t))],.055,vary(T_BE,.02),1.,10,False)
sm.lathe([(0,0),(.17,.02),(.19,.10),(0,.14)],(sc[0],FG+3.14,sc[1]),DKW*1.15,1.,16)
p0=len(LAMPIN);hang('sin_',0,0,0,sc[0],sc[1],2.30,3.28,1.15)

globals().update(_K0)
# ================= 门外：柴堆、布告板、门灯 =================
xf=mesh('front');O=lambda u,d,h=0.,a=0.:Loc((hc+u,FG+.02+h,HZ1+.16+d),a,xf)
f=O(7.4,.30)
for j in range(6):
    for i in range(14-j%2):x=-.96+.147*i+.073*(j%2);log(xf,f.p(x,.10+.120*j,-.20),f.p(x,.10+.120*j,.20),.0655,vary(TRK,.09),8)
f.bx(-1.10,1.10,.0,.035,-.22,.22,DKW,1.,.006)
for e in(-1,1):[f.tb([(e*1.07,0,z),(e*1.07,.86,z)],.035,TRK,1.,8) for z in(-.16,.16)]
f=O(-7.5,.03,1.55);f.bx(-.72,.72,-.48,.48,0,.05,LBR,1.,.01)
for e in(-1,1):f.tb([(e*.74,-.66,.04),(e*.74,.60,.04)],.045,TRK,1.,10)
f.tb([(-.84,-.52,.045),(.84,-.52,.045)],.038,TRK,1.,8);shingles(xf,f.p(-.95,.52,.30),f.p(.95,.52,.30),unit(f.d(0,.20,-.30)),.36,.4,.13,.15);f.bx(-.95,.95,.485,.525,.26,.31,DKW,1.,.006)
for x,y,w,h,k in((-.42,.10,.42,.56,0),(.08,.16,.36,.46,3),(.48,.05,.32,.60,1)):
    g=f.sub(x,y,.052);g.flat([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],CRM);c=[MOS,RUST,DGR,col('#8fa8ae')][k];g.flat([(-w*.42,-.02,.001),(w*.42,-.02,.001),(w*.42,h*.44,.001),(-w*.42,h*.44,.001)],col('#cfe3e4'));pine(g,-w*.16,-.02,.002,w*.62,DGR);pine(g,w*.17,-.02,.002,w*.46,MOS)
    [g.bx(-w*.38,w*(.38-.16*(i%2)),-.07-i*.045,-.055-i*.045,0,.001,INKC,0.,0.) for i in range(3)];g.lt([(0,0),(.012,0),(0,.01)],0,h/2-.03,.004,RUST,0.,8)
for e in(-1,1):
    f=O(e*1.78,0,2.02);f.bx(-.05,.05,-.16,.16,0,.03,DKW,1.,.01);f.tb([(0,.08,.02),(0,.15,.14),(0,.13,.24)],.014,IRN,0.,8);p=f.p(0,-.10,.24);xf.tube([p+UP*.15,p+UP*.24],.008,IRN,0.,6);xf.lathe([(0,.15),(.04,.145),(.13,.07),(.13,.055),(0,.06)],p,DKW,0.,12);g.m if 0 else None;mesh('glow','paper').lathe([(0,-.12),(.07,-.11),(.09,0),(.075,.06),(0,.06)],p,col('#ffe9b8'),0.,12)
# 茶屋：地毯、梁上挂的干草药、树干边的蕨
for u,v,a,b,C in((0.1,6.5,1.5,1.45,'a'),(-4.3,2.9,1.65,1.6,'a'),(4.4,2.9,1.65,1.6,'a'),(.1,9.9,1.75,1.25,'a')):rug(T(u,v),a,b,C)
for i,u in enumerate(np.arange(-5.6,6.6,1.24)):
    if min(abs(u-q) for q in(-2.4,2.4))<.7:continue
    f=T(u,8.8,2.60);c=[MOS2,MOS][i%2];f.tb([(0,.05,0),(0,-.10,0)],.006,LTW,1.,5)
    for j in range(7):t=j*.9+i;f.tb([(0,-.06,0),(.05*math.cos(t),-.22,.05*math.sin(t)),(.085*math.cos(t),-.36,.085*math.sin(t))],[.006,.012,.020],vary(c,.06),.2,5)
for u,v in((-2.9,4.15),(2.95,9.25),(-6.6,.6),(-6.75,6.0)):
    f=T(u,v,0,0);f.lt(tb0,0,0,0,vary(DKW*1.15),1.,16);[f.lt([(.215,h_),(.232,h_),(.235,h_+.03),(.22,h_+.03)],0,0,0,IRN,0.,16) for h_ in(.08,.26)];fern(tp,f.p(0,.33,0),.45,11);fern(tp,f.p(0,.38,0),.30,8)

# 圆木墙：四间屋子里面那一半刷成同一种安静的浅木色，外面不动
def paint_in(names,inside):
    for _n in names:
        _m=M[_n]
        for _q in range(len(_m.v)):
            v=np.asarray(_m.v[_q],float);n_=np.asarray(_m.n[_q],float);ins=inside(v,n_)&(v[...,1]<FG+3.2)
            if ins.any():c=np.asarray(_m.c[_q],float);_m.c[_q]=np.where(ins[...,None],np.broadcast_to(T_WA*(.6+.4*c.mean(-1,keepdims=True)/.5).clip(.90,1.03),c.shape),c)
def in_box(x0,x1,z0,z1):          # 墙厚约 .5，只刷法线朝屋里的面
    cx0,cz0=(x0+x1)/2,(z0+z1)/2
    def f(v,n_):
        x,z=v[...,0],v[...,2];a=(x>x0-.35)&(x<x1+.35)&(z>z0-.35)&(z<z1+.35);bx=np.abs(x-cx0)>(x1-x0)/2-.3;bz=np.abs(z-cz0)>(z1-z0)/2-.4
        return a&((bz&(n_[...,2]*(cz0-z)>.15))|(bx&(n_[...,0]*(cx0-x)>.15)))
    return f
def in_ring(v,n_):x,z=v[...,0]-36.1,v[...,2]-15.2;return (np.hypot(x,z)<2.45)&(-(n_[...,0]*x+n_[...,2]*z)>.15)
for _f in(in_box(1.9,16.3,9.0,22.2),in_box(HX0,HX1,HZ0,HZ1),in_box(16.9,33.4,9.5,18.5),in_ring):paint_in(('logs',),_f)

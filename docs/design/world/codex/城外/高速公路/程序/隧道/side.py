# ================= 高速两边的东西，整条一样：矮石墙、平台上的排水沟、急流槽、波形护栏、桥上的护栏。洞口（mouth.py）和标准路段（std.py）都叫这里
from scipy.ndimage import minimum_filter1d
def relnat(s,e,a=16.2):          # 离中线 a 米的原来的地，比路面高多少
    c,n,_=at(s);q=c[:,:2]+n*e*a;return hm(q[:,0],q[:,1])-c[:,2]
_wt={}
def wtop(s,e):          # 矮石墙顶比路面高多少：坡够高就 1.5 米，原来的地低下去就跟着低；不到半米就不用墙
    if e not in _wt:
        g=S_[::4];t=np.clip(np.minimum(relnat(g,e),relnat(g,e,SHB+1.2)+.1)+.22,0,WTOP);t=gaussian_filter1d(minimum_filter1d(t,5),3)
        if BR0:t=np.where(g>BR0-9,0,t)
        _wt[e]=(g,np.where(t>.46,t,0))
    return np.interp(s,*_wt[e])
class FrS(Fr):          # 顺着路、跟着路斜的平面：横是沿线，竖是往上，朝外朝着路
    def __init__(f,s0,s1,e,u,h=0.):A,B=yt_(s0,e*u,h),yt_(s1,e*u,h);f.o=A;f.L=float(np.linalg.norm(B-A));f.u=(B-A)/f.L;f.v=up.copy();n=np.cross(f.u,f.v);n/=np.linalg.norm(n);t=yt_((s0+s1)/2,0,0)-A;f.n=n if n@(t-f.u*(t@f.u))>0 else -n
    def flip(f):return np.cross(f.u,f.v)@f.n<0
def flipadd(f,fn):          # 有一边的平面是反手的：先做再把三角翻过来
    if not f.flip():return fn()
    o=mk.add;mk.add=lambda ob,mat,V,F,uv=None,col=(1,1,1),smooth=False,N=None:o(ob,mat,V,np.asarray(F,int)[:,::-1],uv,col,smooth,N)
    try:fn()
    finally:mk.add=o
def stonewall(ow,sa,sb,e,rg,step=7.5):
    """坡脚的矮石墙：跟洞口同一种石头，五层；压顶一块一块；每 2.5 米一个泄水孔，流进前面的沟"""
    sa,sb=min(sa,sb),max(sa,sb);n=max(1,int(round((sb-sa)/step)));G=np.linspace(sa,sb,n+1)
    for a,b in zip(G[:-1],G[1:]):
        x=np.linspace(a,b,7);t=wtop(x,e)
        if t.min()<.4:continue
        f=FrS(a,b,e,WLA);q=(x-a)/(b-a)*f.L;reg=Polygon(np.r_[[(0,-.16),(f.L,-.16)],np.c_[q,t-.128][::-1]]).buffer(0);flipadd(f,lambda:ashlar(ow,'石',reg,f,C['石'],rh=.265,ln=(.42,.95),depth=.05,bev=.014,joint=.010,rg=rg,mort=C['灰缝']))
        bk=FrS(a,b,e,WLB);V=np.array([bk.p((v,h))[0] for v,h in((0,-.2),(f.L,-.2),(f.L,t[-1]-.1),(0,t[0]-.1))]);put(ow,'石',V,[(0,1,2),(0,2,3)],None,hexs(C['灰缝']),-f.n)
        m=max(1,int(round(f.L/1.05)));y=np.linspace(0,1,m+1)          # 压顶
        for i in range(m):
            p0,p1=a+(b-a)*y[i],a+(b-a)*y[i+1];A,B=(yt_(p,e*((WLA+WLB)/2),float(wtop(np.array([p]),e)[0])-.065) for p in(p0,p1));d=B-A;L=np.linalg.norm(d);bx(ow,'石',(A+B)/2,d,up,(L/2-.005,.065,(WLB-WLA)/2+.06),tone(C['压顶'],.025,rg),.018)
        for v in np.arange(1.25,f.L,2.5):          # 泄水孔
            c=f.p((v,.30))[0];tube(ow,'漆',[c-f.n*.02,c+f.n*.075-up*.012],.045,hexs('#8f958f'),10,False);tube(ow,'漆',[c+f.n*.03,c+f.n*.034],.040,hexs('#33352f'),10)
        V=np.array([f.p((0,0))[0],f.p((f.L,0))[0],f.p((f.L,t[-1]))[0],f.p((0,t[0]))[0]]);COL.append(V[[0,1,2,0,2,3]])
    for s_,o in((sa,1),(sb,-1)):          # 两头收口的石柱
        pass
def endpost(ow,s,e,u0,u1,h,rg,col=None,w=.30):
    c=yt_(s,e*(u0+u1)/2,0);T_,N_=frame(float(s));bx(ow,'石',c+up*(h/2-.15),T_,up,(w,h/2+.15,(u1-u0)/2),tone(col or C['石'][0],.02,rg),.03);bx(ow,'石',c+up*(h+.045),T_,up,(w+.05,.05,(u1-u0)/2+.05),tone(C['压顶'],.02,rg),.02)
gy_=hexs('#b4bab6')
def wbeam(ow,sa,sb,e,u=12.90,h=.62,post=4.,blk=True):
    """波形护栏：朝路那面两道波，4 米一节搭着接；柱子在后面，中间一块垫块。反光片每 8 米"""
    sa,sb=min(sa,sb),max(sa,sb);pr=np.array([(0.,-.156),(.004,-.150),(.080,-.118),(.084,-.100),(.084,-.072),(.080,-.054),(.010,-.016),(.006,0.),(.010,.016),(.080,.054),(.084,.072),(.084,.100),(.080,.118),(.004,.150),(0.,.156)]);m=len(pr);G=np.linspace(sa,sb,max(1,int(round((sb-sa)/4.)))+1)
    for k,(a,b) in enumerate(zip(G[:-1],G[1:])):
        o=.004*(k%2);tt=np.array([a-(.14 if k else 0),(a+b)/2,b+.14*(k<len(G)-2)]);V=np.concatenate([Y3(np.full(m,t),e*(u+.084-pr[:,0]-o),h+pr[:,1]) for t in tt]);i,j=np.meshgrid(np.arange(2),np.arange(m-1),indexing='ij');z=(i*m+j).ravel();F=np.r_[np.c_[z,z+m+1,z+1],np.c_[z,z+m,z+m+1]];d=yt_((a+b)/2,0,0)-yt_((a+b)/2,e*u,0);d/=np.linalg.norm(d)
        put(ow,'漆',V,F,None,gy_,d);put(ow,'漆',V-d*.004,F,None,gy_*.82,-d)
    for k,s in enumerate(G):
        s=float(np.clip(s,sa+.12,sb-.12));T_,N_=frame(s);c=yt_(s,e*(u+.20),0);bx(ow,'漆',c+up*.27,T_,up,(.030,.57,.055),gy_*.86,.006);bx(ow,'漆',yt_(s,e*(u+.115),h),T_,up,(.05,.10,.034),gy_*.8,.005)
        for q in(-.06,.06):P_=yt_(s+q,e*(u+.078),h);tube(ow,'漆',[P_,P_-D3_(np.array([[N_[0],N_[2]]]))[0]*e*.012],.013,gy_*.7,6)
        if k%2==0:bx(ow,'反光',yt_(s,e*(u+.085),h+.185),N_,up,(.004,.030,.055),hexs(C['反光']),.001);bx(ow,'漆',yt_(s,e*(u+.095),h+.18),N_,up,(.004,.045,.075),gy_*.6,.001)
    V=np.array([yt_(sa,e*u,0),yt_(sb,e*u,0),yt_(sb,e*u,.9),yt_(sa,e*u,.9)])
    g=np.linspace(sa,sb,max(2,int((sb-sa)/8)+1));COL.extend(np.array([yt_(a,e*u,0),yt_(b,e*u,0),yt_(b,e*u,.9),yt_(a,e*u,.9)])[[0,1,2,0,2,3]] for a,b in zip(g[:-1],g[1:]))
def gridbars(ow,sa,sb,e,rg):
    """陡的那一边（1:0.6）：坡面的水泥格子，竖梁每 2 米、横梁每 2 米高，跟高速全线的格子一样；山不够高的地方不做"""
    if e not in STP:return
    sa,sb=min(sa,sb),max(sa,sb);k_=hexs('#bdb7a8')
    for q in np.arange(sa+2,sb-1.9,4.):
        T_,N_=frame(float(q))
        for j in range(8):
            for r in range(4):
                if j==0 and r<2:continue
                u0=CU0+j*(CB*.6+CBW)+r*1.2;h0=-.10+j*CB+r*2.
                if relnat(np.array([q-2,q,q+2]),e,u0+1.3).min()<h0+2.1:continue
                c=lambda s_,x:yt_(q+s_,e*(u0+x*1.2),h0+x*2.);d=c(0,1)-c(0,0);d/=np.linalg.norm(d);nr=np.cross(d,T_);nr=nr if nr[1]>0 else -nr
                for s_ in(-1.,1.):bar(ow,'石',c(s_,-.02)-nr*.05,c(s_,1.02)-nr*.05,.28,.34,tone(k_,.02,rg),.02,up=nr)
                bar(ow,'石',c(-2.,.5)-nr*.06,c(2.,.5)-nr*.06,.28,.32,tone(k_,.02,rg),.02,up=nr)
def benchdrain(ow,sa,sb,e):
    """每级平台里边一条浅沟，接住上面流下来的水"""
    s=np.arange(min(sa,sb),max(sa,sb)+.1,1.5);a=CU0+CB*csl(e)+.55;ok=lambda s_,x,h:~(relnat(np.asarray(s_),e,a+1.6)>CB+.5);strip(ow,'石',[(e*(a+x),CB-.10+h) for x,h in((-.06,-.25),(-.06,.07),(.04,.07),(.12,.015),(.52,.015),(.60,.07),(.70,.07),(.70,-.25))],s,C['水沟'],[(-e,0),(0,1),(e,.4),(0,1),(-e,.4),(0,1),(e,0)],f3=Y3,nc=False,hole=ok)
def clean(ow,s,inner=None):
    """护栏脚、灯杆脚、沟的外边：一条干净的水泥边，每 4 米一道缝。路面到石墙都不长草、不露土"""
    s_0=s
    for e in(-1,1):
        for a,b,ha,hb in((13.19 if inner is None else 12.90,DI0-.09,-.035,-.050),(DI1+.11,APR+.01,-.050,-.050)):
            s=s_0 if a>13.5 or inner is None else inner
            strip(ow,'石',[(e*a,ha),(e*b,hb)],s,hexs('#aca799'),(0,1),f3=Y3,nc=False,coll=True);strip(ow,'石',[(e*b,hb),(e*b,hb-.4)],s,hexs('#a09b8d'),(e,0),f3=Y3,nc=False)
        for a,b in((13.20,DI0-.10),(DI1+.12,APR)):
            s=s_0 if a>13.5 or inner is None else inner
            for v in np.arange(math.ceil(s.min()/4)*4,s.max(),4.):q=[yt_(v+d,e*x,-.0505 if x>13.5 else -.0355) for d,x in((-.008,a),(.008,a),(.008,b),(-.008,b))];put(ow,'石',np.array(q)+up*.0035,[(0,1,2),(0,2,3)],None,hexs('#6f6b60'),up)
CHUTE=[]
def chute(ow,s,e,rg):
    """急流槽：平台的水从这里一级一级下来，进墙后的石头小井，再从墙上的出水口进沟。宽 1.1 米，两边石沿，中间矮台阶"""
    if e in STP or relnat(np.array([s]),e,CU0+CB*CSL+3)[0]<CB+.6:return False
    CHUTE.append((s,e));T_,N_=frame(float(s));a1=CU0+CB*CSL+.55;a0=SHB-.05;H_=lambda a:float(cutf(np.array([a]))[0]) if a<CU0+CB*CSL else CB-.10
    n=27;xs=np.linspace(CU0+CB*CSL+.02,a0+.36,n+1)
    for i in range(n):          # 台阶：每级前高后低，水会慢下来；底下一整条石板，草不会从中间长出来
        u0,u1=xs[i+1],xs[i];h=H_(u0)+.10;bx(ow,'石',yt_(s,e*(u0+u1)/2,h-.16),T_,up,(.44,.20,(u1-u0)/2),tone(C['石'][i%5],.03,rg),.012)
    m=7;ys=np.linspace(a1,a0+.44,m+1)
    for i in range(m):A,B=yt_(s,e*ys[i],H_(ys[i])+.03),yt_(s,e*ys[i+1],H_(ys[i+1])+.03);d=(B-A)/np.linalg.norm(B-A);nr=np.cross(d,T_);nr=nr if nr[1]>0 else -nr;bar(ow,'石',A-nr*.06,B-nr*.06,.86,.16,hexs(C['水沟']),.004,up=nr)          # 底板
    for q in(-.50,.50):
        for i in range(m):
            A,B=yt_(s+q,e*ys[i],H_(ys[i])+.06),yt_(s+q,e*ys[i+1],H_(ys[i+1])+.06);d=(B-A)/np.linalg.norm(B-A);nr=np.cross(d,T_);nr=nr if nr[1]>0 else -nr;bar(ow,'石',A+d*.004,B-d*.004,.15,.44,tone(C['压顶'],.022,rg),.025,up=nr)
    h=1.93;cu=a0-.02          # 小井：比坡脚高一点，台阶直接落进去
    for q in(-.52,.52):bx(ow,'石',yt_(s+q,e*cu,h-.40),T_,up,(.09,.42,.46),tone(C['石'][1],.02,rg),.02)
    bx(ow,'石',yt_(s,e*(cu-.40),h-.40),T_,up,(.43,.42,.085),tone(C['石'][2],.02,rg),.02);bx(ow,'石',yt_(s,e*(cu+.38),h-.50),T_,up,(.43,.40,.085),tone(C['石'][3],.02,rg),.02)
    bx(ow,'漆',yt_(s,e*cu,h-.22),T_,up,(.43,.02,.32),hexs('#3c403a'),.004)
    for q in np.linspace(-.36,.36,9):bar(ow,'漆',yt_(s+q,e*(cu-.32),h-.05),yt_(s+q,e*(cu+.30),h-.05),.024,.04,hexs('#6b716b'),.004)
    f=yt_(s,e*WLA,.62);d=-N_*e;tube(ow,'石',[f-d*.05,f+d*.10],.155,hexs(C['石圈']),20,True);tube(ow,'漆',[f+d*.098,f+d*.104],.115,hexs('#33352f'),20)
    return True
def bridgerail(ow,sa,sb,e):
    """桥上：矮石台 0.41、白色圆角扶手 1.05、中间一条横杆；看得到外面的海和山"""
    s=np.arange(sa,sb+.01,2.);strip(ow,'护墙',[(e*x,h) for x,h in((12.62,0),(12.64,.36),(12.68,.41),(13.10,.41),(13.14,.37),(13.14,-.05))],s,hexs('#cfcabd'),[(-e,.1),(-e,.6),(0,1),(e,.6),(e,0)],f3=Y3,nc=False);w=hexs('#eceae2')
    tube(ow,'漆',Y3(s,np.full(len(s),e*12.90),np.full(len(s),1.00)),.058,w,12);tube(ow,'漆',Y3(s,np.full(len(s),e*12.90),np.full(len(s),.70)),.030,w,10)
    for v in s[:-1]+1.:T_,N_=frame(float(v));bx(ow,'漆',yt_(v,e*12.90,.69),T_,up,(.055,.29,.045),w*.97,.01);bx(ow,'漆',yt_(v,e*12.90,.42),T_,up,(.10,.016,.10),hexs('#9aa19c'),.004)
    for v in s[::4]:T_,N_=frame(float(v));bx(ow,'反光',yt_(v,e*12.625,.27),N_,up,(.006,.035,.05),hexs(C['反光']),.001)
    COL.extend(np.array([yt_(a,e*12.62,0),yt_(b,e*12.62,0),yt_(b,e*12.62,1.05),yt_(a,e*12.62,1.05)])[[0,1,2,0,2,3]] for a,b in zip(s[:-1],s[1:]))

from picto import icon,plate,roundel
IFN=mesh('infine');IFF=mesh('inffl')
# 绿洲车站两间屋的里面、穿堂和月台上的新电器。由 oasst.py 执行；x 往西、z 往北（广场），屋里地面 0
_g=open('/tmp/t/seafurn.py').read();_k=lambda a,b:_g[_g.index(a):_g.index(b,_g.index(a))]
OW=col('#c69a68');OWD=col('#9c7048');CRM=col('#f3e6cc');CORL=col('#d98a66');SUNY=col('#ecc067');SGT=[col(c) for c in('#a9cbc6','#8fbdb9','#9dc4bf','#86b3b0')];TEAL=col('#5fa5a4');SAGE=col('#a8b98e');CREAM=col('#f8efdc')
exec((_k('def pot(f','def palm(')+_k('def palm(f','def bench2(')+_k('def rtab(','rug(wf,')+_k('def swaprun(','BT=(')).replace("mesh('plants','leaf')","mesh('inpl','leaf')").replace('def pot(','def ipot(').replace('def palm(','def ipalm('))
def rtab(f,r_=.42,h=.48,c=OW):          # 圆桌：桌面多切几圈，杯子的影子只在杯子脚下
    f.lt([(0,0),(r_*.55,0),(r_*.5,.03),(.05,.05),(.04,h*.6),(.06,h-.05),(r_*.5,h-.03)],0,0,0,OWD,1.,18);f.lt([(0,0),(r_-.02,0),(r_,.012),(r_,.03),(r_-.01,.04)]+[((r_-.01)*q,.04) for q in(.9,.8,.7,.6,.5,.4,.3,.2,.1,0)],0,h-.04,0,c,1.,32)
IF=mesh('infl');IH_=mesh('infurn');PI2=2*PI
disc=lambda m,cx,cz,r0,r1,y,c,n=64,k=.35:[m.quad([(cx+a*math.sin(t),y,cz+a*math.cos(t)) for a,t in((r0,t0),(r0,t1),(r1,t1),(r1,t0))],c,k,UP) for t0,t1 in zip(np.linspace(0,PI2,n+1),np.linspace(0,PI2,n+1)[1:])]
def cylin(m,cx,cz,prof,c,n=72,a0=0.,a1=PI2):          # 朝里看的圆面：prof=[(半径,高)…]
    A=np.linspace(a0,a1,n+1)
    for (r0,y0),(r1,y1) in zip(prof,prof[1:]):
        L=math.hypot(r1-r0,y1-y0);nn=lambda a:np.array([-math.sin(a)*(y1-y0)/L,(r1-r0)/L,-math.cos(a)*(y1-y0)/L]);e=lambda r,y,a:(cx+r*math.sin(a),y,cz+r*math.cos(a))
        for a,b in zip(A,A[1:]):m.quad([e(r0,y0,a),e(r0,y0,b),e(r1,y1,b),e(r1,y1,a)],c,0.,[nn(a),nn(b),nn(b),nn(a)])
WX0,WX1,WZ0,WZ1=9.42,24.58,1.42,12.58;CY=4.6;CEI=col('#fbf3e2');BMC=CEI;WAT=col('#92c1bc')
def seg(L,ex):          # 墙上扣掉门洞，剩下一段一段
    u=0.;R=[]
    for a,b in sorted(ex)+[(L,L)]:
        if a-u>.08:R.append((u,a))
        u=max(u,b)
    return R
def iroom(s):          # s=1 西屋（候车厅），-1 东屋（售票厅）
    X=lambda x:s*x;ri=3.05 if s>0 else 2.15;cx=s*17.
    WL_=[((WX0,WZ1),(WX1,WZ1),(0,-1),[(12.2,1.25,2.2,.95),(17.,1.9,3.1,0),(21.8,1.25,2.2,.95)],WX0),((WX0,WZ0),(WX1,WZ0),(0,1),[(12.2,1.25,2.2,.95),(17.,1.9,3.1,0),(21.8,1.25,2.2,.95)],WX0),
         ((WX1,WZ0),(WX1,WZ1),(-s,0),[(4.,1.1,2.1,.95),(10.,1.1,2.1,.95)],WZ0),((WX0,WZ0),(WX0,WZ1),(s,0),[(10.6,1.7,2.9,0)]+([(4.25,2.,3.,0)] if s>0 else []),WZ0)]
    for a,b,o,H,o0 in WL_:
        a,b=(X(a[0]),a[1]),(X(b[0]),b[1]);h=[(u-w/2-o0,u+w/2-o0,y,y+t) for u,w,t,y in H];h2=[(p0-.10,p1+.10,y0,y1+.10) for p0,p1,y0,y1 in h];P,d=panel(INN,a,b,o,-.01,CY,WIC,0.,h2);L=math.dist(a,b);n3=np.array([o[0],0,o[1]],float)
        for u0,u1 in seg(L,[(q[0]-.11,q[1]+.11) for q in h if q[2]<.3]):          # 墙裙：安静的浅蓝绿方砖，上面一条深的
            n=max(1,round((u1-u0)/.20));w=(u1-u0)/n
            for i in range(n):
                for j in range(4):q=[P(u0+w*i+.003,.10+.18*j+.003,.012),P(u0+w*(i+1)-.003,.10+.18*j+.003,.012),P(u0+w*(i+1)-.003,.28+.18*j-.003,.012),P(u0+w*i+.003,.28+.18*j-.003,.012)];INN.quad(q,vary(WAT,.045),.35,n3)
            INN.quad([P(u0,0,.008),P(u1,0,.008),P(u1,.86,.008),P(u0,.86,.008)],WAT*.90,0.,n3);INN.box(tuple(np.abs(np.array(d)*(u1-u0)+n3*.03+UP*.10)),P((u0+u1)/2,.05,.015),BLU,0.,.005);tband(IFN,P,u0,u1,.700,.125,.016);mould(IFN,P,u0,u1,.826,CAPM,CEI,.85);bar(IFN,P,(u0,.692),(u1,.692),.014,.0,.019,BLU)
        mould(IFN,P,0,L,CY-.126*1.9,CORN,CEI,1.9);tband(IFN,P,0,L,CY-.44,.15,.006);mould(IFN,P,0,L,CY-.462,CAPM,CEI,.5);mould(IFN,P,0,L,CY-.29,CAPM,CEI,.5)
        for (u_,w_,t_,y_),(a_,b_,*_) in zip(H,h):trim(IFN,P,lambda e_,c_=(a_+b_)/2,w_=w_,t_=t_,y_=y_:archl(c_,w_+.02,max(y_,.0),y_+t_-w_/2,e_),.15,CEI,.014,.015,.13,lip=(.016,.06))
    hroof(*sorted((X(WX0),X(WX1))),WZ0,WZ1,CY,CEI,INN,-UP,ri,0.)
    for e in(-1,1):          # 梁跟天花同一个白，四根围着圆顶，边上圆圆的
        for p,q in((((X(WX0),7+e*(ri+.35))),(X(WX1),7+e*(ri+.35))),((cx+e*(ri+.35),WZ0),(cx+e*(ri+.35),WZ1))):
            INN.beam((p[0],CY-.10,p[1]),(q[0],CY-.10,q[1]),.20,.20,BMC,0.,.018);IFN.beam((p[0],CY-.205,p[1]),(q[0],CY-.205,q[1]),.115,.035,BMC,0.,.010);dd_=unit(np.array([q[0]-p[0],0,q[1]-p[1]]))
            for o_,g_ in((p,1),(q,-1)):IFN.beam(np.array([o_[0],CY-.27,o_[1]]),np.array([o_[0],CY-.27,o_[1]])+dd_*g_*.34,.17,.10,BMC,0.,.02);IFN.beam(np.array([o_[0],CY-.35,o_[1]]),np.array([o_[0],CY-.35,o_[1]])+dd_*g_*.20,.15,.08,BMC,0.,.02)
    for x in((11.3,22.7) if s>0 else(11.3,14.0,20.0,22.7)):
        if abs(x-17)>ri+.6:INN.beam((X(x),CY-.07,WZ0),(X(x),CY-.085,WZ1),.13,.15,BMC,0.,.014)
    # 圆顶里面：白鼓座八扇小窗，蓝绿的长花瓣往上收，顶上一颗金星
    y0=H_+.05;hr=(3.7 if s>0 else 2.5)-.25;yd=y0+1.3;aw_=.22/ri;B=sorted([(i+.5)*PI/4+e*aw_ for i in range(8) for e in(-1,1)])+[PI/8*0+PI/4*.5-aw_+PI2]
    cylin(INN,cx,7.,[(ri,CY),(ri,y0+.51)],CEI);cylin(INN,cx,7.,[(ri,y0+.95),(ri,yd)],CEI)
    for i in range(8):
        a=(i+.5)*PI/4;cylin(INN,cx,7.,[(ri,y0+.51),(ri,y0+.95)],CEI,8,a+aw_,a+PI/4-aw_);R_o=ri+.25+.18;e=lambda r,y,t:(cx+r*math.sin(t),y,7.+r*math.cos(t));k=ri*aw_/R_o
        for g in(-1,1):INN.quad([e(ri,y0+.51,a+g*aw_),e(R_o,y0+.51,a+g*k),e(R_o,y0+.95,a+g*k),e(ri,y0+.95,a+g*aw_)],CEI*.97,0.,-g*np.array([math.cos(a),0,-math.sin(a)]))
        for y_,n_ in((y0+.51,1),(y0+.95,-1)):INN.quad([e(ri,y_,a-aw_),e(ri,y_,a+aw_),e(R_o,y_,a+k),e(R_o,y_,a-k)],CEI*.97,0.,n_*UP)
    D=np.array([cx,yd,7.]);pt_=lambda a,t,f=0.:D+np.array([(ri-f)*math.cos(t)*math.sin(a),(hr-f)*math.sin(t),(ri-f)*math.cos(t)*math.cos(a)]);nn=lambda a,t:-unit((math.cos(t)/ri*math.sin(a),math.sin(t)/hr,math.cos(t)/ri*math.cos(a)));T=np.linspace(0,PI/2,17);A=np.linspace(0,PI2,73)
    for t0,t1 in zip(T,T[1:]):
        for a,b in zip(A,A[1:]):INN.quad([pt_(a,t0),pt_(b,t0),pt_(b,t1),pt_(a,t1)],CEI,0.,[nn(a,t0),nn(b,t0),nn(b,t1),nn(a,t1)])
    N=16
    for lo,hi,wd,c,f in((.06,1.16,.80,TEAL*1.10,.014),(.11,1.08,.62,CEI,.022),(.14,1.02,.50,col('#8cc3bd'),.030)):
        K=np.linspace(0,1,19);wf_=lambda u:wd*PI/N*(math.sin(PI*min(1,u*1.0+.0))**.5 if u<.5 else (1-(2*u-1)**1.8))*1.0
        for i in range(N):
            a=(i+.5)*PI2/N
            for u,v in zip(K,K[1:]):
                t0,t1=lo+(hi-lo)*u,lo+(hi-lo)*v;w0,w1=wf_(u),wf_(v)
                for g0,g1 in((-1,-.33),(-.33,.33),(.33,1)):INN.quad([pt_(a+g0*w0,t0,f),pt_(a+g1*w0,t0,f),pt_(a+g1*w1,t1,f),pt_(a+g0*w1,t1,f)],c,0.,[nn(a,t0),nn(a,t0),nn(a,t1),nn(a,t1)])
    for q in range(8):          # 顶上的八角星
        a=q*PI/4;INN.tri([pt_(0,PI/2-.0001,.05),pt_(a-PI/8,PI/2-.10,.05),pt_(a,PI/2-.24,.05)],-UP,COP*1.12,np.zeros((3,2)),0.);INN.tri([pt_(0,PI/2-.0001,.05),pt_(a,PI/2-.24,.05),pt_(a+PI/8,PI/2-.10,.05)],-UP,COP*1.02,np.zeros((3,2)),0.)
    nb=round(PI2*ri/.24)
    for i in range(nb):a,b=i*PI2/nb+.004,(i+1)*PI2/nb-.004;q=lambda t,y:(cx+(ri-.012)*math.sin(t),y,7.+(ri-.012)*math.cos(t));INN.quad([q(a,yd-.24),q(b,yd-.24),q(b,yd-.04),q(a,yd-.04)],vary(BLU if i%2 else TEAL*1.1,.04),0.,-np.array([math.sin((a+b)/2),0,math.cos((a+b)/2)]))
    A=np.linspace(0,PI2,49)
    for y_,r_,rr in((CY+.01,ri+.02,.075),(yd-.0,ri-.0,.05),(yd-.28,ri-.0,.035)):INN.tube([(cx+r_*math.sin(t),y_,7.+r_*math.cos(t)) for t in A],rr,CEI,0.,8,False)
    # 地：沙色大石板，圆顶下面一圈蓝
    octfloor(IF,*sorted((X(WX0),X(WX1))),WZ0,WZ1,.006,.42,col('#ece1c9'),col('#9fc4bd'))
    for x,z,w,o in((17.,12.58,1.9,1),(17.,1.42,1.9,-1)):IF.box((w,.02,.46),(X(x),-.001,z+o*.22),vary(lkit.STONE,.02),.2,.004)
    for z,w in((10.6,1.7),)+(((4.25,2.),) if s>0 else ()):IF.box((.46,.02,w),(X(WX0-.22),-.001,z),vary(lkit.STONE,.02),.2,.004)
iroom(1);iroom(-1)
for s in(1,-1):          # 地面四边一圈花边，围着家具走
    a_,b_=sorted((s*(WX0+.62),s*(WX1-.62)));_f0=fstrip;fstrip=lambda m,x0,x1,z0,z1,y,c,k=.35:m.quad([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],c,k,UP);fborder(IFF,a_,b_,WZ0+.62,WZ1-.62,.0118)
disc(IF,17.,7.,2.38,2.62,.0125,col('#8fb6b2'));disc(IF,17.,7.,2.66,2.72,.0125,col('#b98f62'));disc(IF,17.,7.,2.28,2.34,.0125,col('#b98f62'))
disc(IF,-17.,7.,0.,1.95,.0125,col('#efdfba'));disc(IF,-17.,7.,1.95,2.15,.0125,col('#8fb6b2'));disc(IF,-17.,7.,2.17,2.22,.0125,col('#b98f62'))
def star(m,cx,cz,r,y,c,n=8,ph=0.,ri=.54):
    for i in range(n):
        for g in(0,1):a=ph+i*PI2/n;p=lambda q,t:(cx+q*math.sin(t),y,cz+q*math.cos(t));A=[p(0,0),p(r,a),p(r*ri,a+(PI/n if g else -PI/n))];m.tri(A if g else A[::-1],UP,c*(1. if g else .95),np.zeros((3,2)),.35)
star(IF,-17.,7.,1.85,.0165,col('#8fb6b2'),16,0,.80);star(IF,-17.,7.,1.35,.020,col('#f3e6c6'),8,0,.66);star(IF,-17.,7.,1.05,.0235,col('#5f9fa0'),8,PI/8,.60);star(IF,-17.,7.,.42,.027,col('#d9a05e'),8,0,.66)
# ---- 灯：铜圈的玻璃球
def lant(x,y,z,s=1.,L=None,m=IH_):
    L=L if L is not None else CY-y-.2*s;m.tube([(x,y+.18*s,z),(x,y+.18*s+L,z)],.010,COP,0.,6);G.lathe([(.16*s*math.sin(t),-.16*s*math.cos(t)) for t in np.linspace(0,PI,13)],(x,y,z),col('#ffe2a8'),0.,22)
    m.lathe([(.07*s,.155*s),(.085*s,.15*s),(.07*s,.19*s),(.02*s,.215*s),(0,.215*s)],(x,y,z),COP,0.,18);m.tube([(x+.166*s*math.sin(t),y,z+.166*s*math.cos(t)) for t in np.linspace(0,PI2,25)],.009*s,COP,0.,6,False)
    for i in range(6):a=i*PI/3;m.tube([(x+.166*s*math.sin(t)*math.sin(a),y+.166*s*math.cos(t),z+.166*s*math.sin(t)*math.cos(a)) for t in np.linspace(.35,2.5,9)],.005*s,COP,0.,5,False)
    m.lathe([(0,-.20*s),(.03*s,-.175*s),(.05*s,-.155*s),(0,-.15*s)],(x,y,z),COP,0.,12)
for s,ri in((1,3.05),(-1,2.15)):
    for x in(11.9,22.4):
        for z in(3.4,10.6):lant(s*x,3.35,z,1.1)
def chand(cx,y,r,n,ytop):          # 圆顶下的大吊灯：一圈铜环，几颗玻璃球，高低两层
    A=np.linspace(0,PI2,49);ring_=lambda q,h:[(cx+q*math.sin(t),h,7.+q*math.cos(t)) for t in A];IH_.tube(ring_(r,y),.022,COP,0.,8,False);IH_.tube(ring_(r*.52,y+.42),.018,COP,0.,8,False);IH_.tube([(cx,y+.42,7.),(cx,ytop,7.)],.014,COP,0.,8)
    for i in range(n):a=i*PI2/n;p=np.array([cx+r*math.sin(a),y,7.+r*math.cos(a)]);lant(*(p-UP*.24),.78,.04);IH_.tube([p,(cx+r*.52*math.sin(a),y+.42,7.+r*.52*math.cos(a)),(cx,y+1.15,7.)],.008,COP,0.,5)
    for i in range(n//2):a=(i+.5)*PI2/(n//2);lant(cx+r*.52*math.sin(a),y+.42-.22,7.+r*.52*math.cos(a),.7,.04)
chand(17.,3.75,1.15,8,H_+1.35+3.3);chand(-17.,3.75,.85,6,H_+1.35+2.1)
# ---- 软的东西：弯的坐垫、靠墙的土炕凳
def spuff(m,cx,cz,r0,r1,a0,a1,y0,y1,c,n=9):          # 扇形的鼓坐垫
    Y,V,N=[],[],[];q=np.sin(np.linspace(-1,1,n)*PI/2);h=lambda u:max(0,1-abs(u)**5)**.5;gap=.012/((r0+r1)/2)
    f=lambda u,v:np.array([cx+(r0+(r1-r0)*(v+1)/2)*math.sin(a0+gap+(a1-a0-2*gap)*(u+1)/2),y0+(y1-y0)*(.06+.94*h(u)*h(v)*(1-.10*(u*u+v*v)/2)),cz+(r0+(r1-r0)*(v+1)/2)*math.cos(a0+gap+(a1-a0-2*gap)*(u+1)/2)])
    G_=np.array([[f(u,v) for v in q] for u in q]);du,dv=np.gradient(G_,axis=0),np.gradient(G_,axis=1);nn=np.cross(dv,du);nn/=np.linalg.norm(nn,axis=2)[:,:,None]+1e-9;nn=nn if nn[n//2,n//2,1]>0 else -nn
    for i in range(n-1):
        for j in range(n-1):m.quad([G_[i,j],G_[i+1,j],G_[i+1,j+1],G_[i,j+1]],np.clip(c,0,1),0.,[nn[i,j],nn[i+1,j],nn[i+1,j+1],nn[i,j+1]])
CUS=[col(c) for c in('#7fb5b0','#e0c593','#d79a76','#9cc4be')]
def mast(x,z,a,w,cs=(0,),pil=True):          # 靠墙的土炕凳：白灰泥座，上面一格一格鼓坐垫，背后一排靠枕
    f=Loc((x,.006,z),a,IH_);n=round(w/.82);k=w/n;f.bx(-w/2-.10,w/2+.10,0,.345,0,.64,ADC*1.04,.2,.05,0);f.bx(-w/2-.10,w/2+.10,0,.07,.0,.648,BLU,0.,.01,0)
    for i in range(n):
        puff(f,-w/2+k*i+.008,-w/2+k*(i+1)-.008,.335,.455,.11,.63,CUS[cs[i%len(cs)]],6)
        if pil:f2=f.sub(-w/2+k*(i+.5),.44,.15,0);pillow(f2,.62,.40,.17,[CRM,CUS[1],CUS[2]][i%3] if i%3 else CRM,None if i%2 else TEAL)
# ---- 新电器
TTB=('10:20 10:45 11:05 11:30 12:10 12:35'.split(),'海边小镇 旧城区 麦丘村 小叶镇 旧城区 海边小镇'.split(),list('121312'),['准点']*6)
def board(m,x,y,z,a,w=3.3,h=1.72,rows=6,d=0.):          # 电子屏时刻表：薄薄的深色屏，蓝绿细边
    f=Loc((x,y,z),a,m);f.bx(-w/2,w/2,-h/2,h/2,d,d+.09,IR2,0.,.02);f.bx(-w/2+.05,w/2-.05,-h/2+.05,h/2-.05,d+.05,d+.098,SC_,0.,.006);hh=.29*min(1,h/1.5);f.bx(-w/2+.055,w/2-.055,h/2-hh-.05,h/2-.055,d+.09,d+.1005,col('#3f8a90'),0.,0.)
    top=h/2-.055-hh;rh=(h-.11-hh)/rows
    for i in range(1,rows):f.bx(-w/2+.12,w/2-.12,top-rh*i-.003,top-rh*i+.003,d+.09,d+.0995,col('#3a545a'),0.,0.)
    for u,hd,c,q in((-.36,'clock','#ffd58a',0),(-.02,'arrow','#f6f1e4',1),(.30,'train','#a3dcdc',2)):          # 表头用图案
        icon(f,hd,u*w,top+hh/2-.002,hh*.60,d+.1025,col('#f6f1e4'),col('#3f8a90'))
        for i in range(rows):SIGN3.append([TTB[q][i],*[float(v) for v in f.p(u*w,top-rh*(i+.5),d+.1020)],f.a,min(rh*.52,.15),c])
    for i in range(rows):f.flat([(.43*w+.028*math.cos(t),top-rh*(i+.5)+.028*math.sin(t),d+.1002) for t in np.linspace(0,PI2,17)[:-1]],col('#8fd08a'))          # 绿点：准点
def led(m,x,z,k,y=2.56):          # 月台上两面看的小电子屏
    w,h=1.9,.46;m.box((w,h,.10),(x,y,z),IR2,0.,.02)
    for e in(-1,1):m.tube([(x+e*.7,y+h/2,z),(x+e*.7,3.22,z)],.014,IR,0.,8)
    for e in(-1,1):
        f=Loc((x,y,z+e*.051),0 if e>0 else 180,m);f.bx(-w/2+.04,w/2-.04,-h/2+.04,h/2-.04,-.01,.006,SC_,0.,.003);P=lambda u,v,q=.0095:[float(t) for t in f.p(u,v,q)];i=(k-1)%6
        f.flat([(-.72+.125*math.cos(t),.125*math.sin(t),.0075) for t in np.linspace(0,PI2,25)[:-1]],col('#a3dcdc'))          # 圆圈里是站台号
        for u,v,t,c,hh in((-.72,.0,'%d'%k,'#1f2f33',.17),(-.28,.0,TTB[0][i],'#ffd58a',.17),(.42,.0,TTB[1][i],'#f6f1e4',.17)):SIGN3.append([t,*P(u,v),f.a,hh,c])
def tvm(x,z,a,y=.0,m=None,c=None):          # 自动售票机：大触摸屏、刷卡的地方、出票口
    c=IR if c is None else c;f=Loc((x,y,z),a,m or IH_);f.bx(-.36,.36,.05,1.72,0,.46,CREAM,0.,.045,1);f.bx(-.33,.33,0,.07,.03,.43,SC_,0.,.006);f.bx(-.365,.365,1.50,1.66,.05,.475,c,0.,.02);f.bx(-.28,.28,1.02,1.44,.455,.474,SC_,0.,.012);f.bx(-.255,.255,1.045,1.415,.470,.4765,col('#eaf3ee'),0.,0.)
    f.bx(-.255,.255,1.355,1.415,.4745,.4775,c,0.,0.)
    for i in range(3):
        for j in range(2):f.bx(-.235+.165*i,-.095+.165*i,1.075+.135*j,1.185+.135*j,.4745,.4778,[col('#8fc9c4'),col('#f0c987'),col('#e7a58a')][(i+j)%3],0.,0.)
    f.bx(.10,.27,.80,.94,.45,.475,SC_,0.,.012);f.tb([(.185+.035*math.cos(t),.87+.035*math.sin(t),.478) for t in np.linspace(-.9,.9,7)],.004,col('#a6e08f'),0.,4);f.tb([(.17+.02*math.cos(t),.87+.02*math.sin(t),.478) for t in np.linspace(-.9,.9,7)],.004,col('#a6e08f'),0.,4)
    f.bx(-.27,.02,.80,.92,.44,.472,MT_,0.,.012);f.bx(-.24,-.01,.845,.862,.470,.4745,SC_,0.,0.);f.bx(-.27,.27,.44,.66,.44,.472,c,0.,.02);f.bx(-.20,.20,.49,.60,.45,.4745,SC_,0.,.012);icon(f,'ticket',0,1.58,.15,.4765,col('#fbf6ea'),c)
def tap(x,z,a):          # 感应刷卡柱
    f=Loc((x,0.,z),a,T_);f.bx(-.10,.10,0,.98,-.08,.08,CREAM,0.,.035,1);f.bx(-.13,.13,0,.03,-.11,.11,MT_,0.,.01);f.bx(-.095,.095,.97,1.01,-.13,.11,SC_,0.,.012);f.bx(-.075,.075,1.008,1.0125,-.10,.05,col('#8fd0cb'),0.,0.)
    for r_ in(.018,.032,.046):f.tb([(r_*math.cos(t),1.0145,-.03+r_*math.sin(t)) for t in np.linspace(PI*.2,PI*.8,7)],.003,col('#fbf6ea'),0.,4)
    f.bx(-.07,.07,.70,.84,.076,.084,IR,0.,.004);f.bx(-.102,.102,.60,.62,-.084,.084,IR,0.,.003)
def vend(f,c,seed):          # 自动贩卖机：玻璃门里一排排瓶子，旁边刷卡
    R=np.random.RandomState(seed);f.bx(-.48,.48,.05,1.86,.0,.70,c,0.,.03,1);f.bx(-.44,.44,.0,.06,.04,.64,SC_,0.,.006);f.bx(-.42,.24,.42,1.66,.690,.704,SC_,0.,.01);f.bx(-.46,.46,1.70,1.83,.695,.712,CREAM,0.,.008)
    for j in range(4):
        f.bx(-.40,.22,.46+.295*j,.475+.295*j,.700,.718,MT_,0.,.002)
        for i in range(6):k=[CORL,SUNY,col('#7fb3a8'),col('#8fc8cf'),CRM,col('#e39a8a')][R.randint(6)];x=-.355+.105*i;f.lt([(0,0),(.034,0),(.034,.13),(.014,.175),(.014,.20),(0,.20)],x,.476+.295*j,.712,k,0.,10);f.lt([(.0345,.05),(.0345,.10)],x,.476+.295*j,.712,WHITE,0.,10)
    f.bx(.275,.425,1.20,1.42,.695,.708,SC_,0.,.005);f.bx(.29,.41,1.27,1.405,.706,.7095,col('#8fd0cb'),0.,0.);f.bx(.29,.41,1.02,1.14,.695,.716,SC_,0.,.01);f.bx(.305,.395,1.045,1.115,.714,.7175,col('#a6e08f'),0.,.0);f.bx(-.40,.22,.16,.34,.692,.708,SC_,0.,.012);f.bx(-.40,.22,.325,.35,.70,.73,MT_,0.,.006)
def lock2(f,nx=4,ny=3,w=2.5,h=1.95,d=.48):          # 电子寄物柜，中间一格是屏幕
    f.bx(-w/2,w/2,.07,h,0,d-.02,CREAM,0.,.014);f.bx(-w/2+.03,w/2-.03,0,.08,.02,d-.05,IR2,0.,.004);f.bx(-w/2-.03,w/2+.03,h,h+.05,0,d+.02,OW,1.,.014);cw,ch=(w-.08)/(nx+1),(h-.17)/ny
    for i in range(nx+1):
        for j in range(ny):
            x0=-w/2+.04+cw*i;y0=.11+ch*j
            if i==nx//2:continue
            f.bx(x0+.012,x0+cw-.012,y0+.012,y0+ch-.012,d-.03,d,[SGT[0],SGT[2]][(i+j)%2],0.,.012,1);f.bx(x0+cw-.085,x0+cw-.055,y0+ch*.5-.07,y0+ch*.5+.07,d,d+.014,MT_,0.,.005);f.bx(x0+.05,x0+.13,y0+ch-.13,y0+ch-.07,d,d+.004,WHITE,0.,.002)
    x0=-w/2+.04+cw*(nx//2);f.bx(x0+.012,x0+cw-.012,.122,h-.07,d-.03,d,CREAM*.97,0.,.012,1);f.bx(x0+.06,x0+cw-.06,1.12,1.52,d-.002,d+.012,SC_,0.,.008);f.bx(x0+.08,x0+cw-.08,1.15,1.49,d+.010,d+.0135,col('#8fd0cb'),0.,0.);f.bx(x0+.14,x0+cw-.14,.96,1.05,d-.002,d+.014,SC_,0.,.006)
def weave(f,w,h):          # 墙上的织毯：沙丘、太阳、椰枣树、小火车，上下一排穗
    z=[.014];X=lambda a:a*w/2;Y=lambda b:b*h/2
    def po(P,c):z[0]+=.0009;f.flat([(X(a),Y(b),z[0]) for a,b in P],c)
    f.bx(-w/2,w/2,-h/2,h/2,0,.014,CRM,0.,.004);f.tb([(-w/2-.12,h/2+.03,.02),(w/2+.12,h/2+.03,.02)],.022,OW,1.,10)
    po([(-.95,-.92),(.95,-.92),(.95,.92),(-.95,.92)],col('#8cc3c1'));po([(-.95,.55),(.95,.55),(.95,.92),(-.95,.92)],col('#a9d3cd'));z[0]+=.0009;f.flat([(X(.42)+.26*math.cos(t),Y(.48)+.26*math.sin(t),z[0]) for t in np.linspace(0,PI2,25)[:-1]],col('#f2c26f'))
    for a,c,b0,fq,ph in((.16,'#e9cb93',-.02,2.2,.3),(.14,'#dcae74',-.30,1.7,2.1),(.10,'#cf935f',-.60,2.6,4.)):
        U=np.linspace(-.95,.95,25)
        for u,v in zip(U,U[1:]):z0=z[0];po([(u,-.92),(v,-.92),(v,b0+a*math.sin(fq*v+ph)),(u,b0+a*math.sin(fq*u+ph))],col(c));z[0]=z0
        z[0]+=.0009
    for a,b,k in((-.62,-.02,1.),(-.44,-.10,.8),(.70,-.22,.9)):
        po([(a-.012,b),(a+.012,b),(a+.02,b+.52*k),(a,b+.52*k)],col('#8a6242'))
        for q in range(7):t=-.35+q*(PI+.7)/6;po([(a+.01,b+.52*k-.03),(a+.10*k*math.cos(t),b+.52*k+.13*k*math.sin(t)+.05),(a+.19*k*math.cos(t),b+.52*k+.10*k*math.sin(t)-.07),(a+.08*k*math.cos(t),b+.52*k+.06*k*math.sin(t))],col('#5f9a72'))
    po([(-.34,-.475),(.60,-.475),(.60,-.462),(-.34,-.462)],col('#8a6242'))
    for i in range(4):          # 小火车：四节，车头圆一点
        x=-.28+.21*i;c1,c2=(col('#4b8799'),col('#f3e6cc'));po([(x,-.43),(x+.195,-.43),(x+.195,-.22),(x+(.0 if i else .05),-.22),(x,-.25 if i else -.30)],c1);po([(x,-.345),(x+.195,-.345),(x+.195,-.325),(x,-.325)],CORL)
        [po([(x+.022+.06*k,-.305),(x+.062+.06*k,-.305),(x+.062+.06*k,-.245),(x+.022+.06*k,-.245)],c2) for k in range(3) if i or k]
        [po([(x+u+.020*math.cos(t),-.445+.033*math.sin(t)) for t in np.linspace(0,PI2,11)[:-1]],SC_) for u in(.04,.155)]
    for e in(-1,1):
        for i in range(round(w/.07)):x=-w/2+.035+.07*i;e<0 and f.bx(x-.012,x+.012,-h/2-.13,-h/2+.005,.002,.012,CRM if i%3 else CORL,0.,.003)
        for i in range(round(w/.16)):x=-w/2+.08+.16*i;po([((x-.06)*2/w,e*.96-.025),((x+.06)*2/w,e*.96-.025),(x*2/w,e*.96+.030)],CORL if i%2 else col('#4b8799'))
def vase(f,x,y,z,s=1.,c=None,stem=True):
    f.lt([(0,0),(.06*s,0),(.10*s,.08*s),(.095*s,.15*s),(.04*s,.23*s),(.055*s,.27*s),(.045*s,.27*s),(0,.22*s)],x,y,z,CORL if c is None else c,0.,18)
    if stem:[leafblob(mesh('inpl','leaf'),f.p(x+dx*s,y+(.36+dy)*s,z+dz*s),(.08*s,.09*s,.08*s),34,.035) for dx,dy,dz in((0,.05,0),(.06,0,.03),(-.05,.02,-.03))]
def sofa_o(x,z,a,c,rnd,pil,w=2.05):f=Loc((x,.006,z),a,IH_);k=w/1.776;sofa_new(f,'沙发_A@城',[c,c*1.05,c*.72,OW,None,None,rnd,rnd*.8],k);pillow(f.sub(-.50*k,.425*k,.395,0),.44,.42,.15,pil[0],pil[1]);f.bx(-.78*k,.78*k,.20,.62*k,.13*k,.25*k,c*.9,0.,.01);f.bx(-.78*k,.78*k,.18,.34*k,.20*k,.74*k,c*.9,0.,.01)          # 里面垫实，太阳不会从缝里漏出一点一点
IL=lambda x,z,a:Loc((x,.006,z),a,IH_)
# ---- 西屋：候车厅
f=IL(17.,7.,0);f.lt([(0,0),(.62,0),(.66,.05),(.66,.62),(.72,.66),(.72,.72),(.60,.72),(.58,.66),(0,.66)],0,0,0,ADC*1.03,.2,48)
for i in range(40):a=i*PI2/40;f.flat([(.667*math.sin(a+e*.072),h,.667*math.cos(a+e*.072)) for e,h in((-1,.50),(1,.50),(1,.60),(-1,.60))],vary(BLU if i%2 else TEAL*1.1,.04),(math.sin(a),0,math.cos(a)))
f.lt([(0,0),(.57,0)],0,.665,0,col('#a98256'),.2,24) if 0 else IH_.lathe([(.58,0),(.30,.03),(0,.04)],(17.,.666,7.),col('#a98256'),.2,32);IH_.lathe([(.70,.07),(1.42,.07),(1.44,.10),(1.44,.33),(1.40,.36),(.68,.36)],(17.,.006,7.),OW,1.,56);IH_.lathe([(1.34,0),(1.34,.08)],(17.,.006,7.),SC_,0.,48)
for i in range(10):spuff(IH_,17.,7.,.74,1.45,i*PI2/10,(i+1)*PI2/10,.355,.505,CUS[(0,1)[i%2]])
ipalm(f,0,0,2.35,15,5,.66);ipalm(f,.22,.12,1.35,9,8,.66);ipalm(f,-.18,-.2,1.2,9,11,.66);leafblob(mesh('inpl','leaf'),(17.,.78,7.),(.5,.14,.5),420,.06)
for z,e,c1,c2,rc in((3.62,1,TEAL*1.12,col('#dca483'),0),(10.86,-1,col('#dfc08c'),TEAL*1.12,1)):
    sofa_o(22.15,z-1.62,0,c1,[SUNY,CORL][rc],(CRM,IR) if not rc else(WHITE,TEAL));sofa_o(22.15,z+1.62,180,c2,[col('#8fbdb9'),SUNY][rc],(CRM,CORL));rug(IH_,20.75,23.55,z-1.15,z+1.15,.0115,(CRM,CRM,[SGT[0],col('#e3c48f')][rc],CRM));f=IL(22.15,z,0);rtab(f,.48,.43);vase(f,.14,.43,.06,.62,[WHITE,TEAL][rc]);f.lt([(0,0),(.09,0),(.13,.035),(.12,.035),(0,.01)],-.18,.43,-.04,COP,0.,20)
    for q,(dx,dz) in enumerate(((0,0),(.04,.03),(-.04,.02),(.01,-.04))):f.lt([(0,0),(.022,.012),(.025,.028),(.015,.045),(0,.05)],-.18+dx,.44,-.04+dz,col('#a5623c'),0.,8)
swaprun(lambda:weave(Loc((0,0,0),0,IH_),2.5,1.5),(24.568,2.55,7.),-90);f=IL(24.56,7.,-90);f.bx(-1.1,1.1,.10,.62,.03,.42,OW,1.,.014,0);f.bx(-1.14,1.14,.62,.66,.0,.45,OWD,1.,.012,0);[f.bx(-1.06+.71*i,-.39+.71*i,.16,.57,.41,.428,OW*1.05,1.,.01) for i in range(3)];[f.lt([(0,0),(.012,0),(.010,.012),(0,.018)],-.72+.71*i,.36,.43,COP,0.,8) for i in range(3)];[f.bx(u-.03,u+.03,0,.12,.08,.36,OWD,1.,.006) for u in(-1.,1.)]
vase(f,-.78,.66,.22,1.15,CORL);vase(f,.80,.66,.20,.9,TEAL);[f.bx(-.10+.012*i,.16+.012*i,.66+.028*i,.686+.028*i,.10,.30,[BLU,CRM,CORL][i],0.,.003) for i in range(3)]
board(IH_,9.42,2.55,7.42,90,3.3,1.72);mast(9.42,7.42,90,3.28,(0,1,0,1))
vend(IL(10.02,1.42,0),IR,3);vend(IL(11.0,1.42,0),col('#e9dcc2'),8)
f=IL(13.55,1.42,0);f.bx(-.34,.34,0,1.02,0,.34,CREAM,0.,.03,1);f.bx(-.30,.30,1.02,1.50,0,.14,CREAM*.98,0.,.02,1);f.bx(-.22,.22,1.10,1.40,.13,.15,SC_,0.,.008);f.bx(-.15,.15,1.30,1.37,.147,.1535,col('#8fd0cb'),0.,0.);f.tb([(0,1.27,.14),(0,1.27,.21),(0,1.245,.22)],.016,MT_,0.,10);f.bx(-.24,.24,1.018,1.030,.06,.31,MT_,0.,.004);f.lt([(.10,0),(.125,.004),(.10,.006)],0,1.03,.20,MT_*.85,0.,20);f.bx(-.342,.342,.60,.68,.0,.345,IR,0.,.008);icon(f,'drop',0,.80,.17,.3415,col('#2f6f7c'),CREAM)
for i,(t,c) in enumerate((('recycle',IR),('bin',CORL))):g_=IL(14.42+.5*i,1.42,0);g_.bx(-.22,.22,.0,.92,.02,.40,CREAM,0.,.035,1);g_.bx(-.225,.225,.74,.90,.015,.405,c,0.,.03);g_.bx(-.14,.14,.79,.85,.40,.409,SC_,0.,.01);icon(g_,t,0,.50,.19,.4015,c*.92,CREAM)
# 靠窗充电的长台：三张高凳，台上两盏小灯
f=IL(12.2,12.58,180);f.bx(-1.35,1.35,.83,.875,.0,.46,OW,1.,.014,0);[f.bx(u-.025,u+.025,0,.83,.05,.41,IR,0.,.008) for u in(-1.28,1.28)]
for u in(-.62,.32):f.bx(u-.10,u+.10,.8755,.8795,.20,.30,SC_,0.,.0);[f.bx(u+q-.014,u+q+.014,.8795,.8803,.235,.262,CREAM,0.,0.) for q in(-.05,.05)]
for u in(-.85,0.,.85):g_=f.sub(u,0,.74);g_.lt([(.15,.60),(.17,.62),(.17,.66),(.13,.705),(0,.715)],0,0,0,CUS[0] if u else CUS[2],0.,24);g_.lt([(0,.57),(.16,.57),(.165,.60),(.15,.60)],0,0,0,OW,1.,24);[g_.tb([(.10*math.cos(a),.58,.10*math.sin(a)),(.19*math.cos(a),.0,.19*math.sin(a))],.013,IR,0.,8) for a in(.785,2.356,3.927,5.498)];g_.tb([(.155*math.cos(t),.22,.155*math.sin(t)) for t in np.linspace(0,PI2,25)],.009,IR,0.,6,False)
for x,z,h_,sd in((18.75,1.86,1.6,1),(18.75,12.1,1.5,2),(15.35,12.12,1.55,3),(24.1,1.86,1.35,4),(24.1,12.12,1.35,6)):f=IL(x,z,0);ipot(f,0,0,.25,.42,[CORL,CRM,TEAL][sd%3]);ipalm(f,0,0,h_,11,sd)
# ---- 东屋：售票厅
f=IL(-22.05,5.9,90)          # 服务台：三个位置，左边一段矮的；没有玻璃隔着
f.bx(-2.7,1.55,0,.98,-.32,.30,ADC*1.04,.2,.04,0);f.bx(1.55,2.7,0,.70,-.32,.30,ADC*1.04,.2,.04,0);f.bx(-2.76,1.59,.98,1.03,-.40,.38,OW,1.,.014,0);f.bx(1.53,2.76,.70,.75,-.40,.42,OW,1.,.014,0);f.bx(-2.705,2.705,0,.09,-.325,.305,BLU,0.,.01,0)
for i in range(round(4.2/.15)):
    for j in range(4):u=-2.66+.15*i;f.flat([(u+.003,.28+.15*j,.306),(u+.147,.28+.15*j,.306),(u+.147,.427+.15*j,.306),(u+.003,.427+.15*j,.306)],vary(WAT if(i+j)%2 else col('#7db4b0'),.03),(0,0,1))
for u,yy,n_ in((-1.9,1.03,'1'),(-.35,1.03,'2'),(2.12,.75,'3')):
    f.lt([(0,0),(.10,0),(.10,.012),(.02,.02),(.02,.16),(0,.16)],u,yy,-.16,MT_,0.,18);f.bx(u-.27,u+.27,yy+.13,yy+.45,-.165,-.145,CREAM,0.,.01);f.bx(u-.25,u+.25,yy+.15,yy+.43,-.170,-.163,SC_,0.,.004);icon(f,'ticket',u,yy+.29,.13,-.1445,col('#5fa5a4'),CREAM);f.bx(u-.255,u+.255,yy+.142,yy+.150,-.146,-.1440,IR,0.,0.);f.bx(u+.30,u+.44,yy,yy+.03,.10,.28,SC_,0.,.008);f.bx(u+.32,u+.42,yy+.03,yy+.032,.18,.27,col('#8fd0cb'),0.,0.);f.bx(u-.50,u-.38,yy+.0,yy+.17,.20,.225,SC_,0.,.006)
    f.bx(u-.15,u+.15,2.62,2.92,.0,.045,IR,0.,.012);[f.tb([(u+q,2.92,.022),(u+q,CY-.0,.022)],.007,IR,0.,6) for q in(-.1,.1)];[SIGN3.append([n_,*[float(v) for v in f.p(u,2.77,.022+e*.0275)],f.a+(0 if e>0 else 180),.17,'#fbf6ea']) for e in(-1,1)]
    g_=f.sub(u,0,-.85,0);g_.lt([(0,.42),(.20,.42),(.235,.45),(.235,.49),(.20,.53),(0,.54)],0,0,0,TEAL,0.,24);g_.tb([(0,.06,0),(0,.42,0)],.025,MT_,0.,10);[g_.tb([(0,.07,0),(.24*math.cos(a),.05,.24*math.sin(a))],.016,MT_,0.,8) for a in np.arange(5)*PI2/5];puff(g_.sub(0,.60,-.20,0),-.20,.20,0,.36,-.035,.035,TEAL,5) if 0 else g_.bx(-.20,.20,.62,.94,-.25,-.20,TEAL,0.,.022)
f.lt([(0,0),(.055,0),(.06,.05),(.05,.10),(0,.10)],.55,1.03,.05,CORL,0.,16);leafblob(mesh('inpl','leaf'),f.p(.55,1.20,.05),(.12,.10,.12),130,.045)
for i in range(4):f.bx(.95+.11*i,1.04+.11*i,1.03,1.045+.012*(i%2),.06,.24,[CORL,SUNY,SGT[1],CRM][i],0.,.002)
plate(Loc((-24.57,2.72,7.),90,IH_),1.30,.56,('ticket','info'),OW,CREAM,'#2f6f7c',.70,.045);f=IL(-24.57,7.,90)
f.bx(-1.7,1.7,.0,.90,.0,.42,OW,1.,.014,0);f.bx(-1.74,1.74,.90,.935,.0,.45,OWD,1.,.01,0);[f.bx(-1.66+.83*i,-.87+.83*i,.08,.86,.41,.432,OW*1.05,1.,.01) for i in range(4)]
for h in(1.35,1.75):f.bx(-1.7,1.7,h,h+.035,0,.28,OW,1.,.01,0)
R=np.random.RandomState(4)
for h in(1.385,1.785):
    u=-1.62
    while u<1.5:
        k=R.rand();w_=R.uniform(.035,.06)
        if k<.72:f.bx(u,u+w_,h,h+R.uniform(.20,.27),.03,.22,[CORL,SUNY,SGT[1],CRM,BLU,SAGE][R.randint(6)],0.,.003);u+=w_+.004
        elif k<.86:vase(f,u+.10,h,.14,.62,[TEAL,CORL,CRM][R.randint(3)],R.rand()<.5);u+=.24
        else:u+=.12
f.bx(-1.35,-.80,.935,1.16,.06,.40,CREAM,0.,.03);f.bx(-1.30,-.85,1.02,1.05,.395,.405,SC_,0.,.004);vase(f,1.25,.935,.2,1.1,CORL)
IH_.box((2.36,1.05,.20),(-23.40,.53,9.22),ADC*1.04,.2,.05);IH_.box((2.42,.05,.28),(-23.40,1.07,9.22),OW,1.,.014);[vase(Loc((-23.40+q,1.095,9.22),0,IH_),0,0,0,.8,c) for q,c in((-.7,CORL),(.2,TEAL))]
for z in(2.45,3.4,4.35):tvm(-9.42,z,-90)
board(IH_,-9.42,2.55,7.55,-90,3.0,1.72);mast(-9.42,7.55,-90,2.5,(1,2,1))
lock2(IL(-14.35,1.42,0))
# 薄荷茶吧：木台面、玻璃点心柜、咖啡机、铜茶壶
f=IL(-22.15,10.75,90);f.bx(-1.15,1.25,0,1.0,-.30,.30,OW,1.,.014,0);f.bx(-1.20,1.30,1.0,1.05,-.36,.38,CREAM,.2,.016,0);f.bx(-1.15,1.25,0,.08,-.29,.29,SC_,0.,.006,0);[f.bx(-1.10+.58*i,-.56+.58*i,.14,.94,.295,.314,TEAL*1.12,0.,.012) for i in range(4)]
gq=mesh('inglass','clear');f.bx(-1.05,-.15,1.05,1.08,-.20,.30,OW,1.,.006)
for h in(1.24,1.42):f.bx(-1.04,-.16,h,h+.012,-.18,.28,WHITE,0.,.002)
f.bx(-1.05,-.15,1.42,1.45,-.20,.30,OW,1.,.006)
for P_,n_ in(([(-1.05,1.08,.29),(-.15,1.08,.29),(-.15,1.42,.29),(-1.05,1.42,.29)],(0,0,1)),([(-1.045,1.08,-.19),(-1.045,1.08,.29),(-1.045,1.42,.29),(-1.045,1.42,-.19)],(-1,0,0)),([(-.155,1.08,-.19),(-.155,1.08,.29),(-.155,1.42,.29),(-.155,1.42,-.19)],(1,0,0))):gq.quad([f.p(*q) for q in P_],LGLASS,0.,f.d(*n_))
for h in(1.08,1.252):
    for i in range(6):
        for j in(0,1):c=[col('#d8a25e'),col('#b9733f'),col('#e9cf98')][(i+(h>1.2))%3];f.lt([(0,0),(.040,0),(.050,.010),(.052,.022),(.046,.036),(.032,.046),(.014,.050),(0,.051)],-.96+.145*i,h,.02+.15*j,c,0.,24)
f.bx(.25,.80,1.05,1.42,-.26,.12,MT_,0.,.03);f.bx(.28,.77,1.30,1.40,.115,.128,SC_,0.,.006);f.bx(.30,.75,1.05,1.075,.08,.26,SC_,0.,.004);[f.tb([(u,1.27,.10),(u,1.27,.20)],.02,SC_,0.,10) for u in(.42,.63)];[f.lt([(0,0),(.03,0),(.035,.05),(.03,.05),(0,.006)],u,1.42,0.,WHITE,0.,12) for u in(.34,.45,.56,.67)]
for u,s_ in((.98,1.),):f.lt([(0,0),(.07,0),(.09,.04),(.085,.10),(.05,.15),(.055,.16),(.03,.20),(.012,.235),(0,.24)],u,1.05,.10,COP*1.08,0.,20);f.tb([(u+.08,1.10,.10),(u+.14,1.16,.10),(u+.165,1.22,.10)],.011,COP*1.08,0.,8);f.tb([(u-.08,1.09,.10),(u-.14,1.13,.10),(u-.13,1.20,.10),(u-.06,1.215,.10)],.009,COP*.9,0.,8)
for q in range(3):f.lt([(0,0),(.022,0),(.03,.07),(.027,.07),(0,.01)],.86+.10*q,1.05,.27,col('#a9c98a'),0.,12)
f=IL(-24.57,11.72,90);f.bx(-.62,.62,1.75,2.55,0,.05,IR2,0.,.014);f.bx(-.58,.58,1.79,2.51,.045,.056,SC_,0.,.004)
def drink(f,k,x,y,z,s_):          # 菜单上的小画：薄荷茶、奶昔、冰咖啡、蜜枣糕
    po=lambda P,c,q=0:f.flat([(x+a*s_,y+b*s_,z+.0006*q) for a,b in P],c);cr=col('#f6f1e4')
    if k<3:
        C=(col('#a9c98a'),col('#e9cf9f'),col('#8a5a3c'))[k];w0,w1,h=((.17,.25,.36),(.15,.23,.55),(.18,.24,.50))[k];po([(-w0-.03,-.42),(w0+.03,-.42),(w1+.03,-.42+h+.04),(-w1-.03,-.42+h+.04)],cr);po([(-w0,-.39),(w0,-.39),(w1-.01,-.42+h-.04),(-w1+.01,-.42+h-.04)],C,1)
        if k==0:[po([(u,-.04),(u+.10*e,.06),(u+.02*e,.20),(u-.05*e,.08)],col('#7fb56a'),2) for u,e in((.02,1),(-.05,-1),(.10,1))]
        if k==1:po([(w1*math.cos(t),.12+.15*math.sin(t)) for t in np.linspace(0,PI,11)],cr,2);po([(.06,.10),(.10,.10),(.20,.46),(.16,.46)],CORL,3);po([(-.10+.05*math.cos(t),.27+.04*math.sin(t)) for t in np.linspace(0,PI2,9)[:-1]],col('#a5623c'),3)
        if k==2:[po([(u-.06,v-.05),(u+.05,v-.06),(u+.06,v+.05),(u-.05,v+.06)],col('#cfe4e6'),2) for u,v in((-.08,-.02),(.07,-.08),(-.01,-.20))];po([(.03,.0),(.07,.0),(.15,.40),(.11,.40)],col('#8fd0cb'),3)
    else:po([(-.36,-.42),(.36,-.42),(.40,-.37),(-.40,-.37)],cr);po([(-.28,-.36),(.28,-.36),(.28,-.06),(-.28,-.06)],col('#c98a4f'),1);po([(-.28,-.24),(.28,-.24),(.28,-.19),(-.28,-.19)],cr,2);po([(-.30,-.06),(.30,-.06),(.26,.06),(-.26,.06)],col('#f0d9a8'),2);[po([(u+.06*math.cos(t),.10+.045*math.sin(t)) for t in np.linspace(0,PI2,11)[:-1]],col('#a5623c'),3) for u in(-.14,0.,.14)]
for i in range(4):drink(f,i,-.28+.56*(i%2),2.335-.36*(i//2),.0575,.40)
f.bx(-.62,.62,1.30,1.33,0,.24,OW,1.,.008,0);[f.lt([(0,0),(.022,0),(.03,.07),(.027,.07),(0,.01)],-.5+.11*i,1.33,.12,[col('#a9cbc6'),CRM,CORL][i%3],0.,12) for i in range(10)]
def pouf(f,x,z,c,r_=.27):f.lt([(0,.0),(r_*.86,.0),(r_*.97,.06),(r_,.18),(r_*.97,.32),(r_*.84,.39),(r_*.5,.42),(0,.425)],x,0,z,c,0.,26);[f.tb([(x+r_*q*math.cos(a),h,z+r_*q*math.sin(a)) for q,h in((.5,.424),(.84,.394),(.975,.322),(1.004,.18),(.975,.06))],.0055,c*.8,0.,5,False) for a in np.arange(8)*PI/4]
for x,z,k in((-19.72,11.45,0),(-19.66,9.35,1)):
    f=IL(x,z,0);rtab(f,.36,.50);[pouf(f,.68*math.cos(a),.68*math.sin(a),[CUS[0],CUS[2],CUS[1]][(i+k)%3]) for i,a in enumerate((.5+k,2.6+k,4.7+k))];vase(f,0,.50,0,.5,[CORL,TEAL][k]);[f.lt([(0,0),(.022,0),(.03,.07),(.027,.07),(0,.01)],.17*math.cos(a),.50,.17*math.sin(a),col('#a9c98a'),0.,12) for a in(1.2,3.4)]
mast(-14.45,12.58,180,2.46,(0,1,0))
f=Loc((-14.45,2.05,12.57),180,IH_);f.bx(-1.15,1.15,-.62,.72,0,.045,IR,0.,.014);f.bx(-1.09,1.09,-.56,.66,.04,.050,CREAM,0.,.006)          # 线路图
NL=[(-.88,-.24,'wave','#4b8799'),(-.55,.06,'leaf','#7fa85f'),(-.16,.06,'tower','#b98f62'),(.20,-.24,'pine','#4f8a68'),(.55,-.24,'blossom','#dc8f9c'),(.86,.14,'palm','#c98a3e')];c_=BLU          # 地名换成小图案：海浪、叶子、钟楼、松树、樱花、椰枣树、麦子
for (a,b,*_),(a2,b2,*_) in zip(NL,NL[1:]):f.tb([(a,b,.054),(a2,b2,.054)],.016,c_,0.,6)
f.tb([(-.16,.06,.053),(-.16,.40,.053),(.34,.40,.053)],.013,CORL,0.,6);NL+=[(.34,.40,'wheat','#d1a040')]
for i,(a,b,t,k_) in enumerate(NL):
    r_=.135 if t=='palm' else .115;[f.flat([(a+q*math.cos(u),b+q*math.sin(u),z_) for u in np.linspace(0,PI2,29)[:-1]],cc) for q,z_,cc in((r_+.014,.0715,col(k_)),(r_,.0722,CREAM))];icon(f,t,a,b,r_*1.45,.0730,col(k_),CREAM)
for x,z,h_,sd in((-18.75,1.86,1.55,1),(-18.55,12.12,1.5,2),(-11.0,12.1,1.5,5),(-10.0,1.82,1.4,7)):f=IL(x,z,0);ipot(f,0,0,.25,.42,[CORL,CRM,TEAL][sd%3]);ipalm(f,0,0,h_,11,sd)
# ---- 穿堂和屋外
board(T_,0.,5.57,1.06,0,2.9,.72,2)
for x in(-7.25,-2.35,2.35,7.25):tap(x,1.40,0)
for x in(11.2,10.3):tvm(x,13.02,0,0.,T_)
for X,z,I,n_ in((C1,Zc[0],(2,5),1),(C2,Zc[1],(3,7,11),2),(C3,Zc[2],(3,7),3)):
    for i in I:
        if i not in((1,5) if n_==1 else(2,6,10) if n_==2 else(2,6)):led(T_,mid(X)[i],z,n_)
led(T_,mid(C1)[4],Zc[0],1)
for X,z in((C1,Zc[0]),(C2,Zc[1]),(C3,Zc[2])):          # 布棚下一串小吊灯，晚上月台不会黑
    for i in range(0,len(X)-1,2):lant(mid(X)[i]+2.,2.74,z,1.05,.44,T_)
exec(open('/tmp/t/oaspass.py').read())

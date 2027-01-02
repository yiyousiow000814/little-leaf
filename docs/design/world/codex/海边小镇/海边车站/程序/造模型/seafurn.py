# 海边车站的家具和灯（由 seain.py 执行）。Loc：x 右，y 上，z 朝外；a=0 朝广场，90 朝南，180 朝轨道，270 朝北
GL2=mesh('glow2','paper');ROPE=col('#c8b48c');PALS=[col(c) for c in('#d5eadf','#e6efd6','#cbe4e2')]
def floatl(m,p,r_,top,k=0):          # 玻璃浮球灯：渔港的老浮球，外面一张绳网
    p=np.asarray(p,float);GL2.lathe([(r_*math.sin(t),-r_*math.cos(t)) for t in np.linspace(0,PI,13)],p,PALS[k%3],0.,20);q=r_*1.035
    for i in range(7):a=i*2*PI/7;m.tube([p+np.array([q*math.sin(t)*math.cos(a+.25*math.sin(t*2)),-q*math.cos(t),q*math.sin(t)*math.sin(a+.25*math.sin(t*2))]) for t in np.linspace(.12,PI-.1,9)],.0055,ROPE,0.,5,False)
    for h in(-.45,.45):rr=q*math.sqrt(1-h*h);m.tube([p+np.array([rr*math.cos(t),q*h,rr*math.sin(t)]) for t in np.linspace(0,2*PI,17)],.0055,ROPE,0.,5,False)
    m.lathe([(0,0),(.055,0),(.06,.03),(.045,.06),(0,.07)],p+UP*(r_-.01),OWD,1.,12);m.tube([p+UP*(r_+.05),(p[0],top,p[2])],.009,ROPE*.9,0.,6);LAMPIN.append([*p,r_/.2])
def pot(f,x,z,r_=.24,h=.42,c=CORL,y=0.):f.lt([(0,0),(r_*.72,0),(r_*.94,h*.8),(r_*1.06,h*.82),(r_*1.06,h),(r_*.92,h),(r_*.9,h*.9),(0,h*.9)],x,y,z,c,.2,20);f.lt([(r_*.84,h*.45),(r_*.885,h*.45),(r_*.91,h*.58),(r_*.86,h*.58)],x,y,z,CRM,0.,20)
def palm(f,x,z,h=1.5,n=11,seed=0,y=.38):          # 散尾葵：羽叶往外弯，小叶两边排开
    R=np.random.RandomState(seed);P_=mesh('plants','leaf');CC=[col(c) for c in('#86ad62','#779f5b','#9abd70','#6c9652')]
    for i in range(n):
        a=i*2.4+R.uniform(-.2,.2);tier=i/n;L=h*(1.-.35*tier)*R.uniform(.92,1.05);ben=.30+.75*tier;N=15
        pts=[np.array([math.cos(a)*ben*L*.62*t**1.5,L*(t*(1-.22*tier)-.34*(.5+tier)*t**2.6),math.sin(a)*ben*L*.62*t**1.5]) for t in np.linspace(0,1,N)];W0=[f.p(x+q[0],y+q[1],z+q[2]) for q in pts];f.m.tube(W0,[.011*(1-.055*j) for j in range(N)],col('#8fa862'),0.,5);c1=CC[R.randint(4)]
        for j in range(3,N):
            d=unit(W0[j]-W0[j-1]);sd=np.cross(d,UP);sd=unit(sd if np.linalg.norm(sd)>.05 else np.array([-math.sin(a),0,math.cos(a)]));t=j/(N-1);ll=.30*h/1.5*math.sin(PI*min(1,.18+t*.78))**.8
            for s_ in(-1,1):
                for o_ in(0.,.5):
                    b=W0[j]-(W0[j]-W0[j-1])*o_;m1=b+sd*s_*ll*.55+d*ll*.28+UP*.012;tip=b+sd*s_*ll*.92+d*ll*.62-UP*ll*.26;w=.0135;nn=unit(np.cross(m1-b,d)*s_);nn=nn if nn[1]>0 else -nn;c=np.clip(c1*R.uniform(.94,1.07),0,1)
                    P_.quad([b-d*w*.5,b+d*w*.5,m1+d*w,m1-d*w],c,0.,nn);P_.tri([m1-d*w,m1+d*w,tip],unit(nn+UP*.3),np.clip(c*1.05,0,1),np.zeros((3,2)),0.)
def bench2(f,w=1.6,back=True,y=0.):          # 候船长椅：弯弯的靠背，木条，蓝铁脚
    for e in(-1,1):
        x=e*(w/2-.12);f.tb([(x,0,.50),(x,.20,.45),(x,.40,.47)],.022,IR,0.,8);f.tb([(x,0,.02),(x,.22,.10),(x,.40,.08),(x,.66,.03),(x,.94,-.06)],.022,IR,0.,8);f.tb([(x,.385,.05),(x,.385,.50)],.020,IR,0.,8);f.tb([(x,.62,.04),(x,.64,.30),(x,.60,.46),(x,.42,.48)],.018,IR,0.,8);f.tb([(x,.20,.45),(x,.16,.27),(x,.22,.10)],.013,IR2,0.,6)
        for z in(.02,.50):f.lt([(0,0),(.035,0),(.03,.02),(0,.025)],x,0,z,IR2,0.,10)
    for i in range(5):z=.11+.085*i;f.bx(-w/2,w/2,.40+.012*math.cos((i-2)*.8)-.01,.43+.012*math.cos((i-2)*.8)-.01,z-.036,z+.036,vary(OW,.05),1.,.010)
    for i in range(5):h=.53+.092*i;zz=.055-.10*(h-.45)**1.3-.0;f.bx(-w/2,w/2,h-.038,h+.038,zz+.012,zz+.040,vary(OW,.05),1.,.010)
def awn(f,x0,x1,h,out=.62,drop=.30,y=0.):          # 蓝白条小布棚
    n=max(4,round((x1-x0)/.17))
    for i in range(n):
        a,b=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n;c=IR if i%2==0 else WHITE
        for s_ in(1,-1):f.flat([(a,h+.006*s_,.02),(b,h+.006*s_,.02),(b,h-drop+.006*s_,out),(a,h-drop+.006*s_,out)],c*(1 if s_>0 else .9),(0,out*s_,drop*s_))
        ce=(a+b)/2;rr=(b-a)/2;A=[(a,h-drop),(a,h-drop-.07)]+[(ce-rr*math.cos(t),h-drop-.07-rr*.7*math.sin(t)) for t in np.linspace(0,PI,7)[1:-1]]+[(b,h-drop-.07),(b,h-drop)]
        for s_ in(1,-1):f.flat([(u,v,out+.004*s_) for u,v in A],c*(1 if s_>0 else .92),(0,0,s_))
    f.tb([(x0,h-drop,out),(x1,h-drop,out)],.012,IR2,0.,6)
    for x in(x0+.02,x1-.02):f.tb([(x,h-drop,out-.02),(x,h-drop-.18,.03)],.010,IR2,0.,6)
def wclock(f,r_=.34,y=0.):          # 圆钟：像船上的圆窗，铜圈八颗钉
    A=np.linspace(0,2*PI,37);g=F(Tm(hi),0,0,0);P_=lambda q,t:f.p(r_*q*math.cos(t),y+r_*q*math.sin(t),.05)
    for a_,b_ in zip(A,A[1:]):
        for u_,w_ in((0.,.5),(.5,1.)):g.m.quad([P_(u_,a_),P_(w_,a_),P_(w_,b_),P_(u_,b_)],col('#fffaf0'),0.,f.d(0,0,1))
    f.tb([(r_*1.06*math.cos(t),y+r_*1.06*math.sin(t),.045) for t in A],.045,BRS,0.,10,False)
    for k in range(8):t=k*PI/4+PI/8;f.lt([(0,0),(.014,0),(0,.012)],r_*1.06*math.cos(t),y+r_*1.06*math.sin(t)+.03,.05,BRS*.8,0.,8)
    for k in range(12):t=k*PI/6;f.m.beam(f.p(r_*.74*math.cos(t),y+r_*.74*math.sin(t),.054),f.p(r_*.90*math.cos(t),y+r_*.90*math.sin(t),.054),.030 if k%3==0 else .016,.006,NAVY,0.,0.,up=f.d(0,0,1))
    if not globals().get('GLBX'):[f.m.beam(f.p(-.06*math.cos(t),y-.06*math.sin(t),.060),f.p(r_*l*math.cos(t),y+r_*l*math.sin(t),.060),w,.006,NAVY,0.,0.,up=f.d(0,0,1)) for t,l,w in((2.5,.55,.034),(1.15,.82,.022))]
    c=f.p(0,y,.05);n=f.d(0,0,1);CLOCKS.append([*[round(float(q),3) for q in c],float(r_),*[float(q) for q in n]]) if 0 else CLK2.append([*[round(float(q),3) for q in c],float(r_)]+([float(q) for q in n] if globals().get('GLBX') else []))
CLK2=[]
def seapic(f,w,h,kind,fr=OW):          # 海岸风景，平涂几层
    k=[.006];X=lambda u:u*w/2;Y=lambda v:v*h/2
    def poly(P,c):k[0]+=.0012;f.flat([(X(a),Y(b),k[0]) for a,b in P],c)
    def band(y0,y1,c,amp=0.,ph=0.,fq=3.):
        u=np.linspace(-1,1,17);k[0]+=.0012
        for a,b in zip(u,u[1:]):f.flat([(X(a),Y(y1),k[0]),(X(b),Y(y1),k[0]),(X(b),Y(min(1,y0+amp*math.sin(b*fq+ph))),k[0]),(X(a),Y(min(1,y0+amp*math.sin(a*fq+ph))),k[0])],c)
    disc_=lambda cx,cy,rx,ry,c:poly([(cx+rx*math.cos(t),cy+ry*math.sin(t)) for t in np.linspace(0,2*PI,17)[:-1]],c);asp=w/h
    sky=[col('#bfe2ea'),col('#f8d9b4'),col('#a9d3e6'),col('#dfe9e2')][kind%4];band(1,-1,sky);disc_(.45,.5,.12,.12*asp,col('#fff6dc'))
    for cx,cy,s_ in((-.45,.62,.9),(.1,.40,.6)):[disc_(cx+q*.13*s_,cy+(.05 if q==0 else 0),.12*s_,.07*asp*s_,WHITE) for q in(-1,0,1)]
    band(.05,-1,[col('#6fb2c4'),col('#8fa9b8'),col('#5aa3bd'),col('#7fbcc0')][kind%4]);band(-.15,-1,[col('#5aa0b8'),col('#7d98ac'),col('#4a92b0'),col('#6aacb4')][kind%4],.03,kind,9.)
    if kind%4==0:          # 灯塔
        poly([(.2,-1),(1,-1),(1,-.05),(.75,.10),(.45,-.05),(.3,-.4)],col('#9dba78'));poly([(.56,.0),(.70,.0),(.67,.52),(.59,.52)],WHITE);poly([(.575,.17),(.685,.17),(.68,.30),(.58,.30)],CORL);poly([(.585,.52),(.675,.52),(.675,.64),(.585,.64)],col('#ffe7a8'));poly([(.565,.64),(.695,.64),(.63,.76)],CORL)
    if kind%4==1:          # 帆船
        for cx,cy,s_ in((-.35,-.30,1.),(.35,-.10,.55)):poly([(cx-.24*s_,cy),(cx+.26*s_,cy),(cx+.16*s_,cy-.14*s_),(cx-.18*s_,cy-.14*s_)],CORL);poly([(cx,cy+.05*s_),(cx,cy+.78*s_),(cx-.25*s_,cy+.05*s_)],WHITE);poly([(cx+.03*s_,cy+.05*s_),(cx+.03*s_,cy+.64*s_),(cx+.24*s_,cy+.05*s_)],col('#f6e2bd'))
    if kind%4==2:          # 沙滩和太阳伞
        band(-.35,-1,SAND,.05,1.,4.)
        for cx,c in((-.5,CORL),(.05,IR),(.55,SUNY)):poly([(cx-.01,-.75),(cx+.01,-.75),(cx+.01,-.25),(cx-.01,-.25)],WHITE);poly([(cx-.20,-.32),(cx+.20,-.32),(cx+.11,-.13),(cx,-.08),(cx-.11,-.13)],c)
    if kind%4==3:          # 海边的火车
        poly([(-1,-1),(1,-1),(1,-.25),(.3,-.15),(-1,-.35)],col('#a9c07c'));poly([(-1,-.42),(1,-.28),(1,-.34),(-1,-.48)],col('#8a7a66'))
        for cx in(-.62,-.22,.18):t=lambda x,y:(x,y+(x+1)*.07);poly([t(cx,-.42),t(cx+.37,-.42),t(cx+.37,-.12),t(cx,-.12)],IR);poly([t(cx,-.17),t(cx+.37,-.17),t(cx+.37,-.10),t(cx,-.10)],CRM);[poly([t(cx+.05+.11*i,-.30),t(cx+.13+.11*i,-.30),t(cx+.13+.11*i,-.20),t(cx+.05+.11*i,-.20)],col('#e9f2ee')) for i in range(3)]
    for e in(-1,1):f.bx(e*(w/2+.03)-.035,e*(w/2+.03)+.035,-h/2-.065,h/2+.065,0,.045,fr,1. if fr is OW else 0.,.010,1);f.bx(-w/2,w/2,e*(h/2+.03)-.035,e*(h/2+.03)+.035,0,.045,fr,1. if fr is OW else 0.,.010)
SP=0
def signp(t,x,y,z,a,h,w=None):          # 搪瓷牌：蓝底奶白字、铜钉
    w=w or len(t)*h*1.12+h*1.3;f=Loc((x,y,z),a,mesh('things') if SP else mesh('signm'));f.bx(-w/2,w/2,-h*.92,h*.92,-.004,.020,IR,0.,.010,0);f.bx(-w/2+.018,w/2-.018,-h*.92+.018,h*.92-.018,.018,.0225,CRM,0.,.0,0)
    for e in(-1,1):f.lt([(0,0),(.011,0),(0,.010)],e*(w/2-.05),0,.024,BRS,0.,8)
    SIGN3.append([t,*[float(v) for v in f.p(0,0,.026)],a,h])
# ---- 大厅
F=lambda m,x,y,z,a=0.:Loc((x,y,z),a,m)
def ledlamp(f,x,y,z):          # 现代小台灯：白色细杆，圆罩
    c=col('#eef0ea');f.lt([(0,0),(.065,0),(.065,.014),(0,.016)],x,y,z,c,0.,20);f.tb([(x,y+.01,z),(x,y+.25,z)],.009,c,0.,10);f.lt([(0,.30),(.03,.298),(.085,.245),(.088,.238),(.0,.25)],x,y,z,IR,0.,24);mesh('glow3','paper').lathe([(0,.236),(.078,.238),(0,.246)],f.p(x,y,z),col('#ffe9b8'),0.,20)
# 玻璃浮球灯：三串，从天花挂下来，高低错开
for cx,sd in((-4.6,0),(.35,1),(4.9,2)):
    for i,(dx,dz,h,r_) in enumerate(((0,0,-3.35,.25),(.62,.30,-2.35,.19),(-.55,.28,-2.75,.21),(-.35,-.38,-1.55,.17),(.45,-.42,-1.05,.19),(.05,.12,-.35,.15))):floatl(hf,(cx+dx*(1 if sd%2 else -1),h+.12*sd,16.15+dz),r_,CE-.24,i+sd)
    hf.beam((cx-.75,CE-.24,16.15),(cx+.75,CE-.24,16.15),.09,.07,OWD,1.,.012)
for x in(-6.,-3.,0.,3.,6.):floatl(hf,(x,2.28,10.5),.16,CE-.12,int(x))
for x in(-6.4,-5.0):floatl(hf,(x,PM-.95,12.2),.15,PM-.24,1)          # 中层平台底下
for x,z in((-1.,10.5),(5.6,10.5)):floatl(hf,(x,-.95,10.5),.16,-.28,2) if x>2 else None
# 售票处：两个窗口，石台、木框、上面蓝白条的小布棚
OX0,OX1=-10.6,-7.85;OF=mesh('offin');OW_=room(OF,OX0,OX1,13.6,ZB_,PG,PM-.30,dict(右=[(14.35,15.75,PG+1.0,PG+2.55,'无'),(16.25,17.65,PG+1.0,PG+2.55,'无')],前=[w6(-8.6,PG)]));OF.quad([(OX0,PG+.01,13.6),(OX1,PG+.01,13.6),(OX1,PG+.01,ZB_),(OX0,PG+.01,ZB_)],OWD*1.15,1.3+.14,UP);ceilw(OF,OX0,OX1,13.6,ZB_,PM-.30,[-9.2])
of=mesh('offf')
for z0,z1 in((14.35,15.75),(16.25,17.65)):
    thick(OF,OX1,HA,z0,z1,PG+1.0,PG+2.55);zc=(z0+z1)/2;f=F(hf,HA,PG,zc,90)
    f.bx(-.86,.86,.985,1.035,-.27,.30,SG*1.05,.35,.016,0);f.bx(-.74,.74,.10,.985,.0,.10,IR,0.,.012)
    for i in range(4):f.bx(-.70+.35*i+.03,-.35+.35*i-.03,.20,.88,.095,.118,IR*1.06,0.,.014,1)
    for e in(-1,1):f.bx(e*.80-.07,e*.80+.07,.0,2.86,.0,.10,IR,0.,.014,1);f.tb([(e*.52,.72,.10),(e*.52,.80,.20),(e*.52,.97,.24)],[.03,.026,.02],IR2,0.,8)
    f.bx(-.92,.92,2.60,2.86,.0,.10,IR,0.,.014,0);f.bx(-.62,.62,2.64,2.82,.09,.112,CRM,0.,.008,0)
    awn(f,-.95,.95,3.16,.72,.30)
    g=mesh('hallf_clear','clear');xg=HA-.14;g.quad([(xg,PG+1.16,z0),(xg,PG+1.16,z1),(xg,PG+2.55,z1),(xg,PG+2.55,z0)],LGLASS,0.,(1,0,0))
    _mt=col('#c3cfd0')          # 现代的玻璃柜台：整块玻璃，细钢边，下面留一条递东西的缝
    for z in(z0+.015,z1-.015):hf.beam((xg,PG+1.035,z),(xg,PG+2.55,z),.03,.04,_mt,0.,.006,up=(1,0,0))
    for h in(PG+1.165,PG+2.535):hf.beam((xg,h,z0),(xg,h,z1),.035,.028,_mt,0.,.006)
    for z in(zc-.42,zc+.42):hf.tube([(HA-.03,PG+1.036,z),(HA-.03,PG+1.045,z)],.055,_mt,0.,20);hf.tube([(HA-.03,PG+1.045,z),(HA-.03,PG+1.20,z),(HA-.01,PG+1.235,z)],.008,col('#3b474d'),0.,8)          # 小话筒
    f.bx(-.07,.07,1.036,1.052,.10,.24,col('#22323b'),0.,.006);f.bx(-.055,.055,1.052,1.0535,.115,.19,col('#7fb9c4'),0.,0.)          # 刷卡器
    # 里面：桌面、票箱、小台灯
    d=F(of,OX1-.02,PG,zc,90);d.bx(-.72,.72,.88,.93,-.62,-.02,OW,1.,.012,0)
    for e in(-1,1):d.bx(e*.66-.03,e*.66+.03,0,.88,-.58,-.06,OW*.9,1.,.01,1)
    for j in range(3):d.bx(-.50+.17*j,-.35+.17*j,.93,1.08,-.50,-.30,vary([CRM,SGT[0],CORL][j],.02),0.,.008,1);d.bx(-.48+.17*j,-.37+.17*j,1.08,1.10,-.47,-.33,[CORL,SUNY,CRM][j],0.,.002)
    ledlamp(d,.50,.93,-.42);d.bx(-.02,.34,.93,.945,-.34,-.16,_mt,0.,.004);d.bx(.13,.19,.94,1.06,-.27,-.25,_mt,0.,.004);d.bx(-.06,.38,1.05,1.31,-.262,-.245,col('#22323b'),0.,.008);d.bx(-.045,.365,1.065,1.295,-.264,-.2625,col('#7fb9c4'),0.,0.)
b_=F(of,OX0,PG,15.9,90);shelf(b_,3.6,2.5,.34,(.06,.52,.98,1.44,1.90),OW)
for j,y in enumerate((.52,.98,1.44,1.90)):
    books(b_,-1.7,-.35+.2*(j%2),y,.27,j,.30)
    for q in range(4):b_.bx(.15+.36*q,.45+.36*q,y,y+.20+.05*((q+j)%3),.06,.28,[SGT[1],CRM,CORL,OW*1.05][(q+j)%4],0.,.010)
floatl(of,(-9.2,PM-1.02,16.),.17,PM-.42,0)
# 售票处和中层的两扇木门（关着）
def cdoor(m,x,y,z,a,w=.98,h=2.15,c=IR,sg=None):          # 关着的门：框、三块嵌板、铜把手
    f=F(m,x,y,z,a)
    for e in(-1,1):f.bx(e*(w/2+.05)-.06,e*(w/2+.05)+.06,0,h+.10,0,.07,WHITE,0.,.012,1)
    f.bx(-w/2-.17,w/2+.17,h+.06,h+.20,0,.09,WHITE,0.,.014,0);f.bx(-w/2,w/2,.012,h+.02,0,.032,c,0.,.004,1)
    for y0,y1 in((.14,.78),(.92,1.42),(1.54,h-.10)):f.bx(-w/2+.12,w/2-.12,y0,y1,.030,.048,c*1.07,0.,.014,1)
    f.bx(w/2-.10,w/2-.05,.98,1.14,.032,.040,BRS,0.,.003);f.tb([(w/2-.075,1.06,.03),(w/2-.075,1.06,.085),(w/2-.19,1.06,.09)],.012,BRS,0.,8)
    if sg:SIGN3.append([sg,*[float(v) for v in f.p(0,h+.13,.092)],a,.075])
for z0,z1 in((14.35,15.75),(16.25,17.65)):SIGN3.append(['售票',HA+.116,PG+2.73,(z0+z1)/2,90,.13])
cdoor(hf,HA,PG,10.5,90,.98,2.15,IR,'工作人员');cdoor(hf,HA,PM,12.95,90,.98,2.15,IR,'站长室');cdoor(hf,HA,0.,10.4,90,.98,2.15,IR,'工作人员')
wclock(F(hf,HA,PG+4.35,16.,90),.42)
# 翻牌时刻表：挂在南墙拱门上面，一进门就看得到
def swaprun(fn,o,a):          # 用沿 x 的零件，整个转过去
    n0={k:len(q.v) for k,q in M.items()};fn();t=math.radians(a);R=np.array([[math.cos(t),0,math.sin(t)],[0,1,0],[-math.sin(t),0,math.cos(t)]])
    for k,q in M.items():
        for i in range(n0.get(k,0),len(q.v)):q.v[i]=np.asarray(q.v[i])@R.T+np.asarray(o,float);q.n[i]=np.asarray(q.n[i])@R.T
BT=(HB_-.02,PG+4.05,15.9);
def eboard(f,w=3.2,h=1.5):          # 电子屏时刻表：薄薄的深色屏，海蓝细边
    SC=col('#18262e');f.bx(-w/2,w/2,-h/2,h/2,0,.15,IR2,0.,.02);f.bx(-w/2+.045,w/2-.045,-h/2+.045,h/2-.045,.10,.158,SC,0.,.006);f.bx(-w/2+.05,w/2-.05,h/2-.30,h/2-.05,.150,.160,col('#2f7f91'),0.,0.)
    T=('10:20 10:45 11:05 11:30 12:10'.split(),'小叶镇 旧城区 小叶镇 森林镇 旧城区'.split(),list('12132'),['准点']*5)
    for i in range(1,5):y=h/2-.30-.235*i;f.bx(-w/2+.10,w/2-.10,y-.003,y+.003,.150,.1595,col('#35505c'),0.,0.)
    for x,hd,c,t in((-1.14,'时间','#ffd58a',T[0]),(-.18,'开往','#f6f1e4',T[1]),(.62,'站台','#9fd8de',T[2]),(1.18,'状态','#a9dca0',T[3])):
        SIGN3.append([hd,*[round(float(q),3) for q in f.p(x,h/2-.175,.164)],f.a,.115,'#f6f1e4'])
        for i,s_ in enumerate(t):SIGN3.append([s_,*[round(float(q),3) for q in f.p(x,h/2-.4175-.235*i,.162)],f.a,.135,c])
eboard(F(hf,BT[0],BT[1],BT[2],-90))
def mural(f,w,h):          # 蓝白花砖画：海湾、灯塔、火车沿着岸走
    Bz=[col(c) for c in('#f4f1e6','#cfe2e4','#a5cbd3','#74abbd','#4d8fa3','#386f86')];k=[.012];X=lambda u:u*w/2;Y=lambda v:v*h/2
    def poly(P,c):k[0]+=.0009;f.flat([(X(a),Y(b),k[0]) for a,b in P],c)
    def area(top,c,lo=-1.,u0=-1.,u1=1.,n=32):
        k[0]+=.0009;u=np.linspace(u0,u1,n+1)
        for a,b in zip(u,u[1:]):f.flat([(X(a),Y(lo),k[0]),(X(b),Y(lo),k[0]),(X(b),Y(max(lo,top(b))),k[0]),(X(a),Y(max(lo,top(a))),k[0])],c)
    el=lambda cx,cy,rx,ry,c,n=18:poly([(cx+rx*math.cos(t),cy+ry*math.sin(t)) for t in np.linspace(0,2*PI,n+1)[:-1]],c);ap=w/h
    poly([(-1,-1),(1,-1),(1,1),(-1,1)],Bz[0]);el(.30,.52,.10,.10*ap,Bz[1]);el(.30,.52,.075,.075*ap,Bz[0])
    for cx,cy,z in((-.62,.62,1.),(-.05,.72,.7),(.72,.66,.9)):[el(cx+q*.07*z,cy+.03*(q==0),.065*z,.045*ap*z,Bz[1]) for q in(-1.2,0,1.2)]
    area(lambda u:.16+.13*math.sin(u*2.2+1)+.05*math.sin(u*6),Bz[1]);area(lambda u:.04+.09*math.sin(u*3.1-.5)+.03*math.sin(u*9),Bz[2]);poly([(-1,-1),(1,-1),(1,-.06),(-1,-.06)],Bz[3]);poly([(-1,-1),(1,-1),(1,-.35),(-1,-.35)],Bz[3]*.97)
    for i in range(26):u=-.95+.075*i+.03*((i*7)%3);v=-.16-.055*((i*5)%7);poly([(u,v),(u+.05,v+.014),(u+.10,v),(u+.05,v-.010)],Bz[2])
    area(lambda u:-.10+.42*max(0,(-u-.35))**.8+.03*math.sin(u*17),Bz[4],-1.,-1.,-.35);area(lambda u:-.55-.42*(u+.1)+.03*math.sin(u*12),Bz[4],-1.,-1.,.9);area(lambda u:-.66-.40*(u+.1)+.03*math.sin(u*9+1),Bz[5],-1.,-1.,.75)
    for i,u in enumerate((-.93,-.83,-.74,-.64,-.56)):b=-.02+.42*max(0,(-u-.35))**.8-.10;s_=.040;poly([(u-s_,b),(u+s_,b),(u+s_,b+.15),(u-s_,b+.15)],Bz[0]);poly([(u-s_*1.25,b+.15),(u+s_*1.25,b+.15),(u,b+.26)],Bz[3]);poly([(u-.010,b+.02),(u+.012,b+.02),(u+.012,b+.10),(u-.010,b+.10)],Bz[4])
    poly([(.62,-.12),(.98,-.12),(.98,.0),(.86,.06),(.72,.03)],Bz[4]);poly([(.80,.02),(.88,.02),(.865,.50),(.815,.50)],Bz[0]);[poly([(.805,a),(.875,a),(.872,a+.08),(.808,a+.08)],Bz[4]) for a in(.12,.30)];poly([(.815,.50),(.865,.50),(.865,.58),(.815,.58)],Bz[1]);poly([(.805,.58),(.875,.58),(.84,.67)],Bz[5])
    for cx,cy,z in((.05,-.22,1.1),(.42,-.14,.7),(-.16,-.10,.5)):poly([(cx-.10*z,cy),(cx+.11*z,cy),(cx+.07*z,cy-.08*z),(cx-.07*z,cy-.08*z)],Bz[5]);poly([(cx,cy+.02),(cx,cy+.42*z),(cx-.10*z,cy+.02)],Bz[0]);poly([(cx+.012,cy+.02),(cx+.012,cy+.34*z),(cx+.09*z,cy+.02)],Bz[1])
    t=lambda u:-.50-.42*(u+.1);poly([(-1,t(-1)-.05),(.80,t(.8)-.05),(.80,t(.8)-.09),(-1,t(-1)-.09)],Bz[0])
    for i in range(5):u=-.52+.17*i;poly([(u,t(u)-.02),(u+.155,t(u+.155)-.02),(u+.155,t(u+.155)+.15),(u,t(u)+.15)],Bz[0]);poly([(u+.008,t(u)+.07),(u+.147,t(u+.155)+.07),(u+.147,t(u+.155)+.125),(u+.008,t(u)+.125)],Bz[4]);[poly([(u+.045*q+.002,t(u+.045*q)+.06),(u+.045*q+.006,t(u+.045*q)+.06),(u+.045*q+.006,t(u+.045*q)+.13),(u+.045*q+.002,t(u+.045*q)+.13)],Bz[0]) for q in(1,2)]
    k[0]+=.001;n=round(w/.2);nj=round(h/.2)          # 砖缝
    for i in range(1,n):x=-w/2+w*i/n;f.flat([(x-.0025,-h/2,k[0]),(x+.0025,-h/2,k[0]),(x+.0025,h/2,k[0]),(x-.0025,h/2,k[0])],Bz[1]*.94)
    for j in range(1,nj):y=-h/2+h*j/nj;f.flat([(-w/2,y-.0025,k[0]),(w/2,y-.0025,k[0]),(w/2,y+.0025,k[0]),(-w/2,y+.0025,k[0])],Bz[1]*.94)
    for s_ in(-1,1):          # 边：一圈蓝花砖
        for i in range(round(w/.16)+2):
            u=-w/2-.08+.16*i*(w+.16)/(.16*(round(w/.16)+1));f.bx(u-.078,u+.078,s_*(h/2+.08)-.078,s_*(h/2+.08)+.078,0,.026,CRM,0.,.006);f.flat([(u,s_*(h/2+.08)-.055,.0275),(u+.055,s_*(h/2+.08),.0275),(u,s_*(h/2+.08)+.055,.0275),(u-.055,s_*(h/2+.08),.0275)],IR if i%2 else CORL)
        m_=round(h/.16)
        for i in range(m_):v=-h/2+h*(i+.5)/m_;f.bx(s_*(w/2+.08)-.078,s_*(w/2+.08)+.078,v-h/m_/2+.002,v+h/m_/2-.002,0,.026,CRM,0.,.006);f.flat([(s_*(w/2+.08),v-.055,.0275),(s_*(w/2+.08)+.055,v,.0275),(s_*(w/2+.08),v+.055,.0275),(s_*(w/2+.08)-.055,v,.0275)],IR if i%2 else CORL)
mural(F(hf,HA,-1.55,16.15,90),3.3,1.75)
TT_=mesh('hin_t');cn=lambda a,b,o,y,k=1.:cornice(TT_,a,b,o,y,WHITE,k)
for a,b,o in(((HA,ZB_),(HB_,ZB_),(0,-1)),((HA,14.1),(HA,ZB_),(1,0)),((HB_,14.1),(HB_,ZB_),(-1,0))):cn(a,b,o,-.30,.8);cn(a,b,o,CE-.25,.95)
cn((HA,ZB_),(HB_,ZB_),(0,-1),PM-.34,.8);cn((HA,14.1),(HA,ZB_),(1,0),PM-.34,.8);cn((HB_,14.1),(HB_,ZB_),(-1,0),PM-.34,.8)
cn((HA,ZA_),(HB_,ZA_),(0,1),CE-.25,.95)
for x in(-1.4,1.4,-7.0,7.1):          # 壁柱：从楼下的腰线一直到天花
    for y0,y1 in((PM-.18,-.32),(-.12,CE-.28)):TT_.beam((x,y0,ZB_-.03),(x,y1,ZB_-.03),.30,.07,WHITE*.99,0.,.012,up=(0,0,1));[TT_.box((.40,.12,.12),(x,y,ZB_-.05),WHITE,0.,.014) for y in(y0+.08,y1-.07)]
# 冲浪板架：中层平台底下
f=F(hf,HA,PG,12.25,90)
for y in(.42,1.55):f.bx(-1.35,1.35,y-.035,y+.035,.04,.10,OW,1.,.01,0);[f.tb([(x,y,.10),(x,y,.34),(x,y+.05,.36)],.014,IR,0.,8) for x in np.linspace(-1.3,1.3,6)]
def surf(f,x,z,c,c2,h=2.15,w=.27,tilt=.12):
    P=[(w*math.sin(PI*min(1,t**.80))**.62*(1 if t>.02 else .3),h*t) for t in np.linspace(.0,1,17)];L=[(-u,v) for u,v in P]+[(u,v) for u,v in P[::-1]]
    Q=lambda u,v,q:(x+u,v+.03,z-tilt*v/h+q);dz=.028
    for s_ in(1,-1):f.flat([Q(u,v,dz*s_) for u,v in L],c,(0,tilt/h*s_,s_))
    for (a,b),(a1,b1) in zip(P,P[1:]):
        for e in(-1,1):f.m.quad([f.p(*Q(e*a,b,dz)),f.p(*Q(e*a1,b1,dz)),f.p(*Q(e*a1,b1,-dz)),f.p(*Q(e*a,b,-dz))],c*.95,0.,f.d(e,0,0))
    f.flat([Q(u,v,dz+.002) for u,v in((-.035,.1),(.035,.1),(.035,h-.12),(-.035,h-.12))],c2)
    wv=lambda v:float(np.interp(v,[b for _,b in P],[a for a,_ in P]))-.004;f.flat([Q(u,v,dz+.003) for u,v in((-wv(h*.62),h*.62),(wv(h*.62),h*.62),(wv(h*.70),h*.70),(-wv(h*.70),h*.70))],c2)
for i,(c,c2) in enumerate(((WHITE,IR),(SUNY,WHITE),(SGT[0],CORL),(CORL*1.04,CRM),(WHITE,SUNY))):surf(f,-1.04+.52*i,.33,c,c2,2.0+.08*(i%3))
signp('冲浪板寄放',HA,PG+2.78,12.25,90,.15)
# 海岸立体图：桌上一片海和岸，小房子、灯塔、铁轨
f=F(hf,-.55,PG,12.95)
for e in(-1,1):
    for z in(-.45,.45):f.tb([(e*.95,0,z),(e*.92,.72,z*.95)],[.045,.035],OW,1.,10)
f.bx(-1.10,1.10,.70,.80,-.62,.62,OW,1.,.018);f.bx(-1.0,1.0,.80,.815,-.52,.52,col('#6fb4c6'),0.,.0)
for e in(-1,1):f.bx(-1.08,1.08,.80,.87,e*.57-.03,e*.57+.03,OWD*1.1,1.,.010,0);f.bx(e*1.05-.03,e*1.05+.03,.80,.87,-.6,.6,OWD*1.1,1.,.010,2)
coast=lambda u:-.12+.16*math.sin(u*2.6+.4)+.06*math.sin(u*6.1);U=np.linspace(-1.02,1.02,33)
for off,h0,h1,c in((.14,.815,.822,col('#93ccd2')),(.06,.822,.832,SAND),(.0,.832,.852,col('#a9c97e')),(-.12,.852,.885,col('#96bb70')),(-.24,.885,.930,col('#84aa63'))):
    for a,b in zip(U,U[1:]):za,zb=coast(a)+off*(1+.5*math.sin(a*3)),coast(b)+off*(1+.5*math.sin(b*3));f.flat([(a,h1,-.54),(b,h1,-.54),(b,h1,max(zb,-.53)),(a,h1,max(za,-.53))],c,(0,1,0));f.m.quad([f.p(a,h0,max(za,-.53)),f.p(b,h0,max(zb,-.53)),f.p(b,h1,max(zb,-.53)),f.p(a,h1,max(za,-.53))],c*.88,0.,f.d(0,0,1))
Rm=np.random.RandomState(4)
for i in range(46):u=Rm.uniform(-.9,.9);z=coast(u)-Rm.uniform(.015,.11);s_=Rm.uniform(.018,.028);a=Rm.choice((0,90))+12;g=f.sub(u,.85,z,a);g.bx(-s_,s_,0,s_*1.4,-s_*.8,s_*.8,vary(CRM,.03),0.,.0);[g.flat([(-s_*1.1,s_*1.4,e*s_*.95),(s_*1.1,s_*1.4,e*s_*.95),(s_*1.1,s_*2.2,0),(-s_*1.1,s_*2.2,0)],TILE,(0,.7,e*.7)) for e in(-1,1)]
f.tb([(u,.858+.03*max(0,-math.sin(u)),coast(u)-.13-.05*math.cos(u*2)) for u in np.linspace(-1.,.62,20)],.006,col('#6b5a4c'),0.,5,False);g=f.sub(.80,.832,coast(.8)+.02);g.lt([(0,0),(.022,0),(.015,.12),(0,.12)],0,0,0,WHITE,0.,12);g.lt([(0,0),(.018,0),(0,.022)],0,.135,0,CORL,0.,12);g.lt([(0,0),(.011,0),(.011,.016),(0,.016)],0,.12,0,SUNY,0.,10)
for u,z,s_ in((-.5,.33,.05),(.15,.38,.04),(.55,.30,.045)):g=f.sub(u,.816,z,Rm.uniform(-40,40));g.flat([(-s_,.012,0),(s_,.012,0),(s_*.7,0,0),(-s_*.7,0,0)],CORL);g.flat([(0,.015,0),(0,.085,0),(s_*.8,.015,0)],WHITE);g.flat([(0,.015,-.001),(0,.085,-.001),(s_*.8,.015,-.001)],WHITE,(0,0,-1))
mesh('hallf_clear','clear').box((2.06,.005,1.10),f.p(0,.872,0),LGLASS,0.,0.,f.A) if 0 else None
# 长椅和花盆：门和门之间
for x in(-2.24,2.24):bench2(F(hf,x,PG,ZB_-.03,180),1.4)
bench2(F(hf,6.45,PG,ZB_-.03,180),1.7)
for x,z,sd in((-7.2,17.85,1),(9.15,17.75,2),(9.1,14.35,3)):f=F(hf,x,PG,z);pot(f,0,0,.27,.46,CORL if sd!=2 else CRM*.96);palm(f,0,0,1.55,9,sd,.40)
# 帆船模型：中层平台的转角，上楼时迎面看到
f=F(hf,-6.85,PM,10.35,90);f.bx(-.95,.95,.0,.50,-.40,.34,OW,1.,.016);f.bx(-.88,.88,.08,.42,.33,.352,IR,0.,.012,0);f.bx(-1.0,1.0,.50,.55,-.45,.40,OWD,1.,.014,0)
g=f.sub(0,.60,0);HU=np.linspace(-.86,.90,19);hw_=lambda u:.19*(1-abs((u+.05)/.96)**2.6);ky=lambda u:.0+.13*max(0,(u-.35))**1.3*1.6+.05*max(0,-u-.5);dy=lambda u:.27+.10*(u/.9)**2
def hullrow(u):w=hw_(u);return [g.p(u,ky(u)+(dy(u)-ky(u))*t,s_*w*math.sin(min(1,t**.6)*PI/2)) for s_,t in [(-1,q) for q in(1,.75,.5,.25,.08)]+[(1,q) for q in(.0,.08,.25,.5,.75,1)]]
RW=[hullrow(u) for u in HU]
for i,(A_,B_) in enumerate(zip(RW,RW[1:])):
    for j in range(10):
        q=[A_[j],B_[j],B_[j+1],A_[j+1]];n=np.cross(q[1]-q[0],q[3]-q[0]);ce=sum(q)/4-g.p(HU[i],.25,0);n=unit(n) if n@ce>0 else unit(-n);hf.quad(q,(WHITE if j in(0,1,8,9) else IR if j in(2,7) else CORL),0.,n)
    hf.quad([A_[0],B_[0],B_[-1],A_[-1]],vary(OW,.03),1.,UP)
for j in(0,-1):hf.tube([r_[j]+UP*.012 for r_ in RW],.012,OWD,1.,6)
g.bx(-.50,-.12,.27,.36,-.10,.10,OW*1.05,1.,.012);g.bx(-.53,-.09,.36,.375,-.12,.12,WHITE,0.,.006);[g.bx(-.42+.13*i,-.34+.13*i,.295,.34,.099,.104,NAVY,0.,0.) for i in range(3)]
g.tb([(.12,.28,0),(.12,1.78,0)],[.018,.010],OWD,1.,8);g.tb([(.12,.52,0),(-.72,.50,0)],.012,OWD,1.,8);g.tb([(.90,.37,0),(1.22,.48,0)],.011,OWD,1.,8)
def sail(P,c,b=.10):          # 鼓起来的帆
    n=8;A_,B_,C_=[np.array(p,float) for p in P];V=lambda i,j:A_+(B_-A_)*i/n+(C_-A_)*j/n;bz=lambda i,j:b*math.sin(PI*i/n)*.6+b*math.sin(PI*j/n)*.6
    for i in range(n):
        for j in range(n-i):
            for T in([(i,j),(i+1,j),(i,j+1)],[(i+1,j),(i+1,j+1),(i,j+1)] if i+j<n-1 else None):
                if T is None:continue
                q=[g.p(*(V(a,b_)+[0,0,bz(a,b_)])) for a,b_ in T];nn=unit(np.cross(q[1]-q[0],q[2]-q[0]));[hf.tri(q,nn*s_,c*(1 if (i+j)%4 else .985),np.zeros((3,2)),0.) for s_ in(1,-1)]
sail([(.09,.56,0),(-.68,.54,0),(.10,1.66,0)],CRM);sail([(.18,.50,.01),(1.16,.49,.01),(.13,1.58,.0)],WHITE,.13)
for a,b in(((.12,1.76,0),(1.20,.48,0)),((.12,1.76,0),(-.84,.38,0)),((.12,1.6,0),(.05,.33,.18)),((.12,1.6,0),(.05,.33,-.18))):g.tb([a,b],.0028,ROPE,0.,4)
g.flat([(.12,1.80,0),(-.10,1.77,0),(.12,1.72,0)],CORL);g.flat([(.12,1.80,-.001),(-.10,1.77,-.001),(.12,1.72,-.001)],CORL,(0,0,-1))
for u in(-.5,.5):f.bx(u-.04,u+.04,.55,.66,-.13,.13,OWD,1.,.01,2)
# 画：楼梯边、走廊
for x,k in((-1.6,0),(.2,1),(2.0,3)):seapic(F(hf,x,PG+2.35+0.,ZA_+.0),1.1,.8,k) if 0 else None
for x,k in((-4.55,2),(4.55,1)):seapic(F(hf,x,1.55,ZA_),.72,1.0,k)
seapic(F(hf,HA,1.6,11.35,90) if 0 else F(hf,HA,PM+1.72,11.45,90),1.2,.85,3);seapic(F(hf,1.9,-4.55+.35,ZA_),1.5,1.0,0);seapic(F(hf,-1.2,-3.1+.9,ZA_),1.3,.9,3);seapic(F(hf,6.3,PG+2.35,ZA_),1.5,1.05,2);bench2(F(hf,6.3,PG,ZA_+.03),1.6)
for x in(-4.5,0.,4.5):pass
bench2(F(hf,0.,0.,ZA_+.03),1.7)          # 走廊上，两扇门中间
f=F(hf,-7.15,0.,9.75);pot(f,0,0,.24,.42,CRM*.96);palm(f,0,0,1.35,8,5,.36)
# ---- 寄物走廊：大厅到小店
PX_=(9.85,14.35);PZ=(13.7,ZB_);pin=mesh('passin');pf=mesh('passf');PH=PM-.30
room(pin,*PX_,*PZ,PG,PH,dict(前=[w6(11.8,PG)],左=[(14.9,16.9,PG,PG+2.7,'洞')],右=[(14.9,16.9,PG,PG+2.7,'洞')]));thick(pin,HB_,PX_[0],14.9,16.9,PG,PG+2.7);thick(pin,PX_[1],14.85,14.9,16.9,PG,PG+2.7)
ceilw(pin,*PX_,*PZ,PH,[11.35,12.85]);cement(pin,*PX_,*PZ,yf0,.42,None,CRM*.90,CORL);[cement(pin,a,b,14.9,16.9,yf0-.001,.40,None,None,None,False) for a,b in((HB_,PX_[0]),(PX_[1],14.85))]
for a,b,o in(((PX_[0],PZ[0]),(PX_[1],PZ[0]),(0,1)),((PX_[0],PZ[1]),(11.1,PZ[1]),(0,-1)),((12.5,PZ[1]),(PX_[1],PZ[1]),(0,-1)),((11.1,PZ[1]),(12.5,PZ[1]),(0,-1))):dado(pin,a,b,o,PG,.88 if a[0]==11.1 else 1.16)
for x,o in((PX_[0],1),(PX_[1],-1)):
    for a,b in((PZ[0],14.72),(17.08,PZ[1])):dado(pin,(x,a),(x,b),(o,0),PG)
def lock2(f,w,h=1.95,d=.46,nx=6):          # 寄物柜：换衣亭那样的竖条门，蓝白相间，每格一颗圆铜牌
    f.bx(-w/2,w/2,.0,.10,.02,d-.04,NAVY,0.,.006);f.bx(-w/2,w/2,.10,h,0,d-.03,WHITE*.92,0.,.010);f.bx(-w/2-.05,w/2+.05,h,h+.07,0,d+.04,OW,1.,.016,0);cw=w/nx
    for i in range(nx):
        for j,(y0,y1) in enumerate(((.13,.72),(.74,1.33),(1.35,h-.02))):
            x0=-w/2+cw*i;c=(SGT[0],SGT[1])[(i+j)%2]
            for q in range(1):f.bx(x0+.015,x0+cw-.015,y0+.01,y1-.01,d-.032,d,c,0.,.004,1)
            f.lt([(0,0),(.034,0),(.034,.006),(0,.008)],x0+cw/2,y1-.15,d,BRS,0.,16) if 0 else f.bx(x0+cw/2-.035,x0+cw/2+.035,y1-.17,y1-.12,d-.001,d+.007,BRS,0.,.004);f.tb([(x0+cw-.07,(y0+y1)/2+.02,d+.0),(x0+cw-.07,(y0+y1)/2+.02,d+.03)],.011,BRS,0.,8)
lock2(F(pf,12.1,PG,PZ[0]),4.2,nx=9);bench2(F(pf,12.1,PG,ZB_-.03,180),1.5) if 0 else None
f=F(pf,10.45,PG,17.75);case(f,0,0,0,.52,.40,.20,IR,8);case(f,.08,0,-.30,.60,.46,.22,CASEC[1],-6);f=F(pf,13.85,PG,17.75);pot(f,0,0,.24,.42,CRM*.96);palm(f,0,0,1.35,8,9,.36)
for x in(10.9,13.4):floatl(pf,(x,PH-.85,15.9),.18,PH-.02,int(x))
signp('明信片和旧书',PX_[1],PG+3.14,15.9,-90,.19);signp('寄物柜',12.1,PG+2.40,PZ[0],0,.17)
# ---- 看海的候车室（月台那一层，南边开门到屋顶平台）
WX=(9.85,16.7);win_=mesh('waitin');wf=mesh('waitf');thick(win_,HB_,WX[0],9.6,11.4,0.,2.35)
room(win_,*WX,ZA_,ZB_,0.,CE,dict(前=[w6(11.8,0.)],后=[w6(11.8,0.),w6(14.6,0.)],左=[(9.6,11.4,0.,2.35,'洞')],右=[(10.85,11.95,.95,2.55,'窗'),ar(16.2,1.4,0.,2.3)]))
planks(win_,WX[0],WX[1],ZA_,ZB_,.006,FLC,.20,2.4);win_.quad([(HB_,.004,9.6),(WX[0],.004,9.6),(WX[0],.004,11.4),(HB_,.004,11.4)],OWD*1.1,1.,UP);ceilw(win_,*WX,ZA_,ZB_,CE,[11.2,12.6,14.0,15.4])
def wains(m,a,b,o,y,h=1.0):          # 木墙裙：竖条木板刷海绿色
    a,b,o=np.array(a,float),np.array(b,float),np.array(o,float);L=np.linalg.norm(b-a)
    if L<.1:return
    d=(b-a)/L;Q=lambda u,v,t:np.array([a[0]+d[0]*u+o[0]*t,y+v,a[1]+d[1]*u+o[1]*t]);n=max(1,round(L/.135));n3=np.array([o[0],0,o[1]])
    for i in range(n):m.beam(Q(L*(i+.5)/n,.1,.010),Q(L*(i+.5)/n,h,.010),L/n-.006,.022,vary(SGT[0]*1.05,.015),0.,.005,up=n3)
    m.beam(Q(0,.07,.016),Q(L,.07,.016),.034,.14,WHITE,0.,.008);m.beam(Q(0,h+.01,.026),Q(L,h+.01,.026),.052,.045,WHITE*.97,0.,.012)
for a,b in DS(WX[0],WX[1],[]):wains(win_,(a,ZB_),(b,ZB_),(0,-1),0.,.86);wains(win_,(a,ZA_),(b,ZA_),(0,1),0.,.86)
for a,b in((ZA_,15.36),(17.04,ZB_)):wains(win_,(WX[1],a),(WX[1],b),(-1,0),0.,.86)
wains(win_,(WX[0],11.54),(WX[0],ZB_),(1,0),0.,.86)
def sofa(f,w=1.9,c=IR,c2=CRM):          # 软木框沙发：圆靠垫、条纹坐垫
    f.bx(-w/2,w/2,.20,.28,.04,.74,OW,1.,.016,0)
    for e in(-1,1):
        for z in(.08,.70):f.tb([(e*(w/2-.05),0,z),(e*(w/2-.07),.22,z)],[.022,.030],OWD,1.,8)
        f.bx(e*(w/2-.03)-.035,e*(w/2-.03)+.035,.26,.60,.06,.72,OW,1.,.014,1);f.bx(e*(w/2-.03)-.055,e*(w/2-.03)+.055,.58,.625,.03,.76,OWD*1.05,1.,.016,2)
    n=max(1,round(w/1.0))
    for i in range(n):
        a=-w/2+.08+(w-.16)*i/n;b=a+(w-.16)/n;f.bx(a+.008,b-.008,.28,.44,.12,.74,c,.2,.045,0);f.bx(a+.012,b-.012,.44,.84,.05,.21,c,.2,.050,0)
        for q in(.28,.72):xx=a+(b-a)*q;f.bx(xx-.03,xx+.03,.281,.4425,.118,.7425,c2,.2,.012,2)
    f.bx(-w/2+.02,w/2-.02,.28,.86,.01,.055,OW*.95,1.,.012,0)
def rtab(f,r_=.42,h=.48,c=OW):f.lt([(0,0),(r_*.55,0),(r_*.5,.03),(.05,.05),(.04,h*.6),(.06,h-.05),(r_*.5,h-.03),(0,h-.03)],0,0,0,OWD,1.,18);f.lt([(0,0),(r_-.02,0),(r_,.012),(r_,.03),(r_-.01,.04),(0,.04)],0,h-.04,0,c,1.,28)
def rug(m,x0,x1,z0,z1,y,cs=(CRM,CRM,CRM,SGT[0])):
    n=round((z1-z0)/.21)
    for i in range(n):m.quad([(x0,y,z0+(z1-z0)*i/n),(x1,y,z0+(z1-z0)*i/n),(x1,y,z0+(z1-z0)*(i+1)/n),(x0,y,z0+(z1-z0)*(i+1)/n)],cs[i%len(cs)],.2,UP)
    for e,x in((-1,x0),(1,x1)):
        for i in range(round((z1-z0)/.05)):z=z0+.025+.05*i;m.beam((x,y+.0,z),(x+e*.07,y-.002,z),.012,.006,CRM,0.,0.)
rug(wf,11.7,15.0,14.3,16.9,.020)
from soft import puff,pillow,sofa_new
_kp=type(wf)('kp','trim');_old=lambda fn:(fn(),rng.bit_generator.state)[1]          # 旧画法先在废纸上走一遍，随机数不变，别的家具就不会跟着变
def sofa_sea(f,c,rnd,pil,w=2.1):          # 新款长沙发：鼓坐垫、圆扶手、细木脚
    k=w/1.776;sofa_new(f,'沙发_A@城',[c,c*1.05,c*.72,OW,None,None,rnd,rnd*.8],k);pillow(f.sub(-.50*k,.425*k,.395,0),.44,.42,.15,pil[0],pil[1])
sofa(F(_kp,13.35,0,ZB_-.02,180),2.1);sofa(F(_kp,13.35,0,13.55,0),2.1,SGT[1],CRM);_s=rng.bit_generator.state;sofa_sea(F(wf,13.35,0,ZB_-.02,180),IR,SUNY,(WHITE,IR2));sofa_sea(F(wf,13.35,0,13.55,0),SGT[1],CORL,(CRM,SUNY));rng.bit_generator.state=_s;f=F(wf,13.35,0,15.75);rtab(f,.48,.46);books(f.sub(-.15,0,.05),-.12,.12,.46,.10,3,.0) if 0 else None
for i,c in enumerate((CORL,IR,CRM)):f.bx(-.28+.01*i,-.02-.01*i,.46+.02*i,.478+.02*i,-.10,.09,c,0.,.003)
teapot(f,.14,.46,-.08,SGT[0]*.98);[(saucer(f,x,.46,z,WHITE),cup(f,x,.466,z,WHITE)) for x,z in((.22,.18),(.0,.28))]
# 自己倒的茶水台：柠檬水、热茶
f=F(wf,WX[0],0,13.9,90);f.bx(-1.25,1.25,.06,.86,.0,.52,IR,0.,.012)
for i in range(4):f.bx(-1.2+.6*i+.03,-.6+.6*i-.03,.16,.78,.515,.535,IR*1.07,0.,.014,1);f.lt([(0,0),(.014,0),(.012,.014),(0,.02)],-1.2+.6*i+(.50 if i%2==0 else .10),.50,.54,BRS,0.,8)
f.bx(-1.25,1.25,0,.07,.03,.48,NAVY,0.,.006);f.bx(-1.30,1.30,.86,.91,-.0,.57,SG*1.06,.35,.014,0)
gcl=mesh('waitf_clear','clear')
for x,c,c2 in((-.80,col('#f4dc88'),SUNY),(-.38,col('#d99a62'),CORL)):          # 玻璃桶，下面有小龙头
    f.bx(x-.14,x+.14,.91,1.03,.10,.38,OW,1.,.012);f.lt([(0,0),(.115,0),(.125,.03),(.125,.21),(0,.21)],x,1.03,.24,c,0.,20);gcl.lathe([(.13,0),(.14,.03),(.14,.27),(.10,.31)],f.p(x,1.03,.24),LGLASS,0.,20);f.lt([(0,0),(.10,0),(.10,.02),(.02,.04),(.02,.06),(0,.065)],x,1.335,.24,OW,1.,16);f.tb([(x,1.07,.36),(x,1.07,.42),(x,1.035,.425)],.010,BRS,0.,6)
    for q in range(4):a=q*1.7;f.lt([(0,0),(.035,0),(.035,.008),(0,.008)],x+.07*math.cos(a),1.235+.004*q,.24+.07*math.sin(a),c2,0.,12)
for i in range(8):f.lt([(.022,0),(.030,.09),(.027,.09),(.020,.006),(0,.006)],.0+.085*(i%4),.91,.16+.11*(i//4),WHITE if i%3 else SGT[0],0.,12)
teapot(f,.55,.91,.26,CORL,1.15);basket(f,.95,.91,.26,.17,.12,OW,False);[f.lt([(0,0),(.035,.012),(.045,.04),(.03,.07),(0,.08)],.95+.07*math.cos(a),.97,.26+.07*math.sin(a),SUNY,0.,10) for a in(0,1.3,2.6,3.9,5.1)]
f.bx(-1.2,1.2,1.52,1.555,.0,.24,OW,1.,.008,0);[f.tb([(x,1.52,.20),(x,1.36,.01)],.010,IR,0.,6) for x in(-1.0,0,1.0)]
for i in range(9):(jar(f,-1.05+.17*i,1.555,.12,.05,.16,[CRM,SGT[0],CORL,SUNY][i%4],OWD) if i%2 else cup(f,-1.05+.17*i,1.555,.12,[WHITE,IR,CRM][i%3],1.1))
signp('茶水自取',WX[0],2.10,13.9,90,.14);seapic(F(wf,WX[0],1.65,16.9,90),1.3,.85,2)
# 窗边长凳：对着南窗和平台的门
f=F(wf,WX[1],0,12.2,-90)
f.bx(-2.6,2.6,.0,.40,.0,.50,WHITE,0.,.012);[f.bx(-2.55+.85*i+.04,-1.70+.85*i-.04,.08,.34,.495,.512,SGT[0],0.,.012,0) for i in range(6)];f.bx(-2.63,2.63,.40,.44,-.0,.54,OW,1.,.012,0)
for i in range(4):(cushion(F(_kp,0,0,0),-2.55+1.275*i,-1.275+1.275*i,.44,.05,.52,(IR,CRM,IR,CRM)[i]),puff(f,-2.545+1.275*i,-1.28+1.275*i,.425,.555,.02,.535,(IR,CRM,IR,CRM)[i],9))
for x,c in((-2.3,CORL),(2.25,SUNY),(.4,CRM)):(F(_kp,0,0,0).bx(-.19,.19,.0,.36,-.05,.06,c,.2,.05,0),pillow(f.sub(x,.53,.115,6),.44,.40,.16,c))
# 望远镜（对着南窗外的海）、书架、花
f=F(wf,15.5,0,17.35,-35)
for a in(.3,2.4,4.5):f.tb([(.30*math.cos(a),0,.30*math.sin(a)),(0,1.05,0)],.016,OWD,1.,8)
f.lt([(0,0),(.04,0),(.04,.08),(0,.09)],0,1.03,0,BRS,0.,12);f.tb([(0,1.16,-.34),(0,1.28,.38)],[.030,.045],BRS,0.,14);f.tb([(0,1.27,.33),(0,1.29,.42)],.055,BRS*.85,0.,14);f.tb([(0,1.15,-.40),(0,1.17,-.30)],.036,NAVY,0.,12)
f=F(wf,10.95,0,ZA_);shelf(f,1.5,1.15,.30,(.08,.42,.76),OW,True,True)
for j,y in enumerate((.08,.42,.76)):books(f,-.70,.68-.3*(j==1),y,.24,20+j,.26)
f.lt([(0,0),(.05,0),(.075,.10),(.04,.19),(.05,.21),(0,.20)],.45,1.20,.15,SGT[0],0.,16);leafblob(mesh('plants','leaf'),f.p(.45,1.50,.15),(.13,.13,.12),90,.04);leafblob(mesh('plants','leaf'),f.p(.45,1.53,.15),(.13,.12,.12),30,.032,FLO)
for x,z,sd in((16.25,17.85,21),(10.25,17.8,22)):f=F(wf,x,0,z);pot(f,0,0,.24,.44,CORL if sd==21 else CRM*.96);palm(f,0,0,1.4,9,sd,.38)
for x in(11.9,14.7):
    for z in(11.4,15.7):floatl(wf,(x,2.12,z),.19,CE-.02,int(x+z))
for x,sd in((11.75,1),(14.75,2)):
    f=F(wf,x,0,10.55);rtab(f,.36,.72);(cup(f,.10,.72,.06,WHITE),saucer(f,-.10,.72,-.05,SGT[0])) if sd==1 else jar(f,0,.72,0,.05,.13,SGT[0],OWD)
    for a in((20,200) if sd==1 else (150,330)):
        g=f.sub(.62*math.cos(math.radians(a)),0,.62*math.sin(math.radians(a)),0);g.lt([(0,0),(.19,0),(.20,.015),(.19,.035),(0,.035)],0,.44,0,OW,1.,20);g.lt([(0,0),(.175,0),(.18,.02),(.165,.045),(0,.05)],0,.475,0,IR if sd==1 else CORL,.2,18)
        for k_ in range(4):t=k_*PI/2+.7;g.tb([(.19*math.cos(t),0,.19*math.sin(t)),(.13*math.cos(t),.44,.13*math.sin(t))],.017,OWD,1.,7)
        g.tb([(.165*math.cos(t),.17,.165*math.sin(t)) for t in np.linspace(0,2*PI,17)],.009,OWD,1.,6,False)
signp('看海的候车室',HB_,2.68,10.5,-90,.13);signp('去车站里面',PX_[1]+.5,PG+3.14,15.9,90,.17);signp('往海边街',-3.,2.74,ZA_,0,.0) if 0 else None;signp('到站台',3.,2.72,ZA_,0,.10);signp('到站台',-3.,2.72,ZA_,0,.10)
# ---- 明信片和旧书
SX=(14.85,23.2);SZ=(9.1,20.45);sin=mesh('shopin');sf_=mesh('shopf')
room(sin,*SX,*SZ,PG,PH,dict(前=[(15.4,17.6,PG+.75,PG+2.95,'店'),(20.4,22.6,PG+.75,PG+2.95,'店'),(18.2,19.8,PG,PG+2.95,'洞')],左=[(14.9,16.9,PG,PG+2.7,'洞')],右=[(15.8,17.4,PG+.8,PG+2.9,'店'),(18.2,19.8,PG+.8,PG+2.9,'店')]))
planks(sin,*SX,*SZ,yf0,[col('#c99f6e'),col('#bf9462'),col('#d3ab7a')],.22,2.6);sin.quad([(18.2,PG+.008,SZ[1]),(19.8,PG+.008,SZ[1]),(19.8,PG+.008,SZ1),(18.2,PG+.008,SZ1)],SG,.2,UP);ceilw(sin,*SX,*SZ,PH,[16.9,19.0,21.1])
for a,b in((SX[0],18.06),(19.94,SX[1])):wains(sin,(a,SZ[1]),(b,SZ[1]),(0,-1),PG,.70)
wains(sin,(SX[1],15.2),(SX[1],SZ[1]),(-1,0),PG,.74)
def bookwall(f,w,h=3.1,seed=0,lad=False):          # 顶到上面的旧书架
    ys=[.10,.48,.86,1.24,1.62,2.00,2.38,2.74];n=max(1,round(w/1.05));shelf(f,w,h,.32,ys,OW)
    for i in range(1,n):f.bx(-w/2+w*i/n-.018,-w/2+w*i/n+.018,.08,h,.02,.31,OW*.92,1.,.006,1)
    R=np.random.RandomState(seed)
    for j,y in enumerate(ys):
        for i in range(n):
            a=-w/2+w*i/n+.035;b=a+w/n-.07;k=R.randint(6)
            if k==0:f.bx(a+.05,a+.33,y,y+.20,.08,.28,vary(SGT[1],.03),0.,.012);books(f,a+.40,b,y,.25,R.randint(999),.30)
            elif k==1:
                for q in range(4):f.bx(a+.05+.01*q,a+.34-.008*q,y+.04*q,y+.038+.04*q,.06,.27,[CORL,IR,CRM,SUNY,SGT[0]][(q+j)%5],0.,.004)
                books(f,a+.42,b,y,.25,R.randint(999),.30)
            else:books(f,a,b-(.25 if k==2 else 0),y,.25,R.randint(999),.31)
    f.bx(-w/2-.08,w/2+.08,h+.03,h+.12,-.0,.40,OWD,1.,.018,0)
bookwall(F(sf_,19.02,PG,SZ[0]),8.1,3.1,1);bookwall(F(sf_,SX[0],PG,11.85,90),5.2,3.1,2);bookwall(F(sf_,SX[1],PG,12.3,-90),5.4,3.1,3)
def ladder(f,h=2.9,w=.42):
    for e in(-1,1):f.tb([(e*w/2,0,.75),(e*w/2,h,.36)],.022,OWD,1.,8)
    for i in range(9):t=(i+.7)/9.5;f.tb([(-w/2,h*t,.75-.39*t),(w/2,h*t,.75-.39*t)],.016,OW,1.,8)
ladder(F(sf_,20.6,PG,SZ[0]));ladder(F(sf_,SX[1],PG,11.2,-90))
def card(f,x,y,z,k,w=.15,h=.105):          # 明信片：天、海、一点东西
    f.flat([(x-w/2-.006,y-h/2-.006,z),(x+w/2+.006,y-h/2-.006,z),(x+w/2+.006,y+h/2+.006,z),(x-w/2-.006,y+h/2+.006,z)],WHITE);c1=[col('#bfe2ea'),col('#f8d9b4'),col('#a9d3e6'),col('#e9d5d2')][k%4];c2=[col('#5aa0b8'),col('#7d98ac'),col('#4a92b0'),col('#6aacb4')][k%4];f.flat([(x-w/2,y-h*.02,z+.001),(x+w/2,y-h*.02,z+.001),(x+w/2,y+h/2,z+.001),(x-w/2,y+h/2,z+.001)],c1);f.flat([(x-w/2,y-h/2,z+.001),(x+w/2,y-h/2,z+.001),(x+w/2,y-h*.02,z+.001),(x-w/2,y-h*.02,z+.001)],c2)
    if k%3==0:f.flat([(x-.02,y-.02,z+.002),(x-.02,y+.035,z+.002),(x+.03,y-.02,z+.002)],WHITE);f.flat([(x-.035,y-.022,z+.002),(x+.035,y-.022,z+.002),(x+.02,y-.036,z+.002),(x-.022,y-.036,z+.002)],CORL)
    elif k%3==1:f.flat([(x+.01,y-h/2,z+.002),(x+w/2,y-h/2,z+.002),(x+w/2,y+.02,z+.002),(x+.03,y-.01,z+.002)],col('#9dba78'));f.flat([(x+.045,y+.01,z+.003),(x+.06,y+.01,z+.003),(x+.0565,y+.042,z+.003),(x+.0485,y+.042,z+.003)],WHITE)
    else:f.flat([(x-w/2,y-h/2,z+.002),(x+w/2,y-h/2,z+.002),(x+w/2,y-.03,z+.002),(x-w/2,y-.018,z+.002)],SAND);f.flat([(x-.045,y-.01,z+.003),(x+.005,y-.01,z+.003),(x-.02,y+.018,z+.003)],[CORL,SUNY][k%2])
def crack(f,h=1.75,seed=0):          # 转的明信片架
    f.lt([(0,0),(.26,0),(.25,.03),(.04,.05),(.028,.10),(.022,h),(.04,h+.03),(0,h+.06)],0,0,0,OWD,1.,18)
    for s_ in range(4):
        g=f.sub(0,0,0,90*s_+20)
        for j in range(5):
            y=.50+.235*j
            for x in(-.095,.095):card(g,x,y+.06,.215,seed+s_*5+j*3+(x>0)*2)
            g.bx(-.19,.19,y-.005,y+.008,.19,.235,OW,1.,.003,0);g.tb([(-.19,y+.035,.236),(.19,y+.035,.236)],.004,IR,0.,5)
        g.bx(-.195,-.18,.48,h-.10,.19,.215,OW,1.,.004,1)
crack(F(sf_,16.6,PG,18.9),1.75,0);crack(F(sf_,21.7,PG,18.95),1.75,7);crack(F(sf_,16.0,PG,SZ1+.85),1.65,3)          # 第三个摆在门外棚下
f=F(sf_,18.6,PG,14.5)          # 中间的长桌：摊开的旧书、瓶中船
for e in(-1,1):
    for z in(-.48,.48):f.tb([(e*1.25,0,z),(e*1.22,.74,z)],[.04,.05],OWD,1.,10)
f.bx(-1.42,1.42,.74,.80,-.62,.62,OW,1.,.018,0);f.bx(-1.30,1.30,.62,.74,-.52,.52,OW*.94,1.,.010,0);Rb=np.random.RandomState(8)
for i in range(13):
    x=-1.22+.20*i;z=(-.34,.34,.0)[i%3];g=f.sub(x,.80,z,Rb.uniform(-12,12));n=Rb.randint(1,5)
    for q in range(n):g.bx(-.085+.004*q,.085-.003*q,.026*q,.026*q+.024,-.12,.12,[CORL,IR,CRM,SUNY,SGT[0],col('#a8694e')][Rb.randint(6)],0.,.004)
def bottle(f,x,y,z,a=0.):          # 瓶中船
    g=f.sub(x,y,z,a);g.bx(-.10,-.06,0,.04,-.05,.05,OWD,1.,.005);g.bx(.06,.10,0,.04,-.05,.05,OWD,1.,.005);mesh('shopf_clear','clear').tube([g.p(-.17,.10,0),g.p(-.155,.10,0),g.p(.10,.10,0),g.p(.16,.10,0),g.p(.24,.10,0)],[.05,.072,.072,.028,.024],LGLASS,0.,18);g.tb([(.235,.10,0),(.27,.10,0)],.022,col('#b98b5d'),0.,10)
    g.flat([(-.14,.062,-.05),(.09,.062,-.05),(.09,.062,.05),(-.14,.062,.05)],col('#5aa3bd'),(0,1,0));g.bx(-.06,.04,.062,.085,-.012,.012,CORL,0.,.004);[g.flat([(.0,.088,0.001*s_),(.0,.155,0.001*s_),(-.055,.09,0.001*s_)],WHITE,(0,0,s_)) for s_ in(1,-1)]
bottle(f,-.35,.80,.05,0);bottle(f,.72,.80,.38,15)
# 收银台
f=F(sf_,21.55,PG,15.9,-90);f.bx(-.95,.95,.05,.92,-.30,.30,IR,0.,.012);[f.bx(-.90+.45*i+.03,-.45+.45*i-.03,.16,.82,.295,.315,IR*1.07,0.,.014,1) for i in range(4)];f.bx(-1.02,1.02,.92,.97,-.36,.37,OW,1.,.016,0);f.bx(-.93,.93,0,.08,-.27,.27,NAVY,0.,.005)
f.bx(-.66,-.40,.97,.985,-.12,.10,col('#c3cfd0'),0.,.005);_g=Loc(f.p(-.53,.985,.0),f.a,f.m);_g.tb([(0,0,-.03),(0,.10,-.05)],.016,col('#c3cfd0'),0.,10);tab=lambda u,v,t:(u,.07+v*.90+t*.43,.05-v*.43+t*.90)
_A=[tab(u,v,t) for t in(0,.012) for u,v in((-.15,0),(.15,0),(.15,.21),(-.15,.21))];[_g.flat([_A[i] for i in q],col('#22323b'),n_) for q,n_ in(((4,5,6,7),(0,.43,.90)),((0,1,2,3),(0,-.43,-.90)),((0,1,5,4),(0,-.90,.43)),((3,2,6,7),(0,.90,-.43)),((0,3,7,4),(-1,0,0)),((1,2,6,5),(1,0,0)))];_g.flat([tab(u,v,.0125) for u,v in((-.138,.012),(.138,.012),(.138,.198),(-.138,.198))],col('#e9f1ee'),(0,.43,.90));_g.flat([tab(u,v,.0130) for u,v in((-.138,.150),(.138,.150),(.138,.198),(-.138,.198))],col('#3f8fa0'),(0,.43,.90));[_g.flat([tab(u,v,.0130) for u,v in((a_,b_),(a_+.055,b_),(a_+.055,b_+.040),(a_,b_+.040))],c_,(0,.43,.90)) for (a_,b_),c_ in zip([(x,y) for x in(-.125,-.055,.015) for y in(.035,.090)],[col(q) for q in('#a9cfd0','#f0c987','#a9cfd0','#dfa78e','#cfe0d2','#a9cfd0')])]          # 平板收银
f.bx(-.30,-.20,.97,.99,-.04,.12,col('#22323b'),0.,.006);f.bx(-.29,-.21,.99,.9915,.0,.08,col('#7fb9c4'),0.,0.)          # 刷卡器
for i in range(10):f.bx(.05+.02*i*.2,.20+.02*i*.2,.97+.0035*i,.9735+.0035*i,-.05,.06,[CRM,WHITE][i%2],0.,0.)
[card(f.sub(.52,.97,.05,0),.0+.17*i,.10+.0*i,.0,i+4) for i in(-1,0,1)];f.bx(.25,.80,.97,1.0,.0,.06,OW,1.,.005,0);ledlamp(f,.84,.97,-.15)
# 靠窗的看书椅、地毯、墙上的明信片
rug(sf_,18.0,20.0,17.2,19.3,PG+.020,(CRM,CRM,CRM,CORL*1.1));sofa(F(_kp,15.25,PG,17.75,70),.82,CORL,CRM);_s=rng.bit_generator.state;sofa_new(F(sf_,15.25,PG,17.75,70),'单人沙发_A@城',[CORL,CORL*1.05,CORL*.74,OW,CRM,CRM*.85]);rng.bit_generator.state=_s;f=F(sf_,15.5,PG,18.75);rtab(f,.24,.52);cup(f,.05,.52,.03,WHITE);f.bx(-.14,-.02,.52,.545,-.10,.06,CORL,0.,.004)
f=F(sf_,SX[0],PG,18.75,90)
for i in range(6):
    for j in range(5):card(f,-.9+.36*i+.04*((j*3)%3-1),1.25+.24*j,.006,i*3+j*5,.24,.165)
f.bx(-1.15,1.12,1.08,1.11,.0,.03,OW,1.,.004,0) if 0 else None
for i in range(5):
    for w0 in(15.55,20.55):books(F(sf_,w0+.38*i+.1,PG+.74,SZ[1]-.02),-.15,.13,0,.0,i+int(w0),.25) if i%2==0 else None
for w0 in(16.5,21.5):sf_.box((2.3,.04,.34),(w0,PG+.72,SZ[1]-.17),OW,1.,.008);bottle(F(sf_,w0+.36,PG+.74,SZ[1]-.16),0,0,0,0)
for x,z in((17.,13.),(19.,16.7),(21.,13.),(17.,18.)):floatl(sf_,(x,PH-.95,z),.18,PH-.02,int(x))
# 门外：木箱里的旧书、挂出来的招牌
f=F(sf_,21.5,PG,SZ1+.55);f.bx(-.55,.55,.40,.44,-.20,.20,OW,1.,.01,0);[f.tb([(e*.48,0,z),(e*.48,.42,z)],.025,OWD,1.,8) for e in(-1,1) for z in(-.14,.14)];[(f.bx(-.54+.55*i,-.02+.55*i,.44,.62,-.18,-.165,OW,1.,.004),f.bx(-.54+.55*i,-.02+.55*i,.44,.56,.165,.18,OW,1.,.004),books(f,-.52+.55*i,-.04+.55*i,.45,.12,31+i,.22)) for i in(0,1)]
# ---- 外面加细：门边的壁灯、落水管、信箱
WL=mesh('glow');
for x in(-2.0,2.0):wlamp(WL,W,x,PG+2.95,HZ1+.0,1)
for x in(17.9,20.1):wlamp(WL,W,x,PG+2.75,SZ1,1)
for x,z,ox,oz in((HX0+.9,HZ1,0,1),(14.38,HZ1,0,1),(HX0,HZ0+.7,-1,0)):          # 落水管
    n=np.array([ox,0,oz],float);p=np.array([x,0,z],float)+n*.17;W.tube([p+UP*(EV+.02)+n*.42,p+UP*(EV-.18)+n*.30,p+UP*(EV-.62),p+UP*(PG+.35),p+UP*(PG+.16)+n*.16],.050,IR,0.,10);[W.box((.17,.05,.17),p+UP*h-n*.02,IR2,0.,.012) for h in(EV-1.2,-.1,PM+.2,PG+2.6)]
f=F(T_,-7.55,PG,HZ1+.42);f.lt([(0,0),(.20,0),(.19,.08),(.16,.10),(.16,1.05),(.20,1.07),(.20,1.12),(.12,1.22),(0,1.25)],0,0,0,CORL,0.,20);f.bx(-.10,.10,.90,.935,.14,.165,IRN*.6,0.,.004);f.bx(-.08,.08,.62,.80,.145,.166,CRM,0.,.006) if 0 else None
# 月台上：时刻表和线路图的立牌，靠着站房
def table(x,z,a):
    f=F(T_,x,0,z,a)
    for e in(-1,1):f.tb([(e*.78,0,0),(e*.78,2.12,0)],.030,IR,0.,10);f.lt([(0,0),(.07,0),(.05,.05),(0,.06)],e*.78,0,0,IR2,0.,12);f.lt([(0,0),(.04,.02),(.04,.05),(0,.08)],e*.78,2.11,0,BRS,0.,10)
    f.bx(-.76,.76,.88,2.04,-.03,.03,IR,0.,.012,0)
    for s_ in(1,-1):
        g=f.sub(0,0,0,0 if s_>0 else 180);g.bx(-.71,.71,.93,1.99,.028,.036,CRM,0.,0.,0);g.bx(-.71,.71,1.84,1.99,.036,.039,NAVY,0.,0.,0)
        for c in range(2):
            for r_ in range(9):y=1.77-.088*r_;x0=-.64+.70*c;g.bx(x0,x0+.13,y-.012,y+.012,.036,.038,INKC,0.,0.,0);g.bx(x0+.19,x0+.19+.16+.05*((r_*3+c)%4),y-.012,y+.012,.036,.038,[IR,CORL,INKC][(r_+c)%3],0.,0.,0)
SIGN3.append(['时刻表',0,0,0,0,0]) if 0 else None
table(-13.,8.2,180) if 0 else None
table(21.,7.9,180);table(-21.4,7.9,180)
CLOCKS+=CLK2

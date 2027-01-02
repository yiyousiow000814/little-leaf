_INN=INN;INN=mesh('inwc')
# 绿洲车站洗手间里面：两间，都是男女通用、轮椅进得去。由 oasst.py 在桥后面执行；地面高 UPY
_B=UPY+.006;ZN,ZS,YC=17.74,21.06,UPY+2.52;WT_=col('#eef0e8')
def wc(xa,xb,cd,o,seed):          # xa..xb 里面的左右；cd 门中心；o=1 洗手盆在 +x 那面墙
    def face(a,b,n,H=()):          # 一面墙：下面到 1.3 米是浅色方砖，上面抹白；洞是拱的
        L=math.dist(a,b);h2=[(u-w/2-.10,u+w/2+.10,y,y+t+.10) for u,w,t,y in H];P,d=panel(INN,a,b,n,UPY-.01,YC,WIC,0.,[(p,q,UPY+r,UPY+s) for p,q,r,s in h2]);n3=np.array([n[0],0,n[1]],float);A=np.linspace(PI,0,33)
        for u,w,t,y in H:
            r=w/2;sp=UPY+y+t-r;E=lambda q,e=0.:(u+(r+e)*math.cos(q),sp+(r+e)*math.sin(q))
            for s,t_ in zip(A,A[1:]):
                p,q,p1,q1,p2,q2=E(s),E(t_),E(s,.11),E(t_,.11),E(s,.10),E(t_,.10);INN.quad([P(*p2),P(*q2),P(q2[0],sp+r+.10),P(p2[0],sp+r+.10)],WIC,0.,n3);INN.quad([P(*p,.016),P(*q,.016),P(*q1,.016),P(*p1,.016)],WHITE,0.,n3)
                if y>.3:INN.quad([P(*p),P(*q),P(*q,-.07),P(*p,-.07)],WIC,0.,unit(P(u,sp)-(P(*p)+P(*q))/2));GL.tri([P(u,sp,-.06),P(*p,-.06),P(*q,-.06)],n3,col('#dbe9ea'),np.zeros((3,2)),0.)
            for e in(-1,1):
                INN.beam(P(u+e*(r+.055),UPY+y,.008),P(u+e*(r+.055),sp,.008),.11,.016,WHITE,0.,0.,up=n3)
                if y>.3:INN.quad([P(u+e*r,UPY+y),P(u+e*r,sp),P(u+e*r,sp,-.07),P(u+e*r,UPY+y,-.07)],WIC,0.,-e*np.array(d))
            if y>.3:GL.quad([P(u-r,UPY+y,-.06),P(u+r,UPY+y,-.06),P(u+r,sp,-.06),P(u-r,sp,-.06)],col('#dbe9ea'),0.,n3);DRL.box(tuple(np.abs(np.array(d)*(2*r+.28)+n3*.17+UP*.045)),P(u,UPY+y,.05),IR,0.,.012);[DRL.beam(P(u+q,UPY+y,-.05),P(u+q,sp+(r if q==0 else 0),-.05),.05,.03,IR,0.,.004,up=n3) for q in(-r+.02,0,r-.02)];DRL.beam(P(u-r,sp,-.05),P(u+r,sp,-.05),.05,.03,IR,0.,.004,up=n3)
        for u0,u1 in seg(L,[(q[0]-.01,q[1]+.01) for q in h2 if q[2]<.3]):
            n_=max(1,round((u1-u0)/.16));w=(u1-u0)/n_;top=1.24
            INN.quad([P(u0,UPY,.008),P(u1,UPY,.008),P(u1,UPY+top,.008),P(u0,UPY+top,.008)],WAT*.94,0.,n3) if not any(q[2]<1.24 and q[2]>.3 for q in h2) else None
            for i in range(n_):
                for j in range(7):
                    y0=UPY+.10+.16*j;INN.quad([P(u0+w*i+.003,y0+.003,.012),P(u0+w*(i+1)-.003,y0+.003,.012),P(u0+w*(i+1)-.003,y0+.157,.012),P(u0+w*i+.003,y0+.157,.012)],vary(WT_ if j<6 else TEAL,.025),.35,n3)
            for yy,hh,c in((.05,.10,BLU),(1.235,.03,BLU)):INN.box(tuple(np.abs(np.array(d)*(u1-u0)+n3*.03+UP*hh)),P((u0+u1)/2,UPY+yy,.015),c,0.,.005)
        return P
    face((xa,ZS),(xb,ZS),(0,-1),[(cd-xa,1.,2.15,0.)]);face((xa,ZN),(xb,ZN),(0,1),[(cd-xa,.67,1.05,1.30)]);face((xa,ZN),(xa,ZS),(1,0));face((xb,ZN),(xb,ZS),(-1,0))
    INN.quad([(xa,YC,ZN),(xb,YC,ZN),(xb,YC,ZS),(xa,YC,ZS)],CEI,0.,-UP)
    nx,nz=round((xb-xa)/.28),round((ZS-ZN)/.28);IF.quad([(xa,_B-.004,ZN),(xb,_B-.004,ZN),(xb,_B-.004,ZS),(xa,_B-.004,ZS)],col('#bfae8f'),.2,UP)
    for i in range(nx):
        for j in range(nz):
            a=xa+(xb-xa)*i/nx;b=xa+(xb-xa)*(i+1)/nx;c=ZN+(ZS-ZN)*j/nz;d=ZN+(ZS-ZN)*(j+1)/nz;k=col('#8fb6b2') if (i+j)%2 and i in(0,nx-1) else col('#ece0c8');IF.quad([(a+.003,_B,c+.003),(b-.003,_B,c+.003),(b-.003,_B,d-.003),(a+.003,_B,d-.003)],vary(k,.03),.35,UP)
    IF.box((1.,.02,.42),(cd,UPY-.004,ZS+.20),vary(lkit.STONE,.02),.2,.004)
    # 门：整块木门，蓝绿色，开着贴在洗手盆对面那边
    hx=cd-o*.47;th=.022;Q=[(0,.012),(.94,.012)]+[(.47+.47*math.cos(t),1.63+.47*math.sin(t)) for t in np.linspace(0,PI,25)];p=lambda q,s:np.array([hx+s*th,UPY+q[1],ZS-.03-q[0]])
    for s in(-1,1):
        C_=p((.47,1.2),s)
        for q0,q1 in zip(Q,Q[1:]+Q[:1]):DRL.tri([C_,p(q0,s),p(q1,s)],(s,0,0),IR,np.zeros((3,2)),0.);s<0 or DRL.quad([p(q0,-1),p(q1,-1),p(q1,1),p(q0,1)],IR*.9,0.,unit(np.array([0,(q0[1]+q1[1])/2-1.2,-((q0[0]+q1[0])/2-.47)])))
        for h0,h1 in((.18,.84),(1.0,1.52)):DRL.box((.012,h1-h0,.62),(hx+s*(th+.002),UPY+(h0+h1)/2,ZS-.50),IR*1.07,0.,.005)
        DRL.tube([p((.86,.92),s*2.6),p((.74,.92),s*2.6)],.013,COP,0.,10);DRL.tube([p((.86,.92),s),p((.86,.92),s*2.6)],.011,COP,0.,8);DRL.lathe([(0,0)],(0,0,0),COP,0.,4) if 0 else DRL.box((.006,.05,.05),(hx+s*(th+.004),UPY+.80,ZS-.89),COP,0.,.004)
    # 马桶：水箱藏在半高的台子里，两边扶手（一边能掀起来）
    tx=cd-o*.10;f=Loc((tx,_B,ZN),0,IH_);f.bx(xa-tx+.004 if 1 else 0,xb-tx-.004,0,1.10,.012,.17,ADC*1.06,.2,.02,0);f.bx(xa-tx+.004,xb-tx-.004,1.10,1.13,.012,.19,OW,1.,.008,0)
    f.lt([(0,0),(.125,0),(.135,.02),(.13,.10),(.15,.24),(.19,.34),(.20,.385),(.185,.395),(0,.395)],0,0,.46,WHITE,0.,32);f.bx(-.145,.145,.06,.39,.17,.46,WHITE,0.,.04);f.lt([(0,.395),(.198,.395),(.205,.405),(.205,.418),(.195,.43),(0,.434)],0,0,.455,WHITE*.985,0.,32);f.bx(-.17,.17,.40,.435,.20,.42,WHITE*.985,0.,.014)
    f.bx(-.10,.10,.84,.94,.17,.178,MT_,0.,.006);[f.lt([(0,0),(.03,0),(.03,.005),(0,.005)],0,0,0,MT_,0.,8) if 0 else f.bx(u-.032,u+.032,.858,.922,.176,.183,MT_*1.05,0.,.006) for u in(-.045,.045)]
    for s in(-1,1):f.tb([(s*.36,.72,.17),(s*.36,.72,.80),(s*.36,.69,.83),(s*.36,.60,.83),(s*.36,.57,.80),(s*.36,.57,.17)],.016,MT_,0.,10)
    f.tb([(.52*o*-1,.66,.17),(.52*o*-1,.66,.26)],.008,MT_,0.,6);f.tb([(-.52*o-.06,.66,.25),(-.52*o+.06,.66,.25)],.05,WHITE,0.,18);vase(f,.45*o*1.,1.13,.10,.75,CORL if seed else TEAL);f.bx(-.55*o-.09,-.55*o+.09,1.13,1.18,.05,.15,CRM,0.,.01)
    # 洗手盆：木台面、白盆、感应龙头；镜子、给皂、烘手机、垃圾桶
    wx=xb if o>0 else xa;f=Loc((wx,_B,19.55),-90*o,IH_);f.bx(-.58,.58,.76,.81,.013,.46,OW,1.,.014,0);[f.tb([(u,.78,.02),(u,.58,.02),(u,.76,.36)],.012,IR,0.,8) for u in(-.46,.46)]
    f.lt([(0,0),(.11,0),(.18,.05),(.21,.12),(.20,.125),(.165,.06),(.10,.025),(0,.02)],0,.81,.24,WHITE,0.,36);f.tb([(0,.81,.06),(0,1.07,.06),(0,1.10,.09),(0,1.10,.19),(0,1.08,.205)],.014,MT_,0.,12);f.tb([(0,.60,.22),(0,.76,.22)],.022,MT_,0.,12);f.tb([(0,.62,.22),(0,.62,.02)],.018,MT_,0.,12)
    f.lt([(0,0),(.034,0),(.034,.11),(.014,.125),(.014,.15),(0,.15)],.34,.81,.18,SUNY,0.,16);f.tb([(.34,.96,.18),(.34,.965,.215)],.007,MT_,0.,6)
    A=np.linspace(0,PI2,41);f.flat([(.36*math.cos(t),1.60+.36*math.sin(t),.020) for t in A[:-1]],col('#d6e6e9'));f.tb([(.37*math.cos(t),1.60+.37*math.sin(t),.022) for t in A],.020,OW,1.,10,False)
    for a0,w in((-.16,.035),(-.05,.016)):f.flat([(a0-w-.20,1.60-.16,.0215),(a0+w-.20,1.60-.16,.0215),(a0+w+.10,1.60+.24,.0215),(a0-w+.10,1.60+.24,.0215)],col('#eef6f6'))
    f.bx(.78,1.02,1.02,1.32,.013,.17,CREAM,0.,.035);f.bx(.81,.99,1.015,1.03,.04,.14,SC_,0.,.004);f.bx(.88,.92,1.24,1.255,.169,.172,col('#8fd0cb'),0.,0.);f.lt([(0,0),(.115,0),(.13,.46),(.12,.47),(.10,.47),(0,.44)],.90,0,.20,IR,0.,22)
    [f.tb([(u,1.62,.013),(u,1.62,.05),(u,1.655,.055)],.008,COP,0.,8) for u in(-.95,-.80)]
    G.lathe([(.19*math.sin(t),-.19*math.cos(t)) for t in np.linspace(0,PI,15)],((xa+xb)/2,YC-.20,19.3),col('#ffe2a8'),0.,26);IH_.lathe([(0,0),(.13,0),(.13,.03),(0,.03)],((xa+xb)/2,YC-.045,19.3),COP,0.,24)
    SIGN3.append(['男女通用',cd,UPY+2.47,21.452,0,.095,'#4a3526'])
wc(-39.20,-37.06,-38.30,1,0);wc(-36.94,-34.80,-35.70,-1,1)

INN=_INN

# 屋外物品，每件一个函数。局部坐标：x 往右，y 往墙里（前面是 -y），z 往上；单位米。画好留在 H 里，由外面 part() 收走
def _hex(c):return np.array(lin(c))
def item_lamp(z=0.):
    """门灯：铁弯臂挂一盏六角小灯笼，铜绿的帽子，六片玻璃"""
    ir=_hex('3f474d');cu=_hex('5f8f84');br=_hex('b08d4a');o=-.24
    lathe2=lambda at,pr,c,k,n=24:lathe(at,pr,tuple(c),k,n)
    # 墙上的椭圆底板、两颗螺丝
    P=[(.050*math.cos(a),.085*math.sin(a)) for a in np.linspace(0,2*pi,25)[:-1]]
    H.loft([[V((x*k,y,z+.30+w*k)) for x,w in P] for y,k in((0,1),(-.010,1),(-.014,.90))],[[(0,0,0)]*24]*3,True,True,vary(tuple(ir),.02),.1)
    for s in(-1,1):dome((0,-.014,z+.30+s*.062),.008,(0,-1,0),tuple(br),h=.5)
    # 弯臂：一道大弯，下面一道小卷撑着
    a=[(0,-.010,z+.30),(0,-.05,z+.335)]+[(0,-.145+.095*math.cos(t),z+.350+.075*math.sin(t)) for t in np.linspace(pi*.10,pi*.78,8)]+[(0,o,z+.335)];tube(a,.0085,tuple(ir),.1,12)
    tube([(0,-.012,z+.245)]+[(0,-.045-.030*math.sin(t)*1.,z+.285-.030*math.cos(t)) for t in np.linspace(0,1.5*pi,9)],.0055,tuple(ir),.1,10)
    R=[(0,o+.013*math.cos(t),z+.318+.013*math.sin(t)) for t in np.linspace(0,2*pi,13)];tube(R,.0032,tuple(ir),.1,8)
    n=6;hx=lambda r,k=0:[(r*math.cos(2*pi*i/n+pi/6),o+r*math.sin(2*pi*i/n+pi/6)) for i in range(n)]
    def hexloft(pr,c,k):H.loft([[V((x,y,z+h)) for x,y in hx(r)] for r,h in pr],[[(0,0,0)]*n]*len(pr),True,True,vary(tuple(c),.02),k)
    hexloft([(.018,.300),(.022,.290),(.022,.282)],cu,.1);hexloft([(.016,.283),(.034,.262),(.050,.236),(.088,.205),(.094,.198),(.094,.191),(.086,.189)],cu,.1) # 帽
    for i in range(n): # 帽棱
        x,y=hx(.050)[i];x2,y2=hx(.092)[i];tube([(x,y,z+.237),(x2,y2,z+.204)],.0030,tuple(cu*.85),.1,6)
    hexloft([(.072,.190),(.076,.188),(.076,.180),(.070,.178)],ir,.1);hexloft([(.066,.032),(.074,.030),(.074,.020),(.060,.012),(.022,.004),(.008,-.012),(.002,-.018)],ir,.1)
    T,B=hx(.0715),hx(.0655)
    for i in range(n):
        tube([(B[i][0],B[i][1],z+.028),(T[i][0],T[i][1],z+.182)],.0042,tuple(ir),.1,8);j=(i+1)%n;m=lambda q,u:(q[i][0]*(1-u)+q[j][0]*u,q[i][1]*(1-u)+q[j][1]*u)
        tube([(*m([(a_*.5+b_*.5,c_*.5+d_*.5) for (a_,c_),(b_,d_) in zip(B,T)],0),z+.118),(*m([(a_*.5+b_*.5,c_*.5+d_*.5) for (a_,c_),(b_,d_) in zip(B,T)],1),z+.118)],.0022,tuple(ir),.1,6)
    lathe2((0,o,z),[(.022,.034),(.022,.060),(.016,.064)],br,.1,16);lathe2((0,o,z),[(.012,.062),(.024,.082),(.027,.100),(.022,.120),(.010,.132),(.001,.135)],_hex('fbeec6'),.6,16)
    return o
def item_lamp_glass(z,tf):
    o=-.24;n=6;h=lambda r:[(r*math.cos(2*pi*i/n+pi/6),o+r*math.sin(2*pi*i/n+pi/6)) for i in range(n)];B,T=h(.0640),h(.0700);P=[(x,y,z+.030) for x,y in B]+[(x,y,z+.181) for x,y in T];return tris('lant_glass',P,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],(1,1,1),'glass',parent=tf)
def item_mailbox():
    """信箱：弧顶铁皮箱，上面翻盖投信，下面小门带锁，门上压一束麦穗。原点在箱子背面正中，箱高 .34"""
    c=_hex('8a4a38');d=c*.72;br=_hex('c39a4c');ir=_hex('3f474d');w,h,t=.27,.25,.115
    def body(x0,x1,g,col,z0=-.17,bev=.010):
        pr=[(-.0,z0),(-t-g,z0),(-t-g,z0+h)]+[(-t/2-(t/2+g)*math.cos(a),z0+h+.062*math.sin(a)) for a in np.linspace(.15,pi-.15,9)]+[(0.,z0+h)];extr(pr,x0,x1,(0,0,0),tuple(col),.6,va=.02)
    body(-w/2,w/2,0,c);body(-w/2-.010,-w/2+.014,.006,d);body(w/2-.014,w/2+.010,.006,d)
    box((w-.05,.010,.062),(0,-t-.006,.055),axis=0,col=tuple(c*1.06),bev=.005,kind=.6,va=.01);box((w-.09,.006,.011),(0,-t-.012,.060),axis=0,col=tuple(ir*.5),bev=.002,kind=.1);tube([(-w/2+.03,-t-.006,.090),(w/2-.03,-t-.006,.090)],.0055,tuple(d),.6,10)
    box((w-.06,.010,.165),(0,-t-.005,-.072),axis=2,col=tuple(c*1.03),bev=.006,kind=.6,va=.01)
    for z in(-.125,-.022):tube([(-w/2+.028,-t-.010,z-.016),(-w/2+.028,-t-.010,z+.016)],.0060,tuple(d),.6,10)
    lathe((w/2-.052,0,0),[(0,0)]*1,tuple(br),.1,3) if 0 else None
    P=V((w/2-.050,-t-.010,-.072));dome(P,.013,(0,-1,0),tuple(br),h=.35);box((.0035,.004,.010),P+V((0,-.0045,0)),axis=2,col=tuple(ir*.4),bev=.001,kind=.1)
    # 麦穗：三根，每根两排麦粒
    for k,(dx,a,l) in enumerate(((-.030,.30,.085),(0,0,.105),(.030,-.30,.085))):
        b=V((-.018,-t-.013,-.140));u=V((math.sin(-a),0,math.cos(a)));e=b+u*l;tube([b,b+u*l*.6,e],.0018,tuple(br),.1,6)
        for i in range(5):
            for s in(-1,1):
                q=b+u*(l*(.46+.125*i))+V((u.z,0,-u.x))*s*.0058;v=(u+V((u.z,0,-u.x))*s*.45).normalized();tube([q-v*.006,q,q+v*.006],[.0012,.0036,.0008],tuple(br),.1,7)
    tube([(-.028,-t-.014,-.112),(-.008,-t-.014,-.112)],.0026,tuple(br),.1,6)
    for s in(-1,1): # 固定在石柱上的两只角铁
        box((.03,.006,.05),(s*.08,.000,-.185),axis=2,col=tuple(ir),bev=.002,kind=.1);dome((s*.08,-.004,-.198),.006,(0,-1,0),tuple(br),h=.5)
def item_tub():
    """木桶：十四片桶板，两片高出来挖了提手洞，两道铁箍带铆钉，里面装了大半桶水。高 .40，口径 .44"""
    w1=_hex('a8845c');ir=_hex('5d6468');n=14;R0,R1,H_=.178,.212,.40;q=np.random.default_rng(6)
    for k in range(n):
        a0,a1=2*pi*(k+.012)/n,2*pi*(k+1-.012)/n;hh=H_+(.085 if k in(0,7) else q.uniform(-.003,.003));c=tuple(w1*q.uniform(.86,1.10)*[1,1+q.normal(0,.01),1+q.normal(0,.015)])
        def ring(z,i_):
            r=R0+(R1-R0)*z/H_;o=[];m=5
            for u in np.linspace(0,1,m):a=a0+(a1-a0)*u;e=.0035 if u in(0,1) else 0;o.append(((r-e-i_)*math.sin(a),(r-e-i_)*math.cos(a),z))
            for u in np.linspace(1,0,m):a=a0+(a1-a0)*u;o.append(((r-.020+i_)*math.sin(a),(r-.020+i_)*math.cos(a),z))
            return [V(p) for p in o]
        zs=[(0,.004),(.005,0),(hh*.5,0),(hh-.006,0),(hh,.004)];H.loft([ring(z,i) for z,i in zs],[[(z,0,0)]*10 for z,_ in zs],True,True,vary(c,.02),1.1)
        if k in(0,7):
            a=(a0+a1)/2;r=R1+.006;d=V((math.sin(a),math.cos(a),0));s=V((d.y,-d.x,0))
            H.loft([[d*(r+e)+s*(.026*math.cos(t))+V((0,0,H_+.045+.013*math.sin(t))) for t in np.linspace(0,2*pi,17)[:-1]] for e in(.0015,-.030)],[[(0,0,0)]*16]*2,True,True,tuple(_hex('4a382a')),1.1)
    for z in(.075,.300):
        r=R0+(R1-R0)*z/H_;pr=[(r,z-.014),(r+.0045,z-.013),(r+.0052,z+.013),(r+.0008,z+.014)];H.loft([[V((a*math.cos(t),a*math.sin(t),b)) for t in np.linspace(0,2*pi,41)[:-1]] for a,b in pr],[[(0,0,0)]*40]*4,True,False,vary(tuple(ir),.02),.1)
        for s in(-.03,.03):a=-.6+s/r*1.;dome((( r+.005)*math.sin(a+pi),(r+.005)*math.cos(a+pi),z),.0055,(math.sin(a+pi),math.cos(a+pi),0),tuple(ir*1.2),h=.6)
    r=R0+(R1-R0)*.30/H_-.019;lathe((0,0,.298),[(r,0),(r*.98,.0015),(.001,.0015)],tuple(_hex('6f95a3')),.1,40)
def item_can():
    """浇花壶：旧铁皮，长嘴带莲蓬头，弯提手。高 .36"""
    c=_hex('7f9a94');d=c*.80
    lathe((0,0,0),[(.001,.004),(.092,.004),(.098,0),(.100,.004),(.100,.012),(.096,.014),(.094,.10),(.090,.205),(.092,.207),(.092,.213),(.088,.214),(.080,.216),(.080,.19)],tuple(c),.6,36)
    for z in(.055,.150):lathe((0,0,z),[(.0955,-.004),(.0985,0),(.0955,.004)],tuple(d),.6,36)
    tube([(.086,0,.055),(.150,0,.105),(.215,0,.205),(.262,0,.300)],[.020,.017,.013,.011],tuple(c*.97),.6,16);tube([(.10,0,.185),(.190,0,.172)],.0045,tuple(d),.6,8)
    u=V((.47,0,.88)).normalized();b=V((.262,0,.300));H.loft([[b+u*l+(V((u.z,0,-u.x))*math.cos(t)+V((0,1,0))*math.sin(t))*r for t in np.linspace(0,2*pi,21)[:-1]] for l,r in((0,.011),(.012,.013),(.040,.040),(.046,.041),(.050,.036),(.053,.001))],[[(0,0,0)]*20]*6,True,False,vary(tuple(c),.02),.6)
    for k in range(13):
        a=k*2.4;r=.0085*math.sqrt(k);p=b+u*.0535+(V((u.z,0,-u.x))*math.cos(a)+V((0,1,0))*math.sin(a))*r;dome(p,.0018,u,tuple(_hex('2f3a38')),h=.3)
    tube([(-.088,0,.060),(-.150,0,.085),(-.172,0,.150),(-.150,0,.215),(-.088,0,.232),(-.02,0,.262),(.055,0,.248),(.082,0,.205)],.0075,tuple(d),.6,12)
def item_boot(s,col,left):
    """胶靴一只：靴筒微微往后倒，口上一道厚边，侧面小扣带，鞋底有跟"""
    c=_hex(col);m=20;L=lambda z,y,rx,ry,tw=0:[((rx*math.cos(a)*(1+.10*math.sin(a)*(1 if left else -1)*tw))*s,(y+ry*math.sin(a))*s,z*s) for a in np.linspace(0,2*pi,m+1)[:-1]]
    up=[(.018,-.048,.043,.128,1),(.030,-.048,.0445,.130,1),(.052,-.045,.0435,.125,1),(.075,-.030,.0420,.106,.8),(.098,-.008,.0405,.080,.4),(.125,.012,.0395,.058,0),(.165,.020,.0405,.051,0),(.215,.022,.0440,.053,0),(.270,.023,.0490,.056,0),(.312,.024,.0520,.059,0),(.313,.024,.0555,.063,0),(.326,.024,.0560,.0635,0),(.329,.024,.0525,.060,0),(.327,.024,.0470,.054,0),(.20,.022,.036,.046,0),(.12,.014,.030,.046,0)]
    R_=[[V(p) for p in L(*q)] for q in up];H.loft(R_[:14],[[(0,0,0)]*m]*14,True,False,vary(tuple(c),.01),.6);H.loft(R_[13:],[[(0,0,0)]*m]*3,True,True,tuple(c*.22),.6)
    sole=_hex('3a3430') if col!='c9a04c' else c*.62
    so=[(.0,-.048,.046,.132,1),(.004,-.048,.0480,.1345,1),(.020,-.048,.0480,.1345,1),(.023,-.048,.0455,.131,1)];H.loft([[V(p) for p in L(*q)] for q in so],[[(0,0,0)]*m]*4,True,True,vary(tuple(sole),.01),.6)
    x=(1 if left else -1)*.0505*s;box((.006*s,.052*s,.016*s),(x,.018*s,.285*s),axis=1,col=tuple(c*.82),bev=.0025,kind=.6);box((.008*s,.016*s,.020*s),(x*1.02,-.004*s,.285*s),axis=1,col=tuple(_hex('b9b3a4')),bev=.002,kind=.1)

# ================= 标准路段：整条高速通用的一套。env.py 叫这里；沿线 a 到 b，直接照 side.py 和这里的尺寸扫
SG=json.load(open('工作目录/高速/gd/高速隧道/共用/路牌.json'));RGS=np.random.default_rng(77)
def uvc(n):x,y,w,h=SG['格子'][n];return np.array([x+1.5,y+1.5,w-3,h-3])/2048.
def plate(ob,n,c,nn,shape='方',k=1.,back=None):
    """一块牌：c 是中心，nn 是朝哪边（看牌的人那边）"""
    w,h=(v*k for v in SG['大小'][n]);nn=np.array(nn,float);nn[1]=0;nn/=np.linalg.norm(nn);u=np.cross(up,nn);x0,y0,dw,dh=uvc(n)
    if shape=='圆':a=np.linspace(0,2*np.pi,33)[:-1];r=np.c_[np.cos(a),np.sin(a)]*w*.492
    elif shape=='三角':r=np.array([(-w/2+.012,-h/2+.012),(w/2-.012,-h/2+.012),(0,h/2-.012)])
    else:
        q=min(.10*k,w*.09);r=np.array([(sx_*(w/2-q)+q*math.cos(t),sy_*(h/2-q)+q*math.sin(t)) for sx_,sy_,t0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)) for t in np.radians(np.linspace(t0,t0+90,5))])
    P_=lambda a,b,d:c+u*a+up*b+nn*d
    gy=hexs('#9aa19c') if back is None else back;B_=[P_(a,b,-.018) for a,b in r];put(ob,'漆',[c-nn*.018]+B_,[(0,1+i,1+(i+1)%len(r)) for i in range(len(r))],None,gy,-nn);[put(ob,'漆',[P_(*r[i],0),P_(*r[(i+1)%len(r)],0),B_[(i+1)%len(r)],B_[i]],[(0,1,2),(0,2,3)],None,gy*.95,u*(r[i][0]+r[(i+1)%len(r)][0])+up*(r[i][1]+r[(i+1)%len(r)][1])) for i in range(len(r))];V=[c]+[P_(a,b,0) for a,b in r];U=np.array([(0,0)]+list(r));U=np.c_[x0+(U[:,0]/w+.5)*dw,y0+(.5-U[:,1]/h)*dh];m=len(r);put(ob,'路牌',V,[(0,1+i,1+(i+1)%m) for i in range(m)],U,(1,1,1),nn)
def post(ob,c,h,r=.045,col='#a9afa5'):tube(ob,'漆',[c-up*.35,c+up*h,c+up*(h+.012)],[r,r,r*.6],hexs(col),12);tube(ob,'漆',[c-up*.02,c+up*.03],r*1.9,hexs('#8f958f'),12)
def sidesign(ob,s,e,names,dirn,u=13.42,base=0.):
    """路边的牌：names 从上往下；dirn=+1 给沿线往前开的车看"""
    T_,_=frame(float(s));nn=-T_*dirn;c=yt_(s,e*u,base);hs=[SG['大小'][n][1] for n,_ in names];z=2.1;L=[]
    for (n,sh_),h in list(zip(names,hs))[::-1]:L.append((n,sh_,z+h/2));z+=h+.05
    post(ob,c,z-.10)
    for n,sh_,y in L:plate(ob,n,c+up*y+nn*.085,nn,sh_);[bx(ob,'漆',c+up*(y+q)+nn*.057,np.cross(up,nn),up,(.07,.018,.012),hexs('#8f958f'),.003) for q in(-.14,.14)]
def gantrysign(ob,s,e,n,dirn):
    """悬臂大牌：柱子在护栏外面，牌子在两条车道上方，牌底离路 5.9 米"""
    T_,_=frame(float(s));nn=-T_*dirn;u=np.cross(up,nn);c=yt_(s,e*13.55,0);g=hexs('#b9bfba');R_=.17;y1,y2=6.55,8.05;w,h=SG['大小'][n]
    tube(ob,'石',[c-up*.5,c+up*.12,c+up*.16],[.42,.42,.38],hexs('#a8a398'),20);tube(ob,'漆',[c+up*.14,c+up*.19],.30,g*.8,20)
    for k in range(8):a=k*np.pi/4;b=c+np.array([math.cos(a),0,math.sin(a)])*.245;tube(ob,'漆',[b+up*.19,b+up*.24],.020,g*.7,6)
    tube(ob,'漆',[c+up*.19,c+up*8.45,c+up*8.52],[R_,R_*.82,R_*.4],g,20);ce=yt_(s,e*3.95,0);d=ce-c;d[1]=0;d/=np.linalg.norm(d);L=9.55
    for y in(y1,y2):A=c+up*y;tube(ob,'漆',[A+d*.05,A+d*L,A+d*(L+.02)],[.085,.070,.03],g,14);tube(ob,'漆',[A+d*.10,A+d*.30],.125,g*.9,14)
    for i in range(6):q=.35+i*(L-.5)/6;r=q+(L-.5)/6;a,b=(y1,y2) if i%2 else (y2,y1);tube(ob,'漆',[c+d*q+up*a,c+d*r+up*b],.032,g*.94,8,False)
    m=c+d*(L-.25-w/2)+up*(5.9+h/2);plate(ob,n,m+nn*.155,nn)
    for q in(-2.3,-.8,.8,2.3):bx(ob,'漆',m+u*q+nn*.110,u,up,(.035,h/2-.12,.027),g*.85,.004)
    COL.append(np.array([c-d*.2,c+d*.2,c+d*.2+up*3,c-d*.2,c+d*.2+up*3,c-d*.2+up*3]));return m
def paving(ob,s,bridge=False):
    strip(ob,'柏油',[(x,0.) for x in(-13.19,-11.5,-9.9,-8.3,-6.6,-5,-3.4,-1.5,1.5,3.4,5,6.6,8.3,9.9,11.5,13.19)],s,hexs('#83878e'),(0,1),uvx=True,f3=Y3,nc=False,smooth=True,coll=True)
    for e in(-1,1):
        if not bridge:strip(ob,'石',[(e*13.19,0),(e*13.20,-.4)],s,C['土'],(e,0),f3=Y3,nc=False)
        for u,w_ in((2.3,.20),(10.7,.20)):strip(ob,'标线',[(e*u-w_/2,.008),(e*u+w_/2,.008)],s,C['标线'],(0,1),uvx=True,f3=Y3,nc=False)
def lanes(ob,sa,sb,ph=0.):
    """车道线 6 米画、9 米空；空的中间一颗反光路钉"""
    for q in np.arange(math.ceil((sa-ph)/15)*15+ph,sb-6.01,15.):
        for e in(-1,1):
            strip(ob,'标线',[(e*6.6-.075,.008),(e*6.6+.075,.008)],np.linspace(q,q+6,4),C['标线'],(0,1),uvx=True,f3=Y3,nc=False)
            if q+10.5<sb:
                T_,N_=frame(float(q+10.5))
                for u,col in((6.6,'#f4f2e6'),(10.88,'#f4f2e6'),(2.12,'#f4f2e6')):c=yt_(q+10.5,e*u,.010);bx(ob,'漆',c,T_,up,(.055,.011,.050),hexs('#d8d6cb'),.008);[bx(ob,'反光',c+T_*f*.053+up*.002,T_,up,(.003,.006,.040),hexs(col),.001) for f in(-1,1)]
def median(ob,s,first=False):
    for e in(-1,1):strip(ob,'石',[(e*1.52,-.1),(e*1.50,.15),(e*1.47,.18),(e*1.30,.18),(e*1.28,.10)],s,C['路缘'],[(e,0),(e,1),(0,1),(-e,0)],f3=Y3,nc=False);COL.extend([])
    strip(ob,'草地',[(-1.29,.13),(1.29,.13)],s,hexs('#7d7a52'),(0,1),f3=Y3,nc=False)
    for e in(-1,1):strip(ob,'草地',[(e*1.02,.12),(e*1.10,.42),(e*1.06,.66),(e*.90,.82),(e*.55,.88),(0,.90)],s,hexs('#47703a'),[(e,0),(e,.1),(e,.5),(e,1),(0,1)],f3=Y3,nc=False,smooth=True)
    g=s[::4];COL.extend(np.array([yt_(a,0,0),yt_(b,0,0),yt_(b,0,.9),yt_(a,0,.9)])[[0,1,2,0,2,3]] for a,b in zip(g[:-1],g[1:]))
    m=int((s[-1]-s[0])/2.)
    for i in range(m):
        q=s[0]+(i+.5)*(s[-1]-s[0])/m;T_,_=frame(float(q));P_=yt_(q,0,0);k='篱1' if math.sin(q*.05)+.6*math.sin(q*.13+1)>.55 else '篱0';HED.append((PK.index(k),P_[0],P_[1],P_[2],math.atan2(-T_[2],T_[0])+(math.pi if i%2 else 0),1.))
def ditch(ob,s):
    prof=[(DI0-.10,-.5),(DI0-.10,-.05),(DI0+.04,-.05),(DI0+.10,-.40),(DI1-.10,-.40),(DI1-.04,-.05),(DI1+.12,-.05),(DI1+.12,-.5)]
    for e in(-1,1):strip(ob,'石',[(e*x,h) for x,h in prof],s,C['水沟'],[(-e,0),(0,1),(e,.2),(0,1),(-e,.2),(0,1),(e,0)],f3=Y3,nc=False,coll=True)
    clean(ob,s)
HED=[]
def std_ground(sa,sb,wall=True):
    """贴地的一段（路堑、地面、路堤）"""
    ob='路段';s=np.r_[np.arange(sa,sb-.5,2.),sb];paving(ob,s);ditch(ob,s);median(ob,s)
    for e in(-1,1):
        stonewall(ob,sa,sb,e,RGS);benchdrain(ob,sa,sb,e);wbeam(ob,sa-.9 if sa>LEN else sa,sb+.9 if sb<0 else sb,e)
def std_bridge(sa,sb,depth,piers=()):
    """桥面：箱形的梁，两边护栏，柱子两根"""
    ob='桥';s=np.r_[np.arange(sa,sb-.5,2.),sb];paving(ob,s,True);median(ob,s);cc=hexs('#cfcabd');hf=13.2
    pf=[(hf,0.),(hf+.02,-.06),(hf,-.39),(8.8,-.52),(7.9,-depth),(-7.9,-depth),(-8.8,-.52),(-hf,-.39),(-hf-.02,-.06),(-hf,0.)]
    strip(ob,'石',pf,s,cc,[(1,.3),(1,0),(.2,-1),(1,-.3),(0,-1),(-1,-.3),(-.2,-1),(-1,0),(-1,.3)],f3=Y3,nc=False)
    for e in(-1,1):
        s2=np.arange(sa+.9,sb+.01,2.);bridgerail(ob,sa+.9,s2[-1],e)
        strip(ob,'漆',[(e*(hf-.25),-.47),(e*(hf-.25),-.60)],s,hexs('#8f958f'),(e,0),f3=Y3,nc=False)          # 滴水
        for v in np.arange(sa+6,sb-1,12.):T_=yt_(v+.5,0,0)-yt_(v-.5,0,0);bx(ob,'漆',yt_(v,e*12.42,.006),T_,up,(.30,.006,.11),hexs('#5f655f'),.002);[bx(ob,'漆',yt_(v+q,e*12.42,.013),T_,up,(.018,.003,.10),hexs('#3a3d39'),.001) for q in np.linspace(-.24,.24,7)];tube(ob,'漆',[yt_(v,e*12.42,-.35),yt_(v,e*12.42,-.95)],.07,hexs('#8f958f'),12)          # 排水口
    for (x,y,az,z,g) in piers:
        a=math.radians(az);T_=np.array([math.cos(a),0,math.sin(a)]);N_=np.cross(up,T_);c=np.array([x-OX,z,y-OZ])
        bx(ob,'石',c-up*(depth+.62),N_,up,(7.3,.60,1.10),cc,.10)
        for q in(-6,6):
            b=c+N_*q;zb=float(hm(b[0]+OX,b[2]+OZ));tube(ob,'石',[np.array([b[0],zb-1.5,b[2]]),np.array([b[0],z-depth-1.2,b[2]])],.90,cc,28,False);tube(ob,'石',[np.array([b[0],zb-1.,b[2]]),np.array([b[0],zb+.25,b[2]]),np.array([b[0],zb+.35,b[2]])],[1.35,1.35,1.22],hexs('#b9b4a4'),28)
            for v in(-.55,.55):bx(ob,'漆',np.array([b[0],z-depth-.05,b[2]])+T_*v,N_,up,(.45,.06,.28),hexs('#4a4f4c'),.01)
def abutment(s0,sgn=1):
    """桥头：伸缩缝、桥台、两边翼墙；护栏从波形钢板换成桥上的白栏杆，中间一根石柱接住两边"""
    ob='桥';T_,N_=frame(float(s0))
    for w_,h,col in((.22,.004,'#6b716b'),(.05,.010,'#2f312f')):strip(ob,'漆',[(-13.1,h),(-1.6,h)],np.array([s0-w_,s0+w_]),hexs(col),(0,1),f3=Y3,nc=False);strip(ob,'漆',[(1.6,h),(13.1,h)],np.array([s0-w_,s0+w_]),hexs(col),(0,1),f3=Y3,nc=False)
    f=FrS(s0+sgn*.55,s0+sgn*.55+.001,1,0);o=yt_(s0+sgn*.62,-13.9,0);o2=yt_(s0+sgn*.62,13.9,0);u=(o2-o);L=np.linalg.norm(u);u/=L;F_=Fr(o,u);F_=F_ if F_.n@(T_*sgn)>0 else Fr(o2,-u)
    ashlar(ob,'石',Polygon([(0,-7.5),(L,-7.5),(L,-.42),(0,-.42)]),F_,C['石'],rh=.42,ln=(.7,1.4),depth=.10,rg=RGS,mort=C['灰缝'])
    bx(ob,'石',(o+o2)/2-up*.34-T_*sgn*.35,u,up,(L/2,.19,.62),hexs('#cfcabd'),.03)          # 台帽（在桥面板下面）
    for e in(-1,1):
        A=yt_(s0+sgn*.62,e*13.55,0);B=yt_(s0-sgn*7.0,e*13.55,0);d=(B-A);Lw=np.linalg.norm(d);d/=Lw;F2=Fr(A,d);F2=F2 if F2.n@(N_*e)>0 else Fr(B,-d);rv=F2.o is B or np.allclose(F2.o,B);pt=[(0,-7.5),(0,.02),(Lw,.02),(Lw,-2.)] if not rv else [(Lw,-7.5),(Lw,.02),(0,.02),(0,-2.)]
        ashlar(ob,'石',Polygon(pt),F2,C['石'],rh=.42,ln=(.7,1.4),depth=.10,rg=RGS,mort=C['灰缝']);bx(ob,'石',(A+B)/2+up*.08-F2.n*.16,d,up,(Lw/2+.03,.07,.22),hexs(C['压顶']),.02)
        endpost(ob,s0+sgn*.45,e,12.60,13.26,1.12,RGS,w=.44)

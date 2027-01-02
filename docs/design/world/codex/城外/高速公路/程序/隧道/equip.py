# ================= 洞里的设备（一个洞一份）。长度的分界跟公路隧道同一张表
W_=W
def inner(ob,mat,P,r,col,n=24):
    P=np.array(P,float);ax=P[-1]-P[0];ax/=np.linalg.norm(ax);u=np.cross(ax,up);u/=np.linalg.norm(u);v=np.cross(u,ax);t=np.linspace(0,2*np.pi,n+1)
    for i in range(len(P)-1):
        V=np.concatenate([P[q]+(u*np.cos(t)[:,None]+v*np.sin(t)[:,None])*r[q] for q in(i,i+1)]);F=np.array([q for a in range(n) for q in((a,a+1,n+1+a+1),(a,n+1+a+1,n+1+a))]);m=V[F].mean(1);c=(P[i]+P[i+1])/2;d=-(u*((m-c)@u)[:,None]+v*((m-c)@v)[:,None])+(P[i]-P[i+1])*.3;put(ob,mat,V,F,None,col,d,smooth=True)
free=lambda s,r:not(near(s,NS,1.6+r) or near(s,XS,1.3+r) or near(s,ES,.8+r))
def spot(s,r):return next((float(s+d) for d in(0,1,-1,2,-2,3,-3,4,-4,5,-5) if free(s+d,r)),float(s))
mk.TAG[0]='井盖'
for s in np.arange(42,LEN-10,60.):          # 检查井：外边路肩上
    x0=o_*(RIN(o_)-.85);t=np.linspace(0,2*np.pi,33)[:-1]
    for r0,r1,h,co in((.40,.345,.004,hexs('#6f6c66')),(.335,.0,.006,hexs('#7f7b74'))):
        V=np.array([v for r in(r0,r1) for v in X3(s+r*np.cos(t),x0+r*np.sin(t),np.full(32,h))]);put(ob_('洞身',s),'铁',V,[q for a in range(32) for q in((a,(a+1)%32,32+(a+1)%32),(a,32+(a+1)%32,32+a))],V[:,[0,2]],co,up)
if LONG>=1:
    mk.TAG[0]='喇叭'
    for s in np.arange(26,LEN-12,50.):
        e=o_;T_,N_=frame(s);o=-N_*e;ob=ob_('设备',s);B=at_(s,e*(W-.02),3.45);a=B+o*.26;w=T_*(1 if k<0 else -1);d=o*.62-up*.42-w*.66;d/=np.linalg.norm(d);sd=np.cross(d,up);sd/=np.linalg.norm(sd);v_=np.cross(sd,d)          # 对着开来的车、往下
        bx(ob,'漆',B+o*.006,T_,up,(.075,.095,.022),IR,.006);bar(ob,'漆',B+o*.02,a-d*.0-up*.0,.034,.034,IR,.006)
        for q in(-1,1):bar(ob,'漆',a+sd*q*.092,a+sd*q*.092+d*.13,.010,.036,IR,.002,up=v_);tube(ob,'漆',[a+sd*q*.080+d*.11,a+sd*q*.104+d*.11],.012,SS,10)
        bar(ob,'漆',a-sd*.095,a+sd*.095,.036,.012,IR,.002,up=d)
        a2=a+d*.03;tube(ob,'漆',[a2,a2+d*.008,a2+d*.105,a2+d*.118,a2+d*.125,a2+d*.19,a2+d*.26,a2+d*.315,a2+d*.322],[.060,.070,.072,.066,.050,.078,.128,.182,.186],GY*1.04,28,False);tube(ob,'漆',[a2-d*.001,a2+d*.0005],[.060,.060],GY,28);inner(ob,'漆',[a2+d*.323,a2+d*.262,a2+d*.19,a2+d*.13],[.180,.124,.072,.044],GY*.86,28)
        tube(ob,'漆',[a2+d*.129,a2+d*.131],[.046,.046],GY*.45,20);tube(ob,'漆',[a2+d*.130,a2+d*.20,a2+d*.225,a2+d*.235],[.022,.030,.022,.006],GY*.7,16)
        tube(ob,'漆',[a2+d*.05+up*.066,a2+d*.03+up*.13,B+o*.05+up*.13,B+o*.012+up*.07],.007,IR,6)
    mk.TAG[0]='摄像头'
    for s in np.linspace(34,LEN-34,max(2,int(round(LEN/105)))):
        e=i_;s=round(s/4)*4+2.;s+=4 if near(s,XS,3) else 0;T_,N_=frame(s);o=-N_*e;ob=ob_('设备',s);B=at_(s,e*(W-.06),3.5);w=T_*(1 if k<0 else -1);a=B+o*.34+up*.02;d=w*.93+o*.18-up*.22;d/=np.linalg.norm(d);sd=np.cross(d,up);sd/=np.linalg.norm(sd);v=np.cross(sd,d)
        B=at_(s,e*(W-.02),3.5);bx(ob,'漆',B+o*.004,T_,up,(.065,.085,.022),IR,.006);bar(ob,'漆',B+o*.02,a-v*.085,.036,.036,IR,.008);tube(ob,'漆',[a-v*.098,a-v*.052],[.026,.030],IR,14)
        bx(ob,'漆',a,d,v,(.17,.052,.058),hexs(C['白'])*.95,.016);bx(ob,'漆',a+v*.064+d*.035,d,v,(.205,.004,.070),hexs(C['白'])*.9,.003)
        for q in(-.09,.09):bx(ob,'漆',a+v*.056+d*q,d,v,(.012,.008,.030),hexs(C['白'])*.8,.002)
        for q in(-1,1):bx(ob,'漆',a+v*.050+d*.035+sd*q*.068,d,v,(.205,.016,.003),hexs(C['白'])*.9,.001)
        bx(ob,'漆',a+d*.170,d,v,(.004,.040,.046),hexs('#23282a'),.002);tube(ob,'漆',[a+d*.172,a+d*.186],[.030,.028],hexs('#11151a'),18)
if LONG>=2:
    mk.TAG[0]='电缆架';a0,a1=6.,LEN-6.;ht=6.30;sg=np.arange(a0,a1+.01,2.);TY=hexs('#a9afa5')
    for x in(-.19,.19):sx_=1 if x>0 else -1;strip('设备','漆',[(x-sx_*.030,ht+.008),(x-sx_*.030,ht),(x,ht),(x,ht+.10),(x-sx_*.022,ht+.10),(x-sx_*.022,ht+.092),(x-sx_*.008,ht+.092),(x-sx_*.008,ht+.008),(x-sx_*.030,ht+.008)],sg,TY,[(-sx_,0),(0,-1),(sx_,0),(0,1),(-sx_,0),(0,-1),(-sx_,0),(0,1)])
    for s in np.arange(a0+.2,a1,.4):bar(ob_('设备',s),'漆',at_(s,-.185,ht+.018),at_(s,.185,ht+.018),.045,.016,TY*.92,0)
    for z in range(NC):
        q=[v for v in sg if CH(v)==z];q=np.array(q+[v for v in sg if q and v>q[-1]][:1])
        if len(q)>1:
            for x,r,co in((-.11,.032,'#4a524f'),(-.035,.026,'#5a635f'),(.045,.034,'#4a524f'),(.12,.024,'#7a6858')):tube(f'设备{T.n}_{z+1}','漆',X3(q,np.full(len(q),x),np.full(len(q),ht+.027+r)),r,hexs(co),7)
    for s in np.arange(a0,a1+.01,4.):
        T_,N_=frame(s)
        for x in(-.205,.205):bar(ob_('设备',s),'漆',at_(s,x,ht-.03),at_(s,x,VH(x)+.02),.016,.016,TY*.85,0,up=T_);bx(ob_('设备',s),'漆',at_(s,x,VH(x)-.006),T_,up,(.045,.010,.035),TY*.85,.002)
        bar(ob_('设备',s),'漆',at_(s,-.23,ht-.013),at_(s,.23,ht-.013),.045,.03,TY*.85,.005)
    mk.TAG[0]='风机'
    for s in FS:
        for x in(-1.40,1.40):
            T_,N_=frame(s);ob=ob_('设备',s);c=at_(s,x,5.72);t3=at_(s+1,x,5.72)-at_(s-1,x,5.72);t3/=np.linalg.norm(t3);v=np.cross(N_,t3);v*=np.sign(v[1]);R=.40
            sg_=[(-1.70,.425),(-1.67,.435),(-1.62,.425),(-1.60,R),(-.62,R),(-.60,.43),(-.55,.43),(-.53,R+.012),(.53,R+.012),(.55,.43),(.60,.43),(.62,R),(1.60,R),(1.62,.425),(1.67,.435),(1.70,.425)];tube(ob,'漆',[c+t3*a for a,_ in sg_],[r for _,r in sg_],GY,40,False)
            for q in(-1,1):
                inner(ob,'漆',[c+t3*q*1.70,c+t3*q*1.58,c+t3*q*.0],[.425,.365,.35],GY*.72,40)
                for r in(.13,.24,.35):a=np.linspace(0,2*np.pi,25);tube(ob,'漆',[c+t3*q*1.665+(N_*math.cos(b)+v*math.sin(b))*r for b in a],.007,IR*1.2,5,False)
                for b in np.arange(3)*np.pi/3:bar(ob,'漆',c+t3*q*1.668+(N_*math.cos(b)+v*math.sin(b))*.41,c+t3*q*1.668-(N_*math.cos(b)+v*math.sin(b))*.41,.014,.012,IR*1.2,.002,up=t3)
            for q in(-.58,.58):
                b=c+t3*q
                for z in(-1,1):xx=x+z*.30;a=b+N_*z*.30+v*.33;tp=a.copy();tp[1]=at_(s+q,0,0)[1]+VH(xx)+.03;bar(ob,'漆',a-v*.12,tp,.05,.05,IR,.006,up=T_);bx(ob,'漆',tp-up*.05,T_,up,(.09,.02,.07),IR,.005)
                tube(ob,'漆',[b-t3*.035,b-t3*.033,b+t3*.033,b+t3*.035],[.425,.443,.443,.425],IR*1.15,40,False);bar(ob,'漆',b+N_*.36+v*.30,b-N_*.36+v*.30,.06,.04,IR,.006)
            y_=np.sign(-x)*N_;bx(ob,'漆',c+y_*.44,t3,v,(.15,.10,.055),GY*.92,.012);bx(ob,'漆',c+y_*.497,t3,v,(.13,.08,.004),GY*1.05,.002);mk.TAG[0]='风机线';tube(ob,'漆',[c+y_*.45+v*.09,c+y_*.47+v*.20,c+y_*.62+v*.42,at_(s,x+np.sign(-x)*(abs(x)-.19),6.36)],.014,hexs('#3b4341'),8);mk.TAG[0]='风机';GEAR['风机'].append(dict(洞=T.n,离东口=s,位置=[round(float(p),3) for p in c],沿线=[round(float(p),4) for p in t3],叶离中心=1.02))
mk.TAG[0]='车道灯'
# ---- 车道灯：顺着开的人看到绿箭头，开反了的人看到红叉。两头洞口里 2.2 米、中间每 110 米左右
SL_=[2.2]+[round(v/4)*4+2. for v in np.linspace(0,LEN,max(2,int(round(LEN/110)))+1)[1:-1]]+[LEN-2.2];SL_=[v+(12 if near(v,FS,6) else 0) for v in SL_]
for s in SL_:
    T_,N_=frame(s);ob=ob_('设备',s);w=-T_ if k<0 else T_          # w：绿箭头那一面朝哪边（朝着开过来的车）
    for x in lc:
        c=at_(s,x,5.34);bx(ob,'漆',c,N_,up,(.33,.33,.060),hexs('#39413f'),.014)
        for f in(w,-w):
            u=np.cross(up,f)
            for q in(-1,1):bx(ob,'漆',c+N_*q*.322+f*.088,N_,up,(.007,.325,.032),hexs('#2c3231'),.003)
            bx(ob,'漆',c+up*.325+f*.100,N_,up,(.335,.007,.045),hexs('#2c3231'),.002);bx(ob,'漆',c+f*.0585,N_,up,(.300,.300,.004),hexs('#161b1c'),.001)
        u=np.cross(up,w);GA=[(-.05,.21),(.05,.21),(.05,-.02),(.15,-.02),(0,-.23),(-.15,-.02),(-.05,-.02)];put(ob,'反光',[c+w*.064+u*a+up*b for a,b in GA],[(0,1,2),(0,2,6),(3,4,5),(2,3,5),(2,5,6)],None,hexs('#5fe79d'),w)
        u=np.cross(up,-w)
        for q in(-1,1):d=(u*q+up)/math.sqrt(2);n=(u-up*q)/math.sqrt(2);put(ob,'反光',[c-w*.064+d*a+n*b for a,b in((-.25,-.045),(.25,-.045),(.25,.045),(-.25,.045))],[(0,1,2),(0,2,3)],None,hexs('#ff6a55'),-w)
        for q in(-.2,.2):bar(ob,'漆',c+N_*q+up*.32,at_(s,x+q,VH(x+q)+.02),.03,.03,IR,.004,up=T_);bx(ob,'漆',at_(s,x+q,VH(x+q)-.008),T_,up,(.07,.012,.05),IR,.003)
    GEAR['车道灯'].append(dict(洞=T.n,离东口=s))
mk.TAG[0]=''

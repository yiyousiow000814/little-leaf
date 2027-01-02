# 渡口村 11202 门前的地、矮墙、大门、小门、排水。u 往右（从街上看），v 往屋里，z 相对一楼地板 51.85
PV=-.93;KB=-6.03;RD=-1.05;FL=-2.60;RA=-1.90   # 人行道、路沿、马路、平的到哪里、斜到哪里
WT=.20;GATEU=(-9.34,-5.84)                       # 墙顶 52.05；车门两根柱子
SLC=np.array(lin('c3b9a4'));WLC=np.array(lin('bba985'));CPC=np.array(lin('d0c19d'));WDG=np.array(lin('93683f'));q_=np.random.default_rng(77)
def gz_(v):return PV if v<=FL else YD if v>=RA else PV+(YD-PV)*(v-FL)/(RA-FL)
def slabs(name,u0,u1,rows,zf,holes=(),L=.66,shift=0.,c=SLC):
    """石板：一排一排跟路平行，接缝对齐人行道；zf(u,v) 是面高"""
    for r,(a,b) in enumerate(rows):
        x=u0-((r+shift)%2)*L/2
        while x<u1-.02:
            s,t=max(x,u0),min(x+L,u1);x+=L
            if t-s<.05:continue
            cv=(a+b)/2
            for h in holes: # 碰到台阶、草地就切齐，不留缺口
                if h[2]<cv<h[3] and s<h[1] and t>h[0]:
                    if s<h[0]:t=h[0]
                    elif t>h[1]:s=h[1]
                    else:t=s
            if t-s<.05:continue
            cu=(s+t)/2
            n9=len(H.v);box((t-s-.008,b-a-.008,.07),(cu,cv,-.035),axis=0,col=c*(1+q_.normal(0,.013))*(.965 if q_.random()<.12 else 1),bev=.007,kind=.2,va=0)
            for i in range(n9,len(H.v)):p=H.v[i];H.v[i]=(p[0],p[1],p[2]+zf(p[0],p[1]))
    a,b=rows[0][0],rows[-1][1]
    for (ra,rb) in rows: # 缝底
        za,zb=0,0;us=sorted({u0,u1,*np.arange(u0,u1,1.),*[h[k] for h in holes for k in(0,1) if u0<h[k]<u1]})
        for s,t in zip(us[:-1],us[1:]):
            if any(h[0]<=(s+t)/2<=h[1] and h[2]<(ra+rb)/2<h[3] for h in holes):continue
            H.add([(u_,v_,zf(u_,v_)-.012) for u_,v_ in((s,ra),(t,ra),(t,rb),(s,rb))],[(0,1,2,3)],tuple(c*.72),[(0,0,0)]*4,.2)
    thing(name,0,0,0)
def wall_(P0,P1,zb,zt,th=.34,cap=True,sd=1,c=WLC,hs=.235):
    """一段石墙：一层一层水平，石头长短不一，接缝错开，墙顶一排厚石板"""
    q=np.random.default_rng(sd);d=V((P1[0]-P0[0],P1[1]-P0[1],0));Lw=d.length;a=math.atan2(d.y,d.x);R=M.Rotation(a,3,'Z');n0=len(H.v);zc=zt-(.09 if cap else 0);n=max(1,round((zc-zb)/hs));h=(zc-zb)/n
    for r in range(n):
        x=0.;e=[0.]
        while x<Lw-.01:
            l=q.uniform(.34,.66);l=Lw-x if Lw-x-l<.24 else l;x+=l;e.append(x)
        for s,t in zip(e[:-1],e[1:]):
            g=q.random();k=.94 if g<.09 else 1.05 if g<.16 else 1+q.normal(0,.014);box((t-s-.010,th+q.normal(0,.004),h-.010),((s+t)/2,0,zb+(r+.5)*h),axis=0,col=c*k,bev=.014,kind=.2,va=0);handcut(q,.007)
    box((Lw-.02,th-.05,zc-zb),(Lw/2,0,(zb+zc)/2),axis=0,col=c*.80,bev=.001,kind=.21,va=0)
    if cap:
        m=max(1,round(Lw/.78));x=0
        for j in range(m):l=Lw/m;box((l-.007,th+.08,.09),((j+.5)*l,0,zt-.045),axis=0,col=CPC*(1+q.normal(0,.012)),bev=.014,kind=.2,va=0);handcut(q,.005)
    for i in range(n0,len(H.v)):p=R@V(H.v[i]);H.v[i]=(p.x+P0[0],p.y+P0[1],p.z)
def post_(u,v,zb,zt,w=.44,sd=1,ang=0.):
    """门柱：跟墙一样的石头，整块一层，左右错缝；面是平的，顶上一块整石板"""
    q=np.random.default_rng(sd);n=round((zt-zb)/.235);h=(zt-zb)/n
    for r in range(n):
        k=.60 if r%2 else .40
        for s,t in((-w/2,-w/2+w*k),(-w/2+w*k,w/2)):box((t-s-.006,w,h-.008),(u+(s+t)/2,v,zb+(r+.5)*h),axis=0,col=WLC*(1.03+q.normal(0,.016)),bev=.014,kind=.2,va=0)
    box((w-.03,w-.03,zt-zb),(u,v,(zb+zt)/2),axis=2,col=WLC*.8,bev=.001,kind=.21,va=0)
    box((w+.12,w+.12,.10),(u,v,zt+.05),axis=0,col=CPC,bev=.018,kind=.2,va=0);handcut(q,.004)
def gateleaf(W,Hh,c,brace=1):
    """木门扇：上下横档、竖板、一根斜撑，原点在左下角"""
    n=round(W/.125);p=W/n
    for i in range(n):box((p-.030,.024,Hh-.04),((i+.5)*p,0,Hh/2+.02),axis=2,col=c*(1+q_.normal(0,.03)),bev=.006,kind=1.1,va=.03)
    for z in(.20,Hh-.20):box((W,.045,.10),(W/2,.034,z),axis=0,col=c*.93,bev=.008,kind=1.1,va=.02)
    for s in(.045,W-.045):box((.09,.05,Hh),(s,.030,Hh/2),axis=2,col=c*.96,bev=.008,kind=1.1,va=.02)
    m=max(1,round(W/1.7))
    for k in range(m):
        a,b=.09+k*(W-.18)/m,.09+(k+1)*(W-.18)/m;dx,dz=b-a,Hh-.50;box((math.hypot(dx,dz),.040,.085),((a+b)/2,.032,Hh/2),rot=M.Rotation(-math.atan2(dz,dx)*(1 if k%2==0 else -1),3,'Y'),axis=0,col=c*.93,bev=.007,kind=1.1,va=.02)
def rope_coil(name,u,v,z):
    for k in range(5):
        for j in range(2 if k<4 else 1):r=.20-.034*j-.004*k;tube([V((r*math.cos(a),r*math.sin(a),.018+.032*k)) for a in np.linspace(0,2*pi,29)],.0165,tuple(np.array(lin('c6a873'))*(1-.05*(k%2))),.6,8)
    thing(name,u,v,z)
def creel(name,u,v,z,R=.21,h=.30,c='b88d55'):
    """装鱼的竹篓：竹条编的，口小肚大，空的"""
    k=np.array(lin(c));prof=[(.78,0),(1.,.10),(1.03,.17),(.90,.25),(.70,.30)]
    for i in range(20):
        a=2*pi*i/20;tube([V((R*r*math.cos(a),R*r*math.sin(a),z_)) for r,z_ in prof],.006,tuple(k*.92),1.1,5)
    for j,z_ in enumerate(np.linspace(.012,h-.01,15)):
        r=R*float(np.interp(z_,[p[1] for p in prof],[p[0] for p in prof]));tube([V(((r+.006*(1 if (i+j)%2 else -1))*math.cos(2*pi*i/40),(r+.006*(1 if (i+j)%2 else -1))*math.sin(2*pi*i/40),z_)) for i in range(41)],.0088,tuple(k*(1+.05*(j%3-1))),1.1,5)
    tube([V((R*.72*math.cos(a),R*.72*math.sin(a),h)) for a in np.linspace(0,2*pi,33)],.014,tuple(k*.82),1.1,8);lathe((0,0,.01),[(0,0),(R*.78,0)],tuple(k*.4),1.1,20)
    tube([V((-R*.72,0,h)),V((-R*.5,0,h+.13)),V((0,0,h+.18)),V((R*.5,0,h+.13)),V((R*.72,0,h))],.010,tuple(k*.8),1.1,7);thing(name,u,v,z)
def net_(name,u0,u1,z0,zt):
    """洗好的抄网和一张渔网搭在墙上一根木杆上晾，网自己垂下来"""
    c=np.array(lin('7f9a94'));w=u1-u0
    for s in(u0+.12,u1-.12):tube([V((s,0,zt)),V((s,-.16,zt)),V((s,-.17,zt+.05))],.012,IR,.1,8)
    tube([V((u0-.12,-.14,zt+.012)),V((u1+.12,-.14,zt+.012))],.022,lin('8f6b47'),1.1,10)
    n,m=int(w/.12),9;sag=lambda s:z0+.30*(.5-.5*math.cos(2*pi*s*2))*.55+.10*math.sin(5*s)
    def p(i,j,side):
        s=i/n;t=j/m;zb=sag(s)+(.16 if side else 0);z=zt+.03-(zt+.03-zb)*t;y=-.165-.025*math.sin(s*w*9+.6)*t-.012*t if not side else -.112+.012*math.sin(s*w*8)*t;return V((u0+s*w+.02*math.sin(t*3+s*20),y,z))
    for side in(0,1):
        for i in range(0,n):
            for dr in(1,-1):
                P=[];k=i
                for j in range(m+1):P.append(p(i+(j%2)*.5*dr+.5,j,side))
                tube(P,  .0042,c*(.92 if side else 1),.6,4,cap=False)
        tube([p(i,m,side) for i in range(n+1)],.0075,lin('c6a873'),.6,6)
        if not side:
            for i in range(1,n,4):dome(tuple(p(i,m,0)),.020,(0,-1,0),lin('c9793f'),h=1.)
    thing(name,0,0,0)
def bush_(name,L,seed=3,cols=('7fa552','8fb35c','6f9a4e','9cbc66')):
    q=np.random.default_rng(seed);A=[];N=[];S=[];C=[]
    for u,v,z,r,h in L:
        n=int(1500*r*(h+r));d=q.normal(0,1,(n,3));d[:,2]=abs(d[:,2]);d/=np.linalg.norm(d,axis=1,keepdims=True);rr=q.uniform(.80,1.,(n,1));w=1+.10*np.sin(d[:,:1]*9+u)+.08*np.sin(d[:,1:2]*11+v);p=np.array((u,v,z))+d*rr*w*np.array((r,r,h));A.append(p);N.append(d);S.append(q.uniform(.055,.085,n));k=np.array([lin(c) for c in cols])[q.integers(0,len(cols),n)];C.append(k*(.72+.42*d[:,2:]))
        lathe((u,v,z),[(r*.86,0),(r*.9,h*.3),(r*.75,h*.62),(r*.3,h*.84),(0,h*.88)],tuple(np.array(lin(cols[2]))*.72),.6,20)
    A,N,S,C=map(np.concatenate,(A,N,S,C));ITEMS[name]=(0,0,0);part('it_'+name,HX);P=np.array([tuple(HX@V(a)) for a in A]);R3=np.array(HX.to_3x3());leaves('it_'+name,P,N@R3.T,S,C)
def site():
    gu0,gu1=GATEU
    # 人行道和门前：同一种石板，一条直缝隔开
    zp=lambda u,v:PV-.008*(-3.20-v)/1. if v<-3.2 else PV
    PR=[(KB+.16+(i)*.527,KB+.16+(i+1)*.527) for i in range(5)];VS=PR[-1][1]
    dc=(gu0+.1,gu1-.1)
    def zk(u,v): # 车进出的那一段路缘放低
        z=zp(u,v);t=max(0,min(1,(min(u-dc[0]+.9,dc[1]+.9-u))/.9));w=max(0,min(1,(-v-4.3)/1.55));return z-.085*t*w
    slabs('pavement',-11.6,8.1,PR,zk)
    x=-11.6
    while x<8.05: # 路沿石
        w9=min(1.,8.1-x);u=x+w9/2;n9=len(H.v);box((w9-.008,.16,.30),(u,KB+.08,-.146),axis=0,col=np.array(lin('aaa394'))*(1+q_.normal(0,.015)),bev=.016,kind=.2,va=0);x+=1.
        for i in range(n9,len(H.v)):p=H.v[i];H.v[i]=(p[0],p[1],p[2]+zk(p[0],KB+.02))
    thing('kerb',0,0,0)
    box((56,12.,.2),(-3,KB-6.,RD-.10),axis=0,col=lin('83858a'),bev=.005,kind=.3,va=0);thing('road',0,0,0)
    inner=-3.24
    YR=[(VS,inner+.30+.02),(inner+.32,FL)];n=5;RR=[(FL,RA)];YY=[(RA,-1.26),(-1.26,-.85),(-.85,-.44),(-.44,-.03)]
    zy=lambda u,v:gz_(v)
    slabs('front_paving',-5.80,7.66,[(VS,FL-.0)][:0]+[(VS,(VS+FL)/2),((VS+FL)/2,FL)]+RR+YY,zy,holes=[(-2.19,.76,-1.26,0),(1.02,7.7,RA,0)],shift=1)
    BY=[(VS,(VS+FL)/2),((VS+FL)/2,FL),(FL,RA)]+[(RA+i*.47,RA+(i+1)*.47) for i in range(10)]
    slabs('bay_paving',gu0+.18,-5.80,BY,zy,shift=1)
    # 排水沟：铁箅子，平着嵌在斜面下面
    x=gu0+.24
    while x<.72:
        for k in range(9):box((.030,.15,.018),(x+.05+k*.055,RA+.085,YD+.006),axis=1,col=IR,bev=.003,kind=.1,va=0)
        for s in(0,.17):box((.50,.018,.022),(x+.27,RA+s,YD+.006),axis=0,col=IR,bev=.003,kind=.1,va=0)
        box((.52,.15,.01),(x+.27,RA+.085,YD-.001),axis=0,col=lin('2c3033'),bev=0,kind=.1,va=0);x+=.52
    thing('drain',0,0,0)
    # 矮墙：大门柱 → 小门 → 右边的院墙
    zb=PV-.15;V0=-3.34
    wall_((gu1+.20,V0),(-.90,V0),zb,WT,sd=11);wall_((.78,V0),(7.66,V0),zb,WT,sd=12);thing('front_wall',0,0,0)
    for i,u in enumerate((-.86,.74)):post_(u,V0,zb,WT+.12,w=.40,sd=20+i)
    thing('small_gate_posts',0,0,0)
    for i,u in enumerate((gu0,gu1)):post_(u,V0+.02,zb,.55,w=.46,sd=30+i)
    thing('car_gate_posts',0,0,0)
    # 左边邻居那一侧：墙一直砌到门柱，没有铁板
    wall_((gu0-.23,V0),(-11.6,V0),zb,.25,sd=13);thing('left_wall',0,0,0)
    wall_((7.83,V0-.17),(7.83,13.2),YD-.3,1.10,th=.36,sd=14);thing('right_wall',0,0,0)
    wall_((-9.22,-.16),(-9.22,3.4),YD-.2,-.45,sd=15);wall_((-9.22,-.16),(-10.6,.19),YD-.2,-.45,sd=16);wall_((-10.9,-3.17),(-10.55,.19),YD-.2,1.10,sd=17);wall_((-10.55,.19),(-10.55,3.4),YD-.2,1.10,sd=18);wall_((-10.55,3.4),(-8.05,3.4),YD-.2,1.10,sd=19)
    wall_((-5.62,2.72),(-9.05,2.72),YD-.2,-.05,sd=21);thing('bay_walls',0,0,0)
    wall_((5.64,-.15),(7.66,-.15),YD-.2,-.02,sd=23);thing('yard_step_wall',0,0,0)
    for u in(5.75,6.65,7.55):tube([V((u,-.15,-.02)),V((u,-.15,.95))],.020,IR,.1,10)
    for z in(.28,.60,.95):tube([V((5.75,-.15,z)),V((7.55,-.15,z))],.016 if z<.9 else .022,IR,.1,8)
    thing('yard_step_rail',0,0,0)
    # 车位后面高出 86 厘米：墙上一道铁栏杆
    for u in(-5.72,-6.5,-7.28,-8.06,-8.84):tube([V((u,2.72,-.05)),V((u,2.72,.95))],.020,IR,.1,10)
    for z in(.28,.60,.95):tube([V((-5.72,2.72,z)),V((-8.84,2.72,z))],.016 if z<.9 else .022,IR,.1,8)
    thing('bay_rail',0,0,0)
    # 推拉大门：在柱子里面，往右推到矮墙后面
    W=gu1-gu0-.46+.30;gateleaf(W,1.22,WDG)
    for s in(.35,W-.35):lathe((0,0,0),[(0,0)],IR,.1,3) if 0 else box((.14,.030,.11),(s,.01,.0),axis=0,col=IR,bev=.006,kind=.1)
    for s in(.55,W-.0): pass
    thing('car_gate',gu0+.08,V0+.34,PV+.055)
    box((W*2-.1,.05,.016),(W-.05,0,0),axis=0,col=IR,bev=.003,kind=.1);thing('gate_track',gu0+.10,V0+.35,PV+.004)
    for z in(.18,):box((.05,.16,.34),(gu1,V0+.30,z),axis=2,col=IR,bev=.006,kind=.1);[tube([V((gu1,V0+.34+s*.055,z+.17)),V((gu1,V0+.34+s*.055,z+.26))],.020,IR,.1,10) for s in(-1,1)]
    thing('gate_guide',0,0,0)
    # 小门：1.18 米宽，往里开，铰链在左边
    gateleaf(1.14,1.02,WDG);tube([V((1.06,-.02,.70)),V((1.06,-.055,.70)),V((1.06,-.055,.82)),V((1.06,-.02,.82))],.008,IR,.1,8)
    for z in(.22,.84):box((.30,.007,.042),(.15,-.017,z),axis=0,col=IR,bev=.002,kind=.1)
    thing('small_gate',-.65,V0+.06,PV+.04)
    # 东西：这一家煮河鲜
    flowerbox('flower_box',-3.8,.95)
    creel('fish_creel_1',-3.05,-.36,YD);creel('fish_creel_2',-3.52,-.30,YD,R=.17,h=.30);rope_coil('rope_coil',1.25,-.34,YD)
    net_('net',1.15,2.95,.75,1.95)
    bush_('planting',[(-10.15,-2.5,PV-.1,.42,.62),(-10.2,-1.75,PV-.1,.36,.50),(-10.05,-1.05,PV-.1,.42,.66),(-10.2,-.4,PV-.1,.30,.42),(-9.75,-2.2,PV-.1,.26,.34),(-9.72,-.8,PV-.1,.28,.36),(7.15,-1.5,YD,.40,.52),(7.2,-.75,YD,.34,.40),(6.55,-1.62,YD,.26,.28)])
    box((1.6,3.1,.2),(-10.0,-1.6,PV-.13),axis=0,col=lin('8a7350'),bev=.01,kind=.6,va=0)
    for a in((-10.5,-5.7,2.9,16),(5.62,7.66,.06,14),(-5.7,5.7,10.66,16)):box((a[1]-a[0],a[3]-a[2],.3),((a[0]+a[1])/2,(a[2]+a[3])/2,-.16-.15),axis=0,col=lin('8fab5a'),bev=.01,kind=.3,va=0)
    thing('back_ground',0,0,0);box((6.66,1.86,.3),(4.33,RA/2-.02,YD+.03-.15),axis=0,col=lin('8fab5a'),bev=.02,kind=.3,va=0);q=np.random.default_rng(8);gl=[]
    for i in range(2600):
        u,v=q.uniform(1.05,7.6),q.uniform(RA+.05,-.10);h=q.uniform(.05,.12)*(1.7 if min(abs(v-RA),abs(v+.1),abs(u-7.6),abs(u-1.05))<.12 else 1);a=q.uniform(0,6.28);d=V((math.cos(a),math.sin(a),0));b=V((u,v,YD+.03));t_=V((-d.y,d.x,0))*.007;c=np.array(lin('8fab5a'))*q.uniform(.95,1.25);H.add([b-t_,b+t_,b+d*h*.35+V((0,0,h))],[(0,1,2),(2,1,0)],tuple(c),[(0,0,0)]*3,.3)
    thing('front_grass',0,0,0)

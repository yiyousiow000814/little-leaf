# 门口的东西。名字 it_<件名>，ITEMS 记原点（u,v,z 相对一楼地板），CB_ITEMS 记碰撞盒
ITEMS={};CB_ITEMS=[]
def thing(name,u,v,z=None,ang=0.):
    z=YD if z is None else z;ITEMS[name]=(u,v,z);part('it_'+name,HX@M.Translation((u,v,z))@M.Rotation(ang,4,'Z'))
def barrel(name,u,v,R=.27,h=.80,c='96714c',lid=False,water=True):
    """木桶：十六片桶板、三道铁箍，底下一圈直接贴地"""
    q=np.random.default_rng(3);n=16;zs=[0,.10,.28,.46,.64,1.];rs=[.86,.93,1.,1.,.93,.84];k=np.array(lin(c))
    for i in range(n):
        a0,a1=2*pi*(i+.022)/n,2*pi*(i+.978)/n;rings=[]
        for z,r_ in zip(zs,rs):r=R*r_;rings.append([V((r*math.cos(a0),r*math.sin(a0),z*h)),V((r*1.012*math.cos((a0+a1)/2),r*1.012*math.sin((a0+a1)/2),z*h)),V((r*math.cos(a1),r*math.sin(a1),z*h)),V(((r-.026)*math.cos(a1),(r-.026)*math.sin(a1),z*h)),V(((r-.026)*math.cos(a0),(r-.026)*math.sin(a0),z*h))])
        H.loft(rings,[[(0,0,0)]*5]*6,True,True,vary(tuple(k*q.uniform(.90,1.08)),.02),1.1)
    lathe((0,0,0),[(0,.0),(R*.84,.0),(R*.90,.10*h),(R*.965,.37*h),(R*.965,.50*h),(R*.82,.97*h)],tuple(k*.45),1.1,24)
    for z,r_ in((.13,.945),(.37,1.004),(.80,.895)):r=R*r_+.004;lathe((0,0,z*h),[(r-.008,-.019),(r+.004,-.019),(r+.005+(.004 if z<.3 else -.004 if z>.6 else 0),.019),(r-.008,.019)],lin('4a5054'),.1,28)
    if water:lathe((0,0,h*.86),[(0,0),(R*.85,.0)],lin('7fb0bd'),.2,24)
    thing(name,u,v);CB_ITEMS.append((name,(u-R*.9,v-R*.9,YD,u+R*.9,v+R*.9,YD+h)))
def slab(name,u,v,w,d,zt,h=.18):
    """门前一块大石板"""
    box((w,d,h),(0,0,-h/2),axis=0,col=lin(CFG['静']['踏面'] if CFG.get('静') else 'd9cdb0'),bev=.018,kind=.2);thing(name,u,v,zt)
W_C='9a7350'
def at3(fn): # 把还没收走的零件整体变换
    H.v[:]=[tuple(fn(V(q))) for q in H.v]
def bench(name,u,v,z,L=1.6,c=W_C,tilt=0.,ang=0.):
    """木长凳：两块板、四条斜腿、两根横撑"""
    k=np.array(lin(c));h=.45
    for s in(-1,1):box((L,.165,.042),(0,s*.088,h-.021),axis=0,col=k*(1.03 if s>0 else .97),bev=.010,kind=1.1,va=.05)
    for x in(-L/2+.20,L/2-.20):
        box((.07,.32,.06),(x,0,h-.072),axis=1,col=k*.88,bev=.008,kind=1.1)
        for s in(-1,1):box((.055,.050,h-.05),(x,s*.145,(h-.05)/2),rot=M.Rotation(s*.10,3,'X'),axis=2,col=k*.90,bev=.008,kind=1.1)
        box((.035,.27,.045),(x,0,.16),axis=1,col=k*.86,bev=.006,kind=1.1)
    box((L-.42,.030,.045),(0,0,.16),axis=0,col=k*.88,bev=.006,kind=1.1)
    for x in(-L/2+.20,L/2-.20):
        for s in(-1,1):dome((x,s*.088,h),.009,(0,0,1),lin('5a4634'),h=.3)
    if tilt:at3(lambda q:V((q.x,q.y,q.z+q.x*tilt)))
    thing(name,u,v,z,ang);CB_ITEMS.append((name,(u-L/2,v-.18,z-.02,u+L/2,v+.18,z+h)))
def sheaf(name,u,z,L=1.1,v=-.13):
    """一大捆麦子倒挂：麦秆、红绳、带芒的麦穗。原点在挂钩"""
    q=np.random.default_rng(21);st=np.array(lin('d2b062'));ea=np.array(lin('dfae4b'));n=190;zt=-.30*L
    for i in range(n):
        a=q.uniform(0,2*pi);r=math.sqrt(q.random())*1.35;x0,y0=math.cos(a)*r,math.sin(a)*r;top=.0-q.uniform(0,.10)*L;e=-L+q.uniform(.02,.20)*L+.06*r
        P=[(x0*.15,y0*.06,top),(x0*.060,y0*.045,zt),(x0*.15,y0*.075,(zt+e)*.55-.02),(x0*.24,y0*.10,e)];c=st*q.uniform(.86,1.10);tube([V(p) for p in P],[.0042,.0042,.0040,.0032],tuple(c),1.1,5)
        d=(V(P[3])-V(P[2])).normalized();b=V(P[3]);s_=d.orthogonal().normalized();t_=d.cross(s_);c=ea*q.uniform(.86,1.10)
        for k in range(4): # 一节一节的麦粒
            o=b+d*(.020*k);
            for m in range(3):
                g=2*pi*m/3+k*.9;w=(s_*math.cos(g)+t_*math.sin(g))*.0085;tube([o+w*.4,o+w+d*.014,o+w*.5+d*.030],[.0035,.0078,.0015],tuple(c*(1.-.03*k)),1.1,5)
        for m in range(2):g=q.uniform(0,6.28);w=(s_*math.cos(g)+t_*math.sin(g))*.03;tube([b+d*.07,b+d*.15+w],[.0013,.0005],tuple(ea*1.06),1.1,3)
    rd=lin('b0483c')
    for k in range(4):
        R=[(.084*math.cos(t),.064*math.sin(t),zt-.018+.012*k) for t in np.linspace(0,2*pi,25)];tube([V(p) for p in R],.0075,tuple(np.array(rd)*(.94+.04*(k%2))),.6,7)
    for s in(-1,1): # 蝴蝶结
        R=[(s*(.010+.055*math.sin(t)),-.074-.012*math.sin(t),zt+.028*math.sin(2*t)) for t in np.linspace(0,pi,11)];tube([V(p) for p in R],.008,rd,.6,7);tube([V((s*.006,-.070,zt-.01)),V((s*.03,-.085,zt-.07)),V((s*.042,-.082,zt-.14))],[.008,.0075,.006],rd,.6,7)
    dome((0,-.070,zt),.014,(0,-1,0),rd,h=.8);tube([(0,-v,.02),(0,-v-.03,.02),(0,0,.035),(0,.01,.06)],.008,IR,.1,8);tube([(0,0,.03),(0,0,zt+.02)],.005,rd,.6,6)
    thing(name,u,v,z)
def wheel(x,y,z,R,c,ir=IR,n=10):
    """木车轮：六段轮圈、辐条、车毂、铁箍。轮面朝 y"""
    k=np.array(lin(c))
    for i in range(6):
        a0,a1=2*pi*(i+.01)/6,2*pi*(i+.99)/6;rg=[]
        for t in np.linspace(a0,a1,7):rg.append([V((x+r*math.cos(t),y+d,z+r*math.sin(t))) for r,d in((R-.010,-.026),(R-.010,.026),(R-.075,.021),(R-.075,-.021))])
        H.loft(rg,[[(0,0,0)]*4]*7,True,True,vary(tuple(k*(.94+.03*(i%3))),.02),1.1)
    for t0,t1 in((0,1),):
        rg=[[V((x+r*math.cos(t),y+d,z+r*math.sin(t))) for r,d in((R,-.024),(R,.024),(R-.011,.024),(R-.011,-.024))] for t in np.linspace(0,2*pi,37)];H.loft(rg,[[(0,0,0)]*4]*37,True,False,vary(tuple(ir),.02),.1)
    for i in range(n):a=2*pi*(i+.5)/n;tube([V((x+.05*math.cos(a),y,z+.05*math.sin(a))),V((x+(R-.07)*math.cos(a),y,z+(R-.07)*math.sin(a)))],[.019,.014],tuple(k*.96),1.1,8)
    b=len(H.v);lathe((0,0,0),[(0,-.080),(.040,-.078),(.046,-.050),(.060,-.035),(.060,.035),(.046,.050),(.040,.078),(0,.080)],tuple(k*.9),1.1,20)
    for i in range(b,len(H.v)):p=H.v[i];H.v[i]=(x+p[0],y+p[2],z-p[1])
    b=len(H.v);lathe((0,0,0),[(.0,-.094),(.024,-.092),(.026,-.078)],ir,.1,14)
    for i in range(b,len(H.v)):p=H.v[i];H.v[i]=(x+p[0],y+p[2],z-p[1])
def cart(name,u,v,z,c='5f8f78',L=2.2,tilt=0.):
    """旧板车：四只木轮，绿漆掉了几处的栏板，前面一根拉杆靠着"""
    w='a07a52';k=np.array(lin(w));g=np.array(lin(c));R=.36;W=.80;zb=.58;q=np.random.default_rng(4)
    for x in(-L/2+.42,L/2-.42):
        for s in(-1,1):wheel(x,s*(W/2+.09),R,R,'a98358')
        box((.075,W+.10,.085),(x,0,R),axis=1,col=k*.84,bev=.008,kind=1.1)
        for s in(-1,1):box((.16,.07,zb-R-.06),(x,s*.24,(zb+R)/2),axis=2,col=k*.86,bev=.008,kind=1.1)
    for s in(-1,1):box((L-.06,.075,.080),(0,s*.26,zb-.02),axis=0,col=k*.88,bev=.008,kind=1.1)
    for i in range(6):box((L,W/6-.005,.030),(0,-W/2+(i+.5)*W/6,zb+.035),axis=0,col=k*q.uniform(.92,1.06),bev=.005,kind=1.1)
    for s in(-1,1):
        for i in range(2):box((L+.02,.026,.100),(0,s*(W/2+.0),zb+.105+.108*i),axis=0,col=g*q.uniform(.94,1.05),bev=.008,kind=1.1,va=.04)
        for x in(-L/2+.10,0,L/2-.10):box((.055,.034,.30),(x,s*(W/2+.030),zb+.13),axis=2,col=g*.90,bev=.006,kind=1.1);[dome((x,s*(W/2+.047),zb+.105+.108*i),.009,(0,s,0),IR) for i in range(2)]
        for i in range(2):box((.026,W-.03,.100),(s*(L/2-.0),0,zb+.105+.108*i),axis=1,col=g*q.uniform(.94,1.05),bev=.008,kind=1.1,va=.04)
    # 拉杆竖起来靠着车头，不占路
    tube([V((-L/2-.03,0,R+.02)),V((-L/2-.09,0,.72)),V((-L/2-.13,0,1.22))],[.026,.024,.022],tuple(k*.95),1.1,10);tube([V((-L/2-.13,-.20,1.20)),V((-L/2-.13,.20,1.20))],.018,tuple(k*.9),1.1,10)
    if tilt:at3(lambda p:V((p.x,p.y,p.z+p.x*tilt)))
    thing(name,u,v,z);CB_ITEMS.append((name,(u-L/2,v-W/2-.14,z-.02,u+L/2,v+W/2+.14,z+zb+.27)))
def pumpkin(x,y,z,R,c,sd):
    q=np.random.default_rng(sd);n=10;k=np.array(lin(c));m=n*9;A=np.linspace(0,2*pi,m,endpoint=False);rg=[]
    fl=q.uniform(.70,.84);rt=q.uniform(0,6)
    for t in np.linspace(-pi/2+.10,pi/2-.02,19):
        r=R*max(.02,math.cos(t))**.8;zz=R*fl*math.sin(t)-(.16*R*math.exp(-((1.45-t)/.30)**2));rg.append([V((x+r*(1-.075*abs(math.cos(a*n/2))**2)*math.cos(a+rt),y+r*(1-.075*abs(math.cos(a*n/2))**2)*math.sin(a+rt),z+R*fl+zz)) for a in A])
    H.loft(rg,[[(0,0,0)]*m]*19,True,True,vary(tuple(k),.03),.6)
    zt=z+R*fl*1.84;tube([V((x,y,zt-.02)),V((x+.008,y,zt+R*.16)),V((x+R*.16,y+.01,zt+R*.32))],[R*.13,R*.085,R*.10],lin('8d8a52'),1.1,8)
def pumpkins(name,u,v,z,P,tilt=0.):
    for i,(x,y,dz,R,c) in enumerate(P):pumpkin(x,y,dz,R,c,40+i)
    if tilt:at3(lambda p:V((p.x,p.y,p.z+p.x*tilt)))
    thing(name,u,v,z)
def eggbasket(name,u,v,z,w=.46,d=.34,h=.13,tilt=0.,n=22,fill=None):
    """浅柳条篮，铺稻草，放鸡蛋"""
    q=np.random.default_rng(8);k=np.array(lin('b58d55'));nn=40;E=lambda t,s_=1.:(w/2*s_*math.copysign(abs(math.cos(t))**.75,math.cos(t)),d/2*s_*math.copysign(abs(math.sin(t))**.75,math.sin(t)))
    for r in range(8):
        zz=.012+r*(h-.012)/8;s_=.86+.14*r/7;R=[]
        for i in range(nn+1):t=2*pi*i/nn;x,y=E(t,s_*(1+(.018 if (i+r)%2 else -.018)));R.append(V((x,y,zz)))
        tube(R,.0092,tuple(k*q.uniform(.9,1.08)),1.1,6)
    for s_ in(1.02,1.035):tube([V((*E(2*pi*i/nn,s_),h+.004*(i%2))) for i in range(nn+1)],.011,tuple(k*1.05),1.1,7)
    for i in range(0,nn,2):t=2*pi*(i+.5)/nn;tube([V((*E(t,.86),.0)),V((*E(t,1.01),h))],.006,tuple(k*.85),1.1,5)
    box((w*.84,d*.84,.05),(0,0,.035),axis=0,col=lin('c9a552'),bev=.012,kind=1.1)
    for s in(-1,1):tube([V((s*w*.50,-.07,h)),V((s*w*.56,-.05,h+.055)),V((s*w*.56,.05,h+.055)),V((s*w*.50,.07,h))],.010,tuple(k),1.1,7)
    if fill:
        for i,(x,y,zz,k_,R) in enumerate(fill):a=q.uniform(0,6.28);bulb(V((x*w,y*d,h+zz)),V((math.cos(a),math.sin(a),q.uniform(-.1,.5))),R,k_,q)
        if tilt:at3(lambda p:V((p.x,p.y,p.z+p.x*tilt)))
        thing(name,u,v,z);return
    for i in range(110):t=q.uniform(0,6.28);r=math.sqrt(q.random())*.92;x,y=E(t,r*.95);a=q.uniform(0,6.28);l=q.uniform(.03,.07);tube([V((x-l*math.cos(a),y-l*math.sin(a),.064)),V((x,y,.082+q.uniform(0,.014))),V((x+l*math.cos(a),y+l*math.sin(a),.066))],.0022,tuple(np.array(lin('dcbc68'))*q.uniform(.85,1.1)),1.1,4)
    pts=[];tries=0
    while len(pts)<n and tries<4000:
        tries+=1;t=q.uniform(0,6.28);x,y=E(t,math.sqrt(q.random())*.80)
        if all((x-a)**2+(y-b)**2>.050**2 for a,b in pts):pts.append((x,y))
    for i,(x,y) in enumerate(pts):
        c=np.array(lin(('efe3cf','e3c7a3','f3ead9','d9b48c')[i%4]));a=q.uniform(0,6.28);e=q.uniform(-.25,.5);u_=V((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)));s_=u_.orthogonal().normalized();t_=u_.cross(s_);o=V((x,y,.098));rg=[]
        for j in range(9):g=pi*(j+.12)/8.24;r=.0215*math.sin(g)*(1+.13*math.cos(g));rg.append([o+u_*(-.029*math.cos(g))+(s_*math.cos(b)+t_*math.sin(b))*r for b in np.linspace(0,2*pi,13)[:-1]])
        H.loft(rg,[[(0,0,0)]*12]*9,True,True,vary(tuple(c),.01),.6)
    if tilt:at3(lambda p:V((p.x,p.y,p.z+p.x*tilt)))
    thing(name,u,v,z)
def _sc(q,cs=None):
    g=q.random();return _tone(SW_['light' if g<.14 else 'warm' if g<.26 else 'cool' if g<.33 else 'dress' if g<.5 else 'field'],.02,.006)
def masonry(x0,x1,y0,y1,z0,top,q,faces='SWE'):
    """实心石座：一层一层的石头。top(x) 是这一点可以砌多高"""
    if CFG.get('静'): # 立面：整块的石头，一层高，颜色几乎一样，比踏面暗
        base=np.array(lin(CFG['静']['立面']));zt=max(top(x0),top(x1));hs=.30;n=max(1,math.ceil((zt-z0)/hs))
        for r in range(n):
            b=zt-r*hs;a=max(b-hs,z0);X=np.linspace(x0,x1,481);T=np.array([top(v) for v in X]);seg=[]
            for v,t_ in zip(X,T): # 每一级台阶各自到顶
                h_=min(b,t_)
                if h_<=a+.01:continue
                if seg and abs(seg[-1][2]-h_)<1e-6 and v-seg[-1][1]<.02:seg[-1][1]=v
                else:seg.append([v,v,h_])
            for i,(xa,xb,h_) in enumerate(seg):
                m=max(1,round((xb-xa)/.62));w_=(xb-xa)/m
                for j in range(m):k=1+q.normal(0,.010);box((w_-lnv(.003,.006,.010),y1-y0,h_-a-lnv(.003,.006,.010)),(xa+(j+.5)*w_,(y0+y1)/2,(a+h_)/2),axis=0,col=base*k*(.93 if q.random()<.12 else 1),bev=.012,kind=.2,va=0);h_-a>.03 and handcut(q,.006)
        return
    hs=.175;n=round((top((x0+x1)/2 if top(x0)==top(x1) else max((x0,x1),key=top))-z0)/hs)
    zt=max(top(x0),top(x1));n=max(1,math.ceil((zt-z0)/hs))
    for r in range(n):
        a=zt-(r+1)*hs;b=a+hs-.010;L=[x for x in np.linspace(x0,x1,241) if top(x)>=b-.02]
        if not L:continue
        xa,xb=min(L),max(L);x=xa;first=True
        while x<xb-.02:
            l=q.uniform(.24,.46);l=xb-x if xb-x-l<.16 else l
            box((l-.010,.20,hs-.010),(x+l/2,y0+.10+q.normal(0,.004),(a+b)/2),axis=0,col=_sc(q),bev=.022,kind=.2,va=.02);x+=l
        for sx,xx in((-1,xa),(1,xb)):
            if ('W' if sx<0 else 'E') not in faces:continue
            y=y0+(.20 if r%2 else .20)
            while y<y1-.02:l=q.uniform(.24,.42);l=y1-y if y1-y-l<.14 else l;box((.20,l-.010,hs-.010),(xx-sx*.10+q.normal(0,.004),y+l/2,(a+b)/2),axis=1,col=_sc(q),bev=.022,kind=.2,va=.02);y+=l
        box((xb-xa-.06,y1-y0-.06,hs),((xa+xb)/2,(y0+y1)/2+.02,(a+b)/2),axis=0,col=lin(SW_['field']),bev=.002,kind=.21)
def railkeep(): # 一边画栏杆，一边记下每根管子，给影子用
    L=[];tb=globals()['tube']
    def keep(pts,r,*a,**k):L.append((pts,r));tb(pts,r,*a,**k)
    RAILS.append(lambda full:[tb(P_,r_,(.5,.5,.5),.2,6) for P_,r_ in L if full or r_>.0105]);return keep
def sidestair(name,ua,ub,dep,zl_,gz,tr=.30):
    """沿着墙往左下的石阶：ua..ub 是门前平台，gz(u) 是街面高度（相对一楼地板）。外侧一道铁栏杆"""
    q=np.random.default_rng(12);n=2
    while True: # 每级不超过 168 毫米
        ue=ua-tr*(n-1);ri=(zl_-gz(ue))/n
        if ri<=.168:break
        n+=1
    top=lambda x:(zl_-.06) if x>=ua-1e-6 else zl_-.06-ri*(1+int((ua-x-1e-6)/tr))
    zb=min(gz(ue),gz(ub))-.25;masonry(ue+.02,ub-.02,-dep+.02,-.0,zb,top,q)
    def tread(x0,x1,z):
        if CFG.get('静'): # 踏面：一级一整块，平台两大块，最亮
            c_=np.array(lin(CFG['静']['踏面']));m=1 if x1-x0<.5 else 2;w_=(x1-x0+.06)/m
            for j in range(m):box((w_-lnv(.003,.005,.008),dep+.03,.065),(x0-.03+(j+.5)*w_,-(dep+.03)/2,z-.0325),axis=0,col=c_*(1+q.normal(0,.006)),bev=.012,kind=.2,va=0)
            if m==1:box((.085,dep+.02,.004),(x1-.03-.0425,-(dep+.02)/2,z+.0005),axis=1,col=c_*.80,bev=0,kind=.2,va=0) # 上一级脚下的柔暗，踏步才看得出来
            return
        m=2 if x1-x0<.5 else 4;ys=[-dep-.03]+sorted(-dep*(k+1)/m+q.uniform(-.05,.05) for k in range(m-1))[::1]+[0];ys=sorted(ys)
        if x1-x0<.5:
            for a,b in zip(ys[:-1],ys[1:]):box((x1-x0+.03,b-a-.006,.065),((x0+x1)/2-.015,(a+b)/2,z-.0325),axis=0,col=STO[3]*1.05*q.uniform(.96,1.03),bev=.014,kind=.2,va=.02)
        else:
            xm=(x0+x1)/2+.08
            for a,b in((-dep-.03,-dep*.48),(-dep*.48,0)):
                for c,d in((x0-.03,xm),(xm,x1+.03)):box((d-c-.006,b-a-.006,.065),((c+d)/2,(a+b)/2,z-.0325),axis=0,col=STO[3]*1.05*q.uniform(.95,1.04),bev=.014,kind=.2,va=.02)
                xm-=.18
    tread(ua,ub,zl_)
    for k in range(1,n):tread(ua-tr*k,ua-tr*(k-1),zl_-ri*k)
    print('石阶',n,'级 每级',round(ri,4),'脚',round(ue,2),gz(ue));S_=dict(级数=n,每级高=round(ri,4),每级深=tr,平台=[ua,ub],伸出=dep,脚在=round(ue,3),脚高=round(gz(ue),3));CFG.setdefault('台阶',{})[name]=S_
    for k in range(n-1):x1=ua-tr*k;CB_ITEMS.append((name,(ue,-dep,zb,x1,0,zl_-ri*(k+1)))) if 0 else None
    CFG.setdefault('斜面',[]).append([(ua,zl_),(ue-.0-tr*.95,gz(ue)),dep,zb]);CB_ITEMS.append((name,(ua,-dep-.02,zb,ub,0,zl_)))
    thing(name,0,0,0);tube=railkeep();yr=-dep+.07;ht=.92;xs=[ub-.07]+([(ua+ub)/2] if ub-ua>2.2 else [])+[ua+.02,ua-tr*(n-1)*.5,ue+.10];zz=lambda x:zl_ if x>=ua else zl_-ri*min(n-1,1+int((ua-x-1e-6)/tr));zr=lambda x:zl_+ht if x>=ua else zl_+ht-ri/tr*(ua-x)
    for x in xs:tube([V((x,yr,zz(x)-.02)),V((x,yr,zr(x)))],.0145,IR,.1,10);lathe((x,yr,zz(x)),[(.0,.016),(.030,.014),(.034,.0)],IR,.1,14)
    xe=ue-.06
    for o,r_ in((0,.019),(-.44,.010)): # 平台右边一根、正面连着斜下去一根，在角柱上碰头，接头是一颗圆的
        xc=ub-.07;zc=zl_+ht+o;tube([V((xc,-.045,zc)),V((xc,yr,zc))],r_,IR,.1,12)
        tube([V((xc,yr,zc)),V((ua+.06,yr,zc)),V((ua+.02,yr,zc-.002)),V((ua-.05,yr,zr(ua-.05)+o)),V((ue+.10 if o else xe,yr,zr(ue+.10 if o else xe)+o))]+([V((xe-.07,yr,zr(xe)-.035)),V((xe-.085,yr,zr(xe)-.09)),V((xe-.05,yr,zr(xe)-.125)),V((xe-.015,yr,zr(xe)-.10))] if o==0 else []),r_,IR,.1,12)
        R_=r_*1.28;lathe((xc,yr,zc),[(.001,-R_)]+[(R_*math.cos(t),R_*math.sin(t)) for t in np.linspace(-1.2,1.2,9)]+[(.001,R_)],IR,.1,16)
    tube([V((ub-.07,-.045,zl_-.02)),V((ub-.07,-.045,zl_+ht))],.0135,IR,.1,10)
    thing('stair_rail',0,0,0);CB_ITEMS.append(('stair_rail',(ua,yr-.03,zl_,ub,yr+.03,zl_+ht)));CB_ITEMS.append(('stair_rail',(ub-.10,yr,zl_,ub-.04,0,zl_+ht)));CFG.setdefault('斜栏',[]).append([(ua,zl_),(ue,zl_-ri*(n-1)),yr,ht]);return S_
def shutter(c,z,w,h,col,leafw,fold=1,f='S'):
    """一对木百叶窗板，开着贴墙。fold=2 是折起来的双折窗板"""
    k=np.array(lin(col));shut=bool(os.environ.get('SHUT'))
    for s in(-1,1):
        for j in range(fold):
            b0=len(H.v);f0=len(H.f);u0=len(H.u)
            # 先画一扇放在原点：0 到 leafw 往外，y 是厚度
            hh=h+.012
            for t in(-1,1):box((.070,.040,hh),(leafw/2+t*(leafw/2-.035),0,0),axis=2,col=k,bev=.006,kind=1.1,va=.03)
            for zz in(-h/2+.045,0,h/2-.045):box((leafw-.13,.036,.090),(leafw/2,0,zz),axis=0,col=k*.97,bev=.005,kind=1.1,va=.03)
            for a,b in((-h/2+.09,-.045),(.045,h/2-.09)):
                m=max(1,int((b-a)/.048))
                for i in range(m):box((leafw-.135,.056,.008),(leafw/2,0,a+(i+.5)*(b-a)/m),rot=M.Rotation(.75,3,'X'),axis=0,col=k*.94,bev=.002,kind=1.1,va=.03)
            for zz in(-h/2+.045,h/2-.045):
                box((leafw*.62,.006,.030),(leafw*.31,-.023,zz),axis=0,col=IR,bev=.002,kind=.1)
                if j:tube([V((0,-.022,zz-.045)),V((0,-.022,zz+.045))],.010,IR,.1,8)
            # 位置：开着时第二折叠回来，微微张开
            if shut:ox=c+s*(w/2+.006-j*(leafw+.003));dx=-s;ang=0;oy=-.030
            elif j==0:ox=c+s*(w/2+.012);dx=s;ang=0;oy=-.040
            else:ox=c+s*(w/2+.012+leafw);dx=-s;ang=.20;oy=-.088
            for i in range(b0,len(H.v)):
                x,y,zq=H.v[i];x,y=x*math.cos(ang)+y*math.sin(ang),-x*math.sin(ang)+y*math.cos(ang);H.v[i]=(ox+dx*x,oy+y,z+h/2+zq)
            if dx<0:
                for i in range(f0,len(H.f)):H.f[i]=tuple(H.f[i])[::-1]
                assert len(H.u)-u0==len(H.f)-f0
                for i in range(u0,len(H.u)):H.u[i]=list(H.u[i])[::-1]
        x0=c+s*(w/2+.012)
        for zz in(z+.045,z+h-.045):tube([V((x0,-.06,zz-.045)),V((x0,-.06,zz+.045))],.011,IR,.1,8)
        tube([V((c+s*(w/2+leafw-.06),-.01,z-.03)),V((c+s*(w/2+leafw-.06),-.07-.05*(fold-1),z-.03)),V((c+s*(w/2+leafw-.06),-.07-.05*(fold-1),z+.03))],.006,IR,.1,6)
    part('shut',HX)
def roundwin(c,z,R,col):
    """山墙圆窗：一圈石头、木框、十字格、暗玻璃"""
    n=16;q=np.random.default_rng(3);k=np.array(lin(col))
    for i in range(n):
        a0,a1=2*pi*(i+.03)/n,2*pi*(i+.97)/n;rg=[]
        for t in np.linspace(a0,a1,4):rg.append([V((c+r*math.cos(t),y,z+r*math.sin(t))) for r,y in((R+.012,-.045),(R+.155,-.045),(R+.165,-.030),(R+.165,.03),(R,.03),(R,-.034))])
        H.loft(rg,[[(0,0,0)]*6]*4,True,True,vary(tuple(STO[3]*1.04*q.uniform(.95,1.04)),.02),.2)
    rg=[[V((c+r*math.cos(t),y,z+r*math.sin(t))) for r,y in((R+.004,-.020),(R-.055,-.020),(R-.060,-.012),(R-.060,.02),(R+.004,.02))] for t in np.linspace(0,2*pi,49)];H.loft(rg,[[(0,0,0)]*5]*49,True,False,vary(tuple(k),.02),.6)
    box((.032,.030,2*R-.10),(c,-.006,z),axis=2,col=k,bev=.006,kind=.6);box((2*R-.10,.030,.032),(c,-.006,z),axis=0,col=k,bev=.006,kind=.6);part('rwin',HX)
    A=np.linspace(0,2*pi,33)[:-1];P=[(c,-.003,z)]+[(c+(R-.05)*math.cos(a),-.003,z+(R-.05)*math.sin(a)) for a in A];F=[(0,1+i,1+(i+1)%32) for i in range(32)];C=np.array([np.array(lin('8fa6b4'))*(.72+.5*(1 if (p[0]-c)+(p[2]-z)*1.2>.12 and (p[0]-c)+(p[2]-z)*1.2<.30 else 0)) for p in P]);tris('rwin_g',P,F,C,'paint',parent=HX)
def gablepane(c,z,w,h,col='f1ecde',y=0.):
    """山墙上的方窗：木框、一竖一横、暗玻璃。c 中线，z 窗底"""
    k=np.array(lin(col))
    for s in(-1,1):box((.060,.045,h),(c+s*(w/2-.030),y-.012,z+h/2),axis=2,col=k,bev=.006,kind=.6)
    for q in(.030,h-.030):box((w-.11,.045,.060),(c,y-.012,z+q),axis=0,col=k,bev=.006,kind=.6)
    box((.045,.040,h-.11),(c,y-.010,z+h/2),axis=2,col=k,bev=.005,kind=.6)
    for s in(-1,1):box((w/2-.075,.034,.032),(c+s*(w/4-.004),y-.008,z+h*.62),axis=0,col=k,bev=.005,kind=.6)
    part('gwin',HX);n=14;P=[(c+(i/(n-1)-.5)*(w-.08),y-.003,z+.04+j/(n-1)*(h-.08)) for j in range(n) for i in range(n)];F=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1)]
    def g_(p):t=(p[0]-c)+(p[2]-z-h/2)*.8;return np.array(lin('8fa6b4'))*(.62+.22*(p[2]-z)/h+(.30 if .02<t<.17 else 0))
    tris('gwin_g',P,F,np.array([g_(p) for p in P]),'paint',parent=HX)
def gablewin(c,z,w,h,col='f1ecde'):
    """灰泥墙的山墙方窗：石头边框、窗台、木窗"""
    st=lin('d6ccb4')
    for s in(-1,1):box((.13,.10,h+.02),(c+s*(w/2+.060),-.005,z+h/2),axis=2,col=st,bev=.012,kind=.2)
    box((w+.34,.13,.17),(c,-.010,z+h+.085),axis=0,col=st,bev=.014,kind=.2);box((w+.34,.20,.10),(c,-.010,z-.05),axis=0,col=lin(SW_['sill']),bev=.014,kind=.2);part('gwin_s',HX);gablepane(c,z,w,h,col)
def signboard(name,u,z,out=.62,c='d9c39a',icon='wheat',rim='5f8f78'):
    """铁臂挂一块圆角木牌，刻一束麦子和一颗鸡蛋。原点在墙上铁座"""
    for y0,z0 in((0,0),):
        box((.05,.012,.20),(0,-.006,-.04),axis=2,col=IR,bev=.003,kind=.1);tube([V((0,-.01,.02)),V((0,-out,.02)),V((0,-out-.03,.045)),V((0,-out-.01,.075)),V((0,-out+.02,.06))],.010,IR,.1,8);tube([V((0,-.012,-.12)),V((0,-.10,-.10)),V((0,-.22,-.02)),V((0,-.26,.015))],.008,IR,.1,8)
    k=np.array(lin(c));w=.44;h=.40;yc=-out*.58;n=40;rr_=[]
    for i in range(n):t=2*pi*i/n;cx,cz=math.cos(t),math.sin(t);rr_.append((w/2*math.copysign(abs(cx)**.55,cx),h/2*math.copysign(abs(cz)**.55,cz)))
    H.loft([[V((x,yc+a*s_,-.27+b*s_)) for a,b in rr_] for x,s_ in((-.020,.965),(-.016,1.),(.016,1.),(.020,.965))],[[(0,0,0)]*n]*4,True,True,vary(tuple(k),.03),1.1)
    for s in(-1,1):tube([V((0,yc+s*.14,.02)),V((0,yc+s*.14,-.085))],.005,IR,.1,6)
    for sx in(-1,1):
        g=lin('a9762f');R=[V((sx*.021,yc+a*.90,-.27+b*.90)) for a,b in rr_];tube(R+R[:1],.005,lin(rim),.6,6)
        if icon=='bowl': # 一碗冒热气的面疙瘩
            o=V((sx*.020,yc,-.30));A=np.linspace(0,pi,15) if sx<0 else np.linspace(pi,0,15);rg=[]
            for t,y in((1.,0),(.94,.010),(.5,.014),(.05,.015)):rg.append([o+V((sx*y,.125*t*math.cos(b),-.030*(1-t)-.105*t*math.sin(b)**.8)) for b in A])
            H.loft(rg,[[(0,0,0)]*15]*4,True,True,vary(lin('5d7f9c'),.01),.6);tube([o+V((sx*.006,-.135,.004)),o+V((sx*.006,.135,.004))],.008,lin('f1ece2'),.6,8);tube([o+V((sx*.006,-.045,-.108)),o+V((sx*.006,.045,-.108))],.007,lin('5d7f9c'),.6,8)
            for i,y in enumerate((-.075,-.028,.022,.072)):dome(tuple(o+V((sx*.002,y,.018+.006*(i%2)))),.026,(sx,0,0),lin('f5ead2'),h=.5)
            for y in(-.055,0,.055):tube([o+V((sx*.005,y+.012*math.sin(5.5*t),.055+.085*t)) for t in np.linspace(0,1,9)],[.002,.004,.005,.005,.005,.005,.004,.003,.001],lin('b98d5a'),.6,6)
            continue
        for j,(dy,a,l) in enumerate(((-.055,.28,.19),(-.055,0,.23),(-.055,-.28,.19))): # 麦子
            b=V((sx*.023,yc+dy*sx,-.39));d=V((0,math.sin(a),math.cos(a)));tube([b,b+d*l*.6,b+d*l],.004,g,1.1,6)
            for i in range(5):
                for s in(-1,1):
                    o=b+d*(l*(.45+.13*i))+V((0,d.z,-d.y))*s*.012;v_=(d+V((0,d.z,-d.y))*s*.5).normalized();tube([o-v_*.012,o,o+v_*.013],[.002,.0075,.0015],lin('d09b3e'),1.1,6)
        o=V((sx*.020,yc+.085*sx,-.315));rg=[]
        for t,y in((1.,0),(.85,.008),(.5,.014),(.05,.016)):rg.append([o+V((sx*y,.042*t*math.cos(a),.056*t*math.sin(a)*(1.08 if math.sin(a)>0 else .92))) for a in(np.linspace(0,2*pi,19)[:-1] if sx<0 else np.linspace(2*pi,0,19)[:-1])])
        H.loft(rg,[[(0,0,0)]*18]*4,True,True,vary(lin('f0e4cf'),.01),.6)
    at3(lambda p:p*1.3);thing(name,u,0,z)
def lowend(name,u0,u1,zb,zt,v=-.03,t=.34):
    """屋角接到院墙的一小段石墙，挡住院子的土。顶上竖插一排石头"""
    q=np.random.default_rng(int(abs(u0)*100));masonry(u0,u1,v-t,v,zb,lambda x:zt-.16,q,faces='SWE');masonry_back=None
    x=u0
    while x<u1-.03:
        l=q.uniform(.07,.13);l=u1-x if u1-x-l<.05 else l;h=q.uniform(.15,.21);box((l-.008,t+.04,h),(x+l/2,v-t/2,zt-.16+h/2),axis=2,col=_sc(q)*.97,bev=.016,kind=.2,va=.02);x+=l
    for r in range(int((zt-YD)/.175)+1):
        x=u0;z=zt-.16-.175*r
        while x<u1-.02:l=q.uniform(.22,.42);l=u1-x if u1-x-l<.14 else l;box((l-.010,.10,.165),(x+l/2,v-.04,z-.0875),axis=0,col=_sc(q),bev=.02,kind=.2,va=.02);x+=l
    thing(name,0,0,0);CB_ITEMS.append((name,(u0,v-t,zb,u1,v,zt+.03)))

BULB={'garlic':([(-.80,.14),(-.72,.55),(-.45,.90),(0,1.),(.38,.84),(.70,.48),(1.0,.22),(1.32,.15)],('efe6d8','e9dccb','f1e9e0','e6d3cf'),.085),'onion':([(-.86,.10),(-.76,.46),(-.42,.89),(0,1.),(.40,.89),(.72,.52),(.95,.20),(1.28,.10)],('cf8a48','c67c3e','d79a58','b9703c'),.0),'red':([(-.86,.10),(-.76,.46),(-.42,.89),(0,1.),(.40,.89),(.72,.52),(.95,.20),(1.28,.10)],('97506a','a45c74'),.0)}
def bulb(o,ax,R,kind,q,m=14):
    """一颗蒜头或洋葱。ax 是梗的方向"""
    P,cs,lob=BULB[kind];ax=ax.normalized();s_=ax.orthogonal().normalized();t_=ax.cross(s_);rt=q.uniform(0,6);f=q.uniform(.90,1.10)
    rg=[[o+ax*(h*R*.95)+(s_*math.cos(a)+t_*math.sin(a))*(r*R*f*(1-lob*abs(math.sin(a*2.5+rt)))) for a in np.linspace(0,2*pi,m+1)[:-1]] for h,r in P]
    k=np.array(lin(cs[q.integers(len(cs))]))*q.uniform(.95,1.05);H.loft(rg,[[(0,0,0)]*m]*len(P),True,True,vary(tuple(k),.03),.6)
    if kind=='garlic':tube([o-ax*(.74*R),o-ax*(.90*R)],[R*.24,R*.17],lin('b9a684'),1.1,7)
def braid(name,u,z,L=.80,kind='garlic',n=24,v=-.075,sd=1,ribbon=None,mix=None):
    """蒜头辫、洋葱辫：三股干叶子编起来，头朝外一颗压一颗，往下越来越满。原点在钉子"""
    q=np.random.default_rng(sd);k=np.array(lin('cdb985' if kind=='garlic' else 'bf9f63'));N=46;zt=-.075
    for j in range(3):
        tube([V((.019*math.sin(2*pi*(s*7+j/3)),.011*math.sin(4*pi*(s*7+j/3)),zt-(L-.10)*s)) for s in np.linspace(0,1,N)],[.0135]*N,tuple(k*(.94+.06*j)),1.1,7)
    for s in(-1,1):tube([V((s*.012,0,zt)),V((s*.020,0,zt*.5)),V((0,0,.004))],[.008,.007,.006],tuple(k*.92),1.1,6)
    for i in range(7):a=q.uniform(-1.2,1.2);tube([V((0,0,zt)),V((.03*math.sin(a),-.012,zt+.05)),V((.07*math.sin(a),-.02,zt+.10*math.cos(a)))],[.005,.004,.0015],tuple(k*q.uniform(.9,1.1)),1.1,5)
    lathe((0,0,zt-.005),[(.026,-.012),(.030,0),(.026,.012)],lin(ribbon or 'a8895a'),.6,12)
    R0=.030 if kind=='garlic' else .036
    for i in range(n):
        s=(i+.5)/n;zz=zt-.05-(L-.14)*s;sd_=(i%3)-1;w=.030+.022*s;R=R0*(.84+.28*s)*q.uniform(.93,1.07);o=V((sd_*w*1.30+q.normal(0,.004),-.030-.026*(sd_==0)-q.uniform(0,.008),zz-.02));bulb(o,V((-sd_*.75,.50,.95)),R,(mix if (mix and i%5==2) else kind),q)
    for sx in(-1,0,1):bulb(V((sx*.036,-.022,zt-(L-.075))),V((-sx*.5,.1,1)),R0*1.05,kind,q)
    if ribbon: # 孩子的红头绳
        rd=lin(ribbon)
        for s in(-1,1):tube([V((s*(.008+.040*math.sin(t)),-.036-.01*math.sin(t),zt+.020*math.sin(2*t))) for t in np.linspace(0,pi,9)],.006,rd,.6,6);tube([V((s*.005,-.036,zt-.006)),V((s*.022,-.048,zt-.05)),V((s*.030,-.05,zt-.09))],[.006,.0055,.0045],rd,.6,6)
    thing(name,u,v,z)
def nails(name,us,z,new=None):
    """屋檐下一排手打的钉子，一年一根。旧的发暗，最边上那根是新的"""
    u0=us[0]
    for i,x in enumerate(us):
        c=np.array(lin('aab4b8')) if i==new else np.array(lin('4a4642'))*(.9+.25*(i/len(us)));d=.10
        tube([V((x-u0,.01,0)),V((x-u0,-d,.008)),V((x-u0,-d-.012,.030))],[.0065,.0060,.0050],tuple(c),.1,7);lathe((x-u0,-.004,0),[(0,-.001),(.013,-.001),(.013,.001),(0,.001)],tuple(c),.1,10)
    thing(name,u0,-.02,z)
def dryrack(name,u,v,W=1.60,D=.78,c='a07a52'):
    """晒架：四条腿、两层竹片盘。上层蒜头，下层洋葱"""
    k=np.array(lin(c));q=np.random.default_rng(17);hs=(.34,.80)
    for x in(-W/2+.05,W/2-.05):
        for y in(-D/2+.04,D/2-.04):box((.060,.055,.90),(x,y,.45),axis=2,col=k*q.uniform(.9,1.02),bev=.008,kind=1.1)
        box((.040,.045,math.hypot(D-.10,.38)),(x+(.045 if x<0 else -.045)*0,0,.565),rot=M.Rotation(math.atan2(D-.10,.38)*(1 if x<0 else -1),3,'X'),axis=2,col=k*.88,bev=.006,kind=1.1)
    for h,kd,n,R in((hs[0],'onion',40,.040),(hs[1],'garlic',62,.033)):
        for s in(-1,1):box((W+.06,.030,.085),(0,s*(D/2-.01),h+.012),axis=0,col=k*1.0,bev=.006,kind=1.1);box((.030,D-.04,.085),(s*(W/2-.01),0,h+.012),axis=1,col=k*.96,bev=.006,kind=1.1)
        m=13
        for i in range(m):box((W-.05,.034,.012),(0,-D/2+.045+i*(D-.09)/(m-1),h),axis=0,col=np.array(lin('c9ab72'))*q.uniform(.92,1.07),bev=.003,kind=1.1)
        for x in(-W/4,0,W/4):box((.035,D-.04,.030),(x,0,h-.022),axis=1,col=k*.88,bev=.005,kind=1.1)
        P=[];t=0
        while len(P)<n and t<9000:
            t+=1;x,y=q.uniform(-W/2+.08,W/2-.08),q.uniform(-D/2+.07,D/2-.07)
            if all((x-a)**2+(y-b)**2>(2.05*R)**2 for a,b in P):P.append((x,y))
        for x,y in P:
            a=q.uniform(0,6.28);bulb(V((x,y,h+.006+R*.92)),V((math.cos(a),math.sin(a),q.uniform(.05,.5))),R*q.uniform(.9,1.05),'red' if kd=='onion' and q.random()<.16 else kd,q,12)
    thing(name,u,v);CB_ITEMS.append((name,(u-W/2,v-D/2,YD,u+W/2,v+D/2,YD+.9)))
def rainchain(name,u,v,z0,z1):
    """雨链：水槽口挂一串铁环到木桶里"""
    n=round((z1-z0)/.058);c=tuple(np.array(lin('5c666b')))
    for i in range(n):
        z=-(i+.5)*(z1-z0)/n;R=[]
        for t in np.linspace(0,2*pi,11):a,b=.017*math.cos(t),.037*math.sin(t);R.append(V((a,0,z+b)) if i%2 else V((0,a,z+b)))
        tube(R,.0042,c,.1,5)
    lathe((0,0,.03),[(.0,-.05),(.030,-.05),(.046,.0),(.040,.0),(.0,-.035)],c,.1,12);thing(name,u,v,z1)
def disc(x,y,z,r,col,kind=.6,n=40):
    """平的圆面，一整片，没有一瓣一瓣的纹"""
    H.add([V((x+r*math.cos(t),y+r*math.sin(t),z)) for t in np.linspace(0,2*pi,n+1)[:-1]],[tuple(range(n))],vary(tuple(col),.01),[(0,0,0)]*n,kind)
def _face(): # 把绕竖轴做的东西转成贴墙，底朝街
    at3(lambda p:V((p.x,-p.z,p.y)))
def ironpot(name,u,z,R=.36):
    """旧铁锅，锅底朝外挂着，三块补丁。原点在锅口中心的墙面"""
    k=np.array(lin('4b5157'));Pf=lambda r:.20*math.sqrt(max(0,1-(r/R)**2*.93))+.02
    rs=[R+.022,R+.022,R,R*.97,R*.9,R*.78,R*.6,R*.42,R*.22,0]
    lathe((0,0,0),[(R+.018,.012),(R+.024,.022),(R+.018,.034),(R,.040)]+[(r,Pf(r)) for r in rs[3:-1]],tuple(k),.1,44)
    lathe((0,0,0),[(R*.72,Pf(R*.72)+.003),(R*.55,Pf(R*.55)+.004),(R*.30,Pf(R*.3)+.004)],tuple(k*.66),.1,40);disc(0,0,Pf(0)+.004,R*.305,tuple(k*.66),.1)
    q=np.random.default_rng(3)
    for (a,d,s,c) in((.5,.50,.085,'b9774c'),(2.5,.42,.070,'8f999f'),(4.4,.55,.095,'7a6a5c')): # 三块补丁
        cx,cy=d*R*math.cos(a),d*R*math.sin(a);n=22;rt=q.uniform(0,6);rr_=[s*(1+.10*math.sin(3*t+rt)+.06*math.sin(5*t)) for t in np.linspace(0,2*pi,n+1)[:-1]]
        at=lambda m,h:[V((cx+m*r*math.cos(t),cy+m*r*math.sin(t),Pf(math.hypot(cx+m*r*math.cos(t),cy+m*r*math.sin(t)))+h)) for r,t in zip(rr_,np.linspace(0,2*pi,n+1)[:-1])]
        H.loft([at(1.,.0),at(1.,.007),at(.90,.010),at(.45,.010),at(.05,.010)],[[(0,0,0)]*n]*5,True,True,vary(lin(c),.02),.1)
        for i in range(6):t=2*pi*i/6+rt;x,y=cx+s*.74*math.cos(t),cy+s*.74*math.sin(t);dome((x,y,Pf(math.hypot(x,y))+.010),.0085,(0,0,1),tuple(np.array(lin(c))*.8),h=.6)
    for s in(-1,1):tube([V((s*(R+.005),-.085,.03)),V((s*(R+.060),-.075,.05)),V((s*(R+.085),0,.06)),V((s*(R+.060),.075,.05)),V((s*(R+.005),.085,.03))],.013,tuple(k*.9),.1,9)
    _face();tube([V((0,.01,R+.06)),V((0,-.06,R+.062)),V((0,-.07,R+.085))],.009,IR,.1,8);tube([V((-.05,-.03,R+.01)),V((0,-.05,R+.065)),V((.05,-.03,R+.01))],.005,IR,.1,6);thing(name,u,0,z)
def ladle(name,u,z,L=1.35):
    """大木勺，横着搁在两根木钉上，勺口朝街"""
    k=np.array(lin('b58657'));x0=-L/2+.16
    lathe((0,0,0),[(0,.005),(.07,.010),(.125,.040),(.152,.085),(.156,.100),(.144,.102),(.120,.062),(.066,.032),(0,.026)],tuple(k),1.1,34)
    b=len(H.v);at3(lambda p:V((p.x*1.10+x0,p.y,p.z)));_face()
    tube([V((x0+.13,-.070,0)),V((x0+.24,-.062,.004)),V((0,-.055,.010)),V((L/2-.10,-.055,0)),V((L/2,-.055,-.004))],[.030,.022,.020,.022,.027],tuple(k*.97),1.1,12);lathe((L/2+.012,-.055,-.004),[(0,-.026),(.020,-.020),(.029,0),(.020,.020),(0,.026)],tuple(k*.95),1.1,12)
    for x in(x0+.34,L/2-.20):tube([V((x,.01,-.036)),V((x,-.11,-.030)),V((x,-.125,-.010))],[.014,.013,.011],lin('7d5c3c'),1.1,9)
    thing(name,u,0,z)
def _planks(w,d,n,t,z,k,q,circle=0.):
    """桌面：几块木板拼起来。circle>0 时切成圆的"""
    for i in range(n):
        y0,y1=-d/2+i*d/n+.0015,-d/2+(i+1)*d/n-.0015;c=k*q.uniform(.93,1.06)
        if not circle:box((w,y1-y0,t),(0,(y0+y1)/2,z-t/2),axis=0,col=c,bev=.006,kind=1.1,va=.03);continue
        X=lambda y,r:math.sqrt(max(0,r*r-y*y))
        def ring(r,zz,e):ys=np.linspace(y0+e,y1-e,9);return [V((X(y,r),y,zz)) for y in ys]+[V((-X(y,r),y,zz)) for y in ys[::-1]]
        ps=[ring(circle-.008,z-t,.003),ring(circle,z-t+.008,0),ring(circle,z-.008,0),ring(circle-.008,z,.003)];H.loft(ps,[[(0,0,0)]*18]*4,True,True,vary(tuple(c),.02),1.1)
def roundtable(name,u,v,z,R=.40,h=.72):
    q=np.random.default_rng(9);k=np.array(lin('b98f5d'));_planks(0,2*R,5,.034,h,k,q,circle=R)
    for s in(-1,1):box((R*1.5,.05,.030),(0,s*R*.42,h-.049),axis=0,col=k*.84,bev=.006,kind=1.1);box((.05,R*1.5,.026),(s*R*.42,0,h-.047),axis=1,col=k*.82,bev=.006,kind=1.1) if 0 else None
    lathe((0,0,0),[(0,h-.064),(.075,h-.064),(.060,h-.10),(.036,h-.16),(.034,h-.30),(.050,.30),(.062,.24),(.056,.18),(.040,.15),(0,.14)][::-1],tuple(k*.9),1.1,22)
    for i in range(3):a=2*pi*i/3+.5;c,s=math.cos(a),math.sin(a);tube([V((.03*c,.03*s,.22)),V((.14*c,.14*s,.19)),V((.25*c,.25*s,.075)),V((.31*c,.31*s,.020))],[.032,.030,.026,.024],tuple(k*.88),1.1,10)
    thing(name,u,v,z);CB_ITEMS.append((name,(u-R*.9,v-R*.9,z,u+R*.9,v+R*.9,z+h)))
def squaretable(name,u,v,z,W=.70,h=.74,c='8f6b47'):
    q=np.random.default_rng(14);k=np.array(lin(c));_planks(W,W,5,.032,h,k,q)
    for s in(-1,1):box((W-.10,.024,.075),(0,s*(W/2-.06),h-.070),axis=0,col=k*.9,bev=.005,kind=1.1);box((.024,W-.10,.075),(s*(W/2-.06),0,h-.070),axis=1,col=k*.9,bev=.005,kind=1.1);box((.030,W-.14,.040),(s*(W/2-.065),0,.16),axis=1,col=k*.84,bev=.006,kind=1.1)
    box((W-.14,.040,.034),(0,0,.16),axis=0,col=k*.84,bev=.006,kind=1.1)
    for x in(-1,1):
        for y in(-1,1):box((.052,.052,h-.034),(x*(W/2-.062),y*(W/2-.062),(h-.034)/2),axis=2,col=k*.92,bev=.009,kind=1.1)
    thing(name,u,v,z);CB_ITEMS.append((name,(u-W/2,v-W/2,z,u+W/2,v+W/2,z+h)))
def stool(name,u,v,z,c,ang=0.,h=.45,R=.165,legs=3):
    k=np.array(lin('a47c50'));lathe((0,0,0),[(0,h-.036),(R-.006,h-.036),(R,h-.028),(R,h-.008),(R-.008,h)],tuple(k),1.1,36)
    lathe((0,0,0),[(R-.006,h-.002),(R+.004,h+.010),(R-.002,h+.028),(R-.035,h+.040)],lin(c),.6,40);disc(0,0,h+.040,R-.035,lin(c));dome((0,0,h+.039),.012,(0,0,1),tuple(np.array(lin(c))*.8),h=.5)
    for i in range(legs):a=2*pi*i/legs+.3;x,y=math.cos(a),math.sin(a);tube([V((.085*x,.085*y,h-.03)),V((.165*x,.165*y,0))],[.017,.014],tuple(k*.92),1.1,9)
    P=[V((.130*math.cos(2*pi*i/legs+.3),.130*math.sin(2*pi*i/legs+.3),.19)) for i in range(legs)]
    for i in range(legs):tube([P[i],P[(i+1)%legs]],.0095,tuple(k*.88),1.1,7)
    thing(name,u,v,z,ang);CB_ITEMS.append((name,(u-R,v-R,z,u+R,v+R,z+h)))
def soupbowl(name,u,v,z,sd=1,ang=0.):
    """一碗面疙瘩：白瓷碗蓝边，汤、疙瘩、葱花、木勺"""
    q=np.random.default_rng(sd);w=lin('f1ece2');lathe((0,0,0),[(0,.004),(.045,.004),(.046,.014),(.078,.040),(.100,.078),(.104,.090),(.099,.090),(.094,.074)],w,.6,44)
    lathe((0,0,0),[(.1005,.0790),(.1055,.0905),(.1015,.0925),(.0975,.0905)],lin('5d7f9c'),.6,44);disc(0,0,.0750,.0945,lin('e6c98c'))
    P=[]
    while len(P)<9:
        a,r=q.uniform(0,6.28),.072*math.sqrt(q.random());x,y=r*math.cos(a),r*math.sin(a)
        if all((x-b)**2+(y-c)**2>.029**2 for b,c in P):P.append((x,y))
    for x,y in P:
        rt=q.uniform(0,6);e=[q.uniform(.85,1.2) for _ in range(3)];rg=[[V((x+.0165*math.sin(pi*j/6)*(1+.12*math.sin(3*t+rt))*math.cos(t)*e[0],y+.0165*math.sin(pi*j/6)*(1+.12*math.sin(3*t+rt))*math.sin(t)*e[1],.078+.0115*math.cos(pi*j/6))) for t in np.linspace(0,2*pi,13)[:-1]] for j in(5.9,5,4,3,2,1,.1)];H.loft(rg,[[(0,0,0)]*12]*7,True,True,vary(lin('f5ead2'),.02),.6)
    for i in range(16):a,r=q.uniform(0,6.28),.085*math.sqrt(q.random());x,y=r*math.cos(a),r*math.sin(a);tube([V((x,y,.0775)),V((x+.002,y+.006,.0790))],.0030,lin('6f9c4c'),.6,6)
    k=lin('b58657');tube([V((.02,.05,.080)),V((.07,.10,.100)),V((.10,.15,.125))],[.006,.0055,.0065],k,1.1,8);thing(name,u,v,z,ang)
def spoonjar(name,u,v,z):
    q=np.random.default_rng(6);lathe((0,0,0),[(0,.003),(.040,.003),(.047,.02),(.050,.07),(.044,.105),(.047,.115),(.041,.115),(.038,.10),(.030,.09)],lin('7d97a6'),.6,36);disc(0,0,.09,.039,lin('5d7480'))
    for i in range(5):a=2*pi*i/5+.4;x,y=math.cos(a),math.sin(a);b=V((.012*x,.012*y,.05));t=V((.055*x,.055*y,.205+.02*(i%2)));tube([b,t],[.0045,.005],tuple(np.array(lin('bd9160'))*q.uniform(.9,1.08)),1.1,7);H.loft([[t+V((.017*s*math.cos(f)*-y,.017*s*math.cos(f)*x,.026*s*math.sin(f)+.018))+V((x,y,0))*o for f in np.linspace(0,2*pi,13)[:-1]] for s,o in((.2,-.006),(1.,-.003),(1.,.003),(.2,.006))],[[(0,0,0)]*12]*4,True,True,vary(lin('bd9160'),.03),1.1)
    thing(name,u,v,z)
# ---------- 13607 养着燕子的人家 ----------
SW_B='34456a';SW_W='f3e8d6';SW_R='b8603f'
def dm(at,r,nrm,col,h=.55,kind=.6):
    n0=len(H.k);dome(at,r,nrm,col,h=h)
    for i in range(n0,len(H.k)):H.k[i]=kind
def _bird(o,yaw=0.,pitch=0.,sc_=1.,fly=False,z=True):
    """一只燕子，头朝街（-v）。画在还没收走的零件里。fly：不画翅膀，翅膀另外一件"""
    b0=len(H.v);b,w,r=[lin(c) for c in(SW_B,SW_W,SW_R)]
    lathe((0,0,0),[(.002,-.118),(.017,-.100),(.031,-.060),(.040,-.015),(.041,.020),(.034,.050),(.024,.066)],b,.6,18)
    lathe((0,-.011,0),[(.002,-.108),(.015,-.090),(.029,-.055),(.0375,-.012),(.038,.022),(.030,.052),(.018,.066)],w,.6,18)
    lathe((0,.010,.078),[(.002,-.033),(.020,-.027),(.031,-.008),(.0325,.006),(.024,.023),(.010,.032),(.002,.0335)],b,.6,18)
    lathe((0,-.001,.083),[(.002,-.029),(.018,-.022),(.027,-.006),(.027,.007),(.019,.021),(.002,.029)],r,.6,16)
    for s in(-1,1):dm((s*.0285,.014,.089),.0062,(s,.1,.25),lin('1f2430'),h=.5);dm((s*.0312,.0158,.0915),.0018,(s,.2,.3),lin('ffffff'),h=.4)
    tube([V((0,.006,.107)),V((0,.004,.122)),V((0,.002,.131))],[.0085,.0045,.001],lin('3a3b42'),.6,8)
    for s in(-1,1):tube([V((s*.006,.004,-.095)),V((s*.016,.003,-.150)),V((s*.034,.001,-.215))],[.0125,.0080,.0012],b,.6,8,None,.35)
    if not fly:
        for s in(-1,1):tube([V((s*.030,.012,.045)),V((s*.041,.012,.005)),V((s*.033,.014,-.070)),V((s*.008,.016,-.165))],[.012,.021,.016,.002],tuple(np.array(b)*.90),.6,10,None,.55)
    c,s=math.cos(pitch),math.sin(pitch);C,S=math.cos(yaw),math.sin(yaw);L=math.sin(pitch)*.10
    def f(p):
        x,y,z=p.x,-p.z,p.y;y,z=y*c+z*s,-y*s+z*c;return V((x*C-y*S,x*S+y*C,z))*sc_+V(o)
    for i in range(b0,len(H.v)):H.v[i]=tuple(f(V(H.v[i])))
    if not fly:
        for s in(-1,1):a=V(o)+V((s*.014*C-.005*S,s*.014*S+.005*C,-.030))*sc_;tube([a,a+V((0,0,-.030))*sc_],.0032*sc_,lin('5a4a44'),.6,5)
def _wing(s):
    """一片张开的翅膀，原点在肩上。s=1 往右"""
    Q=[(0,-.030,.040,.006),(.05,-.040,.038,.005),(.11,-.034,.040,.004),(.17,-.004,.052,.003),(.215,.040,.068,.002),(.245,.085,.089,.001)];rg=[]
    for x,a,b,t in Q:
        z=.012*math.sin(x/.245*pi);R=[V((s*x,a,z)),V((s*x,a*.6+b*.4,z+t)),V((s*x,b,z)),V((s*x,a*.6+b*.4,z-t))];rg.append(R if s<0 else R[::-1])
    H.loft(rg,[[(0,0,0)]*4]*len(rg),True,True,vary(lin(SW_B),.02),.6)
    R_=[[V((p.x*.92,p.y*.80+.004,p.z-.0035)) for p in r] for r in rg[:4]];H.loft(R_,[[(0,0,0)]*4]*4,True,True,vary(lin('c9c3bb'),.02),.6)
def flyers():
    _bird((0,0,0),fly=True);thing('flyer_body',0,0,6.);_wing(-1);thing('flyer_wing_l',0,0,6.);_wing(1);thing('flyer_wing_r',0,0,6.)
def nest(name,u,z):
    """泥做的燕子窝，一粒一粒的泥，口上插着草，里面三只小燕子。原点在窝底的墙上"""
    q=np.random.default_rng(7);R,Ht=.135,.150
    g=lambda t,a:V((R*(.20+.80*math.sin(t*pi/2)**.8)*math.cos(a),-.004-.145*(.25+.75*math.sin(t*pi/2)**.8)*math.sin(a),Ht*t))
    A=np.linspace(0,pi,19);rg=[[g(t,a)*.97 for a in A] for t in np.linspace(0,1,8)];H.loft([r[::-1] for r in rg],[[(0,0,0)]*19]*8,True,True,vary(lin('8f7254'),.03),.4)
    for j in range(9):
        t=(j+.45)/9;n=max(9,int(12+9*t))
        for i in range(n):
            a=pi*(i+(.5 if j%2 else 0)+q.uniform(-.12,.12))/n
            if 0<a<pi:p=g(min(1,max(.04,t+q.uniform(-.05,.05))),a);o=(p-V((0,0,Ht*.5))).normalized();dm(tuple(p-o*.006),q.uniform(.0120,.0200),tuple(o),tuple(np.array(lin(['b08f6c','a48462','b99a77','9c7c5c'][q.integers(4)]))),h=.34,kind=.4)
    for i in range(13):
        a=q.uniform(.15,pi-.15);p=g(1.,a);d=V((math.cos(a)*q.uniform(.02,.07),-math.sin(a)*q.uniform(.02,.06),q.uniform(-.06,.02)));tube([p*.96,p+d*.5+V((0,0,.006)),p+d],[.0028,.0024,.0010],lin('d8bd7c'),.6,5)
    for x,y,rr_ in((-.062,-.058,0),(0,-.082,.02),(.062,-.058,-.01)): # 小燕子，张着嘴
        b0=len(H.v);lathe((0,0,0),[(.002,-.030),(.022,-.022),(.032,0),(.027,.020),(.014,.028)],lin('5a6684'),.6,14)
        lathe((0,0,0),[(.012,.022),(.021,.036),(.024,.046),(.022,.048),(.016,.040),(.004,.032)],lin('f0c555'),.6,12);disc(0,0,.041,.0165,lin('e07b4a'),.6,12)
        for s in(-1,1):dm((s*.025,-.014,.012),.0048,(s,-.6,.3),lin('1f2430'),h=.5)
        ax=math.radians(38)
        for i in range(b0,len(H.v)):X,Y,Z=H.v[i];H.v[i]=(X+x,Y*math.cos(ax)-Z*math.sin(ax)+y,Y*math.sin(ax)+Z*math.cos(ax)+Ht+.016+rr_)
    thing(name,u,0,z)
def nestboard(name,u,z,w=.50,d=.24):
    """窝下面接鸟粪的小木板，两个三角托架，上面站着一只大燕子"""
    k=np.array(lin('9a7350'));box((w,d,.024),(0,-d/2-.002,-.012),axis=0,col=k,bev=.005,kind=1.1,va=.04)
    for s in(-1,1):x=s*(w/2-.07);box((.030,.026,.17),(x,-.013,-.109),axis=2,col=k*.9,bev=.004,kind=1.1);tube([V((x,-.02,-.175)),V((x,-d+.045,-.030))],.011,tuple(k*.86),1.1,8)
    _bird((.13,-.15,.078),yaw=.55,pitch=.45,sc_=1.25);thing(name,u,0,z)
def climber(name,u0,u1,ud,z0,z1,skip):
    """墙上的藤：老藤、细枝、叶子。skip 是门框的范围 (左,右,顶)"""
    q=np.random.default_rng(12);k=lin('7b6348');PT=[];ok=lambda x,z:u0<=x<=ud and z<z1 and not(skip[0]-.04<x<skip[1] and z<skip[2]+.05)
    def grow(x,z,a,L,r,dp):
        P=[V((x,-.035,z))];n=int(L/.07)
        for i in range(n):
            a+=q.normal(0,.13)+((1.5-a)*.25 if dp==1 and z>skip[2]+.03 else 0);x2,z2=x+math.sin(a)*.07,z+math.cos(a)*.07
            if not ok(x2,z2):a=-a*.8;x2,z2=x,z+.05
            if not ok(x2,z2):break
            x,z=x2,z2;P.append(V((x,-.030-.012*math.sin(i*.9+dp),z)));PT.append((x,z,i/n,dp))
            if dp<2 and q.random()<(.34,.20)[dp]:grow(x,z,a+q.choice([-1,1])*q.uniform(.5,1.1),L*(1-i/n)*q.uniform(.25,.5)+.15,r*.55,dp+1)
        if len(P)>2:tube(P,[max(.003,r*(1-.7*i/len(P))) for i in range(len(P))],k,1.1,7)
    for x,a,L in((u0+.20,.05,2.5),(u0+.34,-.03,3.1)):grow(x,z0+.01,a,L,.017,0)
    for x,z,L in((u0+.38,skip[2]+.10,1.35),(u0+.40,skip[2]+.28,.9)):grow(x,z,1.45,L,.010,1) # 爬过门楣
    part('it_'+name,HX);A=[];C=[]
    for x,z,t,dp in PT:
        if z<z0+.30:continue
        g=.5+.5*math.sin(x*7.3+1.1*math.sin(z*3.1))*math.sin(z*4.7+x*2.);m=int(round((1.0+2.6*g)*(.35+.65*min(1,(z-z0)/1.3))+(1 if dp else 0)))
        for _ in range(m):
            X,Z=x+q.normal(0,.060),z+q.normal(0,.055)
            if not(skip[0]-.03<X<skip[1] and Z<skip[2]+.02) and X>u0-.12:A.append((X,-.040-abs(q.normal(0,.030)),Z));C.append(np.array(lin(['6f9a4d','7fa955','5f8a45','8fb562'][q.integers(4)])))
    A=np.array(A);o=leaves('it_'+name+'_leaf',A,np.tile([0,-1,.45],(len(A),1))+q.normal(0,.32,(len(A),3)),.105,np.array(C));o.matrix_world=HX.copy();ITEMS[name]=(0,0,z0);bpy.context.view_layer.update()
def flowerbox(name,c,z,w=.92):
    """窗下的木花箱。开着的那扇窗会扫过来，花都比窗台低"""
    k=np.array(lin('8f6b47'));h,d=.17,.20;q=np.random.default_rng(4)
    for y in(-.022,-d+.004):box((w,.022,h),(0,y,-h/2),axis=0,col=k,bev=.005,kind=1.1,va=.04)
    for s in(-1,1):box((.022,d-.03,h),(s*(w/2-.014),-d/2-.008,-h/2),axis=2,col=k*.94,bev=.004,kind=1.1);tube([V((s*(w/2-.12),-.005,-h-.10)),V((s*(w/2-.12),-.10,-h-.055)),V((s*(w/2-.12),-d+.03,-h-.008))],.009,IR,.1,7);tube([V((s*(w/2-.12),-.006,-h+.0)),V((s*(w/2-.12),-.006,-h-.11))],.009,IR,.1,7)
    box((w-.03,d-.03,.03),(0,-d/2-.008,-h+.015),axis=0,col=k*.8,bev=.003,kind=1.1);box((w-.05,d-.05,.02),(0,-d/2-.008,-.035),axis=0,col=lin('6b523c'),bev=.004,kind=.3);part('it_'+name,HX@M.Translation((c,0,z)));T=HX@M.Translation((c,0,z))
    m=300;p=np.c_[q.uniform(-w/2+.02,w/2-.02,m),q.uniform(-d-.02,-.03,m),q.uniform(-.03,.045,m)];j=q.random(m)<.38;p[j,1]=-d-abs(q.normal(.015,.02,j.sum()));p[j,2]=-q.uniform(0,.17,j.sum());o=leaves('it_'+name+'_l',p,np.tile([0,-.7,.7],(m,1))+q.normal(0,.45,(m,3)),.062,np.array([lin(['6f9a4d','7fa955','5f8a45'][i]) for i in q.integers(3,size=m)]));o.matrix_world=T
    for i in range(26): # 花：五片圆瓣、黄心
        x,y=q.uniform(-w/2+.04,w/2-.04),q.uniform(-d-.05,-.06);zz=.05+q.uniform(0,.02) if y>-d+.01 else -q.uniform(0,.13);n=V((q.normal(0,.3),-.75,.6 if zz>0 else .25)).normalized();a=n.orthogonal().normalized();b=n.cross(a);col=lin(['e58f7c','f3e6da','e8a79a'][i%3]);r=.020
        for t in np.linspace(0,2*pi,6)[:-1]+q.uniform(0,1):dm(tuple(V((x,y,zz))+(a*math.cos(t)+b*math.sin(t))*r),.0155,tuple(n),col,h=.28)
        dm(tuple(V((x,y,zz))+n*.002),.0085,tuple(n),lin('f0c555'),h=.7)
    thing(name,c,0,z)
def wedge(name,u,v,z):
    """顶住窗的木楔子，漆磨掉了，用麻绳拴在窗框上"""
    k=np.array(lin('b58657'));P=[V((-.055,-.016,0)),V((.055,-.016,0)),V((.055,-.016,.062)),V((-.055,-.016,.006))];H.loft([P,[p+V((0,.032,0)) for p in P]],[[(0,0,0)]*4]*2,True,True,vary(tuple(k),.04),1.1)
    tube([V((.052,0,.040)),V((.075,.02,.03)),V((.085,.05,.008)),V((.07,.09,.05)),V((.075,.12,.12))],.003,lin('d8c59a'),.6,6);thing(name,u,v,z)
def mudtray(name,u,v,R=.30):
    """给燕子和泥的浅陶盆：湿泥、一点水、几根草，盆边站着一只"""
    k=np.array(lin('b9744f'));lathe((0,0,0),[(0,.0),(R*.78,.0),(R*.84,.012),(R*.98,.085),(R,.098),(R*.965,.104),(R*.93,.096),(R*.85,.050)],tuple(k),.3,40)
    disc(0,0,.056,R*.875,lin('7a5d45'),.3,36);q=np.random.default_rng(9)
    for i in range(9):a,r=q.uniform(2.2,5.0),q.uniform(.02,.19);dm((r*math.cos(a),r*math.sin(a),.052),q.uniform(.03,.055),(0,0,1),lin('8a6b50'),h=.38,kind=.4)
    n=20;rr_=[.105*(1+.14*math.sin(3*t+1)+.08*math.sin(5*t)) for t in np.linspace(0,2*pi,n+1)[:-1]];H.add([V((.10+r*math.cos(t),.05+r*math.sin(t),.060)) for r,t in zip(rr_,np.linspace(0,2*pi,n+1)[:-1])],[tuple(range(n))],vary(lin('8fb3bd'),.01),[(0,0,0)]*n,.6)
    for i in range(7):a=q.uniform(0,2*pi);x,y=q.uniform(-.16,.16),q.uniform(-.16,.16);tube([V((x,y,.075)),V((x+.10*math.cos(a),y+.10*math.sin(a),.085))],.0026,lin('d8bd7c'),.6,5)
    _bird((-R*.62,-R*.74,.104+.070),yaw=-.5,pitch=.10,sc_=1.25);thing(name,u,v);CB_ITEMS.append((name,(u-R,v-R,YD,u+R,v+R,YD+.10)))
def weathervane(u,v,z):
    """屋脊上的铁风向标，一只飞着的燕子。杆子一件，会转的那一片另外一件"""
    k=tuple(lin('3f484e'));lathe((0,0,0),[(.0,-.10),(.055,-.10),(.055,-.02),(.030,.01),(.014,.03)],k,.1,16);tube([V((0,0,-.05)),V((0,0,.74))],.011,k,.1,10)
    for a in range(4):t=a*pi/2+.25;d=V((math.cos(t),math.sin(t),0));tube([V((0,0,.36)),V((0,0,.36))+d*.17],.006,k,.1,7);dome(tuple(V((0,0,.36))+d*.17),.016,tuple(d),lin('b5863c'),h=.9)
    dome((0,0,.735),.022,(0,0,1),lin('b5863c'),h=1.);thing('weathervane_pole',u,v,z)
    def fin(Q,t=.007): # Q: (上边点, 下边点) 一段一段，片在 x-z 平面
        H.loft([[V((a[0],-t,a[1])),V((a[0],t,a[1])),V((b[0],t,b[1])),V((b[0],-t,b[1]))] for a,b in Q],[[(0,0,0)]*4]*len(Q),True,True,vary(k,.01),.1)
    fin([((.30,.075),(.30,.071)),((.24,.100),(.25,.055)),((.19,.110),(.20,.040)),((.10,.095),(.10,.025)),((.0,.080),(.0,.025)),((-.10,.062),(-.10,.035)),((-.16,.055),(-.16,.042))])
    fin([((.15,.085),(.02,.060)),((.07,.20),(-.045,.165)),((-.06,.295),(-.13,.265)),((-.25,.345),(-.26,.338))]);fin([((.12,.06),(.04,.045)),((.10,-.01),(.03,-.02)),((.02,-.07),(-.03,-.075)),((-.10,-.105),(-.105,-.109))])
    fin([((-.14,.060),(-.14,.046)),((-.26,.105),(-.26,.088)),((-.42,.165),(-.42,.162))]);fin([((-.14,.055),(-.14,.040)),((-.27,.035),(-.27,.020)),((-.43,.005),(-.43,.002))])
    tube([V((0,0,-.03)),V((0,0,.05))],.016,k,.1,10);thing('vane_swallow',u,v,z+.79)

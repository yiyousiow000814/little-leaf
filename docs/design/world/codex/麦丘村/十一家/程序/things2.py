# 第二批七家的东西（things.py 之后接着执行）
def worm(P,R,col,n=20,kind=.6,cap=True):
    """顺着一条线做圆滚滚的身体。R 每一点 (横半径, 竖半径)"""
    P=[V(p) for p in P];rg=[]
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();up=V((0,0,1)) if abs(d.z)<.93 else V((0,1,0));a=up.cross(d)
        if a.length<1e-4:a=V((1,0,0))
        a.normalize();b=d.cross(a);rx,rz=R[i] if isinstance(R[i],(tuple,list)) else (R[i],R[i]);rg.append([p+a*(rx*math.cos(t))+b*(rz*math.sin(t)) for t in np.linspace(0,2*pi,n+1)[:-1]])
    H.loft(rg,[[(0,0,0)]*n]*len(rg),True,cap,vary(tuple(lin(col) if isinstance(col,str) else col),.01),kind)
def smooth(P,R,m=4):
    """Catmull-Rom，把几个点的线补圆"""
    A=np.array([[*p,*(r if isinstance(r,(tuple,list)) else (r,r))] for p,r in zip(P,R)],float);B=np.vstack([2*A[0]-A[1],A,2*A[-1]-A[-2]]);o=[]
    for i in range(1,len(B)-2):
        for t in np.linspace(0,1,m,endpoint=False):o.append(.5*((2*B[i])+(-B[i-1]+B[i+1])*t+(2*B[i-1]-5*B[i]+4*B[i+1]-B[i+2])*t*t+(-B[i-1]+3*B[i]-3*B[i+1]+B[i+2])*t**3))
    o.append(A[-1]);o=np.array(o);o[:,3:]=np.maximum(o[:,3:],.0006);return [tuple(q[:3]) for q in o],[tuple(q[3:]) for q in o]
def sm(P,R,col,n=20,kind=.6,m=4):worm(*smooth(P,R,m),col,n,kind)
def ell(c,r,col,n=18,kind=.6,tilt=0.):
    """椭球。tilt 绕 x 轴"""
    k=11;rg=[];ct,st=math.cos(tilt),math.sin(tilt)
    for f in np.linspace(-pi/2+.05,pi/2-.05,k):
        g=[]
        for t in np.linspace(0,2*pi,n+1)[:-1]:x,y,z=r[0]*math.cos(f)*math.cos(t),r[1]*math.cos(f)*math.sin(t),r[2]*math.sin(f);g.append(V((c[0]+x,c[1]+y*ct-z*st,c[2]+y*st+z*ct)))
        rg.append(g)
    H.loft(rg,[[(0,0,0)]*n]*k,True,True,vary(tuple(lin(col) if isinstance(col,str) else col),.01),kind)
def eye(c,r,nrm,col='2a2630'):
    """动漫的眼睛：深色的圆、一点高光"""
    nv=V(nrm).normalized();dm(c,r,nrm,lin(col),h=.45);dm(tuple(V(c)+nv*r*.38+V((-.30*r,0,.38*r))),r*.30,nrm,lin('ffffff'),h=.4)
exec(open('/tmp/w/fur.py').read())
def cloth(G,col,t=.0022,kind=.6):
    """布：G[j][i] 一格一格的点，正反两层，中间隔一点点"""
    m,n=len(G),len(G[0]);A=np.array([[tuple(p) for p in g] for g in G],float);du=np.gradient(A,axis=1);dv=np.gradient(A,axis=0);N=np.cross(du,dv);N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-9
    # 正反两层加四条边连成一个封闭的薄片：导出时重算法线，敞开的单层会整片翻到一面去
    k=m*n;P=[V(q) for s in(1,-1) for q in (A+N*t*s).reshape(-1,3)];F=[]
    for j in range(m-1):
        for i in range(n-1):a=j*n+i;f=(a,a+1,a+n+1,a+n);F+=[f,tuple(x+k for x in f[::-1])]
    R=[i for i in range(n)]+[j*n+n-1 for j in range(1,m)]+[(m-1)*n+i for i in range(n-2,-1,-1)]+[j*n for j in range(m-2,0,-1)]
    for a,b in zip(R,R[1:]+R[:1]):F.append((b,a,a+k,b+k))
    H.add(P,F,vary(tuple(lin(col) if isinstance(col,str) else col),.005),[(0,0,0)]*len(P),kind)
def cbox(name,u,v,w,d,h,z=None):z=YD if z is None else z;CB_ITEMS.append((name,(u-w/2,v-d/2,z,u+w/2,v+d/2,z+h)))
def rotx(b,a,o=(0,0,0)):
    for i in range(b,len(H.v)):x,y,z=H.v[i];y-=o[1];z-=o[2];H.v[i]=(x,y*math.cos(a)-z*math.sin(a)+o[1],y*math.sin(a)+z*math.cos(a)+o[2])
def moved(v,fn,names): # 贴在旁边矮屋的前墙上
    global HX
    h0=HX;HX=h0@M.Translation((0,v,0));fn();HX=h0
    for n in names:a=ITEMS[n];ITEMS[n]=(a[0],a[1]+v,a[2])
# ---------- 11057 修犁的人 ----------
def plough(name,u,v,ang=0.,c='5d7f8c'):
    """手扶单铧犁：弯木梁、两根扶手、蓝漆犁壁、磨亮的犁铧、前面一只小铁轮。长约 2 米"""
    w=np.array(lin('a47a4e'));b=lin('6a7278');cp=lin(c);br=lin('c9ced0')
    P,R=smooth([(-1.05,0,.40),(-.55,0,.50),(-.05,0,.47),(.28,0,.34)],[.040,.046,.046,.038]);tube([V(p) for p in P],[r[0] for r in R],tuple(w),1.1,8)
    for s in(-1,1): # 扶手
        P,R=smooth([(.05,s*.05,.16),(.45,s*.11,.44),(.85,s*.20,.74),(1.06,s*.235,.82),(1.20,s*.24,.80)],[.026,.026,.024,.024,.026]);tube([V(p) for p in P],[r[0] for r in R],tuple(w*.96),1.1,8);tube([V((1.10,s*.238,.815)),V((1.21,s*.24,.799))],.029,lin('5a4634'),.6,8)
    for x,y_,z in((.45,.10,.44),(.80,.18,.70)):tube([V((x,-y_,z)),V((x,y_,z))],.014,tuple(w*.9),1.1,8)
    box((.055,.05,.42),(.12,0,.26),axis=2,col=b,bev=.008,kind=.1);box((.62,.05,.05),(.02,.03,.035),axis=0,col=b,bev=.008,kind=.1)
    rg=[] # 犁壁：从铧往后翻卷
    for t in np.linspace(0,1,9):
        x=-.30+.66*t;a=.12+1.25*t**1.25;hh=.16+.20*t**.7-.05*max(0,t-.8)*5*.5;rg.append([V((x+.03*(1-t)*k,-.02-(.14+.10*t)*math.cos(a)*(k-.15)*(1 if t<.5 else 1)-.16*t*(k**2)*.8,.03+hh*k)) for k in np.linspace(0,1,7)]+[V((x+.03*(1-t)*k+.004,.000-(.14+.10*t)*math.cos(a)*(k-.15)-.16*t*(k**2)*.8+.016,.03+hh*k)) for k in np.linspace(1,0,7)])
    H.loft(rg,[[(0,0,0)]*14]*9,True,True,vary(cp,.01),.6)
    Q=[(-.50,-.01,.005),(-.16,-.20,.012),(.06,-.17,.05),(-.10,.02,.085)];H.loft([[V(q) for q in Q],[V((q[0],q[1]+.006,q[2]+.018)) for q in Q]],[[(0,0,0)]*4]*2,True,True,vary(br,.01),.1) # 犁铧
    box((.03,.012,.46),(-.42,0,.28),rot=M.Rotation(.16,3,'Y'),axis=2,col=br,bev=.003,kind=.1);box((.09,.10,.05),(-.40,0,.50),axis=0,col=b,bev=.006,kind=.1)
    wheel(-.92,0,.135,.135,'7d858a',n=6);box((.03,.03,.30),(-.92,.075,.27),axis=2,col=b,bev=.004,kind=.1);box((.03,.12,.03),(-.92,.03,.415),axis=1,col=b,bev=.004,kind=.1)
    tube([V((-1.05,0,.40)),V((-1.16,0,.40))],.012,b,.1,8);tube([V((-1.16+.035*math.cos(t),0,.37+.035*math.sin(t))) for t in np.linspace(0,2*pi,13)],.008,b,.1,7)
    thing(name,u,v,None,ang);cbox(name,u,v,1.7,.6,.7)
def anvil(name,u,v):
    """铁砧放在树墩上，旁边搁着锤子"""
    q=np.random.default_rng(3);n=22;rr_=[.24*(1+.05*math.sin(3*t+1)+.03*math.sin(7*t)) for t in np.linspace(0,2*pi,n+1)[:-1]];A=np.linspace(0,2*pi,n+1)[:-1]
    H.loft([[V((r*f*math.cos(t),r*f*math.sin(t),z)) for r,t in zip(rr_,A)] for f,z in((1.13,0),(1.03,.06),(1.,.25),(1.,.445),(.97,.46))],[[(0,0,0)]*n]*5,True,False,vary(lin('8a6a4a'),.05),1.1);H.add([V((r*.97*math.cos(t),r*.97*math.sin(t),.46)) for r,t in zip(rr_,A)],[tuple(range(n))],vary(lin('c9a473'),.01),[(0,0,0)]*n,1.1)
    for f in(.30,.55,.78):R=[V((r*f*math.cos(t),r*f*math.sin(t),.461)) for r,t in zip(rr_,A)];tube(R+R[:1],.0035,lin('a8814f'),1.1,5)
    R=[V((r*1.012*math.cos(t),r*1.012*math.sin(t),.36)) for r,t in zip(rr_,A)];tube(R+R[:1],.010,lin('4a5054'),.1,6)
    k=np.array(lin('535b62'));sec=lambda z,w,d:[V((x*w,y*d,z)) for x,y in((-.5,-.42),(-.42,-.5),(.42,-.5),(.5,-.42),(.5,.42),(.42,.5),(-.42,.5),(-.5,.42))]
    H.loft([sec(z,w,d) for z,w,d in((.46,.30,.20),(.50,.30,.20),(.535,.20,.13),(.575,.155,.10),(.61,.19,.105),(.635,.30,.125),(.70,.32,.130),(.706,.31,.120))],[[(0,0,0)]*8]*8,True,True,vary(tuple(k),.02),.1)
    worm([(-.15,0,.668),(-.24,0,.672),(-.32,0,.680),(-.385,0,.692)],[(.055,.034),(.046,.028),(.028,.019),(.004,.004)],tuple(k),14,.1);box((.10,.11,.045),(.20,0,.681),axis=0,col=k,bev=.006,kind=.1);box((.30,.115,.004),(0.01,0,.7075),axis=0,col=lin('aab1b5'),bev=.001,kind=.1)
    tube([V((-.10,-.10,.722)),V((.16,.05,.722))],[.011,.014],lin('b0834f'),1.1,8);box((.10,.040,.040),(-.10,-.10,.73),rot=M.Rotation(2.1,3,'Z'),axis=0,col=lin('6a7278'),bev=.006,kind=.1)
    thing(name,u,v,None,.25);cbox(name,u,v,.5,.5,.7)
def shoe(x,z,r,y,col,a0=0.):
    """马蹄铁，开口朝上"""
    T=np.linspace(-.5*pi-2.35,-.5*pi+2.35,17);rg=[]
    for t in T:
        w=.20*r*(1+.25*math.cos(t+pi/2));c,s=math.cos(t+a0),math.sin(t+a0);rg.append([V((x+(r-w)*c,y,z+(r-w)*1.12*s)),V((x+(r+w)*c,y,z+(r+w)*1.12*s)),V((x+(r+w)*c,y-.011,z+(r+w)*1.12*s)),V((x+(r-w)*c,y-.011,z+(r-w)*1.12*s))])
    H.loft(rg,[[(0,0,0)]*4]*17,True,True,vary(lin(col),.01),.1)
    for t in T[2:-1:3]:dm((x+r*math.cos(t+a0),y-.011,z+r*1.12*math.sin(t+a0)),.0055,(0,-1,0),lin('33393d'),h=.3,kind=.1)
def toolrack(name,u,z,w=1.05):
    """墙上一块木板，挂锤子、火钳、三只马蹄铁、一只等着修的犁铧"""
    k=np.array(lin('97704a'));[box((w,.026,.145),(0,-.015,-.075-.15*i),axis=0,col=k*(1.03-.05*i),bev=.006,kind=1.1,va=.04) for i in range(2)];[box((.06,.02,.33),(s*(w/2-.10),-.033,-.15),axis=2,col=k*.86,bev=.004,kind=1.1) for s in(-1,1)]
    g=lin('5b646a');peg=lambda x:tube([V((x,-.02,-.05)),V((x,-.085,-.045)),V((x,-.095,-.03))],.007,IR,.1,7)
    for i,x in enumerate((-.24,-.06,.12)):peg(x);shoe(x,-.125-.01*(i%2),.070,-.045,('7a848a','6a5d52','8d979c')[i],.05*(i-1))
    peg(.275);tube([V((.275,-.055,-.09)),V((.278,-.055,-.44))],[.012,.015],lin('b58657'),1.1,8);box((.13,.050,.050),(.275,-.055,-.075),axis=0,col=g,bev=.009,kind=.1)
    for s in(-1,1):P,R=smooth([(.40+s*.018,-.05,-.50),(.40+s*.024,-.05,-.22),(.40,-.05,-.12),(.40-s*.030,-.05,-.075),(.40-s*.006,-.05,-.03)],[.0075,.0075,.010,.009,.007]);tube([V(p) for p in P],[r[0] for r in R],g,.1,7)
    peg(.40);thing(name,u,0,z)
def grindstone(name,u,v,ang=0.):
    """脚踏磨刀石：木架、砂石轮、铁曲柄、接水的木槽"""
    k=np.array(lin('9a7350'))
    for s in(-1,1):
        box((.90,.055,.07),(0,s*.13,.50),axis=0,col=k,bev=.008,kind=1.1)
        for x in(-.36,.36):box((.06,.055,.52),(x+.05*(1 if x>0 else -1),s*.145,.25),rot=M.Rotation(-.14*(1 if x>0 else -1),3,'Y'),axis=2,col=k*.92,bev=.008,kind=1.1)
        box((.10,.06,.05),(0,s*.13,.555),axis=0,col=IR,bev=.006,kind=.1)
    for x in(-.40,.40):box((.05,.30,.05),(x,0,.44),axis=1,col=k*.9,bev=.006,kind=1.1);box((.045,.28,.045),(x*1.08,0,.16),axis=1,col=k*.88,bev=.006,kind=1.1)
    b=len(H.v);R=.27;lathe((0,0,0),[(.02,-.045),(R-.012,-.045),(R,-.036),(R,.036),(R-.012,.045),(.02,.045)],lin('c8b79a'),.2,40);lathe((0,0,0),[(0,-.052),(.055,-.050),(.055,.050),(0,.052)],lin('7d5c3c'),1.1,14)
    for i in range(b,len(H.v)):x,y,z=H.v[i];H.v[i]=(x,z,.575-y)
    tube([V((0,-.24,.575)),V((0,.18,.575))],.014,IR,.1,8);tube([V((0,-.24,.575)),V((.09,-.245,.47)),V((.09,-.33,.47))],.012,IR,.1,8);tube([V((.09,-.27,.47)),V((.09,-.37,.47))],.019,lin('b58657'),1.1,8)
    box((.42,.16,.02),(0,0,.265),axis=0,col=k*.85,bev=.004,kind=1.1);[box((.42,.018,.09),(0,s*.08,.30),axis=0,col=k*.95,bev=.004,kind=1.1) for s in(-1,1)];[box((.018,.16,.09),(s*.21,0,.30),axis=1,col=k*.95,bev=.004,kind=1.1) for s in(-1,1)];box((.38,.14,.004),(0,0,.325),axis=0,col=lin('7fb0bd'),bev=.001,kind=.2)
    thing(name,u,v,None,ang);cbox(name,u,v,.95,.45,.8)
def shares(name,u,v,z):
    """三片修好的犁铧靠墙排着，挂着写了主人名字的小木牌"""
    for i,(x,h,t) in enumerate(((-.42,.46,.18),(0,.52,.15),(.44,.43,.20))):
        b=len(H.v);Q=[(-.15,0),(.13,.02),(.17,.10),(.03,h),(-.035,h-.01),(-.13,.20)];c=('b9c1c5','5d7f8c','c3c8ca')[i];H.loft([[V((x+a,y,c_)) for a,c_ in Q] for y in(0,.014)],[[(0,0,0)]*6]*2,True,True,vary(lin(c),.01),.1 if i!=1 else .6)
        for a,c_ in((.02,h*.55),(.03,h*.78)):dm((x+a,-.001,c_),.012,(0,-1,0),lin('3f474d'),h=.4,kind=.1)
        rotx(b,-t);y_=h*math.sin(t);tube([V((x,y_*.78-.004,h*.78)),V((x-.02,y_*.5-.03,h*.56))],.0025,lin('d8c59a'),.6,5);box((.085,.010,.055),(x-.02,y_*.5-.032,h*.53),rot=M.Rotation(-t,3,'X'),axis=0,col=lin('d9c39a'),bev=.004,kind=1.1);[tube([V((x-.05,y_*.5-.039,h*.53+d)),V((x+.012,y_*.5-.039,h*.53+d))],.0022,lin('7a5a3c'),.6,4) for d in(-.010,.008)]
    thing(name,u,v,z)
def nutblocks(name,u,v,z):
    """孩子搭的塔：彩色木块里混着几个大螺丝帽"""
    C=['c9705c','e0b45c','6f93a6','7f9f6a','e6d9bd'];q=np.random.default_rng(5)
    for i,(x,y,zz,s) in enumerate(((0,0,0,.075),(.085,.01,0,.07),(-.09,.02,0,.07),(.04,.0,.073,.066),(-.05,.01,.073,.064),(.0,.005,.138,.06),(.22,-.05,0,.06),(.30,.03,0,.065))):box((s,s,s),(x,y,zz+s/2+.001),rot=M.Rotation(q.uniform(-.3,.3),3,'Z'),axis=0,col=lin(C[i%5]),bev=.006,kind=.6,va=.01)
    for x,y,zz,r in((.0,.005,.199,.040),(-.22,-.03,0,.045),(-.24,.06,0,.038),(.13,-.08,0,.042)):
        o=lambda R,z_,e:[V((x+R*math.cos(t),y+R*math.sin(t),zz+z_)) for t in np.linspace(0,2*pi,13)[:-1]];hx=lambda R,z_:[V((x+R*(.87/math.cos(((t+pi/6)%(pi/3))-pi/6))*math.cos(t),y+R*(.87/math.cos(((t+pi/6)%(pi/3))-pi/6))*math.sin(t),zz+z_)) for t in np.linspace(0,2*pi,13)[:-1]]
        H.loft([o(r*.5,0,0),hx(r,.0),hx(r,r*.75),o(r*.52,r*.78,0),o(r*.5,0.,0)],[[(0,0,0)]*12]*5,True,False,vary(lin('8b959a'),.01),.1)
    thing(name,u,v,z)
# ---------- 11058 留种子的人 ----------
def seedrail(name,u,z,w=1.9):
    """屋檐下一根木杆，倒挂着留种的玉米、向日葵、豆荚、罂粟头，每把系一块小木牌"""
    k=lin('8b6747')
    for s in(-1,1):box((.05,.16,.05),(s*(w/2-.10),-.08,0),axis=1,col=k,bev=.006,kind=1.1);box((.05,.03,.18),(s*(w/2-.10),-.015,-.04),axis=2,col=k,bev=.005,kind=1.1)
    tube([V((-w/2,-.14,.02)),V((w/2,-.14,.02))],.016,tuple(np.array(lin('a47a4e'))),1.1,8);q=np.random.default_rng(11);TW=lin('b0483c')
    def tie(x,l):tube([V((x,-.14,.038)),V((x,-.158,.02)),V((x,-.14,-l))],.004,lin('d8c59a'),.6,5);tube([V((x+.05,-.168,-l-.02)),V((x,-.15,-l+.01))],.002,lin('d8c59a'),.6,4);box((.045,.006,.07),(x+.055,-.172,-l-.055),axis=2,col=lin('e6d6b2'),bev=.003,kind=1.1)
    def corn(x,l):
        tie(x,l)
        for j,(a,c) in enumerate(((-.34,'e3b24a'),(0,'d99a3c'),(.34,'e8c468'))):
            b=V((x+.018*(j-1),-.142-.012*(j%2),-l));d=V((math.sin(a),-.05,-math.cos(a)));kk=np.array(lin(c));tube([b+d*.05,b+d*.10,b+d*.20,b+d*.27,b+d*.29],[.020,.030,.029,.018,.006],tuple(kk*.86),.6,8)
            s_=d.orthogonal().normalized();t_=d.cross(s_)
            for r in range(13):
                h=.060+.0165*r;R=.030*(1 if r<8 else 1-.085*(r-7))
                for m in range(9):g=2*pi*(m+.5*(r%2))/9;n_=s_*math.cos(g)+t_*math.sin(g);dm(tuple(b+d*h+n_*R*.93),.0098,tuple(n_),tuple(kk*q.uniform(.95,1.06)),h=.45)
            for m in range(5):g=2*pi*m/5+a;n_=s_*math.cos(g)+t_*math.sin(g);tube([b+d*.045+n_*.012,b+d*.0+n_*.030,b-d*.055+n_*.018,b-d*.07],[.006,.016,.011,.003],tuple(np.array(lin('d9c48c'))*q.uniform(.94,1.05)),1.1,6,None,.35)
    def sunfl(x,l,R):
        tie(x,l);c=V((x,-.19,-l-.17));tube([V((x,-.142,-l)),V((x+.01,-.140,-l-.09)),c+V((0,.045,.02))],[.011,.012,.014],lin('9a9458'),1.1,8);b=len(H.v)
        for ring,(m,r0,L) in enumerate(((20,R*.90,.085),(16,R*.86,.070))):
            for i in range(m):
                a=2*pi*(i+.5*ring)/m+q.normal(0,.04);e=V((math.cos(a),0,math.sin(a)));f=V((-math.sin(a),0,math.cos(a)));y=.006*ring;ll=L*q.uniform(.85,1.1);H.loft([[c+e*(r0+ll*t)+f*s*w_+V((0,y+dy-.02*math.sin(t*2.4),0)) for s,dy in((-1,0),(0,-.006),(1,0),(0,.004))] for t,w_ in((0,.012),(.35,.019),(.7,.014),(1,.002))],[[(0,0,0)]*4]*4,True,True,vary(tuple(np.array(lin(('e5b345','d9a03a')[ring]))*q.uniform(.95,1.05)),.01),.6)
        b=len(H.v);lathe((0,0,0),[(R,-.020),(R*1.02,0),(R*.93,.022),(R*.6,.030),(0.001,.031)],lin('8a6238'),.6,30)
        for i in range(90):a=i*2.39996;r=R*.88*math.sqrt((i+.5)/90);dm((r*math.cos(a),r*math.sin(a),.026),.0085,(0,0,1),tuple(np.array(lin('4f3d33' if r>R*.38 else '7d5a36'))*q.uniform(.92,1.08)),h=.5)
        for i in range(b,len(H.v)):X,Y,Z=H.v[i];H.v[i]=(c.x+X,c.y-Z,c.z+Y)
    def pods(x,l):
        tie(x,l)
        for i in range(11):a=q.uniform(-.55,.55);L=q.uniform(.17,.27);b_=V((x+q.normal(0,.01),-.145+q.normal(0,.012),-l));d=V((math.sin(a),q.uniform(-.2,.05),-math.cos(a)));e=V((d.z,0,-d.x))*.018*(1 if i%2 else -1);tube([b_,b_+d*.05,b_+d*(.05+L*.3)+e,b_+d*(.05+L*.7)+e,b_+d*(.05+L)],[.003,.005,.0125,.0115,.002],tuple(np.array(lin(('c9b27a','b9a066','a8b070')[i%3]))),1.1,8,None,.6)
    def poppy(x,l):
        tie(x,l)
        for i in range(9):
            a=q.uniform(-.42,.42);L=q.uniform(.15,.27);b_=V((x,-.145+q.normal(0,.012),-l));d=V((math.sin(a),q.uniform(-.25,.02),-math.cos(a)));tube([b_,b_+d*L],[.0035,.003],lin('b3a878'),1.1,5);n0=len(H.v);lathe((0,0,0),[(.004,0),(.015,.006),(.021,.020),(.017,.034),(.010,.038),(.020,.042),(.018,.046),(.001,.046)],lin('a9a27e'),.6,12)
            z_=d;x_=z_.orthogonal().normalized();y_=z_.cross(x_)
            for j in range(n0,len(H.v)):X,Y,Z=H.v[j];H.v[j]=tuple(b_+d*L+x_*X+y_*Y+z_*Z)
    for f,t in zip((corn,sunfl,pods,corn,poppy),np.linspace(-w/2+.22,w/2-.24,5)):f(t,.10,.088) if f is sunfl else f(t,.09)
    thing(name,u,0,z)
def sprout(x,y,z,q,s=1.,c='7fa955'):
    """刚发芽的小苗：一根细茎、两对叶"""
    g=np.array(lin(c));h=.055*s*q.uniform(.8,1.2);tube([V((x,y,z)),V((x+.004,y,z+h))],[.0028*s,.0022*s],tuple(g*.95),.6,5);r0=q.uniform(0,6)
    for j,(zz,L) in enumerate(((h*.72,.030),(h,.026))):
        for m in range(2):
            a=r0+pi*m+j*pi/2;e=V((math.cos(a),math.sin(a),.55)).normalized();f=V((-math.sin(a),math.cos(a),0));o=V((x+.004,y,z+zz));n_=e.cross(f);H.loft([[o+e*L*s*t+f*w_*s*k+n_*(0 if k else .0018)*s for k in(-1,0,1,0)][:3]+[o+e*L*s*t-n_*.002*s] for t,w_ in((0,.003),(.4,.0115),(.75,.0095),(1,.001))],[[(0,0,0)]*4]*4,True,True,vary(tuple(g*q.uniform(.94,1.08)),.01),.6)
def pot(x,y,z,R,h,c='b9744f'):
    lathe((x,y,z),[(0,0),(R*.70,0),(R*.74,.008),(R*.90,h*.74),(R*1.02,h*.75),(R*1.05,h*.98),(R*.99,h),(R*.90,h*.985),(R*.86,h*.80)],lin(c),.3,24);disc(x,y,z+h*.84,R*.885,lin('6b523c'),.3,20)
def label(x,y,z,c='ece0c4'):box((.030,.005,.085),(x,y,z+.03),rot=M.Rotation(.10,3,'X'),axis=2,col=lin(c),bev=.003,kind=1.1);tube([V((x-.008,y-.0045,z+.055)),V((x+.008,y-.0045,z+.055))],.0018,lin('7a5a3c'),.6,4)
def potstand(name,u,v,z=None,w=1.15):
    """三层花架，一盆一种，插着小木签；最上层有一格空着，没有盆，只有木签"""
    k=np.array(lin('9a7350'));q=np.random.default_rng(6)
    for i,(y,h) in enumerate(((-.26,.28),(0,.56),(.26,.84))):
        for s in(-1,1):box((w,.115,.024),(0,y+s*.060,h-.012),axis=0,col=k*q.uniform(.95,1.05),bev=.005,kind=1.1,va=.04)
        for s in(-1,1):box((.045,.045,h-.024),(s*(w/2-.06),y+.06,(h-.024)/2),axis=2,col=k*.9,bev=.006,kind=1.1);box((.04,.22,.04),(s*(w/2-.06),y,h-.045),axis=1,col=k*.88,bev=.005,kind=1.1)
    for s in(-1,1):tube([V((s*(w/2-.10),-.30,.05)),V((s*(w/2-.10),.30,.60))],.016,tuple(k*.86),1.1,8)
    C=['b9744f','c5835c','a9684a']
    for i,(y,h) in enumerate(((-.26,.28),(0,.56),(.26,.84))):
        for j in range(5):
            x=-w/2+.13+j*(w-.26)/4
            if i==2 and j==3:box((.07,.05,.03),(x,y,h+.015),axis=0,col=lin('7d5c3c'),bev=.004,kind=1.1);label(x,y,h+.03);continue
            R=.070+.008*((i+j)%2);hh=.115+.012*(j%3);pot(x,y,h,R,hh,C[(i*2+j)%3]);g=('7fa955','6f9a4d','93b562','88a86a')[(i+j)%4]
            for m in range(4+(j%3)):a=m*2.4+j;r=R*.55*math.sqrt(q.random());sprout(x+r*math.cos(a),y+r*math.sin(a),h+hh*.84,q,(1.,1.35,1.8)[(i+2*j)%3],g)
            label(x+R*.45,y-R*.55,h+hh*.84)
    thing(name,u,v,z);cbox(name,u,v,w,.72,.95,z)
def coldframe(name,u,v,z,w=1.35,d=.85):
    """矮木箱上斜放两扇玻璃窗，开一条缝；里面一排排小苗"""
    k=np.array(lin('93704c'));q=np.random.default_rng(9);hb,hf=.44,.28
    for s in(-1,1):H.loft([[V((s*w/2+x,-d/2,0)),V((s*w/2+x,d/2,0)),V((s*w/2+x,d/2,hb)),V((s*w/2+x,-d/2,hf))] for x in(-.014,.014)],[[(0,0,0)]*4]*2,True,True,vary(tuple(k*.95),.03),1.1)
    for i in range(2):box((w,.028,hf/2-.004),(0,-d/2,hf*(i+.5)/2),axis=0,col=k*q.uniform(.95,1.06),bev=.005,kind=1.1,va=.04)
    for i in range(3):box((w,.028,hb/3-.004),(0,d/2,hb*(i+.5)/3),axis=0,col=k*q.uniform(.95,1.06),bev=.005,kind=1.1,va=.04)
    for sx in(-1,1):
        for sy in(-1,1):box((.05,.05,hf if sy<0 else hb),(sx*(w/2-.025),sy*(d/2-.025),(hf if sy<0 else hb)/2),axis=2,col=k*.85,bev=.006,kind=1.1)
    box((w-.05,d-.05,.02),(0,0,.145),axis=0,col=lin('6b523c'),bev=.004,kind=.3)
    for i in range(5):
        for j in range(11):sprout(-w/2+.13+j*(w-.26)/10+q.normal(0,.008),-d/2+.13+i*(d-.26)/4,.155,q,(1.9,1.3,1.6,2.,1.2)[i],('7fa955','93b562','6f9a4d','a3b86a','88a86a')[i])
        label(-w/2+.07,-d/2+.13+i*(d-.26)/4-.01,.155)
    th=math.atan2(hb-hf,d)
    for s in(-1,1): # 两扇旧窗当盖子，右边那扇垫高一点
        b=len(H.v);W=w/2-.01;D=d+.06;fc=lin('efe9dc')
        for x in(-W/2+.022,W/2-.022):box((.044,D,.032),(x,0,0),axis=1,col=fc,bev=.005,kind=.6)
        for y in(-D/2+.022,0,D/2-.022):box((W-.08,.044 if y else .026,.030),(0,y,0),axis=0,col=fc,bev=.004,kind=.6)
        box((.026,D-.08,.028),(0,0,0),axis=1,col=fc,bev=.003,kind=.6);a=th+(.20 if s>0 else 0);rotx(b,a,(0,D/2,0))
        dx,dy,dz=s*(W/2+.004),-.005,hb+.022
        for i in range(b,len(H.v)):X,Y,Z=H.v[i];H.v[i]=(X+dx,Y+dy,Z+dz)
        for yy in(-1,1): # 玻璃上两道亮光
            pass
    box((.05,.05,.16),(w/4,-d/2+.0,hf+.085),axis=2,col=k*.8,bev=.006,kind=1.1)
    thing(name,u,v,z);cbox(name,u,v,w,d,.45,z)
def sieves(name,u,z):
    """墙上挂两只筛种子的圆筛"""
    for x,zz,R in((-.20,0,.20),(.16,-.13,.155)):
        b=len(H.v);lathe((0,0,0),[(R,.0),(R,.075),(R-.012,.075),(R-.012,.0)],lin('b98f5d'),1.1,36);lathe((0,0,0),[(R+.004,.055),(R+.004,.070)],lin('8b6747'),1.1,36)
        for i in range(-8,9):
            t=i/8.6*R;L=math.sqrt(R*R-t*t)-.012
            tube([V((t,-L,.060)),V((t,L,.060))],.0022,lin('cdbb90'),1.1,4);tube([V((-L,t,.063)),V((L,t,.063))],.0022,lin('cdbb90'),1.1,4)
        disc(0,0,.02,R-.012,lin('a88a5e'),1.1,30)
        for i in range(b,len(H.v)):X,Y,Z=H.v[i];H.v[i]=(x+X,-Z-.006,zz+Y)
        tube([V((x,-.0,zz+R+.03)),V((x,-.05,zz+R+.035)),V((x,-.055,zz+R+.055))],.006,IR,.1,6);tube([V((x-.03,-.05,zz+R-.01)),V((x,-.048,zz+R+.035)),V((x+.03,-.05,zz+R-.01))],.0035,lin('d8c59a'),.6,5)
    thing(name,u,0,z)
def wheatring(name,u,z,R=.20,door=False):
    """编好的麦环，直径 0.4，一条蓝布带"""
    q=np.random.default_rng(4);st=np.array(lin('d8b866'))
    for i in range(150):
        a=q.uniform(0,2*pi);r=R-.03+q.normal(0,.014);y=-.030+q.normal(0,.010);L=q.uniform(.5,.9);T=np.linspace(a,a+L,6);tube([V(((r+.012*math.sin(t*5+i))*math.cos(t),y,(r+.012*math.sin(t*5+i))*math.sin(t))) for t in T],.0042,tuple(st*q.uniform(.86,1.1)),1.1,5)
    for i in range(44):
        a=2*pi*i/44+q.normal(0,.05);e=V((math.cos(a+.9),-.35,math.sin(a+.9))).normalized();o=V(((R-.01)*math.cos(a),-.038,(R-.01)*math.sin(a)))
        for k_ in range(4):dm(tuple(o+e*(.012*k_)),.0078-.001*k_,(e.x,-1,e.z),tuple(np.array(lin('dfae4b'))*q.uniform(.92,1.08)),h=.9)
    bl=lin('6f93a6');tube([V((0,-.05,-R-.015)),V((0,-.062,-R+.03)),V((0,-.045,-R+.07))],.014,bl,.6,7)
    for s in(-1,1):tube([V((s*(.008+.06*math.sin(t)),-.062,-R+.03+.030*math.sin(2*t))) for t in np.linspace(0,pi,11)],.008,bl,.6,7);tube([V((0,-.062,-R+.03)),V((s*.035,-.066,-R-.06)),V((s*.05,-.060,-R-.12))],[.008,.008,.007],bl,.6,7)
    tube([V((0,-.0,R+.01)),V((0,-.05,R+.015))],.006,IR,.1,6)
    if door:d=DL[0];part('ldoor_M1_down_ring' if d['split'] else 'ldoor_M1_ring',HX@M.Translation((d['x']-d['w']/2+.55,.165-.030,z)));return   # 挂在前门上，跟着门一起开
    thing(name,u,0,z)
# ---------- 11060 纺羊毛的人 ----------
YARN=['e9dcc2','c98f7c','d9b25f','8fa37a','7f9db0','b9a2b4','e9dcc2','a9745c']
def yarnrack(name,u,v,w=2.3,h=1.55):
    """晒毛线的木架，两根丫杈撑一根长杆。毛线一把一把单独挂，随风轻轻摆"""
    k=np.array(lin('8f6b47'))
    for s in(-1,1):
        x=s*(w/2-.08);tube([V((x,0,-.10)),V((x+.01,.005,h*.5)),V((x,0,h-.05))],[.036,.031,.029],tuple(k),1.1,8)
        for t in(-1,1):tube([V((x,0,h-.08)),V((x,t*.055,h+.01)),V((x,t*.070,h+.08))],[.026,.020,.015],tuple(k*.97),1.1,8);tube([V((x,0,h*.42)),V((x,t*.34,0))],.017,tuple(k*.9),1.1,8)
    tube([V((-w/2-.12,0,h+.005)),V((0,0,h-.012)),V((w/2+.12,0,h+.005))],.019,tuple(k*1.08),1.1,8);thing(name,u,v);cbox(name,u,v,w,.14,h+.1)
    for i in range(7):
        q=np.random.default_rng(30+i);c=np.array(lin(YARN[i]));L=.62+.07*(i%3);n=26
        for j in range(n): # 一圈一圈的线
            t=(j+.5)/n-.5;o=.085*t*2;y=.030*q.normal(0,.6);l=L+q.normal(0,.012);P=[];wd=.012+.028*q.random()
            for a in np.linspace(0,2*pi,15)[:-1]:
                sx=math.sin(a);zz=-(1-math.cos(a))/2;nar=1-.30*math.sin(-zz*pi);P.append(V((o*nar+.006*math.sin(zz*9+j),(.024+wd*.5)*(1 if sx>0 else -1)*abs(sx)**.5+y*.25*math.sin(-zz*pi),.024+zz*l)))
            tube(P+P[:1],.0062,tuple(c*q.uniform(.93,1.06)),.6,6,None,1.,False)
        if i==4:tube([V((.05,-.050,.01)),V((.045,-.058,-.3)),V((.05,-.05,-L+.03))],.0062,lin('b0483c'),.6,6) # 颜色不对的那一根，是故意的
        thing(f'hang_yarn_{i+1}',u-w/2+.33+i*(w-.66)/6,v,YD+h)
def yarnball(x,y,z,R,c,sd):
    q=np.random.default_rng(sd);k=np.array(lin(c));ell((x,y,z+R),(R*.96,R*.96,R*.96),tuple(k*.86),14)
    for g in range(6):
        ax=V(q.normal(0,1,3)).normalized();a=ax.orthogonal().normalized();b=ax.cross(a)
        for j in range(-3,4):o=j*R*.17;r=math.sqrt(max(0,(R*1.01)**2-o*o));tube([V((x,y,z+R))+ax*o+(a*math.cos(t)+b*math.sin(t))*r for t in np.linspace(0,2*pi*.55,11)],R*.085,tuple(k*q.uniform(.95,1.07)),.6,5)
def woolbasket(name,u,v,z=None):
    """一篮毛线球，插两根棒针，一根线拖到地上"""
    q=np.random.default_rng(8);k=np.array(lin('b58d55'));R,h,nn=.24,.22,30
    for r in range(11):s_=.80+.20*math.sin(r/10*1.35);P=[V((R*s_*(1+(.018 if(i+r)%2 else -.018))*math.cos(2*pi*i/nn),R*s_*(1+(.018 if(i+r)%2 else -.018))*math.sin(2*pi*i/nn),.012+r*h/10)) for i in range(nn)];tube(P+P[:1],.0115,tuple(k*q.uniform(.9,1.08)),1.1,6)
    lathe((0,0,0),[(0,.01),(R*.78,.01),(R*.90,h*.6),(R*.93,h*.92)],tuple(k*.62),1.1,24);P=[V((R*1.0*math.cos(t),R*1.0*math.sin(t),h+.012)) for t in np.linspace(0,2*pi,31)];tube(P,.016,tuple(k*1.05),1.1,8)
    tube([V((-R*.98,0,h)),V((-R*.80,0,h+.20)),V((0,0,h+.29)),V((R*.80,0,h+.20)),V((R*.98,0,h))],.013,tuple(k),1.1,8)
    for i,(x,y,zz,r,c) in enumerate(((-.10,-.08,.13,.080,1),(.09,-.09,.13,.078,2),(.0,.10,.13,.085,0),(-.01,-.02,.235,.074,4),(.13,.06,.16,.066,3))):yarnball(x,y,zz,r,YARN[c],60+i)
    for s in(-1,1):a=V((.0+s*.05,-.02,.20));b=V((s*-.13,-.10,.50));tube([a,b],[.0045,.0055],lin('caa06a'),1.1,6);dm(tuple(b),.011,tuple((b-a).normalized()),lin('b0483c'),h=1.)
    tube([V((.12,-.14,.20)),V((.20,-.20,.19)),V((.25,-.25,.02)),V((.33,-.30,.006)),V((.42,-.24,.006)),V((.50,-.33,.006)),V((.57,-.30,.006))],.005,lin(YARN[2]),.6,6);yarnball(.62,-.30,0,.055,YARN[2],70)
    thing(name,u,v,z);cbox(name,u,v,.5,.5,.3,z)
def spinwheel(name,u,v,z=None,ang=0.):
    """纺车：斜木座、三条腿、大轮、线轴、纺杆上一团白羊毛、踏板"""
    k=np.array(lin('9c7046'));dk=tuple(k*.86)
    b=len(H.v);box((.74,.13,.045),(0,0,0),axis=0,col=k,bev=.010,kind=1.1);rot=-.22
    for i in range(b,len(H.v)):X,Y,Z=H.v[i];H.v[i]=(X*math.cos(rot)+Z*math.sin(rot),Y,-X*math.sin(rot)+Z*math.cos(rot)+.42)
    top=lambda x:.42+x*math.tan(.22)
    for x,y,X,Y in((-.27,0,-.40,0),(.27,-.045,.36,-.16),(.27,.045,.36,.16)):n0=(x,y,top(x));tube([V(n0),V(((x+X)/2,(y+Y)/2,top(x)*.55)),V(((x*.3+X*.7),(y*.3+Y*.7),top(x)*.3)),V((X,Y,0))],[.019,.025,.018,.015],dk,1.1,10)
    cx,cz,R=.17,.80,.27
    for s in(-1,1):tube([V((.17,s*.055,top(.17))),V((.17,s*.058,.62)),V((.17,s*.055,cz+.03))],[.019,.014,.018],tuple(k),1.1,10);dm((.17,s*.055,cz+.03),.022,(0,0,1),tuple(k),h=.9,kind=1.1)
    for r,t,w_ in((R,.022,1.),(R-.024,.014,.85)):
        rg=[[V((cx+(r+a)*math.cos(g),y,cz+(r+a)*math.sin(g))) for a,y in((-.010,-t),(.010,-t),(.014,0),(.010,t),(-.010,t))] for g in np.linspace(0,2*pi,41)];H.loft(rg,[[(0,0,0)]*5]*41,True,False,vary(tuple(k*w_),.02),1.1)
    for i in range(12):g=2*pi*i/12;c_,s_=math.cos(g),math.sin(g);tube([V((cx+a*c_,0,cz+a*s_)) for a in(.03,.08,.12,.17,.215,.25)],[.008,.014,.008,.013,.008,.009],dk,1.1,8)
    b=len(H.v);lathe((0,0,0),[(0,-.04),(.03,-.036),(.036,0),(.03,.036),(0,.04)],tuple(k),1.1,18)
    for i in range(b,len(H.v)):X,Y,Z=H.v[i];H.v[i]=(cx+X,Z,cz+Y)
    tube([V((cx,-.085,cz)),V((cx,.085,cz))],.007,IR,.1,7)
    for s in(-1,1):tube([V((-.20,s*.055,top(-.20)+.02)),V((-.20,s*.055,.60))],[.013,.012],tuple(k),1.1,8);dm((-.20,s*.055,.60),.016,(0,0,1),tuple(k),h=.9,kind=1.1)
    b=len(H.v);lathe((0,0,0),[(.008,-.075),(.030,-.072),(.030,-.060),(.018,-.056),(.024,-.02),(.024,.02),(.018,.050),(.030,.054),(.030,.064),(.008,.07)],lin('e9dcc2'),.6,16)
    for i in range(b,len(H.v)):X,Y,Z=H.v[i];H.v[i]=(-.20+X,Z,.575+Y)
    for s in(-1,1):tube([V((cx,0,cz+s*(R+.018))),V((-.20,0,.575+s*.032))],.0024,lin('e9dcc2'),.6,4) # 传动的线
    tube([V((-.30,.0,top(-.30))),V((-.33,.02,.72)),V((-.34,.02,1.10))],[.012,.010,.007],tuple(k),1.1,8);q=np.random.default_rng(4)
    for i in range(30):a=q.uniform(0,6.28);t=q.random();r=.062*math.sin(pi*(.12+.8*t));ell((-.335+r*math.cos(a),.02+r*math.sin(a),.80+.24*t),(.036,.036,.040),tuple(np.array(lin('f1e9d9'))*q.uniform(.97,1.03)),9)
    for zz in(.86,.96):tube([V((-.335+.085*math.cos(t),.02+.085*math.sin(t),zz+.01*math.sin(t))) for t in np.linspace(0,2*pi,17)],.0055,lin('b0483c'),.6,6)
    tube([V((-.31,-.06,.84)),V((-.26,-.05,.70)),V((-.205,-.075,.58))],[.006,.0028,.002],lin('f1e9d9'),.6,5)
    b=len(H.v);box((.30,.16,.018),(.05,-.02,.085),axis=0,col=k*.92,bev=.005,kind=1.1);rotx(b,.14,(0,0,.085));tube([V((.17,-.085,.10)),V((.175,-.08,.50)),V((.17,-.080,cz-.04))],.006,tuple(k*.9),1.1,6)
    thing(name,u,v,z,ang);cbox(name,u,v,.85,.4,1.05,z)
# ---------- 11061 养鸡的一家 ----------
HC={'eee0ca':('cdb3a0','f1e6d4','fffaf0')}
def _cols(c):
    """一种毛色的暗、中、亮"""
    b=np.array(lin(c));return (tuple(b*np.array((.58,.50,.52))),tuple(b),tuple(np.minimum(1,b*1.18+.035)))
def _hen(c,c2,tail):
    A=_cols(c);B2=_cols(c2);T=_cols(tail);P=[(0,.165,.275),(0,.125,.255),(0,.055,.220),(0,-.030,.208),(0,-.095,.232),(0,-.130,.272),(0,-.143,.305)];R_=[(.018,.030),(.060,.072),(.096,.102),(.106,.106),(.084,.094),(.055,.060),(.040,.040)]
    smf(P,R_,A,22,dict(n=170,flow=lambda p:(0,1,-.35 if p[1]<-.06 else -.10),L=.044,W=.030,seed=4,blunt=.75,lift=.006,jit=.10))
    for i,(a,L) in enumerate(((-.50,.13),(-.25,.16),(0,.17),(.25,.16),(.50,.13))):
        b=len(H.v);tube([V((.25*a*.1,.13,.27)),V((a*.07,.185,.31+.02*(2-abs(i-2)))),V((a*.13,.215,.27+L*.75)),V((a*.15,.19,.27+L))],[.020,.030,.027,.006],T[1],.6,10,None,.5);tone(b,*T,.26,.42)
    for s in(-1,1):
        PW=[(s*.082,-.085,.245),(s*.108,-.02,.235),(s*.103,.06,.225),(s*.070,.135,.235)];RW=[(.014,.030),(.020,.062),(.018,.055),(.005,.012)];smf(PW,RW,B2,14,dict(n=34,flow=(0,1,-.12),L=.040,W=.030,seed=6+s,blunt=.8,lift=.006,jit=.06,keep=lambda p:p[0]*s>.085))
        for j in range(5): # 翅膀后半的长羽毛，一片压一片
            b=len(H.v);z=.262-.020*j;tube([V((s*(.122-.002*j),.005+.012*j,z)),V((s*(.118-.003*j),.070+.008*j,z-.004)),V((s*(.094-.004*j),.150-.010*j,z+.002))],[.008,.0125,.003],B2[1],.6,8,None,.5);tone(b,B2[0],B2[1],B2[2],z-.014,z+.010)
        x=s*.040;tube([V((x,.01,.135)),V((x,.0,.085)),V((x,.012,.018))],[.022,.0095,.0085],lin('e0a04a'),.6,8);P2=[(x,.008,.150),(x,.008,.128),(x,.006,.098)];smf(P2,[(.030,.032),(.030,.032),(.014,.014)],A,12,dict(n=14,flow=(0,.2,-1),L=.034,W=.022,seed=9,blunt=.5,lift=.004))
        for a in(-.5,0,.5,pi):tube([V((x,.010,.012)),V((x+.045*math.sin(a),.010-.050*math.cos(a)*(1 if a<3 else .6),.006))],[.008,.004],lin('e0a04a'),.6,6)
def _henhead(c,ad=True):
    A=_cols(c);es=[((s*.027,-.037,.097),.017) for s in(-1,1)]+[((0,-.052,.085),.022)]
    smf([(0,.010,-.030),(0,-.004,.020),(0,-.016,.060),(0,-.022,.092),(0,-.024,.118)],[(.045,.045),(.036,.038),(.030,.033),(.030,.033),(.010,.012)],A,20,dict(n=70,flow=(0,.25,-1),L=.030,W=.017,seed=3,blunt=.35,lift=.004,jit=.10,skip=es))
    R=('8f2f34','d0493f','ee7a62')
    for i,(h,r_) in enumerate(((.016,.0065),(.022,.0078),(.019,.0075),(.012,.006))):smf([(0,-.052+.018*i,.112),(0,-.050+.019*i,.124),(0,-.045+.021*i,.122+h)],[(.0055,r_),(.0065,r_*1.15),(.002,.003)],R,10)
    b=len(H.v);tube([V((0,-.046,.088)),V((0,-.066,.085)),V((0,-.084,.074))],[.0125,.0090,.0012],lin('eab352'),.6,12);tone(b,'b9722c','eab352','fbd98a',.072,.098);tube([V((s*.0095,-.050-.003*k,.0825-.002*k)) for s,k in((-1,0),(0,8),(1,0))],.0011,lin('8a5226'),.6,5)
    for s in(-1,1):
        smf([(s*.009,-.050,.074),(s*.010,-.052,.060),(s*.009,-.050,.047)],[(.0055,.005),(.0078,.0075),(.004,.004)],R,9);b=len(H.v);ell((s*.026,-.036,.096),(.006,.0135,.0135),'d8695a',14);eye3((s*.0310,-.037,.0965),.0074,.0086,(s,-.42,.06),('5a2f1c','b8692c','f4bd58'),sx=s)
def hens(name,L):
    for i,(u,v,a,c,c2,t,z) in enumerate(L):
        _hen(c,c2,t);thing(f'hen_{i+1}',u,v,z,a);_henhead(c);ca,sa=math.cos(a),math.sin(a);oy=-.136;zz=YD if z is None else z;thing(f'peck_head_{i+1}',u-oy*sa,v+oy*ca,zz+.298,a)
def henhouse(name,u,v,z=None):
    """鸡舍：四条腿、斜屋顶铺旧瓦、圆拱小门、带横档的斜板、侧面一排下蛋的格子"""
    k=np.array(lin('a8805a'));q=np.random.default_rng(7);w,d,h0,h1,hp=1.20,.80,.42,1.02,1.42;g=lin('5f8f78')
    for sx in(-1,1):
        for sy in(-1,1):box((.065,.065,h1),(sx*(w/2-.03),sy*(d/2-.03),h1/2),axis=2,col=k*.82,bev=.008,kind=1.1)
    box((w,d,.03),(0,0,h0),axis=0,col=k*.9,bev=.004,kind=1.1);roof=lambda x:hp-(hp-h1)*abs(x)/(w/2);DX,DW,DH=-.22,.15,.36
    n=9
    for y in(-d/2,d/2):
        for i in range(n):
            x0,x1=-w/2+i*w/n+.002,-w/2+(i+1)*w/n-.002;rg=[]
            for x in np.linspace(x0,x1,5):
                zb=h0
                if y<0 and abs(x-DX)<DW:zb=h0+DH-DW+math.sqrt(DW*DW-(x-DX)**2)
                rg.append([V((x,y-.011,zb)),V((x,y+.011,zb)),V((x,y+.011,roof(x)-.03)),V((x,y-.011,roof(x)-.03))])
            H.loft(rg,[[(0,0,0)]*4]*5,True,True,vary(tuple(k*q.uniform(.94,1.06)),.03),1.1)
    for s in(-1,1):
        for i in range(4):box((.022,d-.02,(h1-h0)/4-.004),(s*w/2,0,h0+(i+.5)*(h1-h0)/4),axis=1,col=k*q.uniform(.94,1.06),bev=.004,kind=1.1,va=.03)
    tube([V((DX+(DW+.016)*math.cos(t),-d/2-.016,h0+DH-DW+(DW+.016)*math.sin(t))) for t in np.linspace(0,pi,15)],.014,g,.6,7);[box((.028,.022,DH-DW),(DX+s*(DW+.016),-d/2-.014,h0+(DH-DW)/2),axis=2,col=g,bev=.004,kind=.6) for s in(-1,1)]
    box((w-.06,d-.06,.05),(0,0,h0+.035),axis=0,col=lin('d3b063'),bev=.01,kind=1.1);[tube([V((DX+q.uniform(-.13,.13),-d/2+.04,h0+.05)),V((DX+q.uniform(-.14,.14),-d/2-.02-q.random()*.03,h0+.035))],.003,lin('dcbc68'),1.1,4) for _ in range(26)]
    box((.34,.02,.26),(.30,-d/2-.018,.76),axis=0,col=lin('efe6d2'),bev=.005,kind=.6);box((.27,.012,.19),(.30,-d/2-.026,.76),axis=0,col=lin('6a5a48'),bev=.003,kind=.6) # 透气窗：铁丝网
    for i in range(7):tube([V((.17+.0433*i,-d/2-.036,.665)),V((.17+.0433*i,-d/2-.036,.855))],.0022,lin('aab1b5'),.1,4)
    for i in range(5):tube([V((.165,-d/2-.038,.68+.04*i)),V((.435,-d/2-.038,.68+.04*i))],.0022,lin('aab1b5'),.1,4)
    a=math.atan2(hp-h1,w/2);L=math.hypot(hp-h1,w/2)+.14 # 屋顶：四排旧瓦
    for s in(-1,1):
        mx,mz=s*(w/4+.05),(h1+hp)/2-.02;box((L,d+.16,.022),(mx,0,mz+.0),rot=M.Rotation(s*a,3,'Y'),axis=1,col=k*.88,bev=.004,kind=1.1)
        for r in range(4):
            for j in range(6):t=-.02+(r+.5)*(L/4);px=s*(t*math.cos(a));pz=hp-t*math.sin(a)+.022+.012*(r%2)*0;box((L/4+.05,(d+.20)/6-.006,.018),(px,-(d+.20)/2+(j+.5)*(d+.20)/6,pz+.004),rot=M.Rotation(s*(a-.09),3,'Y'),axis=0,col=np.array(lin('b0664c'))*q.uniform(.90,1.10),bev=.005,kind=.3,va=.03)
    tube([V((0,-d/2-.10,hp+.030)),V((0,d/2+.10,hp+.030))],.035,lin('a95f47'),.3,10)
    b=len(H.v);RL=.78;box((.26,RL,.022),(0,-RL/2,0),axis=1,col=k,bev=.005,kind=1.1);[box((.25,.022,.020),(0,-.06-.11*i,.020),axis=0,col=k*.85,bev=.004,kind=1.1) for i in range(7)];rotx(b,math.asin((h0)/RL))
    for i in range(b,len(H.v)):X,Y,Z=H.v[i];H.v[i]=(X+DX,Y-d/2-.01,Z+h0+.005)
    for i in range(2): # 右边下蛋的格子
        y=-.20+.40*i;box((.30,.36,.022),(w/2+.16,y,h0+.06),axis=0,col=k*.9,bev=.004,kind=1.1);[box((.30,.020,.24),(w/2+.16,y+s*.18,h0+.18),axis=0,col=k*q.uniform(.95,1.05),bev=.004,kind=1.1) for s in(-1,1)];box((.020,.36,.14),(w/2+.31,y,h0+.13),axis=1,col=g,bev=.004,kind=.6)
        box((.27,.33,.07),(w/2+.155,y,h0+.095),axis=0,col=lin('d3b063'),bev=.018,kind=1.1);[ell((w/2+.13+.055*(e%2),y-.06+.05*e,h0+.145),(.023,.030,.022),('f0e4cf','e3c7a3','f3ead9')[e],12) for e in range(3-i)]
    b=len(H.v);box((.36,.80,.020),(.18,0,0),axis=1,col=g,bev=.005,kind=.6)
    for i in range(b,len(H.v)):X,Y,Z=H.v[i];c_,s_=math.cos(.95),math.sin(.95);H.v[i]=(w/2+.02+X*c_-Z*s_,Y,h0+.32+X*s_+Z*c_)
    thing(name,u,v,z);cbox(name,u+.1,v,1.5,.85,1.3,z)
def feeder(name,u,v):
    """木食槽，撒出来几粒玉米"""
    k=np.array(lin('94704c'));q=np.random.default_rng(3);[box((.62,.018,.13),(0,s*.065,.085),rot=M.Rotation(-s*.45,3,'X'),axis=0,col=k,bev=.004,kind=1.1) for s in(-1,1)];[box((.022,.22,.14),(s*.31,0,.07),axis=1,col=k*.88,bev=.005,kind=1.1) for s in(-1,1)];box((.58,.12,.02),(0,0,.092),axis=0,col=lin('d9a845'),bev=.005,kind=.3)
    for i in range(70):dm((q.uniform(-.28,.28),q.uniform(-.055,.055),.101),.0085,(q.normal(0,.3),q.normal(0,.3),1),tuple(np.array(lin('e3b24a'))*q.uniform(.9,1.08)),h=.6)
    for i in range(34):a=q.uniform(0,6.28);r=.2+.45*q.random()**.7;dm((1.1*r*math.cos(a),r*math.sin(a),.012),.0095,(0,0,1),tuple(np.array(lin('e3b24a'))*q.uniform(.9,1.08)),h=.7)
    thing(name,u,v);cbox(name,u,v,.65,.24,.15)
# ---------- 11062 一个人和一只狗 ----------
D1=('a8683f','dca467','f3cd97');D2=('cdb0a0','f6eee0','fffdf8')   # 暗、中、亮
def dog(name,u,v,ang=0.):
    """坐着的大狗，焦糖色和奶白色，垂耳，红项圈。毛一束一束的，眼睛是琥珀色。头和尾巴单独一件，会动"""
    down=lambda p:(0,.35,-1);DK='7a4a30'
    smf([(0,.235,.075),(0,.205,.150),(0,.130,.245),(0,.035,.335),(0,-.045,.410),(0,-.075,.480)],[(.060,.060),(.128,.115),(.140,.135),(.122,.128),(.100,.110),(.078,.082)],D1,26,dict(n=300,flow=down,L=.072,W=.034,seed=2,lift=.009,keep=lambda p:p[1]>-.075 or abs(p[0])>.085))
    smf([(0,-.045,.190),(0,-.075,.265),(0,-.118,.350),(0,-.140,.420),(0,-.125,.485)],[(.055,.030),(.082,.055),(.092,.062),(.078,.060),(.052,.045)],D2,20,dict(n=95,flow=lambda p:(p[0]*1.5,-.35,-1),L=.078,W=.034,seed=3,lift=.014,keep=lambda p:p[1]<-.06)) # 胸口的白毛
    for s in(-1,1):
        ell3((s*.118,.100,.125),(.062,.128,.118),D1,18,tilt=.25);fur([(s*.118,.215,.095),(s*.118,.100,.125),(s*.118,-.015,.140)],[(.030,.050),(.062,.116),(.030,.055)],56,lambda p:(0,.6,-1),.064,.032,*D1,seed=5+s,lift=.008,keep=lambda p:p[0]*s>.10 and p[2]>.05)
        smf([(s*.128,.02,.045),(s*.135,-.055,.038),(s*.135,-.125,.032)],[(.040,.040),(.042,.036),(.036,.026)],D2,16,dict(n=12,flow=(0,.8,-.5),L=.034,W=.022,seed=8,lift=.005,keep=lambda p:p[1]>-.07))
        smf([(s*.052,-.005,.430),(s*.066,-.035,.375),(s*.072,-.055,.330),(s*.076,-.088,.220),(s*.072,-.100,.110),(s*.072,-.102,.045)],[(.004,.006),(.040,.050),(.048,.060),(.040,.046),(.033,.036),(.034,.036)],D1,18,dict(n=46,flow=(0,.30,-1),L=.050,W=.026,seed=11+s,lift=.006,keep=lambda p:p[2]>.13 and p[0]*s>.05))
        smf([(s*.072,-.100,.125),(s*.072,-.101,.085),(s*.072,-.102,.045)],[(.0342,.037),(.0352,.0378),(.0352,.037)],D2,18);fur([(s*.072,-.100,.120),(s*.072,-.100,.145)],[(.033,.036)]*2,16,(0,0,1),.034,.020,*D2,seed=14,lift=.005);ell3((s*.072,-.118,.030),(.040,.055,.030),D2,18)
        for px,py in((s*.072,-.168),(s*.135,-.158)):[tube([V((px+t*.015,py+.006,.042)),V((px+t*.016,py-.002,.030)),V((px+t*.016,py-.002,.014))],[.0008,.0021,.0010],lin('a5765a'),.6,5) for t in(-1,1)]
    smf([(0,-.060,.450),(0,-.078,.500),(0,-.088,.555)],[(.086,.090),(.080,.084),(.070,.072)],D1,24,dict(n=60,flow=down,L=.050,W=.028,seed=17,lift=.007,keep=lambda p:p[1]>-.11));smf([(0,-.100,.455),(0,-.112,.500),(0,-.118,.550)],[(.060,.056),(.056,.054),(.050,.046)],D2,20,dict(n=30,flow=(0,-.2,-1),L=.050,W=.028,seed=18,lift=.008,keep=lambda p:p[1]<-.12))
    b=len(H.v);R=[V((.099*math.cos(t),-.092+.111*math.sin(t),.455+.020*math.sin(t))) for t in np.linspace(0,2*pi,41)];tube(R,.0165,lin('b0483c'),.6,10);tone(b,'7d2c30','bf4a3e','e0705a',.428,.488);b=V((0,-.221,.412));dm(tuple(b),.020,(0,-1,.1),lin('e0b25a'),h=.25,kind=.1);tube([V((.016*math.cos(t),-.226,.412+.016*math.sin(t))) for t in np.linspace(0,2*pi,21)],.0022,lin('f6d78e'),.1,6)
    thing(name,u,v,None,ang);cbox(name,u,v,.36,.6,.75);ca,sa=math.cos(ang),math.sin(ang);at_=lambda y:(u-y*sa,v+y*ca)
    HP=[(0,.055,.120),(0,.020,.135),(0,-.045,.135),(0,-.110,.130),(0,-.146,.126)];HR=[(.050,.048),(.092,.086),(.108,.100),(.088,.080),(.040,.040)]
    face=[((s*.050,-.135,.155),.040) for s in(-1,1)]+[((0,-.17,.11),.070),((0,-.13,.20),.030)]
    smf(HP,HR,D1,28,dict(n=120,flow=lambda p:(p[0]*3,1,-.15-2.2*abs(p[0])*(p[2]<.13)),L=.046,W=.024,seed=21,lift=.007,jit=.14,skip=face))
    smf([(0,-.090,.112),(0,-.150,.103),(0,-.198,.100),(0,-.222,.104)],[(.066,.058),(.055,.047),(.043,.037),(.020,.020)],D2,22) # 嘴
    for s in(-1,1):
        ell3((s*.022,-.196,.092),(.028,.034,.024),D2,14) # 两边的嘴肉
        fur([(s*.060,-.085,.085),(s*.078,-.060,.080)],[(.020,.030)]*2,16,(s*.8,.5,-1),.052,.026,*D2,seed=23+s,lift=.006,keep=lambda p:p[0]*s>.055) # 腮边的长毛
    b=len(H.v);sm([(0,-.005,.238),(0,-.070,.233),(0,-.118,.196),(0,-.150,.146)],[(.003,.003),(.019,.010),(.021,.010),(.020,.010)],D2[1],14);tone(b,'e6d3c2','faf2e6','ffffff',.15,.24);fur([(0,-.025,.222),(0,-.075,.222),(0,-.115,.190)],[(.014,.014),(.020,.016),(.018,.014)],12,(0,1,.5),.032,.018,*D2,seed=29,lift=.006,keep=lambda p:p[2]>.19)
    b=len(H.v);ell((0,-.226,.124),(.0215,.016,.0150),'3a3036',18);tone(b,'2a2026','3d3036','6d5a60',.112,.140);dm((-.006,-.239,.131),.0045,(0,-1,.7),lin('ffffff'),h=.3)
    LN=lin('6b4338');tube([V((0,-.234,.110)),V((0,-.231,.090))],.0015,LN,.6,6);[tube([V((0,-.231,.090)),V((s*.016,-.226,.080)),V((s*.032,-.212,.080)),V((s*.046,-.190,.090))],[.0014,.0019,.0017,.0006],LN,.6,6) for s in(-1,1)];b=len(H.v);sm([(0,-.214,.074),(0,-.224,.056),(0,-.222,.040)],[(.013,.005),(.015,.0055),(.008,.004)],'ec8f86',20);tone(b,'f2a79b','ec8f86','c9625f',.040,.078)
    for s in(-1,1):
        ell3((s*.050,-.122,.156),(.030,.020,.030),D1,16);eye3((s*.0525,-.1405,.1555),.0158,.0190,(s*.40,-1,.08),('4a2a20','96572c','f0b45c'),sx=s);b=len(H.v);sm([(s*.036,-.136,.194),(s*.048,-.134,.1945),(s*.060,-.126,.188)],[(.002,.002),(.0065,.0036),(.002,.002)],D1[2],10);tone(b,D1[1],D1[2],D2[1],.17,.20) # 眉毛的白点
        E_=('8a5232','bd7d45','dca467');smf([(s*.066,-.018,.214),(s*.108,-.030,.196),(s*.130,-.044,.136),(s*.126,-.052,.076),(s*.114,-.054,.044)],[(.018,.022),(.036,.016),(.044,.016),(.034,.014),(.006,.006)],E_,18,dict(n=44,flow=(s*.15,-.05,-1),L=.050,W=.024,seed=31+s,lift=.005,jit=.10))
    x,y=at_(-.085);thing('nod_dog_head',x,y,YD+.490,ang)
    TP=[(0,0,0),(.045,.085,-.012),(.130,.140,-.014),(.215,.130,-.006),(.262,.085,.006)];TR=[(.030,.030),(.038,.038),(.044,.042),(.036,.034),(.008,.008)]
    def tf_(p):
        k=int(np.argmin([math.dist(p[:2],t[:2]) for t in TP]));a,b=TP[max(k-1,0)],TP[min(k+1,4)];return (b[0]-a[0],b[1]-a[1],.02)
    fk=lambda p:(lambda d:tuple(np.array(d)/np.linalg.norm(d)))(tf_(p))
    b=len(H.v);sm(TP,TR,D1[1],18);tone(b,*D1,-.05,.05);fur(TP,TR,60,fk,.066,.032,*D1,seed=41,lift=.009,z0=-.06,z1=.05,keep=lambda p:p[0]<.19);TQ=[(.195,.136,-.006),(.240,.108,.002),(.282,.060,.010)];TS=[(.040,.038),(.031,.030),(.004,.004)];b=len(H.v);sm(TQ,TS,D2[1],14);tone(b,*D2,-.05,.05);fur(TQ,TS,26,fk,.060,.028,*D2,seed=42,lift=.008,z0=-.06,z1=.05);x,y=at_(.225);thing('wag_dog_tail',x,y,YD+.062,ang)
def doghouse(name,u,v,c='a8583f'):
    """狗屋：木板墙、圆拱门、铺干草，屋顶漆成跟门一样的砖红色，门上一块骨头牌"""
    k=np.array(lin('b58d60'));q=np.random.default_rng(5);w,d,h1,hp=.92,1.0,.62,.98;roof=lambda x:hp-(hp-h1)*abs(x)/(w/2);DW,DH=.215,.53;r=np.array(lin(c))
    for y in(-d/2,d/2):
        for i in range(8):
            x0,x1=-w/2+i*w/8+.002,-w/2+(i+1)*w/8-.002;rg=[]
            for x in np.linspace(x0,x1,6):
                zb=.05+(DH-DW+math.sqrt(DW*DW-x*x) if y<0 and abs(x)<DW else 0);rg.append([V((x,y-.012,zb)),V((x,y+.012,zb)),V((x,y+.012,roof(x)-.02)),V((x,y-.012,roof(x)-.02))])
            H.loft(rg,[[(0,0,0)]*4]*6,True,True,vary(tuple(k*q.uniform(.94,1.06)),.03),1.1)
    for s in(-1,1):
        for i in range(4):box((.024,d-.02,h1/4-.004),(s*w/2,0,.05+(i+.5)*(h1-.05)/4),axis=1,col=k*q.uniform(.94,1.06),bev=.004,kind=1.1,va=.03)
        box((.05,.05,h1),(s*(w/2-.01),-d/2-.008,h1/2),axis=2,col=k*.84,bev=.007,kind=1.1)
    box((w,d,.05),(0,0,.035),axis=0,col=k*.85,bev=.006,kind=1.1);box((w-.08,d-.08,.05),(0,0,.085),axis=0,col=lin('d3b063'),bev=.014,kind=1.1);[tube([V((q.uniform(-.17,.17),-d/2+.10*q.random(),.11)),V((q.uniform(-.20,.20),-d/2-.03-.07*q.random(),.075*q.random()+.01))],.0032,lin('dcbc68'),1.1,4) for _ in range(40)]
    tube([V(((DW+.018)*math.cos(t),-d/2-.018,.05+DH-DW+(DW+.018)*math.sin(t))) for t in np.linspace(0,pi,17)],.016,tuple(r),.6,7);[box((.032,.024,DH-DW),(s*(DW+.018),-d/2-.016,.05+(DH-DW)/2),axis=2,col=r,bev=.004,kind=.6) for s in(-1,1)]
    a=math.atan2(hp-h1,w/2);L=math.hypot(hp-h1,w/2)+.12
    for s in(-1,1):
        for j in range(4):t=(j+.5)*L/4;box((L/4+.03,d+.20,.022),(s*t*math.cos(a),0,hp-t*math.sin(a)+.018),rot=M.Rotation(s*(a-.10),3,'Y'),axis=1,col=r*q.uniform(.93,1.06),bev=.006,kind=.6,va=.03)
    box((.09,d+.22,.03),(0,0,hp+.035),axis=1,col=r*.92,bev=.008,kind=.6)
    y=-d/2-.030;box((.20,.014,.045),(0,y,.79),axis=0,col=lin('f0e7d3'),bev=.012,kind=.6);[dm((sx*.10,y-.002,.79+sz*.021),.027,(0,-1,0),lin('f0e7d3'),h=.35) for sx in(-1,1) for sz in(-1,1)]
    thing(name,u,v);cbox(name,u,v,w,d,1.)
def bowls(name,u,v):
    """两只一样的陶碗：一碗饭，一碗水"""
    for x,c,f in((-.17,'7d97a6','d9b98a'),(.17,'7d97a6','8fb9c6')):
        lathe((x,0,0),[(0,.002),(.098,.002),(.108,.012),(.100,.066),(.104,.074),(.096,.078),(.088,.070),(.084,.040)],lin(c),.6,30);lathe((x,0,0),[(.1045,.052),(.1035,.062)],lin('efe9dc'),.6,30);disc(x,0,.056,.088,lin(f),.6,28)
    q=np.random.default_rng(2);[ell((-.17+.055*math.cos(a)*r,.055*math.sin(a)*r,.060),(.018,.016,.011),('c98f5a','e3c48f','b0764a','8fa868')[i%4],9) for i,(a,r) in enumerate((q.uniform(0,6.28),q.uniform(.1,1.2)) for _ in range(18))]
    thing(name,u,v)
def leash(name,u,z):
    """墙上木钩挂着牵绳和一只旧皮球网"""
    box((.34,.024,.09),(0,-.012,0),axis=0,col=lin('97704a'),bev=.008,kind=1.1);[tube([V((x,-.02,0)),V((x,-.085,.008)),V((x,-.095,.030))],[.010,.009,.010],lin('7d5c3c'),1.1,8) for x in(-.10,.10)]
    r=lin('b0483c')
    for j in range(3):tube([V((-.10+.075*math.sin(t)*(1+.12*j),-.060-.010*j,.012-.20*(1+.10*j)*(1-math.cos(t))/2)) for t in np.linspace(0,2*pi,21)],.0085,r,.6,6)
    tube([V((-.10,-.075,.01)),V((-.06,-.085,-.20)),V((-.075,-.08,-.36))],.0085,r,.6,6);tube([V((-.075,-.08,-.36)),V((-.075,-.08,-.41))],.007,lin('b9a05a'),.1,7);tube([V((-.075+.016*math.cos(t),-.08,-.425+.018*math.sin(t))) for t in np.linspace(0,2*pi,13)],.004,lin('b9a05a'),.1,6)
    thing(name,u,0,z)
def ball(name,u,v,R=.075):
    ell((0,0,R),(R,R,R),'d9a845',20);tube([V((R*1.0*math.cos(t),R*1.0*math.sin(t)*.35,R+R*1.0*math.sin(t)*.937)) for t in np.linspace(0,2*pi,25)],.006,lin('efe6d2'),.6,6);thing(name,u,v)
# ---------- 11064 揉面的人 ----------
def loaf(x,y,z,L,R,a,sd,kind='long'):
    """面包：烤得金黄，刀口翻起来露出浅色"""
    q=np.random.default_rng(sd);c=np.array(lin(('c98a48','d39a55','b97a3e')[sd%3]));b=len(H.v)
    if kind=='long':
        sm([(-L/2,0,R*.55),(-L*.42,0,R*.72),(-L*.2,0,R*.85),(0,0,R*.9),(L*.2,0,R*.85),(L*.42,0,R*.72),(L/2,0,R*.55)],[(.006,.006),(R*.72,R*.62),(R*.98,R*.84),(R,R*.88),(R*.98,R*.84),(R*.72,R*.62),(.006,.006)],tuple(c),18,.4);m=max(3,int(L/.075))
        for i in range(m):t=-L*.36+i*L*.72/(m-1);sm([(t-.030,-R*.50,R*1.52),(t,0,R*1.765),(t+.030,R*.50,R*1.52)],[(.004,.003),(.016,.008),(.004,.003)],'eed2a0',8,.4)
    else:
        lathe((0,0,0),[(0,.0),(R*.80,.0),(R*.97,R*.20),(R,R*.34),(R*.90,R*.56),(R*.66,R*.74),(R*.34,R*.83),(.001,R*.85)],tuple(c),.4,30)
        for s in(-1,1):
            for o in(-.22,.22):P=[(t*R*.62,o*R,R*(.86-.34*(t*.62)**2*1.1-.05)) for t in np.linspace(-1,1,7)];P=P if s>0 else [(y_,x_,z_) for x_,y_,z_ in P];sm(P,[(.004,.003)]+[(R*.085,R*.045)]*5+[(.004,.003)],'f0d6a8',8,.4,2)
        for i in range(36):g=q.uniform(0,6.28);r=R*.55*math.sqrt(q.random());dm((r*math.cos(g),r*math.sin(g),R*(.845-.30*(r/R)**2)),q.uniform(.004,.008),(0,0,1),lin('faf3e4'),h=.3)
    for i in range(b,len(H.v)):X,Y,Z=H.v[i];H.v[i]=(x+X*math.cos(a)-Y*math.sin(a),y+X*math.sin(a)+Y*math.cos(a),z+Z)
def breadtable(name,u,v,z=None):
    """窗边一张窄桌，铺布，放刚出炉的面包；下层两只盖着布发酵的藤篮"""
    k=np.array(lin('a07a52'));q=np.random.default_rng(12);W,D,h=1.25,.46,.78;z=YD if z is None else z
    for i in range(3):box((W,D/3-.004,.032),(0,-D/2+(i+.5)*D/3,h-.016),axis=0,col=k*q.uniform(.94,1.06),bev=.006,kind=1.1,va=.03)
    for s in(-1,1):box((W-.12,.024,.08),(0,s*(D/2-.045),h-.075),axis=0,col=k*.88,bev=.005,kind=1.1);[box((.055,.055,h-.03),(x*(W/2-.06),s*(D/2-.05),(h-.03)/2),axis=2,col=k*.9,bev=.008,kind=1.1) for x in(-1,1)]
    for i in range(3):box((W-.10,D/3-.02,.022),(0,-D/2+(i+.5)*D/3,.24),axis=0,col=k*q.uniform(.90,1.0),bev=.004,kind=1.1)
    # 桌布：白底蓝条，前面垂下来一截
    cl=lin('f3ecdd');n=15;X=np.linspace(-.40,.40,n);rows=[(D/2-.03,h+.004),(0,h+.005),(-D/2-.006,h+.005),(-D/2-.016,h-.03),(-D/2-.018,h-.12),(-D/2-.016,h-.20)];P=[];F=[]
    for j,(y,zz) in enumerate(rows):
        for x in X:P.append(V((x,y-(.012*math.sin(x*23)*(j-2)/3 if j>2 else 0),zz)))
    cloth([P[j*n:(j+1)*n] for j in range(6)],cl)
    for zz in(-.155,-.172):tube([V((x,-D/2-.021-.012*math.sin(x*23)*.85,h+zz)) for x in np.linspace(-.398,.398,24)],.0045,lin('6f8a96'),.6,5)
    loaf(-.22,.03,h+.008,.0,.135,.3,1,'r');loaf(.09,.07,h+.008,.0,.115,1.1,2,'r');loaf(.20,-.10,h+.008,.40,.050,.25,3);loaf(.19,-.10,h+.095,.38,.046,-.12,4);loaf(-.03,-.13,h+.008,.24,.045,.1,5)
    for x in(-.30,.28): # 发酵篮
        for r in range(6):s_=.84+.16*r/5;R=[V((x+.20*s_*math.cos(t),.15*s_*math.sin(t),.258+.019*r)) for t in np.linspace(0,2*pi,25)];tube(R,.0105,tuple(np.array(lin('c29a62'))*q.uniform(.92,1.06)),1.1,6)
        ell((x,0,.36),(.185,.138,.075),'f4eee1',20);tube([V((x+.19*math.cos(t),.143*math.sin(t),.372)) for t in np.linspace(0,2*pi,25)],.006,lin('6f8a96'),.6,5)
    thing(name,u,v,z);cbox(name,u,v,W,D,h,z)
def floursacks(name,u,v):
    """两袋面粉，一袋开了口，卷着边，插一只木铲"""
    for x,y,s,op,a in((-.20,.0,1.,True,.1),(.22,.04,.92,False,-.2)):
        c=lin('e9ddc3');h=.56*s;n=22;rg=[];prof=((.0,.17),(.03,.205),(.16,.215),(.32,.205),(.44,.185),(.52,.165),(.56,.170)) if op else ((.0,.17),(.03,.205),(.18,.22),(.34,.205),(.44,.15),(.49,.055),(.52,.050),(.58,.10))
        for zz,r in prof:rg.append([V((x+r*s*(1+.05*math.cos(4*t+zz*9)+.02*math.sin(7*t))*math.cos(t+a),y+r*s*.80*(1+.05*math.cos(4*t+zz*9))*math.sin(t+a),zz*s)) for t in np.linspace(0,2*pi,n+1)[:-1]])
        H.loft(rg,[[(0,0,0)]*n]*len(rg),True,True,vary(c,.02),.6)
        if op:
            tube([V((x+.172*math.cos(t),y+.138*math.sin(t),.56+.008*math.sin(5*t))) for t in np.linspace(0,2*pi,25)],.022,tuple(np.array(c)*1.03),.6,8);ell((x,y,.555),(.150,.118,.045),'fbf6ea',20);tube([V((x+.02,y+.01,.58)),V((x+.10,y+.05,.74))],[.011,.013],lin('b58657'),1.1,8);box((.10,.07,.012),(x-.02,y-.01,.585),rot=M.Rotation(.3,3,'Y'),axis=0,col=lin('b58657'),bev=.004,kind=1.1)
        else:tube([V((x+.056*math.cos(t),y+.047*math.sin(t),.505*s)) for t in np.linspace(0,2*pi,17)],.011,lin('b98d5a'),.6,7)
        f=y-.80*.213*s-.006 # 袋子上印一束麦
        for g,l in((-.35,.11),(0,.14),(.35,.11)):
            b_=V((x,f-.004,.15*s));d=V((math.sin(g),0,math.cos(g)));tube([b_,b_+d*l],.0032,lin('6f8a96'),.6,5)
            for j in range(4):
                for e in(-1,1):o=b_+d*(l*(.5+.16*j));tube([o,o+(d+V((e*math.cos(g),0,-e*math.sin(g)))*.6)*.018],[.0055,.0015],lin('6f8a96'),.6,5)
    thing(name,u,v);cbox(name,u,v,.85,.4,.55)
def peel(name,u,v,z,L=1.75,t=.16):
    """烤炉用的长木铲，靠墙立着，头朝上"""
    k=lin('bb9160');b=len(H.v);tube([V((0,0,0)),V((0,0,L-.42))],[.018,.015],k,1.1,8);Q=[(.0,-.0),(.05,.015),(.125,.09),(.14,.20),(.135,.40),(.0,.43)];R=[(x,zz) for x,zz in Q]+[(-x,zz) for x,zz in Q[-2:0:-1]];H.loft([[V((x*f,y,L-.44+zz)) for x,zz in R] for y,f in((-.010,.97),(-.006,1),(.006,1),(.010,.97))],[[(0,0,0)]*len(R)]*4,True,True,vary(k,.02),1.1);rotx(b,-t);thing(name,u,v,z)
def boots(name,u,v):
    """两双胶鞋：大的墨绿，小的红；一把扫帚靠墙"""
    def one(x,y,s,c,a):
        b=len(H.v);k=np.array(lin(c));sm([(0,.03,.30),(0,.032,.20),(0,.030,.11),(0,.015,.060),(0,-.045,.048),(0,-.105,.040),(0,-.140,.034)],[(.058,.062),(.050,.054),(.046,.052),(.048,.056),(.050,.046),(.050,.040),(.022,.022)],tuple(k),16)
        ell((0,-.045,.010),(.053,.118,.012),tuple(k*.55),16);ell((0,.045,.010),(.046,.055,.012),tuple(k*.55),14);tube([V((.060*math.cos(t),.03+.064*math.sin(t),.303)) for t in np.linspace(0,2*pi,19)],.007,tuple(k*.8),.6,6);disc(0,.03,.296,.054,tuple(k*.35),.6,16)
        for i in range(b,len(H.v)):X,Y,Z=H.v[i];X,Y=X*math.cos(a)-Y*math.sin(a),X*math.sin(a)+Y*math.cos(a);H.v[i]=(x+X*s,y+Y*s,Z*s)
    one(-.28,0,1.,'5b6f5a',.10);one(-.14,.02,1.,'5b6f5a',-.08);one(.04,.0,.66,'b8594a',.12);one(.13,-.02,.66,'b8594a',-.25)
    b=len(H.v);tube([V((0,0,.34)),V((0,0,1.30))],[.014,.012],lin('b58657'),1.1,8);q=np.random.default_rng(3)
    for i in range(90):x,y=q.uniform(-1,1),q.uniform(-1,1);tube([V((x*.018,y*.014,.40)),V((x*.05,y*.022,.22)),V((x*.125,y*.035,.0+.02*q.random()))],[.004,.0042,.003],tuple(np.array(lin('cfae66'))*q.uniform(.85,1.1)),1.1,4)
    for zz in(.37,.31,.255):tube([V(((.024+.10*(.40-zz)*2.2)*math.cos(t),.020*math.sin(t)+.0,zz)) for t in np.linspace(0,2*pi,15)],.0055,lin('b0483c'),.6,5)
    rotx(b,-.14)
    for i in range(b,len(H.v)):X,Y,Z=H.v[i];H.v[i]=(X+.38,Y,Z)
    thing(name,u,v)
# ---------- 11065 养护铁路的一家 ----------
def sleeperbench(name,u,v,z=None,L=1.5):
    """旧枕木做的长凳，底下两截锯短的钢轨"""
    k=np.array(lin('7d6450'));q=np.random.default_rng(4);z=YD if z is None else z
    box((L,.25,.115),(0,0,.395),axis=0,col=k,bev=.014,kind=1.1,va=.05);box((L,.075,.19),(0,.145,.66),rot=M.Rotation(-.10,3,'X'),axis=0,col=k*1.04,bev=.012,kind=1.1,va=.05)
    for x in(-L*.36,L*.36):
        box((.05,.05,.46),(x,.155,.50),rot=M.Rotation(-.10,3,'X'),axis=2,col=IR,bev=.006,kind=.1)
        S=[(-.065,0),(.065,0),(.065,.014),(.012,.034),(.010,.095),(.034,.108),(.034,.136),(-.034,.136),(-.034,.108),(-.010,.095),(-.012,.034),(-.065,.014)];g=lin('7c6a60') # 钢轨竖着锯，平放两层
        for zz in(0,.170):H.loft([[V((x+a*1.25,y,zz+b*1.25)) for a,b in S] for y in(-.16,.19)],[[(0,0,0)]*12]*2,True,True,vary(g,.02),.1);box((.082,.352,.008),(x,.015,zz+.168),axis=1,col=lin('b9c0c4'),bev=.002,kind=.1)
        for s in(-1,1):dm((x+s*.06,-.05,.4525),.020,(0,0,1),lin('59636a'),h=.4,kind=.1)
    thing(name,u,v,z);cbox(name,u,v,L,.36,.75,z)
def railclock(name,u,z,R=.215):
    """从旧车站换下来的圆钟，比火车快五分钟"""
    b=len(H.v);lathe((0,0,0),[(R-.02,0),(R+.012,.0),(R+.020,.035),(R+.012,.070),(R-.006,.078),(R-.014,.066)],lin('3f6b5b'),.6,44);disc(0,0,.060,R-.012,lin('f6efdf'),.6,44)
    for i in range(12):a=2*pi*i/12;L=.034 if i%3==0 else .018;c_,s_=math.sin(a),math.cos(a);tube([V(((R-.030)*c_,(R-.030)*s_,.062)),V(((R-.030-L)*c_,(R-.030-L)*s_,.062))],.0052 if i%3==0 else .0032,lin('33393d'),.6,5)
    for a,L,w_ in((2*pi*(3+.9)/12,.095,.0075),(2*pi*54/60,.150,.0055)):c_,s_=math.sin(a),math.cos(a);tube([V((-.025*c_,-.025*s_,.068)),V((L*c_,L*s_,.068))],[w_,w_*.5],lin('33393d'),.6,6)
    dm((0,0,.068),.011,(0,0,1),lin('b0483c'),h=.5)
    for i in range(b,len(H.v)):X,Y,Z=H.v[i];H.v[i]=(X,-Z-.012,Y)
    box((.10,.014,.10),(0,-.007,0),axis=0,col=IR,bev=.003,kind=.1);thing(name,u,0,z)
def flagholder(name,u,z):
    """墙上木插座，插着两面信号旗：红的卷着，绿的让孩子挥"""
    box((.30,.030,.13),(0,-.015,0),axis=0,col=lin('7d6450'),bev=.008,kind=1.1);[lathe((x,-.055,-.05),[(.0,0),(.022,0),(.022,.11),(.015,.11),(.015,.01)],lin('59636a'),.1,14) for x in(-.08,.08)]
    tube([V((-.08,-.055,-.03)),V((-.085,-.066,.52))],[.008,.007],lin('c9a473'),1.1,7);tube([V((.08,-.055,-.03)),V((.083,-.066,.55))],[.008,.007],lin('c9a473'),1.1,7)
    sm([(-.083,-.060,.20),(-.083,-.062,.26),(-.085,-.064,.42),(-.085,-.066,.49)],[(.012,.012),(.028,.024),(.024,.020),(.010,.010)],'b8493f',12);tube([V((-.083+.030*math.cos(t),-.062+.026*math.sin(t),.335+.02*math.sin(t))) for t in np.linspace(0,2*pi,13)],.004,lin('efe6d2'),.6,5);thing(name,u,0,z)
    n=12;m=7;P=[];F=[]
    for j in range(m):
        for i in range(n):x=i/(n-1);zz=j/(m-1);P.append(V((x*.34,-.030*math.sin(x*5.2+zz*.5)*x**.7,-zz*.24-.03*x)))
    cloth([P[j*n:(j+1)*n] for j in range(m)],'5f9a6a');thing('wave_flag',u+.083,-.066,z+.54)
def raillantern(name,u,z):
    """巡道用的手提灯，铁钩挂在墙上：一面红玻璃，一面绿玻璃"""
    k=lin('4a5358');tube([V((0,-.0,.20)),V((0,-.17,.20)),V((0,-.19,.225))],.009,IR,.1,8);box((.05,.012,.16),(0,-.006,.17),axis=2,col=IR,bev=.003,kind=.1)
    c=(0,-.165);lathe((*c,-.17),[(0,0),(.085,0),(.088,.012),(.078,.030),(.072,.034),(.072,.050)],k,.1,24);lathe((*c,-.12),[(.060,0),(.066,.05),(.060,.10)],lin('f0dfae'),.6,24);lathe((*c,-.02),[(.074,0),(.078,.012),(.060,.040),(.034,.060),(.034,.085),(.044,.090),(.040,.104),(0,.108)],k,.1,24)
    for a in(0,pi/2,pi,1.5*pi):x,y=.074*math.cos(a+.78),.074*math.sin(a+.78);tube([V((x,c[1]+y,-.13)),V((x,c[1]+y,-.02))],.005,k,.1,6)
    for s,g in((-1,'c9473d'),(1,'4f9a62')):b=len(H.v);dm((s*.072,c[1],-.07),.036,(s,0,0),lin(g),h=.45);tube([V((s*.078,c[1]+.040*math.cos(t),-.07+.040*math.sin(t))) for t in np.linspace(0,2*pi,19)],.006,k,.1,6)
    tube([V((-.075,c[1],-.0)),V((-.085,c[1],.10)),V((0,c[1],.205)),V((.085,c[1],.10)),V((.075,c[1],-.0))],.005,k,.1,6);thing(name,u,0,z)
def semaphore(name,u,v,z=None,h=2.9):
    """退下来的旧臂板信号机，立在院子里；火车快到的时候臂板会抬起来"""
    w=lin('f1ebdd');z=YD if z is None else z;box((.34,.34,.22),(0,0,.04),axis=0,col=lin('cbbd9c'),bev=.02,kind=.2);box((.115,.115,h),(0,0,h/2),axis=2,col=w,bev=.010,kind=1.1,va=.01);box((.122,.122,.42),(0,0,.36),axis=2,col=lin('3f474d'),bev=.008,kind=.6)
    lathe((0,0,h),[(.085,0),(.085,.02),(.045,.045),(.020,.06),(.032,.085),(.032,.105),(.018,.135),(.004,.19)],lin('b0483c'),.6,18)
    for i in range(8):tube([V((.055,.06,.75+.25*i)),V((.20,.06,.75+.25*i))],.009,IR,.1,7)
    for x in(.065,.20):tube([V((x,.06,.62)),V((x,.06,2.62))],.010,IR,.1,7)
    box((.10,.12,.17),(-.005,.115,h-.36),axis=2,col=lin('3f474d'),bev=.008,kind=.1);tube([V((.0,-.07,.55)),V((.0,-.075,h-.42))],.006,IR,.1,6);box((.05,.05,.26),(.0,-.085,.60),axis=2,col=IR,bev=.006,kind=.1);thing(name,u,v,z);cbox(name,u,v,.3,.3,h,z)
    R=lin('bf4a3f');Q=[(-.10,-.065),(.06,-.065),(.92,-.085),(.92,.085),(.06,.065),(-.10,.065)];H.loft([[V((a,y,b)) for a,b in Q] for y in(-.008,.008)],[[(0,0,0)]*6]*2,True,True,vary(R,.01),.6)
    for s in(-1,1):box((.075,.003,.152),(.76,s*.0095,0),axis=2,col=w,bev=.001,kind=.6)
    for x,c in((-.15,'c9473d'),(-.26,'4f9a62')):b=len(H.v);lathe((0,0,0),[(.048,-.010),(.060,-.010),(.060,.010),(.048,.010)],lin('3f474d'),.1,22);disc(0,0,.0,.050,lin(c),.6,20);disc(0,0,-.001,.050,lin(c),.6,20);rotx(b,pi/2);[H.v.__setitem__(i,(H.v[i][0]+x,H.v[i][1],H.v[i][2])) for i in range(b,len(H.v))]
    tube([V((0,-.014,0)),V((0,-.03,0))],.022,lin('b9a05a'),.1,10);thing('signal_arm',u,v-.085,z+h-.28)

# ---------- 正对着街往下走的石阶（11060） ----------
def frontstair(name,uc,w,plat,zl_,gz,tr=.30):
    """门前平台加正面往下的石阶：每一级一圈石块，上面铺石板，两边铁扶手"""
    q=np.random.default_rng(14);QT=CFG.get('静');_sc=(lambda q_:np.array(lin(QT['立面']))*(1+q_.normal(0,.010))) if QT else globals()['_sc'];n=max(2,math.ceil((zl_-gz)/.160));ri=(zl_-gz)/n;y=lambda k:-(plat+tr*k)
    for k in range(n):
        zt=zl_-ri*k;zb=zt-ri-(.25 if k==n-1 else .0);y1=y(k);h=zt-.065-zb
        if k==n-1:break
        y0_=y(k-1)+.02 if k else 0.   # 上一级底下的石头砌满一整层，露出来的一条上面盖石板
        for s in(-1,1): # 两边
            for v0_,v1_,zt_ in ((0.,y0_,zt),(y0_,y1,zt-.065)):
                a=v0_
                while a>v1_+.02:l=q.uniform(.30,.50);l=a-v1_ if a-v1_-l<.18 else l;box((.20,l-.008,zt_-zb-.007),(uc+s*(w/2-.10)+q.normal(0,.003),a-l/2,(zb+zt_)/2),axis=1,col=_sc(q),bev=.014,kind=.2,va=.02);a-=l
        x=uc-w/2+.2
        while x<uc+w/2-.22:l=q.uniform(.28,.48);l=uc+w/2-.2-x if uc+w/2-.2-x-l<.18 else l;box((l-.010,.20,h-.008),(x+l/2,y1+.10+q.normal(0,.003),(zb+zt-.065)/2),axis=0,col=_sc(q),bev=.018,kind=.2,va=.02);x+=l
        box((w-.06,-y1-.06,h),(uc,y1/2+.01,(zb+zt-.065)/2),axis=0,col=lin(QT['立面'] if QT else SW_['mortar']),bev=.002,kind=.21 if QT else .2)
    for k in range(n-1): # 石板
        zt=zl_-ri*k;a,b=(0,y(0)-.03) if k==0 else (y(k-1)+.02,y(k)-.03)
        for (c,d) in ([(a,a*.5+b*.5),(a*.5+b*.5,b)] if k==0 else [(a,b)]):
            if QT: # 踏面一级一整块，最亮；里侧一条柔暗
                c_=np.array(lin(QT['踏面']))*(1+q.normal(0,.006));box((w+.05,c-d-.003,.065),(uc,(c+d)/2,zt-.0325),axis=0,col=c_,bev=.012,kind=.2,va=0)
                if k:box((w+.03,.085,.004),(uc,a-.05-.0425,zt+.0005),axis=0,col=c_*.80,bev=0,kind=.2,va=0)
                continue
            m=uc+q.uniform(-.16,.16)
            for e,f in((uc-w/2-.025,m),(m,uc+w/2+.025)):box((f-e-.006,c-d-.006,.065),((e+f)/2,(c+d)/2,zt-.0325),axis=0,col=STO[3]*1.05*q.uniform(.96,1.03),bev=.014,kind=.2,va=.02)
    ye=y(n-2);CFG.setdefault('斜块',[]).append([(uc+s*w/2,v_,z_) for s in(-1,1) for v_,z_ in((y(0),zl_),(ye-tr,gz),(y(0),gz-.2),(ye-tr,gz-.2))]);CB_ITEMS.append((name,(uc-w/2,y(0),gz-.2,uc+w/2,0,zl_)));thing(name,0,0,0);tube=railkeep();ht=.92;zs=lambda k:zl_-ri*k
    for s in(-1,1):
        x=uc+s*(w/2-.07);P=[(-.07,0),(y(0)+.12,0),(y((n-2)/2)+.15,(n-2)/2),(ye+.13,n-2)]
        for v_,k in P:kk_=math.ceil(k-1e-6);zz=zs(kk_);tube([V((x,v_,zz-.02)),V((x,v_,zs(max(0,(-v_-plat)/tr+.55) if k else 0)+ht))],.0135,IR,.1,10);lathe((x,v_,zz),[(.0,.016),(.030,.014),(.034,.0)],IR,.1,14)
        for o,r_ in((0,.019),(-.44,.010)):
            L=[(-.05,zl_+ht+o),(y(0)+.16,zl_+ht+o),(ye+.10,zs((-(ye+.10)-plat)/tr+.55)+ht+o)];E_=[(ye+.0,L[-1][1]-.045),(ye-.02,L[-1][1]-.10),(ye+.02,L[-1][1]-.13),(ye+.05,L[-1][1]-.105)] if o==0 else [];tube([V((x,a_,b_)) for a_,b_ in L+E_],r_,IR,.1,10)
        CFG.setdefault('斜块',[]).append([(x+e,v_,z_) for e in(-.03,.03) for v_,z_ in((-.02,zl_),(y(0),zl_),(ye,zs(n-2)),(-.02,zl_+ht),(y(0),zl_+ht),(ye,zs(n-2)+ht))])
    thing('stair_rail',0,0,0);CFG.setdefault('台阶',{})[name]=dict(级数=n,每级高=round(ri,4),每级深=tr,平台=[uc-w/2,uc+w/2],伸出=plat,脚在=round(ye-tr,3),脚高=gz,正面=True);print('石阶',n,round(ri,3),ye-tr)

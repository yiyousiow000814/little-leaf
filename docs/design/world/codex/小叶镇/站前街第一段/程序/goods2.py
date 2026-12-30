# 其余九间。同 goods.py 的工具
import sys
WW=int(sys.argv[1]);s_=open('/tmp/k/goods.py').read();exec(s_[:s_.index("{17450:shop_flower")])
H_=[h for h in json.load(open('/tmp/k/twelve.json')) if h['编号']==WW][0];F1=H_['里面'][0];RM=F1['房间'][0]['范围'];WA=F1['房间'][0].get('护墙板')
hexs=[x[:6] for x in F1['地面'].split('#')[1:]]
def base_room():
    d=[x['中'] for x in F1['内门'] if abs(x['在']-RM[3]-.06)<.1]
    room(RM[0],RM[2],RM[3],lin(F1['墙色'][1:])*[1,.97,.92],lin(hexs[0]),lin(hexs[1]) if len(hexs)>1 else None,len(hexs)>1,lin(WA['颜色'][1:]) if WA else None,door=(d[0],) if d else None)
def tilt(ax,ang):
    ax=unit(np.array(ax,float));c,s=np.cos(ang),np.sin(ang);x,y,z=ax;K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]);return np.eye(3)+s*K+(1-c)*K@K
def rnd():return tilt(R.normal(size=3),R.uniform(0,pi))
def slab(x,y,z,w,d,h,col=OAK):bx((x,y,z-h/2),(w,d,h),col,.85,b=.010)
def table(x,y,w,d,h,col=OAK):
    slab(x,y,h,w,d,.05,col)
    for a in(-1,1):
        for b in(-1,1):bx((x+a*(w/2-.06),y+b*(d/2-.06),h/2-.03),(.06,.06,h-.05),col*.8,.65)
# ---- 果菜 ----
def fruit(kind,at,s=1.,small=False):
    at=np.array(at,float);n=10 if small else 20;v=R.uniform(.92,1.08);M=tilt((R.normal(),R.normal(),0.01),R.uniform(0,.7))
    if kind in('苹果','青苹果'):
        r=.040*s;c=(lin('c8553f') if kind=='苹果' else lin('a9bf52'))*v;c2=lin('e6b85a') if kind=='苹果' else lin('d3d67a');p=[(0,-r*.72),(r*.35,-r*.82),(r*.78,-r*.55),(r,0),(r*.92,r*.45),(r*.58,r*.80),(r*.22,r*.78),(0,r*.60)];rev(at,p,np.array([c2,c2,c,c,c,c*.95,c2*.9,c2*.6]),np.linspace(.45,1,8),n,tilt=M,gloss=.45);tubeg([at+M@[0,0,r*.6],at+M@[.004,0,r*1.15]],.0022,lin('5d4430'),.9,4)
    elif kind=='梨':
        r=.040*s;c=lin('cfc25a')*v;p=[(0,-r*.95),(r*.55,-r*.88),(r*.95,-r*.35),(r*.92,r*.15),(r*.62,r*.72),(r*.42,r*1.15),(r*.28,r*1.45),(0,r*1.52)];rev(at,p,np.array([c*.9,c,c,c*1.04,c*1.05,c*1.05,c,c*.8]),np.linspace(.5,1,8),n,tilt=tilt((R.normal(),R.normal(),.01),R.uniform(.3,1.5)),gloss=.3)
    elif kind in('橙','柠檬','番茄','李','桃','柚'):
        r,c,g={'橙':(.040,'e8963a',.35),'柠檬':(.032,'f0cf4a',.35),'番茄':(.038,'d05a40',.6),'李':(.026,'6d4568',.35),'桃':(.040,'eda27c',.1),'柚':(.062,'e9cf72',.3)}[kind];r*=s;c=lin(c)*v;k=1.32 if kind=='柠檬' else .84 if kind=='番茄' else .97
        m7=6 if small else 8;t=np.linspace(-pi/2,pi/2,m7);p=[(r*np.cos(a),r*k*np.sin(a)) for a in t];rev(at,p,c,np.linspace(.5,1,m7),n,wob=(lambda a,i:.05*np.cos(a*5)) if kind=='番茄' else None,tilt=M,gloss=g)
        if kind=='番茄':
            for k_ in range(5):a=k_*2*pi/5;lf(at+M@[0,0,r*.80],M@[np.cos(a),np.sin(a),.1],.024*s,.005,lin('5f8a3e'),.9,.3)
    elif kind=='包菜':
        c=lin('a9c47e')*v;ball(at,.075*s,c,.7,G,.86)
        for k_ in range(9):
            a=k_*2.39996;e=.15+.09*k_;o=np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)]);sd=unit(np.cross(o,[0,0,1.]));up=np.cross(sd,o);u=np.linspace(-1,1,7);P=np.array([[at+unit(o+sd*x*.75+up*y*.75)*(.079+.010*(x*x+max(y,0)**2)+.004*np.sin(x*9+k_))*s for x in u] for y in np.linspace(-.9,1,6)]);C=np.array([[lin('d4dea6') if abs(x)<.2 else c*(.8+.22*abs(x)) for x in u] for y in range(6)]).reshape(-1,3);tri(L,P.reshape(-1,3),grid(P),C,.8,np.tile(o,(42,1))*.6+unit(P.reshape(-1,3)-at)*.4)
    elif kind=='南瓜':
        r=.13*s;c=lin('d98236')*v;t=np.linspace(-pi/2,pi/2,11);rev(at+[0,0,r*.68],[(r*np.cos(a)+.012*(a>1),r*.70*np.sin(a)) for a in t],c,np.linspace(.35,1,11),60,wob=lambda a,i:-.10*abs(np.cos(a*5))**6*np.cos(t[i]),gloss=.2);tubeg([at+[0,0,r*1.32],at+[.01,0,r*1.55],at+[.035,.01,r*1.72]],[.018,.013,.015],lin('7d7a44'),.9,7)
    elif kind=='胡萝卜':
        M=rx(pi/2+R.uniform(-.1,.1))@np.eye(3);c=lin('e07b34')*v;p=[(0,-.10),(.006,-.095),(.012,-.03),(.017,.05),(.018,.075),(.010,.086),(0,.086)];rev(at,p,c,.85,10,tilt=rz(R.uniform(-.25,.25))@M)
        for k_ in range(7):lf(at+[0,-.0,.0]+np.array([R.normal(0,.005),.085,0]),(R.normal(0,.3),1,R.uniform(.1,.7)),R.uniform(.09,.15),.010,GN[1+k_%2],.8,.6)
    elif kind=='瓜':
        r=.085*s;c=lin('c9cf8c')*v;t=np.linspace(-pi/2,pi/2,9);rev(at+[0,0,r],[(r*np.cos(a),r*1.08*np.sin(a)) for a in t],c,np.linspace(.4,1,9),40,wob=lambda a,i:-.035*abs(np.cos(a*5))**8,tilt=tilt((1,0,0),R.uniform(-.5,.5)))
def bin_(x,w,y0,z0,kind,d=.62,rise=.26,col=OAK,s=1.):
    """斜着朝街的木箱，一箱一种，摆成排，上面再垒一层"""
    a=np.arctan2(rise,d);M=rx(a);o=np.array([x,y0,z0]);L_=np.hypot(d,rise)
    bx(o+M@[0,L_/2,-.01],(w-.012,L_,.018),col*.8,.5,M=M)
    for e in(-1,1):bx(o+M@[e*(w/2-.012),L_/2,.045],(.016,L_,.11),col,.8,M=M)
    for y in(.008,L_-.008):bx(o+M@[0,y,.045],(w-.008,.016,.11),col*1.04,.85,M=M)
    p={'苹果':.079,'青苹果':.079,'梨':.084,'橙':.079,'柠檬':.068,'番茄':.075,'李':.052,'桃':.080,'柚':.124,'包菜':.158,'胡萝卜':.040,'瓜':.17}[kind]*s
    r=p/2;yy=.03+r;row=0;ys=p if kind!='胡萝卜' else .19
    while yy<L_-r-.01:
        n=int((w-.05)/p);off=(p/2 if row%2 else 0);xs=[-(n-1)*p/2+i*p+off*.5-(p*.25 if n else 0) for i in range(n)]
        for q in xs:fruit(kind,o+M@[q+R.normal(0,p*.03),yy+R.normal(0,p*.03),r*.9+.002],s,True)
        if kind not in('包菜','胡萝卜','瓜','柚') and row%1==0:
            for q in xs[:-1]:
                if R.random()<.80 and yy>.08:fruit(kind,o+M@[q+p/2,yy+p*.45,r*2.35],s,True)
        if kind=='胡萝卜':
            for q in xs[::1]:fruit(kind,o+M@[q+p/2,yy+.02,.05],s,True)
        yy+=ys*.90 if kind!='胡萝卜' else .2;row+=1
def stall(x0,x1,kinds,z=.60,y0=.02,s=1.):
    w=(x1-x0)/len(kinds)
    for i,k in enumerate(kinds):bin_(x0+w*(i+.5),w,y0,z,k,s=s)
    bx(((x0+x1)/2,.45,.555),(x1-x0,.80,.04),OAKD,.5)
def scale_(x,y,z):
    bx((x,y,z+.03),(.26,.18,.06),lin('8a6440'),.8);tubeg([(x,y,z+.06),(x,y,z+.36)],.010,lin('c79a4a'),.9,10);tubeg([(x-.20,y,z+.33),(x,y,z+.36),(x+.20,y,z+.33)],.006,lin('c79a4a'),1,8)
    for e in(-1,1):
        for a in(0,2.1,4.2):tubeg([(x+e*.20,y,z+.33),(x+e*.20+.075*np.cos(a),y+.075*np.sin(a),z+.15)],.0014,lin('c79a4a'),.9,3)
        rev(np.array([x+e*.20,y,z+.13]),[(0,0),(.05,.004),(.085,.024),(.082,.026),(0,.008)],lin('d0a558'),.95,24,gloss=.8)
def back_crates(x,y,ks,w=.6):
    for j,k in enumerate(ks):bin_(x,w,y,.38+.42*j,k,d=.5,rise=.16);bx((x,y+.27,.36+.42*j),(w,.55,.02),OAKD,.6)
def shop_fruit(front,backk,xw,sx):
    base_room()
    for (a,b),ks in zip(xw,front):stall(a,b,ks)
    for x,ks in backk:back_crates(x,RM[3]-.75,ks,.66)
    scale_(sx[0],sx[1],1.0);table(sx[0],sx[1]+.05,1.3,.6,1.0)
# ---- 面包 ----
CR_,CD,FL_=lin('c98a45'),lin('8f5526'),lin('f0dcb0')
def loaf(at,l,r,cuts=4,yaw=0.,flat=.72,col=None):
    """长面包：两头尖，上面斜着割几刀，割口颜色浅"""
    c=CR_*R.uniform(.88,1.1) if col is None else col;n,m=25,13;M=rz(yaw);P=[];C=[];A=[]
    for i in range(n):
        t=i/(n-1);w=r*np.sin(pi*(.06+.88*t))**.45
        for j in range(m):
            a=2*pi*j/(m-1);x=(t-.5)*l;y=np.cos(a)*w;z=np.sin(a)*w*flat;q=((t*cuts+y/r*.35)%1);cut=np.exp(-((q-.5)/.12)**2)*(z>w*.28)*(.1<t<.9);z+=-.012*cut*(r/.05)+.006*(abs(q-.5)>.18)*(abs(q-.5)<.32)*(z>w*.28)*(r/.05)
            P.append(M@[x,y,z+r*flat*.85]);k=np.clip((np.sin(a)+.4)/1.4,0,1);C.append((c*(1.22-.42*k))*(1-cut)+FL_*cut);A.append(.4+.6*np.clip(np.sin(a)*.6+.5,0,1))
    P=np.array(P)+at;T=grid(P.reshape(n,m,3));N=smooth_n(P,np.array(T));ctr=P-np.array(at)-[0,0,r*.6];N*=np.sign((N*ctr).sum(1).mean());tri(G,P,T,np.array(C),np.array(A),N,np.tile([.10,0],(len(P),1)))
def round_loaf(at,r):
    at=np.array(at,float);c=CR_*R.uniform(.82,1.05);t=np.linspace(0,1,14);p=[(r*np.sin(pi/2*min(1,q*1.6))**.6 if q<.35 else r*np.cos((q-.35)/.65*pi/2)**.62,r*.72*q) for q in t];n=44;a=np.arange(n)*2*pi/n;P=np.array([[x*np.cos(b),x*np.sin(b),z] for x,z in p for b in a]);X,Y=P[:,0]/r,P[:,1]/r;cr=(np.exp(-(X/.07)**2)+np.exp(-(Y/.07)**2)).clip(0,1)*(np.hypot(X,Y)<.72)*(P[:,2]>r*.35);P[:,2]-=cr*r*.09;fl_=(np.sin(np.hypot(X,Y)*34)>.35)*(P[:,2]>r*.3)*.55
    C=c*(1.18-.35*np.clip(P[:,2:3]/r,0,1))*(1-cr[:,None]*.9)+FL_*cr[:,None]*.9;C=C*(1-fl_[:,None])+FL_*1.02*fl_[:,None];T=grid(P.reshape(14,n,3),True);N=smooth_n(P,np.array(T));N*=np.sign((N*(P-[0,0,r*.3])).sum(1).mean());tri(G,P@rz(R.uniform(0,6)).T+at,T,C,np.repeat(np.linspace(.4,1,14),n),N@rz(0).T)
def croissant(at,s=1.,yaw=0):
    at=np.array(at,float);M=rz(yaw);n,m=36,10;P=[];C=[]
    for i in range(n):
        t=i/(n-1);b=(t-.5)*2.5;ce=np.array([np.sin(b)*.062,np.cos(b)*.062-.05,.028])*s;tg=np.array([np.cos(b),-np.sin(b),0]);sd=np.array([np.sin(b),np.cos(b),0]);seg=(t*7)%1;w=.036*s*np.sin(pi*(.05+.9*t))**.8*(1+.20*(1-seg))
        for j in range(m):a=2*pi*j/m;P.append(M@(ce+sd*np.cos(a)*w+np.array([0,0,1])*np.sin(a)*w*.85));C.append(lin('d9a052')*(1.18-.38*seg)*(1 if np.sin(a)>-.3 else .7))
    P=np.array(P)+at;T=grid(P.reshape(n,m,3),True);N=smooth_n(P,np.array(T));N*=np.sign((N[:,2]*(P[:,2]-at[2]-.028*s)).sum());tri(G,P,T,np.array(C),.9,N,np.tile([.25,0],(len(P),1)))
def pretzel(at,s,M):
    t=np.linspace(0,1,60);a=t*2*pi*1.5-pi*.75;x=np.r_[[0]*0,np.sin(t*2*pi)*.0];P=[]
    for q in t:
        if q<.22:k=q/.22;p=(-.045+.075*k,-.055+.085*k)
        elif q>.78:k=(1-q)/.22;p=(.045-.075*k,-.055+.085*k)
        else:k=(q-.22)/.56;b=.35-k*(2*pi+.0)*1.0;b=pi*.13-k*pi*2*.0;ang=pi*.22+(k)*(pi*1.56)+0;ang=.18*pi-k*1.36*pi if False else ang;p=(.085*np.sin((k-.5)*2*pi*.86)*(1),.040-.085*(np.cos((k-.5)*2*pi*.86)))
        P.append([p[0],0,p[1]])
    P=np.array(P)*s@M.T+at;stem(P,np.linspace(.6,1,30).tolist()+np.linspace(1,.6,30).tolist() and .0125*s,lin('9a5a28'),.95,G,8)
def shop_bread():
    base_room();x0,x1=-2.06,.02
    # 橱窗：三层斜木架。下面圆面包，中间长条，上面小的
    for y,z,d in((.23,.60,.36),(.56,.86,.34),(.86,1.14,.30)):
        bx((-1.02,y,z),(2.10,d,.022),OAK,.8,M=rx(.16));bx((-1.02,y-d/2,z-.025),(2.10,.018,.075),OAK*1.05,.9)
        bx((-1.02,y+d/2-.02,z-.16),(2.10,.02,.34),OAKD*.9,.5)
    for i in range(7):round_loaf((-1.90+.295*i,.23,.615),.125 if i%3 else .135)
    for i in range(6):loaf((-1.82+.32*i,.56,.875),.33,.062,4,.12*np.sin(i*3)+pi/2*0,.75)
    for i in range(13):
        for j in range(2):
            if i%6!=5:croissant((-1.92+.15*i,.80+.13*j,1.155+.02*j),.92,R.uniform(-.4,.4))
    # 右边一只高藤篮，插满长棍
    for x,y in((-.18,1.25),(.27,.62)):
        basketg(np.array([x,y,.02]) if x>0 else np.array([x,y,.02]),.19,.44)
        for i in range(11):
            a=i*2.4;q=.12*np.sqrt(i/11);n=16;p0=np.array([x+np.cos(a)*q,y+np.sin(a)*q,.12]);d=unit(np.array([np.cos(a)*q*1.3,np.sin(a)*q*1.3,1]));t=np.linspace(0,1,n);c=CR_*R.uniform(.9,1.1)
            P=p0+d*t[:,None]*.72;stem(P,.029*np.sin(pi*(.08+.86*t))**.4,c,.9,G,10)
            for k in range(5):o=P[7+k*2 if 7+k*2<n else n-1];tubeg([o+[-.018,-.027,-.012],o+[.018,-.027,.014]],.0058,FL_,1.,5)
    # 窗顶横杆挂一排绳结面包
    tubeg([(-2.0,.30,2.18),(-.02,.30,2.18)],.011,OAKD,.9,10)
    for i in range(8):pretzel(np.array([-1.86+.245*i,.28,2.085]),1.12,rz(R.uniform(-.25,.25)))
    # 大烤炉：砖拱、火光、木铲
    BR=[lin('b88a72'),lin('a97c66'),lin('c29a82')];ox,oy=-1.42,2.62
    for r in range(15):
        z=.09+.125*r;n=8
        for i in range(-1,n+1):
            x=ox-.72+.18*(i+.5*(r%2));w=.172
            if x-w/2<ox-.74 or x+w/2>ox+.76:continue
            dx_=abs(x-ox);dz=z-1.02
            if dx_<.36 and .88<z<1.02 or (dz>=0 and dx_**2+dz**2<.36**2):continue
            bx((x,oy,z),(w,.10,.112),BR[R.integers(3)],.8,b=.008)
    bx((ox,oy+.45,.95),(1.44,.85,1.86),lin('a08474')*.8,.5)
    for i in range(11):a=pi*i/10;bx((ox+np.cos(a)*.42,oy-.02,1.02+np.sin(a)*.42),(.11,.14,.125),BR[i%3]*1.1,.9,M=np.array([[np.sin(a),0,np.cos(a)],[0,1,0],[-np.cos(a),0,np.sin(a)]]).T)
    P=np.array([[ox+np.cos(a)*.37,oy-.061,max(.86,1.02+np.sin(a)*.37)] for a in np.linspace(0,pi,20)]+[[ox-.37,oy-.061,.87],[ox+.37,oy-.061,.87]]);tri(G,np.r_[P,[[ox,oy-.061,1.0]]],[(22,i,(i+1)%22) for i in range(22)],np.array([[1.3,.33,.07]]*22+[[1.95,.85,.24]]),1.,np.tile([0,-1.,0],(23,1)))
    for i in range(5):round_loaf((ox-.26+.13*i,oy-.02,.885),.06)
    table(-.30,1.75,1.5,.70,.92);[round_loaf((-.75+.3*i,1.72,.92),.105) for i in range(3)];rev(np.array([.25,1.75,.92]),[(.07,0),(.13,.09),(.135,.095),(.12,.09),(.05,.02)],lin('e9e0cd'),.9,28,gloss=.4)
    tubeg([(.45,2.2,.05),(.60,3.4,2.1)],.014,OAK,.9,8);bx((.61,3.44,2.25),(.26,.02,.34),OAK*1.05,.9)
    LAMPS.append((ox,oy-.35,1.05));pendant(-1.02,1.35,2.10,.17,lin('b98a5a'));pendant(.9,1.6,2.12,.17,lin('b98a5a'))
# ---- 茶馆 ----
def teapot(at,s,c,yaw=0):
    at=np.array(at,float);p=[(.045,0),(.075,.012),(.098,.05),(.095,.085),(.070,.112),(.045,.120),(.050,.124),(.040,.134),(.012,.142),(.010,.150),(.015,.160),(0,.166)];rev(at,[(a*s,b*s) for a,b in p],c,np.linspace(.5,1,12),32,gloss=.6);M=rz(yaw)
    tubeg([at+M@(np.array(q)*s) for q in((.085,0,.050),(.125,0,.070),(.145,0,.105),(.168,0,.122))],[.017*s,.013*s,.010*s,.009*s],c,.9,10);tubeg([at+M@(np.array([-.085-.055*np.sin(t),0,.068-.042*np.cos(t)])*s) for t in np.linspace(.1,pi-.1,10)],.0075*s,c*.95,.9,8)
def cup(at,s,c):rev(np.array(at,float),[(.018*s,0),(.020*s,.004),(.034*s,.028),(.038*s,.052),(.035*s,.052),(.028*s,.03),(0,.028)],np.array([c]*5+[lin('9a6a35')]*2),np.array([.5,.6,.9,1,1,.8,.9]),22,gloss=.6)
def shop_tea():
    base_room();MAT=lin('c9bd86')
    # 橱窗里面就是坐垫地台：矮桌、正冒气的壶、三只杯
    bx((-1.20,1.15,.36),(3.05,1.55,.40),OAK,.8,b=.012)
    for i in range(3):
        bx((-2.22+1.0*i,1.15,.575),(.985,1.50,.035),MAT*R.uniform(.96,1.04),.95,b=.008)
        for e in(-1,1):bx((-2.22+1.0*i+e*.475,1.15,.580),(.045,1.50,.036),lin('5f6f58'),.95)
    bx((-1.20,.98,.86),(1.10,.62,.045),WAL*1.25,1.,b=.012)
    for a in(-1,1):
        for b in(-1,1):bx((-1.20+a*.47,.98+b*.24,.715),(.05,.05,.25),WAL,.8)
    teapot((-1.28,.92,.883),1.45,lin('7d8a78'),0);[cup((x,y,.883),1.35,lin('efe6d2')) for x,y in((-.93,.86),(-.86,1.05),(-1.62,1.02))]
    rev(np.array([-1.56,.82,.883]),[(0,0),(.075,.002),(.085,.012),(.08,.013),(0,.006)],lin('a9845a'),.95,26)
    for i in range(6):ball(np.array([-1.56+.034*np.cos(i*1.05),.82+.034*np.sin(i*1.05),.908]),.017,[lin('e9b7a5'),lin('f1e3c4'),lin('b9c58c')][i%3],1.,G,.8)
    for x in(-2.18,-.25):
        P=[(0,0),(.22,.004),(.245,.045),(.22,.085),(0,.095)];rev(np.array([x,1.0,.595]),P,[lin('8f6a55'),lin('6d7f78')][x>-1],.9,28,wob=lambda t,i:.10*(abs(np.cos(t*2))**.5-.7))
    # 窗台：一排素色的茶罐，左边小炭炉上铁壶
    kx=-2.14;rev(np.array([kx,.25,.565]),[(.09,0),(.115,.02),(.12,.12),(.10,.15),(.085,.15),(.08,.10)],lin('a06a4c'),.8,28);rev(np.array([kx,.25,.70]),[(0,0),(.075,0)],np.array([1.9,.6,.15]),1.,16)
    p=[(.05,0),(.10,.015),(.125,.06),(.118,.11),(.08,.145),(.05,.150),(.055,.155),(.02,.17),(.012,.185),(0,.19)];rev(np.array([kx,.25,.725]),p,lin('4f5152'),np.linspace(.5,1,10),32,gloss=.35);tubeg([(kx+.10,.25,.80),(kx+.165,.25,.84),(kx+.20,.25,.89)],[.018,.012,.009],lin('4f5152'),.9,10);tubeg([(kx-.10+.10*(1-np.cos(t)),.25,.85+.15*np.sin(t)) for t in np.linspace(0,pi,12)],.007,lin('4f5152'),.9,8)
    TC=[lin(q) for q in('b9a27c','8d9a82','c8b08a','a5806a','7f8f8c')]
    for i in range(6):
        x=-1.42+.23*i;h=.17+.03*(i%2);rev(np.array([x,.25,.565]),[(.066,0),(.070,.006),(.070,h),(.060,h+.012),(.062,h+.014),(.062,h+.040),(.05,h+.046),(0,h+.048)],TC[i%5],np.linspace(.6,1,8),30,gloss=.35)
    # 后墙：到顶的茶罐格，每格一罐
    y=RM[3]-.32
    for j in range(5):bx((-1.25,y,.98+.36*j),(2.7,.32,.028),WAL*1.2,.8)
    for i in range(10):bx((-2.6+.30*i,y,1.70),(.026,.32,1.46),WAL*1.2,.7)
    for i in range(9):
        for j in range(4):
            if (i,j)!=(5,1):rev(np.array([-2.45+.30*i,y-.04,.995+.36*j]),[(.088,0),(.095,.01),(.095,.18),(.080,.20),(.082,.205),(.082,.245),(.03,.255),(.02,.275),(0,.28)],TC[(i*2+j)%5]*R.uniform(.95,1.05),np.linspace(.5,1,9),20,gloss=.3)
    bx((-1.25,y-.05,.48),(2.7,.42,.94),WAL*1.15,.7);table(1.35,2.3,.8,.6,.75);teapot((1.3,2.3,.75),1.1,lin('c9a88a'),2.);cup((1.55,2.25,.75),1.3,lin('efe6d2'))
    # 纸灯笼
    for x,yy in((-1.95,1.5),(-.45,1.5)):
        tubeg([(x,yy,2.9),(x,yy,2.32)],.004,lin('4a3a2c'),.8);t=np.linspace(-pi/2,pi/2,13);rev(np.array([x,yy,2.16]),[(.055+.13*np.cos(a),.17*np.sin(a)) for a in t],np.array([[2.35,1.75,1.05]]*13),1.,36);[ring((x,yy,2.16+.17*np.sin(a)),.057+.13*np.cos(a),.0028,lin('8a6440'),1.) for a in t[1:-1]];LAMPS.append((x,yy,2.02))
# ---- 药铺 ----
def jar(at,r,h,c,band):rev(np.array(at,float),[(r*.8,0),(r*.86,.006),(r,h*.18),(r,h*.35),(r*1.004,h*.36),(r*1.004,h*.52),(r,h*.53),(r*.98,h*.72),(r*.66,h*.84),(r*.72,h*.86),(r*.72,h*.90),(r*.45,h*.96),(r*.16,h*1.0),(r*.20,h*1.05),(0,h*1.09)],np.array([c]*4+[band]*2+[c]*9),np.r_[np.linspace(.5,1,6),np.ones(9)],30,gloss=.7)
def shop_herb():
    base_room();WH,BL=lin('f1ebdc'),lin('7f97a8');G2=lin('cfe0d6')
    # 橱窗只有一层，隔得一样开的白瓷罐，正中一只大玻璃瓶
    slab(1.25,.30,.60,2.36,.42,.035,WAL*1.3)
    for x in(.28,.55,.82,1.68,1.95,2.22):jar((x,.27,.60),.088,.27,WH,BL)
    p=[(.10,0),(.115,.01),(.06,.03),(.035,.06),(.055,.085),(.125,.15),(.155,.235),(.140,.33),(.075,.40),(.040,.44),(.036,.52),(.052,.53),(.052,.545),(.030,.55),(.026,.57),(.046,.60),(.030,.645),(.008,.675),(0,.68)];AM=lin('3f8f80');rev(np.array([1.25,.27,.60]),[(a*1.08,b*1.10) for a,b in p],np.array([lin('c79a4a')]*4+[AM*1.1,AM*1.35,AM*1.7,AM*1.5,AM*1.2]+[G2]*10),1.,40,gloss=1.)
    # 挂着晾的草药，四束，同一种高度
    tubeg([(.10,.42,2.34),(2.40,.42,2.34)],.010,WAL*1.3,.9,8)
    for i,(c,c2) in enumerate(((GN[0],lin('b79ac8')),(GN[2],lin('e6d59a')),(GN[3],GN[3]*1.2),(GN[1],lin('d9a0a0')))):
        x=.42+.55*i
        for k in range(24):
            a=k*2.39996;q=np.sqrt(k/24);e=np.array([x+np.cos(a)*.075*q,.42+np.sin(a)*.06*q,1.94+.05*q+R.uniform(0,.05)]);tubeg([(x,.42,2.33),e],.0018,c*.8,.7,3,L)
            for m in range(3):b=R.uniform(0,6);lf(np.array([x,.42,2.33])*(1-(.45+.2*m))+e*(.45+.2*m),(np.cos(b),np.sin(b),-.6),.045,.009,c,.8,.2)
            ball(e,.007,c2,.9,L,1.6)
    # 药柜墙：一格一格的小抽屉，黄铜拉环
    def drawers(x0,x1,y,z0,z1,nx,nz):
        bx(((x0+x1)/2,y+.18,(z0+z1)/2),(x1-x0+.06,.34,z1-z0+.06),WAL*1.0,.6)
        w,h=(x1-x0)/nx,(z1-z0)/nz
        for i in range(nx):
            for j in range(nz):
                c=np.array([x0+w*(i+.5),y,z0+h*(j+.5)]);bx(c,(w-.016,.030,h-.016),WAL*1.45,.9,b=.008);ring(c+[0,-.022,-.012],.016,.0032,lin('d0a558'),1.,14,M=rx(pi/2));ball(c+[0,-.018,.006],.006,lin('d0a558'),1.,G,1.)
    drawers(-.55,2.95,RM[3]-.48,.10,1.40,14,7);slab(1.2,RM[3]-.36,1.46,3.62,.46,.05,WAL*1.35)
    for j in range(2):
        slab(1.2,RM[3]-.22,1.92+.42*j,3.5,.26,.028,WAL*1.3)
        for i in range(13):
            if j==0:jar((-.42+.27*i,RM[3]-.24,1.485),.085,.27,WH,BL)
            jar((-.42+.27*i,RM[3]-.24,1.92+.42*j),.080,.25,[WH,lin('b98d5f')][(i//4)%2],BL if (i//4)%2==0 else lin('8a6440'))
    # 柜台：天平、研钵、一叠纸包
    table(1.25,1.75,1.9,.62,.95,WAL*1.35);bx((1.25,1.47,.47),(1.86,.03,.86),WAL*1.25,.75);scale_(1.72,1.72,.95)
    rev(np.array([.78,1.68,.95]),[(.05,0),(.055,.015),(.045,.03),(.085,.09),(.10,.125),(.092,.127),(.07,.09),(0,.05)],WH,np.array([.5,.7,.7,.9,1,1,.6,.5]),30,gloss=.6);tubeg([(.79,1.68,1.02),(.87,1.70,1.17)],[.016,.012],WH,1.,10);ball(np.array([.876,1.70,1.18]),.018,WH,1.,G,1.)
    for i in range(3):bx((1.22,1.66,.965+.035*i),(.16-.01*i,.12,.032),lin('dcc9a0'),.95,M=rz(.1*i-.1));
    pendant(.7,1.75,2.05,.16,lin('6f8a7a'));pendant(1.8,1.75,2.05,.16,lin('6f8a7a'))
# ---- 服装店 ----
def garment(at,prof,col,folds=9,amp=.05,ell=(1.,.68),tone=None,trim_=None):
    """套在人台上的衣服：上身贴，下摆打褶。prof [(半径,高)] 从下往上"""
    n=72;a=np.arange(n)*2*pi/n;h=len(prof);zt=prof[-1][1];zb=prof[0][1];P=[];C=[];A=[]
    for i,(r,z) in enumerate(prof):
        k=np.clip(1-(z-zb)/(.62*(zt-zb)),0,1)**.8
        for t in a:
            f=np.sin(t*folds+.6*np.sin(t*2+z*3)+z*1.2);rr=r*(1+amp*k*f*2.0);P.append([rr*np.cos(t)*ell[0],rr*np.sin(t)*ell[1],z]);c=col if not(trim_ is not None and i in trim_[0]) else trim_[1];C.append(c*(1+.10*k*f));A.append(.62+.30*(1-k)+.22*k*f)
    P=np.array(P)+at;T=grid(P.reshape(h,n,3),True);N=smooth_n(P,np.array(T));N*=np.sign((N[:,:2]*(P[:,:2]-np.array(at)[:2])).sum(1).mean());tri(G,P,T,np.array(C),np.clip(np.array(A),.2,1),N)
def dummy(x,y,z0,h=1.0,skin=lin('d9c4a0')):
    at=np.array([x,y,z0]);tubeg([at,at+[0,0,.80*h]],.016,OAKD,.8,10);rev(at,[(.17,0),(.17,.015),(.05,.035),(.02,.06)],OAKD,.8,24);rev(at+[0,0,1.42*h],[(.055,0),(.050,.05),(.052,.085),(.030,.10),(.012,.115),(.020,.135),(0,.15)],np.array([skin]*3+[OAKD]*4),.95,22)
def sleeve(p,r,col):
    p=np.array(p,float);p=np.array([bez(p[0],p[1],p[2],10)])[0];stem(p,np.linspace(r[0],r[1],10)*(1+.05*np.sin(np.arange(10)*2.2)),col,.85,G,14)
def hat(at,r,h,c,band):rev(np.array(at,float),[(r,.004),(r*.98,.012),(r*.62,.006),(r*.55,.012),(r*.53,h*.7),(r*.45,h*.95),(r*.2,h),(0,h*.98)],np.array([c,c,c,band,c,c,c,c]),np.array([.8,1,.8,.8,.95,1,1,1]),36);rev(np.array(at,float),[(r*.555,.012),(r*.556,.035)],band,.9,36)
def shop_dress():
    base_room();z=.56
    bx((-1.25,.62,.53),(2.36,1.05,.05),OAK*1.05,.85,b=.01)
    # 左：长裙；中：大衣；右：衬衫配半裙。三只人台，前后错开
    RD,NV,CM,SG=lin('b9584a'),lin('56687f'),lin('ecdfc4'),lin('8f9f7c')
    a=np.array([-1.98,.58,z]);dummy(-1.98,.58,z,.98);garment(a,[(.33,.18),(.325,.20),(.30,.42),(.255,.66),(.19,.88),(.145,.985),(.142,1.02),(.165,1.10),(.198,1.20),(.200,1.28),(.175,1.37),(.10,1.42),(.062,1.43)],RD,10,.055,trim_=((5,6),RD*.62))
    for e in(-1,1):sleeve([a+[e*.165,0,1.355],a+[e*.245,-.01,1.28],a+[e*.235,-.02,1.12]],(.062,.078),RD)
    ring(a+[0,0,1.425],.066,.010,CM,1.,24,M=np.diag([1.,.8,1]))
    for i in range(5):ball(a+[0,-.140+.012*i,1.33-.06*i],.0085,CM,1.,G,1.)
    a=np.array([-1.25,.72,z]);dummy(-1.25,.72,z,1.02);garment(a,[(.262,.36),(.262,.38),(.245,.60),(.225,.85),(.200,1.02),(.205,1.14),(.222,1.26),(.222,1.34),(.19,1.41),(.11,1.46),(.075,1.48)],NV,5,.022)
    for e in(-1,1):
        sleeve([a+[e*.185,0,1.39],a+[e*.285,-.02,1.15],a+[e*.262,-.07,.80]],(.066,.054),NV);ring(a+[e*.262,-.07,.82],.054,.012,NV*.7,.9,18)
        P=np.array([[e*.012,-.158,1.12],[e*.115,-.150,1.33],[e*.075,-.105,1.44],[e*.020,-.125,1.42],[e*.008,-.150,1.28]])+a;tri(G,P-[0,.012,0],[(0,1,4),(1,2,3),(1,3,4)],NV*1.25,1.,np.tile(unit(np.array([e*.2,-1.,.2])),(5,1)))
        for i in range(4):ball(a+[e*.052,-.158-.003*i,1.06-.13*i],.0125,lin('c79a4a'),1.,G,.8)
    tubeg([a+[0,-.156,1.13],a+[.004,-.163,.80],a+[.006,-.180,.38]],.0045,NV*.5,.8,5)
    pp=np.array([a+[np.cos(t)*.105,np.sin(t)*.085-.01,1.455+.02*np.sin(t*3)] for t in np.linspace(0,2*pi,28)]);stem(pp,.032,lin('d9a24e'),.95,G,10);sleeve([a+[-.05,-.11,1.44],a+[-.075,-.175,1.30],a+[-.07,-.175,1.08]],(.030,.040),lin('d9a24e'))
    a=np.array([-.50,.58,z]);dummy(-.50,.58,z,.96);garment(a,[(.30,.42),(.298,.44),(.265,.62),(.205,.84),(.145,.97),(.142,1.0)],SG,13,.05);garment(a,[(.146,.99),(.165,1.08),(.195,1.18),(.198,1.26),(.172,1.345),(.10,1.39),(.060,1.40)],CM,4,.01)
    for e in(-1,1):sleeve([a+[e*.160,0,1.33],a+[e*.262,-.01,1.20],a+[e*.225,-.04,.98]],(.060,.066),CM);ring(a+[e*.225,-.04,.985],.060,.009,CM*.86,.9,18)
    ring(a+[0,0,.995],.148,.013,WAL,.95,30,M=np.diag([1,.68,1.]));[ball(a+[0,-.137+.006*i,1.32-.065*i],.0075,OAKD,1.,G,1.) for i in range(5)]
    # 地台前沿：两顶帽子、一双鞋
    hat((-1.62,.22,.60),.155,.12,lin('d9c08a'),RD);hat((-.88,.24,.60),.145,.11,lin('8a7a66'),lin('4a4038'))
    for x in(-1.20,-1.09):
        P=bez(np.array([x,.32,.61]),np.array([x,.22,.61]),np.array([x,.10,.595]),12);stem(P,np.array([.030,.034,.034,.032,.030,.030,.031,.033,.034,.032,.026,.012]),lin('8a5238'),.95,G,12);rev(np.array([x,.300,.62]),[(.030,0),(.032,.05),(.027,.05),(.02,.01)],lin('8a5238'),.95,16);bx((x,.215,.578),(.062,.235,.012),lin('4a3020'),.8)
    # 里面：挂衣杆、镜子、一叠叠布
    CO=[CM,RD,SG,NV,lin('d9a24e'),lin('a98a9a'),lin('c98f6a'),lin('6f8f8c'),CM*.9]
    y=RM[3]-.35;tubeg([(-2.85,y,1.72),(-.15,y,1.72)],.015,OAKD,.9,10);[tubeg([(x,y,0),(x,y,1.73)],.018,OAKD,.8,8) for x in(-2.85,-1.5,-.15)]
    for i in range(18):
        x=-2.72+.145*i;c=CO[(i*4+i//5)%9];ln=[.95,.75,1.08][i%3];tubeg([(x,y-.17,1.55),(x,y,1.635),(x,y+.17,1.55)],.006,OAK,.9,6);tubeg([(x,y,1.635),(x,y,1.70),(x,y+.012,1.728)],.003,lin('5a5a5e'),.9,5)
        garment(np.array([x,y,0]),[(.17,1.6-ln),(.165,1.6-ln*.6),(.16,1.30),(.165,1.48),(.15,1.56),(.05,1.62)],c,5,.05,ell=(.30,1.05))
    bx((2.72,.95,1.0),(.05,.62,1.75),OAKD,.9);bx((2.69,.95,1.02),(.02,.52,1.62),lin('c9d6da'),1.)
    table(.45,1.65,1.4,.7,.80);[cloth((.05+.42*i,1.62,.80+.07*k),(.36,.42,.066),CO[(i*3+k*2)%9]) for i in range(3) for k in range(3)]
    pendant(-1.25,1.35,2.30,.16,lin('d9c9a8'));pendant(.6,1.6,2.12,.16,lin('d9c9a8'))
# ---- 修理铺 ----
IR,BRS=lin('6a6e72'),lin('c79a4a')
def wheel(c,r,M,tire=True):
    c=np.array(c,float);ring(c,r,.017 if tire else .008,lin('3c3a3a'),.9,56,M=M,m=9);ring(c,r-.022,.009,lin('b9bdbd'),1.,56,M=M,m=6);tubeg([c+M@[0,0,-.035],c+M@[0,0,.035]],.016,IR*1.3,.9,10)
    for i in range(28):a=2*pi*i/28;b=a+(.35 if i%2 else -.35);s=1 if (i//2)%2 else -1;tubeg([c+M@[np.cos(b)*.016,np.sin(b)*.016,s*.024],c+M@[np.cos(a)*(r-.025),np.sin(a)*(r-.025),0]],.0014,lin('c9cccb'),.95,3)
def gear(c,r,n,M,col,th=.02):
    c=np.array(c,float);pts=[]
    for i in range(n):
        for d,q in((-.30,.86),(-.17,1.),(.17,1.),(.30,.86)):a=2*pi*(i+d)/n;pts.append((np.cos(a)*r*q,np.sin(a)*r*q))
    m=len(pts);P=np.array([[x*k,y*k,z] for z,k in((-th/2,1),(th/2,1)) for x,y in pts]+[[x*.35/np.hypot(x,y)*r,y*.35/np.hypot(x,y)*r,z] for z in(-th/2,th/2) for x,y in pts])@M.T+c;T=[]
    for i in range(m):j=(i+1)%m;T+=[(i,j,j+m),(i,j+m,i+m),(i+m,j+m,j+3*m),(i+m,j+3*m,i+3*m),(i,i+2*m,j+2*m),(i,j+2*m,j),(i+2*m,i+3*m,j+3*m),(i+2*m,j+3*m,j+2*m)]
    T=np.array(T);V=P[T.ravel()];f=np.repeat(unit(np.cross(V[1::3]-V[0::3],V[2::3]-V[0::3])),3,0);f*=np.sign((f*(V-c)).sum(1))[:,None]+1e-9;G.tri(V,f,np.tile(np.r_[col*R.uniform(.9,1.1),.9],(len(V),1)),np.tile([.5,0],(len(V),1)))
def bike(o,col,M):
    """修理架上的单车：先看见它"""
    f=lambda *p:o+M@np.array(p,float);V=rx(pi/2);W2=M@V;wheel(f(-.50,0,.0),.335,W2);wheel(f(.52,0,.0),.335,W2)
    bb,st,hd,hb,rr_,fr_=(-.08,0,-.02),(-.22,0,.50),(.33,0,.52),(.36,0,.42),(-.50,0,0),(.52,0,0)
    for a,b,r in((bb,st,.017),(bb,hb,.019),(st,hd,.016),(hd,hb,.021)):tubeg([f(*a),f(*b)],r,col,.95,12)
    for e in(-1,1):
        for a,b,r in((bb,rr_,.010),(st,rr_,.009)):tubeg([f(a[0],e*.02,a[2]),f(b[0],e*.045,b[2])],r,col,.9,8)
        tubeg([f(.36,e*.03,.42),f(.42,e*.045,.25),f(.52,e*.045,0)],.012,col,.9,8);tubeg([f(.30,0,.66),f(.30,e*.10,.67),f(.24,e*.24,.66),f(.12,e*.26,.63)],.011,lin('c9cccb'),1.,8);tubeg([f(.16,e*.26,.638),f(.06,e*.262,.62)],.017,lin('6e4a32'),.95,10)
        tubeg([f(-.08,e*.05,-.02),f(-.08+e*.13,e*.07,-.12*e-.02)],.009,IR*1.4,.9,8);bx(f(-.08+e*.13,e*.11,-.12*e-.02),(.09,.08,.022),lin('3c3a3a'),.9,M=M)
    tubeg([f(.33,0,.50),f(.30,0,.66)],.013,lin('c9cccb'),1.,10);tubeg([f(-.22,0,.50),f(-.245,0,.60)],.012,lin('c9cccb'),1.,10)
    n=9;P=[]
    for i in range(n):
        t=i/(n-1);w=.075*(1-t)**.6+.018
        for s in np.linspace(-1,1,7):P.append(f(-.36+.27*t,s*w,.625-.022*s*s-.01*np.sin(t*3)))
    P=np.array(P);tri(G,P,grid(P.reshape(n,7,3)),lin('7a4e32'),1.,np.tile(M@[0,0,1.],(len(P),1)))
    gear(f(-.08,.05,-.02),.085,26,W2,lin('b9bdbd'),.006);gear(f(-.50,.05,0),.035,14,W2,lin('b9bdbd'),.006)
    for z in(-1,1):tubeg([f(-.08,.05,-.02+z*.080),f(-.50,.05,z*.034)],.0042,IR,.9,4)
def shop_fix():
    base_room();z=.56;x0,x1=-2.52,-.12
    slab(-1.32,.46,.60,2.36,.78,.05,OAK*.95)
    # 单车夹在架子上，斜对着窗
    o=np.array([-1.40,.66,1.40]);M=rz(.10);tubeg([(-1.55,.78,.60),(-1.55,.78,1.72),(-1.55,.70,1.72)],.022,IR,.9,12);rev(np.array([-1.55,.78,.60]),[(.20,0),(.20,.02),(.05,.04),(.03,.08)],IR,.8,24);bike(o,lin('5f8a86'),M)
    # 工作台上：拆开的闹钟、一排齿轮、台钳、油壶
    c=np.array([-.52,.24,.74]);rev(c,[(0,-.05),(.115,-.05),(.125,-.03),(.125,.03),(.115,.045),(.108,.045)],BRS,.9,40,tilt=rx(pi/2),gloss=.7);V=rx(pi/2);rev(c+[0,-.035,0],[(0,0),(.107,0)],lin('f1ebdc')*.95,1.,40,tilt=V)
    for i in range(12):a=i*pi/6;bx(c+[np.sin(a)*.088,-.038,np.cos(a)*.088],(.006 if i%3 else .010,.004,.016),lin('3c3a3a'),1.,M=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]]))
    tubeg([c+[0,-.042,0],c+[.030,-.042,.045]],.0045,lin('3c3a3a'),1.,5);tubeg([c+[0,-.044,0],c+[-.062,-.044,.040]],.003,lin('3c3a3a'),1.,5)
    for e in(-1,1):rev(c+[e*.062,0,.128],[(.045,0),(.043,.018),(.026,.038),(0,.044)],BRS,1.,22,tilt=tilt((0,1,0),e*.45),gloss=.7);tubeg([c+[e*.07,0,-.10],c+[e*.10,0,-.14]],.008,BRS,.9,8)
    for x,y,r,n in((-.98,.20,.070,18),(-1.12,.16,.045,12),(-1.24,.22,.058,15),(-.86,.12,.032,10)):gear((x,y,.612),r,n,np.eye(3),[BRS,IR*1.4][n%2],.016)
    b=np.array([-2.18,.36,.60]);bx(b+[0,0,.03],(.16,.20,.06),IR*.9,.8);bx(b+[-.055,0,.12],(.06,.18,.12),IR,.9,b=.012);bx(b+[.065,0,.12],(.06,.18,.12),IR,.9,b=.012);tubeg([b+[.09,0,.10],b+[.24,0,.10]],.013,IR*1.4,.9,10);tubeg([b+[.23,-.08,.10],b+[.23,.08,.10]],.007,IR*1.4,.9,8)
    rev(np.array([-1.72,.20,.60]),[(.062,0),(.066,.008),(.058,.05),(.018,.095),(.012,.11),(.004,.20),(0,.20)],lin('b5653e'),.95,26,gloss=.6)
    # 工具墙：扳手由小到大，锤、钳、锯
    y=RM[3]-.13;bx((-1.0,y+.03,1.55),(3.4,.03,1.45),lin('b99468'),.85)
    def wrench(x,z,s):
        tubeg([(x,y-.02,z),(x,y-.02,z-.30*s)],.013*s,lin('9aa0a2'),1.,8)
        for zz in(z,z-.30*s):ring((x,y-.02,zz),.027*s,.011*s,lin('9aa0a2'),1.,16,M=rx(pi/2))
    for i in range(8):wrench(-2.55+.13*i,2.12,.62+.09*i)
    for i in range(4):x=-1.30+.20*i;tubeg([(x,y-.02,2.05),(x,y-.02,1.72)],.012,OAK,.9,8);bx((x,y-.02,2.07),(.13+.015*i,.045,.05),IR,.95,b=.01)
    for i in range(3):
        x=-.35+.20*i
        for e in(-1,1):tubeg([(x+e*.006,y-.02,2.12),(x+e*.012,y-.02,2.02),(x+e*.045,y-.02,1.80)],[.008,.012,.010],[lin('b5653e'),lin('5f8a86'),IR][i],.95,8)
    for i in range(7):gear((-2.45+.26*i,y-.03,1.30),.075+.012*(i%3),12+3*(i%4),V,[BRS,IR*1.3][i%2])
    bx((-1.0,RM[3]-.32,.92),(3.4,.55,.06),OAK,.9);bx((-1.0,RM[3]-.28,.45),(3.3,.45,.86),OAK*.8,.6)
    # 等人来拿的：水壶、台灯、收音盒，排成一架
    teapot((-2.2,RM[3]-.4,.95),1.5,BRS*.95,.4);teapot((-.2,RM[3]-.4,.95),1.3,lin('8d9a9a'),2.6)
    for x in(-1.6,-.75):rev(np.array([x,RM[3]-.4,.95]),[(.09,0),(.09,.02),(.015,.03),(.012,.26),(.05,.27),(.13,.20),(.05,.32),(0,.33)],lin('5f7f70'),.9,26)
    # 墙上挂两只轮子
    wheel((1.55,RM[3]-.10,1.75),.33,V);wheel((2.35,RM[3]-.10,1.75),.33,V)
    pendant(-1.3,1.15,2.42,.18,lin('6f8a7a'));pendant(.6,2.0,2.12,.18,lin('6f8a7a'))
# ---- 17651：盆栽和小树 ----
def pot(at,r,h,c):rev(np.array(at,float),[(r*.70,0),(r*.73,.004),(r*.95,h*.80),(r*1.05,h*.81),(r*1.07,h),(r*.98,h),(r*.92,h*.86)],c,np.array([.4,.5,.9,.9,1,.8,.4]),28);rev(np.array(at,float)+[0,0,h*.86],[(0,0),(r*.95,0)],lin('4a3a2c'),.5,20)
def plant(at,r,kind,s=1.):
    at=np.array(at,float)
    if kind=='大叶':
        for k in range(15):
            a=k*2.39996;e=.35+.055*k;d=np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)]);t=at+d*[.20*s,.16*s,.42*s];tubeg(bez(at,at+[0,0,.18*s],t,6),.0045,GN[2],.7,5,L);lf(t,(np.cos(a),np.sin(a),.15),.20*s,.070*s,GN[k%2]*.95,.95,.9)
    elif kind=='剑叶':
        for k in range(17):a=k*2.39996;q=np.sqrt(k/17)*.05;lf(at+[np.cos(a)*q,np.sin(a)*q,0],(np.cos(a)*.16,np.sin(a)*.16,1),R.uniform(.35,.58)*s,.024,lin('6f8f5a'),.9,.05)
    elif kind=='蕨':
        for k in range(26):
            a=k*2.39996;h=R.uniform(.12,.24)*s;t=at+[np.cos(a)*.30*s,np.sin(a)*.24*s,-.02-.10*(k%3)*s];p=bez(at,at+[np.cos(a)*.14*s,np.sin(a)*.12*s,h*1.7],t,12);tubeg(p,.002,GN[2],.7,3,L)
            for i in range(2,12):
                tg=unit(p[i]-p[i-1]);sd=unit(np.cross(tg,[0,0,1.]))
                for e in(-1,1):lf(p[i],sd*e+tg*.5,.050*s*(1.15-i/13),.008,GN[1+k%2]*1.05,.65+.03*i,.3)
    elif kind=='小树':
        tubeg(bez(at,at+[.02,0,.22*s],at+[0,0,.52*s],8),[.014]*8,lin('8a6a4c'),.8,8)
        for k in range(420):
            e=np.arcsin(1-2*(k+.5)/420);a=k*2.39996;d=np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)]);lf(at+[0,0,.68*s]+d*.17*s*R.uniform(.8,1.05),d+R.normal(0,.35,3),.055,.016,GN[k%2]*(1.0+.25*d[2]),.55+.45*max(0,d[2]*.5+.5),.3)
    elif kind=='苗':
        for k in range(9):a=k*2.4;lf(at,(np.cos(a),np.sin(a),.9+.1*k),.075*s,.021,GN[2]*1.05,.9,.6)
    elif kind=='垂':
        for k in range(16):
            a=k*2.39996;ln=R.uniform(.30,.75)*s;o=np.array([np.cos(a),np.sin(a)*.8,0]);p=np.r_[bez(at,at+o*.10+[0,0,.08],at+o*.16-[0,0,.05],5),[at+o*(.16+.02*np.sin(j))-[0,0,.05+ln*j/9] for j in range(1,10)]];tubeg(p,.0022,GN[1],.7,3,L)
            for i in range(2,14):b=R.uniform(0,6);lf(p[i],(np.cos(b),np.sin(b),-.3),.045*s,.017,GN[i%3],.85,.5)
def shop_plants():
    base_room();TE=[lin('b9744f'),lin('d9cbb0'),lin('8f9c94'),lin('a5634a')]
    slab(-1.31,.30,.60,2.36,.44,.035);slab(-1.31,.78,.92,2.36,.40,.035);bx((-1.31,.60,.75),(2.36,.02,.32),OAKD,.6);slab(-1.31,1.18,1.20,2.36,.38,.035);bx((-1.31,1.0,1.05),(2.36,.02,.30),OAKD,.6)
    # 前排：一盘一盘刚发的苗，和小盆
    for i,x in enumerate((-2.20,-1.72)):
        crate((x,.27,.605),(.42,.30,.09))
        for a in range(5):
            for b in range(3):c=np.array([x-.16+.08*a,.18+.09*b,.625]);rev(c,[(.028,0),(.034,.06),(.028,.055)],TE[0]*R.uniform(.9,1.1),.8,12);plant(c+[0,0,.05],.03,'苗',.85+.3*i)
    for i,(x,k,s,t) in enumerate(((-1.28,'剑叶',.62,1),(-1.0,'蕨',.62,0),(-.66,'小树',.62,2),(-.32,'大叶',.52,0))):pot((x,.27,.60),.075,.12,TE[t]);plant((x,.27,.71),.07,k,s)
    for i,(x,k,s,t) in enumerate(((-2.22,'大叶',.80,1),(-1.72,'蕨',.90,3),(-1.18,'剑叶',.85,2),(-.72,'大叶',.75,0),(-.30,'蕨',.75,1))):pot((x,.78,.92),.10,.16,TE[t]);plant((x,.78,1.06),.09,k,s)
    for i,(x,k,s,t) in enumerate(((-2.0,'小树',1.0,0),(-1.45,'大叶',1.0,2),(-.95,'小树',.95,1),(-.42,'剑叶',1.1,3))):pot((x,1.18,1.20),.115,.18,TE[t]);plant((x,1.18,1.36),.1,k,s)
    for x,k in((-2.15,'垂'),(-1.31,'蕨'),(-.45,'垂')):
        for a in(0,2.1,4.2):tubeg([(x,.42,2.86),(x+.10*np.cos(a),.42+.10*np.sin(a),2.36)],.0025,lin('c9b088'),.9,3)
        pot((x,.42,2.24),.105,.13,TE[1]);plant((x,.42,2.36),.1,k,.85)
    # 里面：长台上一排大的，洒水壶
    table(.15,2.25,1.7,.75,.78);[(pot((-.45+.4*i,2.2,.78),.12,.19,TE[i]),plant((-.45+.4*i,2.2,.95),.1,('大叶','小树','蕨','大叶')[i],1.0)) for i in range(4)]
    for x,k,s in((2.55,'大叶',2.2),(1.9,'小树',1.7),(-2.7,'大叶',2.0)):pot((x,3.2,0),.20,.34,TE[int(s*10)%4]);plant((x,3.2,.30),.2,k,s)
    w=np.array([1.35,1.25,.0]);rev(w,[(.12,0),(.125,.01),(.115,.24),(.10,.25),(.09,.24)],lin('8fa39a'),.9,28,gloss=.5);tubeg([w+[.11,0,.06],w+[.26,0,.20],w+[.34,0,.30]],[.022,.016,.013],lin('8fa39a'),.9,10);rev(w+[.35,0,.31],[(.012,0),(.045,.03),(0,.036)],lin('8fa39a'),.9,18,tilt=tilt((0,1,0),.9));tubeg([w+[-.10+.20*(1-np.cos(t))/2,0,.24+.14*np.sin(t)] for t in np.linspace(0,pi,10)],.008,lin('8fa39a'),.9,8)
    pendant(-.3,1.7,2.12,.17,lin('8a9a84'));pendant(1.7,2.2,2.12,.17,lin('8a9a84'))
def f52():
    shop_fruit([['梨','瓜','李','梨']],[(-.1,('桃','瓜')),(.65,('梨','李')),(1.4,('青苹果','桃'))],[(.03,2.37)],(1.0,2.4))
    pendant(.6,1.3,2.25,.15,lin('b98a5a'));pendant(1.9,1.3,2.25,.15,lin('b98a5a'))
def bananas(at,n=9):
    at=np.array(at,float);tubeg([at+[0,0,.10],at],.004,lin('c9b088'),.8,4)
    for k in range(n*2):
        a=k*2.39996;l=k//6;o=np.array([np.cos(a),np.sin(a),0]);b=at-[0,0,.03+.055*l];p=bez(b,b+o*.085+[0,0,.02],b+o*.075-[0,0,.15],9);stem(p,.017*np.array([.35,.8,1,1,1,1,.9,.6,.25]),lin('ecc64c')*R.uniform(.92,1.06),.65+.3*R.random(),G,8)
def grapes(at,c):
    at=np.array(at,float);tubeg([at+[0,0,.10],at-[0,0,.02]],.003,lin('8a6a4c'),.8,4)
    for k in range(70):t=k/70;r=.062*np.sin(pi*min(1,.25+.75*(1-t)))**.7*(1-.55*t);a=k*2.39996;ball(at+[np.cos(a)*r,np.sin(a)*r,-.03-.20*t],.0135,c*R.uniform(.88,1.1),.55+.4*R.random(),G,1.05)
    for a in(0,2.,4.):lf(at,(np.cos(a),np.sin(a),.2),.09,.035,GN[1],.9,.6)
def f53():
    xr=[.22,.52,.80,1.10,1.40,1.68];tubeg([(.08,.34,2.40),(1.92,.34,2.40)],.011,OAKD,.9,10)
    for i,x in enumerate(xr):bananas((x,.34,2.30)) if i%2==0 else grapes((x,.34,2.30),[lin('7f6a94'),lin('a9bd6a'),lin('7f6a94')][i//2])
    shop_fruit([['苹果','橙','柠檬']],[(-.1,('橙','苹果')),(.65,('青苹果','橙')),(1.4,('苹果','柠檬'))],[(.06,1.94)],(.9,2.1))
    pendant(1.0,1.3,2.25,.15,lin('b98a5a'));pendant(-1.0,1.9,2.12,.15,lin('b98a5a'))
def f56():
    shop_fruit([['包菜','胡萝卜'],['番茄','包菜']],[(-1.9,('包菜','番茄')),(-1.2,('番茄','胡萝卜')),(2.0,('胡萝卜','包菜'))],[(-2.6,-1.12),(1.04,2.60)],(.2,2.6))
    # 窗顶挂的洋葱辫和蒜辫；门边地上三只南瓜
    for x in(-2.35,-1.86,-1.38,1.35,1.82,2.30):
        c=lin('c98a4a') if int(x*10)%2 else lin('eee3cc');tubeg([(x,.30,2.46),(x,.30,1.72)],.006,lin('cdb887'),.8,5)
        for k in range(15):a=k*2.4;q=np.array([x+.040*np.cos(a),.30+.035*np.sin(a),2.34-.040*k]);rev(q,[(0,-.026),(.018,-.024),(.030,-.004),(.024,.016),(.008,.030),(.003,.050),(0,.05)],c*R.uniform(.9,1.1),.9,12,tilt=tilt((np.sin(a),-np.cos(a),0),-.5),gloss=.35)
    for x,y,s in((.95,1.0,1.2),(1.25,1.15,.9),(1.05,1.35,1.0)):fruit('南瓜',(x,y,.0),s)
    pendant(-1.8,1.3,2.35,.15,lin('b98a5a'));pendant(1.8,1.3,2.35,.15,lin('b98a5a'))
{17654:shop_bread,17655:shop_tea,17451:shop_herb,17657:shop_dress,17652:shop_fix,17651:shop_plants,17452:f52,17653:f53,17656:f56}[WW]()
WO=WW;exec(open('/tmp/k/out_door.py').read())
G.save(f'out/g{WW}.npz');L.v and L.save(f'out/l{WW}.npz');json.dump(LAMPS[:4],open(f'out/lamp{WW}.json','w'))

# 第二段十五间的货。坐标同门面：x 往右，y 往屋里，z 从一楼地板算；y 负数是店外
import sys
WW=int(sys.argv[1]);exec(open('/tmp/k/tools2.py').read())
f_=json.load(open('/tmp/k/floors.json'))[str(WW)];gz=lambda x:f_['a']+f_['b']*x
BR,CO,IRN,GLS,CRM=lin('c79a4a'),lin('c07a4e'),lin('55585a'),lin('cfe0dc'),lin('efe6d2')
OAKL=lin('c9a274');SW=[w for w in H_['外观']['窗'] if w['面']=='S' and w['层']==1]
def A3(*a):return np.array(a,float)
def shelf(x0,x1,y,zs,d=.30,col=OAK,back=True,div=0,top=None):
    """靠墙的木架：y 是背板，往外 d"""
    top=top or zs[-1]+.36
    for x in [x0+.015,x1-.015]+[x0+(x1-x0)*k/div for k in range(1,div)] if div else (x0+.015,x1-.015):bx((x,y-d/2,top/2),(.030,d,top),col*.9,.7)
    for z in zs:bx(((x0+x1)/2,y-d/2,z-.012),(x1-x0,d,.024),col,.85)
    bx(((x0+x1)/2,y-d/2,top),(x1-x0+.04,d+.03,.035),col*1.05,.9)
    if back:bx(((x0+x1)/2,y-.008,top/2),(x1-x0,.014,top),col*.62,.5)
def counter(x0,x1,y,h=.95,d=.55,col=OAK,topc=None,n=None):
    """柜台：前面一格一格的嵌板"""
    bx(((x0+x1)/2,y+.02,h/2-.02),(x1-x0-.06,d-.06,h-.06),col*.8,.6);slab((x0+x1)/2,y,h,x1-x0+.05,d+.05,.045,topc if topc is not None else col*1.1)
    n=n or max(1,round((x1-x0)/.55));w=(x1-x0-.06)/n
    for i in range(n):bx((x0+.03+w*(i+.5),y-d/2+.045,h/2),(w-.10,.03,h-.24),col*.98,.85,b=.012)
    bx(((x0+x1)/2,y-d/2+.04,.05),(x1-x0-.04,.04,.10),col*.65,.5)
def glassjar(at,r,h,fill,n=26,lid=BR,size=None,level=.80):
    """玻璃罐：里面真的装着东西，外面一层亮边"""
    at=A3(*at);ring(at+[0,0,.006],r*.93,.006,GLS,1.,24);ring(at+[0,0,h*.86],r*.80,.006,GLS,1.,24)
    for a in(.6,2.4,4.4):tubeg([at+[np.cos(a)*r*.97,np.sin(a)*r*.97,.01],at+[np.cos(a)*r,np.sin(a)*r,h*.60],at+[np.cos(a)*r*.80,np.sin(a)*r*.80,h*.84]],.0022,lin('e8f3f0'),1.,4)
    rev(at,[(r*.62,h*.86),(r*.86,h*.87),(r*.86,h*.95),(r*.30,h*.98),(r*.12,h*1.0),(r*.16,h*1.06),(0,h*1.10)],lid,.95,24,gloss=.7)
    s=size or r*.24
    if fill is None:return
    F_=fill if isinstance(fill,list) else [fill];top=h*level;k=0
    rev(at,[(0,.004),(r*.80,.004),(r*.82,top-s),(0,top-s)],F_[0]*.72,.55,18)
    z=s
    while z<top:
        m=max(5,int(2*pi*r*.80/(s*1.95)))
        for i in range(m):a=2*pi*(i+.5*(k%2))/m;ball(at+[np.cos(a)*r*.80,np.sin(a)*r*.80,z],s,F_[(i*3+k)%len(F_)]*R.uniform(.92,1.08),.92,G,.8)
        z+=s*1.65;k+=1
    for i in range(max(4,int(.55*(r/s)**2))):a=i*2.39996;q=np.sqrt(i/max(4,.55*(r/s)**2))*r*.74;ball(at+[np.cos(a)*q,np.sin(a)*q,top+R.uniform(-.2,.5)*s],s,F_[(i*3+k)%len(F_)]*R.uniform(.92,1.08),1.,G,.8)
def bottle(at,r,h,c,cork=OAK):rev(A3(*at),[(r*.85,0),(r,.008),(r,h*.52),(r*.88,h*.62),(r*.34,h*.74),(r*.30,h*.92),(r*.36,h*.93),(r*.34,h*.97),(r*.22,h*.97),(r*.22,h*1.03),(0,h*1.03)],np.array([c]*8+[cork]*3),np.r_[np.linspace(.6,1,4),np.ones(7)],20,gloss=.75)
def plate(at,r,c=CRM):rev(A3(*at),[(r*.55,0),(r*.60,.006),(r*.98,.020),(r,.024),(r*.95,.024),(r*.62,.012),(0,.011)],c,np.array([.4,.6,.9,1,1,.9,.9]),30,gloss=.6)
def stool(x,y,z0,h,r=.17,col=OAK):
    rev(A3(x,y,z0),[(0,h-.04),(r*.92,h-.04),(r,h-.028),(r,h-.008),(r*.94,h),(0,h)],col*1.05,np.array([.4,.5,.8,.95,1,1]),26)
    for k in range(4):a=pi/4+k*pi/2;tubeg([(x+np.cos(a)*r*.62,y+np.sin(a)*r*.62,z0+h-.03),(x+np.cos(a)*r*1.05,y+np.sin(a)*r*1.05,z0)],.016,col*.8,.75,8)
    ring((x,y,z0+h*.34),r*.90,.010,col*.8,.8,24)
def chair(x,y,yaw,col=OAK,seat=None,h=.45):
    M=rz(yaw);p=lambda a,b,c:A3(x,y,0)+M@A3(a,b,c)
    bx(p(0,0,h-.015),(.42,.40,.035),seat if seat is not None else col*1.05,.95,M=M,b=.012)
    for a in(-1,1):
        tubeg([p(a*.17,-.16,h-.02),p(a*.18,-.18,0)],.017,col*.85,.75,8);tubeg([p(a*.18,.21,0),p(a*.17,.17,h),p(a*.17,.23,h+.46)],.017,col*.9,.85,8);tubeg([p(a*.178,-.17,.2),p(a*.178,.19,.2)],.010,col*.8,.7,6)
    for z in(.18,.40):bx(p(0,.185+z*.10,h+z),(.36,.022,.07),col,.95,M=M,b=.008)
def framepic(c,w,h,kind,M=np.eye(3),fr=OAKD,wd=.035):
    """画框，里面是一小幅画出来的风景，没有字"""
    c=A3(*c);n,m=(26,18) if w<.2 else (60,44);P=[];C=[]
    for j in range(m):
        for i in range(n):
            u,v=i/(n-1),j/(m-1);P.append(c+M@A3((u-.5)*w,-.006,(v-.5)*h))
            if kind==0:hz=.42+.10*np.sin(u*5)+.05*np.sin(u*13);q=(lin('7fae8a')*(.7+.5*v) if v<hz*.7 else lin('8fa8b8') if v<hz else lin('f3dcb8')*(1-v)*1.3+lin('9cc4dd')*v)
            elif kind==1:q=lin('4f86a0')*(.8+.4*np.sin(v*40+u*6)*.3) if v<.45 else lin('f6cfa0')*(1.6-v)+lin('d98f8a')*(v-.45);q=lin('fbeac0') if (u-.6)**2+((v-.55)*h/w)**2<.006 else q
            elif kind==2:q=lin('c9b48f') if v<.25 else (lin('b5654a') if abs(u-.45)<.22*(1-max(0,(v-.55)*3)) and v>.55 and v<.88 else lin('efe2c6') if abs(u-.45)<.19 and v<=.55 else lin('a9cde0'))
            elif kind==3:q=lin('6f9a5a')*(.7+.5*v) if v<.35 else lin('a9cfe0');d=np.hypot((u-.5)*1.3,(v-.62));q=lin('e9a9b0')*(1.1-d) if d<.27+.02*np.sin(u*30) else (lin('6a4a38') if abs(u-.5)<.025 and v>.28 and v<.6 else q)
            else:q=lin('d9c6a8')*(.9+.2*np.sin(u*3+v*4))
            C.append(q)
    P=np.array(P);tri(G,P,grid(P.reshape(m,n,3)),np.array(C),1.,np.tile(M@[0,-1.,0],(len(P),1)))
    for a,b,s in((0,h/2+wd/2,(w+2*wd,.03,wd)),(0,-h/2-wd/2,(w+2*wd,.03,wd)),(w/2+wd/2,0,(wd,.03,h)),(-w/2-wd/2,0,(wd,.03,h))):bx(c+M@A3(a,-.008,b),s,fr,.95,M=M,b=.008)
    bx(c+M@A3(0,.012,0),(w+wd,.012,h+wd),fr*.6,.5,M=M)
def book(c,s,col,M=np.eye(3)):
    """躺着的书：书壳，里面一叠纸。s=(长,宽,厚)"""
    c=A3(*c);x,y,z=s;bx(c+M@A3(0,.004,0),(x-.008,y-.012,z-.007),lin('efe4c8'),.75,M=M,b=.001)
    for e in(-1,1):bx(c+M@A3(0,0,e*(z/2-.002)),(x,y,.004),col,.9,M=M,b=.001)
    bx(c+M@A3(0,-y/2+.002,0),(x,.005,z),col*1.04,.95,M=M,b=.002)
BKC=[lin(q) for q in('a4553f','6f7f63','c9a45c','5f7386','8a5a48','d9c9a4','7a6a80','b98a6a','4f6a64','c4b28c')]
def pile(x,y,z,n,yaw=0.,w=.24):
    for k in range(n):t=R.uniform(.022,.050);book((x+R.normal(0,.006),y+R.normal(0,.006),z+t/2),(w*R.uniform(.82,1.05),.17*R.uniform(.9,1.1),t),BKC[R.integers(10)]*R.uniform(.9,1.08),rz(yaw+R.normal(0,.07)));z+=t
    return z
def rowbooks(x0,x1,y,z,hm=.25,lean=True,d=.17):
    """站着的一排书，书脊朝街"""
    x=x0
    while x<x1-.02:
        t=R.uniform(.020,.045);h=hm*R.uniform(.76,1.);c=BKC[R.integers(10)]*R.uniform(.88,1.08)
        if lean and R.random()<.035 and x<x1-.16:x+=.03;M=tilt((0,1,0),-.22);bx((x+t/2+.03,y,z+h/2),(t,d,h),c,.85,M=M,b=.003);x+=t+.075;continue
        bx((x+t/2,y,z+h/2),(t-.002,d*R.uniform(.88,1.),h),c,.85,b=.004)
        if R.random()<.45:
            for q in(.16,.80):bx((x+t/2,y-d/2-.0005,z+h*q),(t-.004,.006,.008),lin('d9b86a'),.95,b=.001)
        x+=t
    return x
def openbook(c,w,M):
    """摊开的本子，两页微微鼓起"""
    c=A3(*c);bx(c-M@A3(0,0,.008),(w*1.04,w*.70,.008),lin('8a5238'),.8,M=M)
    for e in(-1,1):
        n=9;P=np.array([[c+M@A3(e*w/2*u,(v-.5)*w*.66,.004+.030*np.sin(min(1,u*2.2)*pi/2)*(1-u*.7)) for u in np.linspace(0,1,n)] for v in(0,.33,.66,1)]);tri(G,P.reshape(-1,3),grid(P),lin('f6eed8'),np.tile(np.linspace(.55,1,n),4),np.tile(M@A3(0,-.2,1),(4*n,1)))
def lampstand(at,c,h=.42,on=True,kind=0):
    """台灯。kind 0 圆锥罩  1 弯臂  2 玻璃球"""
    at=A3(*at);rev(at,[(.075,0),(.078,.010),(.060,.022),(.014,.034),(.010,.05)],BR if kind!=1 else IRN,.95,24,gloss=.7);wm=A3(2.6,1.9,1.05)
    if kind==0:
        tubeg([at+[0,0,.04],at+[0,0,h*.72]],.009,BR,.95,10);rev(at+[0,0,h*.62],[(.13,0),(.075,h*.36),(.070,h*.36),(.122,.0)],np.array([c*1.5,c*1.35,c*1.0,c*2.0]) if on else c,1.,30);on and ball(at+[0,0,h*.72],.032,wm,1.,G,1.)
    elif kind==1:
        p=[at+[0,0,.04],at+[-.09,0,h*.55],at+[.05,0,h*.95],at+[.13,0,h*.90]];tubeg(p[:2],.007,IRN,.9,8);tubeg(p[1:],.007,IRN,.9,8);[ball(q,.013,BR,1.,G,1.) for q in p[1:3]];rev(p[3]+[.02,0,-.03],[(.075,-.07),(.055,-.02),(.022,.015),(0,.02)],c,.95,26,gloss=.5);on and ball(p[3]+[.02,0,-.085],.028,wm,1.,G,1.)
    else:
        tubeg([at+[0,0,.04],at+[0,0,h*.5]],.010,BR,.95,10);t=np.linspace(-pi/2,pi/2,10);rev(at+[0,0,h*.72],[(.095*np.cos(a),.095*np.sin(a)) for a in t],np.array([c*(2.2 if on else 1.)]*10),1.,28)
def candle(at,r,h,c,lit=True):
    at=A3(*at);rev(at,[(r,0),(r,h*.96),(r*.93,h),(r*.7,h*.985),(0,h*.975)],np.array([c,c*1.1,c*1.15,c*1.3,c*1.3]) if lit else c,np.array([.55,.95,1,1,1]),18,gloss=.25);tubeg([at+[0,0,h*.97],at+[.002,0,h+.014]],.0014,lin('4a3a2c'),.9,3)
    if lit:rev(at+[.002,0,h+.010],[(0,0),(.006,.008),(.0075,.018),(.004,.034),(0,.050)],np.array([[2.2,1.1,.4],[3.2,2.0,.8],[3.6,2.6,1.2],[3.2,2.0,.8],[2.6,1.3,.4]]),1.,10)
def sheetcloth(P,col,ao=.9):
    P=np.array(P,float);h,w=P.shape[:2];N=smooth_n(P.reshape(-1,3),np.array(grid(P)));N*=np.sign(N[:,1].mean()*-1+1e-9) if abs(N[:,1].mean())>abs(N[:,2].mean()) else np.sign(N[:,2].mean());tri(G,P.reshape(-1,3),grid(P),col,ao,N)
def curtain(x0,x1,y,z0,z1,col,n=None):
    """一截打褶的布帘"""
    nx=int((x1-x0)/.018)+2;k=(x1-x0)/.11;u=np.linspace(0,1,nx);sheetcloth([[(x0+(x1-x0)*a,y+.016*np.sin(a*k*2*pi)*(.4+.6*v),z1+(z0-z1)*v) for a in u] for v in np.linspace(0,1,7)],np.array([col*(.86+.16*np.sin(a*k*2*pi+pi)) for v in range(7) for a in u]))
def tcloth(x,y,h,r,col):
    """圆桌布：垂下来有褶"""
    n=60;a=np.arange(n+1)*2*pi/n;P=[]
    for q,z in((0,0),(.6,0),(.97,0),(1.02,-.02),(1.05,-.14),(1.10,-.27)):P.append([(x+np.cos(t)*r*q*(1+(.05*np.sin(t*9)*(-z/.27) if z<0 else 0)),y+np.sin(t)*r*q*(1+(.05*np.sin(t*9)*(-z/.27) if z<0 else 0)),h+z) for t in a])
    P=np.array(P);T=grid(P);N=smooth_n(P.reshape(-1,3),np.array(T));N*=np.sign((N*(P.reshape(-1,3)-[x,y,h-.4])).sum(1))[:,None];tri(G,P.reshape(-1,3),T,col,np.repeat([1,1,1,.95,.8,.65],n+1),N)
def rug(x,y,w,d,c1,c2):
    bx((x,y,.006),(w,d,.012),c1,.9);bx((x,y,.0075),(w-.16,d-.16,.012),c2,.9);bx((x,y,.009),(w-.24,d-.24,.012),c1*1.05,.9)
def berrybasket(at,r,kind='草莓'):
    at=A3(*at);h=r*.55;basketg(at,r,h);c={'草莓':lin('cf4438'),'蓝莓':lin('4f5a86'),'覆盆子':lin('b83a55')}[kind];n=46
    for i in range(n):
        q=np.sqrt(i/n);a=i*2.39996;p=at+[np.cos(a)*q*r*.86,np.sin(a)*q*r*.86,h*.95+.028*(1-q*q)];s=.019 if kind=='草莓' else .011
        if kind=='草莓':M=tilt((R.normal(),R.normal(),.1),R.uniform(.6,2.4));rev(p,[(0,-s*1.35),(s*.55,-s*.8),(s*.95,-s*.05),(s,s*.45),(s*.6,s*.85),(0,s*.8)],c*R.uniform(.88,1.1),np.linspace(.8,1,6),10,tilt=M,gloss=.5);lf(p+M@A3(0,0,s*.8),M@A3(.8,.3,.4),.022,.008,GN[1],.9,.3);lf(p+M@A3(0,0,s*.8),M@A3(-.7,-.3,.4),.022,.008,GN[1],.9,.3)
        else:ball(p,s,c*R.uniform(.85,1.15),1.,G,.9)
def boxtray(x,y,z,w,d,col=OAKL,h=.05):
    bx((x,y,z+.006),(w,d,.012),col*.85,.7)
    for e in(-1,1):bx((x+e*(w/2-.006),y,z+h/2),(.012,d,h),col,.9);bx((x,y+e*(d/2-.006),z+h/2),(w,.012,h),col,.9)
# ---- 17645 果酱和水果 ----
JAM=[lin(q) for q in('b5342e','d98a2e','6d2f4e','e0b23c','a33a4a','c9623a')]
def jam(at,k,s=1.):
    at=A3(*at);c=JAM[k%6];r,h=.045*s,.105*s;rev(at,[(r*.9,0),(r,.006),(r,h*.80),(r*.82,h*.90),(0,h*.90)],np.array([c*.75,c,c*1.18,GLS,GLS]),np.array([.6,.9,1,1,1]),20,gloss=.9)
    n=20;a=np.arange(n)*2*pi/n;clo=[lin('efe2c6'),lin('d9b9a0'),lin('b9c2a6')][k%3];rev(at,[(0,h*1.05),(r*.80,h*1.04),(r*.90,h*.93),(r*1.22,h*.80)],clo,np.array([1,1,.9,.8]),24,wob=lambda t,i:.06*np.cos(t*8)*(i==3));ring(at+[0,0,h*.915],r*.90,.0035*s,lin('a5634a'),1.,18)
def s17645():
    base_room()
    for w in SW:
        for j,z in enumerate((1.03,1.42)):
            slab(w['中'],.28,z,w['宽']+.06,.26,.022,OAKL);n=5
            for i in range(n):
                for b in range(2):jam((w['中']-w['宽']/2+.085+(w['宽']-.17)*i/(n-1),.22+.115*b,z),i+j*2 if j==0 else i*2+1,1.05+.12*(i%2))
        tubeg([(w['中']-w['宽']/2-.05,.28,2.12),(w['中']+w['宽']/2+.05,.28,2.12)],.008,OAKD,.9,8)
        for i in range(5): # 晾着的橙片
            x=w['中']-.30+.15*i;tubeg([(x,.28,2.12),(x,.28,1.98)],.0015,lin('cdb887'),.9,3);rev(A3(x,.28,1.94),[(0,-.004),(.036,-.004),(.040,0),(.036,.004),(0,.004)],np.array([lin('eda544'),lin('f2c26a'),lin('d9822e'),lin('f2c26a'),lin('eda544')]),1.,20,tilt=rx(pi/2)@np.eye(3))
    # 里面：铜锅在炉上煮着，后墙一架子果酱
    y=RM[3]-.12;shelf(-2.0,-.55,y,[.55,.90,1.25,1.60,1.95],.26,OAK);[jam((-1.90+.128*i,y-.13-.0*b,.55+.35*j),(i//3+j)%6,1.1) for j in range(5) for i in range(11) for b in(0,)]
    counter(.55,2.0,3.35,.88,.60,OAKL);p=A3(1.25,3.32,.90);rev(p,[(.17,0),(.21,.02),(.245,.12),(.25,.19),(.262,.195),(.24,.195),(.225,.11),(0,.09)],np.array([CO]*6+[CO*.8]*2),np.array([.6,.8,.95,1,1,1,.6,.5]),40,gloss=.9);rev(p+[0,0,.135],[(0,0),(.232,0)],JAM[0]*1.1,1.,30,gloss=.9);tubeg([p+[.05,0,.13],p+[.19,-.04,.42]],.011,OAK,.95,8)
    for e in(-1,1):ring(p+[e*.262,0,.17],.036,.007,BR,1.,14,rx(pi/2))
    table(-1.15,2.05,1.35,.62,.80,OAKL);berrybasket((-1.55,2.0,.80),.16);berrybasket((-1.12,2.08,.80),.15,'蓝莓');[jam((-.80+.10*i,1.93+.11*(i%2),.80),i) for i in range(4)]
    pendant(-1.1,1.9,2.10,.16,lin('d9c9a8'));pendant(1.2,2.9,2.10,.15,lin('d9c9a8'));LAMPS.append((-1.45,.7,2.2));LAMPS.append((1.45,.7,2.2))
    # 门口：石阶两边各一条矮木凳，草莓一边，柠檬和桃一边
    for x0,x1 in((-2.42,-1.36),(1.36,2.42)):
        g=gz((x0+x1)/2);slab((x0+x1)/2,-.40,g+.34,x1-x0,.50,.04,OAK);[bx((x,yy,g+.15),(.05,.05,.34),OAKD,.7) for x in(x0+.09,x1-.09) for yy in(-.58,-.22)]
        for i in range(3):
            x=x0+.19+.34*i
            if x0<0:berrybasket((x,-.50,g+.34),.135,('草莓','草莓','覆盆子')[i]);i<2 and berrybasket((x+.17,-.25,g+.34),.125,('蓝莓','草莓')[i])
        if x0>0:bin_(x0+.27,.50,-.63,g+.35,'柠檬',d=.44,rise=.12);bin_(x0+.79,.50,-.63,g+.35,'桃',d=.44,rise=.12)
# ---- 17646 蛋糕和水果挞 ----
CK=[lin('f4e9d2'),lin('e9b9ac'),lin('8a5a40'),lin('d9c48a'),lin('b9c69a')]
def cstand(at,r,h,c=None):rev(A3(*at),[(r*.55,0),(r*.56,.008),(r*.16,.030),(r*.10,h*.5),(r*.20,h-.022),(r*.98,h-.014),(r*1.02,h),(0,h)],c if c is not None else lin('f3eee2'),np.array([.5,.7,.7,.8,.7,.8,1,1]),32,gloss=.7)
def cake(at,r,h,c,top='果',cut=True):
    """圆蛋糕：奶油边一圈小花，切开一角看得见夹层"""
    at=A3(*at);a0,a1=(-1.95,-1.25) if cut else (0,0);A=np.linspace(a1,a0+2*pi,44) if cut else np.linspace(0,2*pi,44);P=[];Q=[(r*.98,0),(r,h*.08),(r,h*.92),(r*.97,h),(0,h)]
    P=np.array([[at+[np.cos(a)*q,np.sin(a)*q,z] for a in A] for q,z in Q]);N=np.array([[(np.cos(a),np.sin(a),0) if i<3 else (0,0,1.) for a in A] for i in range(5)]).reshape(-1,3);tri(G,P.reshape(-1,3),grid(P),c,np.repeat([.6,.8,1,1,1],44),N,np.tile([.2,0],(5*44,1)))
    if cut:
        SP=lin('e9c98a')
        for a,s in((a0,1),(a1,-1)):
            d=A3(np.cos(a),np.sin(a),0);nn=A3(-np.sin(a),np.cos(a),0)*s;m=9;P=np.array([[at+d*r*u*.985+[0,0,h*v] for u in(0,.5,1)] for v in np.repeat(np.linspace(0,1,m//2+1),2)[:m]]);C=np.repeat([[SP,c,SP,lin('c9483e') if top=='果' else c,SP][(k//2)%5] for k in range(m)],3,0);tri(G,P.reshape(-1,3),grid(P),C,.85,np.tile(nn,(m*3,1)))
    n=16
    for i in range(n):
        a=A[0]+.12+(A[-1]-A[0]-.24)*i/(n-1);p=at+[np.cos(a)*r*.86,np.sin(a)*r*.86,h];rev(p,[(.021,0),(.020,.010),(.010,.022),(0,.030)],up_(c,1.06),1.,8,wob=lambda t,i:.15*np.cos(t*5));
        if top=='果' and i%2==0:ball(p+[0,0,.034],.014,lin('c23a34'),1.,G,1.)
    if top=='果':
        for i in range(10):
            a=i*2.4;q=np.sqrt(i/10)*r*.55
            if not cut or not(a0-.1<(a+pi)%(2*pi)-pi<a1+.1) or q<.02:ball(at+[np.cos(a)*q,np.sin(a)*q,h+.010],.021,[lin('c23a34'),lin('4f4f80'),lin('c23a34')][i%3],1.,G,.95)
def up_(c,k):return np.minimum(1.4,c*k)
def tart(at,r,k):
    at=A3(*at);rev(at,[(r*.80,0),(r,r*.34),(r*1.02,r*.36),(r*.92,r*.36),(r*.88,r*.22),(0,r*.22)],lin('c98f4a'),np.array([.5,.9,1,1,.8,.8]),24,wob=lambda t,i:.04*np.cos(t*14)*(i in(1,2,3)));rev(at+[0,0,r*.27],[(0,.006),(r*.86,0)],lin('f2dc9a'),1.,20,gloss=.7);F_=[[lin('c9372f')]*2,[lin('4d5488')]*2,[lin('eda240'),lin('8fae4e')],[lin('b83a58'),lin('f0c25a')]][k%4]
    for i in range(8):a=i*2*pi/7;q=r*.58 if i<7 else 0;ball(at+[np.cos(a)*q,np.sin(a)*q,r*.36],r*.235,F_[i%2],1.,G,.9)
def cupcake(at,c,k):
    at=A3(*at);rev(at,[(.024,0),(.034,.042),(0,.042)],lin('c99a62'),np.array([.6,.95,.9]),16,wob=lambda t,i:.06*np.cos(t*12)*(i==1));p=[(.036,.040),(.040,.050),(.030,.062),(.031,.068),(.021,.079),(.020,.084),(.008,.097),(0,.100)];rev(at,p,c,np.linspace(.8,1,8),20,wob=lambda t,i:.06*np.cos(t*6+i*1.2),gloss=.2);ball(at+[0,0,.104],.010,[lin('c23a34'),lin('4d5488')][k%2],1.,G,1.)
def s17646():
    base_room();xa,xb=-.08,2.14;c=1.03
    slab(c,.36,.58,2.24,.52,.03,lin('f1ece0'));slab(c,.60,.98,2.24,.26,.022,lin('f1ece0'));[bx((x,.60,.78),(.022,.24,.38),lin('d9cdb4'),.7) for x in(xa+.06,c,xb-.06)]
    cstand((.24,.36,.58),.155,.16);cake((.24,.36,.74),.135,.12,CK[0]);cstand((1.03,.34,.58),.185,.10);cake((1.03,.34,.68),.165,.16,CK[1],'花');cstand((1.80,.36,.58),.155,.16);cake((1.80,.36,.74),.135,.11,CK[2],'果')
    [tart((x,yy,.58),.050,k) for k,(x,yy) in enumerate(((.55,.22),(.68,.30),(.56,.40),(.72,.17),(1.34,.22),(1.47,.30),(1.35,.40),(1.51,.17)))]
    for i in range(12):cupcake((xa+.12+.18*i,.56,.98),[CK[0],CK[1],CK[3],CK[4]][i%4],i);cupcake((xa+.21+.18*i,.66,.98),[CK[1],CK[0],CK[4],CK[3]][i%4],i) if i<11 else 0
    # 冷柜：玻璃柜里两层，一格一种
    counter(-.10,2.25,2.10,.62,.62,lin('d9c7a4'),lin('f1ece0'))
    for x in(-.10,2.25):
        for yy in(1.82,2.38):tubeg([(x,yy,.62),(x,yy,1.18)],.010,BR,.95,8)
    for yy in(1.82,2.38):tubeg([(-.10,yy,1.18),(2.25,yy,1.18)],.010,BR,1.,8)
    slab(1.075,2.10,1.20,2.40,.62,.022,lin('f1ece0'));slab(1.075,2.14,.90,2.30,.42,.010,GLS)
    for i in range(11):
        for b in range(3):tart((.04+.21*i,1.92+.16*b,.625),.058,i//3)
    for i in range(14):
        for b in range(2):x,yy=.02+.165*i,2.05+.15*b;q=[lin('8a5a40'),lin('f0d9a4'),lin('b9c69a'),lin('e3b0a0')][i//4];bx((x,yy,.925),(.085,.10,.050),q,.95,b=.006);bx((x,yy,.953),(.087,.102,.012),up_(q,1.35),1.,b=.004);ball(A3(x,yy,.967),.013,lin('c23a34'),1.,G,1.)
    cstand((.35,2.1,1.20),.13,.13);cake((.35,2.1,1.33),.115,.10,CK[3],'果',False)
    # 后墙：扎着丝带的空盒子、打蛋盆
    y=RM[3]-.12;shelf(.0,2.25,y,[.95,1.35,1.75],.28,lin('d9c7a4'),top=2.12)
    for j in range(3):
        for i in range(6):
            x=.20+.37*i;h=.15 if j==0 else .11;q=[lin('f0e6d0'),lin('e3c9b8'),lin('cdd3bb')][(i+j)%3];bx((x,y-.15,.95+.40*j+h/2),(.24,.22,h),q,.95,b=.004);bx((x,y-.15,.95+.40*j+h/2),(.026,.226,h+.004),lin('b9705a'),1.);j and bx((x,y-.15,.95+.40*j+h+.05),(.20,.19,.10),q*.97,.95)
    pendant(.35,.9,2.18,.13,lin('e9dcc4'));pendant(1.70,.9,2.18,.13,lin('e9dcc4'));pendant(1.05,2.2,2.02,.17,lin('e9dcc4'));LAMPS.append((-1.0,2.6,2.2))
# ---- 17371 坐下来吃饭的餐厅 ----
def setting(x,y,h,food,yaw=0.):
    plate((x,y,h),.125);at=A3(x,y,h+.012)
    if food=='鱼':P=bez(at+[-.075,0,.016],at+[0,.02,.018],at+[.085,-.005,.016],14);stem(P,[.004,.016,.023,.027,.028,.027,.025,.022,.018,.014,.010,.007,.016,.022],lin('c98f56'),.95,G,10);[lf(at+[.02*i,.055,.01],(R.normal(),1,.6),.05,.014,GN[i%3],1.,.4) for i in range(-2,3)];rev(at+[.03,-.06,.012],[(0,-.004),(.024,-.004),(.026,0),(.024,.004),(0,.004)],lin('f2d25a'),1.,16)
    elif food=='汤':bowl(at,.095,CRM,CRM);rev(at+[0,0,.058],[(0,0),(.084,0)],lin('c9703a'),1.,24,gloss=.8);[ball(at+[.03*np.cos(a),.03*np.sin(a),.058],.007,GN[1],1.,G,1.) for a in(0,2,4)]
    elif food=='面':
        for i in range(16):a=i*.8;t=np.linspace(0,1,9);tubeg(at+np.c_[np.cos(a+t*4)*(.025+.035*(i%3)/2),np.sin(a+t*4)*(.025+.035*(i%3)/2),.010+.022*np.sin(t*3+i)*.6+.018*(1-(i%3)/2)],.0032,lin('ecd08a'),.95,4)
        [ball(at+[.028*np.cos(a),.028*np.sin(a),.040],.013,lin('c2452f'),1.,G,1.) for a in(1,3,5)];lf(at+[0,0,.045],(.3,.2,.6),.035,.014,GN[1],1.,.3)
    for e,c_ in((-1,0),(1,1)):bx((x+e*.165,y,h+.004),(.016,.17,.006),lin('c4c8c8'),1.);bx((x+e*.165,y+.06,h+.0045),(.022 if e<0 else .016,.05,.007),lin('c4c8c8'),1.)
def glasscup(at,r,h,c):rev(A3(*at),[(r*.62,0),(r*.64,.004),(r*.10,.010),(r*.09,h*.45),(r*.7,h*.58),(r,h*.80),(r*.92,h)],np.array([GLS]*4+[c,c,GLS]),1.,20,gloss=.9)
def bistro(x,y,cloth_,foods,r=.40,chairs=((-1,0),(1,0))):
    h=.75;tubeg([(x,y,0),(x,y,h)],.03,OAKD,.7,12);rev(A3(x,y,0),[(.20,0),(.20,.02),(.05,.05)],OAKD,.6,20);tcloth(x,y,h,r,cloth_)
    for (a,b),f in zip(chairs,foods):setting(x+a*.23,y+b*.23,h+.002,f);glasscup((x+a*.16+.02,y+.21,h),.035,.15,lin('b9574a'));chair(x+a*(r+.25),y+b*(r+.25),{(-1,0):pi/2,(1,0):-pi/2,(0,1):0.,(0,-1):pi}[(a,b)],OAK,lin('8f9a7c'))
    rev(A3(x,y+.02,h),[(.028,0),(.030,.01),(.024,.06),(.012,.09),(.016,.10)],lin('8fa39a'),.95,18,gloss=.6);[daisy(A3(x+.02*np.cos(a),y+.02+.02*np.sin(a),h+.19+.02*np.sin(a*3)),A3(np.cos(a)*.4,np.sin(a)*.4-.2,1),.026,lin('f4ead2'),lin('e2b24e')) or tubeg([(x,y+.02,h+.09),(x+.02*np.cos(a),y+.02+.02*np.sin(a),h+.185)],.0018,GN[1],.9,3,L) for a in(0,2.1,4.2)]
def pan(at,r,M,c=CO,ln=None):
    ln=ln or r*1.5;at=A3(*at);rev(at,[(0,0),(r*.86,0),(r,r*.42),(r*1.02,r*.43),(r*.96,r*.42),(r*.83,.010),(0,.010)],np.array([c]*4+[lin('d9d2c4')]*3),np.array([.9,.95,1,1,.9,.7,.7]),32,tilt=M,gloss=.9);tubeg([at+M@A3(0,r*.98,r*.36),at+M@A3(0,r+ln,r*.52)],.010,IRN,.95,8)
def s17371():
    base_room();LN_=lin('f1e7d2');y=RM[3]
    for x,cc,fo in((-4.15,LN_,('鱼','汤')),(-2.55,lin('d9b9a0'),('面','汤')),(-.95,LN_,('面','鱼')),(.62,lin('d9b9a0'),('汤','面'))):bistro(x,.98,cc,fo,.38)
    bistro(4.30,1.05,LN_,('鱼','面'),.38,((-1,0),(0,1)))
    # 后面敞开的厨房：灶台、排烟罩、一排由大到小的铜锅
    counter(-4.75,-.30,2.72,.98,.42,OAK,lin('d9cfba'));bx((-3.1,y-.33,.45),(2.0,.50,.90),lin('4f5254'),.7);bx((-3.1,y-.33,.915),(2.04,.54,.04),lin('6a6e70'),.95);[bx((-3.75+.65*i,y-.60,.52),(.52,.02,.44),lin('5d6163'),.9,b=.01) for i in range(3)];[tubeg([(-3.95+.65*i,y-.63,.70),(-3.55+.65*i,y-.63,.70)],.010,BR,1.,8) for i in range(3)]
    for i,(q,h) in enumerate(((.15,.24),(.12,.15),(.17,.20))):p=A3(-3.78+.66*i,y-.33,.935);rev(p,[(q*.95,0),(q,.01),(q,h),(q*1.04,h+.006),(q*.95,h),(q*.93,.03),(0,.03)],CO,np.array([.6,.8,1,1,.8,.5,.5]),30,gloss=.9);rev(p+[0,0,h-.03],[(0,0),(q*.93,0)],[lin('b9632e'),lin('e3d3a4'),lin('8f9a4e')][i],1.,24,gloss=.6);[ring(p+[e*q*1.05,0,h*.75],.028,.006,BR,1.,12,rx(pi/2)) for e in(-1,1)]
    P=[[(-4.20,y-.72,1.92),(-2.0,y-.72,1.92),(-2.0,y-.12,1.92),(-4.20,y-.12,1.92)]];bx((-3.1,y-.42,1.92),(2.24,.62,.10),CO*.95,.95);
    HD=np.array([[(-4.18,y-.72,1.97),(-2.02,y-.72,1.97),(-2.02,y-.10,1.97),(-4.18,y-.10,1.97)],[(-3.50,y-.46,2.45),(-2.70,y-.46,2.45),(-2.70,y-.10,2.45),(-3.50,y-.10,2.45)],[(-3.46,y-.44,2.92),(-2.74,y-.44,2.92),(-2.74,y-.10,2.92),(-3.46,y-.10,2.92)]])
    for j in(0,1):
        for i in(0,1,3):V=np.array([HD[j][i],HD[j][(i+1)%4],HD[j+1][(i+1)%4],HD[j+1][i]]);n=unit(np.cross(V[1]-V[0],V[3]-V[0]));tri(G,V,[(0,1,2),(0,2,3)],CO*.92,[.95,.95,.8,.8],np.tile(n*(-1 if n@A3(0,-1,0)<-.2 or (i==1 and n[0]<0) or (i==3 and n[0]>0) else 1),(4,1)),np.tile([.6,0],(4,1)))
    bx((-3.1,y-.73,1.99),(2.20,.02,.03),BR,1.)
    tubeg([(-1.85,y-.30,1.98),(-.35,y-.30,1.98)],.010,BR,1.,8)
    for i in range(6):r=.135-.014*i;x=-1.72+.25*i;tubeg([(x,y-.30,1.98),(x,y-.30,1.92)],.003,IRN,.9,4);pan((x,y-.28,1.92-r-.20),r,rx(pi/2),CO,.17)
    shelf(-1.95,-.30,y-.10,[.40,.78,1.18],.26,OAKL,top=1.50);[plate((-1.72+.27*i,y-.24,.42+.38*j+.012*k),.105) for i in range(6) for j in range(2) for k in range(5)];[bottle((-1.80+.155*i,y-.24,1.18),.034,.26,[lin('5f7a4e'),lin('8a3a35'),lin('c9a85c')][i%3]) for i in range(10)]
    counter(2.2,4.9,3.25,1.02,.45,OAK);[bottle((2.42+.13*i,3.36,1.03),.034,.27,[lin('8a3a35'),lin('5f7a4e')][i%2]) for i in range(8)];[glasscup((3.62+.10*i,3.24+.10*b,1.03),.034,.14,GLS) for i in range(8) for b in range(2)];framepic((3.4,y-.13,1.85),.60,.42,1);framepic((4.35,y-.13,1.80),.40,.52,0)
    for x in(-4.15,-2.55,-.95,.62):pendant(x,.98,1.78,.19,lin('b9705a'))
    pendant(4.3,1.05,1.78,.19,lin('b9705a'));LAMPS[:]=[LAMPS[0],LAMPS[2],LAMPS[4],(-3.1,3.0,1.9)]
# ---- 17370 文具 ----
PCL=[lin(q) for q in('b9483c','d9893a','e3bf4a','7f9a4a','4f8a7c','4f6f9a','7a5f8e','8a5a40')]
def pencil(a,d,ln,c,r=.0048):
    a=A3(*a);d=unit(A3(*d));p=lambda t:a+d*t;tubeg([a,p(ln*.86)],r,c,.95,6);stem(np.array([p(ln*.86),p(ln*.95),p(ln)]),np.array([r,r*.4,r*.1]),lin('e3c292'),1.,G,6);ball(p(ln*.985),r*.45,c*.8,1.,G,1.)
def penjar(at,r,h,n,cs,jc):
    at=A3(*at);rev(at,[(r*.9,0),(r,.006),(r,h),(r*.92,h),(r*.88,.02)],jc,np.array([.6,.8,1,.9,.4]),24,gloss=.6)
    for i in range(n):a=i*2.39996;q=np.sqrt((i+.5)/n)*r*.78;pencil(at+[np.cos(a)*q*.7,np.sin(a)*q*.7,.02],(np.cos(a)*q*1.7,np.sin(a)*q*1.7,.17),R.uniform(.165,.185)+h*.25,cs[i%len(cs)] if len(cs)<9 else cs[i])
def star3(at,r,c,yaw):
    """折出来的纸星星"""
    at=A3(*at);M=rz(yaw);o=[]
    for i in range(10):a=pi/2+i*pi/5;q=r if i%2==0 else r*.45;o.append(M@A3(np.cos(a)*q,0,np.sin(a)*q))
    for s in(-1,1):
        t=at+M@A3(0,s*r*.28,0)
        for i in range(10):V=np.array([t,at+o[i],at+o[(i+1)%10]]);n=unit(np.cross(V[1]-V[0],V[2]-V[0]));n*=np.sign(n@(M@A3(0,s,0)));tri(G,V,[(0,1,2)],c*(1. if i%2 else .84),1.,np.tile(n,(3,1)))
def globe(at,r):
    at=A3(*at);rev(at,[(r*.7,0),(r*.72,.012),(r*.18,.035),(r*.10,.07)],OAKD,.9,24,gloss=.4);c=at+[0,0,.07+r*1.08];n,m=30,16;P=[];C=[]
    for j in range(m):
        for i in range(n):b=-pi/2+pi*j/(m-1);a=2*pi*i/n;d=A3(np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b));P.append(d);k=np.sin(a*2+1.3)*np.cos(b*2)+.6*np.sin(a*3+b*4)+.4*np.sin(b*5+a);C.append(lin('d9c48a')*(1-.2*max(0,k-.6)) if k>.35 else lin('7fa9b5'))
    P=np.array(P);M=tilt((0,1,0),.4);tri(G,c+P@M.T*r,grid(P.reshape(m,n,3),True),np.array(C),.95,P@M.T,np.tile([.4,0],(len(P),1)));t=np.linspace(-pi/2-.4,pi/2-.4,20);tubeg([c+A3(np.cos(q)*r*1.10,0,np.sin(q)*r*1.10) for q in t],.0065,BR,1.,8)
def s17370():
    base_room();a,b=SW[0]['中'],SW[1]['中'];NB=[lin(q) for q in('a4553f','5f7386','8f9a6c','d9b25c','8a6a55','c9b89a')]
    for c in(a,b):slab(c,.34,.60,1.30,.50,.03,OAKL);slab(c,.52,.88,1.30,.22,.022,OAKL);[bx((c+e*.60,.52,.74),(.022,.20,.27),OAKD,.6) for e in(-1,1)];tubeg([(c-.62,.30,2.40),(c+.62,.30,2.40)],.006,OAKD,.9,6)
    # 左窗：按颜色排成虹的铅笔，一罐一罐
    for i in range(5):penjar((a-.50+.25*i,.54,.88),.047,.10,15,[PCL[(i*2)%8],PCL[(i*2+1)%8]],[CRM,lin('9fb0ab')][i%2])
    bx((a-.02,.27,.625),(.62,.17,.03),OAKD,.9);[pencil((a-.30+.0235*i,.20,.648),(0,1,0),.155,PCL[int(i*8/25)]*(.85+.12*(i%3)),.0068) for i in range(25)]
    bx((a+.47,.26,.612),(.24,.17,.022),lin('efe8d8'),.9);[rev(A3(a+.385+.056*i,.22+.066*j,.624),[(0,.002),(.018,.002),(.021,.004)],PCL[(i+j*4)%8],1.,14) for i in range(4) for j in range(2)];[tubeg([(a-.52+.03*i,.18,.625),(a-.50+.03*i,.36,.625)],[.004,.0055],[OAK,OAKD,lin('b9574a')][i],.95,6) for i in range(3)]
    for i in range(6):x=a-.52+.21*i;z=2.05+.13*np.sin(i*1.9);tubeg([(x,.30,2.40),(x,.30,z+.07)],.0012,CRM,1.,3);star3((x,.30,z),.075,[lin('e6c46a'),CRM,lin('d99a86'),lin('9fb7c4')][i%4],.3*np.sin(i*2))
    # 右窗：地球仪、一摞摞本子、墨水瓶
    globe((b-.40,.28,.60),.12)
    for i in range(3):
        z=.60
        for k in range(5-i):z+=.028;book((b-.06+.27*i,.27,z-.014),(.19,.14,.026),NB[(i*2+k)%6],rz(.06*np.sin(k*3+i)))
    for i in range(7):rowx=b-.55+.045*i;bx((rowx,.53,.88+.10),(.036,.15,.20),NB[i%6],.9,b=.004)
    for i in range(6):q=[lin('2f3f5a'),lin('5a2f45'),lin('2f5248'),lin('4a3a30'),lin('8a3a2f'),lin('3a4a6a')][i];p=A3(b-.12+.125*i,.52,.88);bx(p+[0,0,.030],(.062,.062,.060),q*1.25,.95,b=.010);rev(p+[0,0,.06],[(.017,0),(.017,.012),(.021,.013),(.021,.030),(0,.031)],BR,1.,14,gloss=.6)
    for i in range(5):x=b-.48+.24*i;z=2.08+.10*np.sin(i*2.3+1);tubeg([(x,.30,2.40),(x,.30,z+.07)],.0012,CRM,1.,3);star3((x,.30,z),.07,[CRM,lin('9fb7c4'),lin('e6c46a')][i%3],.4*np.sin(i))
    # 后面：一格一格放纸的浅抽屉，上面卷着的纸
    y=RM[3]-.12;x0,x1=-2.45,.35;bx(((x0+x1)/2,y-.20,.55),(x1-x0,.40,1.10),WAL*1.3,.6)
    for i in range(4):
        for j in range(8):c=A3(x0+.35+.70*i,y-.41,.10+.128*j+.03);bx(c,(.66,.025,.112),WAL*1.8,.9,b=.006);bx(c+[0,-.018,0],(.09,.012,.016),BR,1.)
    slab((x0+x1)/2,y-.20,1.13,x1-x0+.04,.44,.035,OAK)
    for r in range(4):
        for i in range(17-r):x=x0+.16+.155*(i+.5*r);c=A3(x,y-.20,1.13+.052+.090*r);rev(c+[0,.18,0],[(.030,0),(.050,0),(.050,.36),(.030,.36),(.028,.02)],[lin('efe6d0'),lin('d9c4a0'),lin('c9b0a4'),lin('b9c2b0'),lin('a9b9c4')][(i+r*2)%5],np.array([.7,.95,1,1,.3]),16,tilt=rx(pi/2))
    counter(1.05,2.45,2.35,.95,.50,OAK);penjar((1.35,2.3,.96),.045,.10,12,PCL,CRM);[book((1.95,2.35,.975+.026*k),(.22,.16,.024),NB[k%6],rz(.1*k)) for k in range(5)]
    pendant(-1.2,1.7,2.10,.17,lin('d9c9a8'));pendant(1.6,2.1,2.05,.17,lin('d9c9a8'));LAMPS.append((a,.75,2.3));LAMPS.append((b,.75,2.3))
# ---- 17372 藤编 ----
CN=[lin('c99f62'),lin('b5894f'),lin('d9b57c'),lin('a57a48')]
def weave(at,prof,col,fine=.014,ribs=22,lid=False,hoop=0):
    """编出来的：横的藤条一圈一圈绕着竖骨，一上一下。prof [(半径,高)] 从下往上"""
    at=A3(*at);pr=np.array(prof,float);L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))];n=max(3,int(L_[-1]/fine));a=np.linspace(0,2*pi,ribs*2+1)
    for k in range(n):s=L_[-1]*k/(n-1);r=np.interp(s,L_,pr[:,0]);z=np.interp(s,L_,pr[:,1]);rr=r+.0035*np.cos(a*ribs/2+pi*(k%2));tubeg(np.c_[np.cos(a)*rr,np.sin(a)*rr,a*0+z]+at,fine*.53,col*(.94+.10*((k//4)%2))*R.uniform(.95,1.05),.55+.42*z/max(.01,pr[-1,1]),4)
    ring(at+[0,0,pr[-1,1]],pr[-1,0],fine*.85,col*1.1,1.,ribs*2)
    if not lid:rev(at+[0,0,pr[0,1]+.01],[(0,0),(pr[0,0]*.97,0)],col*.45,.35,20)
    if hoop:t=np.linspace(0,pi,18);r=pr[-1,0];[tubeg([at+[np.cos(q)*r,e*.008,pr[-1,1]+np.sin(q)*hoop] for q in t],.008,col*.9,.95,6) for e in(-1,1)]
def canechair(x,y,z0,yaw,s=1.,cush=None):
    """藤圈椅"""
    M=rz(yaw);p=lambda a,b,c:A3(x,y,z0)+M@(A3(a,b,c)*s);c=CN[0]
    for k in range(4):a=pi/4+k*pi/2;tubeg([p(np.cos(a)*.24,np.sin(a)*.22,.40),p(np.cos(a)*.27,np.sin(a)*.25,0)],.017*s,c*.9,.8,8)
    for h,q in((.12,.265),(.40,.27)):ring(p(0,0,h),q*s,.012*s,c,.85,30)
    n=13
    for i in range(n):tubeg([p((i-(n-1)/2)*.040,-.24*np.sqrt(max(0,1-((i-(n-1)/2)*.040/.27)**2)),.405),p((i-(n-1)/2)*.040,.24*np.sqrt(max(0,1-((i-(n-1)/2)*.040/.27)**2)),.405)],.012*s,CN[2],.9,5)
    t=np.linspace(-.35,pi+.35,26);top=lambda q:p(np.cos(q)*(.33+.02*np.sin(q)),np.sin(q)*.31,.64+.27*max(0,np.sin(q))**1.4)
    for e in(0,.02):tubeg([top(q)+[0,0,-e*s] for q in t],.013*s,c*1.05,1.,8)
    for i in range(21):q=-.30+(pi+.6)*i/20;b=p(np.cos(q)*.265,np.sin(q)*.245,.41);tubeg([b,(b+top(q))/2+M@A3(np.cos(q)*.02,np.sin(q)*.02,0),top(q)],.0065*s,CN[i%2],.9,5)
    for z in(.52,.60):tubeg([p(np.cos(q)*(.29),np.sin(q)*.27,z+.10*max(0,np.sin(q))) for q in t],.006*s,CN[1],.9,5)
    if cush is not None:rev(p(0,0,.415),[(0,0),(.20*s,.004),(.235*s,.030),(.20*s,.062),(0,.070)],cush,np.array([.4,.6,.9,1,1]),30)
def shade(at,r,h,k,lit=True):
    at=A3(*at);pr=[[(r,0),(r*.92,h*.35),(r*.62,h*.75),(r*.25,h)],[(r*.55,0),(r*.95,h*.30),(r,h*.52),(r*.80,h*.80),(r*.28,h)],[(r,0),(r*.98,h*.55),(r*.30,h*.62)]][k];weave(at,pr,CN[k%3],.013,20,True);tubeg([at+[0,0,pr[-1][1]],at+[0,0,2.92-at[2]]],.003,lin('4a3a2c'),.8,4);lit and ball(at+[0,0,h*.42],.036,A3(3.4,2.4,1.3),1.,G,1.)
    if lit:LAMPS.append((at[0],at[1],at[2]+.02))
def s17372():
    base_room();c=-1.03
    slab(c,.55,.56,2.30,.86,.04,OAK);slab(c,.88,.92,2.30,.34,.03,OAK);[bx((c+e*1.08,.88,.73),(.04,.30,.36),OAKD,.7) for e in(-1,0,1)]
    for i,(x,r,h,o,k) in enumerate(((-1.92,.17,.17,.17,0),(-1.48,.19,.13,0,2),(-1.03,.18,.20,.19,1),(-.58,.19,.12,0,3),(-.14,.16,.18,.17,0))):weave((x,.34,.56),[(r*.78,0),(r*.95,h*.6),(r,h)],CN[k],.013,20,hoop=o)
    for i,(x,r,h) in enumerate(((-1.88,.16,.30),(-1.42,.14,.24),(-.98,.17,.33),(-.52,.14,.25),(-.14,.13,.30))):weave((x,.88,.92),[(r*.7,0),(r,h*.45),(r*.86,h*.85),(r*.70,h)] if i%2==0 else [(r*.8,0),(r,h)],CN[(i+1)%4],.013,20)
    for x,z,k,r in((-1.72,1.92,0,.21),(-1.03,1.80,1,.19),(-.34,1.94,2,.20)):shade((x,.48,z),r,.26,k)
    # 店里：一把圈椅、半只没编完的篮子和一捆藤条，后墙一直堆到天花
    canechair(-.05,2.1,0,.5,1.05,lin('8f9a7c'));stool(-1.55,2.35,0,.40);weave((-1.55,2.35,.40),[(.13,0),(.17,.12)],CN[2],.013,20)
    for i in range(20):a=i*2*pi/20;p=A3(-1.55+.17*np.cos(a),2.35+.17*np.sin(a),.50);tubeg([p,p+[.10*np.cos(a),.10*np.sin(a),.16],p+[.24*np.cos(a),.24*np.sin(a),.22]],.0038,CN[2],.95,4)
    y=RM[3]-.12;shelf(-2.3,.55,y,[.50,1.0,1.5,2.0],.40,OAK,top=2.36)
    for j in range(4):
        x=-2.08
        while x<.42:
            r=R.uniform(.13,.19);h=R.uniform(.16,.34) if j<3 else R.uniform(.15,.26);k=R.integers(3);weave((x,y-.22,.50*(j+1)),[[(r*.8,0),(r,h)],[(r*.7,0),(r,h*.45),(r*.75,h)],[(r*.6,0),(r*1.0,h*.8),(r*1.02,h)]][k],CN[R.integers(4)],.016,16);x+=2*r+.07
    for i in range(26):a=i*2.4;q=.09*np.sqrt(i/26);tubeg([(2.18+np.cos(a)*q,3.9+np.sin(a)*q,0),(2.20+np.cos(a)*q*.6,3.95+np.sin(a)*q*.6,1.1),(2.12+np.cos(a)*q*1.5,4.1+np.sin(a)*q*1.5,2.15)],.007,CN[i%4],.85,5)
    counter(.95,2.35,2.75,.92,.48,OAK);weave((1.3,2.75,.92),[(.11,0),(.14,.10)],CN[0],.013,18)
    # 门口：窗下两摞大篮，一把圈椅；门右边一只插满长藤的高篮
    for x,n,r in((-2.28,3,.24),(-1.62,2,.27)):
        g=gz(x)
        for k in range(n):weave((x,-.40,g+.15*k),[(r*.80,0),(r*.94,.22),(r,.34)],CN[(k+int(x*3))%4],.016,20)
    canechair(-.72,-.52,gz(-.72),-.35,1.,CRM);g=gz(2.36);weave((2.36,-.34,g),[(.15,0),(.19,.28),(.17,.52)],CN[1],.016,18)
    for i in range(9):a=i*2.4;q=.10*np.sqrt(i/9);tubeg([(2.36+np.cos(a)*q,-.34+np.sin(a)*q,g+.05),(2.36+np.cos(a)*q*1.8,-.34+np.sin(a)*q*1.5,g+1.05)],.010,[lin('8a5a38'),CN[0],CN[3]][i%3],.9,7);t=np.linspace(0,pi,8);b=A3(2.36+np.cos(a)*q*1.8,-.34+np.sin(a)*q*1.5,g+1.05);i%2 and tubeg([b+[.045*(1-np.cos(u))*np.cos(a),.045*(1-np.cos(u))*np.sin(a),.05*np.sin(u)] for u in t],.010,CN[0],1.,7)
# ---- 17373 蜡烛 ----
WX=[lin(q) for q in('f3e8cc','e6c887','d9a98f','b9c0a0','a9b3bf','c98468','efdcae')]
def s17373():
    base_room();c=-.99
    # 窗顶两根横杆，成对挂着手工蘸的长蜡，颜色一段一段过渡
    for row,(yy,zz) in enumerate(((.24,2.40),(.44,2.44))):
        tubeg([(c-1.12,yy,zz),(c+1.12,yy,zz)],.011,OAKD,.9,8);n=13
        for i in range(n):
            x=c-1.02+.17*i+.05*row;k=WX[min(6,int((i+row)*7/14.))]
            tubeg([(x-.022,yy,zz-.09),(x-.012,yy,zz-.02),(x,yy,zz+.012),(x+.012,yy,zz-.02),(x+.022,yy,zz-.09)],.0016,CRM,1.,4)
            for e in(-1,1):h=.36+.05*row;rev(A3(x+e*.022,yy,zz-.09-h),[(.005,0),(.0135,.010),(.0145,.05),(.0115,h*.75),(.0065,h*.97),(0,h)],k*R.uniform(.96,1.04),np.array([.8,.95,1,1,1,1]),12,gloss=.3)
    slab(c,.34,.58,2.24,.52,.035,OAK);slab(c,.52,.86,2.24,.24,.024,OAK);[bx((c+e*1.05,.52,.72),(.026,.22,.27),OAKD,.6) for e in(-1,0,1)]
    for i,(x,yy,r,h,k,l) in enumerate(((-1.95,.26,.045,.20,0,1),(-1.82,.34,.045,.13,0,1),(-1.70,.24,.040,.09,1,1),(-1.36,.26,.050,.17,2,1),(-1.23,.35,.045,.24,6,1),(-1.10,.25,.045,.11,2,0),(-.80,.26,.050,.21,3,1),(-.67,.34,.045,.14,3,0),(-.55,.24,.040,.09,4,1),(-.24,.26,.050,.18,5,1),(-.10,.33,.045,.12,5,0))):candle((x,yy,.58),r,h,WX[k],bool(l))
    for i in range(4): # 玻璃罩灯
        x=c-.84+.56*i;p=A3(x,.52,.86);bx(p+[0,0,.012],(.15,.15,.024),IRN,.9);bx(p+[0,0,.255],(.15,.15,.02),IRN,.95);[tubeg([p+[a*.066,b*.066,.02],p+[a*.066,b*.066,.25]],.005,IRN,.9,5) for a in(-1,1) for b in(-1,1)];rev(p+[0,0,.265],[(.09,0),(.03,.055),(.028,.075),(0,.08)],IRN,.95,4,tilt=rz(pi/4));ring(p+[0,0,.365],.022,.0035,IRN,1.,14,rx(pi/2));candle(p+[0,0,.024],.030,.12,WX[0]);LAMPS.append((x,.46,1.05)) if i in(0,3) else 0
    # 里面：熔蜡的双层铜锅和蘸蜡架，墙边一排排晾着
    counter(-2.2,-.45,2.55,.88,.62,OAK,lin('8f9091'))
    for i,q in enumerate((0,2,3)):
        p=A3(-1.95+.55*i,2.50,.88);rev(p,[(.14,0),(.17,.015),(.17,.24),(.178,.245),(.165,.245),(.16,.18),(0,.18)],CO,np.array([.6,.85,1,1,.9,.6,.5]),32,gloss=.9);rev(p+[0,0,.205],[(0,0),(.163,0)],WX[q]*.95,1.,28,gloss=1.)
    for x in(-2.15,-.5):tubeg([(x,2.82,.88),(x,2.82,1.72)],.012,OAKD,.85,8)
    tubeg([(-2.15,2.82,1.72),(-.5,2.82,1.72)],.012,OAKD,.95,8)
    for i in range(14):x=-2.08+.115*i;rev(A3(x,2.82,1.30),[(.004,0),(.012,.01),(.013,.05),(.010,.30),(0,.40)],WX[(i//5)*2%7],1.,10,gloss=.3);tubeg([(x,2.82,1.70),(x,2.82,1.72)],.0015,CRM,1.,3)
    y=RM[3]-.12;shelf(-2.25,.55,y,[.42,.80,1.18,1.56,1.94],.26,OAK,top=2.26)
    for j in range(5):
        for i in range(15):
            x=-2.12+.182*i;k=(j*2+i//4)%7
            if j in(1,3):bx((x,y-.14,.42+.38*j+.055),(.15,.13,.11),WX[k]*.95,.95,b=.012)
            else:candle((x,y-.13,.42+.38*j),.032+.008*((i+j)%2),.12+.12*(((i*3+j)%4)/3),WX[k],False)
    table(1.35,2.45,1.0,.60,.80,OAKL);[candle((1.02+.12*i,2.35+.10*(i%2),.80),.026,.10+.03*(i%3),WX[i%7],i%3==0) for i in range(6)];LAMPS.append((-1.3,2.2,1.9));LAMPS.append((1.3,2.2,1.6))
# ---- 17375 大面包店：整面墙的面包 ----
def roll(at,r,k=0):
    c=[lin('d79a4c'),lin('c98a45'),lin('b9743a')][k%3]*R.uniform(.92,1.08);rev(A3(*at),[(r*.80,0),(r*.98,r*.16),(r,r*.38),(r*.86,r*.66),(r*.55,r*.86),(r*.2,r*.93),(0,r*.94)],np.array([c*.8,c*.95,c,c*1.08,c*1.12,c*1.12,c*1.12]),np.array([.5,.7,.9,1,1,1,1]),20,wob=lambda t,i:.05*np.cos(t*5)*(i in(3,4)) if k==2 else 0,gloss=.35)
    for i in range(12 if k==2 else 0):a=i*2.4;q=r*.62*np.sqrt(i/12);ball(A3(*at)+[np.cos(a)*q,np.sin(a)*q,r*(.95-.25*(q/r)**2)],.0035,CRM,1.,G,.6)
def bague(p0,d,ln,r=.030):
    p0=A3(*p0);d=unit(A3(*d));n=14;t=np.linspace(0,1,n);P=p0+d*t[:,None]*ln;stem(P,r*np.sin(pi*(.08+.86*t))**.4,CR_*R.uniform(.9,1.1),.9,G,9)
    for k in range(5):o=P[2+k*2];tubeg([o+[-.018,-r*.93,-.014],o+[.018,-r*.93,.014]],.0058,FL_,1.,4)
def sack(x,y,r,h,c=lin('d9c9a8')):
    rev(A3(x,y,0),[(r*.86,0),(r*1.02,h*.10),(r*1.06,h*.45),(r*.98,h*.80),(r*1.06,h*.93),(r*1.10,h*.97),(r*1.02,h*.99),(r*.92,h*.90)],c,np.array([.4,.65,.9,.95,1,1,.8,.6]),34,wob=lambda t,i:.035*np.sin(t*5+i)+.02*np.sin(t*11));rev(A3(x,y,h*.88),[(0,.055),(r*.45,.035),(r*.90,0)],lin('f4ead2'),1.,24)
def s17375():
    base_room();y=RM[3]-.12
    # 后墙：木格从腰高排到天花，一格一种面包
    x0,x1=-.40,4.60;shelf(x0,x1,y,[.62,1.02,1.42,1.82],.42,OAK,div=5,top=2.28)
    for j in range(4):
        z=.62+.40*j
        for d in range(5):
            xa=x0+.05+1.0*d;k=(j*2+d)%5
            if k==0:[round_loaf((xa+.16+.29*i,y-.24,z),.135) for i in range(3)]
            elif k==1:[loaf((xa+.45,y-.34+.13*b,z+.09*(b>1)),.80,.060,6,0,.78) for b in range(2)];loaf((xa+.45,y-.27,z+.088),.78,.058,6,0,.78)
            elif k==2:[loaf((xa+.10+.115*i,y-.24,z),.30,.055,3,pi/2,.80,lin('a8733a')) for i in range(8)]
            elif k==3:[round_loaf((xa+.10+.20*i,y-.30+.17*b,z),.085) for i in range(5) for b in range(2)]
            else:[loaf((xa+.13+.22*i,y-.25,z),.34,.082,2,pi/2,1.05,lin('b9803f')) for i in range(4)]
    # 长柜台，台上一篮一篮，柜台后插着长棍
    counter(.10,4.35,3.45,.96,.60,OAK,lin('e3d9c4'))
    for i,x in enumerate((.55,1.25)):basketg(A3(x,3.42,.96),.20,.11);[croissant((x+.09*np.cos(a),3.42+.08*np.sin(a),1.05+.02*(q%2)),.95,a) for q,a in enumerate(np.arange(7)*2.4)]
    for x in(2.35,2.75,3.15):basketg(A3(x,3.42,.96),.15,.24);[bague((x+np.cos(i*2.4)*.09*np.sqrt(i/10),3.42+np.sin(i*2.4)*.09*np.sqrt(i/10),1.0),(np.cos(i*2.4)*.16,np.sin(i*2.4)*.16,1),.66) for i in range(10)]
    scale_(3.95,3.40,.96)
    # 中窗：揉面的大木桌，面团、擀面杖、撒开的面粉；从街上看得见人在哪儿干活
    table(.15,.92,2.2,.80,.84,OAKL);[rev(A3(-.72+.27*i,.72,.84),[(.09,0),(.115,.02),(.105,.055),(.06,.080),(0,.085)],lin('f2e3c2'),np.array([.6,.85,1,1,1]),24,wob=lambda t,j:.02*np.cos(t*3)) for i in range(5)]
    [loaf((.78+.14*i,.76,.845),.30,.050,0,pi/2,.62,lin('f0dfba')) for i in range(3)];bx((-.15,1.05,.853),(1.1,.36,.024),lin('f1e2bf'),1.,b=.010);tubeg([(-.45,1.02,.895),(.20,1.08,.895)],.034,OAK,1.,16);[tubeg([(-.45-.10*(k==0)+(.65+.10)*(k==1),1.02+.06*k,.895),(-.45+.65*k,1.02+.06*k,.895)],.015,OAKD,1.,10) for k in(0,1)]
    rev(A3(1.02,1.12,.84),[(.08,0),(.16,.08),(.17,.13),(.16,.13),(.14,.09),(0,.06)],lin('e9e0cd'),np.array([.5,.8,1,1,.8,.7]),30,gloss=.4);rev(A3(1.02,1.12,.95),[(0,.035),(.13,0)],lin('f8f1e0'),1.,20)
    # 右窗：低低的斜台，水果面包和小圆包
    bx((3.14,.42,.68),(2.30,.66,.03),OAK,.85,M=rx(.30));bx((3.14,.10,.60),(2.30,.02,.09),OAK,.95)
    for r in range(4):
        for i in range(13 if r%2 else 12):x=2.10+.175*i-(.087 if r%2 else 0);z=.700+(.18+.16*r-.42)*.309+.004;q=(r,);(roll((x,.18+.16*r,z-.004),.066,r) if r in(0,2) else (tart((x,.18+.16*r,z),.066,i//4) if r==1 else loaf((x,.18+.16*r,z),.13,.046,2,.5,.85)))
    # 左边小窗：麦穗和面粉袋
    slab(-3.93,.34,.58,1.10,.48,.03,OAK);rev(A3(-3.93,.34,.58),[(.10,0),(.12,.02),(.115,.20),(.13,.22),(.11,.22),(.10,.05)],lin('b9835a'),.9,26)
    for i in range(46):
        a=i*2.39996;q=np.sqrt(i/46);b=A3(-3.93+.05*q*np.cos(a),.34+.05*q*np.sin(a),.70);t=b+[.27*q*np.cos(a),.16*q*np.sin(a),R.uniform(.62,.86)-.15*q];P=bez(b,b+[0,0,.45],t,7);tubeg(P,.0022,lin('d9b86a'),.9,3);d=unit(P[-1]-P[-2])
        for k in range(5):
            for e in(-1,1):sd_=unit(np.cross(d,[0,1,.1]));ball(t+d*.017*k+sd_*e*.0075,.0085,lin('dfb55c')*R.uniform(.92,1.1),1.,G,.6,d)
    sack(-4.35,1.35,.23,.55);sack(-3.85,1.55,.23,.50)
    framepic((-3.0,y-.10,1.7),.62,.44,0)
    for x in(.15,2.0,3.6):pendant(x,2.6 if x!=.15 else 1.0,2.05,.18,CO)
    LAMPS.append((-3.6,1.6,2.1))
# ---- 17374 理发店 ----
def barberchair(x,y,yaw,c=lin('8a5a44')):
    M=rz(yaw);p=lambda a,b,h:A3(x,y,0)+M@A3(a,b,h);MT=lin('b9bdbd')
    rev(A3(x,y,0),[(.27,0),(.27,.018),(.12,.045),(.05,.07),(.05,.36),(.09,.38)],MT,.9,30,gloss=.8);bx(p(0,0,.46),(.54,.52,.13),c,.95,M=M,b=.035);bx(p(0,.27,.80),(.50,.12,.62),c*1.03,.95,M=M@rx(-.16),b=.04);bx(p(0,.38,1.20),(.26,.09,.15),c,1.,M=M@rx(-.16),b=.03);tubeg([p(0,.33,1.02),p(0,.36,1.16)],.012,MT,1.,8)
    for e in(-1,1):bx(p(e*.30,-.01,.67),(.07,.40,.055),c*.92,1.,M=M,b=.02);tubeg([p(e*.30,-.15,.65),p(e*.29,-.12,.44)],.014,MT,.95,8);tubeg([p(e*.30,.13,.65),p(e*.29,.15,.44)],.014,MT,.95,8)
    for e in(-1,1):tubeg([p(e*.15,-.20,.42),p(e*.15,-.46,.20)],.012,MT,.9,8)
    bx(p(0,-.48,.19),(.40,.16,.022),MT,.95,M=M)
def mirror(c,w,h,M,fr=OAK):
    c=A3(*c);bx(c,(w,.02,h),lin('d3e0e2'),1.,M=M,b=.012);[bx(c+M@A3(a,-.008,b),s,fr,.95,M=M,b=.01) for a,b,s in((0,h/2+.025,(w+.10,.045,.05)),(0,-h/2-.025,(w+.10,.045,.05)),(w/2+.025,0,(.05,.045,h)),(-w/2-.025,0,(.05,.045,h)))]
    for a,b,k in((-.2,.12,1.25),(.15,-.1,1.12)):bx(c+M@A3(a*w,-.0112,b*h),(w*.12,.002,h*.8),lin('d3e0e2')*k,1.,M=M@np.array([[np.cos(.5),0,np.sin(.5)],[0,1,0],[-np.sin(.5),0,np.cos(.5)]]),b=.001)
def s17374():
    base_room();x1=RM[2]-.08
    for s in(-1,1): # 两边墙：镜子、台面、瓶子、刷子
        M=rz(-s*pi/2);X=s*x1;mirror((X-s*.02,1.45,1.52),.92,1.05,M);bx((X-s*.14,1.45,.90),(.26,1.30,.04),lin('efe8da'),.95);bx((X-s*.12,1.45,.70),(.20,1.24,.32),OAK,.75)
        for i in range(3):bx((X-s*.225,1.04+.41*i,.70),(.015,.38,.27),OAKL,.9);ball(A3(X-s*.238,1.04+.41*i,.70),.013,BR,1.,G,1.)
        for i in range(6):bottle((X-s*.10,.92+.085*i,.92),.026,.17+.04*(i%2),[lin('6f9a94'),lin('c9a05a'),lin('b9705a'),lin('d9d3c0')][(i+(s>0))%4],BR)
        p=A3(X-s*.15,1.72,.92);rev(p,[(.035,0),(.045,.05),(.042,.05),(.03,.01)],CRM,.95,20,gloss=.6);rev(p+[.0,0,.04],[(.012,0),(.014,.05),(.026,.055),(.030,.09),(.020,.115),(0,.12)],np.array([OAKD]*2+[CRM]*4),1.,16);[tubeg([(X-s*.12,1.86+.04*i,.925),(X-s*.22,1.88+.04*i,.925)],.006,[OAKD,lin('4a3a2c')][i%2],1.,6) for i in range(3)]
        barberchair(s*1.86,1.45,s*pi/2+0.,lin('8a5a44'));LAMPS.append((s*2.35,1.1,2.05));t=np.linspace(-pi/2,pi/2,9);[rev(A3(X-s*.10,1.45+e*.62,1.75),[(.055*np.cos(a),.055*np.sin(a)) for a in t],np.array([[2.4,1.9,1.25]]*9),1.,18) or tubeg([(X,1.45+e*.62,1.66),(X-s*.10,1.45+e*.62,1.70)],.007,BR,1.,6) for e in(-1,1)]
    for w in SW: # 窗下半截一条短布帘，窗台上几只瓶和一盆绿
        c=w['中'];tubeg([(c-.74,.20,.86),(c+.74,.20,.86)],.009,BR,1.,8);[ring((c-.70+.14*i,.20,.86),.014,.003,BR,1.,10,np.array([[0,0,1],[0,1,0],[-1,0,0.]])) for i in range(11)];curtain(c-.72,c+.72,.20,.58,.845,lin('efe6d2'))
        slab(c,.34,.56,1.46,.30,.03,OAKL)
    # 后面：洗头盆、一格一格卷好的白毛巾、等位的长椅
    y=RM[3]-.12;shelf(.10,2.55,y,[.95,1.25,1.55,1.85],.26,OAK,div=2,top=2.14)
    for j in range(4):
        for i in range(12):
            x=.24+.20*i;c=[lin('f4eee0'),lin('f4eee0'),lin('b9c9c4'),lin('e3c9b0')][j]
            if j<3:rev(A3(x,y-.02,.95+.30*j+.055),[(0,0),(.052,0),(.055,.01),(.055,.22),(.050,.23),(0,.23)],c*R.uniform(.95,1.03),np.array([.6,.8,.95,.95,1,1]),16,tilt=rx(pi/2));j<2 and i<11 and rev(A3(x+.10,y-.02,.95+.30*j+.148),[(0,0),(.052,0),(.055,.01),(.055,.22),(.050,.23),(0,.23)],c*R.uniform(.95,1.03),1.,16,tilt=rx(pi/2))
            else:bottle((x,y-.14,1.85),.030,.20,[lin('6f9a94'),lin('c9a05a'),lin('b9705a')][i%3],BR)
    counter(.35,2.45,3.30,.86,.46,OAK,lin('efe8da'));rev(A3(1.0,3.28,.86),[(.05,0),(.20,.05),(.24,.12),(.225,.12),(.18,.06),(0,.03)],lin('f4f1ea'),np.array([.5,.8,1,1,.8,.7]),36,gloss=.8);tubeg([(1.0,3.48,.88),(1.0,3.48,1.16),(1.0,3.42,1.20),(1.0,3.33,1.18),(1.0,3.32,1.12)],.012,BR,1.,8)
    bx((-2.0,3.55,.44),(1.3,.42,.08),lin('8f9a7c'),.95,b=.03);[bx((-2.0+e*.55,3.55,.20),(.06,.36,.40),OAKD,.6) for e in(-1,1)];framepic((-2.0,y-.10,1.55),.70,.50,1)
    pendant(-.9,2.2,2.12,.17,lin('d9c9a8'));pendant(.9,2.2,2.12,.17,lin('d9c9a8'))
    # 门边墙上那根转的彩柱，只有理发店才有
    x=.70;zc=1.62;yy=-.17;n,m=20,40;P=[];C=[]
    for j in range(m+1):
        for i in range(n):a=2*pi*i/n;P.append((x+.052*np.cos(a),yy+.052*np.sin(a),zc-.24+.48*j/m));q=((a/(2*pi)+j/m*1.6)%1)*4;C.append([lin('f3ecdc'),lin('b5533f'),lin('f3ecdc'),lin('55708f')][int(q)%4])
    P=np.array(P);tri(G,P,grid(P.reshape(m+1,n,3),True),np.array(C),.95,unit((P-[x,yy,0])*[1,1,0]),np.tile([.5,0],(len(P),1)))
    for z,s in((zc+.24,1),(zc-.24,-1)):rev(A3(x,yy,z),[(.060,-.012*s),(.066,0),(.062,.02*s),(.035,.055*s),(.014,.065*s),(.018,.08*s),(0,.092*s)],BR,.95,24,gloss=.8);bx((x,yy/2-.01,z+.005*s),(.03,abs(yy),.018),BR,.9)
# ---- 17376 烤串和饭团 ----
NORI=lin('3f4c3e')
def riceball(at,s=1.,yaw=0.,k=0):
    """三角饭团，两面平，角是圆的，下面包一片海苔"""
    at=A3(*at);M=rz(yaw);o=[]
    for j in range(3):
        c=A3(0,0,.036)+A3(np.cos(pi/2+j*2*pi/3),0,np.sin(pi/2+j*2*pi/3))*.026
        for e in(-1,0,1):a=pi/2+j*2*pi/3+e*.85;o.append(c+A3(np.cos(a),0,np.sin(a))*.018)
    o=np.array(o)*s;n=len(o);ce=o.mean(0);P=[];W_=[]
    for y,q in((-.020,.70),(-.024,.88),(-.013,1.),(.013,1.),(.024,.88),(.020,.70)):P.append(at+(ce+(o-ce)*q+[0,y*s,0])@M.T)
    P=np.array(P);T=grid(P,True);N=unit(P.reshape(-1,3)-(at+ce@M.T))*[1,1,1];tri(G,P.reshape(-1,3),T,lin('fbf6ea'),.95,N)
    for r,sg in((0,-1),(5,1)):V=np.r_[P[r],[P[r].mean(0)]];tri(G,V,[(n,i,(i+1)%n) for i in range(n)],lin('fbf6ea'),1.,np.tile(M@A3(0,sg,0),(n+1,1)))
    bx(at+M@A3(0,0,.020*s),(.040*s,.054*s,.042*s),NORI,.95,M=M,b=.004)
    if k:ball(at+M@A3(0,-.020*s,.046*s),.008*s,[lin('d9694a'),lin('8fae4e')][k-1],1.,G,.7)
def skewer(a,d,k,ln=.21):
    a=A3(*a);d=unit(A3(*d));tubeg([a,a+d*(ln+.05)],.0024,lin('d9b478'),.95,4);u=basis(d,0.)
    for i in range(5):
        c=[[lin('9a5a30'),lin('7f9a4a')],[lin('d9893a'),lin('d9893a')],[lin('c9824a'),lin('b8492f')],[lin('b9713c'),lin('e8dcb8')]][k%4][i%2]*R.uniform(.9,1.08);p=a+d*(.075+.034*i)
        if k%4==1 or i%2==0:rev(p,[(0,-.015),(.017,-.012),(.020,0),(.017,.012),(0,.015)],c,np.array([.8,.9,1,1,1]),9,tilt=np.c_[u[0],u[1],d],gloss=.5)
        else:bx(p,(.034,.034,.020),c,1.,M=np.c_[u[0],u[1],d],b=.006)
def paperlamp(x,y,z,r,h,lit=True):
    t=np.linspace(-pi/2,pi/2,11);c=A3(2.2,1.55,.85) if lit else CRM;rev(A3(x,y,z),[(r*(.45+.55*np.cos(a)),h/2*np.sin(a)) for a in t],np.array([c]*11),1.,28);[ring((x,y,z+h/2*np.sin(a)),r*(.45+.55*np.cos(a))+.001,.0022,lin('b98a5a'),1.,28) for a in t[1:-1]];[rev(A3(x,y,z+e*h/2),[(r*.46,-.012),(r*.48,0),(r*.46,.012)],lin('4a3a30'),.95,24) for e in(-1,1)];tubeg([(x,y,z+h/2),(x,y,2.92)],.003,lin('4a3a2c'),.8,4);lit and LAMPS.append((x,y,z-h*.3))
def s17376():
    base_room();a,b=SW[0]['中'],SW[1]['中']
    # 两扇翻开的窗连成一条长台；左边烤串，右边饭团
    for c in(a,b):bx((c,.40,.535),(2.40,.66,.05),lin('b9b3a6'),.85,b=.012);bx((c,.72,.27),(2.4,.03,.5),OAKD,.6);bx((c,-.17,.535),(2.44,.24,.035),OAK,.95)
    # 炭炉：长方铁槽，里面红的炭，上面一排串
    bx((a+.05,.40,.665),(1.86,.40,.21),IRN*.9,.85);bx((a+.05,.40,.772),(1.76,.30,.012),lin('2f2a28'),.5)
    for i in range(70):bx((a-.78+R.uniform(0,1.66),.27+R.uniform(0,.26),.780),(.045,.035,.028),A3(2.3,.62,.14)*R.uniform(.5,1.15) if R.random()<.55 else lin('4a4442'),1.,M=rnd(),b=.006)
    for yy in(.24,.56):tubeg([(a-.88,yy,.825),(a+.98,yy,.825)],.009,lin('8f9698'),1.,8)
    for i in range(17):skewer((a-.80+.105*i,.185,.845),(0,1,0),i//3+1,.24)
    rev(A3(a+1.06,.32,.56),[(.06,0),(.07,.01),(.075,.14),(.062,.14),(.055,.03)],lin('8a5a40'),.95,22,gloss=.5);tubeg([(a+1.06,.32,.60),(a+1.10,.36,.84)],.007,OAK,1.,6)
    # 饭团：木板上三排，靠里竹帘上刚捏好的，旁边一口大饭桶
    for r_ in range(3):
        slab(b+.36,.16+.17*r_,.585+.035*r_,1.55,.155,.025,OAKL)
        for i in range(13):riceball((b-.34+.117*i,.16+.17*r_,.586+.035*r_),1.25,.12*np.sin(i*2),[0,1,2][(i//3+r_)%3])
    p=A3(b-.80,.42,.56);rev(p,[(.21,0),(.215,.01),(.225,.25),(.20,.25),(.195,.17),(0,.17)],OAKL,np.array([.5,.7,1,1,.6,.6]),40);[ring(p+[0,0,z],.222+.01*z,.007,BR,.95,40) for z in(.05,.20)];rev(p+[0,0,.17],[(0,.075),(.10,.062),(.198,0)],lin('fbf6ea'),1.,30,wob=lambda t,i:.03*np.sin(t*7));tubeg([p+[.02,-.06,.22],p+[.20,-.19,.34]],[.022,.012],OAK,1.,8)
    paperlamp(a-.55,1.15,2.18,.15,.36);paperlamp(a+.60,1.15,2.18,.15,.36);paperlamp(b+.05,1.15,2.18,.15,.36)
    # 靠里：汤锅、碗架；右边两张小方桌
    y=RM[3]-.12;counter(-4.55,-.05,y-.32,.90,.55,OAK,lin('c9c2b2'))
    for i,(x,r,h) in enumerate(((-4.05,.21,.32),(-3.45,.18,.26))):p=A3(x,y-.32,.90);rev(p,[(r*.95,0),(r,.012),(r,h),(r*1.04,h+.006),(r*.93,h),(r*.92,.05),(0,.05)],lin('9aa0a0'),np.array([.6,.85,1,1,.8,.5,.5]),34,gloss=.8);rev(p+[0,0,h-.05],[(0,0),(r*.92,0)],[lin('c98a45'),lin('e6d7a8')][i],1.,26,gloss=.8)
    shelf(-2.9,-.10,y,[1.20,1.52,1.84],.24,OAK,top=2.16);[bowl((-2.72+.215*i,y-.13,1.215+.32*j+.028*k),.088,[lin('f1ead8'),lin('6f7f78')][(i//3)%2],[lin('8a5a48'),lin('6f86a8')][j%2]) for i in range(12) for j in range(3) for k in range(3 if (i+j)%3 else 4)]
    for x in(3.55,):
        table(x,1.35,.95,.75,.73,OAK);[stool(x+q,1.35+w_,0,.45,.16,OAKD) for q,w_ in((-.70,0),(.70,0),(0,.62))];plate((x-.2,1.3,.73),.11);[riceball((x-.24+.08*i,1.30,.745),1.2,.3) for i in range(2)];cup((x+.18,1.42,.73),1.2,lin('8f9a8c'));cup((x-.05,1.55,.73),1.2,CRM)
    paperlamp(3.55,1.35,2.05,.17,.40);framepic((3.6,y-.10,1.6),.70,.46,1)
# ---- 17647 糖果和饼干 ----
SWT=[[lin(q) for q in s] for s in(('d9483f','f1e4cc'),('eab04a','f0cf7a'),('7fae6a','c9d98f'),('e59aa0','f3d3cc'),('8a6fa8','c9b5d3'),('e08a4a','f2c08a'),('6fa3b5','c4dde0'),('7a4a34','a5704c'))]
def lolly(at,r,k,ln=.20,d=(0,0,1),yaw=0.):
    """一圈一圈的棒棒糖"""
    at=A3(*at);d=unit(A3(*d));tubeg([at,at+d*ln],.0035,CRM,1.,5);c=at+d*(ln+r*.9);M=rz(yaw);t=np.linspace(0,1,40);A=t*2*pi*2.6;P=c+np.c_[np.cos(A)*r*(1-.80*t)*.88,A*0,np.sin(A)*r*(1-.80*t)*.88]@M.T;stem(P,r*.17,SWT[k%8][0],1.,G,6);A2=A+pi;P=c+np.c_[np.cos(A2)*r*(1-.80*t)*.88,A*0,np.sin(A2)*r*(1-.80*t)*.88]@M.T;stem(P,r*.17,SWT[k%8][1]*1.02,1.,G,6)
def cookie(at,r,k,M=None):
    at=A3(*at);c=[lin('d9a55c'),lin('b9763c'),lin('7a4a30')][k%3];rev(at,[(r*.9,0),(r,r*.14),(r*.92,r*.28),(0,r*.34)],c,np.array([.6,.9,1,1]),18,wob=lambda t,i:.03*np.cos(t*5),tilt=M);M=np.eye(3) if M is None else M
    [ball(at+M@A3(np.cos(a)*r*q,np.sin(a)*r*q,r*.33),r*.12,[lin('5a3424'),lin('5a3424'),CRM][k%3],1.,G,.7) for a,q in((.4,.5),(1.9,.6),(3.3,.45),(4.6,.62),(5.6,.2))]
def tin(at,r,h,c):rev(A3(*at),[(r*.98,0),(r,.005),(r,h*.80),(r*1.03,h*.81),(r*1.03,h*.98),(r*1.0,h),(r*.3,h),(r*.1,h*1.04),(0,h*1.05)],np.array([c]*3+[up_(c,1.12)]*4+[BR]*2),np.array([.6,.8,1,.9,1,1,1,1,1]),28,gloss=.5);[ring(A3(*at)+[0,0,h*q],r*1.004,.003,lin('e6cf96'),1.,28) for q in(.18,.66)]
def s17647():
    base_room();c1,c2,c0=SW[1]['中'],SW[2]['中'],SW[0]['中']
    # 中窗：两层大玻璃罐，一罐一种糖
    slab(c1,.32,.60,2.36,.48,.035,OAKL);slab(c1,.56,.98,2.36,.26,.028,OAKL);[bx((c1+e*1.10,.56,.79),(.03,.24,.38),OAK,.7) for e in(-1,0,1)]
    for i in range(6):glassjar((c1-.96+.385*i,.27,.60),.135,.30,SWT[[0,2,1,4,3,6][i]])
    for i in range(7):glassjar((c1-1.0+.333*i,.56,.98),.115,.30,SWT[[5,6,3,7,0,2,4][i]])
    # 右窗：一叠叠饼干，上层是铁盒和插满棒棒糖的木座
    slab(c2,.32,.60,2.36,.48,.035,OAKL);slab(c2,.56,.98,2.36,.26,.028,OAKL);[bx((c2+e*1.10,.56,.79),(.03,.24,.38),OAK,.7) for e in(-1,0,1)]
    for i in range(6):
        x=c2-.95+.38*i;plate((x,.27,.60),.14)
        for k in range(3):a=k*2.1+i;[cookie((x+.062*np.cos(a),.27+.055*np.sin(a),.616+.020*q),.056,i%3) for q in range(4)]
        cookie((x,.27,.700),.056,i%3)
    for i in range(3):tin((c2-1.0+.25*i,.56,.98),.10,.15+.05*(i%2),[lin('b9574a'),lin('8f9f86'),lin('d9b46a')][i])
    bx((c2+.55,.56,1.02),(.95,.17,.08),OAK,.95,b=.012);[lolly((c2+.17+.095*i,.52+.075*(i%2),1.05),.058,i,.16+.09*(i%2)) for i in range(9)]
    # 左边小窗：拐杖糖一筒一筒
    slab(c0,.34,.60,1.34,.48,.035,OAKL)
    for i,x in enumerate((c0-.42,c0,c0+.42)):
        glassjar((x,.32,.60),.10,.24,None,lid=GLS);rev(A3(x,.32,.80),[(.1,0),(.101,.01)],GLS,1.,20)
        for k in range(9):
            a=k*2.39996;q=.055*np.sqrt(k/9);b=A3(x+np.cos(a)*q,.32+np.sin(a)*q,.62);t=b+[np.cos(a)*q*.9,np.sin(a)*q*.9,.34+.03*(k%3)];u=np.linspace(0,pi,9);h=np.r_[np.linspace(b,t,12),[t+[.030*(1-np.cos(s_))*np.cos(a),.030*(1-np.cos(s_))*np.sin(a),.030*np.sin(s_)] for s_ in u[1:]]];C=SWT[[0,2,3][i]]
            for m in range(0,len(h)-1,1):tubeg(h[m:m+2],.0078,C[m%2] if m%2==0 else CRM,1.,6)
    for i in range(6):x=c0-.5+.2*i;z=2.0+.10*np.sin(i*2);lolly((x,.30,z),.06,i+2,.0001);tubeg([(x,.30,z+.115),(x,.30,2.5)],.0012,CRM,1.,3)
    # 后墙：到顶的糖罐，前面柜台一只秤
    y=RM[3]-.12;shelf(-.45,4.75,y,[1.0,1.38,1.76,2.14],.26,OAK,div=4,top=2.50);bx((2.15,y-.16,.49),(5.2,.32,.96),OAK*.95,.7)
    for j in range(4):
        for i in range(17):
            x=-.25+.30*i
            if (i+j)%4==3:tin((x,y-.13,1.0+.38*j),.095,.19,[lin('b9574a'),lin('8f9f86'),lin('d9b46a'),lin('7f97a8')][(i//4+j)%4])
            else:glassjar((x,y-.13,1.0+.38*j),.098,.25,SWT[(i+j*3)%8][0],size=.030)
    counter(.2,3.7,2.55,.95,.55,OAK,lin('e6dcc6'));scale_(1.1,2.5,.95);[glassjar((1.7+.30*i,2.52,.95),.11,.24,SWT[(i*3)%8]) for i in range(3)];bx((2.95,2.5,1.0),(.36,.17,.10),OAK,.95);[lolly((2.82+.09*i,2.5,1.04),.050,i*3,.15+.05*(i%2)) for i in range(4)]
    for x in(.3,1.9,3.3):pendant(x,2.0 if x==1.9 else 1.35,2.18,.17,lin('d9b9a0'))
    LAMPS.append((-3.9,1.2,2.2))
# ---- 17400 裁缝 ----
def clothroll(p,d,r,ln,c,s2=None):
    p=A3(*p);d=unit(A3(*d));u=basis(d,0.);M=np.c_[u[0],u[1],d];rev(p,[(0,0),(.018,0),(r*.96,0),(r,.006),(r,ln-.006),(r*.96,ln),(.018,ln),(0,ln)],np.array([OAKD,OAK]+[c*.86]+[c]*2+[c*.86]+[OAK,OAKD]),np.array([.8,.9,.9,1,1,.95,.95,.9]),16,tilt=M)
def sewing(x,y,z,yaw=0.):
    """手摇缝纫机：黑的机身，金的边，一只转轮"""
    M=rz(yaw);p=lambda a,b,c:A3(x,y,z)+M@A3(a,b,c);K=lin('3d4447');bx(p(0,0,.025),(.42,.19,.05),OAKD,.9,M=M,b=.01);bx(p(0,0,.058),(.38,.15,.016),K,.95,M=M)
    tubeg([p(.12,0,.06),p(.125,0,.16),p(.11,0,.235),p(.04,0,.262),p(-.06,0,.262),p(-.135,0,.255)],[.034,.026,.028,.030,.029,.027],K,.95,14);tubeg([p(-.14,0,.275),p(-.145,0,.13)],.024,K,.95,12);tubeg([p(-.145,0,.13),p(-.145,0,.068)],.004,lin('c9cccb'),1.,6);bx(p(-.145,0,.076),(.03,.05,.006),lin('c9cccb'),1.,M=M)
    V=np.array([[0,0,1],[0,1,0],[-1,0,0.]]);ring(p(.185,0,.235),.062,.010,K,1.,26,M@V,8);ring(p(.185,0,.235),.040,.004,BR,1.,20,M@V);tubeg([p(.14,0,.235),p(.20,0,.235)],.012,BR,1.,10);tubeg([p(.19,0,.29),p(.24,0,.295)],.009,OAK,1.,8)
    for a in(-.08,0,.06):tubeg([p(a,-.0295,.262),p(a+.04,-.0295,.262)],.0032,BR,1.,4)
    rev(p(.03,0,.29),[(.013,0),(.013,.004),(.006,.006),(.011,.010),(.011,.034),(.006,.038),(.013,.040),(.013,.044)],np.array([OAK]*3+[lin('b9574a')]*2+[OAK]*3),1.,12)
def spool(at,c,s=1.):rev(A3(*at),[(.020*s,0),(.020*s,.006*s),(.010*s,.009*s),(.017*s,.014*s),(.017*s,.046*s),(.010*s,.051*s),(.020*s,.054*s),(.020*s,.060*s),(0,.060*s)],np.array([OAKL]*3+[c]*2+[OAKL]*4),np.array([.7,.8,.8,.95,1,.9,1,1,1]),14)
def s17400():
    base_room();a,b=SW[0]['中'],SW[1]['中'];FB=[lin(q) for q in('5a6a7c','8a4a42','6f7f62','b9a27a','7a6a80','d9c9a4','4f5a58','b97a52','8f9fae','a9a08c')]
    # 左窗：正在做的一件外套套在人台上，还别着白线；旁边半身的裙
    slab(a,.42,.58,1.30,.62,.04,OAK);at=A3(a+.02,.44,.58);NV=lin('54606e');dummy(a+.02,.44,.58,1.0);garment(at,[(.235,.50),(.236,.52),(.222,.70),(.205,.92),(.196,1.05),(.205,1.16),(.224,1.28),(.222,1.35),(.185,1.42),(.10,1.47),(.070,1.49)],NV,5,.018)
    sleeve([at+[.185,0,1.40],at+[.275,-.02,1.17],at+[.250,-.07,.84]],(.064,.052),NV);sleeve([at+[-.185,0,1.40],at+[-.262,-.01,1.30],at+[-.275,-.02,1.17]],(.064,.060),NV)
    for e in(-1,1):P=np.array([[e*.010,-.158,1.10],[e*.105,-.150,1.34],[e*.070,-.105,1.45],[e*.018,-.125,1.43],[e*.006,-.150,1.28]])+at;tri(G,P-[0,.012,0],[(0,1,4),(1,2,3),(1,3,4)],NV*1.3,1.,np.tile(unit(A3(e*.2,-1.,.2)),(5,1)))
    for e in(-1,1):[tubeg([at+[e*(.135),-.128-.004*np.sin(k),.60+.055*k],at+[e*.135,-.130,.625+.055*k]],.0022,CRM,1.,4) for k in range(12)]
    pp=np.array([at+[.085+.02*k*0-.17*(k<0),-.12,1.44] for k in(0,)]);TP=lin('e6c65a');P=np.r_[bez(at+[-.105,-.155,.86],at+[-.13,-.165,1.2],at+[-.085,-.10,1.47],10),bez(at+[-.085,-.10,1.47],at+[0,.10,1.53],at+[.085,-.10,1.47],10)[1:],bez(at+[.085,-.10,1.47],at+[.13,-.168,1.2],at+[.10,-.160,.72],12)[1:]];tubeg(P,.0075,TP,1.,4)
    for i in range(4):clothroll((a-.42+.0*i,.20+.115*i,.61),(0,0,1),.045,.62-.05*i,FB[i*2]);
    for i in range(3):clothroll((a+.50,.22+.12*i,.61),(0,0,1),.045,.55+.06*i,FB[i*2+1])
    # 右窗：缝纫机，布从针下面流到台边；线轴排成一排
    slab(b,.42,.74,1.30,.62,.04,OAK);[bx((b+e*.58,.42,.65),(.05,.5,.16),OAKD,.6) for e in(-1,1)];bx((b,.70,.65),(1.2,.03,.16),OAKD,.6);sewing(b+.06,.42,.74,pi*0)
    CL=lin('b8624e');u=np.linspace(0,1,16);sheetcloth([[(b-.24+.26*v+.02*np.sin(t*9),.12+(.50)*t if False else .56-.44*t if t<.86 else .56-.44*.86-.02*(t-.86)/.14,.803+.010*np.sin(t*14+v*5)*(t>.2) if t<.86 else .800-.16*(t-.86)/.14+0*v) for v in np.linspace(0,1,9)] for t in u],CL)
    for i in range(11):spool((b-.55+.055*i if i<5 else b+.10+.075*(i-5),.17,.74),PCL_[i%8],1.15)
    for i in range(12):k=i%6;spool((b-.50+.19*k,.60,.74),PCL_[(i*3)%8],1.3) if i<6 else 0
    tubeg([(b-.60,.28,2.36),(b+.60,.28,2.36)],.010,OAKD,.95,8)
    for i in range(5):x=b-.44+.22*i;c=FB[(i*3+1)%10];nx=9;sheetcloth([[(x-.09+.18*v,.28+(-.012 if s_>0 else .012)*1+.010*np.sin(v*9+i),2.375-.46*abs(s_)-.03*(i%2)*abs(s_)) for v in np.linspace(0,1,nx)] for s_ in np.linspace(-1,1,13)],c*1.05)
    # 后墙：竖着插的布卷，从浅到深；大裁剪台
    y=RM[3]-.12;x0,x1=-2.45,.45;shelf(x0,x1,y,[.12,1.25],.40,OAK,div=3,top=2.35)
    for j in range(2):
        for i in range(21):x=x0+.12+.132*i;clothroll((x,y-.24+.07*(i%2),.12+1.13*j),(0,-.02,1),.055+.006*(i%3),.95-.10*((i*5+j)%4)/3,FB[(i//2+j*4)%10]*R.uniform(.94,1.06))
    table(-.95,2.55,2.1,1.0,.88,OAKL);P=[[( -1.75+1.2*v,2.25+.62*t,.888+.004*np.sin(v*12+t*7)) for v in np.linspace(0,1,16)] for t in np.linspace(0,1,8)];sheetcloth(P,lin('8f9fae'));bx((-1.25,2.5,.893),(.42,.30,.002),lin('efe0bd'),1.,M=rz(.2),b=.0005)
    for e in(-1,1):tubeg([(-.36+e*.012,2.30,.900),(-.38-e*.030,2.52,.900)],[.007,.003],lin('c4c8c8'),1.,6);ring((-.355+e*.032,2.27,.900),.024,.006,lin('4a4442'),1.,14)
    [cloth((-.35,2.80,.88+.06*k),(.36,.30,.056),FB[(k*3)%10]) for k in range(4)]
    mirror((2.42,2.6,1.05),.75,1.75,rz(-pi/2));stool(1.55,1.35,0,.46)
    pendant(-.95,2.55,1.95,.19,lin('d9c9a8'));pendant(1.4,2.2,2.12,.17,lin('d9c9a8'));LAMPS.append((a,.95,2.3));LAMPS.append((b,.95,2.3))
PCL_=[lin(q) for q in('b9483c','d9893a','e3bf4a','7f9a4a','4f8a7c','4f6f9a','7a5f8e','efe6d2')]
# ---- 17401 坐在窗口吃面的店 ----
def s17401():
    base_room();c0,c1,c2=[w['中'] for w in SW]
    # 两扇敞开的窗，一条长木台从店里伸到街上；外面坐人，里面煮面
    for c in(c1,c2):
        bx((c,.10,1.0),(2.26,.62,.05),OAKL,1.,b=.012);bx((c,.36,.78),(2.30,.04,.42),OAK*.9,.7);[tubeg([(c+e*.85,-.03,.62),(c+e*.85,-.17,.97)],.014,IRN,.8,8) for e in(-1,1)]
        for i,x in enumerate((c-.72,c,c+.72)):
            if (i,c)!=(1,c2):bowl((x,-.02,1.025),.105,lin('5f6f78') if i%2 else lin('f1ead8'),lin('b9705a'),'面');[tubeg([(x+.14+.012*e,-.12,1.030),(x+.15+.010*e,.10,1.030)],.0032,lin('8a5238'),1.,5) for e in(-1,1)];cup((x-.17,.12,1.025),1.1,lin('8f9a8c'))
        rev(A3(c+.36,.22,1.025),[(.036,0),(.040,.01),(.040,.10),(.034,.10),(.03,.02)],lin('8a5a40'),1.,18);[tubeg([(c+.36+.018*np.cos(k*2.4),.22+.018*np.sin(k*2.4),1.04),(c+.36+.034*np.cos(k*2.4),.22+.034*np.sin(k*2.4),1.235)],.0030,lin('a5714a'),1.,4) for k in range(12)]
        bottle((c-.36,.22,1.025),.026,.15,lin('4a2f26'),lin('b9574a'));bottle((c-.29,.23,1.025),.026,.13,lin('b9803f'),lin('b9574a'))
        tubeg([(c-1.02,-.02,2.40),(c+1.02,-.02,2.40)],.012,OAKD,1.,8);[curtain(c-1.0+.50*i+.012,c-1.0+.50*(i+1)-.012,-.02,2.02,2.40,lin('e3d7bd')) for i in range(4)]
        for x in(c-.72,c,c+.72):g=gz(x);stool(x,-.62,g,.73-g*0,.165,OAK)
    # 灶台：两口冒气的大锅，一口下面，一口汤
    bx((1.6,1.55,.46),(3.6,.70,.90),lin('8f8a80'),.75);slab(1.6,1.55,.94,3.66,.76,.035,lin('b9bdbb'))
    for i,(x,r,h) in enumerate(((.35,.25,.34),(1.15,.25,.34),(2.75,.20,.24))):p=A3(x,1.55,.94);rev(p,[(r*.96,0),(r,.012),(r,h),(r*1.04,h+.008),(r*.94,h),(r*.93,.05),(0,.05)],lin('a9afaf'),np.array([.6,.85,1,1,.8,.5,.5]),38,gloss=.85);rev(p+[0,0,h-.05],[(0,0),(r*.93,0)],[lin('efe0b4'),lin('c98545'),lin('8a4a34')][i],1.,28,gloss=.8);[ring(p+[e*r*1.06,0,h*.75],.034,.008,lin('a9afaf'),1.,12,rx(pi/2)) for e in(-1,1)]
    for k in range(3):a=k*2.1;q=A3(.35+.11*np.cos(a),1.55+.11*np.sin(a),1.24);rev(q,[(.045,-.05),(.065,.02),(.066,.03)],BR,.95,16);tubeg([q+[.05*np.cos(a),.05*np.sin(a)-.02,.02],q+[.17*np.cos(a),.17*np.sin(a)-.10,.16]],.007,OAK,1.,6)
    boxtray(1.95,1.55,.94,.62,.44);[rev(A3(1.75+.135*(i%4),1.42+.13*(i//4),.955),[(.03,0),(.055,.012),(.048,.035),(.02,.045),(0,.04)],lin('ecd79c')*R.uniform(.95,1.05),np.array([.6,.9,1,1,.9]),16,wob=lambda t,j:.10*np.cos(t*9+j)) for i in range(12)]
    rev(A3(3.15,1.5,.94),[(.05,0),(.11,.05),(.125,.08),(.115,.08),(.05,.03),(0,.03)],CRM,1.,24);[ball(A3(3.15+.07*np.cos(a),1.5+.07*np.sin(a),1.02),.025,lin('7fa05a')*R.uniform(.9,1.1),1.,G,.6) for a in np.arange(9)*2.4]
    # 后墙碗架；右后一张大家一起坐的长桌
    y=RM[3]-.12;shelf(-.35,2.45,y,[.95,1.27,1.59,1.91],.26,OAK,top=2.24);[bowl((-.18+.232*i,y-.14,.965+.32*j+.030*k),.095,[lin('f1ead8'),lin('5f6f78'),lin('b98a6a')][(i//4+j)%3],CRM) for i in range(12) for j in range(4) for k in range(4 if (i+j)%4 else 2)]
    table(-3.0,3.35,1.9,.80,.74,OAK);[(bx((-3.0,3.35+e*.68,.43),(1.8,.28,.045),OAK,.95),[bx((-3.0+q*.75,3.35+e*.68,.21),(.05,.24,.42),OAKD,.6) for q in(-1,1)]) for e in(-1,1)];[bowl((-3.6+.6*i,3.22,.74),.10,lin('f1ead8'),lin('b9705a')) for i in range(3)]
    table(c0,.80,.72,.62,.73,OAK);bowl((c0-.12,.72,.73),.10,lin('5f6f78'),CRM,'面');cup((c0+.16,.80,.73),1.2,lin('8f9a8c'));stool(c0,1.45,0,.45)
    for x in(c1-.55,c1+.6,c2-.1):paperlamp(x,1.05,2.12,.15,.34)
    LAMPS.append((-3.0,3.0,2.0));pendant(-3.0,3.35,1.85,.18,lin('b9705a'));LAMPS[:]=LAMPS[:4]
# ---- 17404 修灯、收音机、风扇，门口一辆小摩托 ----
def radio(at,w,h,c,yaw=0.):
    at=A3(*at);M=rz(yaw);p=lambda a,b,z:at+M@A3(a,b,z);bx(p(0,0,h/2),(w,.16,h),c,.95,M=M,b=.022);bx(p(-w*.17,-.081,h*.54),(w*.54,.008,h*.66),lin('d9c49a'),.95,M=M,b=.004);[bx(p(-w*.17,-.087,h*(.28+.065*i)),(w*.52,.004,h*.022),c*.75,.8,M=M,b=.001) for i in range(9)]
    bx(p(w*.29,-.081,h*.70),(w*.27,.008,h*.26),lin('f3e4b0')*1.25,1.,M=M,b=.004);bx(p(w*.25,-.087,h*.70),(.004,.003,h*.22),lin('b5442e'),1.,M=M);[rev(p(w*(.21+.15*i),-.082,h*.30),[(.020,0),(.020,.014),(.015,.018),(0,.018)],BR,1.,16,tilt=M@rx(pi/2),gloss=.7) for i in(0,1)]
def fan(at,r,c,yaw=0.):
    at=A3(*at);M=rz(yaw);p=lambda a,b,z:at+M@A3(a,b,z);rev(at,[(r*.62,0),(r*.64,.012),(r*.45,.030),(.022,.045),(.016,.06)],c,.95,28,gloss=.5);z=r*1.38;tubeg([p(0,.02,.05),p(0,.02,z)],.014,c,.95,10);rev(p(0,.10,z),[(0,-.02),(.055,-.01),(.062,.03),(.05,.085),(.02,.10)],c,.95,20,tilt=M@rx(pi/2),gloss=.5);V=M@rx(pi/2)
    for q in(-.045,.030):ring(p(0,q,z),r,.0045,lin('b9bdbb'),1.,44,V);ring(p(0,q*1.35,z),r*.55,.0025,lin('b9bdbb'),1.,30,V)
    for i in range(22):a=2*pi*i/22;[tubeg([p(np.cos(a)*r*.12,q*1.5,z+np.sin(a)*r*.12),p(np.cos(a)*r*.6,q*1.35,z+np.sin(a)*r*.6),p(np.cos(a)*r,q,z+np.sin(a)*r)],.0018,lin('b9bdbb'),1.,3) for q in(-.045,.030)]
    for i in range(4):
        a0=i*pi/2+.4;P=[[p(np.cos(a0+t*(.55+.35*k))*r*(.14+.74*k),-.008+.030*(t-.5),z+np.sin(a0+t*(.55+.35*k))*r*(.14+.74*k)) for t in np.linspace(0,1,7)] for k in np.linspace(0,1,5)];P=np.array(P);tri(G,P.reshape(-1,3),grid(P),BR,.95,np.tile(M@unit(A3(.15,-1,.1)),(35,1)),np.tile([.6,0],(35,1)))
    ball(p(0,-.02,z),.022,BR,1.,G,1.)
def scooter(x,y,yaw,c=lin('a9b8a0')):
    """圆圆的小摩托，奶绿色，棕坐垫"""
    g=gz(x);th=np.arctan(f_['b']);M=rz(yaw)@tilt((0,1,0),-th);p=lambda a,b,z:A3(x,y,g)+M@A3(a,b,z);V=M@rx(pi/2);MT=lin('c4c8c8')
    for a in(-.56,.52):ring(p(a,0,.215),.165,.052,lin('3c3a3a'),.85,40,V,10);rev(p(a,.045,.215),[(.0,0),(.05,0),(.115,.02),(.125,.045),(.115,.07),(.05,.09),(0,.09)],MT,.95,24,tilt=V,gloss=.7)
    # 后身：鼓起来的壳
    S=[];C=[]
    for t in np.linspace(0,1,17):
        a=-.90+.92*t;w=.185*np.sin(pi*(.06+.80*t))**.55;zt=.40+.28*np.sin(pi*(.12+.62*t))**.8;zb=.24+.10*(1-t)**2 if t<.75 else .24-.06*(t-.75)/.25;S.append([p(a,np.cos(q)*w,(zt+zb)/2+np.sin(q)*(zt-zb)/2) for q in np.linspace(0,2*pi,19)])
    S=np.array(S);T=grid(S);N=smooth_n(S.reshape(-1,3),np.array(T));ctr=S.reshape(-1,3)-S.mean(1).repeat(19,0);N*=np.sign((N*ctr).sum(1).mean());tri(G,S.reshape(-1,3),T,c,.95,N,np.tile([.55,0],(len(N),1)))
    bx(p(.18,0,.185),(.52,.34,.045),c,.9,M=M,b=.02);[bx(p(.18,.10*e,.212),(.44,.03,.008),lin('5a5552'),.9,M=M) for e in(-1,0,1)]
    # 前挡板、车头、把手、灯
    P=np.array([[p(.40+.10*t+.06*np.cos(s_*1.4)-.06,s_*.21*(1-.35*max(0,t-.55)/.45),.20+.62*t) for s_ in np.linspace(-1,1,13)] for t in np.linspace(0,1,10)]);N=smooth_n(P.reshape(-1,3),np.array(grid(P)));N*=np.sign((N@(M@A3(1,0,0))).mean());tri(G,P.reshape(-1,3),grid(P),c,.95,N,np.tile([.55,0],(130,1)));tubeg(np.r_[P[:,0],P[-1],P[::-1,-1]],.007,c*1.12,1.,6)
    P=np.array([[p(.52+.235*np.cos(q),np.sin(s_)*.10,.215+.235*np.sin(q)+.0+(np.cos(s_)-1)*.05) for s_ in np.linspace(-1.5,1.5,9)] for q in np.linspace(.25,2.7,14)]);N=smooth_n(P.reshape(-1,3),np.array(grid(P)));N*=np.sign((N@(M@A3(0,0,1))).mean());tri(G,P.reshape(-1,3),grid(P),c,.95,N,np.tile([.55,0],(126,1)))
    tubeg([p(.52,0,.42),p(.46,0,.90)],.030,c,.95,12);rev(p(.49,0,.93),[(0,-.06),(.055,-.05),(.075,0),(.070,.045)],c,.95,24,tilt=M@np.array([[0,0,1],[0,1,0],[-1,0,0.]]),gloss=.6);rev(p(.538,0,.93),[(.066,0),(.070,.01),(.05,.022),(0,.028)],lin('f6eed2')*1.15,1.,24,tilt=M@np.array([[0,0,1],[0,1,0],[-1,0,0.]]),gloss=1.)
    tubeg([p(.36,-.32,.95),p(.45,-.16,.965),p(.46,0,.95),p(.45,.16,.965),p(.36,.32,.95)],.012,MT,1.,8);[tubeg([p(.36,e*.32,.95),p(.31,e*.40,.945)],.019,lin('4a3a30'),1.,10) for e in(-1,1)];[tubeg([p(.42,e*.20,.97),p(.38,e*.26,1.13)],.005,MT,1.,5) or rev(p(.38,e*.26,1.17),[(.050,-.006),(.052,0),(.045,.008),(0,.012)],MT,1.,18,tilt=M@np.array([[0,0,-1],[0,1,0],[1,0,0.]]),gloss=.9) for e in(-1,1)]
    S=[]
    for t in np.linspace(0,1,15):
        w=(.075+.055*(1-t)**.7)*np.sin(pi*(.05+.90*t))**.35;zz=.700+.020*np.cos(t*pi*2)+.03*(1-t)**3;S.append([p(-.74+.64*t,np.cos(q)*w,zz+np.sin(q)*(.040 if np.sin(q)>0 else .055)*np.sin(pi*(.05+.90*t))**.35) for q in np.linspace(0,2*pi,17)])
    S=np.array(S);T=grid(S);N=smooth_n(S.reshape(-1,3),np.array(T));ctr=S.reshape(-1,3)-S.mean(1).repeat(17,0);N*=np.sign((N*ctr).sum(1).mean());tri(G,S.reshape(-1,3),T,lin('8a5238'),.95,N,np.tile([.25,0],(len(N),1)));tubeg([p(-.10,.12,.18),p(-.12,.25,.02)],.010,MT,.8,6);rev(p(-.915,0,.50),[(.030,0),(.030,.015),(0,.022)],lin('c23a2f'),1.,14,tilt=M@np.array([[0,0,-1],[0,1,0],[1,0,0.]]),gloss=.9)
def s17404():
    base_room();c0,c1,c2=[w['中'] for w in SW];LC=[lin('8f9f86'),lin('d9b46a'),lin('b9705a'),CRM,lin('7f97a8')]
    # 中窗：修好的灯，高高低低，都亮着
    slab(c1,.34,.60,2.34,.50,.04,OAK);slab(c1,.56,.90,2.34,.26,.028,OAK);[bx((c1+e*1.08,.56,.74),(.03,.24,.31),OAKD,.6) for e in(-1,0,1)]
    for i,(x,k,h) in enumerate(((-.92,1,.44),(-.46,0,.40),(0,2,.34),(.46,0,.46),(.92,1,.42))):lampstand((c1+x,.24,.60),LC[i],h,True,k)
    for i,(x,k,h) in enumerate(((-.72,0,.42),(-.24,2,.40),(.24,1,.46),(.72,0,.38))):lampstand((c1+x,.57,.90),LC[(i*2+1)%5],h,i!=2,k)
    for i,x in enumerate((-.75,0,.75)):pendant(c1+x,.42,2.12+.10*(i==1),.15,LC[(i+2)%5])
    # 右窗：收音机一排，后面风扇
    slab(c2,.34,.60,2.34,.50,.04,OAK);slab(c2,.58,.90,2.34,.28,.028,OAK);[bx((c2+e*1.08,.58,.74),(.03,.24,.31),OAKD,.6) for e in(-1,0,1)]
    for i,(x,w,h) in enumerate(((-.88,.38,.24),(-.38,.44,.22),(.18,.40,.27),(.74,.46,.23))):radio((c2+x,.25,.60),w,h,[lin('8a5638'),lin('b9a27a'),lin('7a8f86'),lin('9a4f3f')][i],.05*(-1)**i)
    fan((c2-.70,.58,.90),.20,lin('8fa8a0'),.12);fan((c2+.02,.60,.90),.23,CRM,-.05);fan((c2+.74,.58,.90),.19,lin('b9705a'),-.18)
    # 左窗：正在修的一台，盖子打开，螺丝放在小碟里
    slab(c0,.40,.72,1.02,.60,.04,OAKL);[bx((c0+e*.44,.40,.64),(.05,.5,.15),OAKD,.6) for e in(-1,1)];bx((c0-.10,.50,.86),(.42,.02,.24),lin('8a5638'),.9);bx((c0-.10,.42,.745),(.42,.17,.02),lin('8a5638'),.9);[bx((c0-.10+e*.20,.42,.86),(.02,.17,.24),lin('8a5638'),.9) for e in(-1,1)]
    [rev(A3(c0-.22+.085*i,.40,.755),[(.020,0),(.022,.03),(.022,.07),(.010,.09),(0,.092)],[GLS,BR,GLS*1.1,lin('b9705a')][i],1.,14,gloss=.9) for i in range(4)];[tubeg(bez(A3(c0-.24+.09*i,.44,.76),A3(c0-.15+.05*i,.40,.90+.03*i),A3(c0+.02+.03*i,.45,.77),8),.003,[lin('b5442e'),lin('d9b46a'),lin('4f6f8a')][i],1.,4) for i in range(3)]
    plate((c0+.28,.24,.72),.055);[ball(A3(c0+.28+.025*np.cos(a),.24+.025*np.sin(a),.738),.005,BR,1.,G,.8) for a in range(7)];[tubeg([(c0+.16+.05*i,.40,.727),(c0+.20+.05*i,.60,.727)],[.009,.004],[lin('b5442e'),lin('d9893a'),lin('4f6f8a')][i],1.,6) for i in range(3)];lampstand((c0-.38,.30,.72),lin('8f9f86'),.46,True,1)
    # 里面：工作台、工具墙、一墙等着修的
    y=RM[3]-.12;counter(-.1,2.9,y-.34,.90,.60,OAK);bx((1.4,y-.015,1.62),(3.0,.03,1.10),lin('b99468'),.85)
    for i in range(10):x=.10+.13*i;z=2.05;tubeg([(x,y-.045,z),(x,y-.045,z-.10)],.012,[lin('b5442e'),lin('d9893a'),lin('4f6f8a')][i%3],1.,8);tubeg([(x,y-.045,z-.10),(x,y-.045,z-.20-.012*i)],.0045,lin('b9bdbb'),1.,6)
    for i in range(4):gear((1.72+.27*i,y-.045,1.92),.10-.012*i,20-3*i,rx(pi/2),[BR,IR*1.4][i%2],.012)
    for i in range(3):x=.35+.42*i;ring((x,y-.05,1.52),.13,.012,[lin('8a4a3a'),lin('4a4a4c'),lin('b9a27a')][i],.95,30,rx(pi/2));ring((x+.01,y-.065,1.52),.115,.012,[lin('8a4a3a'),lin('4a4a4c'),lin('b9a27a')][i]*.95,.95,30,rx(pi/2))
    radio((.55,y-.36,.90),.44,.26,lin('b9a27a'),.1);lampstand((1.35,y-.30,.90),lin('b9705a'),.42,False,0);lampstand((2.45,y-.32,.90),lin('8f9f86'),.48,True,1);fan((1.95,y-.32,.90),.17,lin('7f97a8'),.2)
    shelf(3.2,4.55,y,[.40,.90,1.40,1.90],.34,OAK,top=2.36);[radio((3.55+.62*i,y-.19,.40+.50*j),.44,.24+.03*((i+j)%2),[lin('8a5638'),lin('b9a27a'),lin('7a8f86'),lin('9a4f3f'),CRM*.9][(i+j*2)%5]) if (i+j)%3 else fan((3.55+.62*i,y-.20,.40+.50*j),.15,LC[(i+j)%5]) for i in range(2) for j in range(4)]
    pendant(1.4,3.2,2.05,.20,lin('6f8a7a'));LAMPS[:]=[(c1-.6,.45,1.5),(c1+.6,.45,1.5),(1.4,3.2,2.0),(c2,1.3,2.2)]
    # 门口：修好的小摩托停在窗下
    scooter(2.95,-.62,pi*.0+.04)
# ---- 17402 照相馆 ----
def camera(x,y,h,yaw,s=1.):
    """三脚架上的老式大相机：木箱、皮腔、铜镜头"""
    M=rz(yaw);p=lambda a,b,z:A3(x,y,0)+M@A3(a,b,z);W2=lin('8a5638');BL=lin('5a3f3a')
    for a in(pi/2,pi/2+2.1,pi/2-2.1):tubeg([p(np.cos(a)*.05,np.sin(a)*.05,h-.06),p(np.cos(a)*.20,np.sin(a)*.20,h*.5),p(np.cos(a)*.36*s,np.sin(a)*.36*s,0)],[.018,.017,.012],OAK,.9,8)
    ring(p(0,0,h*.5),.20,.004,BR,1.,20);bx(p(0,0,h-.03),(.14,.14,.05),BR,.95,M=M);bx(p(0,-.02,h+.01),(.12*s,.44*s,.025),W2,.95,M=M)
    bx(p(0,.17*s,h+.17*s),(.32*s,.10*s,.30*s),W2*1.05,.95,M=M,b=.01);bx(p(0,-.19*s,h+.16*s),(.24*s,.035*s,.24*s),W2*1.05,.95,M=M,b=.008);[ring(p(0,0,h),.001,.001,BR) for _ in range(0)]
    n=13
    for i in range(n):t=i/(n-1);w=(.28*(1-t)+.19*t)*s*(1. if i%2 else .88);bx(p(0,.115*s-.275*s*t,h+.165*s),(w,.0235*s,w*.98),BL*(1.1 if i%2 else .8),.9,M=M,b=.004)
    L_=M@rx(pi/2);rev(p(0,-.205*s,h+.165*s),[(.075*s,0),(.075*s,.012*s),(.055*s,.014*s),(.055*s,.07*s),(.064*s,.072*s),(.064*s,.10*s),(.050*s,.10*s),(.046*s,.075*s),(0,.070*s)],np.array([BR]*7+[lin('3d4f63')]*2),np.array([.8,.95,.8,.95,1,1,.8,.7,1.]),30,tilt=L_,gloss=.95);[bx(p(e*.15*s,.17*s,h+.17*s),(.012,.035,.035),BR,1.,M=M) for e in(-1,1)]
def s17402():
    base_room();a,b=SW[0]['中'],SW[1]['中'];y=RM[3]-.12
    # 左窗：相框一层一层，正中摊开一本大相簿
    slab(a,.42,.58,1.54,.62,.04,OAKL);openbook((a,.24,.68),.52,rx(.42));bx((a,.36,.63),(.46,.20,.09),OAKD,.7)
    for u,v,k in((-.13,.06,0),(-.13,-.08,3),(.13,.06,1),(.13,-.08,2)):M=rx(.42);framepic(A3(a,.24,.68)+M@A3(u,v,.030),.15,.10,k,M@rx(-pi/2),CRM,.008)
    for x,z,w,h,k,q in((-.56,.80,.24,.32,3,.18),(.56,.80,.24,.32,0,-.18),(-.33,1.02,.34,.25,1,.08),(.33,1.02,.34,.25,2,-.08)):framepic((a+x,.52+.10*(z>.9),z+.06*(z>.9)),w,h,k,rz(-q)@rx(-.10),[OAKD,BR][z>.9],.028);tubeg([(a+x,.62+.10*(z>.9),z+.1),(a+x,.70,.58)],.008,OAKD,.8,6)
    for x,w,h,k in((-.48,.34,.26,0),(0,.28,.36,3),(.48,.34,.26,1)):framepic((a+x,.34,1.86),w,h,k,np.eye(3),OAK,.025);[tubeg([(a+x+e*w*.3,.34,1.86+h/2),(a+x+e*w*.3,.34,2.55)],.0015,lin('6a5a4a'),1.,3) for e in(-1,1)]
    # 右窗：大相机对着店里的布景，窗台上几台小相机
    camera(b-.05,1.00,1.10,pi*.66,1.2);slab(b,.30,.58,1.54,.36,.04,OAKL)
    for i,(x,c) in enumerate(((-.52,lin('6b4a3a')),(-.12,lin('55595a')),(.28,lin('8a5a40')),(.60,lin('5a6a60')))):
        p=A3(b+x,.28,.58);bx(p+[0,0,.055],(.19,.075,.11),c,.95,b=.010);bx(p+[0,0,.115],(.19,.07,.018),lin('c4c8c8'),1.);bx(p+[0,0,.135],(.06,.05,.03),lin('c4c8c8'),1.,b=.005);rev(p+[0,-.036,.055],[(.042,0),(.042,.035),(.034,.036),(.030,.022),(0,.018)],np.array([lin('c4c8c8')]*3+[lin('3d4f63')]*2),np.array([.8,1,1,.8,1]),22,tilt=rx(pi/2),gloss=.9);rev(p+[.065,0,.124],[(.012,0),(.012,.010),(0,.010)],BR,1.,12)
    # 后墙：画着天和云的布景，从天花卷下来铺到地上，前面一把椅子
    xa,xb=.45,2.55;n,m=44,40;P=[];C=[]
    from math import sin
    for j in range(m):
        v=j/(m-1);yy,zz=(y-.10,2.62-2.45*min(1,v/.78)) if v<.78 else (y-.10-.95*(v-.78)/.22,.17*(1-(v-.78)/.22)**2.5+.008)
        for i in range(n):u=i/(n-1);P.append((xa+(xb-xa)*u,yy+.004*np.sin(u*40),zz));k=np.clip(1-v*1.25,0,1);c=lin('8fb9d4')*k+lin('f1dfc0')*(1-k);cl_=np.sin(u*7+1.5*np.sin(v*9))+.7*np.sin(u*15-v*13)+.5*np.sin(v*26+u*5);q=np.clip((cl_-.35)*1.2,0,1)*np.clip(1-abs(v-.30)/.26,0,1);C.append(c*(1-q)+lin('fbf4e6')*q)
    P=np.array(P);N=smooth_n(P,np.array(grid(P.reshape(m,n,3))));N*=np.sign((N@[0,-1.,.3]).mean());tri(G,P,grid(P.reshape(m,n,3)),np.array(C),1.,N);tubeg([(xa-.08,y-.10,2.66),(xb+.02,y-.10,2.66)],.035,OAKD,.95,12);chair(1.50,y-.72,pi-.25,OAKD,lin('8f9a7c'))
    for x in(.35,): # 一盏打光用的伞灯
        tubeg([(x,2.2,0),(x,2.2,1.95)],.012,IRN,.9,8);[tubeg([(x,2.2,.25),(x+.22*np.cos(q),2.2+.22*np.sin(q),0)],.009,IRN,.8,6) for q in(0,2.1,4.2)];rev(A3(x,2.2,1.98),[(0,-.10),(.10,-.09),(.20,-.05),(.27,.02)],lin('f6ecd2')*1.35,1.,24,tilt=tilt((.7,1,0),2.2));LAMPS.append((x+.3,2.3,1.8))
    shelf(-2.65,-1.75,y,[.45,.85,1.25,1.65],.28,OAK,top=2.05);[rowbooks(-2.58,-1.82,y-.15,.45+.40*j,.26,False) for j in range(2)];[bx((-2.52+.16*i,y-.14,1.25+.05),(.13,.13,.10),[lin('d9b46a'),lin('b9705a'),lin('8f9f86')][i%3],.95) for i in range(5)];framepic((-2.2,y-.14,1.80),.32,.24,2)
    [framepic((x,y-.09,z),w,h,k) for x,z,w,h,k in((-.30,1.75,.34,.44,3),(-.30,1.22,.34,.26,0))] if False else 0
    counter(-2.55,-1.25,2.35,.92,.46,OAK);pendant(a,1.5,2.20,.16,lin('d9c9a8'));pendant(b,1.9,2.28,.16,lin('d9c9a8'));LAMPS.append((a,.9,2.2))
# ---- 17403 旧书店 ----
def s17403():
    base_room();c0,c1,c2=[w['中'] for w in SW];y=RM[3]-.12
    for n_,c in enumerate((c0,c1)): # 两扇大窗：一堆一堆的书，上面摊开一本
        slab(c,.36,.58,2.32,.54,.04,OAK);x=c-.98;k=0
        while x<c+1.0:
            w=R.uniform(.22,.27);h=[6,9,4,11,5,8][(k+n_*2)%6];z=pile(x,.24,.58,h,R.normal(0,.10),w);
            if k in(2,):openbook((x,.22,z+.02),.34,rx(.25))
            pile(x+.03,.50,.58,h+[5,2,7,3,6,4][k%6],R.normal(0,.12),w);x+=.29;k+=1
    # 后墙：满满一墙的书，到天花；一把带轮的木梯
    x0,x1=-4.55,.45;Z=[.12,.47,.82,1.17,1.52,1.87,2.22];shelf(x0,x1,y,Z,.25,OAK,div=5,top=2.56)
    for z in Z:
        for d in range(5):w=(x1-x0)/5;rowbooks(x0+w*d+.03,x0+w*(d+1)-.04-(R.uniform(.05,.25) if R.random()<.4 else 0),y-.13,z,.28)
    for e in(-1,1):tubeg([(-1.35+e*.20,y-.82,.04),(-1.35+e*.17,y-.30,2.42)],.020,OAK*1.1,.95,8)
    for i in range(8):t=.10+.115*i;bx((-1.35,y-.82+.52*t,.04+2.38*t),(.37,.07,.022),OAK*1.1,.95)
    tubeg([(x0,y-.29,2.42),(x1,y-.29,2.42)],.012,BR,1.,8)
    # 中间一张矮桌，堆着刚收来的；右窗后面是能坐下来看的角落
    table(-2.35,1.62,1.9,.62,.62,OAK);[pile(-3.12+.31*i,1.62+.05*(i%2),.62,[5,8,3,7,4,6][i],.1*i) for i in range(6)]
    M=rz(-.55);p=lambda a,b,z:A3(3.55,1.30,0)+M@A3(a,b,z);LE=lin('8a5a44')
    bx(p(0,0,.30),(.66,.66,.20),LE*.9,.8,M=M,b=.04);bx(p(0,-.02,.44),(.52,.56,.14),LE*1.08,.95,M=M,b=.05);bx(p(0,.30,.72),(.62,.16,.80),LE,.95,M=M@rx(-.12),b=.06);[bx(p(e*.33,-.02,.48),(.13,.62,.34),LE,.95,M=M,b=.05) for e in(-1,1)];[tubeg([p(q*.27,w*.27,.20),p(q*.29,w*.29,0)],.018,OAKD,.7,8) for q in(-1,1) for w in(-1,1)];bx(p(.02,.16,.60),(.36,.13,.32),lin('d9b46a'),1.,M=M@rx(-.25),b=.05)
    tubeg([(4.30,1.75,.02),(4.30,1.75,1.45),(4.22,1.66,1.58)],.012,BR,.95,8);rev(A3(4.30,1.75,0),[(.15,0),(.15,.015),(.03,.035)],BR,.95,24,gloss=.7);rev(A3(4.18,1.62,1.46),[(.20,0),(.11,.21),(.105,.21),(.19,.0)],lin('e6cfa0')*1.7,1.,30);LAMPS.append((4.15,1.55,1.42))
    stool(4.25,1.02,0,.46,.15);pile(4.25,1.02,.46,3,.3);cup((4.18,1.06,.58),1.1,CRM);slab(c2,.30,.58,1.12,.36,.04,OAK);pile(c2-.35,.28,.58,7);pile(c2+.36,.28,.58,5);openbook((c2,.26,.62),.36,rx(.30));rug(3.6,1.35,1.7,1.6,lin('8a4f42'),lin('c9a878'))
    counter(1.15,2.0,2.55,.92,.46,OAK);pile(1.35,2.52,.92,6,.2);lampstand((1.80,2.52,.92),lin('6f8a6a'),.38,True,0);LAMPS.append((1.80,2.4,1.25))
    pendant(-3.1,1.55,2.10,.19,lin('6f8a7a'));pendant(-.6,1.55,2.10,.19,lin('6f8a7a'))
    # 门口：遮阳布下面两辆斜面的书车
    for c in(c0,c1+.05):
        g=gz(c);xa,xb=c-.98,c+.98
        for yy,z in((-.22,.86),(-.50,.62)):
            M=rx(.42);bx((c,yy,g+z-.03),(1.96,.30,.022),OAK,.9,M=M);bx((c,yy-.137,g+z-.07),(1.96,.020,.09),OAK*1.05,.95);x=xa+.03
            while x<xb-.05:
                t=R.uniform(.024,.048);h=R.uniform(.17,.215);bc=A3(x+t/2,yy-.005,g+z+.048);bx(bc,(t-.002,.24,h*.62),(BKC[R.integers(10)]*.68+lin('a98a62')*.32)*R.uniform(.9,1.08),.92,M=M,b=.003);x+=t
        for x in(xa-.02,xb+.02):bx((x,-.36,g+.60),(.035,.60,.62),OAK*.95,.8);[bx((x,q,g+.22),(.045,.05,.40),OAKD,.7) for q in(-.62,-.12)];ring((x,-.55,gz(x)+.10),.085,.014,OAKD,.85,24,np.array([[0,0,1],[0,1,0],[-1,0,0.]]),7);tubeg([(x-.02,-.55,gz(x)+.10),(x+.02,-.55,gz(x)+.10)],.03,OAKD,.9,12)
{k:v for k,v in globals().items() if k=='s%d'%WW}['s%d'%WW]()
G.save(f'out/g{WW}.npz');L.v and L.save(f'out/l{WW}.npz');json.dump([[float(q) for q in l] for l in LAMPS[:4]],open(f'out/lamp{WW}.json','w'));print(WW,'三角',sum(len(v) for v in G.v)//3,sum(len(v) for v in L.v)//3,'灯',len(LAMPS))

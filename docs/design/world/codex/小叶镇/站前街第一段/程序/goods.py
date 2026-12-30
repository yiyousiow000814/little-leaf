# 三间店卖的东西。坐标同门面：x 从门面正中往右，y 往屋里，z 从一楼地板算
import sys
src=open('/tmp/k/plants.py').read().split("# 五棵，大小不同")
exec(src[0].replace("NA=22;RI=[0,.42,.72,1.]","NA=14;RI=[0,.55,1.]"))
fl=open('/tmp/k/plants.py').read();exec(fl[fl.index("def petal():"):fl.index("heads=[(0")])
W=int(sys.argv[1]);R=np.random.default_rng(W);G=B();L=B();F=L   # G 硬的东西  L 叶和花瓣
Z0=np.array([0,0,0.])
def tri(bk,P,T,col,ao=.8,N=None,uv=None):
    T=np.array(T);N=smooth_n(P,T) if N is None else N;t=T.ravel();col=np.broadcast_to(col,(len(P),3));ao=np.broadcast_to(ao,(len(P),));bk.tri(P[t],N[t],np.c_[col,ao][t],np.zeros((len(t),2)) if uv is None else uv[t])
def grid(P,close=False):
    h,w=P.shape[:2];T=[]
    for i in range(h-1):
        for k in range(w if close else w-1):
            a,b=i*w+k,i*w+(k+1)%w;T+=[(a,b,b+w),(a,b+w,a+w)]
    return T
def rev(at,prof,col,ao=.8,n=28,wob=None,tilt=None,gloss=0.):
    """车出来的形状。prof [(半径,高)]；col 一色或每圈一色"""
    a=np.arange(n)*2*pi/n;P=np.array([[ (r*(1+(wob(t,i) if wob else 0))*np.cos(t),r*(1+(wob(t,i) if wob else 0))*np.sin(t),z) for t in a] for i,(r,z) in enumerate(prof)]);h=len(prof);sh=P.shape
    P=P.reshape(-1,3);T=grid(P.reshape(sh),True);N=smooth_n(P,np.array(T));ctr=P[:,:2].copy();s=np.sign((N[:,:2]*ctr).sum(1).mean());N=N*(s if s else 1)
    if tilt is not None:P,N=P@tilt.T,N@tilt.T
    c=np.array(col);c=np.repeat(c,n,0) if c.ndim==2 else c;aa=np.repeat(ao,n) if np.ndim(ao) else ao;tri(G,P+at,T,c,aa,N,np.tile([gloss,0.],(len(P),1)))
def rx(a):c,s=np.cos(a),np.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def rz(a):c,s=np.cos(a),np.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def bx(c,s,col,ao=.8,M=None,b=.006):
    """倒边的方块"""
    s=np.array(s)/2;b=min(b,s.min()*.6);P=[];N=[];T=[]
    for ax in range(3):
        for sg in(-1,1):
            u,v=(ax+1)%3,(ax+2)%3;k=len(P)
            for x,y in((-1,-1),(1,-1),(1,1),(-1,1)):
                for q in(0,):
                    p=np.zeros(3);p[ax]=sg*s[ax];p[u]=x*(s[u]-b);p[v]=y*(s[v]-b);P.append(p);nn=np.zeros(3);nn[ax]=sg;N.append(nn)
            T+=[(k,k+1,k+2),(k,k+2,k+3)]
    P=np.array(P);N=np.array(N);k=len(P);E=[]      # 边上的斜条
    for ax in range(3):
        u,v=(ax+1)%3,(ax+2)%3
        for x in(-1,1):
            for y in(-1,1):
                q=[]
                for e in(-1,1):
                    p=np.zeros(3);p[ax]=e*(s[ax]-b);p[u]=x*s[u];p[v]=y*(s[v]-b);r=p.copy();r[u]=x*(s[u]-b);r[v]=y*s[v];q+=[p,r]
                nn=np.zeros(3);nn[u]=x*.7;nn[v]=y*.7;m=len(P)+len(E);E+=[(p,nn) for p in q];T+=[(m,m+1,m+3),(m,m+3,m+2)]
    P=np.r_[P,[e[0] for e in E]];N=np.r_[N,[e[1] for e in E]]
    if M is not None:P,N=P@M.T,N@M.T
    col=np.array(col)*R.uniform(.94,1.06);tri(G,P+np.array(c),T,col,ao,N)
def tubeg(p,r,col,ao=.7,n=6,bk=None):stem(np.array(p,float),r,np.array(col),ao,bk or G,n)
def ring(c,r,rr,col,ao=.8,n=36,M=None,m=5):
    a=np.linspace(0,2*pi,n+1);p=np.c_[np.cos(a)*r,np.sin(a)*r,a*0];p=p@M.T if M is not None else p;tubeg(p+np.array(c),rr,col,ao,m)
OAK,OAKD,WAL=lin('b48a5c'),lin('8a6440'),lin('6e5038')
# ---------------- 屋里：地、墙、天花 ----------------
def room(x0,x1,y1,wall,floor,floor2,tile,wain,zc=2.90,door=None):
    x0+=.06;x1-=.06;y1-=.10
    def quad(p,q,r,s,col,ao,nu=8,nv=8,nn=None):
        p,q,r,s=map(np.array,(p,q,r,s));u=np.linspace(0,1,nu+1)[None,:,None];v=np.linspace(0,1,nv+1)[:,None,None];P=((p*(1-u)+q*u)*(1-v)+(s*(1-u)+r*u)*v);sh=P.shape;e=np.minimum(np.minimum(u,1-u)*nu,np.minimum(v,1-v)*nv)[...,0]
        tri(G,P.reshape(-1,3),grid(P),col,(ao*(.62+.38*np.clip(e+.15,0,1))).ravel(),np.tile(nn,(sh[0]*sh[1],1)))
    if tile:
        s=.30;nx,ny=int((x1-x0)/s)+1,int((y1-.38)/s)+1
        for i in range(nx):
            for j in range(ny):
                a,b=x0+i*s,.38+j*s;c=floor if (i+j)%2 else floor2;P=np.array([[a+.003,b+.003,0],[min(x1,a+s-.003),b+.003,0],[min(x1,a+s-.003),b+s-.003,0],[a+.003,b+s-.003,0]]);tri(G,P,[(0,1,2),(0,2,3)],c*R.uniform(.92,1.05),.8,np.tile([0,0,1.],(4,1)),np.tile([.35,0],(4,1)))
    else:
        x=x0
        while x<x1:
            w=R.uniform(.13,.19);P=np.array([[x+.002,.38,0],[min(x1,x+w-.002),.38,0],[min(x1,x+w-.002),y1,0],[x+.002,y1,0]]);tri(G,P,[(0,1,2),(0,2,3)],floor*R.uniform(.86,1.08),.8,np.tile([0,0,1.],(4,1)),np.tile([.2,0],(4,1)));x+=w
    quad((x0,.38,-.004),(x1,.38,-.004),(x1,y1,-.004),(x0,y1,-.004),floor*.35,.6,nn=(0,0,1.))
    quad((x0,.38,zc),(x1,.38,zc),(x1,y1,zc),(x0,y1,zc),lin('e6dcc6'),.8,nn=(0,0,-1.))
    quad((x0,.38,0),(x0,y1,0),(x0,y1,zc),(x0,.38,zc),wall,.9,nn=(1.,0,0));quad((x1,.38,0),(x1,y1,0),(x1,y1,zc),(x1,.38,zc),wall,.9,nn=(-1.,0,0));quad((x0,y1,0),(x1,y1,0),(x1,y1,zc),(x0,y1,zc),wall,.9,nn=(0,-1.,0))
    for y in np.arange(.9,y1,.85):bx(((x0+x1)/2,y,zc-.07),(x1-x0,.12,.14),OAK,.7,b=.012)
    if wain is not None:
        x=x0
        while x<x1-.02:
            w=min(.115,x1-x)
            if not(door and door[0]-.55<x+w/2<door[0]+.55):bx((x+w/2,y1-.011,.47),(w-.003,.02,.94),wain,.8,b=.004)
            x+=w
        for a,b in ([(x0,door[0]-.55),(door[0]+.55,x1)] if door else [(x0,x1)]):bx(((a+b)/2,y1-.025,.955),(b-a,.045,.03),wain*1.1,.9)
        for s,xx in((1,x0),(-1,x1)):
            for y in np.arange(.44,y1,.115):bx((xx+s*.011,y,.47),(.02,.112,.94),wain,.8,b=.004)
            bx((xx+s*.025,(y1+.4)/2,.955),(.045,y1-.4,.03),wain*1.1,.9)
    if door:
        d=door[0];bx((d,y1-.02,1.075),(.95,.04,2.15),OAKD,.8)
        for z,h in((.55,.8),(1.55,.9)):bx((d,y1-.045,z),(.68,.02,h),OAK*.85,.85)
        for e in(-1,1):bx((d+e*.51,y1-.03,1.09),(.09,.06,2.2),OAK,.85)
        bx((d,y1-.03,2.2),(1.14,.07,.10),OAK,.85)
LAMPS=[]
def pendant(x,y,z,r,col,glow=True):
    tubeg([(x,y,2.95),(x,y,z+r*.8)],.005,lin('3a3430'),.7);rev(np.array([x,y,z]),[(.02,r*.85),(r*.22,r*.80),(r*.55,r*.55),(r*.9,r*.18),(r,0),(r*.97,.004),(r*.88,r*.16),(r*.5,r*.5),(.0,r*.7)],col,.9,32,gloss=.4);LAMPS.append((x,y,z-.02))
    P=[(0,-.075),(.030,-.065),(.042,-.035),(.030,0),(.015,.03)];rev(np.array([x,y,z+.03]),P,np.array([9.,6.4,3.4]),1.,14)
# ---------------- 花店 ----------------
def zinc(at,r,h,col=None):
    c=lin('a3adad') if col is None else col;p=[(r*.76,0),(r*.80,h*.02),(r*.86,h*.30),(r*.885,h*.31),(r*.885,h*.34),(r*.87,h*.35),(r*.96,h*.78),(r*.98,h*.79),(r*.98,h*.82),(r*.965,h*.83),(r,h*.97),(r*1.05,h*.985),(r*1.05,h),(r*.98,h),(r*.90,h*.6)]
    rev(at,p,c*R.uniform(.92,1.06),np.r_[np.linspace(.45,.95,13),.5,.2],30,gloss=.55)
    for s in(-1,1):ring(at+[s*r*1.03,0,h*.86],.028,.004,c*.7,.8,14,rx(pi/2)@rz(0))
def petal2(at,n,out,ln,w,cup,col,col2,vol,ao,bend=.3):
    """一片大花瓣：沿 out 长，往 n 翘"""
    side=unit(np.cross(out,n));u=(0,.35,.7,1.);P=[];C=[]
    for q in u:
        hw=w*np.sin(pi*min(1,.16+q*.80))**.7
        for s in(-1,0,1):
            P.append(at+out*ln*(q*np.cos(bend*q))+n*ln*(np.sin(bend*q)*q*1.0+cup*s*s*.35)+side*hw*s);C.append(col*(1-q)+col2*q)
    P=np.array(P);N=smooth_n(P,np.array(grid(P.reshape(4,3,3))));N=unit(N*np.sign((N@n))[:,None]*.5+vol*.6);tri(L,P,grid(P.reshape(4,3,3)),np.array(C)*R.uniform(.94,1.06),ao,N)
def rose(at,n,r,c1,c2):
    x,y,z=basis(n,R.uniform(0,6))
    for lay,(k,rr,op) in enumerate(((3,.34,1.45),(4,.55,1.22),(5,.80,.95),(6,1.05,.55))):
        for i in range(k):
            a=2*pi*i/k+lay*.7+R.normal(0,.1);o=x*np.cos(a)+y*np.sin(a);d=unit(o*np.cos(op)+z*np.sin(op));nn=unit(z*np.cos(op)-o*np.sin(op));petal2(at+o*r*.10*lay-z*r*.1*lay,nn,d,r*rr*1.02,r*rr*.62,.5,c1*(.70+.1*lay),c2,unit(o*.7+z*.5),.55+.13*lay,bend=.55 if lay<3 else -.35)
def daisy(at,n,r,c,ce):
    x,y,z=basis(n,R.uniform(0,6));k=15
    for i in range(k):
        a=2*pi*i/k+R.normal(0,.05);o=x*np.cos(a)+y*np.sin(a);petal2(at,z,unit(o+z*R.uniform(0,.22)),r,r*.17,.3,c*.85,c,unit(o*.4+z),.9,bend=.1)
    ball(at+z*r*.02,r*.27,ce,.95,L,.55,z)
def floret(at,n,size,pal,vol,ao):
    # 小花：五瓣，每瓣两片三角，中间低
    x,y,z=basis(n,R.uniform(0,6));col=pal[R.integers(len(pal))]*R.uniform(.93,1.07);P=[at];C=[col*.72];T=[]
    for k in range(5):
        a=k*2*pi/5
        for da,q,h in((-.52,.62,.06),(0,1.05,.16),(.52,.62,.06)):o=x*np.cos(a+da)+y*np.sin(a+da);P.append(at+o*size*q+z*size*h);C.append(col*(.86+.18*q))
        i=1+3*k;T+=[(0,i,i+1),(0,i+1,i+2)]
    P=np.array(P);N=unit(unit(P-at+z*size*.8)*.35+np.array(vol)*.75);tri(L,P,T,np.array(C),ao,N)
def spire(at,d,h,c):
    n=int(h/.012);ax=unit(d);x,y,_=basis(ax,0)
    for i in range(n):
        t=i/n;a=i*2.39996;o=x*np.cos(a)+y*np.sin(a);s=(.021*(1-t)**.6+.005);p=at+ax*h*t+o*s*1.0;floret(p,unit(o+ax*.3),s*1.05,[c,c*1.15,c*.9],unit(o+ax*.2),.55+.4*t)
def lf(at,out,ln,w,col,ao=.7,droop=.5):
    out=unit(np.array(out,float));n=unit(np.array([0,0,1.])-out*out[2]+1e-3);side=np.cross(out,n);P=[]
    for q in(0,.3,.65,1.):
        hw=w*np.sin(pi*(.04+.94*q)**.85)
        for s in(-1,0,1):P.append(at+out*ln*q*(1-.15*droop*q)-n*ln*droop*q*q*.55+side*hw*s+n*abs(s)*hw*.32)
    P=np.array(P);C=np.tile(col*R.uniform(.85,1.15),(12,1));C[1::3]*=1.22;tri(L,P,grid(P.reshape(4,3,3)),C,np.linspace(ao*.6,min(1,ao*1.15),4).repeat(3))
GN=[lin('4f7d4a'),lin('6d9650'),lin('87a861'),lin('5f8a68')]
def bunch(at,r,h,kind,cols,n,sp=.62):
    """一桶一种花：花头高低差一点，外圈往外垂"""
    for i in range(n):
        q=np.sqrt((i+.5)/n);a=i*2.39996+R.uniform(-.3,.3);d=np.array([np.cos(a)*q,np.sin(a)*q*.8,0]);H_=h*(1-.30*q*q)*R.uniform(.90,1.08);base=at+d*r*.45;top=at+d*(r+sp*h*.45)+[0,0,H_];mid=(base+top)/2+[0,0,h*.12]
        p=bez(base,mid,top,7);tubeg(p,np.linspace(.0042,.0030,7),GN[0]*R.uniform(.8,1.1),.45,4,L);nn=unit(d*.9+np.array([0,-.35,.9]));c=cols[R.integers(len(cols))]
        for k in range(3 if kind!='绿' else 18):
            t=R.uniform(.25,.92);w=p[int(t*6)];b=R.uniform(0,6);lf(w,(np.cos(b),np.sin(b),R.uniform(.2,.8)),R.uniform(.06,.11)*(1 if kind!='绿' else .62),R.uniform(.011,.018)*(1 if kind!='绿' else 1.35),GN[R.integers(4)] if kind!='绿' else cols[0],.35+.6*t)
        if kind=='玫瑰':rose(top,nn,R.uniform(.046,.056),c*.92,c*1.05)
        elif kind=='雏菊':daisy(top,nn,R.uniform(.046,.058),c,lin('e2a93a'))
        elif kind=='飞燕草':spire(top-[0,0,.18*h/.5],unit(top-mid+[0,0,.15]),.30*h/.5,c)
        elif kind=='郁金香':
            x,y,z=basis(nn*[.5,.5,1],R.uniform(0,6))
            for k in range(6):
                a=k*pi/3;o=x*np.cos(a)+y*np.sin(a);petal2(top+o*.004,unit(z*.35-o),unit(z+o*(.30 if k%2 else .22)),.072,.028,.5,c*.80,c*1.08,unit(o+z*.3),.85,bend=.30)
        elif kind=='绣球':
            for k in range(30):
                u=(k+.5)/30;e=np.arcsin(1-1.35*u);b=k*2.39996;o=np.array([np.cos(b)*np.cos(e),np.sin(b)*np.cos(e),np.sin(e)]);floret(top+o*.068*[1,1,.8],unit(o+R.normal(0,.15,3)),.0215,[c,c*1.08,c*.93],o,.55+.45*max(0,o[2]))
def crate(c,s,col=OAK):
    x,y,z=s
    for i in range(3):
        for e in(-1,1):
            bx((c[0],c[1]+e*y/2,c[2]+z*(i+.5)/3),(x,.012,z/3-.012),col,.75);bx((c[0]+e*x/2,c[1],c[2]+z*(i+.5)/3),(.012,y,z/3-.012),col,.75)
def shop_flower():
    room(-2.75,2.75,5.38,lin('dfe0d2'),lin('dfe0d0'),lin('b4bfa6'),True,lin('b9b99f'),door=(-1.16,))
    # 橱窗里三级木台阶，越往里越高；每只桶一种花
    for y,z in((.24,.575),(.62,.80),(.98,1.10)):bx((-1.10,y,z-.02),(2.36,.36 if y>.3 else .30,.035),OAK,.7,b=.008);bx((-1.10,y-.16,z-.12),(2.36,.02,.18),OAKD,.55)
    RO,PK,CR,WH,BL,YE,PU=lin('c94f4a'),lin('ec9d92'),lin('f3dcb4'),lin('f7f3e6'),lin('6f82c4'),lin('f0c04e'),lin('b79ac8')
    a=[(-2.06,.24,.575,.115,.17,'玫瑰',[PK,CR,PK*1.05],30,.25),(-1.72,.25,.575,.105,.16,'雏菊',[WH],30,.25),(-1.36,.24,.575,.12,.18,'郁金香',[RO,RO*1.1],32,.28),(-1.00,.25,.575,.10,.16,'绿',[lin('8fae97')],16,.28),(-.64,.24,.575,.12,.18,'玫瑰',[CR,WH],30,.26),(-.26,.25,.575,.11,.17,'郁金香',[YE,YE*1.04],30,.27),
       (-1.90,.62,.80,.13,.21,'飞燕草',[BL,BL*1.1],22,.46),(-1.48,.62,.80,.12,.21,'绿',[lin('6b9155')],16,.40),(-1.06,.62,.80,.14,.22,'绣球',[lin('9fb2dc'),lin('b8b6e0')],13,.34),(-.62,.62,.80,.13,.21,'飞燕草',[PU,WH],22,.46),(-.20,.62,.80,.13,.21,'雏菊',[YE*.98],30,.36),
       (-1.75,1.0,1.10,.14,.24,'绿',[lin('7fa06a')],20,.52),(-1.0,1.0,1.10,.14,.24,'玫瑰',[RO,lin('d9776a')],30,.40),(-.35,1.0,1.10,.14,.24,'绿',[lin('9db07c')],20,.52)]
    for x,y,z,r,h,k,c,n,H_ in a:
        at=np.array([x,y,z]);zinc(at,r,h);rev(at+[0,0,h*.80],[(0,0),(r*.9,0)],lin('2f3f38'),.3,20);bunch(at+[0,0,h*.78],r*.9,H_+.03,k,c,n)
    # 天花梁上倒挂着晾的花束，三把
    for x in(-1.9,-1.05,-.3):
        tubeg([(x,.95,2.86),(x,.95,2.72)],.003,lin('c9a878'),.8)
        for i in range(26):
            a=i*2.39996;q=np.sqrt(i/26);e=np.array([x+np.cos(a)*.13*q,.95+np.sin(a)*.12*q,2.30+R.uniform(0,.10)+.04*q]);tubeg([(x,.95,2.73),e],.0022,lin('9a8a58'),.6,3,L)
            for k in range(4):ball(e+R.normal(0,.014,3),R.uniform(.008,.013),[lin('c9a0b0'),lin('d9c08a'),lin('b7a3c4')][int(x*10)%3]*R.uniform(.9,1.1),.8,L,1.)
    # 工作台：牛皮纸卷、麻线、一束刚包好的花
    bx((2.45,1.35,.93),(.62,1.75,.05),OAK,.85,b=.01)
    for e in(.62,2.08):bx((2.45,e,.45),(.55,.07,.9),OAKD,.6)
    M=rx(pi/2)@np.eye(3);rev(np.array([2.45,1.0,1.02]),[(0,-.30),(.062,-.30),(.062,.30),(0,.30)],lin('b98d5f'),.85,20,tilt=rx(pi/2))
    bunch(np.array([2.38,1.75,.98]),.05,.34,'玫瑰',[PK,CR],12)
    P=[(.045,0),(.05,.02),(.12,.24),(.16,.30)];rev(np.array([2.38,1.75,.96]),P,lin('d9b98a'),.8,24,wob=lambda t,i:.06*np.sin(t*7)*i/3)
    # 里面那张台：成排的小盆栽
    bx((.1,2.85,.78),(1.6,.8,.045),OAK,.85,b=.01)
    for e in(-.65,.85):bx((e,2.85,.38),(.07,.7,.76),OAKD,.6)
    for i in range(5):
        for j in range(2):
            c=np.array([-.55+.33*i,2.66+.36*j,.80]);rev(c,[(.05,0),(.072,.10),(.082,.105),(.082,.13),(.07,.13),(.06,.10)],lin('b9744f')*R.uniform(.9,1.1),.8,18)
            for k in range(22):b=R.uniform(0,6);lf(c+[0,0,.11],(np.cos(b),np.sin(b),R.uniform(.5,2.2)),R.uniform(.12,.26),R.uniform(.014,.03),GN[(i+j)%4],.7,.9)
    pendant(-1.1,1.7,2.12,.17,lin('8a9a84'));pendant(1.1,2.3,2.12,.17,lin('8a9a84'))
    # 门边两盆绣球（设计里的「两盆花」）
    for x,z0_,c in((.47,-0.109,lin('8fa5d8')),(2.36,-0.181,lin('a9b2e2'))):
        at=np.array([x,-.34,z0_]);rev(at,[(.13,0),(.135,.02),(.185,.27),(.205,.275),(.21,.33),(.195,.335),(.18,.30)],lin('b5805e'),np.array([.35,.5,.9,.9,1,.8,.3]),32);rev(at+[0,0,.295],[(0,0),(.18,0)],lin('4a3a2c'),.4,20);bunch(at+[0,0,.28],.16,.42,'绣球',[c,c*1.07],11,.42)
        for k in range(46):b=R.uniform(0,6);h=R.uniform(.05,.30);lf(at+[np.cos(b)*.10,np.sin(b)*.10,.30+h],(np.cos(b),np.sin(b),R.uniform(.1,.7)),R.uniform(.11,.17),R.uniform(.032,.046),GN[k%2],.35+h*1.8,.7)
# ---------------- 手工作坊：线、布、织布机 ----------------
DYE=[lin(q) for q in('efe4cc','e6cf9e','dcb365','cf8f4c','c26d47','a94f43','8f5a62','8d7f9c','6c7fa2','567893','5f8a86','7c9a74','a3ad7a')]
def yarn(at,r,col,s=0,far=False):
    ball(at,r*.93,col*(.8 if far else .55),.6,G,1.)
    for k in range(2 if far else 4):
        M=np.linalg.qr(R.normal(size=(3,3)))[0]
        for i in range(0,7,2 if far else 1):
            o=(i-3)*r*.15;rr=np.sqrt(max(0,(r*.985)**2-o*o));m_=9 if far else 15;a=np.linspace(0,2*pi,m_);p=np.c_[np.cos(a)*rr,np.sin(a)*rr,np.full(m_,o)]@M.T;pp=p+at;stem(pp,r*.072,col*R.uniform(.88,1.12),.55+.45*np.clip(M[2,2]*0+.6,0,1),G,3)
def skein(at,col,ln=.42):
    """挂着的一绞线：许多根并在一起，中间拧一道"""
    for i in range(15):
        a=i*2.39996;q=np.sqrt(i/15);t=np.linspace(0,1,13);tw=t*2.6+a;rr=(.012+.026*np.sin(pi*np.clip(t*1.02,0,1))**.7)*q+.002;p=np.c_[at[0]+np.cos(tw)*rr,at[1]+np.sin(tw)*rr*.8,at[2]-ln*t];stem(p,.0062,col*R.uniform(.84,1.12),.5+.4*q,G,4)
    ring(at-[0,0,.055],.024,.005,lin('efe4cc'),.9,12)
def cloth(c,s,col,stripe=None,n=1):
    """折好的布：三层，圆的折边，朝外"""
    x,y,z=s
    for k in range(3):
        zz=c[2]+z*(k+.5)/3;r=z/6*.95;a=np.linspace(-pi/2,pi/2,7);pr=[(-y/2+r-np.cos(t)*r,zz+np.sin(t)*r) for t in a]+[(y/2,zz+r),(y/2,zz-r)];nx=15;X=np.linspace(-x/2,x/2,nx);P=np.array([[(c[0]+u+0,c[1]+q[0],q[1]) for u in X] for q in pr]);C=np.tile(col*R.uniform(.95,1.04),(len(P)*nx,1)).reshape(len(P),nx,3)
        if stripe is not None:C[:,[2,4,10,12]]=stripe
        P2=P.reshape(-1,3);N=smooth_n(P2,np.array(grid(P)));N*=np.sign(-(N[:nx*7,1]).mean());ao=np.repeat([.3,.55,.8,.95,.95,.8,.6,.9,.3],nx);tri(G,P2,grid(P),C.reshape(-1,3),ao,N)
        for e in(-1,1):P=np.array([[c[0]+e*x/2,q[0]+c[1],q[1]] for q in pr]);tri(G,P,[(0,i,i+1) for i in range(1,len(pr)-1)],col*.8,.6,np.tile([e,0,0.],(len(P),1)))
def hang(x,w,z0,z1,y,cols,fr=True,seed=0):
    """挂起来的织毯：格子和横纹是织进去的，下面有流苏"""
    nu,nv=61,90;u=np.linspace(0,1,nu);v=np.linspace(0,1,nv);P=np.zeros((nv,nu,3));P[...,0]=x+(u-.5)*w*1.0;P[...,1]=y+.018*np.sin(u*2*pi*2.2+.6)[None]*(v[:,None]**.8)+.004*np.sin(u*40);P[...,2]=(z1+(z0-z1)*v)[:,None]
    C=np.zeros((nv,nu,3))
    for j,q in enumerate(v):
        for i,t in enumerate(u):
            b=int(q*15);d=abs(((t*10)%1)-.5)*2;c=cols[0]
            if b in(1,13):c=cols[1]
            elif b in(3,11):c=cols[2] if d<((q*15)%1) else cols[0]
            elif b in(5,9):c=cols[3]
            elif b==7:c=cols[1] if abs((q*15)%1-.5)*2+d<1.0 else cols[2]
            C[j,i]=c*(.95+.10*((i+j)%2))
    P2=P.reshape(-1,3);N=smooth_n(P2,np.array(grid(P)));N*=np.sign(-N[:,1:2]);tri(G,P2,grid(P),C.reshape(-1,3),.9,N)
    if fr:
        for t in np.linspace(.01,.99,34):p=np.array([x+(t-.5)*w,y,z0]);stem([p,p+[R.normal(0,.004),R.normal(0,.004),-.035],p+[R.normal(0,.008),0,-.075]],[.0045,.004,.0025],cols[0]*.95,.8,G,4)
def basketg(at,r,h,col=lin('b98a55')):
    a=np.linspace(0,2*pi,41);n=int(h/.015)
    for k in range(n):z=h*k/(n-1);rr=r*(.80+.20*z/h)+.004*np.cos(a*10+pi*(k%2));tubeg(np.c_[np.cos(a)*rr,np.sin(a)*rr,a*0+z]+at,.0072,col*R.uniform(.86,1.12),.45+.45*z/h,4)
    ring(at+[0,0,h],r*1.0,.012,col*1.1,.95,40);rev(at+[0,0,h*.55],[(0,0),(r*.88,0)],col*.4,.3,20)
def shop_yarn():
    room(-2.6,2.6,4.95,lin('eadfc6'),lin('c9a878'),None,False,None,door=(-1.16,))
    # 橱窗最上面一根木杆，十三绞染好的线，由浅到深
    tubeg([(-.12,.27,2.36),(2.22,.27,2.36)],.013,OAKD,.9,10)
    for i,c in enumerate(DYE):skein(np.array([.0+i*.175,.27,2.355]),c,.40+.03*np.sin(i*2.1))
    # 正中：一张刚织好的毯子搭在横木上，先看见它
    hang(1.05,.92,.80,1.80,.60,[lin('efe3c8'),lin('b9583f'),lin('d9a24e'),lin('5d7d8c')]);tubeg([(.50,.60,1.81),(1.60,.60,1.81)],.018,OAK,.9,10)
    for x in(.52,1.58):tubeg([(x,.62,.56),(x,.62,1.86)],.016,OAK,.8,8);tubeg([(x,.45,.57),(x,.62,.70),(x,.80,.57)],.012,OAK,.7,8)
    # 两边：编篮里的线团，一篮一个色系
    for x,y,r,cs in((.13,.25,.155,DYE[1:4]),(.50,.23,.125,DYE[4:7]),(1.60,.23,.125,DYE[8:10]),(1.97,.25,.155,DYE[10:13])):
        at=np.array([x,y,.565]);basketg(at,r,.15);k=0
        for rr,n,z in((r*.58,6,.155),(0,1,.20),(r*.35,3,.245)):
            for i in range(n):a=2*pi*i/n+k;yarn(at+[np.cos(a)*rr,np.sin(a)*rr*.85,z],.052 if r>.13 else .043,cs[(i+k)%len(cs)]);k+=1
    yarn(np.array([.85,.20,.622]),.055,DYE[5]);a=np.linspace(0,1,24);tubeg(np.c_[.90+.40*a,.17+.05*np.sin(a*9),.570+0*a],.0040,DYE[5],.8,5)
    for d in(-1,1):tubeg([(.85+d*.02,.12,.60),(.85-d*.10,.24,.80)],.0042,OAK*1.2,.9,6)      # 两支棒针
    # 靠左墙：一格一格的布，整面到顶
    x0=-2.6
    # 右墙的布架，从橱窗看得最清楚
    def shelf(x,y0,y1,face,dep=.38):
        ny=5;nz=6;h=2.35/nz;w=(y1-y0)/ny
        for j in range(nz+1):bx((x+face*dep/2,(y0+y1)/2,.12+h*j),(dep,y1-y0,.026),OAK,.7)
        for i in range(ny+1):bx((x+face*dep/2,y0+w*i,1.29),(dep,.026,2.35),OAK,.7)
        for i in range(ny):
            for j in range(nz):
                c=DYE[(i*3+j*5+R.integers(2))%13];yy=y0+w*(i+.5);z=.135+h*j;m=len(G.v)
                if (i+j)%3==0:
                    for a,b in((-.09,.05),(.02,.055),(.11,.05),(-.04,.145),(.07,.145)):yarn(np.array([x+face*(dep-.08),yy+a,z+b]),.050,c,far=True)
                else:
                    for k in range(R.integers(3,5)):cc=DYE[(i*3+j*5+k)%13];bx((x+face*(dep/2+.02),yy,z+.035+.062*k),(dep-.06,w-.06,.054),cc,.75,b=.024)
    shelf(2.6,1.15,3.05,-1);shelf(-2.6,.45,1.95,1)
    # 后墙：立着的布卷
    for i in range(9):
        c=DYE[(i*4+2)%13];x=.0+i*.155;rev(np.array([x,4.72,.42]),[(0,0),(.062,0),(.065,.02),(.065,1.12+.1*np.sin(i*2)),(.030,1.13+.1*np.sin(i*2)),(.022,1.20+.1*np.sin(i*2)),(0,1.20+.1*np.sin(i*2))],c,.8,18)
    bx((.62,4.72,.38),(1.55,.34,.06),OAK,.8);bx((.62,4.55,.95),(1.55,.03,.05),OAK,.8)
    # 织布机，从门上的玻璃和橱窗左边看得到
    lx,ly=-1.95,3.2
    for a in(-.6,.6):
        for b in(-.65,.65):bx((lx+a,ly+b,.78),(.08,.08,1.56),OAK,.8)
        bx((lx+a,ly,1.50),(.07,1.35,.09),OAK,.85);bx((lx+a,ly,.45),(.07,1.35,.09),OAK,.7)
    for y,z in((-.65,.86),(.65,.86),(-.1,1.52)):tubeg([(lx-.62,ly+y,z),(lx+.62,ly+y,z)],.045,OAKD,.85,12)
    for i in range(60):x=lx-.5+i*1.0/59;tubeg([(x,ly-.65,.90),(x,ly+.65,.90)],.0022,lin('efe4cc'),.9,3)
    P=np.array([[[lx-.5+u,ly-.66+v,.905] for u in np.linspace(0,1,21)] for v in np.linspace(0,.6,25)]);C=np.array([[DYE[[0,4,0,8,0,2][j//2%6]]*(.95+.1*((i+j)%2)) for i in range(21)] for j in range(25)]).reshape(-1,3);tri(G,P.reshape(-1,3),grid(P),C,.95,np.tile([0,0,1.],(525,1)))
    # 柜台：一叠毯子、剪刀旁的木尺
    bx((1.65,1.45,.90),(1.5,.62,.05),OAK,.85,b=.01);bx((1.65,1.45,.45),(1.4,.54,.86),OAK*.9,.65)
    for x,cs in((1.25,(0,2,4)),(1.78,(9,0,11))):
        for k,c in enumerate(cs):cloth((x,1.40,.925+.075*k),(.44,.40,.07),DYE[c],DYE[(c+5)%13] if k%2==0 else None)
    pendant(1.05,1.25,2.20,.16,lin('c9b08a'));pendant(-1.2,2.4,2.12,.16,lin('c9b08a'))
# ---------------- 小吃铺：蒸笼、包子、面 ----------------
BAM,BAMD=lin('d8b27a'),lin('b3854f')
def steamer(at,r,layers,lid=True,buns=False):
    h=.092
    for k in range(layers):
        z=at+[0,0,h*k];c=BAM*R.uniform(.90,1.07);rev(z,[(r*.97,0),(r,.002),(r,.060),(r*.985,.062),(r*.985,.086),(r*.955,.088),(r*.955,.02)],c,np.array([.35,.55,.8,.7,.6,.4,.2]),44)
        for zz in(.010,.052):rev(z+[0,0,zz],[(r*1.0,0),(r*1.018,.002),(r*1.018,.012),(r,.014)],BAMD*R.uniform(.9,1.1),.8,44)
        a=R.uniform(3.9,5.5)
        for d in(-.05,.05):tubeg([at+[np.cos(a+d)*r*1.02,np.sin(a+d)*r*1.02,h*k+.012],at+[np.cos(a+d)*r*1.02,np.sin(a+d)*r*1.02,h*k+.056]],.004,lin('8f6a3c'),.8,4)     # 藤扎的地方
    t=at+[0,0,h*layers]
    if lid:
        rev(t,[(r*.99,0),(r*1.01,.004),(r*1.01,.036),(r*.985,.040)],BAMD,.85,44)
        a=np.linspace(0,2*pi,73)
        for i in range(15):   # 编的盖面
            q=1-(i+.5)/15.5;rr=r*.98*q;z=.040+.062*(1-q**2.2);p=np.c_[np.cos(a)*rr,np.sin(a)*rr,z+.0042*np.cos(a*18+pi*(i%2))]+t;tubeg(p,r*.036,BAM*R.uniform(.90,1.10),.92,4)
        rev(t,[(r*.97,.034),(r*.5,.084),(0,.098)],BAMD*.6,.5,36);tubeg([t+[-.035,0,.100],t+[-.03,0,.130],t+[.03,0,.130],t+[.035,0,.100]],.008,BAMD,.95,6)
    if buns:
        rev(t,[(0,-.035),(r*.95,-.035)],lin('eadfc4'),.6,30)
        for q,n in((0,1),(.62,6)):
            for i in range(n):b=2*pi*i/n+.3;bun(t+[np.cos(b)*r*q,np.sin(b)*r*q,-.034],.054)
def bun(at,r):
    at=np.array(at);p=[(r*.70,0),(r*.95,r*.18),(r*1.02,r*.48),(r*.92,r*.80),(r*.66,r*1.04),(r*.40,r*1.13),(r*.22,r*1.17),(r*.12,r*1.12),(0,r*1.06)];w=[0,0,.004,.022,.055,.10,.16,.2,0]
    rev(at,p,np.array([lin('e8d8b8')*.92]+[lin('f8eedb')]*8),np.array([.45,.7,.95,1,1,.95,.85,.6,.5]),40,wob=lambda t,i:w[i]*np.cos(t*14+i*.55),tilt=rz(R.uniform(0,6)),gloss=.12)
def bowl(at,r,c1,c2,food=None):
    at=np.array(at);rev(at,[(r*.42,0),(r*.44,.012),(r*.40,.014),(r*.72,r*.30),(r*.95,r*.62),(r,r*.80),(r*.975,r*.805),(r*.90,r*.60),(r*.5,r*.25),(0,r*.2)],np.array([c1,c1,c1,c1,c1,c2,c2,c1,c1,c1]),np.array([.4,.5,.6,.8,.95,1,1,.7,.5,.5]),32,gloss=.7)
    if food=='面':
        rev(at+[0,0,r*.62],[(0,0),(r*.90,0)],lin('c98a45'),.85,28,gloss=.8)
        for i in range(34):
            a=R.uniform(0,6);q=R.uniform(0,.55)*r;t=np.linspace(0,1,9);b=R.uniform(0,6);p=at+np.c_[np.cos(a)*q+np.cos(b)*(t-.5)*r*.9+.01*np.sin(t*7+i),np.sin(a)*q+np.sin(b)*(t-.5)*r*.9,r*.63+.016*np.sin(pi*t)*R.uniform(.5,1.6)];p[:,:2]=at[:2]+(p[:,:2]-at[:2])*np.minimum(1,r*.86/np.maximum(1e-6,np.linalg.norm(p[:,:2]-at[:2],axis=1)))[:,None];tubeg(p,.0030,lin('f0d79a')*R.uniform(.93,1.05),.9,4)
        for s in(-1,1):rev(at+[s*r*.34,-.01,r*.72],[(0,.014),(.020,.010),(.026,0),(.018,-.008)],np.array([lin('f2b13c')]*2+[lin('fbf6ea')]*2),1.,20,gloss=.5)
        for i in range(16):a=R.uniform(0,6);q=R.uniform(0,.6)*r;ring(at+[np.cos(a)*q,np.sin(a)*q,r*.72],.006,.0022,lin('6f9a3e'),1.,8)
def shop_steam():
    room(-2.4,2.4,4.38,lin('efe0c2'),lin('dcd8c4'),lin('a9b59a'),True,lin('b99468'),door=(1.16,))
    # 蒸台：贴着打开的窗，四摞蒸笼，热气往街上走
    bx((-1.0,.52,.535),(2.40,.84,.05),lin('a9a49a'),.8,b=.012)
    bx((-1.0,.95,.27),(2.4,.03,.5),OAKD,.6)
    for x in(-1.86,-1.36,-.84):rev(np.array([x,.42,.56]),[(.17,0),(.235,.004),(.24,.03),(.225,.045),(.21,.045)],lin('6e6f70'),.7,36,gloss=.4)
    steamer(np.array([-1.86,.42,.60]),.215,6);steamer(np.array([-1.36,.42,.60]),.215,4);steamer(np.array([-.84,.42,.60]),.215,2,False,True)
    # 斜靠着的那只空盖
    # 出笼的包子排在木盘里，递出去就吃
    bx((-.27,.30,.575),(.52,.40,.025),OAK*1.05,.9,b=.008)
    for e in(-1,1):bx((-.27,.30+e*.19,.60),(.52,.018,.045),OAK,.9)
    for i in range(4):
        for j in range(3):
            if (i,j)!=(3,0):bun((-.45+.12*i,.185+.115*j,.588),.052)
    # 竹筷筒、一摞碗
    rev(np.array([-.02,.68,.56]),[(.045,0),(.048,.13),(.042,.13),(.04,.02)],BAMD,.8,18)
    for i in range(16):a=R.uniform(0,6);q=R.uniform(0,.03);tubeg([(-.02+np.cos(a)*q*.5,.68+np.sin(a)*q*.5,.58),(-.02+np.cos(a)*q*1.5,.68+np.sin(a)*q*1.5,.80)],.0032,OAKD,.9,4)
    # 屋里：面摊吧台、四张凳、台上三碗面
    bx((-1.25,3.45,1.03),(2.3,.50,.06),OAK,.9,b=.014);bx((-1.25,3.60,.5),(2.25,.08,1.0),lin('b99468'),.65)
    for i in range(16):bx((-2.35+.147*i,3.55,.5),(.13,.02,.96),lin('b99468'),.7)
    for x in(-2.0,-1.35,-.7):
        bowl((x,3.36,1.06),.105,lin('f1ead8'),lin('6f86a8'),'面');bx((x,2.98,.70),(.34,.30,.045),OAK,.9,b=.012)
        for a in(-1,1):
            for b in(-1,1):tubeg([(x+a*.12,2.98+b*.10,.69),(x+a*.17,2.98+b*.14,.0)],.016,OAKD,.7,8)
    # 灶上的大汤锅，后墙两层碗
    rev(np.array([-1.9,4.05,1.0]),[(.20,0),(.22,.02),(.22,.30),(.235,.31),(.235,.325),(.20,.325),(.19,.2)],lin('8f9698'),.8,36,gloss=.6);bx((-1.25,4.08,.5),(2.2,.56,.98),lin('9a9488'),.6)
    for z in(1.55,1.95):
        bx((-1.25,4.24,z),(2.1,.26,.035),OAK,.8)
        for i in range(8):
            for k in range(5 if (i+int(z*10))%3 else 3):bowl((-2.15+.255*i,4.22,z+.018+.026*k),.085,lin('f1ead8'),[lin('6f86a8'),lin('b9705a')][(i//2)%2])
    # 中间的小饭桌，一碗吃到一半的面，一碟包子
    bx((.10,1.95,.735),(.86,.70,.045),OAK,.95,b=.014)
    for a in(-1,1):
        for b in(-1,1):bx((.10+a*.37,1.95+b*.29,.36),(.055,.055,.72),OAKD,.7)
    bowl((-.08,1.88,.76),.105,lin('f1ead8'),lin('6f86a8'),'面');rev(np.array([.28,1.92,.76]),[(.05,0),(.10,.012),(.125,.022),(.12,.024),(0,.012)],lin('f1ead8'),.95,28,gloss=.7)
    for q in((.25,1.90),(.33,1.95),(.27,1.98)):bun((*q,.775),.045)
    for x in(-.62,.80):bx((x,1.95,.45),(.32,.32,.04),OAK,.9,b=.012);[tubeg([(x+a*.11,1.95+b*.11,.44),(x+a*.15,1.95+b*.15,0)],.015,OAKD,.7,8) for a in(-1,1) for b in(-1,1)]
    pendant(-1.9,3.2,1.95,.15,lin('b9705a'));pendant(-1.0,3.2,1.95,.15,lin('b9705a'));pendant(.10,1.95,1.95,.17,lin('b9705a'));pendant(-1.3,.95,2.30,.13,lin('b9705a'))
{17450:shop_flower,17449:shop_yarn,17448:shop_steam}[W]()
if W==17450:WO=W;exec(open('/tmp/k/out_door.py').read())
G.save(f'out/g{W}.npz');L.v and L.save(f'out/l{W}.npz')
json.dump(LAMPS,open(f'out/lamp{W}.json','w'))

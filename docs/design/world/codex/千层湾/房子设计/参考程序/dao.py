# 千层湾的房子：每年收完稻，就在旧屋顶上再铺一层新稻草。底下旧的发灰长苔，顶上今年的是金色
import math,random,numpy as np,anime
from fang import face_,B
from gx import two,lam
DOOR=['dr0','dr1','dr2','dr3','dr4']       # 门和自家的船同一个颜色
def stack(E,f,w,d,zb,n,sd,o=.95,near=False,mid=True,t=.36,steep=1.15,ey=()):       # 一层一层的稻草顶，层与层之间留一道影子
    R=random.Random(sd);sw=d>w
    M=(lambda u,v,z:f(v,u,z)) if sw else (lambda u,v,z:f(u,v,z))
    if sw:w,d=d,w
    hw,hd=w/2+o,d/2+o;S=min(hd-.32,hd);seg=6 if mid else 3
    def ring(s,z,wob):
        a,b=hw-s*.82,hd-s;r=min(b,1.1)*.9;P=[]
        for cx,cy,a0 in((a-r,b-r,0),(-a+r,b-r,1),(-a+r,-b+r,2),(a-r,-b+r,3)):
            for i in range(3 if mid else 2):q=(a0+i/(2 if mid else 1))*math.pi/2;P.append((cx+r*math.cos(q),cy+r*math.sin(q)))
        Q=[]
        for i,(p,q) in enumerate(zip(P,P[1:]+P[:1])):
            L=math.hypot(q[0]-p[0],q[1]-p[1]);k=max(1,int(L/(1.5 if near else 3))) if mid else 1
            for j in range(k):Q.append((p[0]+(q[0]-p[0])*j/k,p[1]+(q[1]-p[1])*j/k))
        return [(x,y,z+wob*math.sin(x*1.1+sd)*math.cos(y*.9+sd*.7)) for x,y in Q]
    F=lambda m,q:E['face'](m,(q if sw else q[::-1]),None,True)
    z=zb;tops=[]
    for k in range(n):
        s0=S*k/n;s1=S*(k+1)/n+(.0 if k<n-1 else -.0);run=s1-s0;rise=run*steep*(1+.25*k/n);age=(k+.5)/n
        m='sw3' if k==n-1 else 'sw2' if age>.6 else 'sw1' if age>.3 else 'sw0'
        lip=t*(1+.25*R.random());w_=.10 if k<n-1 else .05
        A=ring(s0+.22,z-.05,w_);B_=ring(s0,z+lip*.55,w_);C=ring(s0+.10,z+lip,w_);D=ring(s1+.12,z+lip+rise*.72,w_)
        z2=z+lip+rise*.72;K=min(len(A),len(B_),len(C),len(D))
        for P,Q,mm in((A,B_,'swd' if k else 'sw0'),(B_,C,m),(C,D,m)):
            if len(P)!=len(Q):          # 圈上的点数不一样时，重新取点
                Q=res(Q,len(P))
            for i in range(len(P)):j=(i+1)%len(P);F(mm,[M(*P[i]),M(*P[j]),M(*Q[j]),M(*Q[i])])
            if P is A:A_=Q;B_=Q
            elif P is B_:C=Q
        if k==0:
            for i in range(len(A)):j=(i+1)%len(A);E['face']('swd',[M(*A[i]),M(*A[j]),M(A[j][0]*.8,A[j][1]*.6,zb),M(A[i][0]*.8,A[i][1]*.6,zb)],None,True)
        if mid and near:          # 层边上毛毛的草头
            q=np.random.RandomState(sd+k);P=[]
            for i in range(len(C)):
                j=(i+1)%len(C);L=math.dist(C[i],C[j]);c=int(L*14);u=q.uniform(0,1,c);P+=[M(*(np.array(C[i])*(1-a)+np.array(C[j])*a)) for a in u]
            anime.blades('lgs' if k>=n-2 else 'lgt',P,.2,.035,1.6,sd+k)
        if k==0 and near:
            for i in range(0,len(C),3):
                if R.random()<.5:p=C[i];E['ball']('grf',M(p[0]*.97,p[1]*.97,p[2]+.02),R.uniform(.18,.34),.35,7)
        tops.append((z,s0));z=z2-.06
    b=hd-S-.12;a=max(.6,hw-S*.82-.1)
    L_=[M(-a,0,z+.12),M(a,0,z+.12)];E['cyl']('sw3',L_[0],L_[1],.34,8)
    if mid:          # 屋脊上压着一捆一捆的草，两头翘起一小撮
        c=max(2,int(a*2/1.1))
        for i in range(c+1):u=-a+2*a*i/c;E['cyl']('sw2',M(u,-.5,z-.12),M(u,.02,z+.5),.15,6,.13);E['cyl']('sw2',M(u,.5,z-.12),M(u,-.02,z+.5),.15,6,.13)
        for e in(-1,1):E['ball']('sw3',M(e*(a+.05),0,z+.1),.36,.95,8)
    for k,e in ey:          # 层间的小窗
        if k<n:zz,s=tops[k];v=hd-s-.02;g='gloP' if E['NIGHT'] else 'gls0';f.box('wl0',e-.62,v*0+d/2-s+o-.35,zz-.5,e+.62,d/2-s+o-.02,zz+.02);f.box(g,e-.5,d/2-s+o-.1,zz-.42,e+.5,d/2-s+o+.0,zz-.04)
    return z
def res(Q,n):
    P=np.array(Q+[Q[0]]);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];t=np.linspace(0,L[-1],n,endpoint=False);return [tuple(np.interp(v,L,P[:,i]) for i in range(3)) for v in t]
def boards(f,P,m,t0,t1,z0,z1,near,w=.42):
    B(f,P,m,t0,0,z0,t1,.05,z1)
    if near:
        n=max(1,int((t1-t0)/w))
        for i in range(n+1):t=t0+(t1-t0)*i/n;B(f,P,'wl2',t-.03,.05,z0,t+.03,.08,z1)
def win(f,P,c,w,z,h,E,near,on,sh=None):
    B(f,P,'wl0',c-w/2-.08,.03,z-.08,c+w/2+.08,.1,z+h+.08);B(f,P,'gloP' if E['NIGHT'] and on else 'gls0',c-w/2,.05,z,c+w/2,.12,z+h)
    n=max(2,int(w/.3))
    if near:[B(f,P,'bam',c-w/2+w*i/n-.02,.12,z,c-w/2+w*i/n+.02,.15,z+h) for i in range(n+1)]
    if sh:q=P(c,.55);two(f,sh,[(*P(c-w/2-.1,.1),z+h+.12),(*P(c+w/2+.1,.1),z+h+.12),(*P(c+w/2+.1,.62),z+h*.62),(*P(c-w/2-.1,.62),z+h*.62)])      # 往上撑开的窗板
def layers(q):return [2,3,3,4,4,5,5,6][q['id']*7%8 if isinstance(q['id'],int) else 3]
def house(E,q,st):
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.02);w,d=q['w'],q['d'];hw,hd=w/2,d/2;sd=int(q['x0']*31+q['y0']*17)%99991;R=random.Random(sd);D=E['dc'](q['x'],q['y']);near=D<45;mid=D<170;NI=E['NIGHT']
    h=2.75;n=layers(q);dc=DOOR[sd%5]
    f.box('bal',-hw-.1,-hd-.1,-3,hw+.1,hd+.1,.42)
    if not q['main']:f.box('cla',-hw,-hd,.4,hw,hd,2.4);stack(E,f,w,d,2.35,2,sd,.5,near,mid,.28);return
    f.box('cla' if R.random()<.72 else 'clb',-hw,-hd,.4,hw,hd,h+.3);big=n>=4;lit=lambda p:R.random()<p
    stack(E,f,w,d,h,n,sd,.95,near,mid,.34,1.0+.09*max(0,n-3),((1,R.uniform(-.2,.2)*w),) if big and D<200 else ())
    if D>330:return
    for s,L in(('f',hw),('b',hw),('l',hd),('r',hd)):
        P=face_(f,s,hw,hd);[B(f,P,'wl0',t-.1,0,0,t+.1,.1,h+.3) for t in(-L+.05,L-.05)]
        if s!='f' and mid:boards(f,P,'tar',-L+.15,L-.15,.35,1.35,near);c=0
        if s in 'lr' and D<130:win(f,P,R.uniform(-.2,.2)*L,1.1,1.5,.85,E,near,lit(.7))
    P=face_(f,'f',hw,hd);m=max(2,round(w/2.6));T=[-hw+.1+(w-.2)*i/m for i in range(m+1)];dr=R.randrange(m);shop=q['role']=='shop' or lit(st.get('shop',.25))
    for i,(a,b) in enumerate(zip(T,T[1:])):
        c=(a+b)/2;B(f,P,'wl0',b-.08,0,0,b+.08,.1,h+.2) if i<m-1 else 0
        if i==dr:B(f,P,'gloP' if NI and shop else 'dark',c-.85,.0,.1,c+.85,.05,2.2);boards(f,P,dc,c-.85,c+(0 if shop else .85),.1,2.2,near,.4);B(f,P,'wl0',c-.95,.0,2.2,c+.95,.14,2.36);f.box('bal',c-1,hd,0,c+1,hd+.6,.12)
        elif shop:
            B(f,P,'tar',a+.12,0,0,b-.12,.5,.8);B(f,P,'wl1',a+.06,0,.8,b-.06,.62,.88);B(f,P,'gloP' if NI else 'dark',a+.14,0,.88,b-.14,.04,2.1)
            two(f,dc,[(a+.1,hd+.05,2.35),(b-.1,hd+.05,2.35),(b-.1,hd+1.15,1.95),(a+.1,hd+1.15,1.95)]);[f.cyl('bam',(t,hd+.55,.88),(t,hd+1.1,1.95),.025,4) for t in(a+.15,b-.15)]
            if near:
                for j in range(int((b-a-.4)/.42)):x=a+.35+j*.42;f.cyl('bam',(x,hd+.3,.88),(x,hd+.3,.98),.17,9,.2);[f.ball(['noW','noW','th3','grf'][(j+sd)%4],(x+u,hd+.3+v,1.02),.075,.85,7) for u,v in((-.08,0),(.08,.03),(0,-.08))]
        else:boards(f,P,'tar',a+.1,b-.1,.35,1.15,near);win(f,P,c,min(1.6,b-a-.6),1.3,.95,E,near,lit(.7),dc if lit(.5) else None)
    if D<100:          # 屋檐下平常的东西
        e=hw*.75*R.choice([-1,1])
        if lit(.4):     # 靠墙的稻草捆
            for j in range(R.randint(2,4)):x=e-.5+j*.36;f.cyl('sw3',(x,hd+.5,0),(x+.05,hd+.22,1.05),.17,7,.1);f.cyl('sw2',(x+.05,hd+.24,.9),(x+.06,hd+.12,1.35),.07,7,.2)
        elif lit(.5):f.cyl('wl1',(e,hd+.5,0),(e,hd+.5,.6),.32,10,.36);f.cyl('wtr' if near else 'gls0',(e,hd+.5,.5),(e,hd+.5,.52),.31,10)
        elif lit(.5):f.box('wl1',e-.7,hd+.3,.4,e+.7,hd+.7,.47);[f.box('wl0',e+u,hd+.35,0,e+u+.08,hd+.65,.4) for u in(-.6,.52)]
        if NI or lit(.3):u=(T[dr]+T[dr+1])/2+1.15;f.cyl('wl0',(u,hd,2.2),(u,hd+.45,2.2),.03,4);f.cyl('gloP' if NI else 'paper',(u,hd+.42,1.75),(u,hd+.42,2.1),.14,10,.17);lam(E,f,(u,hd+.8,1.9),40)
def boat(E,f,u,v,z,l,c,a=math.pi/2,D=50):        # 尖头的稻船
    g=E['Fr'](*f(u,v,0)[:2],f.a+a,f(u,v,z)[2]);n=10 if D<90 else 5;K=[]
    for i in range(n+1):t=-1+2*i/n;K.append((t*l/2,l*.15*(1-abs(t)**2.8)+.04,.5+.42*abs(t)**2.4))
    for (u0,b,h),(u2,b2,h2) in zip(K,K[1:]):
        for e in(-1,1):two(g,c,[(u0,e*b*.55,-.3),(u2,e*b2*.55,-.3),(u2,e*b2,h2-.1),(u0,e*b,h-.1)]);two(g,'pl',[(u0,e*b,h-.1),(u2,e*b2,h2-.1),(u2,e*b2*1.05,h2),(u0,e*b*1.05,h)])
        two(g,'wl1',[(u0,-b*.7,.1),(u2,-b2*.7,.1),(u2,b2*.7,.1),(u0,b*.7,.1)])
    for x in(-l*.2,l*.14):g.box('wl1',x-.13,-l*.13,.34,x+.13,l*.13,.4)
def funaya(E,q):          # 舟屋：底下停船，上面住人，屋顶也是一层一层的
    H=E['H'];best=min(range(4),key=lambda k:H(q['x']-math.sin(q['a']+k*math.pi/2)*11,q['y']+math.cos(q['a']+k*math.pi/2)*11));a=q['a']+best*math.pi/2;w,d=(q['d'],q['w']) if best%2 else (q['w'],q['d'])
    f=E['Fr'](q['x'],q['y'],a,0);hw,hd=w/2,d/2;sd=q['id']*37%9973;R=random.Random(sd);D=E['dc'](q['x'],q['y']);near=D<48;mid=D<190;NI=E['NIGHT'];n=layers(q);dc=DOOR[sd%5];lit=lambda p:R.random()<p
    z1=3.0+R.uniform(-.1,.25);z2=z1+2.35
    f.box('bal',-hw,-hd,-3,hw,-hd*.35,2.1);two(f,'bal',[(-hw,-hd*.35,2.0),(hw,-hd*.35,2.0),(hw,hd*.75,-.7),(-hw,hd*.75,-.7)])       # 斜斜伸进水里的船道
    for e in(-1,1):
        f.box('bal',e*hw-(.0 if e<0 else .3),-hd,-4,e*hw+(.3 if e<0 else .0),hd*.7,1.25);f.box('tar',e*hw-(.0 if e<0 else .16),-hd,1.2,e*hw+(.16 if e<0 else .0),hd*.98,z1)
        for v in(hd-.12,0):f.cyl('wl0',(e*(hw-.12),v,-4),(e*(hw-.12),v,z1),.14,8)
    f.cyl('wl0',(0,hd-.12,-4),(0,hd-.12,z1),.12,8) if w>9.2 else 0
    f.box('tar',-hw,-hd,2.0,hw,-hd+.15,z1);f.box('wl0',-hw-.12,-hd-.05,z1-.18,hw+.12,hd+.12,z1+.06);f.box('cla' if lit(.6) else 'clb',-hw,-hd,z1+.05,hw,hd-.75,z2+.3)
    stack(E,f,w,d,z2,n,sd,.8,near,mid,.34,.98+.1*max(0,n-3),((1,R.uniform(-.2,.2)*w),) if n>=4 and D<240 else ())
    if D>420:return
    boat(E,f,R.uniform(-.1,.1)*w,hd*R.uniform(.1,.75),.05,5.6,dc,D=D) if lit(.72) else 0
    P=lambda t,o:(t,hd-.75+o);B(f,P,'tar',-hw+.05,0,z1+.05,hw-.05,.05,z1+.75)
    m=max(2,round(w/2.7))
    for i in range(m):c=-hw+w*(i+.5)/m;win(f,P,c,w/m-.7,z1+.85,1.1,E,near,lit(.72),dc if lit(.4) else None)
    for i in range(m+1):t=-hw+.08+(w-.16)*i/m;f.cyl('wl0',(t,hd-.06,z1),(t,hd-.06,z2+.2),.07,6)
    for z in((.45,.9) if mid else (.9,)):f.cyl('bam',(-hw,hd-.06,z1+z),(hw,hd-.06,z1+z),.04,5)
    if D<130:
        if lit(.5):      # 栏杆上晒的东西
            for j in range(R.randint(2,4)):u=-hw*.7+j*.8;two(f,R.choice(['pl','dr0','dr2','paper','nb0']),[(u,hd+.0,z1+.92),(u+.62,hd+.0,z1+.92),(u+.6,hd+.03,z1+.2),(u+.02,hd+.03,z1+.25)])
        elif lit(.5):[f.cyl('sw3',(-hw*.6+j*.4,hd+.02,z1+.95),(-hw*.6+j*.4,hd+.05,z1+.35),.05,6,.14) for j in range(5)]
        for s,L in(('l',hd),('r',hd)):Q=face_(f,s,hw,hd);win(f,Q,0,1.1,z1+.9,.9,E,near,lit(.6))
        if NI and lit(.8):f.cyl('gloP',(0,hd*.2,z1-.75),(0,hd*.2,z1-.4),.15,10,.18);lam(E,f,(0,hd*.5,z1-.7),60,near=110)
        elif NI is False:f.cyl('paper',(0,hd*.2,z1-.75),(0,hd*.2,z1-.4),.15,10,.18)
def rick(E,x,y,z,h=4.2,sd=1,near=False):         # 田边的草垛：稻草绕着一根竿子堆，圆圆的，每年用掉再堆
    f=E['Fr'](x,y,sd,z);n=16 if near else 10;f.cyl('bam',(0,0,-.3),(0,0,h+.7),.05,6);Q=[(0,1.0),(.16,1.3),(.4,1.42),(.62,1.12),(.82,.62),(1.0,.12)]
    for i,((a,r),(b,s)) in enumerate(zip(Q,Q[1:])):f.cyl(['sw1','sw2','sw2','sw3','sw3'][i],(0,0,a*h),(0,0,b*h),r,n,s)
    f.cyl('sw3',(0,0,.8*h),(0,0,.86*h),.78,n,.5)
    if E['dc'](x,y)<90:
        for k,(a,r) in enumerate(((.02,1.05),(.38,1.42),(.8,.76))):anime.blades('lgs',[f(r*math.cos(t),r*math.sin(t),a*h-.05) for t in np.linspace(0,6.28,90 if near else 30)],.2,.05,1.5,k)
def fields(E,rad=520,snow=False):        # 梯田：每一块平平的，矮石墙挡着土，水从上一块流到下一块
    from shapely.geometry import Point,LineString
    import shapely
    OX,OY=E['OX'],E['OY'];H=E['H'];cx,cy=E['cam'][:2];near=[];LV=[]
    for g,p in E['R']['地块']:
        k=p['kind']
        if not k.startswith('paddy') or g.geom_type!='Polygon':continue
        c=g.centroid;x,y=c.x-OX,c.y-OY;D=E['dc'](x,y)
        if D>rad:continue
        if k=='paddyw' or (int(x*3+y*5)%5<2):k='paddyw'
        g=g.buffer(.9,join_style=2).simplify(.25);C=[(a-OX,b-OY) for a,b in list(g.exterior.coords)[:-1]];C=C if g.exterior.is_ccw else C[::-1];zs=[H(*a) for a in C];z=max(zs)+.10
        E['face']('grf',[(*a,z) for a in C],None,True)
        for a,b in zip(C,C[1:]+C[:1]):
            mm='bal' if D<150 and (int(x)+int(y))%5<3 else 'grf'
            for q in([(*a,z-2.4),(*b,z-2.4),(*b,z),(*a,z)],):E['face'](mm,q,None);E['face'](mm,q[::-1],None)
        i=g.buffer(-.5 if D<200 else -.8)
        for s in getattr(i,'geoms',[i]):
            if s.is_empty or s.geom_type!='Polygon':continue
            I=[(a-OX,b-OY) for a,b in list(s.exterior.coords)[:-1]];I=I if s.exterior.is_ccw else I[::-1];E['face']({'paddyw':'wtr','paddy':'grr','paddyg':'gry'}[k],[(*a,z+.03) for a in I],None,True)
            if snow and D<130:
                x0,y0,x1,y1=s.bounds;r=np.random.RandomState(int(x+y*3)&65535);q=np.stack([r.uniform(x0,x1,int((x1-x0)*(y1-y0)*5)),r.uniform(y0,y1,int((x1-x0)*(y1-y0)*5))],-1);q[:,1]=np.round(q[:,1]/.7)*.7+r.normal(0,.04,len(q));q=q[shapely.contains_xy(s,q[:,0],q[:,1])];anime.blades('lgt',np.c_[q-[OX,OY],np.full(len(q),z)],.2,.03 if D<60 else .06,.3,3) if k!='paddyw' else 0
            if snow:continue
            dn=0 if D>240 else (2.2 if D>120 else 7 if D>55 else 20);dn=dn*(.10 if k=='paddyw' else 1) if D<130 or k!='paddyw' else 0
            if dn:
                r=np.random.RandomState(int(x+y*3)&65535);x0,y0,x1,y1=s.bounds;m=int((x1-x0)*(y1-y0)*dn);q=np.stack([r.uniform(x0,x1,m),r.uniform(y0,y1,m)],-1)
                if k=='paddyw':q=np.round(q/[.8,.45])*[.8,.45]+r.normal(0,.03,q.shape)
                q=q[shapely.contains_xy(s,q[:,0],q[:,1])];P=np.c_[q-[OX,OY],np.full(len(q),z)];wd=.03 if D<55 else .07 if D<120 else .16
                anime.blades({'paddyw':'lga','paddy':'lga','paddyg':'lgs'}[k],P[::2],.3 if k=='paddyw' else .62,wd,.5,3);anime.blades({'paddyw':'lgb','paddy':'lgb','paddyg':'lgt'}[k],P[1::2],.26 if k=='paddyw' else .58,wd,.5,4)
        LV.append((x,y,z,k))
    return LV

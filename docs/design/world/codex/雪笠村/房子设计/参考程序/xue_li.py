# 雪笠村的房子：照着头上的雪笠盖的，又尖又陡，雪自己滑下来；屋里一炉火不灭，笠尖总是没有雪
import math,random,numpy as np,anime
from fang import face_,B
from gx import two,lam
PR=[(0,1.0,0),(.10,.90,.55),(.24,.74,1.75),(.42,.545,3.9),(.60,.365,6.5),(.76,.225,8.9),(.88,.135,10.8),(1.0,.05,12.9)]      # 往上多远、有多宽、多高
def prof(s):a=[p[0] for p in PR];return np.interp(s,a,[p[1] for p in PR]),np.interp(s,a,[p[2] for p in PR])
def hat(E,f,w,d,zb,h,sd,near=False,mid=True,lift=1.0,snow=1.,vent=True,tip=True):       # 一顶笠：后面压得低，前面掀起来
    R=random.Random(sd);N=36 if near else 24 if mid else 14;hw,hd=w/2,d/2;lx,ly=R.uniform(-.5,.5),R.uniform(-.45,.45);k=h/12.9;ph=R.uniform(0,6)
    def P(t,s,o=0):
        r,z=prof(s);c,q=math.cos(t),math.sin(t);e=.62+.38*min(1,s*1.6);x=abs(c)**e*math.copysign(1,c)*hw;y=abs(q)**e*math.copysign(1,q)*hd
        m=min(hw,hd)*.95;g=min(1,s*1.25);x,y=x*(1-g)+m*c*g,y*(1-g)+m*q*g;zz=zb+z*k;fr=math.exp(-((t-math.pi/2)/.42)**2)*lift*(1-s)**5
        n=(1+o/max(1.2,m*r))*r;b=s**2;return (x*n+lx*b*1.5+.10*math.sin(3*t+ph)*(1-s),y*n+ly*b*1.5,zz+fr*1.35+o*.75+.10*math.sin(2*t+ph)*(1-s))
    TT=[math.tau*i/N for i in range(N+1)];S=[0,.05,.11,.18,.26,.34,.43,.52,.61,.70,.80] if mid else [0,.2,.45,.8]
    F=E['face'];sm=True
    def band(sa,sb,m,o=0):
        for a,b in zip(TT,TT[1:]):F(m,[f(*P(a,sa,o)),f(*P(a,sb,o)),f(*P(b,sb,o)),f(*P(b,sa,o))],None,sm)
    for i,(a,b) in enumerate(zip(S,S[1:])):band(a,b,'th0' if i<3 else 'th1' if i<6 else 'th2',-.34 if snow and 1<=i<=5 else 0)
    for a,b in zip(TT,TT[1:]):       # 檐边厚厚一圈，底下是暗的
        p,q=P(a,0),P(b,0);u,v=(p[0]*.985,p[1]*.985,p[2]-.42),(q[0]*.985,q[1]*.985,q[2]-.42);F('th1',[f(*u),f(*p),f(*q),f(*v)],None,True);F('thd',[f(*u),f(*v),f(q[0]*.72,q[1]*.72,q[2]+.5),f(p[0]*.72,p[1]*.72,p[2]+.5)],None,True)
    NI=E['NIGHT']
    if vent:      # 笠尖下面留一圈透气的口，热气从这里出去
        band(.80,.86,'thd',-.12)
        g='gloH' if NI else 'th2'
        for a,b in zip(TT,TT[1:]):F(g,[f(*P(a,.80,-.08)),f(*P(a,.862,-.02)),f(*P(b,.862,-.02)),f(*P(b,.80,-.08))],None,True)
        if mid:
            for t in TT[:-1:2 if near else 3]:E['cyl']('wl0',f(*P(t,.795,.03)),f(*P(t,.868,.05)),.05,4)
        for a,b in zip(TT,TT[1:]):F('th2',[f(*P(a,.862,.24)),f(*P(a,1)),f(*P(b,1)),f(*P(b,.862,.24))],None,True);F('thd',[f(*P(a,.862,.24)),f(*P(b,.862,.24)),f(*P(b,.862,-.1)),f(*P(a,.862,-.1))],None,True)
        E['cyl']('wl0',f(*P(0,1)),f(P(0,1)[0]+lx*.3,P(0,1)[1]+ly*.3,P(0,1)[2]+.55),.12,6,.03)
    else:band(.80,1,'th2')
    if snow:      # 一整片厚雪，边上圆圆的，往上化开
        wx,wy=math.cos(f.a),math.sin(f.a)
        def edge(t):                     # 向南的一面化得多
            s=math.sin(t+f.a);return .60-.13*max(0,s)+.045*math.sin(5*t+ph)+.03*math.sin(11*t+2*ph)
        lo=lambda t:.015+.012*math.sin(7*t+ph)+(.03 if math.sin(3*t+ph*2)>.93 else 0)
        K=[0,.04,.14,.27,.42,.57,.72,.86,.96,1];O=[0,.30,.42,.42,.40,.36,.32,.28,.18,0]
        for a,b in zip(TT,TT[1:]):
            for (u,o),(v,q) in zip(zip(K,O),zip(K[1:],O[1:])):
                g=lambda t,c,oo:f(*P(t,lo(t)+(edge(t)*snow-lo(t))*c,oo));F('snw',[g(a,u,o),g(a,v,q),g(b,v,q),g(b,u,o)],None,True)
        if near:
            for i in range(9):t=ph+i*.7+R.uniform(-.2,.2);s=edge(t)*snow+.05+R.random()*.07;p=P(t,s,.04);E['ball']('snw',f(*p),R.uniform(.12,.26),.5,7)
    return P
def eyelid(E,f,P,t,s,w=1.5,h=.8,on=True,near=True):         # 屋顶上掀起一小片，下面是窗
    p=P(t,s,.34);q=P(t,s+.02);n=math.atan2(p[1],p[0])-math.pi/2;g=E['Fr'](*f(p[0],p[1],0)[:2],f.a+n,f(p[0],p[1],p[2])[2]);G='gloP' if E['NIGHT'] and on else 'gls0'
    g.box('wl0',-w/2-.12,-1.6,-.12,w/2+.12,.30,.0);g.box(G,-w/2,-.5,0,w/2,.18,h*.72);[g.box('wl0',-w/2-.12+(w+.12)*i/3,-.3,0,-w/2+(w+.12)*i/3,.26,h*(.75 if i in(1,2) else .6)) for i in range(4)]
    A=[(-1+2*i/8) for i in range(9)];z=lambda u:h*(.52+.55*(1-u*u))
    for a,b in zip(A,A[1:]):
        c=w*.5+.42
        for (v0,k0),(v1,k1),m in(((.62,0),(-1.9,.35),'th1'),):two(g,m,[(a*c,v0,z(a)+k0),(b*c,v0,z(b)+k0),(b*c,v1,z(b)+k1),(a*c,v1,z(a)+k1)]);two(g,'thd',[(a*c,v0,z(a)-.26),(b*c,v0,z(b)-.26),(b*c,v0,z(b)),(a*c,v0,z(a))]);two(g,'snw',[(a*c*.96,v0-.05,z(a)+.17),(b*c*.96,v0-.05,z(b)+.17),(b*c*.96,v1,z(b)+k1+.2),(a*c*.96,v1,z(a)+k1+.2)]);two(g,'snw',[(a*c*.96,v0-.05,z(a)-.0),(b*c*.96,v0-.05,z(b)-.0),(b*c*.96,v0-.05,z(b)+.17),(a*c*.96,v0-.05,z(a)+.17)])
def smoke(E,p,sd,n=9,k=1.):        # 一缕热气，往一边慢慢散开
    R=random.Random(sd);x,y,z=p;C=E['C'];col=C.SMK
    for i in range(int(n*2.6)):
        t=i/(n*2.6);x+=(.10+.30*t)*k;y-=.05;z+=.42*(1-.35*t);anime.puff(x+.22*math.sin(i*.55+sd)*(.3+t),y,z,(.30+1.25*t)*k,(.50*(1-t)**1.1)*min(1,.35+i*.2),col)
def bank(E,f,w,d,sd,near,r0=1.0,h=.8,gap=.55):        # 从屋顶滑下来的雪，堆在四周，变成挡风的矮墙
    R=random.Random(sd+5);n=26 if near else 14
    for i in range(n):
        t=math.tau*i/n+R.uniform(-.05,.05);a=abs((t-math.pi/2+math.pi)%math.tau-math.pi)
        if a<gap:continue
        c,s=math.cos(t),math.sin(t);e=.7;x=abs(c)**e*math.copysign(1,c)*(w/2+r0);y=abs(s)**e*math.copysign(1,s)*(d/2+r0);E['ball']('snw',f(x,y,-.15),R.uniform(1.1,1.7),h*R.uniform(.45,.75),10 if near else 7)
def house(E,q,st={}):
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.02);w,d=q['w'],q['d'];hw,hd=w/2,d/2;sd=q.get('sd') or int(q['x0']*31+q['y0']*17)%99991;R=random.Random(sd);D=E['dc'](q['x'],q['y']);near=D<48;mid=D<190;NI=E['NIGHT'];lit=lambda p:R.random()<p
    if not q['main'] or w*d<45:       # 旁边的小仓，一顶小笠
        hat(E,f,w+1.6,d+1.6,1.25,4.6+R.random(),sd,near,mid and D<120,.7,1.35,False);f.box('wl0',-w*.36,-d*.36,-.4,w*.36,d*.36,2.1);f.box('dr%d'%(sd%4),-.5,d*.36,0,.5,d*.36+.08,1.95);bank(E,f,w,d,sd,near,.9,.6,.7) if mid else 0;return
    h=11.3+R.uniform(-1.3,1.9);h=min(h,14);W,Dd=w+3.4,d+3.4;P=hat(E,f,W,Dd,1.75,h,sd,near,mid,1.0,1.,True)
    if D>520:return
    n=16;rr=lambda t,k:(abs(math.cos(t))**.7*math.copysign(1,math.cos(t))*hw*k,abs(math.sin(t))**.7*math.copysign(1,math.sin(t))*hd*k)
    for i in range(n):        # 圆角的木墙，比檐缩进去，绕着屋子有一圈不沾雪的地
        a,b=math.tau*i/n,math.tau*(i+1)/n;p,s=rr(a,.92),rr(b,.92);two(f,'wl1' if i%2 else 'wl3',[(*p,-.5),(*s,-.5),(*s,2.75),(*p,2.75)]);f.cyl('wl0',(*p,-.5),(*p,2.75),.13,6)
    f.box('bal',-hw-.9,-hd-.9,-1.5,hw+.9,hd+1.3,.10)
    dc='dr%d'%(sd%4);y=hd*.93
    f.box('wl0',-1.25,y-.2,.1,1.25,y+.16,2.75);f.box('gloP' if NI else 'dark',-1.05,y+.1,.12,1.05,y+.2,2.55)
    for i in range(5):u=-1.0+i*.4;b=.0 if i%2 else .05;f.box(dc,u,y+.2+b,.35 if i<4 or not lit(.6) else 1.2,u+.4,y+.27+b,2.5)       # 厚厚的棉门帘
    f.box('noW',-1.02,y+.24,1.75,1.02,y+.34,1.9)
    for e in(-1,1):
        u=e*hw*.55;f.box('wl0',u-.72,y-.35,1.15,u+.72,y+.12,2.2);f.box('gloP' if NI and lit(.85) else 'gls0',u-.6,y-.2,1.25,u+.6,y+.18,2.1);f.box('wl0',u-.04,y,1.2,u+.04,y+.22,2.15)
    if D<150:
        for t in(math.pi*.02,math.pi*.98,math.pi*.80):         # 檐下码得齐齐的柴
            if not lit(.75):continue
            x,y_=rr(t,1.05);g=E['Fr'](*f(x,y_,0)[:2],f.a+t-math.pi/2,f(0,0,.1)[2]);L=R.uniform(1.6,3.2)
            if near:
                for j in range(int(L/.27)):
                    for k in range(5):g.cyl('lg_0' if (j+k)%3 else 'lg_1',(-L/2+j*.27,.0,.14+k*.25),(-L/2+j*.27,.62,.14+k*.25),.13,7)
            else:g.box('lg_1',-L/2,0,0,L/2,.6,1.3)
        if NI or lit(.5):u=1.6*R.choice([-1,1]);f.cyl('wl0',(u,hd+1.1,2.9),(u,hd+1.1,2.5),.015,4);f.cyl('gloP' if NI else 'paper',(u,hd+1.1,2.05),(u,hd+1.1,2.5),.17,10,.2);lam(E,f,(u,hd+1.7,1.9),55,near=120)
    if D<300:
        eyelid(E,f,P,math.pi/2,.30,1.9,.95,lit(.85),near);eyelid(E,f,P,math.pi/2+(.096 if sd%2 else -.096),.52,1.1,.75,lit(.6),near)
        if mid:eyelid(E,f,P,0,.33,1.4,.85,lit(.7));eyelid(E,f,P,math.pi,.33,1.4,.85,lit(.7));eyelid(E,f,P,-math.pi/2,.33,1.5,.85,lit(.6))
    if mid:bank(E,f,W,Dd,sd,near,.7,.62,.5)
    if lit(.5):p=P(0,1);smoke(E,f(p[0]*.2,p[1]*.2,p[2]+.4),sd,8 if D<260 else 6,1.0)
def fire(E,q):          # 守火屋：没有墙，一顶笠架在柱子上，火在中间，四面都看得到
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.02);D=E['dc'](q['x'],q['y']);NI=E['NIGHT'];w,d=q['w'],q['d'];near=D<70;P=hat(E,f,w+3,w+1.5,3.3,10.8,7,near,True,.15,.9,True)
    f.cyl('bal',(0,0,-1.5),(0,0,.35),w*.62,28,w*.60);f.cyl('sa1',(0,0,.35),(0,0,.5),w*.56,28)
    for i in range(9):t=math.tau*i/9;x,y=math.cos(t)*w*.47,math.sin(t)*w*.44;f.cyl('wl0',(x,y,.3),(x*.93,y*.93,4.6),.2,8,.16)
    f.cyl('bal',(0,0,.5),(0,0,1.15),1.55,18,1.7);f.cyl('dark',(0,0,1.1),(0,0,1.18),1.4,18);R=random.Random(3)
    for i in range(7):t=i*.9;f.cyl('lg_1',(math.cos(t)*1.1,math.sin(t)*1.1,1.15),(math.cos(t)*.15,math.sin(t)*.15,1.9),.12,6)
    for i in range(16):t=i*2.4;r=.75*(1-i/20);h=1.0+.9*R.random()*(1.4-r);f.cyl('gloF' if i%3 else 'gloG',(math.cos(t)*r,math.sin(t)*r,1.15),(math.cos(t)*r*.5,math.sin(t)*r*.5,1.5+h),.34*(1.1-r*.4),7,.02)
    for i in range(6):t=math.tau*(i+.5)/6+.3;g=E['Fr'](*f(math.cos(t)*3.4,math.sin(t)*3.3,0)[:2],f.a+t+math.pi/2,f(0,0,.5)[2]);g.box('wl1',-.95,-.2,.38,.95,.22,.47);[g.box('wl0',u-.05,-.16,0,u+.05,.18,.38) for u in(-.75,.75)]
    for i in range(9):t=math.tau*(i+.5)/9;x,y=math.cos(t)*w*.44,math.sin(t)*w*.41;f.cyl('wl0',(x,y,3.55),(x,y,3.2),.015,4);f.cyl('gloP' if NI else 'paper',(x,y,2.85),(x,y,3.2),.12,8,.14)       # 一排火种灯，谁家的火灭了就来提一盏
    if NI:E['lamp'](f(0,0,2.7),1500,'#ff9a4a',.6);[E['lamp'](f(math.cos(t)*4,math.sin(t)*4,2.6),500,'#ff9a4a',.4) for t in(0,1.57,3.14,4.71)]
    bank(E,f,w+3,w+2,9,near,1.6,.5,0);smoke(E,f(*(v*.2 if i<2 else v+.4 for i,v in enumerate(P(0,1)))),3,11,1.25)
def school(E,q):         # 分校：两顶笠靠在一起
    a=q['a'];w,d=q['w'],q['d'];L=max(w,d);u=(-math.sin(a),math.cos(a)) if d>w else (math.cos(a),math.sin(a))
    for i,e in enumerate((-1,1)):house(E,dict(q,x=q['x']+u[0]*L*.24*e,y=q['y']+u[1]*L*.24*e,x0=q['x']+e*3,w=min(w,d)*.92,d=L*.55,main=True))
def lean(E,q):          # 候车棚：一片压着雪的斜草顶
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']);w,d=q['w'],q['d'];hw,hd=w/2,d/2;c=q['kind']=='canopy';o=.6
    for u in np.linspace(-hw+.2,hw-.2,max(2,int(w/3.4)+1)):f.cyl('wl0',(u,hd-.15,-.5),(u,hd-.15,3.0),.12,6);f.cyl('wl0',(u,-hd+.15,-.5),(u,-hd+.15,4.0),.12,6)
    if not c:f.box('wl1',-hw,-hd,-.5,hw,hd-.6,3.2);f.box('gloP' if E['NIGHT'] else 'gls0',-hw*.8,hd-.6,1,hw*.8,hd-.5,2.2)
    z0,z1=(3.0,4.2) if c else (3.0,6.0);A=[(-hw-o,hd+o,z0),(hw+o,hd+o,z0),(hw+o,-hd-o,z1),(-hw-o,-hd-o,z1)];two(f,'th1',A);U=lambda k:[(x,y,z+k) for x,y,z in A]
    f.box('th1',-hw-o,hd+o-.1,z0-.3,hw+o,hd+o,z0);S=U(.4);two(f,'snw',S);[two(f,'snw',[A[i],A[(i+1)%4],S[(i+1)%4],S[i]]) for i in range(4)]
def pine(E,x,y,z,s,D):        # 压着雪的杉树
    R=random.Random(int(x*7+y*3));h=s*R.uniform(8,12.5);n=6 if D<120 else 4;N=9 if D<60 else 7;E['cyl']('wl0',(x,y,z-.3),(x,y,z+h*.3),.2*s,6)
    for i in range(n):
        t=i/n;a=z+h*(.14+.80*t);b=a+h*(.36-.14*t);r=h*.24*(1-t)**.85+.25;ph=R.uniform(0,6);T=[ph+math.tau*k/N for k in range(N+1)];g=lambda t_,rr,zz:(x+math.cos(t_)*rr,y+math.sin(t_)*rr,zz)
        for k in range(N):
            j=.82 if k%2 else 1.08;l=.82 if (k+1)%2 else 1.08;E['face']('pn%d'%(i%2),[g(T[k],r*j,a-.12*r*j),(x,y,b),(x,y,b),g(T[k+1],r*l,a-.12*r*l)][:2]+[g(T[k+1],r*l,a-.12*r*l)],None,True);E['face']('pnd',[g(T[k+1],r*l,a-.12*r*l),(x,y,a+.1*r),g(T[k],r*j,a-.12*r*j)],None,True)
            if R.random()<.72 or D>150:q=R.uniform(.62,.93);c=lambda t_,jj,o:(x+math.cos(t_)*r*jj*q,y+math.sin(t_)*r*jj*q,a-.12*r*jj+(b-a)*(1-q)*1.02+o);E['face']('snw',[c(T[k]+.08,j,.10),(x,y,b+.12),c(T[k+1]-.08,l,.10)],None,True)
def flakes(E,n=420,rmax=55,seed=3):         # 慢慢落的雪
    c=E['cam'];t=E['tgt'];a=math.atan2(t[1]-c[1],t[0]-c[0]);z=E['H'](c[0],c[1])+1.7 if c[2]<60 else c[2];R=random.Random(seed)
    for _ in range(n):d=6+rmax*R.random()**.8;b=a+R.uniform(-.62,.62);E['ball']('gloS',(c[0]+d*math.cos(b),c[1]+d*math.sin(b),z+R.uniform(-.25,.42)*d),.012+.0016*d*R.uniform(.6,1.4),1,6)

def old(E,q):          # 做木碗的人家：村里最老的一间，长屋脊，照同意过的样板
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.02);w,d=q['w'],q['d'];sw=d>w;M=(lambda u,v,z:(v,u,z)) if sw else (lambda u,v,z:(u,v,z));L,B_=(d/2,w/2) if sw else (w/2,d/2);NI=E['NIGHT'];h=3.0;o=.7;t=11.8;D=E['dc'](q['x'],q['y'])
    f.box('bal',-w/2-.1,-d/2-.1,-1.5,w/2+.1,d/2+.1,.3);f.box('wl3',-w/2,-d/2,.2,w/2,d/2,h+.2)
    for e in(-1,1):
        two(f,'wl1',[M(e*L,-B_,h),M(e*L,B_,h),M(e*L,0,t-.6)])
        for k,(z,ww) in enumerate(((3.6,1.5),(6.1,1.0),(8.5,.55))):
            two(f,'gloP' if NI else 'paper',[M(e*(L+.05),-ww,z),M(e*(L+.05),ww,z),M(e*(L+.05),ww,z+1.1),M(e*(L+.05),-ww,z+1.1)]);two(f,'wl0',[M(e*(L+.04),-ww*1.5-.6,z-.35),M(e*(L+.04),ww*1.5+.6,z-.35),M(e*(L+.04),ww*1.5+.6,z-.1),M(e*(L+.04),-ww*1.5-.6,z-.1)])
        for s in(1,):
            A=[M(-L-.8,e*(B_+o),h-.5),M(L+.8,e*(B_+o),h-.5),M(L+.8,0,t),M(-L-.8,0,t)];C_=[M(-L-.8,e*(B_+o+.5),h-.3),M(L+.8,e*(B_+o+.5),h-.3),M(L+.8,0,t+.7),M(-L-.8,0,t+.7)];two(f,'th1',A);two(f,'th1',C_);[two(f,'th0',[A[i],A[(i+1)%4],C_[(i+1)%4],C_[i]]) for i in range(4)]
            n=14;S=[]
            for i in range(n+1):
                u=-L-.6+(2*L+1.2)*i/n;k=.46+.07*math.sin(i*1.7+e)+.04*math.sin(i*3.1);P=lambda c,oo:M(u,e*((B_+o+.55)*(1-c)+oo*.8),h-.25+(t+.9-h)*c+oo*.5);S.append([P(.02,0),P(.04,.35),P(k*.5,.4),P(k-.04,.3),P(k,0)])
            for a,b in zip(S,S[1:]):
                for i in range(4):two(f,'snw',[a[i],b[i],b[i+1],a[i+1]])
    f.cyl('th2',M(-L-.8,0,t+.6),M(L+.8,0,t+.6),.4,8);P=face_(f,'f',w/2,d/2);B(f,P,'gloP' if NI else 'dark',-.7,0,.2,.7,.06,2.6)
    for e in(-1,1):B(f,P,'gloP' if NI else 'paper',e*w*.3-1.3,0,1.0,e*w*.3+1.3,.06,2.4);[B(f,P,'wl0',e*w*.3-1.3+i*.43-.03,.06,1,e*w*.3-1.3+i*.43+.03,.1,2.4) for i in range(7)]
    f.cyl('dr0',(1.7,d/2+1.1,.5),(1.7,d/2+1.1,.95),.18,12,.5)

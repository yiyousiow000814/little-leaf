# 鹿鸣原的房子：草从屋后一路长上屋顶，鹿照旧走它们的路；街这一边才看得到门窗
import math,random,numpy as np,anime
from fang import face_,B
from gx import two,lam
def deer(E,x,y,z,a,s=1,horn=True,graze=False,c='de0'):
    f=E['Fr'](x,y,a,z);k=s;f0=f;D=E['dc'](x,y);n=10 if D<60 else 6
    class S:
        cyl=staticmethod(lambda m,p,q,r,n_=n,r2=None:f0.cyl(m,[v*k for v in p],[v*k for v in q],r*k,n_,None if r2 is None else r2*k))
        ball=staticmethod(lambda m,p,r,sq=1:f0.ball(m,[v*k for v in p],r*k,sq,n))
    g=S;g.cyl(c,(-.5,0,1.0),(.05,0,.98),.235,n,.215);g.cyl(c,(.05,0,.98),(.5,0,1.03),.215,n,.25);g.ball(c,(-.5,0,1.0),.24);g.ball(c,(.5,0,1.03),.25);g.ball('de1',(-.72,0,1.06),.1);g.cyl('de1',(-.35,0,.9),(.35,0,.9),.17,n,.17)
    for u,e in((-.52,-.11),(-.48,.11),(.46,-.11),(.52,.11)):b=-.07 if u<0 else 0;g.cyl(c,(u,e,1.0),(u+b,e,.5),.1,6,.05);g.cyl(c,(u+b,e,.5),(u-.0,e,.04),.045,6,.04);g.cyl('ink',(u,e,.07),(u+.02,e,0),.05,6)
    h=(1.02,0,.22) if graze else (.86,0,1.68);b=(.62,0,1.1);g.cyl(c,b,h,.17,n,.1);w=(.24,0,-.12) if graze else (.34,0,-.1);g.ball(c,h,.125);g.cyl(c,h,tuple(p+q for p,q in zip(h,w)),.11,n,.06);g.ball('ink',tuple(p+q for p,q in zip(h,w)),.045)
    if D<60:
        R=random.Random(int(x*7));[g.ball('de1',(R.uniform(-.55,.4),e*.215,R.uniform(1.0,1.14)),.035) for e in(-1,1) for _ in range(6)];[g.ball('ink',(h[0]+.12,e*.1,h[2]+.02),.025) for e in(-1,1)]
    for e in(-1,1):
        g.cyl(c,(h[0]-.04,e*.08,h[2]+.07),(h[0]-.12,e*.27,h[2]+.15),.06,5,.01)
        if horn:
            P=[(h[0]-.03,e*.05,h[2]+.1),(h[0]-.2,e*.2,h[2]+.38),(h[0]-.14,e*.34,h[2]+.62),(h[0]+.05,e*.36,h[2]+.82)] if not graze else [(h[0],e*.05,h[2]+.1),(h[0]+.12,e*.2,h[2]+.36),(h[0]+.3,e*.32,h[2]+.5),(h[0]+.48,e*.32,h[2]+.52)]
            for p,q in zip(P,P[1:]):g.cyl('hor',p,q,.028,5,.02)
            for i,t in((1,(.2,.04,.2)),(2,(.18,.0,.16))):g.cyl('hor',P[i],(P[i][0]+t[0],P[i][1]+e*t[1],P[i][2]+t[2]),.022,4,.008)
def mound(E,f,w,d,H,zb,sd,over=.9,near=False,mid=True,seed=0,wall=True,flat=.0,back=.0):     # 一片会走上去的草屋顶：后面贴地，前面抬高，中间拱
    hw,hd=w/2,d/2;nu=max(4,int(w/1.1)) if mid else 4;nv=max(4,int(d/1.6)) if mid else 3;R=random.Random(seed);ph=R.uniform(-.25,.25)
    def Z(u,v):t=(v+hd)/(d);k=t**.85*(1-flat)+flat if t>0 else flat;s=(.70+.30*math.cos(math.pi*(u/w+ph*.25)));return zb+(H-zb)*min(1.04,k)*s+.10*math.sin(u*1.3+seed)*math.sin(v*.9)
    U=[-hw+w*i/nu for i in range(nu+1)];V=[-hd-back+(d+over+back)*i/nv for i in range(nv+1)]
    for a,b in zip(U,U[1:]):
        for c,e in zip(V,V[1:]):E['face']('grf',[f(a,e,Z(a,e)),f(a,c,Z(a,c)),f(b,c,Z(b,c)),f(b,e,Z(b,e))][::-1],None,True)
        v=V[-1];q0,q1=Z(a,v),Z(b,v);two(f,'grd',[(a,v,q0+.02),(b,v,q1+.02),(b,v+.02,q1-.2),(a,v+.02,q0-.2)]);two(f,'wl0',[(a,v-.02,q0-.2),(b,v-.02,q1-.2),(b,v-.02,q1-.46),(a,v-.02,q0-.46)]);two(f,'wl1',[(a,v-.02,q0-.3),(b,v-.02,q1-.3),(b,hd-.1,Z(b,hd)-.3),(a,hd-.1,Z(a,hd)-.3)])
    if wall:
        for e in(-1,1):
            for c,g in zip(V,V[1:]):two(f,'sa0',[(e*hw,c,-2.5),(e*hw,g if g<hd else hd,-2.5),(e*hw,g if g<hd else hd,Z(e*hw,min(g,hd))-.02),(e*hw,c,Z(e*hw,c)-.02)])
    if mid:
        q=np.random.RandomState(seed);dn=(26 if near else 5);m=int(w*(d+over)*dn);P=[];F=[]
        u=q.uniform(-hw,hw,m);v=q.uniform(-hd,hd+over-.03,m)
        P=[f(a,b,Z(a,b)-.03) for a,b in zip(u,v)];anime.blades('lga',P[::2],.34 if near else .42,.03 if near else .07,.4,seed);anime.blades('lgb',P[1::2],.30 if near else .4,.03 if near else .07,.4,seed+1)
        e=q.uniform(-hw,hw,int(w*(30 if near else 8)));anime.blades('lgb',[f(a,hd+over-q.uniform(0,.1),Z(a,hd+over)-.28) for a in e],.42,.035 if near else .07,.6,seed+2)      # 檐边垂下来的草
        for _ in range(int(w*d*(.35 if near else .12))):
            a,b=R.uniform(-hw,hw),R.uniform(-hd,hd+over-.2);p=f(a,b,Z(a,b)+.33);r=.055 if near else .1;E['ball'](R.choice(['fl_a','fl_a','fl_b','fl_c']),p,r,.7,6)
    return Z
def paper(f,P,t0,t1,z0,zt,NI,on,near,bars=.36):         # 糊纸的木格，顶边跟着屋顶弯
    n=max(2,int(round((t1-t0)/bars)));g='gloP' if NI and on else 'pap'
    for i in range(n):
        a=t0+(t1-t0)*i/n;b=t0+(t1-t0)*(i+1)/n;p=[P(a,.04),P(b,.04)];two(f,g,[(*p[0],z0),(*p[1],z0),(*p[1],zt(b)),(*p[0],zt(a))])
        if near or i%2==0:c,e=P(a-.022,.03),P(a+.022,.09);f.box('wl2',min(c[0],e[0]),min(c[1],e[1]),z0,max(c[0],e[0]),max(c[1],e[1]),zt(a))
    for z in((.33,.66) if near else (.5,)):
        for i in range(n):a=t0+(t1-t0)*i/n;b=t0+(t1-t0)*(i+1)/n;p,q=P(a,.07),P(b,.07);f.cyl('wl2',(*p,z0+(zt(a)-z0)*z),(*q,z0+(zt(b)-z0)*z),.02,4)
def low(E,f,u,v,near):          # 朝下照的矮灯，照得到路和蹄子，照不到鹿的眼睛
    f.cyl('wl2',(u,v,0),(u,v,.78),.05,6);f.cyl('wl2',(u,v,.98),(u,v,.74),.02,10,.26);N=E['NIGHT'];f.cyl('gloP' if N else 'pap',(u,v,.74),(u,v,.68),.2,10,.17);lam(E,f,(u,v+.12,.55),26,near=80)
def house(E,q,st):
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.02);w,d=q['w'],q['d'];hw,hd=w/2,d/2;sd=int(q['x0']*31+q['y0']*17)%99991;R=random.Random(sd);NI=E['NIGHT'];D=E['dc'](q['x'],q['y']);near=D<42;mid=D<170
    if not q['main']:mound(E,f,w,d,2.5,1.5,sd,.35,near,mid and D<90,sd,True,.8);return
    k=R.random();H=4.0+k*1.5+(R.random()<.2)*.9;H=min(H,.62*d);Z=mound(E,f,w,d,H,.35,sd,1.15,near,mid,sd,True,0,1.0)
    if D>420:return
    P=face_(f,'f',hw,hd);lit=lambda p:R.random()<p;y=.0;zt=lambda t:Z(t,hd)-.52
    for a,b in[(-hw+i*w/6,-hw+(i+1)*w/6) for i in range(6)]:two(f,'sa1',[(a,hd-.12,0),(b,hd-.12,0),(b,hd-.12,Z(b,hd)-.2),(a,hd-.12,Z(a,hd)-.2)])
    for e in(-1,1):B(f,P,'sa0',e*hw,-.3,0,e*(hw-.55),.12,Z(e*hw,hd)-.35)
    m=max(2,round((w-1.1)/2.7));T=[-hw+.55+(w-1.1)*i/m for i in range(m+1)];dr=R.randrange(m);shop=q['role']=='shop' or lit(st.get('shop',.3))
    for i,(a,b) in enumerate(zip(T,T[1:])):
        c=(a+b)/2;p=P(b,.05)
        if 0<i+1<m:f.cyl('wl0',(*p,0),(*p,zt(b)+.3),.13,8)
        if i==dr:       # 宽而矮的门，没有门槛
            B(f,P,'glsN' if NI else 'dark',a+.12,.0,.02,b-.12,.03,2.15);B(f,P,'wl0',a+.05,.03,2.12,b-.05,.12,2.3);paper(f,P,a+.12,b-.12,2.3,zt,NI,True,near)
            if shop:
                for j in range(3):x=a+.16+(b-a-.32)*j/3;B(f,P,'nb%d'%(sd%3),x+.02,.13,1.45,x+(b-a-.32)/3-.02,.16,2.14)
            else:B(f,P,'wl1',a+.12,.05,.02,c+.05,.1,2.12);[B(f,P,'wl2',a+.12+j*.24,.1,.02,a+.15+j*.24,.13,2.12) for j in range(int((c-a)/.24))]
        elif shop and i!=dr:
            B(f,P,'wl1',a+.1,.0,0,b-.1,.55,.62);B(f,P,'wl0',a+.05,.0,.62,b-.05,.62,.7);B(f,P,'glsN' if NI else 'dark',a+.12,.0,.7,b-.12,.03,1.95);B(f,P,'wl0',a+.05,.03,1.93,b-.05,.12,2.08);paper(f,P,a+.12,b-.12,2.08,zt,NI,True,near)
            if near:
                for j in range(int((b-a-.4)/.4)):x=a+.35+j*.4;f.cyl(R.choice(['bk0','bk1']),(x,hd+.32,.7),(x,hd+.32,.84),.15,9,.18);[f.ball(R.choice(['fl_b','bun','bun','fl_c']),(x+u,hd+.32+v,.9),.075,.8,7) for u,v in((-.07,0),(.07,.03),(0,-.07))]
        else:B(f,P,'sa0',a+.1,.0,0,b-.1,.1,.55);paper(f,P,a+.12,b-.12,.55,zt,NI,lit(.75),near)
    if D<120:
        u=T[dr]-.1 if dr else T[dr+1]+.1;low(E,f,u,hd+1.0,near)
        if lit(.45):a=R.choice([-1,1])*hw*.6;f.box('sa0',a-.55,hd+.5,0,a+.55,hd+.95,.4);f.box('wl0',a-.65,hd+.45,.4,a+.65,hd+1.0,.48)
        if lit(.35):a=R.uniform(-.8,.8)*hw;f.cyl('sa0',(a,hd+1.0,0),(a,hd+1.0,.42),.3,10,.36);f.cyl('wtr' if near else 'gls0',(a,hd+1.0,.38),(a,hd+1.0,.40),.29,10)
    if near and lit(.35):a=R.uniform(-.5,.5)*hw;b=hd*R.uniform(-.2,.7);deer(E,*f(a,b,Z(a,b)-.03),f.a+R.uniform(0,6),1,lit(.6),lit(.5))
    elif D<330 and lit(st.get('deer',.16)):a=R.uniform(-.5,.5)*hw;b=hd*R.uniform(-.1,.85);deer(E,*f(a,b,Z(a,b)-.03),f.a+R.uniform(0,6),1.0,lit(.6),lit(.4))
def shed(E,q):f=E['Fr'](q['x'],q['y'],q['a'],q['z']);sd=q['id'];D=E['dc'](q['x'],q['y']);mound(E,f,q['w'],q['d'],2.6,1.7,sd,.3,D<40,D<110,sd,True,.75);f.box('wl1',-q['w']*.3,q['d']/2-.1,0,q['w']*.3,q['d']/2+.04,1.75)
def wide(E,q,H=5.2):f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.02);house(E,dict(q,role='shop',main=True),dict(shop=1))
def ring(r,n=40,a0=0,a1=math.tau):return [(r*math.cos(a0+(a1-a0)*i/n),r*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
def hall(E,q):         # 鹿鸣大殿：三层草屋顶围成一圈，中间没有屋顶，站着一棵老树
    f=E['Fr'](q['x'],q['y'],0,q['z']);NI=E['NIGHT'];hw,hd=29,24;D=E['dc'](q['x'],q['y']);near=D<110
    f.box('sa0',-hw-2.5,-hd-2.5,-2,hw+2.5,hd+2.5,.5);f.box('sa1',-hw-1.4,-hd-1.4,.5,hw+1.4,hd+1.4,.9)
    for i in range(5):f.box('sa0',-10,hd+2.5+i*0,0,10,hd+2.5+(5-i)*.9,.09+i*.1)       # 很缓的坡，不做高台阶
    SE=lambda r,t:(lambda c,s:(abs(c)**.62*math.copysign(1,c)*hw*r,abs(s)**.62*math.copysign(1,s)*hd*r))(math.cos(t),math.sin(t))      # 圆角的方
    N=72;TT=[math.tau*i/N for i in range(N+1)]
    def tier(r0,z0,r1,z1,sag,seed):
        K=6;pr=[(r0+(r1-r0)*k/K,z0+(z1-z0)*(k/K)**1.35) for k in range(K+1)];wv=lambda t,k:.55*math.sin(3*t+seed)*(1-k/K)
        for k,((ra,za),(rb,zb)) in enumerate(zip(pr,pr[1:])):
            for a,b in zip(TT,TT[1:]):A0,A1,B0,B1=SE(ra,a),SE(ra,b),SE(rb,a),SE(rb,b);E['face']('grf',[f(*A0,za+wv(a,k)),f(*A1,za+wv(b,k)),f(*B1,zb+wv(b,k+1)),f(*B0,zb+wv(a,k+1))],None,True)
        for a,b in zip(TT,TT[1:]):p,s=SE(r0,a),SE(r0,b);y,z=z0+wv(a,0),z0+wv(b,0);two(f,'grd',[(*p,y),(*s,z),(*s,z-.35),(*p,y-.35)]);two(f,'wl0',[(*p,y-.35),(*s,z-.35),(*s,z-.95),(*p,y-.95)]);c,e=SE(r0-.16,a),SE(r0-.16,b);two(f,'wl1',[(*p,y-.7),(*s,z-.7),(*e,z0-.2),(*c,z0-.2)])
        q_=np.random.RandomState(seed);m=int(5200*r0 if near else 1500);t=q_.uniform(0,math.tau,m);k=q_.uniform(0,1,m)**.8;P=[]
        for a,b in zip(t,k):x,y=SE(r0+(r1-r0)*b,a);P.append(f(x,y,z0+(z1-z0)*b**1.35+wv(a,b*K)-.05))
        anime.blades('lga',P[::2],.7,.09,.4,seed);anime.blades('lgb',P[1::2],.65,.09,.4,seed+1)
        for p in P[::60]:E['ball'](random.choice(['fl_a','fl_b','fl_c']),(p[0],p[1],p[2]+.5),.16,.7,6)
    tier(1.10,8.4,.80,12.6,0,1);tier(.86,15.6,.60,19.6,0,2);tier(.66,22.4,.40,26.2,0,3)
    # 没有砍方的树干当柱子，上头分杈托着屋檐
    for r,z0,z1,n in((.98,.9,7.6,28),(.76,11.6,14.8,20),(.57,18.8,21.6,16)):
        for i in range(n):
            t=math.tau*(i+.5)/n;x,y=SE(r,t);u,v=math.cos(t),math.sin(t);h=z1-z0;f.cyl('wl0',(x,y,z0),(x,y,z0+h*.55),.42 if h>5 else .26,8,.32 if h>5 else .2)
            for da in(-.9,-.3,.3,.9):a=t+da;f.cyl('wl0',(x,y,z0+h*.5),(x+math.cos(a+1.57*(da/1.2))*h*.28*1.0+u*.6,y+math.sin(a+1.57*(da/1.2))*h*.28+v*.6,z1+.25),.18 if h>5 else .11,6,.08)
        g='gloP' if NI else 'pap'
        for i in range(48):
            a,b=math.tau*i/48,math.tau*(i+1)/48;mm=(a+b)/2;p,s=SE(r-.10,a),SE(r-.10,b)
            if z0<2 and (abs(math.cos(mm))<.24 or abs(math.sin(mm))<.2):continue        # 四面都开着，鹿走得过去
            two(f,g,[(*p,z0+(.9 if z0<2 else 0)),(*s,z0+(.9 if z0<2 else 0)),(*s,z1+.6),(*p,z1+.6)]);z0<2 and two(f,'sa0',[(*p,z0),(*s,z0),(*s,z0+.9),(*p,z0+.9)])
            for t in(0,.25,.5,.75):x,y=p[0]+(s[0]-p[0])*t,p[1]+(s[1]-p[1])*t;f.cyl('wl2',(x*1.004,y*1.004,z0),(x*1.004,y*1.004,z1+.6),.07 if t else .13,4)
            for z in(.35,.7):f.cyl('wl2',(p[0]*1.004,p[1]*1.004,z0+(z1-z0)*z),(s[0]*1.004,s[1]*1.004,z0+(z1-z0)*z),.06,4)
    # 老树
    C=[(0,0,-1),(.4,-.3,9),(-.3,.3,18),(.2,0,27)]
    for a,b,r in zip(C,C[1:],(1.7,1.3,1.0)):f.cyl('tkb',a,b,r,12,r*.77)
    x,y,z=f(0,0,0)
    for i in range(7):a=i*.9;anime.leaftree(x+math.cos(a)*(5.2 if i else 0),y+math.sin(a)*(5.2 if i else 0),z+25+(5 if i==0 else math.sin(i*2.1)*1.3),2.1,2.0,3.4,'lfg' if i%3 else 'lfh',i,'tkb',7,min(D,100))
    if NI:lam(E,f,(0,20,3),900,near=300);lam(E,f,(0,hd+3,4),500,near=300)
def cloister(E,q):       # 四边的长廊：草屋顶，木柱，不设门槛
    f=E['Fr'](q['x'],q['y'],0,q['z']);w,d=q['w'],q['d'];al=w>=d;L=max(w,d);W=min(w,d);F=lambda l,s,z:(l,s,z) if al else (s,l,z);n=int(L/6);D=E['dc'](q['x'],q['y'])
    f.box('sa0',-w/2-.2,-d/2-.2,-1.5,w/2+.2,d/2+.2,.18);wv=lambda l:4.5+.35*math.sin(l*.13+q['id'])
    for i in range(n):
        a,b=-L/2+L*i/n,-L/2+L*(i+1)/n;pr=[(-W/2-.8,0),(-W*.25,1.35),(0,1.7),(W*.25,1.35),(W/2+.8,0)]
        for (s,z),(t,y) in zip(pr,pr[1:]):Q=[f(*F(a,s,wv(a)+z)),f(*F(b,s,wv(b)+z)),f(*F(b,t,wv(b)+y)),f(*F(a,t,wv(a)+y))];E['face']('grf',Q if al else Q[::-1],None,True)
        for s in(-1,1):
            two(f,'grd',[F(a,s*(W/2+.8),wv(a)),F(b,s*(W/2+.8),wv(b)),F(b,s*(W/2+.8),wv(b)-.25),F(a,s*(W/2+.8),wv(a)-.25)]);two(f,'wl0',[F(a,s*(W/2+.75),wv(a)-.25),F(b,s*(W/2+.75),wv(b)-.25),F(b,s*(W/2+.75),wv(b)-.55),F(a,s*(W/2+.75),wv(a)-.55)]);p=F(a,s*(W/2-.3),0);f.cyl('wl0',(p[0],p[1],0),(p[0],p[1],wv(a)),.19,7)
        if E['ok'](*f(*F((a+b)/2,0,0))[:2],130):
            q_=np.random.RandomState(i+q['id']);l=q_.uniform(a,b,160);s=q_.uniform(-W/2-.8,W/2+.8,160);anime.blades('lga' if i%2 else 'lgb',[f(*F(u,v,wv(u)+1.7*(1-min(1,abs(v)/(W/2+.8))**1.5)-.05)) for u,v in zip(l,s)],.45,.07,.4,i)
def gate(E,q):          # 南门：两片草坡让开一条路
    f=E['Fr'](q['x'],q['y'],0,q['z']);f.box('sa0',-12,-6,-1.5,12,6,.18)
    for e in(-1,1):
        g=E['Fr'](q['x']+e*8.4,q['y'],0,q['z']);mound(E,g,7.2,12,7.4,6.2,5+e,.6,E['dc'](q['x'],q['y'])<60,True,9+e,True,.75)
    for x in(-4.6,4.6):
        for y in(-4.5,0,4.5):f.cyl('wl0',(x,y,0),(x,y,8.6),.42,9,.34)
    Z=lambda u:8.6+1.5*math.cos(u/6.2*1.35)
    for i in range(12):
        a,b=-6.2+i*12.4/12,-6.2+(i+1)*12.4/12;E['face']('grf',[f(a,-7,Z(a)),f(b,-7,Z(b)),f(b,7,Z(b)),f(a,7,Z(a))],None,True)
        for y in(-7,7):two(f,'grd',[(a,y,Z(a)),(b,y,Z(b)),(b,y,Z(b)-.3),(a,y,Z(a)-.3)]);two(f,'wl0',[(a,y*.99,Z(a)-.3),(b,y*.99,Z(b)-.3),(b,y*.99,Z(b)-.9),(a,y*.99,Z(a)-.9)])
    q_=np.random.RandomState(4);u,v=q_.uniform(-6.2,6.2,2600),q_.uniform(-7,7,2600);anime.blades('lga',[f(a,b,Z(a)-.05) for a,b in zip(u,v)],.5,.06,.4,8);E['NIGHT'] and lam(E,f,(0,8,3),300,near=200)
def tower(E,q,H=40):          # 鹿影塔：一条很缓的木坡绕着往上，人和鹿都走得上去；没有墙，太阳低的时候影子整片落在草地上
    f=E['Fr'](q['x'],q['y'],0,q['z']);T=6.0;n=24;Rr=lambda t:6.0-3.1*t;f.cyl('sa0',(0,0,-1),(0,0,.5),7.4,28);f.cyl('wl0',(0,0,0),(0,0,H+3),.75,12,.3)
    for k in range(8):
        a=math.tau*k/8;P=[(Rr(t/12)*math.cos(a),Rr(t/12)*math.sin(a),H*t/12) for t in range(13)];[f.cyl('wl0',p,s,.26*(1-i/22),7,.26*(1-(i+1)/22)) for i,(p,s) in enumerate(zip(P,P[1:]))]
    N=int(T*n);A=lambda i:(i/N,math.tau*i/n)
    for i in range(N):
        (t,a),(u,b)=A(i),A(i+1);r0,r1=Rr(t)-.15,Rr(u)-.15;w=max(1.5,2.6-1.0*t);z,y=.5+(H-.5)*t,.5+(H-.5)*u;c=lambda r,a,z:(r*math.cos(a),r*math.sin(a),z);Q=[c(r0,a,z),c(r1,b,y),c(r1-w,b,y),c(r0-w,a,z)];two(f,'wl1',Q);two(f,'wl0',[c(r0,a,z-.35),c(r1,b,y-.35),c(r1,b,y+.05),c(r0,a,z+.05)])
        for h in(.55,1.05):f.cyl('wl2',c(r0,a,z+h),c(r1,b,y+h),.05,4)
        i%2==0 and f.cyl('wl2',c(r0,a,z),c(r0,a,z+1.05),.05,4);i%6==0 and f.cyl('wl0',c(.6,a,z-.9),c(r0,a,z-.1),.1,5)
        if i>=n*0:       # 坡道上面的草檐，跟着绕
            h=4.0-1.0*t;o=1.1;zz,yy=z+h,y+h;Q=[f(*c(r0+o,a,zz-.35)),f(*c(r1+o,b,yy-.35)),f(*c(r1-w,b,yy+.55)),f(*c(r0-w,a,zz+.55))];E['face']('grf',Q,None,True);two(f,'grd',[c(r0+o,a,zz-.35),c(r1+o,b,yy-.35),c(r1+o,b,yy-.6),c(r0+o,a,zz-.6)]);two(f,'wl0',[c(r0+o-.02,a,zz-.6),c(r1+o-.02,b,yy-.6),c(r1+o-.02,b,yy-.8),c(r0+o-.02,a,zz-.8)]);two(f,'wl1',[c(r0+o-.05,a,zz-.75),c(r1+o-.05,b,yy-.75),c(r1-w,b,yy+.3),c(r0-w,a,zz+.3)])
            q_=np.random.RandomState(i);g=q_.uniform(0,1,(34,2));anime.blades('lga' if i%2 else 'lgb',[f(*c(r0+o-(w+o)*s,a+(b-a)*v,zz+(yy-zz)*v-.38+.9*s)) for v,s in g],.42,.06,.5,i)
            if i%4==2:f.cyl('wl2',c(r0+o-.2,a,zz-.8),c(r0+o-.2,a,zz-1.15),.015,3);f.cyl('brs',c(r0+o-.2,a,zz-1.4),c(r0+o-.2,a,zz-1.12),.14,8,.06)
    f.cyl('wl0',(0,0,H+2.4),(0,0,H+2.9),3.2,16,2.9)
    for k in range(16):
        a,b=math.tau*k/16,math.tau*(k+1)/16
        for r0,z0,r1,z1 in((3.7,H+3.0,2.2,H+4.3),(2.2,H+4.3,.3,H+5.0)):E['face']('grf',[f(r0*math.cos(a),r0*math.sin(a),z0),f(r0*math.cos(b),r0*math.sin(b),z0),f(r1*math.cos(b),r1*math.sin(b),z1),f(r1*math.cos(a),r1*math.sin(a),z1)],None,True)
    q_=np.random.RandomState(77);r=3.5*q_.uniform(0,1,900)**.5;a=q_.uniform(0,6.28,900);anime.blades('lga',[f(x*math.cos(t),x*math.sin(t),H+5-.62*x**1.05) for x,t in zip(r,a)],.55,.06,.5,3)
    f.ball('gloP' if E['NIGHT'] else 'pap',(0,0,H+1.0),.55,1.2,10)
def tower2(E,q):          # 鹿影塔第二版，数字全部从 ying.py 来
    import ying as Y
    f=E['Fr'](Y.CX-E['OX'],Y.CY-E['OY'],0,Y.Z0);NI=E['NIGHT'];D=E['dc'](Y.CX-E['OX'],Y.CY-E['OY']);near=D<60;w=Y.W/2;pt=Y.pt;n=48 if near else 36;N=Y.TURN*n;T=[math.tau*i/n for i in range(N+1)];R=random.Random(5)
    seg=lambda m,p,s,r,k=7,r2=None:f.cyl(m,p,s,r,k,r2)
    for k in range(Y.NT):          # 十二根没有砍方的树干，到顶上才分杈
        az,P=Y.trunk(k);C=[]
        for a,b in zip(P,P[1:]):
            for j in range(4):C.append(tuple(u+(v-u)*j/4 for u,v in zip(a,b)))
        C.append(P[-1]);[seg('wl0',a,b,Y.rad(a[2]),10,Y.rad(b[2])) for a,b in zip(C,C[1:])];seg('sa0',(P[0][0],P[0][1],-.6),(P[0][0],P[0][1],.22),.62,12,.5)
        f.ball('wl0',P[-1],.185,1,8)
        for Q in Y.prongs(k):
            C=[tuple((1-v)**2*a+2*v*(1-v)*b+v*v*c for a,b,c in zip(*Q)) for v in(0,.25,.5,.75,1)];[seg('wl0',a,b,.155-.025*i,8,.13-.025*i) for i,(a,b) in enumerate(zip(C,C[1:]))]
    for i,(t,u) in enumerate(zip(T,T[1:])):
        z0=zr=Y.zr(t);Q=[pt(t,w,0),pt(u,w,0),pt(u,-w,0),pt(t,-w,0)]
        h=Y.BOARD/2
        for a_,b_ in((w,h),(-h,-w)):two(f,'grf',[pt(t,a_,.03),pt(u,a_,.03),pt(u,b_,.03),pt(t,b_,.03)])
        for j in range(3 if near else 1):          # 中间一块一块的横板，两边是草
            k=3 if near else 1;a,b=t+(u-t)*(j+.04)/k,t+(u-t)*(j+.96)/k;two(f,'wl%d'%(1 if (i*3+j)%5 else 2),[pt(a,h,.05),pt(b,h,.05),pt(b,-h,.05),pt(a,-h,.05)])
        q_=np.random.RandomState(i);m=70 if near else 40;v=q_.uniform(0,1,m);s_=q_.uniform(0,.62,m)**1.0;e=np.where(q_.uniform(0,1,m)<.62,1,-1);anime.blades('lga' if i%2 else 'lgb',[f(*pt(t+(u-t)*a,(w+.06-b)*c_,.0)) for a,b,c_ in zip(v,s_,e)],.36,.03 if near else .07,.6,i)
        z_=q_.uniform(0,1,26);anime.blades('lga' if i%3 else 'lgb',[f(*pt(t+(u-t)*a,w+.05,-.22-.1*(k%3))) for k,a in enumerate(z_)],.36,.03 if near else .08,.5,i+500)
        two(f,'wl2',[(x,y,z-Y.DECK) for x,y,z in Q])
        for o in(w,-w):two(f,'wl0',[pt(t,o,-Y.DECK-Y.BEAM),pt(u,o,-Y.DECK-Y.BEAM),pt(u,o,.08),pt(t,o,.08)])
        if Y.zr(t)<.75:[two(f,'sa0',[pt(t,o,-Y.zr(t)-.5),pt(u,o,-Y.zr(t)-.5),pt(u,o,-.05),pt(t,o,-.05)]) for o in(w-.05,-w+.05)]
        gate_=i>=N-3
        for o in(w,-w):          # 栏杆：四道横木，鹿角穿不过去
            if o<0 and gate_:continue
            for h,r in((.22,.03),(.5,.03),(.8,.03),(1.12,.05)):seg('wl2',pt(t,o,h),pt(u,o,h),r,5)
            if i%2==0:seg('wl0',pt(t,o,-.2),pt(t,o,1.12),.05,6)
        if i%(n//12)==0:          # 托坡的横木和斜撑，从树干伸出来，草檐的细柱
            a=t+math.tau/24;seg('wl0',pt(a,-w-.42,-Y.DECK-.16),pt(a,w+.1,-Y.DECK-.16),.11,7);zz=Y.zr(a)
            if zz>1.8:seg('wl0',pt(a,-w-.42,-1.25),pt(a,-w+.45,-Y.DECK-.22),.085,7)
        if i%(n//6)==n//12:p=pt(t,-w,.42);seg('gloP' if NI else 'pap',p,(p[0],p[1],p[2]+.12),.09,8);seg('wl2',(p[0],p[1],p[2]+.12),(p[0],p[1],p[2]+.2),.15,8,.03);NI and lam(E,f,(p[0],p[1],p[2]-.1),10,near=120)
    e_=T[-1];[seg('wl2',pt(e_,-w,h),pt(e_,w,h),r,5) for h,r in((.22,.03),(.5,.03),(.8,.03),(1.12,.05))]          # 坡走到头，横着拦住
    z=Y.TOP;m=36;c=lambda r,a,h:(r*math.cos(a),r*math.sin(a),h);AA=[math.tau*i/m for i in range(m+1)]
    for i,(a,b) in enumerate(zip(AA,AA[1:])):          # 台面，中间留一个圆洞，看得到底下的草
        two(f,'wl%d'%(1+(i%4==0)),[c(Y.PLR+.2,a,z),c(Y.PLR+.2,b,z),c(Y.HOLE,b,z),c(Y.HOLE,a,z)]);two(f,'wl2',[c(Y.PLR+.2,a,z-.3),c(Y.PLR+.2,b,z-.3),c(Y.HOLE,b,z-.3),c(Y.HOLE,a,z-.3)]);[two(f,'wl0',[c(r,a,z-.35),c(r,b,z-.35),c(r,b,z+.05),c(r,a,z+.05)]) for r in(Y.PLR+.2,Y.HOLE)]
        for r in(Y.HOLE,Y.PLR+.05):
            d=(a+math.tau/m/2-Y.TH0+math.pi)%math.tau-math.pi
            if r>3 and abs(d+.12)<.24:continue          # 坡从这里进来
            for h in(.22,.5,.8,1.12):seg('wl2',c(r,a,z+h),c(r,b,z+h),.05 if h>1 else .03,5)
            i%3==0 and seg('wl0',c(r,a,z),c(r,a,z+1.12),.05,6)
        rr=[Y.CAPR*v for v in(0,.2,.4,.6,.75,.88,.96,1)];U=lambda r,a,h=0:c(r,a,Y.capz(r,a)+h)          # 草伞
        for r,s in zip(rr,rr[1:]):E['face']('grf',[f(*U(s,a,.24)),f(*U(s,b,.24)),f(*U(r,b,.24)),f(*U(r,a,.24))],None,True);two(f,'wl1',[U(s,a),U(s,b),U(r,b),U(r,a)])
        two(f,'grd',[U(Y.CAPR,a,.24),U(Y.CAPR,b,.24),U(Y.CAPR,b,.08),U(Y.CAPR,a,.08)]);two(f,'wl0',[U(Y.CAPR,a,.08),U(Y.CAPR,b,.08),U(Y.CAPR,b,-.12),U(Y.CAPR,a,-.12)])
        q_=np.random.RandomState(i+50);v=q_.uniform(a,b,190);s=Y.CAPR*q_.uniform(0,1,190)**.5;anime.blades('lga' if i%2 else 'lgb',[f(*U(r,t,.18)) for r,t in zip(s,v)],.45,.04 if near else .08,.5,i+70);anime.blades('lgb',[f(*U(Y.CAPR,t,.0)) for t in q_.uniform(a,b,22)],.42,.035 if near else .07,.7,i+170)
        i%3==0 and [seg('wl2',U(r,a,-.05),U(s,a,-.05),.06,6) for r,s in zip(rr[1:],rr[2:])]
        if i%2==0:E['ball'](R.choice(['fl_a','fl_b','fl_c']),f(*U(Y.CAPR*R.random()**.5,a,.6)),.1,.7,6)
    for a0,a1 in((-2.7,-1.2),(-.6,.6)):          # 两张弯弯的长凳，背着圆洞往外看
        for i in range(8):a,b=a0+(a1-a0)*i/8,a0+(a1-a0)*(i+1)/8;two(f,'wl1',[c(2.35,a,z+.44),c(2.35,b,z+.44),c(1.9,b,z+.44),c(1.9,a,z+.44)]);[two(f,'wl0',[c(r,a,z+.34),c(r,b,z+.34),c(r,b,z+.44),c(r,a,z+.44)]) for r in(1.9,2.35)];i%3==0 and seg('wl0',c(2.12,a,z),c(2.12,a,z+.36),.09,7)
    p=c(3.4,2.75,z);seg('sa0',p,(p[0],p[1],z+.42),.42,14,.5);seg('wtr' if near else 'gls0',(p[0],p[1],z+.34),(p[0],p[1],z+.36),.4,14)
    seg('wl2',(0,0,z+6.6),(0,0,z+3.0),.02,4);f.ball('gloP' if NI else 'pap',(0,0,z+2.75),.3,1.15,14)
    NI and lam(E,f,(0,0,z+2.3),60,near=200)
    q_=np.random.RandomState(9);r=7.6*q_.uniform(0,1,5200 if near else 1600)**.5;a=q_.uniform(0,math.tau,len(r));anime.blades('lga',[f(*c(x,t,-.05)) for x,t in zip(r,a)],.3,.03 if near else .06,.5,4)          # 塔底中间是草地
    for i,(a,b) in enumerate(zip(AA,AA[1:])):E['face']('grf',[f(*c(7.7,a,.03)),f(*c(7.7,b,.03)),f(0,0,.05)],None,True)
    for x,y,a,g in((-2.5,1.5,.6,1),(1.8,-2.6,2.8,0)):deer(E,*f(x,y,.03),a,1,False,bool(g))
    for t,o,g,h in((.9,.3,0,1),(2.7,-.4,1,0),(8.1,.35,0,1),(9.0,-.3,0,0),(14.4,.5,0,1),(15.35,-.45,0,0),(21.0,.2,0,1),(33.2,.3,0,1)):x,y,z_=pt(t,o,.02);deer(E,*f(x,y,z_),Y.TH0+t+math.pi/2,1,bool(h),bool(g))
    for t,o,co in((1.7,.1,'paper'),(11.5,.3,'th3'),(14.85,.1,'nor3'),(26.6,.2,'nor3')):x,y,z_=pt(t,o,.02);X=f(x,y,z_);E['person'](*X,Y.TH0+t+math.pi/2,co,ear=2 if co=='th3' else 0,skin='sk1')

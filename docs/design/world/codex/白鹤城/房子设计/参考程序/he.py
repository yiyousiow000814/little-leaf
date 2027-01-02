# 白鹤城的房子：长翅膀的人从天上回家，门开在山墙高处
import math,random,anime
from fang import face_,B,box as bx
from feng import slat,ridge
def prof(t,k=1.7):return t**k*.72+t*.28          # 檐口平、越往上越陡
def gable(E,f,wm,m,w,d,z,front,rise,eave=.75,rake=.25,n=6,line=True,detail=True):      # 弯的两坡屋顶。front: 山墙朝街
    A,L=(w/2,d/2) if front else (d/2,w/2);M=(lambda s,l,h:(s,l,h)) if front else (lambda s,l,h:(l,s,h));o=eave;T=[i/n for i in range(n+1)];zz=lambda t:z-.25+(rise+.25)*prof(t);sx=lambda t:(A+o)*(1-t)
    S=[-1,-.55,0,.55,1] if n>=6 else [-1,1];lf=lambda v,t:(.09*min(9,2*L) if n>=6 else 0)*abs(v)**2.2*(.35+.65*t);X=lambda v:v*(L+rake);pt=lambda e,t,v,k=0:M(e*sx(t),X(v),zz(t)+lf(v,t)+k)
    for e in(-1,1):
        for v0,v1 in zip(S,S[1:]):
            for a,b in zip(T,T[1:]):f.quad(m,[pt(e,a,v0,.2),pt(e,a,v1,.2),pt(e,b,v1,.2),pt(e,b,v0,.2)]);f.quad('ink',[pt(e,a,v0,.04),pt(e,a,v1,.04),pt(e,b,v1,.04),pt(e,b,v0,.04)])
            f.quad('ink',[pt(e,0,v0),pt(e,0,v1),pt(e,0,v1,.24),pt(e,0,v0,.24)])
        for s in(-1,1):          # 山墙边一道白线
            P=[pt(e,t,s) for t in T]
            for p,q in zip(P,P[1:]):two(f,'crW',[(p[0],p[1],p[2]-.12),(q[0],q[1],q[2]-.12),(q[0],q[1],q[2]+.3),(p[0],p[1],p[2]+.3)])
    for s in(-1,1):              # 山墙，顺着弯
        for i in range(n):
            a,b=T[i],T[i+1];xa,xb=min(A,sx(a)),min(A,sx(b))
            if xa<=0:continue
            la,lb=lf(1,a)*.8,lf(1,b)*.8;f.quad(wm,[M(-xa,s*L,max(z-.3,zz(a)+la-.02) if i else z-.3),M(xa,s*L,max(z-.3,zz(a)+la-.02) if i else z-.3),M(xb,s*L,zz(b)+.1+lb),M(-xb,s*L,zz(b)+.1+lb)])
    if line:
        for v0,v1 in zip(S,S[1:]):a,b=pt(0,1,v0,.28),pt(0,1,v1,.28);f.cyl('ink',a,b,.17,6)
    return z+rise+.3
def lampbox(E,f,u,v,z,NI,near):
    f.box('gloW' if NI else 'paper',u-.15,v-.15,z,u+.15,v+.15,z+.42);f.box('ink',u-.18,v-.18,z+.42,u+.18,v+.18,z+.47);f.box('ink',u-.18,v-.18,z-.04,u+.18,v+.18,z)
    if NI and near:E['lamp'](f(u,v+.4,z+.1),48,'#ffd49a',.3)
def house(E,q,st):
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.05);w,d=q['w'],q['d'];hw,hd=w/2,d/2;R=random.Random(int(q['x0']*31+q['y0']*17));NI=E['NIGHT'];D=E['dc'](q['x'],q['y']);near=D<62;mid=D<150;wm=R.choice(['pl0','pl0','pl0','pl2','pl1']);m=R.choice(['tile0','tile0','tile1','tile2'])
    if q['role']=='wing' or not q['main']:f.box(wm,-hw,-hd,-3,hw,hd,2.6);gable(E,f,wm,m,w,d,2.6,not q['ru'],min(w,d)*.36,.4,.2,4 if mid else 2);return
    k=R.random();h=3.3 if k<.2 else 4.6 if k<.65 else 6.3;front=R.random()<st.get('front',.7) and w<11;sp=w if front else d;rise=min(6.2,sp*(R.uniform(.52,.66) if front else .40));up=front and (R.random()<st.get('door',.42)) and w>5
    f.box('st',-hw-.05,-hd-.05,-4,hw+.05,hd+.05,.75);f.box(wm,-hw,-hd,.75,hw,hd,h);rz=gable(E,f,wm,m,w,d,h,front,rise,.75 if front else .9,.3,6 if mid else 3)
    P=face_(f,'f',hw,hd);g=lambda p=.6:'glsN' if NI and R.random()<p+st.get('lit',0) else 'gls0'
    if D<900:
        if up:                 # 高处的红门和落脚台
            z=h+rise*.07;dw=min(.75,w*.11);B(f,P,'red',-dw,0,z,dw,.07,z+2.0);B(f,P,'ink',-dw-.1,0,z+1.95,dw+.1,.1,z+2.08)
            if mid:
                f.box('ink',-w*.27,hd,z-.16,w*.27,hd+1.25,z);[f.cyl('ink',(u,hd,z-1.1),(u,hd+1.1,z-.15),.06,5) for u in(-w*.22,w*.22)];f.cyl('ink',(-w*.33,hd+1.2,z+.05),(w*.33,hd+1.2,z+.05),.07,7)
                if near:lampbox(E,f,dw+.45,hd+.25,z+1.2,NI,False)
                if near and D>16 and E['VW'] in('落脚夜','大街') and len(LAND)<1:LAND.append(q['id']);p=f(-dw*.6,hd+.75,z+.03);WING(E,p[0],p[1],p[2],q['a']+math.pi*.75,'noW',1.5)
        elif mid and front:
            z=h+rise*.12;c=min(.55,w*.09);slat(f,P,-c,c,z,z+1.15,.2,m='ink',back=g(.5))
        if not mid:B(f,P,g(.7),-hw*.7,0,1.1,hw*.7,.05,2.3)
    for s in 'lr':
        if mid:
            P2=face_(f,s,hw,hd);[B(f,P2,'ink',t-.07,0,.75,t+.07,.05,h) for t in(-hd+.1,0,hd-.1)];B(f,P2,'ink',-hd,0,h-.35,hd,.06,h-.2)
            for i,t in enumerate((-hd*.5,hd*.5)):
                if (q['id']+i)%2 and h>3.5:slat(f,P2,t-.55,t+.55,1.7,2.7,.22,m='ink',back=g(.4))
    if not mid:return
    e=R.choice([-1,1]);dw=min(1.8,w*.25);dc=e*(hw-.4-dw/2) if R.random()<.7 else 0;shop=q['role']=='shop' or R.random()<st.get('shop',.25)
    # 一楼：石墙脚、黑木格、留白
    for t in(-hw+.12,hw-.12):B(f,P,'ink',t-.1,0,0,t+.1,.1,h)
    B(f,P,'ink',dc-dw/2-.1,0,0,dc+dw/2+.1,.08,2.5)
    if shop:B(f,P,'glsN' if NI else 'dark',dc-dw/2,.05,.1,dc+dw/2,.1,2.35);c='noW' if R.random()<.7 else 'red';[B(f,P,c,dc-dw/2+dw*i/2+.03,.16,1.25,dc-dw/2+dw*(i+1)/2-.03,.18,2.4) for i in(0,1)]
    else:slat(f,P,dc-dw/2+.06,dc+dw/2-.06,.12,2.35,.2,m='ink',back='wood')
    for a,b in((-hw+.35,dc-dw/2-.35),(dc+dw/2+.35,hw-.35)):
        if b-a<.8:continue
        if b-a>3.2:b2=a+(b-a)*R.uniform(.5,.8);a,b=(a,b2) if R.random()<.5 else (b-(b2-a),b)
        slat(f,P,a,b,1.05,2.35,.19 if near else .4,m='ink',back=g(.75))
    if st.get('eave',.8)>R.random():
        y=1.05;z=2.62;Q=[(-hw-.1,hd,z+.5),(hw+.1,hd,z+.5),(hw+.1,hd+y,z),(-hw-.1,hd+y,z)];f.quad(m,Q[::-1]);f.quad('ink',[(a,b,c-.09) for a,b,c in Q]);f.box('ink',-hw-.1,hd+y-.03,z-.1,hw+.1,hd+y+.02,z+.05)
    lampbox(E,f,dc+e*(dw/2+.35) if dc else dw/2+.35,hd+.28,1.8,NI,near) if R.random()<.75 else None
    if h>4.2 and front and not up:m_=min(1.1,w*.16);slat(f,P,-m_,m_,3.4,min(4.5,h-.1),.2,m='ink',back=g(.4))
    elif h>4.2:
        for c in(-hw*.5,hw*.5):slat(f,P,c-.7,c+.7,3.35,min(4.6,h-.2),.2,m='ink',back=g(.4))
LAND=[];WING=None
def shed(E,q):
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']);w,d=q['w'],q['d'];f.box('ink' if q['id']%2 else 'pl0',-w/2,-d/2,-1.5,w/2,d/2,2);gable(E,f,'pl0','tile2',w,d,2,not q['ru'],min(w,d)*.3,.2,.1,2,False)
def kura(E,q):       # 仓：白厚墙，黑门
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.05);w,d=q['w'],q['d'];hw,hd=w/2,d/2;h=3.4 if min(w,d)<5.5 else 5.4;f.box('pl2',-hw,-hd,.7,hw,hd,h);f.box('st',-hw-.06,-hd-.06,-3,hw+.06,hd+.06,.8);fr=not q['ru'];gable(E,f,'pl2','tile1',w,d,h,fr,min(w,d)*.5,.45,.25,5);P=face_(f,'f',hw,hd);B(f,P,'ink',-.75,0,.1,.75,.12,2.2);B(f,P,'ink',-.35,0,h-.9,.35,.08,h-.2)
def skirt(f,m,rx0,ry0,z0,rx1,ry1,z1,k=2.2,n=9,flare=.9,edge=.3,soff=True):      # 四面的弯屋顶：从宽到细，一路往上收
    T=[i/n for i in range(n+1)];zz=lambda t:z0+(z1-z0)*(t**k*.86+t*.14);r=lambda t:(rx0+(rx1-rx0)*t,ry0+(ry1-ry0)*t);S=[-1,-.8,-.55,0,.55,.8,1]
    def p(sd,s,t):
        a,b=r(t);u=flare*abs(s)**5*(1-t)**3
        return ((s*a,b,zz(t)+u),(a,-s*b,zz(t)+u),(-s*a,-b,zz(t)+u),(-a,s*b,zz(t)+u))[sd]
    for sd in range(4):
        for a,b in zip(T,T[1:]):
            for s,s2 in zip(S,S[1:]):f.quad(m,[p(sd,s,a),p(sd,s2,a),p(sd,s2,b),p(sd,s,b)])
        for s,s2 in zip(S,S[1:]):
            A,Bq=p(sd,s,0),p(sd,s2,0);f.quad('ink',[A,Bq,(Bq[0],Bq[1],Bq[2]-edge),(A[0],A[1],A[2]-edge)])
            if soff:f.quad('noW',[(A[0],A[1],A[2]-edge),(Bq[0],Bq[1],Bq[2]-edge),(Bq[0]*.6,Bq[1]*.6,z0-edge),(A[0]*.6,A[1]*.6,z0-edge)])
        P=[p(sd,1,t) for t in T];[f.cyl('ink',a,b,.12+.02*rx0,6) for a,b in zip(P,P[1:])]
def body(f,rx0,ry0,z0,rx1,ry1,z1,NI,g='glsN',bays=3,rows=None,m='pl2'):      # 往上收的白墙，竖着的黑线和窄窗
    C=lambda t,s,sd:(lambda a,b,z:((s*a,b,z),(a,-s*b,z),(-s*a,-b,z),(-a,s*b,z))[sd])(rx0+(rx1-rx0)*t,ry0+(ry1-ry0)*t,z0+(z1-z0)*t)
    for sd in range(4):
        f.quad(m,[C(0,-1,sd),C(0,1,sd),C(1,1,sd),C(1,-1,sd)])
        for i in range(bays+1):s=-1+2*i/bays;f.cyl('ink',C(0,s,sd),C(1,s,sd),.13 if rx0>4 else .09,6)
        for j in range(rows or max(1,int((z1-z0)/5))):
            n=rows or max(1,int((z1-z0)/5));t0=(j+.28)/n;t1=(j+.72)/n
            for i in range(bays):
                s=-1+2*(i+.5)/bays;e=.34/bays;Q=[C(t0,s-e,sd),C(t0,s+e,sd),C(t1,s+e,sd),C(t1,s-e,sd)];k=1.012;f.quad(g if NI and (i+j+sd)%3 else 'gls0',[(a*k,b*k,c) for a,b,c in Q])
def bird(E,x,y,z,a,s=1,flap=.25,gold=False,fly=True):      # 白鹤：白身、黑翅尾、头顶一点红
    f=E['Fr'](x,y,a,z);W='brs' if gold else 'crW';K='brs' if gold else 'ink';f.ball(W,(0,0,0),(.34 if fly else .24)*s,.72 if fly else .95,10);f.cyl(W,(0,.0,0),(0,-.75*s if fly else -.6*s,-.02 if fly else -.1*s),.2*s,7,.04);
    if fly:
        f.cyl(W,(0,.2*s,.03),(0,1.35*s,.1),.10*s,6,.05*s);f.ball(K,(0,1.4*s,.1*s),.09*s,1,8);f.cyl(K,(0,1.42*s,.1*s),(0,1.75*s,.08*s),.035*s,5,.01);f.ball('red',(0,1.4*s,.17*s),.05*s,.7,6);f.cyl(K,(0,-.6*s,-.05),(0,-1.5*s,-.05),.03*s,4)
        for e in(-1,1):
            P=[(0,.28,-.22,0),(e*.9,.34,-.30,flap*.9),(e*1.7,.18,-.36,flap*1.35),(e*2.35,-.12,-.42,flap*1.2)]
            for i,(p,q) in enumerate(zip(P,P[1:])):
                hh=lambda p:p[3]*s
                f.quad(W if i<2 else K,[(p[0]*s,p[1]*s,hh(p)),(q[0]*s,q[1]*s,hh(q)),(q[0]*s,q[2]*s,hh(q)),(p[0]*s,p[2]*s,hh(p))])
                if i<2:f.quad(K,[(p[0]*s,p[2]*s,hh(p)),(q[0]*s,q[2]*s,hh(q)),(q[0]*s,(q[2]-.28)*s,hh(q)),(p[0]*s,(p[2]-.2)*s,hh(p))])
    else:
        P=[(0,.25,.05),(0,.5,.4),(0,.42,.85),(0,.55,1.15)];[f.cyl(W if i==0 else K,tuple(v*s for v in p),tuple(v*s for v in q),.08*s,7,.065*s) for i,(p,q) in enumerate(zip(P,P[1:]))];f.ball(W,(0,.56*s,1.2*s),.1*s,1,8);f.ball('red',(0,.56*s,1.28*s),.06*s,.7,7);f.cyl(K,(0,.6*s,1.18*s),(0,.98*s,1.12*s),.03*s,5,.01);[f.cyl(K,(u*s,0,-.2*s),(u*s,.02*s,-1.15*s),.025*s,4) for u in(-.1,.1)];f.ball(K,(0,-.45*s,0),.2*s,.8,8)
def two(f,m,Q):f.quad(m,Q);f.quad(m,Q[::-1])
def ring(r,z,n=14):return [(r*math.cos(math.tau*k/n),r*math.sin(math.tau*k/n),z) for k in range(n)]
def saddle(f,cyl,a,L,W,z,rise,lift,s=1.0):       # 两头往上扬的长屋顶，像刚要收起来的翅膀
    ca,sa=math.cos(a),math.sin(a);R=lambda u,v,h:(u*ca-v*sa,u*sa+v*ca,h);N=14;K=5
    def p(u,t,e):k=abs(u);return R(u*(L+rise*.5*t),e*W*(1-.55*k**2.2)*(1-t),z+lift*k**2.1+rise*(1-.35*k)*(t**1.6*.75+t*.25))
    for e in(-1,1):
        for i in range(N):
            u0,u1=-1+2*i/N,-1+2*(i+1)/N
            for j in range(K):
                Q=[p(u0,j/K,e),p(u1,j/K,e),p(u1,(j+1)/K,e),p(u0,(j+1)/K,e)];two(f,'tile1',Q);two(f,'crW',[(x,y,h-.22*s) for x,y,h in Q])
            two(f,'crW',[p(u0,0,e),p(u1,0,e),(lambda q:(q[0],q[1],q[2]-.5*s))(p(u1,0,e)),(lambda q:(q[0],q[1],q[2]-.5*s))(p(u0,0,e))])
        for g in(-1,1):
            P=[p(g,j/K,e) for j in range(K+1)]
            for q,r in zip(P,P[1:]):two(f,'crW',[q,r,(r[0],r[1],r[2]-.6*s),(q[0],q[1],q[2]-.6*s)])
    P=[p(-1+2*i/N,1,1) for i in range(N+1)]
    for q,r in zip(P,P[1:]):f.cyl('crW',(q[0],q[1],q[2]+.1*s),(r[0],r[1],r[2]+.1*s),.26*s,7)
def shaft(f,r0,r1,z0,z1,NI,n=14,wins=12,turn=1.6):          # 圆的细白塔，窗跟着里面的楼梯一圈一圈往上
    m=10;c=lambda t:r1+(r0-r1)*(1-t)**2.2;K=[ring(c(i/m),z0+(z1-z0)*i/m,n) for i in range(m+1)]
    for A,Bq in zip(K,K[1:]):
        for i in range(n):two(f,'pl2',[A[i],A[(i+1)%n],Bq[(i+1)%n],Bq[i]])
    for i in range(wins):
        t=(i+.6)/wins*.95;a=math.tau*turn*t+.4;h=min(2.3,(z1-z0)/14);z=z0+(z1-z0)*t;w=min(.55,r1*.24);r=c(t)*1.012;d=w/r
        Q=[(c((z+k-z0)/(z1-z0))*1.03*math.cos(a+e*d),c((z+k-z0)/(z1-z0))*1.03*math.sin(a+e*d),z+k) for e,k in((-1,0),(1,0),(1,h),(0,h+w*.9),(-1,h))];two(f,'glsN' if NI and i%5 else 'ink',Q)
        for x,y in zip(Q,Q[1:]+Q[:1]):f.cyl('ink',x,y,.07,5)
def deck(f,r,rs,z,k):          # 落脚的台
    A=ring(r,z,16);Bq=ring(r,z+.35,16);S=ring(rs,z-r*.55,16);T=ring(r-.15,z+1.35,16)
    two(f,'st',[*Bq])
    for i in range(16):
        j=(i+1)%16;two(f,'pl2',[A[i],A[j],Bq[j],Bq[i]]);two(f,'crW',[S[i],S[j],A[j],A[i]]);f.cyl('red',T[i],T[j],.07*k,5);f.cyl('red',(T[i][0],T[i][1],z+.3),T[i],.055*k,5)
def tower(E,q):      # 白鹤楼：宽屋顶一路收成一根细白塔，上面有落脚台，台上是两头扬起的长屋顶
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']);NI=E['NIGHT']
    f.box('st',-17,-14.8,-6,17,14.8,1.2);f.box('st',-15.6,-13.4,1.2,15.6,13.4,4.2);body(f,13.6,11.8,4.2,13.4,11.6,11.2,NI,bays=9,rows=1)
    for u in(-13.6,-8.2,-2.7,2.7,8.2,13.6):
        for e in(-1,1):f.cyl('ink',(u,e*12.9,4.2),(u,e*12.9,11.6),.24,8)
    skirt(f,'tile1',17.6,15.4,11.2,3.6,3.6,27,2.6,14,.5,.45);shaft(f,4.7,2.75,24,65,NI,16,15,2.3)
    deck(f,5.0,3.0,45,1);deck(f,6.6,2.8,63.5,1.2)
    for i in range(8):t=math.tau*(i+.5)/8;f.cyl('ink',(4.2*math.cos(t),4.2*math.sin(t),63.8),(4.2*math.cos(t),4.2*math.sin(t),71.5),.2,7)
    if NI:f.ball('gloW',(0,0,68.6),.9,1.15,12)
    saddle(f,None,.55,15.5,7.2,69.2,5,7.5,1.5);f.cyl('red',(0,0,74.0),(0,0,77.2),.32,8,.06)
def slim(E,q,H):     # 四角的细塔，高矮不一样，屋顶朝着不同的方向
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']);NI=E['NIGHT'];k=max(.6,min(1,H/24));a={209:.2,210:1.5,211:-.5,212:.9}.get(q['id'],.3);H*=1.12
    f.box('st',-4.4*k,-4.4*k,-7,4.4*k,4.4*k,1.0);shaft(f,3.2*k,1.45*k,1,H,NI,12,7,1.5);deck(f,3.0*k,1.5*k,H-1.2,.8)
    for i in range(6):t=math.tau*i/6;f.cyl('ink',(1.9*k*math.cos(t),1.9*k*math.sin(t),H-1),(1.9*k*math.cos(t),1.9*k*math.sin(t),H+2.8),.1,6)
    if NI:f.ball('gloW',(0,0,H+1.5),.45*k,1.15,10)
    saddle(f,None,a,6.4*k,3.0*k,H+2.0,2.2*k,3.0*k,.75);f.cyl('red',(0,0,H+4.1),(0,0,H+5.5),.13,6,.03)
def hall(E,q,cr=0):    # 寺和城里的大屋：白墙黑柱，弯屋顶
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.05);w,d=q['w'],q['d'];hw,hd=w/2,d/2;NI=E['NIGHT']
    if min(w,d)<4:f.box('st',-hw,-hd,-2,hw,hd,.4);f.box('pl2',-hw*.7,-hd*.6,.4,hw*.7,hd*.6,1.6);gable(E,f,'pl2','tile1',w,d,1.6,False,.9,.25,.15,4);f.ball('st',(0,hd*.75,.7),.26,1.3,9);return
    s=min(1.15,max(.55,min(w,d)/12));h=.9+4.3*s;f.box('st',-hw-1,-hd-1,-3,hw+1,hd+1,.9);body(f,hw-1,hd-1,.9,hw-1,hd-1,h,NI,bays=max(3,round(w/3)),rows=1)
    n=max(3,round(w/3));[f.cyl('ink',(-hw+.3+(w-.6)*i/n,e*(hd-.3),.9),(-hw+.3+(w-.6)*i/n,e*(hd-.3),h),.15,7) for i in range(n+1) for e in(-1,1)]
    ru=w>=d;L=(max(w,d)-min(w,d))/2;skirt(f,'tile0',hw+1.6*s,hd+1.6*s,h,(L+1.2) if ru else .15,.15 if ru else (L+1.2),h+min(w,d)*.55,1.9,8,.35*s,.3);z=h+min(w,d)*.55;f.box('ink',-(L+1.4) if ru else -.2,-.2 if ru else -(L+1.4),z-.1,(L+1.4) if ru else .2,.2 if ru else (L+1.4),z+.35)
    if cr:                  # 鹤寿寺：檐下一串一串纸鹤，挂得最久的已经褪成白色
        R=random.Random(3);cs=['th0','th1','th3','nor3','nor4','noW','noW','paper']
        for i in range(int(w/.3)):
            u=-hw+.3+i*.3;n_=R.randint(8,17)
            for j in range(n_):
                z=h-.45-j*.19;c=cs[R.randrange(8)] if j<8 else 'noW';v=hd+.75;f.quad(c,[(u-.13,v,z+.07),(u,v+.05,z),(u,v-.05,z)]);f.quad(c,[(u+.13,v,z+.07),(u,v-.05,z),(u,v+.05,z)]);f.quad(c,[(u,v,z+.09),(u-.045,v,z-.03),(u+.045,v,z-.03)])
            f.cyl('noW',(u,hd+.75,h-.2),(u,hd+.75,h-.45-n_*.2),.006,3)
def gate(E,q):
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']);w,d=q['w'],q['d'];ru=w>=d;L=max(w,d)/2;s=min(w,d)/2;b=(lambda a0,b0,z0,a1,b1,z1,m:bx(f,m,a0,b0,z0,a1,b1,z1)) if ru else (lambda a0,b0,z0,a1,b1,z1,m:bx(f,m,b0,a0,z0,b1,a1,z1))
    for e in(-1,1):b(e*L*.45,-s,-2,e*L,s,5.5,'st')
    b(-L,-s*.95,5.2,L,s*.95,9.2,'pl2');b(-L*.96,-s-.03,6.4,L*.96,s+.03,7.8,'glsN' if E['NIGHT'] else 'gls0');[b(-L+2*L*i/18-.1,-s-.1,6.2,-L+2*L*i/18+.1,s+.1,8,'ink') for i in range(19)];gable(E,f,'pl2','tile1',w+1,d+1,9.2,not ru,s*1.3,1.2,.8,7)
def big(E,q):
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.05);w,d=q['w'],q['d'];hw,hd=w/2,d/2;NI=E['NIGHT'];fl=max(1,q['fl']);h=.6+3.3*fl;f.box('st',-hw-.1,-hd-.1,-4,hw+.1,hd+.1,.7);f.box('pl0',-hw,-hd,.7,hw,hd,h)
    for s,l in(('f',hw),('b',hw),('l',hd),('r',hd)):
        P=face_(f,s,hw,hd);n=max(2,round(2*l/3.2))
        for j in range(fl):
            z=.7+j*3.3
            for i in range(n):c=-l+2*l*(i+.5)/n;slat(f,P,c-.95,c+.95,z+.8,z+2.4,.32,m='ink',back='glsN' if NI and (i+j)%2 else 'gls0')
        for i in range(n+1):t=-l+2*l*i/n;B(f,P,'ink',t-.09,0,.7,t+.09,.08,h)
    gable(E,f,'pl0','tile0',w,d,h,not(w>=d),min(w,d)*.42,1.0,.5,7)

# 樱花小镇的房子：花瓣落得太厚，瓦缝里会烂，所以屋顶是圆滑的铜皮，雨一冲花瓣就顺着落水口进石盆，捞起来做纸
import math,random
from fang import face_,B,box as bx
from feng import slat
PK=['pk0','pk1','pk2']
def two(f,m,Q):f.quad(m,Q);f.quad(m,Q[::-1])
def lampr(E,f,u,v,z,NI,near,r=.2):          # 圆纸灯
    f.ball('gloW' if NI else 'paper',(u,v,z),r,1.15,10);f.cyl('wood',(u,v,z+r*1.1),(u,v,z+r*1.1+.25),.02,4)
    if NI and near:E['lamp'](f(u,v+.35,z-.1),42,'#ffc89a',.3)
def pillow(E,f,m,w,d,z,front,rise,o=.55,rake=.55,near=True,mid=True,wall='pl0',seed=0):      # 圆滑的铜皮屋顶
    A,L=(w/2,d/2) if front else (d/2,w/2);M=(lambda s,l,h:(s,l,h)) if front else (lambda s,l,h:(l,s,h));N=14 if mid else 8;V=[-1,-.7,-.3,.3,.7,1] if mid else [-1,1]
    S=[(lambda k:.45*k+.55*math.sin(math.pi/2*k))(-1+2*i/N) for i in range(N+1)];zz=lambda s,v:z-.18+(rise+.18)*((1-min(1,abs(s))**1.75)**.93)*(1-.20*abs(v)**3);P=lambda s,v,k=0:M(s*(A+o),v*(L+rake*(1-.35*abs(s)**3)),zz(s,v)+k);R=random.Random(seed)
    for a,b in zip(S,S[1:]):
        for u,v in zip(V,V[1:]):f.quad(m,[P(a,u),P(b,u),P(b,v),P(a,v)] if front else [P(a,v),P(b,v),P(b,u),P(a,u)]);two(f,'eav',[P(a,u,-.14),P(b,u,-.14),P(b,v,-.14),P(a,v,-.14)])
        for e in(-1,1):two(f,'cuD',[P(a,e,-.16),P(b,e,-.16),P(b,e,.05),P(a,e,.05)])
    if near:                                    # 铜皮的接缝
        n=max(3,round(2*L/.95))
        for i in range(n+1):
            v=-1+2*i/n;Q=[P(s,v,.03) for s in S[1:-1]]
            for p,q in zip(Q,Q[1:]):f.cyl('cuD',p,q,.028,4)
    for e in(-1,1):f.cyl('cuD',P(e,-1,-.02),P(e,1,-.02),.09 if mid else .07,6)
    k=[s for s in S if abs(s*(A+o))<A-.01];k=[-A/(A+o)]+k+[A/(A+o)]
    for e in(-1,1):
        for a,b in zip(k,k[1:]):two(f,wall,[M(a*(A+o),e*L,z-.3),M(b*(A+o),e*L,z-.3),M(b*(A+o),e*L,zz(b,e)-.05),M(a*(A+o),e*L,zz(a,e)-.05)])
    if mid:                                     # 还没被雨冲走的花瓣
        for _ in range(int(w*d*(4.5 if near else 1.2))):
            s=R.choice([-1,1])*R.uniform(.12,.97)**.4;v=R.uniform(-.95,.95);p=P(s,v,.05);r=R.uniform(.03,.07) if near else .1;a=R.uniform(0,3);q=P(s*.98,v,.05);h=(q[2]-p[2])/max(.02,abs(s*.02*(A+o)))*(-1 if s>0 else 1)
            C=[]
            for t in(0,1.57,3.14,4.71):
                g,l=r*math.cos(a+t),r*math.sin(a+t);b=M(g,l,0);C.append((p[0]+b[0],p[1]+b[1],p[2]+max(-.1,min(.1,g*h))))
            f.quad(R.choice(PK),C)
    return z+rise
BP=[]
def basin(E,f,u,v,h,near):      # 落水口、石盆、竹篮里的花瓣
    BP.append([*f(u,v,0),*f(u,v+3,0)[:2]]);__import__('json').dump(BP,open(f"/tmp/t/盆_{E['VW']}.json",'w'),default=float)
    f.cyl('cuD',(u,v-.18,h-.1),(u,v,.95),.04,5);f.cyl('st',(u,v,-.4),(u,v,.42),.33,12,.38);f.cyl('wtr',(u,v,.40),(u,v,.425),.31,12)
    if near:
        f.cyl('wood',(u,v,.42),(u,v,.62),.2,10,.26);f.ball('pk1',(u,v,.6),.23,.45,10);r=random.Random(int(u*99))
        for _ in range(26):a=r.uniform(0,6.3);q=r.uniform(.25,1.1);x,y=u+math.cos(a)*q,v+math.sin(a)*q;y>v-.1 and f.quad(r.choice(PK),[(x-.05,y,.03),(x,y-.04,.03),(x+.05,y,.03),(x,y+.04,.03)])
def house(E,q,st):
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.05);w,d=q['w'],q['d'];hw,hd=w/2,d/2;R=random.Random(int(q['x0']*31+q['y0']*17));NI=E['NIGHT'];D=E['dc'](q['x'],q['y']);near=D<62;mid=D<170;wm=R.choice(['pl0','pl0','pl1','pl2']);cu=R.choice(['cu0','cu0','cu0','cu1','cu1','cu2','cuN' if R.random()<.35 else 'cu0'])
    if q['role']=='wing' or not q['main']:f.box(wm,-hw,-hd,-3,hw,hd,2.5);pillow(E,f,cu,w,d,2.5,not q['ru'],min(w,d)*.24,.3,.25,False,mid and D<100,wm,q['id']);return
    k=R.random();h=3.1 if k<st.get('low',.35) else 5.5;front=R.random()<st.get('front',.55) and w<11;sp=w if front else d;rise=min(4.3,sp*R.uniform(.36,.46))
    f.box('st',-hw-.05,-hd-.05,-4,hw+.05,hd+.05,.35);f.box(wm,-hw,-hd,.35,hw,hd,h);pillow(E,f,cu,w,d,h,front,rise,.55,.75 if front else .5,near,mid,wm,q['id']);P=face_(f,'f',hw,hd);g=lambda p=.6:'glsN' if NI and R.random()<p else 'gls0'
    if not mid:
        if D<900:B(f,P,g(.7),-hw*.7,0,.9,hw*.7,.05,2.2);h>4 and B(f,P,g(.5),-hw*.5,0,3.7,hw*.5,.05,4.7)
        return
    for s in'lr':
        P2=face_(f,s,hw,hd);B(f,P2,'wood',-hd,0,.35,hd,.05,1.35);[B(f,P2,'woodd',t-.05,0,.35,t+.05,.07,h) for t in(-hd+.08,0,hd-.08)];
        for i,t in enumerate((-hd*.5,hd*.5)):
            if (q['id']+i)%2:slat(f,P2,t-.55,t+.55,1.6,2.55,.24,back=g(.4))
    e=R.choice([-1,1]);dw=min(1.7,w*.26);dc=e*(hw-.35-dw/2);shop=q['role']=='shop' or R.random()<st.get('shop',.25)
    for t in(-hw+.1,hw-.1):B(f,P,'woodd',t-.08,0,0,t+.08,.09,h)
    a,b=sorted((-e*(hw-.3),dc-e*(dw/2+.2)))
    if shop:                    # 店：木窗整排推开，窗下一条宽台面
        B(f,P,'glsN' if NI else 'dark',a,.0,.95,b,.03,2.35);n=max(2,round((b-a)/1.1))
        for i in range(n+1):t=a+(b-a)*i/n;B(f,P,'wood',t-.05,.0,.35,t+.05,.1,2.45)
        B(f,P,'wood',a,.0,.35,b,.55,.95);f.box('woodl',a-.05,hd,.95,b+.05,hd+.62,1.02)
        for i in range(int((b-a)/.45)):t=a+.3+i*.45;c=R.choice(['pk1','pk2','th4','th3','pl2','mat','pk0']);f.box(c,t-.13,hd+.18,1.02,t+.13,hd+.42,1.02+R.uniform(.08,.26))
        c=R.choice(['pk1','nor4','pl2','pl2','nor3']);m_=max(2,round(dw/.6));[B(f,P,c,dc-dw/2+dw*i/m_+.03,.12,1.5,dc-dw/2+dw*(i+1)/m_-.03,.14,2.4) for i in range(m_)];B(f,P,'glsN' if NI else 'dark',dc-dw/2,.02,.1,dc+dw/2,.05,2.4)
    else:
        B(f,P,'wood',a,0,.35,b,.05,.95);slat(f,P,a+.05,b-.05,.95,2.35,.19 if near else .4,back=g(.8));slat(f,P,dc-dw/2+.05,dc+dw/2-.05,.12,2.35,.24,back=g(.4))
    B(f,P,'woodd',-hw,0,2.42,hw,.08,2.56)
    if h>4:                     # 楼上一排矮窗，坐着刚好跟树上的花一样高
        t=hw*.78;B(f,P,g(.75),-t,.0,3.35,t,.04,4.75);n=max(3,round(2*t/.85));[B(f,P,'wood',-t+2*t*i/n-.035,.0,3.35,-t+2*t*i/n+.035,.1,4.75) for i in range(n+1)];B(f,P,'wood',-t-.1,0,3.25,t+.1,.42,3.36);B(f,P,'wood',-t-.1,0,4.75,t+.1,.1,4.85)
        if near and R.random()<.45:u=R.uniform(-t*.5,t*.5);c=R.choice(['pk0','pl2','nor3','th3']);f.box(c,u-.5,hd+.36,2.75,u+.5,hd+.45,3.4)
    if front and rise>1.6:      # 山墙上一扇半圆窗
        z=h+.35;r=min(1.0,w*.14);C=[(-r,z)]+[(r*math.cos(t),z+r*math.sin(t)) for t in(3.14,2.6,2.1,1.57,1.04,.54,0)];y=hd+.05;f.quad(g(.5),[(a_,y,b_) for a_,b_ in C[::-1]]);[f.cyl('wood',(p[0],y+.03,p[1]),(s[0],y+.03,s[1]),.05,5) for p,s in zip(C[1:],C[2:]+C[1:2])];f.cyl('wood',(0,y+.03,z),(0,y+.03,z+r),.035,4)
    if R.random()<.8:lampr(E,f,dc-e*(dw/2+.02),hd+.32,2.05,NI,near)
    if D<110 and R.random()<.8:basin(E,f,-e*(hw-.45) if not shop else e*(hw+.02),hd+.55,h if not front else h,near)
def simple(E,q):
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']);w,d=q['w'],q['d'];f.box('wood' if q['id']%2 else 'pl1',-w/2,-d/2,-1.5,w/2,d/2,2.1);pillow(E,f,['cu0','cu1','cu2'][q['id']%3],w,d,2.1,not q['ru'],min(w,d)*.24,.25,.2,False,E['dc'](q['x'],q['y'])<70,'pl1',q['id'])
def big(E,q,fl=None,open_=False):      # 学校、澡堂、超市、车站：一样的圆铜顶，大一点
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.05);w,d=q['w'],q['d'];hw,hd=w/2,d/2;NI=E['NIGHT'];fl=fl or max(1,min(2,q['fl']));h=.5+3.3*fl;D=E['dc'](q['x'],q['y']);f.box('st',-hw-.4,-hd-.4,-4,hw+.4,hd+.4,.45);f.box('pl0',-hw,-hd,.45,hw,hd,h)
    for s,l in(('f',hw),('b',hw),('l',hd),('r',hd)):
        P=face_(f,s,hw,hd);n=max(2,round(2*l/2.6));B(f,P,'wood',-l,0,.45,l,.06,1.25)
        for j in range(fl):
            z=.45+j*3.3
            for i in range(n):c=-l+2*l*(i+.5)/n;slat(f,P,c-.95,c+.95,z+.85,z+2.5,.3 if D<120 else .6,m='wood',back='glsN' if NI and (i+j)%4 else 'gls0')
        for i in range(n+1):t=-l+2*l*i/n;B(f,P,'woodd',t-.09,0,.45,t+.09,.09,h)
    if open_:       # 澡堂的门：布帘、两盏圆灯，窗缝里冒热气
        cx,cy=E['cam'][:2];s=max('fblr',key=lambda s:(lambda p,o:(p[0]-o[0])*(cx-o[0])+(p[1]-o[1])*(cy-o[1]))(f(*{'f':(0,1),'b':(0,-1),'l':(-1,0),'r':(1,0)}[s],0),f(0,0,0)));P=face_(f,s,hw,hd);B(f,P,'woodd',-1.9,0,0,1.9,.14,2.75);B(f,P,'gloW' if NI else 'dark',-1.7,.12,.1,1.7,.17,2.6);[B(f,P,c,-1.7+i*.86,.2,1.15,-1.7+i*.86+.82,.22,2.6) for i,c in enumerate(['nor3','nor3','pk1','pk1'])];[lampr(E,f,*P(t,.5)[:2],2.2,NI,True,.28) for t in(-2.4,2.4)]
    lu=w>=d;m=min(w,d);pillow(E,f,'cu0',w,d,h,not lu,min(5.2,m*.32),1.0,1.0,D<90,D<220,'pl0',q['id'])
    if m>8:        # 屋脊上的小气窗，热气从这里出去
        z=h+min(5.2,m*.32)-.3;a,b=(w*.16,1.0) if lu else (1.0,d*.16);f.box('glsN' if NI else 'paper',-a,-b,z,a,b,z+1.1);n=6;[f.box('woodd',(-a+2*a*i/n if lu else -a)-.05,(-b if lu else -b+2*b*i/n)-.05,z,(-a+2*a*i/n if lu else a)+.05,(b if lu else -b+2*b*i/n)+.05,z+1.12) for i in range(n+1)];g=E['Fr'](q['x'],q['y'],q['a'],q['z']+.05+z+1.1);pillow(E,g,'cu1',2*a,2*b,0,not lu,.7,.35,.35,False,D<220,'pl0',1)
def temple(E,q):
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.05);w,d=q['w'],q['d'];hw,hd=w/2,d/2;NI=E['NIGHT']
    if min(w,d)<4 or q['w']*q['d']<50:f.box('st',-hw,-hd,-2,hw,hd,.35);[f.cyl('wood',(a*hw*.8,b*hd*.8,.3),(a*hw*.8,b*hd*.8,2.2),.08,6) for a in(-1,1) for b in(-1,1)];pillow(E,f,'cu1',w,d,2.2,not q['ru'],min(w,d)*.3,.35,.35,False,True,'wood',q['id']);f.ball('st',(0,0,.8),.26,1.35,10);return
    s=min(1.2,min(w,d)/16);h=1.0+4.6*s;f.box('st',-hw-1,-hd-1,-3,hw+1,hd+1,1.0);f.box('pl2',-hw+1.6*s,-hd+1.6*s,1,hw-1.6*s,hd-1.6*s,h);n=max(4,round(w/3))
    for i in range(n+1):
        u=-hw+.4+(w-.8)*i/n
        for e in(-1,1):f.cyl('wood',(u,e*(hd-.4),1),(u,e*(hd-.4),h),.2*s+.05,9)
        if i<n:
            c=u+(w-.8)/n/2;k=(w-.8)/n*.36
            for e in(-1,1):v=e*(hd-1.6*s);bx(f,'glsN' if NI else 'paper',c-k,v,1.7,c+k,v+e*.06,h-.9);[bx(f,'wood',c-k+2*k*j/4-.03,v,1.7,c-k+2*k*j/4+.03,v+e*.12,h-.9) for j in range(5)];bx(f,'wood',c-k,v,1+(h-1)*.5,c+k,v+e*.1,1.08+(h-1)*.5)
    lu=w>=d;m=min(w,d);pillow(E,f,'cu1',w,d,h,not lu,m*.42,1.6*s,1.4*s,True,True,'pl2',q['id'])

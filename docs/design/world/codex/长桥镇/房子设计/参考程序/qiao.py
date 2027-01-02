# 长桥镇的房子：修桥的人住的镇。换下来的旧桥架撑着二楼的廊，屋顶刷剩下的红丹漆；屋顶一根信号臂，家里人还在车上就抬着，都到家了就放下
import math,random
from fang import face_,B
from gx import two,lam,truss
def window(f,P,t,z,w,h,NI,on,bars=1):
    B(f,P,'wfr',t-w/2-.09,0,z-.09,t+w/2+.09,.06,z+h+.09);B(f,P,'glsN' if NI and on else 'gls0',t-w/2,.05,z,t+w/2,.08,z+h)
    for k in range(1,bars+1):x=t-w/2+w*k/(bars+1);B(f,P,'wfr',x-.03,.06,z,x+.03,.11,z+h)
    B(f,P,'wfr',t-w/2,.06,z+h*.66,t+w/2,.11,z+h*.66+.06)
def arm(E,f,u,v,z,home,h=3.0,sd=1,s=1.0,turn=True):        # 信号臂，朝着街的两头，走在街上看得到
    if turn:p=f(u,v,z);f=E['Fr'](p[0],p[1],f.a+math.pi/2,p[2]);u=v=z=0
    f.cyl('gr',(u,v,z),(u,v,z+h),.09,6,.06);a=math.radians(-52 if home else 0);c,k=math.cos(a)*sd,math.sin(a);q=lambda r,w:(u+c*r-k*w*sd,v+.1,z+h-.35+k*r+abs(c)*w)
    two(f,'arm',[q(.12,-.13*s),q(1.5*s,-.17*s),q(1.5*s,.17*s),q(.12,.13*s)]);two(f,'pl',[(p[0],p[1]+.012,p[2]) for p in(q(1.08*s,-.165*s),q(1.25*s,-.17*s),q(1.25*s,.17*s),q(1.08*s,.165*s))])
    f.ball('sgA' if not home else 'sgG',(u-.18*sd,v+.1,z+h-.35),.15,1,8);f.ball('gr',(u,v,z+h+.05),.1,1.3,6)
def lampd(E,f,u,v,z,near):          # 铁路的双头灯
    N=E['NIGHT'];f.cyl('gr',(u,v,z),(u,v+.75,z+.25),.035,5);f.cyl('gr',(u-.32,v+.75,z+.25),(u+.32,v+.75,z+.25),.035,5)
    for e in(-.32,.32):f.cyl('gr',(u+e,v+.75,z+.16),(u+e,v+.75,z+.26),.2,9,.05);f.ball('gloP' if N else 'paper',(u+e,v+.75,z+.1),.13,1,8)
    lam(E,f,(u,v+1.0,z-.15),70)
def canopy(E,f,u0,u1,v,z,o=2.3,near=True):       # 像站台一样的雨棚：红铁皮、绿铁架、锯齿边
    two(f,'rf0',[(u0,v,z+.35),(u1,v,z+.35),(u1,v+o,z),(u0,v+o,z)]);n=max(4,int((u1-u0)/.32));f.box('cr',u0,v+o-.03,z-.12,u1,v+o+.03,z+.05)
    if near:
        for i in range(n):a=u0+(u1-u0)*i/n;b=u0+(u1-u0)*(i+1)/n;two(f,'cr',[(a,v+o,z-.12),(b,v+o,z-.12),(b,v+o,z-.26),((a+b)/2,v+o,z-.42),(a,v+o,z-.26)])
    k=max(1,round((u1-u0)/3.4))
    for i in range(k+1):
        u=u0+.12+(u1-u0-.24)*i/k;f.cyl('gr',(u,v,z+.3),(u,v+o,z),.06,4);C=[(u,v+o*.8*math.sin(t),z-1.15+1.15*(1-math.cos(t))) for t in(0,.45,.9,1.3,1.57)]
        for a,b in zip(C,C[1:]):f.cyl('gr',a,b,.05,4)
def house(E,q,st):
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.05);w,d=q['w'],q['d'];hw,hd=w/2,d/2;R=random.Random(int(q['x0']*31+q['y0']*17));NI=E['NIGHT'];D=E['dc'](q['x'],q['y']);near=D<65;mid=D<190
    wm=R.choice(['wa0','wa0','wa0','wa1','wa1','wa2','slp']);rm=R.choice(['rf0','rf0','rf0','rf1','rf2'])
    if not q['main']:
        f.box(wm,-hw,-hd,-3,hw,hd,2.6);two(f,rm,[(-hw-.2,-hd-.2,2.7),(hw+.2,-hd-.2,2.7),(hw+.2,hd+.2,3.3),(-hw-.2,hd+.2,3.3)]);f.box(wm,-hw,hd-.1,2.6,hw,hd,3.25);return
    k=R.random();fl=1 if k<.22 else 2 if k<.80 else 3
    if w<5.2:fl=min(fl,2)
    h1=3.7;H=h1+(fl-1)*3.0+R.choice([0,.25,.5]);P=face_(f,'f',hw,hd);lit=lambda p:R.random()<p;kind=R.random();gab=kind<.36 and w<12;shop=q['role']=='shop' or lit(st.get('shop',.3));home=E.get('HOME',False) or q['r']<.55
    f.box('sto',-hw-.05,-hd-.05,-4,hw+.05,hd+.05,1.0);f.box(wm,-hw,-hd,1.0,hw,hd,H)
    if gab:              # 山墙朝街，山墙里是一片旧桥架
        r=w*R.uniform(.26,.36);o=.35
        for e in(-1,1):two(f,rm,[(e*(hw+o),-hd-.3,H-o*r/hw+.1),(e*(hw+o),hd+.75,H-o*r/hw+.1),(0,hd+.75,H+r+.1),(0,-hd-.3,H+r+.1)]);two(f,wm,[(-hw,e*hd,H),(hw,e*hd,H),(0,e*hd,H+r)])
        f.cyl(rm+'d',(0,-hd-.3,H+r+.14),(0,hd+.78,H+r+.14),.11,6);y=hd+.62;C=[(-hw-.1,y,H+.02),(0,y,H+r),(hw+.1,y,H+.02)]
        for a,b in zip(C,C[1:]):f.cyl('gr',a,b,.12,4)
        f.cyl('gr',C[0],C[2],.12,4)
        if mid:
            for i in range(1,6):t=-1+i/3;zz=H+r*(1-abs(t));f.cyl('gr',(t*hw,y,H),(t*hw,y,zz),.07,4);i<5 and f.cyl('gr',(t*hw,y,zz if i<3 else H),((t+1/3)*hw,y,H if i<3 else H+r*(1-abs(t+1/3))),.06,4)
        top=H+r;ax,az=hw*.55,H+r*.45
    else:                # 前高后低的一片红屋顶
        r=min(2.2,d*.17);two(f,rm,[(-hw-.25,-hd-.35,H+.1),(hw+.25,-hd-.35,H+.1),(hw+.25,hd+.55,H+r+.1),(-hw-.25,hd+.55,H+r+.1)]);f.box(wm,-hw,hd-.12,H,hw,hd,H+r)
        for e in(-1,1):two(f,wm,[(e*hw,-hd,H),(e*hw,hd,H),(e*hw,hd,H+r-.05)])
        f.box('cr',-hw-.27,hd+.5,H+r-.18,hw+.27,hd+.58,H+r+.14)
        if mid:
            n=max(2,round(w/1.7))
            for i in range(n+1):u=-hw+.15+(w-.3)*i/n;f.cyl('gr',(u,hd,H+r-1.0),(u,hd+.5,H+r-.12),.05,4)
        top=H+r;ax,az=hw*.6,H+r
    if D<420 and q['r2']<.8:arm(E,f,ax*(1 if q['r']<.5 else -1),hd-.8,az-.2,home,R.uniform(3.0,4.4),1 if q['r2']<.4 else -1,1.25 if D<120 else 1.6)
    if lit(.6) and D<420:f.box('sto',-hw*.4-.4,-hd*.4-.4,H-1,-hw*.4+.4,-hd*.4+.4,top+.8);f.cyl('gr',(-hw*.4,-hd*.4,top+.8),(-hw*.4,-hd*.4,top+1.3),.16,7)
    if D>600:return
    n=max(2,round(w/2.5));T=[-hw+w*(i+.5)/n for i in range(n)]
    if not mid:
        for j in range(1,fl):
            for t in T:B(f,P,'glsN' if NI and lit(.55) else 'gls0',t-.5,0,h1+.9+(j-1)*3,t+.5,.05,h1+2.4+(j-1)*3)
        B(f,P,'glsN' if NI and lit(.7) else 'dark',-hw+.5,0,.7,hw-.5,.05,2.8);truss(f,'gr',(-hw,hd+1.0,h1),(hw,hd+1.0,h1),1.1,n*2,.08) if fl>1 and q['r']<.6 else 0;return
    for s in'lr':
        P2=face_(f,s,hw,hd)
        for j in range(fl):
            for i,t in enumerate((-hd*.55,0,hd*.5)):
                if (q['id']*3+i+j*2)%4:window(f,P2,t,1.2+(h1-.2 if j else 0)+max(0,j-1)*3,.95,1.35,NI,lit(.4))
    # 楼上：旧桥架做的廊
    br=fl>1 and q['r']<.62 and w>4.6;o=1.45
    for j in range(1,fl):
        z=h1+.75+(j-1)*3.0
        for t in T:window(f,P,t,z,min(1.45,w/n-.55),1.65,NI,lit(.62),2 if w/n>2 else 1)
    if br:
        f.box('slp',-hw+.05,hd,h1-.08,hw-.05,hd+o,h1+.06);truss(f,'gr',(-hw+.1,hd+o,h1+.05),(hw-.1,hd+o,h1+.05),1.15,max(4,round(w/1.15)),.065)
        for e in(-1,1):f.cyl('gr',(e*(hw-.1),hd+o,h1),(e*(hw-.1),hd,h1-1.1),.07,4);f.cyl('gr',(e*(hw-.1),hd,h1+1.2),(e*(hw-.1),hd+o,h1+1.2),.05,4)
        if near and lit(.6):
            for i in range(3):u=-hw*.6+i*w*.28;f.ball(R.choice(['lfg','lfh','arm']),(u,hd+o-.25,h1+.42),.24,.9,8);f.cyl('pot',(u,hd+o-.25,h1+.06),(u,hd+o-.25,h1+.3),.13,8,.18)
        if near and lit(.4):f.box(R.choice(['cl0','cl1','cl2']),hw*.1,hd+o+.02,h1+.45,hw*.1+.9,hd+o+.07,h1+1.25)
    # 楼下
    if shop:
        cz=3.05;canopy(E,f,-hw+.05,hw-.05,hd+(.0),cz,2.4,near);B(f,P,'gr',-hw+.25,0,.0,hw-.25,.05,2.9);m=max(2,round(w/2.1));dr=R.randrange(m)
        for i in range(m):
            a=-hw+.4+(w-.8)*i/m;b=-hw+.4+(w-.8)*(i+1)/m;B(f,P,'glsN' if NI else 'gls0',a+.08,.04,.15 if i==dr else .95,b-.08,.08,2.7)
            if i==dr:B(f,P,'gr',(a+b)/2-.03,.06,.1,(a+b)/2+.03,.1,2.7);B(f,P,'brs',(a+b)/2+.08,.08,1.0,(a+b)/2+.12,.16,1.5)
            else:
                B(f,P,'slp',a+.08,.04,.1,b-.08,.12,.9)
                if near:
                    B(f,P,'wd1',a+.02,.05,.92,b-.02,.55,1.0);K=R.choice([['cl0','cl1','cr'],['tr0','tr1','tr2'],['pot','brs','cl1'],['noW','cl2','cr']])
                    for u in range(int((b-a)/.42)):
                        x=a+.28+u*.42;y=hd+.32;c=R.choice(K);hh=R.uniform(.18,.42)
                        f.cyl(c,(x,y,1.0),(x,y,1.0+hh),.13,9,R.choice([.13,.08,.15])) if c not in('tr0','tr1','tr2') else f.box(c,x-.16,y-.13,1.0,x+.16,y+.13,1.0+hh)
        lampd(E,f,hw*.45,hd,2.45,near) if lit(.8) else 0
    else:
        e=R.randrange(n)
        for i,t in enumerate(T):
            if i==e:B(f,P,'gr',t-.68,0,0,t+.68,.07,2.65);B(f,P,R.choice(['dr0','dr1','dr2']),t-.55,.05,.1,t+.55,.11,2.15);B(f,P,'glsN' if NI else 'gls0',t-.55,.05,2.2,t+.55,.11,2.55);f.box('sto',t-.8,hd,-.5,t+.8,hd+.5,.12);lampd(E,f,t+.95,hd,2.35,near) if near and lit(.75) else 0
            else:window(f,P,t,1.15,min(1.3,w/n-.6),1.5,NI,lit(.6))
        if lit(.5):canopy(E,f,-hw+.1,hw-.1,hd,3.05,1.3,near)
    if near and lit(st.get('bag',.3)):         # 门口的行李
        u=R.choice([-1,1])*hw*.6
        for i in range(R.choice([2,3])):c=R.choice(['tr0','tr1','tr2']);a=u+i*.62-.5;hh=R.uniform(.45,.75);f.box(c,a-.26,hd+.75,.05,a+.26,hd+1.1,hh);[f.box('brs',a+x-.03,hd+.74,.05,a+x+.03,hd+1.11,hh+.01) for x in(-.14,.14)];f.cyl('woodd',(a-.09,hd+.92,hh+.07),(a+.09,hd+.92,hh+.07),.025,4)
def shed(E,q):
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']);w,d=q['w'],q['d'];f.box(['slp','wa1','slp'][q['id']%3],-w/2,-d/2,-1.5,w/2,d/2,2.1);two(f,'rf%d'%(q['id']%3),[(-w/2-.2,-d/2-.2,2.15),(w/2+.2,-d/2-.2,2.15),(w/2+.2,d/2+.25,2.75),(-w/2-.2,d/2+.25,2.75)]);f.box('wa1',-w/2,d/2-.1,2.1,w/2,d/2,2.7)
def hall(E,q,h=5.2):       # 消防站、车行、货场：一排大门，屋顶一格一格斜着，玻璃朝北
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.05);w,d=q['w'],q['d'];hw,hd=w/2,d/2;NI=E['NIGHT'];n=max(1,round(w/6.5));P=face_(f,'f',hw,hd);f.box('sto',-hw-.05,-hd-.05,-4,hw+.05,hd+.05,1);f.box('wa0',-hw,-hd,1,hw,hd,h)
    for i in range(n):
        a=-hw+w*i/n;b=-hw+w*(i+1)/n;two(f,'rf0',[(a,-hd-.3,h+2.1),(a,hd+.5,h+2.1),(b,hd+.5,h+.05),(b,-hd-.3,h+.05)]);two(f,'glsN' if NI else 'gls0',[(a,-hd,h),(a,hd,h),(a,hd,h+2.0),(a,-hd,h+2.0)])
        for e in(-1,1):two(f,'wa0',[(a,e*hd,h),(b,e*hd,h),(a,e*hd,h+2.05)]);f.cyl('gr',(a,e*hd+.1*e,h+.05),(b,e*hd+.1*e,h+.05),.1,4);f.cyl('gr',(a,e*hd+.1*e,h),(a,e*hd+.1*e,h+2.1),.1,4);f.cyl('gr',(a,e*hd+.1*e,h+2.05),(b,e*hd+.1*e,h+.05),.1,4)
        B(f,P,'gr',a+.7,0,0,b-.7,.08,4.2);B(f,P,'arm' if (q['id']==2407) else 'slp',a+.9,.05,.05,b-.9,.12,3.1);B(f,P,'glsN' if NI else 'gls0',a+.9,.05,3.2,b-.9,.12,4.0)
def deckcan(E,q):      # 站台雨棚
    f=E['Fr'](q['x'],q['y'],0,q['z']);w,d=q['w'],q['d']
    if q['r2']!=q['r2']:return
    hw,hd=w/2,d/2;z=4.6
    for e in(-1,1):two(f,'rf0',[(-hw,e*hd,z+.75),(hw,e*hd,z+.75),(hw,0,z+.2),(-hw,0,z+.2)]);f.box('cr',-hw,e*hd-.04,z+.55,hw,e*hd+.04,z+.8)
    n=round(w/6.9)
    for i in range(n+1):
        u=-hw+.4+(w-.8)*i/n;f.cyl('gr',(u,0,.9),(u,0,z+.3),.13,8);f.cyl('grl',(u,0,.9),(u,0,1.4),.2,8)
        for e in(-1,1):C=[(u,e*hd*.92*math.sin(t),z-1.1+1.6*(1-math.cos(t))) for t in(0,.4,.8,1.2,1.5)];[f.cyl('gr',a,b,.06,4) for a,b in zip(C,C[1:])]
        if i<n:
            uu=u+w/n/2;f.cyl('gr',(uu,0,z+.2),(uu,0,z-.5),.03,4);f.ball('gloP' if E['NIGHT'] else 'paper',(uu,0,z-.62),.2,1,9);E['NIGHT'] and i%2==0 and lam(E,f,(uu,.1,z-1.1),130,near=80)
            if i%2:f.box('wd1',uu-1.1,-.28,1.3,uu+1.1,.28,1.4);[f.box('gr',uu+x-.05,-.25,.9,uu+x+.05,.25,1.3) for x in(-.8,.8)]
def station(E,q):          # 长桥站：第一座跨海桥换下来的主跨，横在铁轨上面，桥架中间装了玻璃
    f=E['Fr'](q['x'],q['y'],0,q['z']);NI=E['NIGHT'];g='glsN' if NI else 'glb'
    L0,L1=-29,40;hw=11;z0=7.4;n=10;Hh=lambda t:4.6+9.0*(1-(2*t-1)**2)**.8 if 0<t<1 else 4.6
    Y=[L0+(L1-L0)*i/n for i in range(n+1)];Z=[z0+Hh(i/n) for i in range(n+1)]
    f.box('sto',-hw,L0,z0-1.2,hw,L1,z0);f.box('gr',-hw-.35,L0,z0-1.5,-hw+.3,L1,z0-.1);f.box('gr',hw-.3,L0,z0-1.5,hw+.35,L1,z0-.1)
    for e in(-1,1):
        x=e*hw
        for i in range(n):
            a,b=Y[i],Y[i+1];two(f,g,[(x*.985,a,z0),(x*.985,b,z0),(x*.985,b,Z[i+1]),(x*.985,a,Z[i])]);f.cyl('gr',(x,a,Z[i]),(x,b,Z[i+1]),.46,6);f.cyl('gr',(x,a,z0),(x,a,Z[i]),.3,6);k=i<n/2;f.cyl('gr',(x,a if k else b,Z[i] if k else Z[i+1]),(x,b if k else a,z0),.24,5)
            m=(a+b)/2;f.cyl('grl',(x,m,z0),(x,m,(Z[i]+Z[i+1])/2),.07,4);[f.cyl('grl',(x,a,z0+zz),(x,b,z0+zz),.06,4) for zz in(1.1,3.0)]
        f.cyl('gr',(x,L1,z0),(x,L1,Z[-1]),.34,6)
    for i in range(n+1):
        f.cyl('gr',(-hw,Y[i],Z[i]),(hw,Y[i],Z[i]),.2,5)
        if i<n:two(f,'rf0' if i%1==0 else g,[(-hw*.62,Y[i],Z[i]+.55),(hw*.62,Y[i],Z[i]+.55),(hw*.62,Y[i+1],Z[i+1]+.55),(-hw*.62,Y[i+1],Z[i+1]+.55)]);[two(f,g,[(e*hw*.62,Y[i],Z[i]+.55),(e*hw,Y[i],Z[i]+.1),(e*hw,Y[i+1],Z[i+1]+.1),(e*hw*.62,Y[i+1],Z[i+1]+.55)]) for e in(-1,1)]
    for y,s in((L0,-1),(L1,1)):two(f,g,[(-hw,y,z0),(hw,y,z0),(hw,y,z0+4.6),(-hw,y,z0+4.6)]);[f.cyl('gr',(-hw+hw*k/3,y,z0),(-hw+hw*k/3,y,z0+4.6),.09,4) for k in range(7)]
    for yy in(-27,-11,6,18,36):          # 桥墩：站台中间和两头
        for e in(-1,1):f.cyl('sto',(e*hw*.72,yy,-1),(e*hw*.72,yy,z0-1.2),.95,10,.8)
    # 前面的大厅，门朝广场
    h=6.2;y0,y1=26,42;f.box('sto',-38,y0,-2,38,y1,1.0);f.box('wa0',-38,y0,1,38,y1,h);[two(f,'rf0',[(a,y0-.4,h+.1),(b,y0-.4,h+.1),(b,y1+.6,h+1.5),(a,y1+.6,h+1.5)]) for a,b in((-38.4,-11.4),(11.4,38.4))];[f.box('wa0',a,y1-.1,h,b,y1,h+1.4) for a,b in((-38,-11.4),(11.4,38))]
    for i in range(20):
        u=-36.1+i*3.8
        if abs(u)<3:continue
        f.box('gr',u-1.35,y1,.2,u+1.35,y1+.08,4.9);f.box('glsN' if NI else 'gls0',u-1.2,y1+.04,.95,u+1.2,y1+.12,4.7);[f.box('gr',u+x-.04,y1+.06,.95,u+x+.04,y1+.16,4.7) for x in(-.4,.4)];f.box('gr',u-1.2,y1+.06,3.4,u+1.2,y1+.16,3.5)
    canopy(E,f,-38,38,y1,4.9,3.6)
    f.box('gr',-11.6,y1-1,-1,11.6,y1+2.2,z0-.1);f.box('glsN' if NI else 'gls0',-10.6,y1+2.15,.1,10.6,y1+2.3,5.4);[f.box('gr',-10.6+i*2.12-.08,y1+2.2,.1,-10.6+i*2.12+.08,y1+2.4,5.4) for i in range(11)]
    # 钟和两根大信号臂
    yq=L1+.4;f.cyl('gr',(0,yq,z0+2.6),(0,yq+.25,z0+2.6),2.1,24);f.cyl('gloP' if NI else 'paper',(0,yq+.1,z0+2.6),(0,yq+.32,z0+2.6),1.85,24);[f.cyl('ink',(0,yq+.4,z0+2.6),(x,yq+.4,z0+2.6+z),.07,4) for x,z in((.95,.3),(-.5,1.45))]
    for e in(-1,1):arm(E,f,e*(hw+.2),L1+.2,z0+4.4,e<0,5.4,e,2.0,False)
def train(E,x0,x1,y,z,c='tn0',n=None):         # 停在站台边的列车
    F=E['Fr'];L=18.6;x=x0
    while x+L<=x1+.1:
        f=F(x+L/2,y,0,z);hw=L/2-.35;f.box('dark',-hw+.4,-1.1,.35,hw-.4,1.1,.95);f.box(c,-hw,-1.42,.95,hw,1.42,2.0);f.box('cr',-hw,-1.42,2.0,hw,1.42,3.35);f.box(c,-hw,-1.42,3.35,hw,1.42,3.55)
        for a in range(6):b=a*math.pi/6;b2=(a+1)*math.pi/6;f.quad('gy',[(-hw,1.42*math.cos(b),3.55+.55*math.sin(b)),(-hw,1.42*math.cos(b2),3.55+.55*math.sin(b2)),(hw,1.42*math.cos(b2),3.55+.55*math.sin(b2)),(hw,1.42*math.cos(b),3.55+.55*math.sin(b))])
        for s in(-1,1):
            for i in range(8):
                u=-hw+1.9+i*(2*hw-3.8)/7
                if i in(1,6):f.box('tn1' if c=='tn0' else 'cr',u-.62,s*1.40,1.0,u+.62,s*1.47,3.25);f.box('glsN' if E['NIGHT'] else 'gls0',u-.4,s*1.44,2.1,u+.4,s*1.49,3.05)
                else:f.box('glsN' if E['NIGHT'] else 'gls0',u-.85,s*1.40,2.1,u+.85,s*1.46,3.1)
            f.box('brs',-hw,s*1.41,1.92,hw,s*1.45,2.0)
        for u in(-hw+2.4,-hw+4.4,hw-4.4,hw-2.4):[f.cyl('dark',(u,s*.7,.45),(u,s*.95,.45),.45,12) for s in(-1,1)]
        for s in(-1,1):two(f,'tn1' if c=='tn0' else 'cr',[(s*hw,-1.42,.95),(s*hw,1.42,.95),(s*hw,1.42,3.55),(s*hw,-1.42,3.55)]);[f.box('glsN' if E['NIGHT'] else 'gls0',s*(hw+.02)-.03,a-.45,2.2,s*(hw+.02)+.03,a+.45,3.1) for a in(-.7,.7)];f.ball('gloP',(s*(hw+.05),-.95,1.5),.13,1,7);f.ball('gloP',(s*(hw+.05),.95,1.5),.13,1,7)
        x+=L
def rails(E,z=.28):
    from shapely.geometry import LineString
    f=E['Fr'](0,0,0,0)
    for g,p in E['R']['铁路']:
        if g.geom_type!='LineString':continue
        L=LineString([(c[0]-E['OX'],c[1]-E['OY']) for c in g.coords]);c=L.project(__import__('shapely').geometry.Point(E['cam'][0],E['cam'][1]))
        t=max(0,c-330);T1=min(L.length,c+330)
        while t<T1:
            a=L.interpolate(t);b=L.interpolate(min(L.length,t+6));l=math.hypot(b.x-a.x,b.y-a.y)
            if l<.5:break
            nx,ny=-(b.y-a.y)/l,(b.x-a.x)/l;za,zb=E['H'](a.x,a.y),E['H'](b.x,b.y);D=E['dc'](a.x,a.y)
            two(f,'grv',[(a.x+nx*2,a.y+ny*2,za+.1),(b.x+nx*2,b.y+ny*2,zb+.1),(b.x-nx*2,b.y-ny*2,zb+.1),(a.x-nx*2,a.y-ny*2,za+.1)])
            for e in(-.72,.72):f.cyl('rail',(a.x+nx*e,a.y+ny*e,za+z),(b.x+nx*e,b.y+ny*e,zb+z),.07,4)
            if D<90:
                for i in range(9):k=i/9;x,y,zz=a.x+(b.x-a.x)*k,a.y+(b.y-a.y)*k,za+(zb-za)*k;f.cyl('slp',(x+nx*1.25,y+ny*1.25,zz+.12),(x-nx*1.25,y-ny*1.25,zz+.12),.12,4)
            t+=6

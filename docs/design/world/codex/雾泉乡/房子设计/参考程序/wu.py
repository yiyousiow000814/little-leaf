# 雾泉乡的房子：热水从泉田出来，沿着铜槽一家一家往下流；用不完的热气从屋顶的汽楼出去
import math,random,numpy as np,anime
from fang import face_,B
from gx import two,lam
def basin(E,x,y,z,r,sd,near=True,drop=1.3,wat=True):        # 泉水积出来的白石小池，边上一圈一圈
    R=random.Random(sd);n=22 if near else 10;p1,p2=R.uniform(0,6),R.uniform(0,6);W=[1+.13*math.sin(2*t+p1)+.09*math.sin(3*t+p2)+.05*math.sin(6*t+p1) for t in[math.tau*i/n for i in range(n)]];T=[math.tau*i/n for i in range(n)]
    Q=[(1.0,.0,'tv0'),(1.07,-.07,'tv0'),(1.05,-.26,'tv0'),(1.12,-.36,'tv3'),(1.08,-.6,'tv0'),(1.18,-.72,'tv3'),(1.1,-drop-.6,'tv1')];P=lambda i,k,dz:(x+math.cos(T[i%n])*r*W[i%n]*k,y+math.sin(T[i%n])*r*W[i%n]*k,z+dz)
    for (a,u,m),(b,v,_) in zip(Q,Q[1:]):
        for i in range(n):E['face'](m,[P(i,a,u),P(i,b,v),P(i+1,b,v),P(i+1,a,u)],None,True)
    for i in range(n):E['face']('tv0',[P(i,1,0),P(i+1,1,0),P(i+1,.91,-.02),P(i,.91,-.02)],None,True);E['face']('tv1',[P(i,.91,-.02),P(i+1,.91,-.02),P(i+1,.86,-.16),P(i,.86,-.16)],None,True)
    E['face']('wtr' if wat else 'tur',[P(i,.91,-.06) for i in range(n)],None,True)
def banks(E):          # 街边到河里的坡：一片一片的白石小池，中间是石头、草和芦苇
    from shapely.geometry import Point,LineString
    from shapely.prepared import prep
    from shapely.ops import unary_union
    from shapely.geometry import box
    OX,OY=E['OX'],E['OY'];H=E['H'];c=E['cam'];bb=box(-460+OX,-300+OY,470+OX,310+OY);riv=unary_union([g for g,_ in E['R']['水面']]).intersection(bb);bl=[g.buffer(1.3) for k in('路面','房子') for g,p in E['R'][k] if g.intersects(bb)]+[L_.buffer(E['W'][n]/2+1.2) for n,L in E['SL'].items() for L_ in[__import__('shapely').affinity.translate(L,OX,OY)]];U=prep(unary_union(bl));R=random.Random(5);n_=0;out=[]
    for q in getattr(riv,'geoms',[riv]):
        L=LineString(q.exterior.coords);t=0
        while t<L.length:
            a,b=L.interpolate(t),L.interpolate(min(L.length,t+1));tx,ty=b.x-a.x,b.y-a.y;l=math.hypot(tx,ty) or 1;tx/=l;ty/=l;nx,ny=ty,-tx
            if q.contains(Point(a.x+nx,a.y+ny)):nx,ny=-nx,-ny
            x,y=a.x-OX,a.y-OY;D=E['dc'](x,y);t+=R.uniform(1.4,2.1)
            if D>330 or abs(x)>440:continue
            s=math.sin(x*.045+(1.4 if ny>0 else 0))+.4*math.sin(x*.13+2);o=-4.5
            while o<17:
                px,py=x+nx*o+R.uniform(-.5,.5),y+ny*o+R.uniform(-.5,.5)
                if U.contains(Point(px+OX,py+OY)):break
                z=H(px,py)
                if z<35.75:o+=.8;continue
                if s>-.8:
                    if D<230 or R.random()<.5:basin(E,px,py,max(z,35.9)+.30+R.uniform(0,.2),R.uniform(.8,1.75),n_,D<70);n_+=1;out.append((px,py,z))
                elif D<120 and R.random()<.5:E['ball']('bal',(px,py,z+.1),R.uniform(.4,1.1),.7,8)
                o+=R.uniform(1.3,2.0)
    return out
def trough(E,L,W,side,H,seed=1):          # 铜水槽：一段一段低下去，水从上一家流到下一家
    from streets import nm
    R=random.Random(seed);t=3;st=5.2
    while t<L.length-st:
        x,y,tx,ty=nm(L,t);x2,y2,_,_=nm(L,t+st);o=(W/2+1.15)*side;p=(x-ty*o,y+tx*o);x_,y_=x2-ty*o,y2+tx*o;D=E['dc'](x,y);t+=st
        if D>260 or D<3:continue
        z=max(H(*p),H(x_,y_))+.75;f=E['Fr'](*p,math.atan2(ty,tx),z);m='cu%d'%(R.random()<.35)
        two(f,m,[(0,-.24,0),(st+.25,-.24,0),(st+.25,-.3,.3),(0,-.3,.3)]);two(f,m,[(0,.24,0),(st+.25,.24,0),(st+.25,.3,.3),(0,.3,.3)]);two(f,m,[(0,-.24,0),(st+.25,-.24,0),(st+.25,.24,0),(0,.24,0)]);f.quad('tur',[(0,-.27,.2),(st+.2,-.27,.2),(st+.2,.27,.2),(0,.27,.2)])
        for u in(.4,st-.6):f.box('wl0',u-.07,-.34,-1.6,u+.07,.34,0)
        f.ball('tv0',(st+.2,0,-.25),.3,.7,8);f.cyl('tv0',(st+.25,0,.18),(st+.3,0,-.4),.13,6)
        if D<150 and R.random()<.6:
            for i in range(4):anime.puff(p[0]+tx*st+.2*i,p[1]+ty*st,z+.5+i*.5,.45+.3*i,.26-.05*i,E['C'].SMK)
def tower(E,f,u,v,z0,h,s,sd,near,lit=True):          # 汽楼：细高的木塔，四面是斜木条，热气从上面出去
    R=random.Random(sd);NI=E['NIGHT'];a,b=s/2,s/2*.82;C=lambda k,e,g,o=0:(u+e*(a+(b-a)*k+o),v+g*(a+(b-a)*k+o),z0+h*k)
    for (e,g),(e2,g2) in(((-1,1),(1,1)),((1,1),(1,-1)),((1,-1),(-1,-1)),((-1,-1),(-1,1))):
        two(f,'wl1',[C(0,e,g),C(0,e2,g2),C(.62,e2,g2),C(.62,e,g)]);two(f,'gloH' if NI and lit else 'thd',[C(.62,e,g,-.10),C(.62,e2,g2,-.10),C(.97,e2,g2,-.10),C(.97,e,g,-.10)])
        f.cyl('wl0',C(0,e,g),C(1,e,g),.09,5);f.cyl('wl0',C(0,e,g,.03),C(.31,e2,g2,.03),.05,4);f.cyl('wl0',C(.31,e2,g2,.03),C(.62,e,g,.03),.05,4)
        n=7 if near else 4
        for i in range(n):k=.64+.33*i/n;two(f,'wl2',[C(k,e,g,.16),C(k,e2,g2,.16),C(k+.028,e2,g2,-.05),C(k+.028,e,g,-.05)])
        for k in(.31,.62,.97):f.cyl('wl0',C(k,e,g,.03),C(k,e2,g2,.03),.07,4)
    t=z0+h;w=b+.55;P=[(u-w,v-w,t+.35),(u+w,v-w,t+.35),(u+w,v+w,t+.35),(u-w,v+w,t+.35)]
    for i in range(4):two(f,'cu%d'%(sd%3==0),[P[i],P[(i+1)%4],(u,v,t+1.7)]);f.cyl('wl0',C(1,*[(-1,-1),(1,-1),(1,1),(-1,1)][i]),(P[i][0]*.7+u*.3,P[i][1]*.7+v*.3,t+.6),.05,4)
    f.cyl('cu1',(u,v,t+1.6),(u,v,t+2.2),.05,5);p=f(u,v,t+.3);S=E['C'].SMK
    for i in range(13 if near else 9):q=i/12;anime.puff(p[0]+.35*i+.3*math.sin(i+sd),p[1]-.12*i,p[2]+.62*i,.7+1.9*q,.46*(1-q)**.8,S)
def sroof(E,f,w,d,z,ru,p,o,sd,near,mid=True):          # 木片顶，压着石头，长一点苔
    R=random.Random(sd);A,B_=(d/2,w/2) if ru else (w/2,d/2);M=(lambda a,l,z:(l,a,z)) if ru else (lambda a,l,z:(a,l,z));rz=z+A*2*p;K=lambda a:rz-abs(a)*2*p;L=B_+o*.8;t=.2
    for e in(-1,1):
        q=[M(e*(A+o),-L,K(A+o)+t),M(e*(A+o),L,K(A+o)+t),M(0,L,rz+t),M(0,-L,rz+t)];two(f,'sh%d'%(sd%3),q);two(f,'wl2',[(a,b,c-t) for a,b,c in q]);two(f,'wl0',[q[0],q[1],(q[1][0],q[1][1],q[1][2]-.26),(q[0][0],q[0][1],q[0][2]-.26)])
        for s in(-1,1):two(f,'wl0',[M(e*(A+o),s*L,K(A+o)-.12),M(e*(A+o),s*L,K(A+o)+t+.06),M(0,s*L,rz+t+.06),M(0,s*L,rz-.12)]);two(f,'pla',[M(e*A,s*B_,z),M(0,s*B_,z),M(0,s*B_,rz)])
        if mid:
            m=max(2,int((A+o)/1.35))
            for i in range(1,m+1):
                a=e*(A+o)*i/(m+.4);zz=K(a)+t+.06;f.cyl('wl1',M(a,-L,zz),M(a,L,zz),.06,4)
                for j in range(int(L*2/1.5)):
                    if R.random()<.75:f.ball('bal' if R.random()<.7 else 'grf',M(a+e*.02,-L+.7+j*1.5+R.uniform(-.3,.3),zz+.1),R.uniform(.13,.24),.6,6)
    f.box('wl0',*[min(a,b) for a,b in zip(M(-.18,-L,rz+.1),M(.18,L,rz+.42))],*[max(a,b) for a,b in zip(M(-.18,-L,rz+.1),M(.18,L,rz+.42))]);return rz
def panes(f,P,a,b,z,h,NI,R,near,p=.7,g='gloP'):         # 一排纸窗，有的开着有的暗着
    n=max(1,round((b-a)/1.35));B(f,P,'wl0',a-.06,.0,z-.1,b+.06,.09,z);B(f,P,'wl0',a-.06,.0,z+h,b+.06,.09,z+h+.12)
    for i in range(n):
        c,e=a+(b-a)*i/n,a+(b-a)*(i+1)/n;on=R.random()<p;B(f,P,(g if on else 'gls0') if NI else ('paper' if R.random()<.72 else 'gls0'),c,.0,z,e,.05,z+h);B(f,P,'wl0',c-.045,.02,z,c+.045,.1,z+h)
        if near:[B(f,P,'wl2',c+(e-c)*j/3-.018,.05,z,c+(e-c)*j/3+.018,.075,z+h) for j in(1,2)];[B(f,P,'wl2',c,.05,z+h*k-.018,e,.075,z+h*k+.018) for k in(.33,.66)]
def rail(f,a,b,v,z,near,R=None,cloth=0):
    f.box('wl1',a,v-.06,z+.92,b,v+.06,z+1.0);f.box('wl1',a,v-.03,z+.18,b,v+.03,z+.24);n=max(1,int((b-a)/(.3 if near else .9)))
    for i in range(n+1):u=a+(b-a)*i/n;f.box('wl0',u-.025,v-.025,z,u+.025,v+.025,z+.95)
    if cloth and R:
        u=a+.6
        while u<b-1:
            if R.random()<cloth:two(f,R.choice(['nk0','pl','nk1','pl','nk2']),[(u,v+.09,z+1.02),(u+.75,v+.09,z+1.02),(u+.74,v+.12,z+.25),(u+.01,v+.12,z+.3)])
            u+=1.1
def inn(E,q):
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.02);w,d=q['w'],q['d'];hw,hd=w/2,d/2;sd=int(q['x0']*31+q['y0']*17)%99991;R=random.Random(sd);D=E['dc'](q['x'],q['y']);near=D<55;mid=D<200;NI=E['NIGHT'];lit=lambda p:R.random()<p;fl=max(1,q['fl']);small=w<11;H1,H2=3.35,2.85
    f.box('bal',-hw-.15,-hd-.15,-9,hw+.15,hd+.15,.38)
    if mid:           # 墙脚结了一圈白色的水垢
        for i in range(int(w/1.1)):
            if lit(.55):f.ball('tv%d'%R.randrange(2),(-hw+.5+i*1.1,hd+.14,R.uniform(-.3,.3)),R.uniform(.25,.6),.55,7)
    if not q['main'] or w*d<30:
        h=H1+(max(1,fl)-1)*H2;f.box('wl1',-hw,-hd,.3,hw,hd,h);P=face_(f,'f',hw,hd);[panes(f,P,-hw+.4,hw-.4,.9+(0 if k==0 else H1-.35+(k-1)*H2),1.5,NI,R,near,.6) for k in range(max(1,fl))] if w>2.4 else 0;sroof(E,f,w,d,h,q['ru'],.24,.6,sd,near,mid);return
    gab=small or lit(.22);HH=H1+(fl-1)*H2;pl=lit(.35) or small;body='pla' if pl else 'wl1'
    f.box('wl2',-hw,-hd,.35,hw,hd-1.2,H1);[f.box(body,-hw,-hd,H1+(k-1)*H2,hw,hd-(1.0 if k<fl-1 or fl<4 else 1.9),H1+k*H2) for k in range(1,fl)]
    if D>520:sroof(E,f,w,d,HH,not gab,.22,1.0,sd,False,False);return
    P0=lambda t,o:(t,hd-1.2+o);m=max(2,round(w/3.4));T=[-hw+.15+(w-.3)*i/m for i in range(m+1)];dr=m//2 if not small else R.randrange(m)
    for i,(a,b) in enumerate(zip(T,T[1:])):       # 楼下：往里缩一步，前面是廊
        if i==dr:
            c=(a+b)/2;B(f,P0,'gloP' if NI else 'dark',c-1.2,0,.4,c+1.2,.05,2.5);k=5
            for j in range(k):u=c-1.2+2.4*j/k;two(f,'nk%d'%(sd%3),[(u+.02,hd-1.0,2.55),(u+2.4/k-.02,hd-1.0,2.55),(u+2.4/k-.03,hd-.96,1.55),(u+.03,hd-.96,1.55)])
            f.cyl('wl0',(c-1.3,hd-1.0,2.6),(c+1.3,hd-1.0,2.6),.04,5);[f.box('bal',c-1.6,hd-.0,-.3-j*.32,c+1.6,hd+.35+j*.36,.2-j*.18) for j in range(3)]
        else:B(f,P0,'wl1',a+.05,0,.4,b-.05,.04,1.0);panes(f,P0,a+.12,b-.12,1.05,1.65,NI,R,near,.88)
    for t in T:f.cyl('wl0',(t,hd-.12,-.2),(t,hd-.12,H1),.11,6)
    f.box('wl0',-hw-.05,hd-1.25,.32,hw+.05,hd-.02,.42)
    for k in range(1,fl):
        z=H1+(k-1)*H2;bk=1.0 if k<fl-1 or fl<4 else 1.9;f.box('wl0',-hw-.12,-hd,z-.14,hw+.12,hd+.05,z+.08);P=lambda t,o,bk=bk:(t,hd-bk+o)
        for i,(a,b) in enumerate(zip(T,T[1:])):
            if pl and lit(.22):continue
            panes(f,P,a+.22,b-.22,z+.55 if lit(.4) else z+.1,1.75 if lit(.4) else 2.15,NI,R,near,.66)
        for t in T:f.box('wl0',t-.07,hd-bk-.02,z,t+.07,hd-bk+.1,z+H2)
        rail(f,-hw,hw,hd-.03,z+.08,near and mid,R,.16 if D<130 else 0)
        for t in(T if mid else T[::2]):f.cyl('wl0',(t,hd-.08,z),(t,hd-.08,z+H2),.07,5)
        for s,Lh in(('l',hd),('r',hd)):Q=face_(f,s,hw,hd);panes(f,Q,-Lh*.55,Lh*.2,z+.8,1.2,NI,R,near and D<40,.55) if D<220 else 0
    f.box('wl0',-hw-.1,hd-.25,HH-.12,hw+.1,hd+.05,HH+.05)
    if mid:           # 楼下上面一条窄窄的木片檐
        z=H1-.05;two(f,'sh%d'%(sd%3),[(-hw-.3,hd+1.0,z-.5),(hw+.3,hd+1.0,z-.5),(hw+.3,hd-.1,z),(-hw-.3,hd-.1,z)]);f.box('wl0',-hw-.3,hd+.95,z-.62,hw+.3,hd+1.03,z-.46)
    rz=sroof(E,f,w,d,HH,not gab,.24 if not gab else .27,1.15,sd,near,mid)
    if not small or lit(.35):
        k=1.5 if small else R.uniform(1.7,2.3);u=(0 if small else R.choice([-1,1])*w*R.uniform(.18,.33));h=R.uniform(5.5,11.5) if not small else 3.6;u=u*(.35 if gab else 1);low=abs(u)*.54 if gab else 0;tower(E,f,u,-hd*.15 if not gab else -hd*.3,rz-1.4-low,h+low,k,sd,near)
        if D<130:         # 铜管从楼下一直通到汽楼
            v=(1 if u>0 else -1)*(hw+.12);[f.cyl('cu%d'%j,(v,hd-.5-j*.35,-.2),(v,hd-.5-j*.35,HH-.2),.085,7) for j in(0,1)];[f.cyl('cu1',(v,hd-.5,z),(v,hd-.5,z+.12),.13,7) for z in(1.2,3.6,6.0) if z<HH]
    if D<150:
        for i in range(m):
            if NI or lit(.4):u=(T[i]+T[i+1])/2;f.cyl('gloP' if NI else 'paper',(u,hd-.35,2.35),(u,hd-.35,2.75),.17,9,.2);lam(E,f,(u,hd+.35,2.2),40,'#ffb066',near=75)
        if not small and lit(.6):        # 门边的泡脚木池
            u=(T[0]+T[1])/2 if lit(.5) else (T[-1]+T[-2])/2;f.box('wl1',u-1.3,hd+.25,-.2,u+1.3,hd+1.15,.42);f.box('tur',u-1.15,hd+.38,.36,u+1.15,hd+1.02,.40);p=f(u,hd+.7,.7);[anime.puff(p[0]+.15*i,p[1],p[2]+.45*i,.5+.3*i,.24-.05*i,E['C'].SMK) for i in range(4)]
def egg(E,q):         # 水姜温泉蛋：照同意过的样板
    inn(E,q);f=E['Fr'](q['x'],q['y'],q['a'],q['z']);hd=q['d']/2;f.box('wl0',-.09,hd,5.0,.09,hd+1.3,5.2);f.cyl('bam',(0,hd+1.15,3.35),(0,hd+1.15,4.0),.42,12,.58);[f.ball('pl',(u,hd+1.15+v,4.1),.25,1.25,8) for u,v in((-.2,0),(.2,.05),(0,-.2),(0,.2))];[f.cyl('bam',(e*.5,hd+1.15,4.0),(0,hd+1.15,5.0),.02,4) for e in(-1,1)]
    f.box('bal',-2.4,hd+.3,-.2,-.6,hd+1.2,.65);f.box('tur',-2.2,hd+.45,.6,-.8,hd+1.05,.66);p=f(-1.5,hd+.7,.9);[anime.puff(p[0],p[1],p[2]+.4*i,.45+.25*i,.35-.06*i,E['C'].SMK) for i in range(5)]
def bridge(E,g,w,red):         # 过河的木桥，栏杆一边挂着铜水槽
    P=[(a-E['OX'],b-E['OY']) for a,b,*_ in g.coords];n=14;L=g.length;z0,z1=E['H'](*P[0])+.1,E['H'](*P[-1])+.1;pt=lambda t:(lambda p:(p.x-E['OX'],p.y-E['OY']))(g.interpolate(t*L));dx,dy=P[-1][0]-P[0][0],P[-1][1]-P[0][1];l=math.hypot(dx,dy);nx,ny=-dy/l,dx/l;Z=lambda t:z0+(z1-z0)*t+1.5*math.sin(math.pi*t);m='rd' if red else 'wl1'
    C=[(lambda p,z:lambda s,o:(p[0]+nx*w/2*s,p[1]+ny*w/2*s,z+o))(pt(i/n),Z(i/n)) for i in range(n+1)]
    for i,(a,b) in enumerate(zip(C,C[1:])):
        E['face']('wl1',[a(-1,0),b(-1,0),b(1,0),a(1,0)][::-1],None);E['face']('wl1',[a(-1,0),b(-1,0),b(1,0),a(1,0)],None)
        for s in(-1,1):
            for q_ in([a(s,-.45),b(s,-.45),b(s,.06),a(s,.06)],):E['face']('wl0',q_,None);E['face']('wl0',q_[::-1],None)
            E['cyl'](m,a(s,0),a(s,1.15),.09,6);E['cyl'](m,a(s,1.05),b(s,1.05),.075,6);E['cyl'](m,a(s,.55),b(s,.55),.05,5)
        if i in(4,7,10):[E['cyl']('wl0',(a(s*.8,0)[0],a(s*.8,0)[1],33),a(s*.8,0),.2,7) for s in(-1,1)]
    if E['NIGHT']:
        for t in(0,n//2,n):
            for s in(-1,1):p=C[t](s,1.45);E['cyl']('gloP',p,(p[0],p[1],p[2]+.42),.15,8);E['lamp']((p[0],p[1],p[2]+.2),45,'#ffb066',.3)
def shed(E,q):
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']);w,d=q['w'],q['d']
    if q['kind']=='canopy':[f.cyl('wl0',(a,b,-.5),(a,b,2.9),.1,6) for a in np.linspace(-w/2+.2,w/2-.2,max(2,int(w/4)+1)) for b in(-d/2+.2,d/2-.2)];sroof(E,f,w,d,2.9,w>d,.2,.4,q['id'],False,False)
    else:f.box('wl1',-w/2,-d/2,-1,w/2,d/2,2.5);sroof(E,f,w,d,2.5,w>d,.24,.4,q['id'],False,False)
def fogs(E,k=1.,lo=36.5,seed=2):        # 河谷里的雾，一团一团贴着水走
    R=random.Random(seed);C=E['C'];c=E['cam']
    for x in range(-440,440,9):
        y=5-.0-.33*x if x<0 else 5-.09*x;y+=R.uniform(-9,9);D=E['dc'](x,y)
        if 16<D<420:anime.puff(x+R.uniform(-4,4),y,lo+R.uniform(0,3)+abs(x)*.003,R.uniform(6,12)*(1+D/500),k*R.uniform(.22,.42),C.FOGC,False,.55)

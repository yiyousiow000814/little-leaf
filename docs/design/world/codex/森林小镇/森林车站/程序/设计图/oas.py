# 沙漠绿洲：真实大小的土城。水、影子、土墙
import math,random
from tk import *
import tk
from th import *
from bl import surf,tube,spline,lathe,ds
TAU=6.2832
EA=['#c79c6a','#d0a877','#bf9260','#d6b487','#c8a06e','#cba374']
def mats(E):
    N=E['NIGHT']
    for i,c in enumerate(EA+['#e4d3b2']):mat('ea%d'%i,c,'earth',var=.16,rough=.96)
    mat('dk','#3d2a1c' if not N else '#ffb866',var=0,em=0 if not N else 1.1);mat('dk2','#2c2018',var=0);mat('pw','#6d4a2f','brick','#5f3f28',bw=3,rh=.17,mt=.012,mc='#2f2118',rough=.85)
    for i,c in enumerate(('#4f8c96','#7a8f5a','#9a4f36','#6d4a2f')):mat('pd%d'%i,c,'brick',shade(c,.88),bw=3,rh=.17,mt=.012,mc=shade(c,.45),rough=.8)
    mat('ston','#b59b78','stone','#a88d6b',bw=.7,rh=.34,mt=.018,mc='#7d6750',rough=.9);mat('ston2','#c9b08a','stone','#bda27c',bw=.9,rh=.5,mt=.014,mc='#8f7859',rough=.85)
    mat('wt','#2f6a66' if not N else '#0c2226','wat',rough=.03,bw=1.3,rh=.10 if not N else .03);mat('wt2','#4f8f86' if not N else '#0c2226','wat',rough=.04,bw=3,rh=.35)
    mat('wtl','#3f7f80' if not N else '#0c2226','wat',rough=.06,bw=.8,rh=.25);mat('soil','#8a6444','earth',var=.2)
    mat('mat1','#b89a63','brick','#a5874f',bw=.5,rh=.05,mt=.012,mc='#7d6338');mat('mat2','#a78a58','brick','#957746',bw=.5,rh=.05,mt=.012,mc='#6d5630')
    mat('cl0','#e7d9bd',var=.08,rough=.95);mat('cl1','#d6b98c',var=.08,rough=.95);mat('cl2','#a5573a',var=.1,rough=.95);mat('cl3','#4a6f7d',var=.1,rough=.95);mat('pole','#7b5a3d',var=.14)
    mat('pt1','#5f7f45',var=.14);mat('pt2','#7a9450',var=.14);mat('pt3','#94a25c',var=.12);mat('trk','#8a6b4a','brick','#7a5c3e',bw=.22,rh=.14,mt=.03,mc='#5a4330');mat('dry','#a98d5a',var=.12);mat('dat','#a8541f',var=.1)
    mat('pom','#4f7a3f',var=.14);mat('pomr','#c2402c',var=.05);mat('rb0','#e6dcc6',var=.05);mat('rb1','#5b7686',var=.06);mat('rb2','#a86a42',var=.06);mat('rb3','#7f7a52',var=.06);mat('rb4','#8d4438',var=.06);mat('cop2','#b0703f',rough=.35,metal=.7,var=.05);mat('blt','#5f8a92','brick','#7a9a98',bw=.22,rh=.22,mt=.012,mc='#c8c4ae',rough=.35)
def mass(f,u0,v0,u1,v1,z0,z1,m,bat=.03,r=.35,seed=0,top=True,par=.5,skip=False):
    # 手抹的土墙：圆角、往里收、边不直
    R=random.Random(seed);k=5;hs=[z0,z0+1.0]+[z0+(z1-z0)*t for t in(.5,.78,.94)]+[z1];hs=sorted(set(h for h in hs if h<=z1));P=[];n=0
    cu,cv=(u0+u1)/2,(v0+v1)/2;hu,hv=(u1-u0)/2,(v1-v0)/2;ph=[R.uniform(0,6) for _ in range(4)]
    def loop(z,ins):
        o=[];a,b=hu-ins,hv-ins;rr=min(r,a*.5,b*.5)
        for q,(su,sv) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for i in range(k+1):
                t=q*math.pi/2+math.pi/2*i/k;o.append((cu+su*(a-rr)+rr*math.cos(t),cv+sv*(b-rr)+rr*math.sin(t)))
            nx=((-1,1),(-1,-1),(1,-1),(1,1))[q];p,s_=o[-1],None
            e=(cu+nx[0]*(a-rr)+rr*math.cos((q+1)*math.pi/2),cv+nx[1]*(b-rr)+rr*math.sin((q+1)*math.pi/2));L=math.hypot(e[0]-p[0],e[1]-p[1]);m_=max(2,int(2*(hu if q%2==0 else hv)/1.6))
            for i in range(1,m_):o.append((p[0]+(e[0]-p[0])*i/m_,p[1]+(e[1]-p[1])*i/m_))
        return o
    wob=lambda u,v,z:.05*math.sin(u*.9+ph[0]+z*.5)+.04*math.sin(v*1.1+ph[1]-z*.7)
    zt=lambda u,v:.09*math.sin(u*.7+ph[2])+.08*math.sin(v*.8+ph[3])
    rows=[]
    for z in hs:rows.append([(u,v,z+(zt(u,v) if z==z1 else 0)) for u,v in loop(z,bat*(z-z0)+wob(0,0,z)*.4)])
    ins=bat*(z1-z0);rows.append([(u,v,z1+.07+zt(u,v)) for u,v in loop(z1,ins+.09)]);rows.append([(u,v,z1+.06+zt(u,v)) for u,v in loop(z1,ins+.24)])
    if top:rows.append([(u,v,z1-par) for u,v in loop(z1,ins+.32)])
    W=[[f(*p) for p in q] for q in rows];n=len(W[0])
    for a,b in zip(W,W[1:]):
        for i in range(n):face(m,[a[(i+1)%n],a[i],b[i],b[(i+1)%n]][::-1] if 1 else 0,None,True)
    if top:face(m,W[-1])
def off(hd,z,bat):return hd-bat*z
def opening(f,u,z0,w,h,v,m,arch=True,depth=.28,door=None,s=1,pt=True):
    # 深深的洞口：外面一圈厚泥边，里面黑
    n=8;A=[(u+w/2,z0)]+([(u+w/2*math.cos(math.pi*i/n),z0+h-w/2*(1.15 if pt else 1)+w/2*(1.15 if pt else 1)*math.sin(math.pi*i/n)) for i in range(n+1)] if arch else [(u+w/2,z0+h),(u-w/2,z0+h)])+[(u-w/2,z0)]
    ds(f,door or 'dk',[(a,v+.03*s,b) for a,b in A][::s]);c=(u,z0+h*.45);O=[(c[0]+(a-c[0])*(1+.34/w*1.0),b if b<=z0+.01 else c[1]+(b-c[1])*(1+.3/h)) for a,b in A]
    for i in range(len(A)-1):
        p,q,p2,q2=A[i],A[i+1],O[i],O[i+1]
        for Q in([(p[0],v+.13*s,p[1]),(p2[0],v+.10*s,p2[1]),(q2[0],v+.10*s,q2[1]),(q[0],v+.13*s,q[1])],[(p2[0],v+.10*s,p2[1]),(p2[0],v-.12*s,p2[1]),(q2[0],v-.12*s,q2[1]),(q2[0],v+.10*s,q2[1])],[(p[0],v+.02*s,p[1]),(p[0],v+.13*s,p[1]),(q[0],v+.13*s,q[1]),(q[0],v+.02*s,q[1])]):ds(f,m,Q[::-s],True)
def lattice(f,u,z,w,h,v,s=1,m='pw'):
    f.box('dk',u-w/2,min(v,v+.03*s),z,u+w/2,max(v,v+.03*s),z+h)
    for i in range(int(w/.13)+1):x=u-w/2+w*i/int(w/.13);f.box(m,x-.018,min(v,v+.08*s),z,x+.018,max(v,v+.08*s),z+h)
    for j in range(int(h/.17)+1):y=z+h*j/int(h/.17);f.box(m,u-w/2-.02,min(v,v+.09*s),y-.018,u+w/2+.02,max(v,v+.09*s),y+.018)
    f.box(m,u-w/2-.09,min(v,v+.12*s),z-.1,u+w/2+.09,max(v,v+.12*s),z)
def basket(f,u,v,z,r,fill,h=.26):f.cyl('mat1',(u,v,z),(u,v,z+h),r*.8,12,r);f.cyl(fill,(u,v,z+h*.86),(u,v,z+h*1.25),r*.93,12,r*.35)
def jar(f,u,v,z,s,m='pot'):lathe(f,[(.17*s,0),(.34*s,.28*s),(.38*s,.52*s),(.3*s,.78*s),(.15*s,.95*s),(.2*s,1.05*s),(.14*s,1.04*s)],(u,v,z),16,m)
SPC=['sp1','sp2','sp3','sp4','sp5']
def house(E,q):
    w,d,x,y=q['w'],q['d'],q['x'],q['y'];R=random.Random(int(q['x0']*31+q['y0']*17));f=E['Fr'](x,y,q['a'],q['z']+.05);ok=E['ok'];near=ok(x,y,75);det=ok(x,y,150);role=q['role'];nm_=q['name'];hw,hd=w/2,d/2;s0=int(x*7+y*3)
    if role=='canopy':
        for e in(-1,1):
            for g in(-1,1):f.cyl('pole',(e*(hw-.2),g*(hd-.2),-.5),(e*(hw-.2),g*(hd-.2),2.9),.07,7)
        reed(f,-hw,-hd,hw,hd,2.95,R);return
    if role=='shed':mass(f,-hw,-hd,hw,hd,-2,2.2,'ea%d'%R.randrange(6),seed=s0);return
    if nm_=='蓝顶集会堂' and q['main']:return hall(E,q,f)
    m='ea6' if R.random()<.07 else 'ea%d'%R.choice([0,0,1,1,2,3,4,5]);bat=.032;h1=R.uniform(3.2,3.9);fl=q['fl'];sh=role=='shop'
    if q['kind']=='tower':fl=max(fl,3)
    H1=h1+R.uniform(.5,1.0);up=fl>=2 or (w*d>70 and R.random()<.4)
    mass(f,-hw,-hd,hw,hd,-3,H1,m,bat*.7,.4,s0,par=.75);V=lambda z:hd-bat*.7*(z+3)*1.0
    top=H1
    if up and w>4 and d>4:   # 二楼只占一部分，其余是屋顶平台
        k=R.choice([0,1,2]);a0,a1=(-hw+.15,hw*R.uniform(.05,.45)) if k==0 else ((-hw*R.uniform(.05,.45),hw-.15) if k==1 else (-hw+.15,hw-.15));b0,b1=(-hd+.15,hd-.12) if k<2 else (-hd+.15,hd*.25);H2=H1+R.uniform(2.3,2.9)*(max(1,fl-1));mass(f,a0,b0,a1,b1,H1-1,H2,m,bat,.35,s0+5,par=.55);top=H2
        if det:
            vv=b1-bat*(H1+.9-H1+1);c=(a0+a1)/2
            for uu in((c,) if a1-a0<4.5 else (c-(a1-a0)*.24,c+(a1-a0)*.24)):lattice(f,uu,H1+.35,.62,.95,vv,1)
            for uu in(c,):lattice(f,uu,H1+.35,.55,.85,b0+bat*1.9,-1)
            n=int((a1-a0)/.62)
            for i in range(n):u=a0+.4+(a1-a0-.8)*i/max(1,n-1);f.cyl('pole',(u,b1-.7,H2-.75),(u,b1+R.uniform(.12,.4),H2-.75),.055,6)
        if k<2 and near:   # 平台上晒枣、晾布
            cu=(a1+hw)/2 if k==0 else (a0-hw)/2;ww=(hw-a1 if k==0 else a0+hw)
            if ww>1.6:
                f.box('mat1',cu-ww*.3,-.9,H1-.7,cu+ww*.3,.7,H1-.66);[f.ball('dat',(cu+R.uniform(-.25,.25)*ww,R.uniform(-.8,.6),H1-.63),.06,.7,5) for _ in range(26)]
    if not det:return
    front=[(V(z)) for z in(0,1,2,3)];v1=V(1.2)
    if R.random()<.5 or sh:
        n=int(w/.62);zz=H1-R.uniform(1.0,1.2)
        for i in range(n):u=-hw+.55+(w-1.1)*i/max(1,n-1);f.cyl('pole',(u,V(zz)-.6,zz),(u,V(zz)+R.uniform(.12,.42),zz),.055,6)
    elif R.random()<.6 and near:  # 墙头一条三角小孔的花边
        zz=H1-.55;n=int(w/.42)
        for j in(0,1):
            for i in range(n):
                u=-hw+.5+(w-1)*(i+.5*(j%2))/n;ds(f,'dk2',[(u+.11,V(zz)+.025,zz-j*.3),(u-.11,V(zz)+.025,zz-j*.3),(u,V(zz)+.025,zz+.2-j*.3)])
    if near:
        for _ in range(0):
            u,zz,a_,b_=R.uniform(-hw+1,hw-1),R.uniform(2.9,max(3,H1-.8)),R.uniform(.4,.9),R.uniform(.2,.38);ph=R.uniform(0,6);n=11;ds(f,'ea%d'%R.randrange(6),[(u+a_*math.cos(TAU*k/n)*(1+.2*math.sin(3*k+ph)),V(zz+b_*math.sin(TAU*k/n))+.055,zz+b_*math.sin(TAU*k/n)*(1+.2*math.sin(2*k+ph))) for k in range(n)])
        if q['r2']>.55 and not (up and w>4) and w>5:
            zt=H1-.75
            for u in(-hw*.7,hw*.7):f.cyl('pole',(u,0,zt),(u,0,zt+2.0),.04,5)
            line(E,f(-hw*.7,0,zt+1.9),f(hw*.7,0,zt+1.85),R,5)
    if sh and q['main'] and R.random()<.24 and nm_ is None:   # 今天没开门，或者只是住家
        opening(f,-w*.15,0,1.7,2.4,V(1.2),m,door='pd%d'%R.choice([3,3,0,2]),arch=R.random()<.5);lattice(f,w*.25,1.6,.55,.75,V(2),1) if w>5 else 0
        if near and R.random()<.6:mass(f,w*.1,V(0)-.1,w*.1+2.0,V(0)+.55,-1,.42,m,0,.12,s0,top=True,par=.0)
        return
    if sh:
        dep=porchdep(E,q);dep=dep if R.random()<.62 else 0;hh=2.75;nb=max(2,round(w/3.0));bw=(w-.3)/nb;zf=lambda u,v:E['H'](*f(u,v,0)[:2])-f.z
        if dep>1.5:arcade(f,-hw+.1,hw-.1,V(1.5)-.1,V(1.5)+dep,H1-R.uniform(.35,.8),nb,m,s0,near,R,zf)
        # 店面：两三个大开口，木门扇推开，货从里面一直摆到廊下
        uu=[-hw+w*(i+.5)/(2 if w<9 else 3) for i in range(2 if w<9 else 3)];pd='pd%d'%R.choice([0,3,3,1,2,3])
        for k,u in enumerate(uu):
            ow=min(2.1,w/len(uu)-.9);opening(f,u,.05,ow,2.45,V(1.2),m,arch=R.random()<.6,pt=True)
            for e in(-1,1):f.box(pd,u+e*(ow/2+.3)-.28,V(1)+.06,.1,u+e*(ow/2+.3)+.28,V(1)+.17,2.05)
            if near and (R.random()<.55 or nm_):goods(E,f,u,V(1)+.15,ow,R,nm_)
        if dep<=1.5 and R.random()<.5 and q['street']:   # 自己搭的草棚
            a,b=uu[0]-1.3,uu[0]+1.3;zz=zg(E,f,uu[0],V(1)+1.8)
            for u in(a,b):f.cyl('pole',(u+R.uniform(-.1,.1),V(1)+1.8,zz-.3),(u,V(1)+1.7,2.35+R.uniform(-.1,.1)),.05,6)
            for i in range(14):
                u=a+(b-a)*i/13;Q=[(u-.08,V(1),2.95),(u+.08,V(1),2.95),(u+.08,V(1)+2.0+R.uniform(-.2,.2),2.3),(u-.08,V(1)+2.0,2.3)];ds(f,'mat1' if i%2 else 'mat2',Q);ds(f,'mat2',Q[::-1])
        if E['NIGHT']:E['lamp'](f(0,V(1)+1.2,2.2),70,'#ffb060',.25)
        return
    if q['main'] and role!='wing':
        ud=(-1 if q['r']<.5 else 1)*w*.2;opening(f,ud,.0,1.15,2.35,V(1.2),m if R.random()<.7 else 'ea6',arch=R.random()<.75,door='pd%d'%R.choice([3,3,0,3,2,1]));f.box('ston2',ud-.8,V(0),-1.5,ud+.8,V(0)+.55,.03)
        if near:
            jar(f,ud+(1.15 if ud<0 else -1.15),V(0)+.45,zg(E,f,ud,V(0)+.45),.95,R.choice(['pot','basec']))
            if R.random()<.6:mass(f,-ud-1.0,V(0)-.1,-ud+1.0,V(0)+.5,-1,.42,m,0,.12,s0,top=True,par=.0)
        for u in(-ud,-ud*2.0):
            if abs(u)<hw-.7 and R.random()<.8:lattice(f,u,1.75,.5,.7,V(2),1)
        if E['NIGHT'] and R.random()<.5:E['lamp'](f(ud,V(1)+.9,2.1),28,'#ffb060',.15)
    for e in(-1,1):   # 侧面小窗
        if R.random()<.7:
            g=E['Fr'](*f(0,0,0)[:2],q['a']-e*math.pi/2,f.z);lattice(g,R.uniform(-.2,.2)*d,R.choice([1.7,2.1]),.45,.62,hw-bat*.7*5,1)
    if q['r2']<.16 and w>5 and near:windt(f,R.uniform(-.3,.3)*w,-hd*.4,top-.6,R.uniform(2.2,3.4),m,s0)
def zg(E,f,u,v):p=f(u,v,0);return E['H'](p[0],p[1])-f.z
def windt(f,u,v,z,h,m,s):
    mass(f,u-.75,v-.75,u+.75,v+.75,z,z+h,m,.02,.12,s,par=.1)
    for a in range(4):
        c,q=round(math.cos(a*math.pi/2)),round(math.sin(a*math.pi/2))
        for j in(-1,1):
            o=j*.27;P=[((o-.13)*c-.74*q,(o-.13)*q+.74*c),((o+.13)*c-.74*q,(o+.13)*q+.74*c)];P=[(u+a_,v+b_) for a_,b_ in P];ds(f,'dk2',[(*P[1],z+h*.45),(*P[0],z+h*.45),(*P[0],z+h*.88),(*P[1],z+h*.88)])
def porchdep(E,q):
    from shapely.geometry import Point
    n=q['street'];SL=E['SL']
    if n!='香料大街':return 0
    f=E['Fr'](q['x'],q['y'],q['a'],0);d=min(SL[n].distance(Point(*f(u,q['d']/2,0)[:2])) for u in(-q['w']/2,0,q['w']/2))-E['W'][n]/2;return min(2.5,d-1.5)
def arcade(f,u0,u1,v0,v1,h,nb,m,seed,near,R,zf):
    # 店前的土拱廊：每家自己接出来，高低不同
    bw=(u1-u0)/nb;pw=.62;zg_=min(zf(u0,v1),zf(u1,v1),0)-.8
    for i in range(nb+1):
        u=u0+bw*i;u=min(max(u,u0+pw/2),u1-pw/2);mass(f,u-pw/2,v1-.55,u+pw/2,v1,zg_,h-1.0,m,.0,.1,seed+i,par=0)
    for i in range(nb):
        a=min(max(u0+bw*i,u0+pw/2),u1-pw/2)+pw/2;b=min(max(u0+bw*(i+1),u0+pw/2),u1-pw/2)-pw/2;c=(a+b)/2;r=(b-a)/2;rz=min(r,1.15);zs=h-.55-rz;n=12;A=[(c+r*math.cos(math.pi*k/n),zs+rz*math.sin(math.pi*k/n)**.85 if 0<k<n else zs) for k in range(n+1)]
        for v,s in((v1,1),(v1-.55,-1)):
            for p,q in zip(A,A[1:]):Q=[(p[0],v,p[1]),(p[0],v,h),(q[0],v,h),(q[0],v,q[1])];ds(f,m,Q[::s] if s<0 else Q)
            for uu in((a-pw,a),(b,b+pw)):
                Q=[(uu[1],v,zs-.6),(uu[0],v,zs-.6),(uu[0],v,h),(uu[1],v,h)];ds(f,m,Q if s>0 else Q[::-1])
        for p,q in zip(A,A[1:]):ds(f,m,[(p[0],v1,p[1]),(p[0],v1-.55,p[1]),(q[0],v1-.55,q[1]),(q[0],v1,q[1])][::-1],True)
    mass(f,u0-.03,v0,u1+.03,v1+.03,h-.12,h+.5,m,0,.12,seed,par=.35)
    if near:
        for i in range(int((u1-u0)/.5)):u=u0+.3+i*.5;f.cyl('pole',(u,v0,h-.2),(u,v1-.4,h-.2),.06,6)
def goods(E,f,u,v,ow,R,name):
    z=zg(E,f,u,v+.6);k=R.randrange(5) if name!='香料铺' else 0
    if k==0:
        f.box('pw',u-ow*.62,v+.25,z,u+ow*.62,v+1.0,z+.42)
        for i in range(5):basket(f,u-ow*.5+ow*.25*i,v+.62,z+.42,.21,SPC[(i+R.randrange(5))%5])
    elif k==1:
        for i in range(5):jar(f,u-ow*.55+ow*.27*i,v+.45+.35*(i%2),z,R.uniform(.55,1.0),R.choice(['pot','basec','pot','cl1']))
    elif k==2:
        for i in range(4):f.cyl(['cl2','cl3','cl1','cl0'][i],(u-ow*.5+i*.32,v+.35,z),(u-ow*.5+i*.32,v+.22,z+R.uniform(1.0,1.5)),.13,10)
        for i in range(4):f.box(['cl3','cl1','cl2','cl0'][i],u+.2,v+.2,z+.1*i,u+1.0,v+.8,z+.1*i+.09)
    elif k==3:
        f.box('pw',u-ow*.6,v+.25,z,u+ow*.6,v+.95,z+.55)
        for i in range(16):f.ball(R.choice(['org','pomr','dat','sp4']),(u+R.uniform(-.55,.55)*ow,v+R.uniform(.35,.85),z+.62),.075,1,7)
    else:
        for i in range(4):f.cyl('cop2',(u-ow*.45+i*.42,v+.5,z),(u-ow*.45+i*.42,v+.5,z+.3),.12,14,.2);
        f.box('mat1',u-ow*.6,v+.2,z+.0,u+ow*.6,v+1,z+.03)
def reed(f,u0,v0,u1,v1,z,R,gap=.2,den=.9,cloth=False):
    # 棕榈枝遮棚：一根一根，光从缝里漏下来
    n=int((u1-u0)/gap)
    for i in range(n):
        if R.random()>den:continue
        u=u0+(i+.5)*gap+R.uniform(-.03,.03);zz=z+R.uniform(-.02,.05);a,b=v0-R.uniform(-.1,.45),v1+R.uniform(-.1,.45);w=R.uniform(.045,.085);q=[(u-w,a,zz),(u+w,a,zz),(u+w,b,zz+R.uniform(-.05,.05)),(u-w,b,zz)];ds(f,'mat1' if i%3 else 'mat2',q);ds(f,'mat2',[(p[0],p[1],p[2]-.025) for p in q][::-1])
def hall(E,q,f):
    # 蓝顶集会堂：厚土墙的院子，圆顶不大，釉砖只贴在顶上
    w,d=q['w']/2,q['d']/2;m='ea6';mass(f,-w,-d,w,d,-4,5.4,m,.03,.5,3,par=.6);r=min(w,d)*.5
    for e in(-1,1):
        for g in(-1,1):mass(f,e*(w-.6)-.7,g*(d-.6)-.7,e*(w-.6)+.7,g*(d-.6)+.7,-4,6.6,m,.03,.3,9+e+g,par=.1)
    f.cyl(m,(0,0,5),(0,0,6.9),r*1.06,36);f.cyl('blt',(0,0,6.6),(0,0,6.95),r*1.09,36)
    lathe(f,[(r*1.04*math.cos(t)**.85,6.95+r*1.12*math.sin(t)) for t in[i*math.pi/2/14 for i in range(14)]]+[(.001,6.95+r*1.13)],(0,0,0),44,'blt');f.cyl('cop2',(0,0,6.9+r*1.1),(0,0,8.0+r*1.1),.05,6,.02)
    for k in range(8):a=k*TAU/8;f.box('dk',r*1.07*math.cos(a)-.12,r*1.07*math.sin(a)-.12,5.7,r*1.07*math.cos(a)+.12,r*1.07*math.sin(a)+.12,6.4)
    for a in range(4):
        dd,ww=(d,w) if a%2==0 else (w,d);g=E['Fr'](*f(0,0,0)[:2],q['a']+a*math.pi/2,f.z);v=dd-.03*5
        for u in(-ww*.52,0,ww*.52):opening(g,u,0,1.5 if u==0 else 1.05,3.3 if u==0 else 2.4,v,m)
        for i in range(int(ww*2/.7)):u=-ww+.9+i*.7;g.cyl('pole',(u,dd-.7,4.3),(u,dd+.25,4.3),.06,6) if u<ww-.8 else 0
def palm(E,x,y,z,s):
    R=random.Random(int(x*13+y*7));h=R.uniform(5.2,8.2)*s;b=R.uniform(0,6);lean=R.uniform(.2,1.1);near=E['ok'](x,y,60);N=6
    P=[(x+math.cos(b)*lean*(i/N)**1.8,y+math.sin(b)*lean*(i/N)**1.8,z-.3+(h+.3)*i/N) for i in range(N+1)]
    for i in range(N):cyl('trk',P[i],P[i+1],(.27-.02*i)*s**.5,9,(.25-.02*i)*s**.5)
    t=P[-1];n=22 if near else 13
    for i in range(n):
        a=b+i*2.39996;up=1-(i/n);L=R.uniform(2.5,3.1)*s;e0=1.25*up-.25;m='pt1' if i%3==0 else ('pt2' if i%3==1 else 'pt3')
        if i>n-3:m='dry'
        K=7;C=[];x_,z_=0,0;an=e0+.2
        for j in range(K+1):C.append((t[0]+math.cos(a)*x_,t[1]+math.sin(a)*x_,t[2]+z_));x_+=L/K*math.cos(an);z_+=L/K*math.sin(an);an-=.27+.05*(1-up)
        sx,sy=-math.sin(a),math.cos(a)
        if not near:
            for j in range(K):
                w0,w1=[.5*s*math.sin(math.pi*min(.97,(q+.7)/(K+.8)))**.7 for q in(j,j+1)]
                for e in(-1,1):Q=[C[j],(C[j][0]+e*sx*w0,C[j][1]+e*sy*w0,C[j][2]-.4*w0),(C[j+1][0]+e*sx*w1,C[j+1][1]+e*sy*w1,C[j+1][2]-.4*w1),C[j+1]];face(m,Q)
            continue
        for j in range(K):
            p,q=C[j],C[j+1]
            for k in range(3):
                tt=(j+k/3)/K
                if tt<.12:continue
                g=[p[i_]+(q[i_]-p[i_])*k/3 for i_ in range(3)];dr=[(q[i_]-p[i_])/(L/K) for i_ in range(3)];ln=.62*s*math.sin(math.pi*min(.95,tt*.86+.12))**.6;wd=.045*s+.02
                for e in(-1,1):
                    T=(g[0]+(sx*e*.8+dr[0]*.6)*ln,g[1]+(sy*e*.8+dr[1]*.6)*ln,g[2]+dr[2]*.6*ln-.28*ln);face(m,[(g[0]-dr[0]*wd,g[1]-dr[1]*wd,g[2]-dr[2]*wd),(g[0]+dr[0]*wd*1.6,g[1]+dr[1]*wd*1.6,g[2]+dr[2]*wd*1.6),T])
        cyl('dry',C[0],C[2],.03*s,4,.015,False)
    if near:
        for i in range(4):
            a=b+i*1.6;p=(t[0]+.45*math.cos(a)*s,t[1]+.45*math.sin(a)*s,t[2]-.75*s)
            for _ in range(14):ball('dat',(p[0]+R.uniform(-.14,.14),p[1]+R.uniform(-.14,.14),p[2]+R.uniform(-.3,.25)),.05,1.3,5)
def leafs(m,p,s,R):
    for _ in range(3):
        a,b=R.uniform(0,6.28),R.uniform(-.7,.9);d=(math.cos(a)*math.cos(b)*s,math.sin(a)*math.cos(b)*s,math.sin(b)*s);w=(-math.sin(a)*s*.42,math.cos(a)*s*.42,0);q=[(p[0],p[1],p[2]),(p[0]+d[0]*.5+w[0],p[1]+d[1]*.5+w[1],p[2]+d[2]*.6),(p[0]+d[0],p[1]+d[1],p[2]+d[2]*.8),(p[0]+d[0]*.5-w[0],p[1]+d[1]*.5-w[1],p[2]+d[2]*.6)];face(m,q)
def tuft(m,p,s,R):
    n=9
    for i in range(n):
        a=i*TAU/n+R.uniform(-.3,.3);l=s*R.uniform(.7,1.1);c,q=math.cos(a),math.sin(a);w=.16*s;mid=(p[0]+c*l*.45,p[1]+q*l*.45,p[2]+l*.75);tip=(p[0]+c*l*.95,p[1]+q*l*.95,p[2]+l*.6)
        face(m,[p,(mid[0]-q*w,mid[1]+c*w,mid[2]),tip,(mid[0]+q*w,mid[1]-c*w,mid[2])])
def lake(E):
    from shapely.geometry import Point
    import numpy as np
    for g,p in E['R']['水面']:
        for q in getattr(g,"geoms",[g]):
            q=q.buffer(.9)
            if q.area<3000 or q.area>60000:continue
            P=[(a-E['OX'],b-E['OY']) for a,b,*_ in q.simplify(.4).exterior.coords][:-1];c=q.centroid
            if not E['ok'](c.x-E['OX'],c.y-E['OY'],420):continue
            x0,y0,x1,y1=q.bounds;s=5
            from shapely.geometry import box
            for i in range(int((x1-x0)/s)+1):
                for j in range(int((y1-y0)/s)+1):
                    b=box(x0+i*s,y0+j*s,x0+i*s+s,y0+j*s+s)
                    if not q.intersects(b):continue
                    b=b.intersection(q) if not q.contains(b) else b
                    for k in getattr(b,'geoms',[b]):
                        if k.geom_type=='Polygon' and k.area>.05:
                            C=list(k.exterior.coords)[:-1];C=C if k.exterior.is_ccw else C[::-1];face('wtl',[(a-E['OX'],d-E['OY'],E['H'](a-E['OX'],d-E['OY'])+.09) for a,d in C],None,True)
def shrub(E,x,y,z,s,R,fr=None):
    # 石榴、橄榄：有枝干，叶子一小团一小团
    for k in range(3):a=R.uniform(0,6);cyl('trunk',(x,y,z-.1),(x+.35*s*math.cos(a),y+.35*s*math.sin(a),z+1.2*s),.05*s,5,.03*s)
    for k in range(150):
        a,b=R.uniform(0,6.28),R.uniform(0,1);r=.85*s*b**.5;zz=z+(1.0+R.uniform(0,1.0)*(1-.5*b))*s;leafs(R.choice(['pom','pt1','pt2']),(x+r*math.cos(a),y+r*math.sin(a),zz),.2*s,R)
        if fr and k%14==0:ball(fr,(x+r*1.1*math.cos(a),y+r*1.1*math.sin(a),zz-.2*s),.07,1,7)
def moon(E,cam,tgt,el,daz=0,r=16):
    a=math.atan2(tgt[1]-cam[1],tgt[0]-cam[0])+daz;D=900;e=math.radians(el);mat('moon','#fff3d2',var=0,em=9);z=E['H'](cam[0],cam[1])+cam[2];ball('moon',(cam[0]+D*math.cos(e)*math.cos(a),cam[1]+D*math.cos(e)*math.sin(a),z+D*math.sin(e)),r,1,28)
def folk(E,x,y,a,c='rb0',scarf=None,h=1,sit=False,carry=None):
    # 长袍和头巾
    z=E['H'](x,y)+(0 if not isinstance(h,tuple) else h[1]);h=h if not isinstance(h,tuple) else h[0];f=E['Fr'](x,y,a,z);k=h
    H_=.62 if sit else 1
    lathe(f,[(.27*k,0),(.25*k,.35*k*H_),(.2*k,.85*k*H_),(.2*k,1.12*k*H_),(.09*k,1.3*k*H_)],(0,0,0),12,c);z0=1.3*k*H_;f.ball(random.choice(['sk1','sk2','sk3']),(0,.02,z0+.17*k),.17*k,1.05,12)
    sc=scarf or 'cl0';f.ball(sc,(0,-.04*k,z0+.21*k),.19*k,.95,12);f.cyl(sc,(0,-.05*k,z0-.05*k),(0,-.05*k,z0+.13*k),.2*k,12,.19*k)
    for e in(-1,1):
        b=(e*.24*k,.1*k,z0-.55*k*H_) if carry!='head' or e<0 else (e*.16*k,.05*k,z0+.42*k);f.cyl(c,(e*.17*k,0,z0-.12*k),b,.065*k,7,.05*k)
        f.cyl(sc,(e*.12*k,-.02,z0+.36*k),(e*.15*k,-.02,z0+.55*k),.05*k,6,.01)
    if carry=='head':jar(f,0,0,z0+.38*k,.5)
    elif carry=='jar':jar(f,.33*k,.18*k,z0-.72*k,.42)
class SF:   # 缩放过的坐标，给骆驼用
    pass
def camel(E,x,y,a,s=.235,rug=True):
    import bl;Fr=E['Fr']
    class F_(Fr):
        def __call__(q,u,v,z):return Fr.__call__(q,u*s,v*s,z*s)
        def cyl(q,m,p,r_,r,n=10,r2=None,cap=True):cyl(m,q(*p),q(*r_),r*s,n,None if r2 is None else r2*s,cap)
        def ball(q,m,p,r,sq=1,n=10):ball(m,q(*p),r*s,sq,n)
    f=F_(x,y,a,E['H'](x,y));tb=bl.tube
    if not rug:f.plain=('cl1','rb2','cl1','cl1')
    def t2(m,P,r,n=8,**k):return tb(m,P,[v*s for v in r] if hasattr(r,'__len__') else r*s,n,**k)
    bl.tube=t2
    try:bl.camelbig(E,None,0,f=f,w=2.6)
    finally:bl.tube=tb
def quad_strip(m,A,B,z,E,dz=0):
    for i in range(len(A)-1):face(m,[(*A[i],z(A[i])+dz),(*A[i+1],z(A[i+1])+dz),(*B[i+1],z(B[i+1])+dz),(*B[i],z(B[i])+dz)][::-1],None,True)
def channel(E,P,w=.55,near=80,slab=6.5):
    # 小水渠：两边石头，水贴着地往低处流
    from shapely.geometry import LineString
    L=LineString(P);n=int(L.length/1.2);H=E['H']
    C=[]
    for i in range(n+1):
        t=L.length*i/n;a,b=L.interpolate(max(0,t-.6)),L.interpolate(min(L.length,t+.6));l=math.hypot(b.x-a.x,b.y-a.y);c=L.interpolate(t);C.append((c.x,c.y,-(b.y-a.y)/l,(b.x-a.x)/l))
    for i in range(n):
        if not E['ok'](C[i][0],C[i][1],near):continue
        p,q=C[i],C[i+1];zp,zq=H(p[0],p[1]),H(q[0],q[1]);o=lambda c,k,z:(c[0]+c[2]*k,c[1]+c[3]*k,z)
        def st(m,k0,k1,h):
            Q=[o(p,k0,zp+h),o(p,k1,zp+h),o(q,k1,zq+h),o(q,k0,zq+h)];face(m,Q[::-1] if k0<k1 else Q)
        st('wt2',-w/2,w/2,.05)
        for e in(-1,1):
            a,b=e*w/2,e*(w/2+.24);st('ston2',min(a,b),max(a,b),.15)
            for k,s in((a,-e),(b,e)):Q=[o(p,k,zp-.3),o(q,k,zq-.3),o(q,k,zq+.15),o(p,k,zp+.15)];face('ston2',Q if s<0 else Q[::-1]);face('ston2',Q[::-1] if s<0 else Q)
        if i%int(slab/1.2)==3:
            f=E['Fr'](p[0],p[1],math.atan2(q[1]-p[1],q[0]-p[0]),max(zp,zq));f.box('ston',-.1,-w/2-.3,.1,1.0,w/2+.3,.24)
    return C
def basin(E,x,y,s=1.25,tree=None,R=random):
    f=E['Fr'](x,y,0,E['H'](x,y))
    for a in range(4):g=E['Fr'](x,y,a*math.pi/2,f.z);g.box('ston2',-s/2+.1,s/2-.1,-.3,s/2+.12,s/2+.12,.2)
    f.box('basec',-s/2,-s/2,-.3,s/2,s/2,.1)
    if tree:tree(E,x,y,f.z+.05,1)
def oldwell(E,x,y,R0=5.0,step=6,a0=-.75):
    # 老井：不圆，石边磨歪了，只有一边有踏步能走下去，另一边是直的石壁
    f=E['Fr'](x,y,0,E['H'](x,y))
    if not E['NEAR']:
        for a,m,h in((R0+1.3,'ston2',.4),(R0-1.2,'wt',.5)):f.cyl(m,(0,0,-2),(0,0,h),a,26)
        return f,-1.9,None
    N=56;rb=lambda a:R0*(1+.07*math.sin(2*a+1)+.035*math.sin(3*a+.4)+.012*math.sin(9*a));K=lambda a:max(0,min(1,(math.cos(a-a0)+.25)*1.5))**.8
    rows=[];z=.1
    rows.append((lambda a:rb(a)+1.35+.25*math.sin(4*a+2),-.7,'ston'));rows.append((lambda a:rb(a)+1.35+.25*math.sin(4*a+2),.07,'ston'));rows.append((lambda a:rb(a),.12,'ston2'))
    for i in range(step):
        z-=.34;rows.append((lambda a,i=i:rb(a)-.03*i-.5*i*K(a),z,'ston'));rows.append((lambda a,i=i:rb(a)-.03*(i+1)-.5*(i+1)*K(a),z-.02,'ston2'))
    rows.append((lambda a,i=step:rb(a)-.03*i-.5*i*K(a),z-1.3,'ston'))
    P=[[f(r(TAU*i/N)*math.cos(TAU*i/N),r(TAU*i/N)*math.sin(TAU*i/N),h+.03*math.sin(i*1.3+k)) for i in range(N)] for k,(r,h,m) in enumerate(rows)]
    for k in range(len(P)-1):
        for i in range(N):face(rows[k+1][2],[P[k][i],P[k][(i+1)%N],P[k+1][(i+1)%N],P[k+1][i]])
    r=rows[-1][0];wl=z+.1;face('wt',[f((r(TAU*i/N)+.05)*math.cos(TAU*i/N),(r(TAU*i/N)+.05)*math.sin(TAU*i/N),wl) for i in range(N)])
    return f,wl,lambda d,a:(rb(a)-.03*d-.5*d*K(a)-.25,.10-.34*d)
def smallwell(E,x,y):
    f=E['Fr'](x,y,.4,E['H'](x,y));lathe(f,[(1.25,-.6),(1.2,.62),(1.12,.7),(.82,.68),(.8,.1),(.8,-1)],(0,0,0),26,lambda i,j:'ston' if (i+j)%7 else 'ston2')
    for e in(-1,1):f.cyl('pole',(e*1.25,.05*e,-.3),(e*.95,0,2.3),.075,7)
    f.cyl('pole',(-1.25,0,2.15),(1.3,.05,2.22),.07,7);f.cyl('wood',(-.13,0,2.17),(.13,0,2.17),.2,12);f.cyl('rope',(0,.18,2.1),(.1,.35,.85),.018,5);f.cyl('pole',(.1,.4,.68),(.1,.4,.95),.13,10,.16)
def oldtrough(E,x,y,a,l,w,m='ston',leak=None,R=random):
    f=E['Fr'](x,y,a,E['H'](x,y));h=.5
    for q in((-l/2,-w/2,l/2,-w/2+.2),(-l/2,w/2-.2,l/2,w/2),(-l/2,-w/2+.2,-l/2+.2,w/2-.2),(l/2-.2,-w/2+.2,l/2,w/2-.2)):f.box(m,q[0],q[1],-.6,q[2],q[3],h)
    f.box('wt',-l/2+.2,-w/2+.2,-.3,l/2-.2,w/2-.2,h-.12)
    for _ in range(int(l*7)):
        u,v=R.uniform(-l/2-.5,l/2+.5),R.choice([-1,1])*(w/2+R.uniform(.05,.6));p=f(u,v,0);tuft(R.choice(['pt1','pt2','pt3']),(p[0],p[1],E['H'](p[0],p[1])),R.uniform(.15,.32),R)
def line(E,p,q,R,n=6,z0=0):
    # 晾衣绳：高低不齐，衣服有大有小
    rp_=rope('rope',p,q,.18,.012,n*2);d=math.atan2(q[1]-p[1],q[0]-p[0])
    for i in range(1,n*2-1,2):
        if R.random()<.2:continue
        c=rp_[i];w,h=R.uniform(.3,.6),R.uniform(.5,1.15);m=R.choice(['cl0','cl0','cl1','rb0','rb1','rb2','cl3']);f=E['Fr'](c[0],c[1],d,c[2])
        for k in range(3):
            g=lambda j,v:(-w/2+w*j/3,.05*math.sin(j*2+i)*v,-h*v);Q=[g(k,0),g(k+1,0),g(k+1,1),g(k,1)];ds(f,m,Q);ds(f,m,Q[::-1])
def goat(E,x,y,a,R):
    f=E['Fr'](x,y,a,E['H'](x,y));m=R.choice(['cl0','pw','trunk']);lathe(f,[(.02,-.42),(.17,-.36),(.2,0),(.18,.3),(.03,.42)],(0,0,.55),10,m,ax='u') if 0 else [f.ball(m,(u,0,.56),r,.9,9) for u,r in((-.25,.19),(0,.2),(.24,.18))]
    [f.cyl(m,(u,v,0),(u,v,.5),.035,5) for u in(-.27,.27) for v in(-.09,.09)];f.cyl(m,(.32,0,.62),(.5,0,.86),.08,7);f.ball(m,(.56,0,.88),.1,.85,8);[f.cyl('dry',(.52,e*.05,.95),(.42,e*.08,1.12),.018,4) for e in(-1,1)]
def yards(E,R):
    # 院墙：照地图上每家院子的边，留口给门和车
    from shapely.geometry import Point,LineString
    from shapely.affinity import translate
    from shapely.ops import unary_union
    ox,oy=E['OX'],E['OY'];B=[g for g,p in E['R']['房子']];near=E['ok'];RD=[g for g,p in E['R']['道路']]
    for g,p in E['R']['地块']:
        if p['kind']!='court_d' or not 85<g.area<360 or g.geom_type!='Polygon':continue
        c=g.centroid;x,y=c.x-ox,c.y-oy
        if not near(x,y,95) or R.random()<.12:continue
        q=g.simplify(.6);ln=q.exterior;hb=[b for b in B if b.distance(g)<6];hu=unary_union(hb).buffer(.5) if hb else None;rd=min(RD,key=lambda r:r.distance(g));k=ln.interpolate(ln.project(rd.interpolate(rd.project(Point(c.x,c.y)))));skip=k.buffer(2.0)
        big=unary_union([l.buffer(E['W'][n]/2+6.2) for n,l in E['SL'].items() if n!='住家巷']) if 'BIGR' not in E else E['BIGR'];E['BIGR']=big
        rem=ln.difference(skip).difference(translate(big,ox,oy));rem=rem.difference(hu) if hu else rem;h=R.uniform(1.35,2.1);m='ea%d'%R.randrange(6)
        for s in getattr(rem,'geoms',[rem]):
            C=list(s.coords)
            for (a,b),(a2,b2) in zip(C,C[1:]):
                l=math.hypot(a2-a,b2-b)
                if l<1:continue
                n=max(1,int(l/3.2));an=math.atan2(b2-b,a2-a)
                for i in range(n):
                    px,py=a+(a2-a)*(i+.5)/n-ox,b+(b2-b)*(i+.5)/n-oy;hh=h+.12*math.sin(i*1.9+a);mass(E['Fr'](px,py,an,E['H'](px,py)),-l/n/2-.1,-.17,l/n/2+.1,.17,-1.2,hh,m,.02,.12,int(px*7+py*3),par=.0)
        if R.random()<.5:
            u,v=x+R.uniform(-2,2),y+R.uniform(-2,2)
            if not any(b.distance(Point(u+ox,v+oy))<1.6 for b in hb) and not any(r.distance(Point(u+ox,v+oy))<4 for r in RD):
                if R.random()<.35:palm(E,u,v,E['H'](u,v),.8)
                else:shrub(E,u,v,E['H'](u,v),R.uniform(1.4,2.1),R,'pomr' if R.random()<.5 else None)
def well(E,x,y,R0=7.2,step=6):
    # 满月井：踏步一圈一圈下到水边
    f=E['Fr'](x,y,0,E['H'](x,y))
    if not E['NEAR']:
        for a,m,h in((R0+1.7,'ston2',.5),(R0-.6,'ston',.55),(R0-2.6,'wt',.6)):f.cyl(m,(0,0,-2),(0,0,h),a,40)
        return f,4,0,[]
    N=64;r=R0;z=.12;rows=[(R0+1.7,-.6),(R0+1.7,.12),(R0,.12)]
    for i in range(step):z-=.36;rows+=[(r,z)];r-=.52;rows+=[(r,z)]
    rows+=[(r,z-1.2)]
    P=[[f(a*math.cos(TAU*i/N),a*math.sin(TAU*i/N),b) for i in range(N)] for a,b in rows]
    for k,(A,B) in enumerate(zip(P,P[1:])):
        for i in range(N):face('ston2' if k%2==1 else 'ston',[A[i],A[(i+1)%N],B[(i+1)%N],B[i]][::1],None)
    wl=z+.12;face('wt',[f((r+.02)*math.cos(TAU*i/N),(r+.02)*math.sin(TAU*i/N),wl) for i in range(N)]);return f,r,wl,rows
def trough(E,x,y,r0,a0,a1,wd=1.5,h=.5,zc=None):
    # 新月槽：一弯浅水，给骆驼和羊喝
    z=zc if zc is not None else E['H'](x,y);f=E['Fr'](x,y,0,z);N=36
    def pt(i,k):t=i/N;a=a0+(a1-a0)*t;w=wd*math.sin(math.pi*min(1,max(0,t)))**.6+.12;return (r0+k*w)*math.cos(a),(r0+k*w)*math.sin(a)
    for i in range(N):
        for k0,k1,zz,m in((-.02,1.02,h-.09,'wt'),):face(m,[f(*pt(i,k0),zz),f(*pt(i+1,k0),zz),f(*pt(i+1,k1),zz),f(*pt(i,k1),zz)][::-1])
        for e,k in((-1,0),(1,1)):
            def q(i,o):a=a0+(a1-a0)*i/N;p=pt(i,k);return p[0]+o*math.cos(a),p[1]+o*math.sin(a)
            o0,o1=(-.34,0) if e<0 else (0,.34);T=[f(*q(i,o0),h),f(*q(i+1,o0),h),f(*q(i+1,o1),h),f(*q(i,o1),h)];face('ston2',T[::-1])
            for oo in(o0,o1):Q=[f(*q(i,oo),-1),f(*q(i+1,oo),-1),f(*q(i+1,oo),h),f(*q(i,oo),h)];face('ston',Q);face('ston',Q[::-1])

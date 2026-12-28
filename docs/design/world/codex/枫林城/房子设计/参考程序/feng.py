# 枫林城的房子：深屋子中间暗，看不清线的颜色，所以屋脊中间抬起一段纸窗，叫天光脊
import math,random,fang,anime
from fang import face_,B,box as bx
NOREN=['nor0','nor0','nor1','nor2','nor3','nor4']
def ridge(f,ru,a,b,z,m='w9',h=.22,t=.16):      # 屋脊上压一道白灰
    f.box(m,-b if ru else -t,-t if ru else -b,z-.12,b if ru else t,t if ru else b,z+h)
def roof(f,m,w,d,z,ru,p,eave=.55,rake=.35,line=True,th=.16):
    S=dict(fang.S0,pitch=p,eave=eave,rake=rake,th=th,trim='woodd',fascia='tilee',soffit='woodd',gable='pl0');rz=fang.roof(f,S,m,w,d,z,ru,'gable',f._wm);
    if line:ridge(f,ru,0,(w if ru else d)/2+rake+.04,rz+th)
    return rz+th
def slat(f,P,t0,t1,z0,z1,g=.17,m='woodd',o=.1,back='gls0'):
    B(f,P,back,t0,.0,z0,t1,.03,z1);n=max(2,int((t1-t0)/g))
    for i in range(n+1):t=t0+(t1-t0)*i/n;B(f,P,m,t-.03,.03,z0,t+.03,o,z1)
    for z in(z0,z1):B(f,P,m,t0-.05,.02,z-.06,t1+.05,o+.02,z+.06)
def light(f,ru,L,z,NI,near,R,big=1,c=0):          # 天光脊
    a=.95*big;h=1.15*big;g='glsN' if NI else 'gls1';M=(lambda s,l:(l,s)) if ru else (lambda s,l:(s,l))
    def b(m,s0,l0,z0,s1,l1,z1):p,q=M(s0,l0+c),M(s1,l1+c);bx(f,m,p[0],p[1],z0,q[0],q[1],z1)
    b(g,-a,-L,z-1.0,a,L,z+h);n=max(3,round(2*L/.9))
    for i in range(n+1):
        l=-L+2*L*i/n
        if near:b('woodd',-a-.05,l-.05,z-.7,a+.05,l+.05,z+h)
    b('woodd',-a-.07,-L-.07,z+h-.1,a+.07,L+.07,z+h);b('woodd',-a-.07,-L-.07,z-.75,a+.07,L+.07,z-.55)
    if near:b('woodd',-a-.05,-L-.03,z+.32*h,a+.05,L+.03,z+.32*h+.06)
    if near and R.random()<.12:u=-L+2*L*(int(n*.4)+.5)/n;b(NOREN[R.randrange(6)],-a-.03,u-L/n+.05,z-.5,a+.03,u+L/n-.05,z+h-.12)      # 纸破了，先拿染坏的布补上
    f2=f if not c else f.__class__(*f(*M(0,c),0)[:2],f.a,f.z) if hasattr(f,'a') else f
    k=.62;y=L+.45
    for e in(-1,1):
        q=[M(e*(a+.5),-y+c)+(z+h-.5*k+.1,),M(e*(a+.5),y+c)+(z+h-.5*k+.1,),M(0,y+c)+(z+h+a*k+.1,),M(0,-y+c)+(z+h+a*k+.1,)];
        f.quad('tile1',q);f.quad('tile1',q[::-1]);lo=[(u,v,w-.12) for u,v,w in q];f.quad('woodd',lo);f.quad('woodd',lo[::-1])
    for e in(-1,1):q=[M(-a,e*L+c)+(z+h,),M(a,e*L+c)+(z+h,),M(0,e*L+c)+(z+h+a*k,)];f.quad(f._wm,q);f.quad(f._wm,q[::-1])
    b('w9',-.12,-y,z+h+a*k+.02,.12,y,z+h+a*k+.3)
def machiya(E,q,style):
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.05);w,d=q['w'],q['d'];hw,hd=w/2,d/2;R=random.Random(int(q['x0']*31+q['y0']*17));NI=E['NIGHT'];D=E['dc'](q['x'],q['y']);near=D<62;mid=D<150
    f._wm=R.choice(['pl0','pl0','pl0','pl1','pl1','pl2']);tl=R.choice(['tile0','tile0','tile1','tile2'])
    if q['role']=='wing' or not q['main']:
        f.box(f._wm,-hw,-hd,-3,hw,hd,2.7);roof(f,tl,w,d,2.7,q['ru'],.34,.35,.25,mid);return
    old=q['id'] in OLD
    k=R.random() if not old else .5;h=3.5 if k<.18 else 4.75 if k<.72 else 5.7;front=old or R.random()<style.get('front',.2);ru=not front;p=.36 if front else .33
    if d<9 and front:p=.4
    f.box('st',-hw-.04,-hd-.04,-4,hw+.04,hd+.04,.28);f.box(f._wm,-hw,-hd,.28,hw,hd,h);rz=roof(f,tl,w,d,h,ru,p,.5,.4,D<260)
    if R.random()<style.get('light',.35) and d>9:
        L=(d*R.uniform(.17,.27) if front else w*.3);light(f,ru,L,rz-.25,NI and R.random()<.8,mid,R,1.0 if w>6.4 else .85)
    for s in'lr':
        if mid:P=face_(f,s,hw,hd);[B(f,P,'woodd',t-.07,0,.28,t+.07,.05,h) for t in(-hd+.1,-hd*.33,hd*.33,hd-.1)];B(f,P,'woodd',-hd,0,2.8,hd,.05,2.95);B(f,P,'brown',-hd,0,.28,hd,.04,1.45);B(f,P,'woodd',-hd,0,1.42,hd,.06,1.5);[(B(f,P,'glsN' if NI and (i*7+q['id'])%3==0 else 'gls0',t-.5,0,z,t+.5,.04,z+.8),[B(f,P,'woodd',t+u-.03,.0,z-.05,t+u+.03,.08,z+.85) for u in(-.5,-.17,.17,.5)]) for i,(t,z) in enumerate(((-hd*.6,1.75),(hd*.55,1.75),(0,3.45))) if z<h-1 and (q['id']+i)%2]
    if D<300:riverback(E,f,q,hw,hd,h,R,NI,mid,rz)
    P=face_(f,'f',hw,hd)
    if not mid:
        if D<950:B(f,P,'woodd',-hw*.92,0,.3,hw*.92,.06,2.5);B(f,P,'glsN' if NI and R.random()<.6 else 'gls0',-hw*.7,.05,.8,hw*.1,.09,2.3)
        if h>4 and D<950:B(f,P,'glsN' if NI and R.random()<.35 else 'gls0',-hw*.6,0,h-1.35,hw*.6,.05,h-.6)
        return
    g='glsN' if NI and R.random()<.75 else 'gls0';e=R.choice([-1,1]);dw=min(1.9,w*.27);dc=e*(hw-.35-dw/2)
    # 一楼：木格、入口、布帘
    l0,l1=sorted((-e*(hw-.25),dc-e*(dw/2+.18)));kind=R.random()
    if kind<.7 or q['role']!='shop':slat(f,P,l0,l1,.75,2.45,.17 if near else .4,back=g);B(f,P,'wood',l0,.0,.3,l1,.09,.72)
    else:
        B(f,P,g,l0,-.0,.5,l1,.03,2.45)
        for i in range(int((l1-l0)/.9)+1):t=l0+(l1-l0)*i/int((l1-l0)/.9);B(f,P,'woodd',t-.05,.02,.3,t+.05,.12,2.5)
        B(f,P,'wood',l0,.0,.3,l1,.75,.72)
        for i in range(int((l1-l0)/.42)):t=l0+.25+i*.42;f.ball(R.choice(NOREN+['fl0','org']),(P(t,.42)[0],P(t,.42)[1],.84),.15,.9,8)
    shop=q['role']=='shop' or R.random()<.35
    if shop:B(f,P,g if NI else 'dark',dc-dw/2,.0,.05,dc+dw/2,.03,2.35)
    else:slat(f,P,dc-dw/2+.08,dc+dw/2-.08,.9,2.3,.2 if near else .4,m='wood',back=g);B(f,P,'wood',dc-dw/2,.0,.05,dc+dw/2,.07,.9)
    for t in(dc-dw/2,dc+dw/2):B(f,P,'woodd',t-.08,0,0,t+.08,.14,2.6)
    if shop:
        c=R.choice(NOREN);n=3
        for i in range(n):t=dc-dw/2+.08+(dw-.16)*i/n;B(f,P,c,t+.02,.16,1.05 if i%2 else 1.12,t+(dw-.16)/n-.02,.18,2.35)
    # 腰檐
    if old and mid:            # 住了很久的屋子：檐角往下沉，用两根木棍撑着；山坡上换过一片新瓦，颜色对不上
        for e_ in(-.92,-.55):f.cyl('grey',(hw*e_-.35,hd+1.9,0),(hw*e_,hd+.95,2.55),.075,7)
        for e_ in(-1,1):
            for x0_,x1_,v0,v1 in((.35,.62,-hd*.1,hd*.35),(.62,.8,hd*.1,hd*.35)):f.quad('tileN',[(e_*hw*x0_,v0,h+(1-x0_)*hw*2*p+.2),(e_*hw*x1_,v0,h+(1-x1_)*hw*2*p+.2),(e_*hw*x1_,v1,h+(1-x1_)*hw*2*p+.2),(e_*hw*x0_,v1,h+(1-x0_)*hw*2*p+.2)])
    y=1.15;z=2.62;a=[(-hw-.12,hd-.02,z+.55),(hw+.12,hd-.02,z+.55),(hw+.12,hd+y,z),(-hw-.12,hd+y,z)];f.quad(tl,a[::-1]);f.quad(tl,a);lo=[(u,v,c-.1) for u,v,c in a];f.quad('woodd',lo);f.quad('woodd',lo[::-1]);f.box('tilee',-hw-.12,hd+y-.04,z-.12,hw+.12,hd+y+.02,z+.05)
    for t in(-hw*.8,0,hw*.8):f.cyl('woodd',(t,hd,2.1),(t,hd+y*.8,z+.0),.045,5)
    if near:
        for u in __import__('numpy').arange(-hw,hw+.1,.32):f.cyl('tilee',(u,hd,z+.56),(u,hd+y,z+.02),.05,5)
    if style.get('lantern',.5)>R.random():
        u=dc-e*(dw/2+.32);f.cyl('gloW' if NI else 'paper',(u,hd+.55,1.85),(u,hd+.55,2.35),.17,12);f.cyl('woodd',(u,hd+.55,2.35),(u,hd+.55,2.6),.02,4);[f.cyl('woodd',(u,hd+.55,v),(u,hd+.55,v+.04),.18,12) for v in(1.83,2.33)]
        if NI and near:E['lamp'](f(u,hd+.95,2.0),46,'#ffb35c',.3)
    # 楼上：长条木格窗，或者晾线廊
    if h>4:
        z0,z1=3.42,min(h-.35,4.75)
        if R.random()<style.get('loft',.2) and h>4.5:      # 晾线廊：一把把染好的线挂在檐下吹干
            B(f,P,'dark',-hw+.4,-.0,3.25,hw-.4,.03,h-.15);f.box('woodd',-hw+.2,hd,3.2,hw-.2,hd+.8,3.32)
            for u in(-hw+.25,0,hw-.25):f.box('woodd',u-.05,hd+.7,3.2,u+.05,hd+.8,h)
            f.box('woodd',-hw+.2,hd+.72,4.05,hw-.2,hd+.78,4.13);f.box('woodd',-hw+.2,hd+.45,h-.32,hw-.2,hd+.53,h-.25);n=int((w-.8)/.3);c0=R.randrange(6)
            for i in range(n):
                if R.random()<.12:continue
                u=-hw+.5+i*(w-1)/n;f.cyl('th%d'%((c0+i*6//n)%6),(u,hd+.49,h-.3),(u,hd+.49,h-1.25-R.uniform(0,.12)),.085,7,.11)
        else:
            m=R.choice([1,2,2]) if w>6 else 1
            for i in range(m):c=(i-(m-1)/2)*w*.44;s=min(1.7 if m>1 else 2.4,w*.4)/2*(1.35 if m==1 else 1);slat(f,P,c-s,c+s,z0,z1,.15 if near else .3,back='glsN' if NI and R.random()<.45 else 'gls0',m='pl2' if R.random()<.3 else 'woodd')
    if near and R.random()<.5:
        for i in range(R.choice([1,2,3])):p=f(-dc+R.uniform(-1,1),hd+.5+R.uniform(0,.3),0);E['pot'](p[0],p[1],E['H'](p[0],p[1]),R.uniform(.5,.9),R.choice(['geo','lem','hyd']))
OLD={10002,18666}
def ruin(E,f,q,hw,hd,tl,R,near,mid):      # 没人住的老织屋：织的人走了，梭子停了，瓦掉了一片也没人补
    w,d=q['w'],q['d'];h=4.6;f._wm='pl1';f.box('st',-hw,-hd,-4,hw,hd,.28);f.box('pl1',-hw,-hd,.28,hw,hd,h);rz=roof(f,'tile2',w,d,h,False,.36,.5,.4,False);k=.72
    light(f,False,d*.2,rz-.25,False,mid,R)
    for e in(-1,1):          # 掉瓦的地方露出木板，长了草
        for _ in range(4):
            v=R.uniform(-hd*.8,hd*.85);a=R.uniform(.25,.8);b=a+R.uniform(.1,.22);l=R.uniform(.4,1.3);Q=[(e*hw*x,y,h+(1-x)*hw*k+.24) for x,y in((a,v),(b,v),(b+.05,v+l),(a-.03,v+l))];f.quad(R.choice(['greyd','grey','woodd']),Q);f.quad('greyd',Q[::-1])
        for _ in range(7):x=R.uniform(.1,.95);p=f(e*hw*x,R.uniform(-hd,hd),h+(1-x)*hw*k+.2);anime.leaftree(p[0],p[1],p[2],1,0,R.uniform(.18,.4),R.choice(['lfg','lfy']),trunk=None,n=3,D=60)
    P=face_(f,'f',hw,hd);slat(f,P,-hw+.3,hw*.25,.75,2.45,.3,m='grey',back='dark')
    B(f,P,'greyd',hw*.35,0,.1,hw*.9,.06,2.4)
    for z,t in((.8,.1),(1.5,-.12),(2.0,.06)):f.quad('grey',[(hw*.28,hd+.12,z),(hw*.97,hd+.12,z+t),(hw*.97,hd+.12,z+t+.2),(hw*.28,hd+.12,z+.2)][::-1]);f.quad('grey',[(hw*.28,hd+.12,z),(hw*.97,hd+.12,z+t),(hw*.97,hd+.12,z+t+.2),(hw*.28,hd+.12,z+.2)])
    a=[(-hw-.1,hd,3.15),(hw+.1,hd,3.15),(hw+.1,hd+1.15,2.62),(-hw-.1,hd+1.15,2.2)];f.quad('tile2',a[::-1]);f.quad('greyd',[(u,v,c-.08) for u,v,c in a]);f.cyl('grey',(-hw*.7,hd+1.5,0),(-hw*.7,hd+.9,2.25),.07,6)
    for i in range(6):p=f(R.uniform(-hw,hw),hd+R.uniform(.2,.6),0);anime.leaftree(p[0],p[1],p[2]+.05,1,0,R.uniform(.2,.45),'lfg',trunk=None,n=3,D=50)
    slat(f,P,-hw*.5,hw*.3,3.4,4.3,.3,m='grey',back='dark')
def riverback(E,f,q,hw,hd,h,R,NI,mid,rz):      # 靠河的屋子，背后朝着水：木廊、窗、洗布的木台、晾着的长布
    p=f(0,-hd-9,0);z0=E['WZ'](p[0],p[1])-q['z']
    if E['H'](p[0],p[1])>q['z']-1.6:return
    P=face_(f,'b',hw,hd);g=lambda:'glsN' if NI and R.random()<.6 else 'gls0'
    f.box('woodd',-hw*.98,-hd-1.5,-.12,hw*.98,-hd,.06)
    for u in(-hw*.92,0,hw*.92):f.cyl('woodd',(u,-hd-1.4,z0-1.5),(u,-hd-1.4,2.5 if h>4 else .9),.09,7)
    f.cyl('woodd',(-hw*.95,-hd-1.42,.95),(hw*.95,-hd-1.42,.95),.06,6);f.cyl('woodd',(-hw*.95,-hd-1.42,.5),(hw*.95,-hd-1.42,.5),.035,5)
    slat(f,P,-hw*.8,hw*.1,.7,2.3,.35,back=g());B(f,P,'wood',hw*.25,0,.06,hw*.7,.06,2.3)
    a=[(-hw-.1,-hd,3.05),(hw+.1,-hd,3.05),(hw+.1,-hd-1.75,2.5),(-hw-.1,-hd-1.75,2.5)];f.quad('tile1',a);f.quad('tile1',a[::-1])
    if h>4:
        for c in((-hw*.45,hw*.45) if hw>3 else (0,)):slat(f,P,c-.9,c+.9,3.35,min(4.6,h-.3),.3,back=g())
    k=R.random()
    if k<.5:                # 晾布架：伸到屋檐外，长布一直垂到水边
        n=R.choice([2,3,4]);y=-hd-2.1;zz=min(h-.1,5.2);cs=R.choice([['nor0','nor2','th3'],['nor3','pl2','nor3'],['nor1','nor0','nor2'],['nor4','th4','pl2']])
        for e in(-1,1):f.cyl('woodd',(e*hw*.8,-hd,zz-.3),(e*hw*.8,y-.1,zz),.06,6)
        f.cyl('woodd',(-hw*.9,y,zz),(hw*.9,y,zz),.06,6)
        for i in range(n):
            u=-hw*.75+(hw*1.5)*(i+.5)/n;c=cs[i%3];w=.42;L=zz-R.uniform(.9,1.6);S=7
            for j in range(S):
                za,zb=zz-L*j/S,zz-L*(j+1)/S;o=lambda t:.16*math.sin(t*4+u)*t;Q=[(u-w,y+o(j/S),za),(u+w,y+o(j/S),za),(u+w,y+o((j+1)/S),zb),(u-w,y+o((j+1)/S),zb)];f.quad(c,Q);f.quad(c,Q[::-1])
    elif k<.72:             # 下到水边的石阶
        for i in range(7):f.box('st',-hw*.3+i*.34,-hd-2.6,z0-.5,-hw*.3+i*.34+.36,-hd-1.55,-.1+(z0+.35)*i/6)
def kura(E,q):       # 仓：白灰厚墙，下半截斜格黑瓦
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.05);w,d=q['w'],q['d'];hw,hd=w/2,d/2;f._wm='w9';h=5 if min(w,d)>5 else 3.6;f.box('w9',-hw,-hd,1.5,hw,hd,h);f.box('tilee',-hw-.05,-hd-.05,-3,hw+.05,hd+.05,1.5);roof(f,'tile1',w,d,h,q['ru'],.36,.4,.3);P=face_(f,'f',hw,hd)
    B(f,P,'woodd',-.8,0,.1,.8,.1,2.3);B(f,P,'woodd',-.4,0,h-1.3,.4,.08,h-.5)
def curve(f,m,w,d,z,rise,over,up=.9,n=8,line='w9',r0=0):     # 翘角的大屋顶
    hw,hd=w/2+over,d/2+over;r=max(0,(max(w,d)-min(w,d))/2*.9+r0);lu=w>=d
    def pt(side,s,t):     # side 四面, s -1..1, t 0 檐 1 脊
        k=t;zz=z+rise*(k**1.55*.75+k*.25)+up*abs(s)**4*(1-t)**2;ex=(r if lu else 0);ey=(0 if lu else r)
        if side in(0,2):e=1 if side==0 else -1;return(s*(hw*(1-t)+(ex+.02)*t)*1.0,e*(hd*(1-t)+(ey+.02)*t),zz)
        e=1 if side==1 else -1;return(e*(hw*(1-t)+(ex+.02)*t),s*(hd*(1-t)+(ey+.02)*t),zz)
    for sd in range(4):
        for i in range(n):
            for j in range(5):
                s0,s1=-1+2*i/n,-1+2*(i+1)/n;t0,t1=j/5,(j+1)/5;Q=[pt(sd,s0,t0),pt(sd,s1,t0),pt(sd,s1,t1),pt(sd,s0,t1)];Q=Q if sd in(3,0) and 0 else Q;f.quad(m,Q);f.quad(m,Q[::-1])
                if j==0:L=[(a,b,c-.28) for a,b,c in Q[:2]];q=[Q[0],Q[1],L[1],L[0]];f.quad('tilee',q);f.quad('tilee',q[::-1]);c=[(L[0]),(L[1]),(L[1][0]*.75,L[1][1]*.75,z-.3),(L[0][0]*.75,L[0][1]*.75,z-.3)];f.quad('woodd',c);f.quad('woodd',c[::-1])
    for sd,s in((0,1),(0,-1),(2,1),(2,-1)):
        P=[f(*pt(sd,s,t/6)) for t in range(7)]
        for a,b in zip(P,P[1:]):f_=f;E_=curve.cyl(line,(a[0],a[1],a[2]+.12*min(1,w/5)),(b[0],b[1],b[2]+.12*min(1,w/5)),.17 if w>5 else .035*w**.5,6)
    if r>.5:ridge(f,lu,0,r+.3,z+rise+.1,line,.45,.24)
    return z+rise
def hall(E,q,red=False):      # 宫殿、寺院的大屋
    curve.cyl=E['cyl'];f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.05);w,d=q['w'],q['d'];hw,hd=w/2,d/2;s=min(1.25,max(.32,min(w,d)/16));NI=E['NIGHT']
    if min(w,d)<4:            # 街角小石像亭
        f.box('st',-hw,-hd,-2,hw,hd,.35);[f.cyl('woodd',(a*hw*.75,b*hd*.75,.3),(a*hw*.75,b*hd*.75,1.7),.07,6) for a in(-1,1) for b in(-1,1)];curve(f,'tile1',w,d,1.7,.8,.3,.2,4);f.ball('st',(0,0,.7),.3,1.3,9);f.box('nor1',-.25,.2,.45,.25,.3,.75);return
    pb=1.4*s;f.box('st',-hw-1.2*s,-hd-1.2*s,-3,hw+1.2*s,hd+1.2*s,pb);h=pb+5.2*s;f.box('w9',-hw+1.5*s,-hd+1.5*s,pb,hw-1.5*s,hd-1.5*s,h);n=max(3,round(w/3.6/s**.5));m=max(2,round(d/3.6/s**.5));c='red' if red else 'woodd'
    for i in range(n+1):
        for b in(-1,1):f.cyl(c,(-hw+.4+(w-.8)*i/n,b*(hd-.4),pb),(-hw+.4+(w-.8)*i/n,b*(hd-.4),h),.2*s+.05,9)
    for i in range(1,m):
        for b in(-1,1):f.cyl(c,(b*(hw-.4),-hd+.4+(d-.8)*i/m,pb),(b*(hw-.4),-hd+.4+(d-.8)*i/m,h),.2*s+.05,9)
    for i in range(n):
        u=-hw+.4+(w-.8)*(i+.5)/n;k=(w-.8)/n*.36
        for b in(-1,1):v=b*(hd-1.5*s);bx(f,'glsN' if NI else 'gls1',u-k,v,pb+.7*s,u+k,v+b*.05,h-1.1*s);bx(f,c,u-k,v,pb+2.3*s,u+k,v+b*.09,pb+2.4*s);bx(f,c,u-.05,v,pb+.7*s,u+.05,v+b*.09,h-1.1*s)
    f.box(c,-hw+.2,-hd+.2,h-.5*s,hw-.2,hd-.2,h);t=curve(f,'tile1',w,d,h,min(w,d)*.34,2.2*s,1.3*s)
    if q['fl']>=3 and min(w,d)>15:       # 重檐
        a,b=w*.62,d*.5;zz=h+min(w,d)*.13;f.box('w9',-a/2,-b/2,zz,a/2,b/2,zz+4*s);[f.cyl(c,(-a/2+a*i/9,e*b/2,zz),(-a/2+a*i/9,e*b/2,zz+4*s),.16,8) for i in range(10) for e in(-1,1)];f.box('glsN' if NI else 'gls1',-a/2+1,-b/2-.05,zz+2.1*s,a/2-1,b/2+.05,zz+3.3*s);curve(f,'tile1',a,b,zz+4*s,min(w,d)*.30,2.4*s,1.5*s)
def pagoda(E,q):      # 晚钟寺五层塔
    curve.cyl=E['cyl'];f=E['Fr'](q['x'],q['y'],q['a'],q['z']);NI=E['NIGHT'];f.box('st',-7.5,-7.5,-3,7.5,7.5,1.3);z=1.3;s=9.2
    for i in range(5):
        h=4.4-i*.28;a=s/2;f.box('w9',-a,-a,z,a,a,z+h)
        for u in(-a,-a/3,a/3,a):
            for e in(-1,1):f.cyl('woodd',(u,e*a,z),(u,e*a,z+h),.16,7);f.cyl('woodd',(e*a,u,z),(e*a,u,z+h),.16,7)
        g='glsN' if NI else 'gls1';f.box(g,-a/3+.2,-a-.04,z+.9,a/3-.2,a+.04,z+h-.9);f.box(g,-a-.04,-a/3+.2,z+.9,a+.04,a/3-.2,z+h-.9);f.box('woodd',-a-1,-a-1,z+.0,a+1,a+1,z+.16) if i else None
        for e in(-1,1):
            if i:f.box('red',-a-1,e*(a+.95)-.04,z+.8,a+1,e*(a+.95)+.04,z+.9);f.box('red',e*(a+.95)-.04,-a-1,z+.8,e*(a+.95)+.04,a+1,z+.9)
        z+=h;curve(f,'tile1',s,s,z,1.9 if i<4 else 3.4,2.5-i*.12,.95,8);z+=.95;s-=.95
    z+=2.4;f.cyl('brs',(0,0,z),(0,0,z+7),.12,8,.06);[f.cyl('brs',(0,0,z+1+i*.6),(0,0,z+1.14+i*.6),.62-i*.05,14) for i in range(8)]
def tower(E,q):       # 望火楼的木楼
    curve.cyl=E['cyl'];f=E['Fr'](q['x'],q['y'],q['a'],q['z']);H=15
    for a in(-1,1):
        for b in(-1,1):f.cyl('woodd',(a*2.6,b*2.6,-1),(a*1.5,b*1.5,H),.18,7)
    for i in range(1,6):
        z=H*i/6;k=2.6-1.1*z/H
        for a,b,c,d in((-k,-k,k,-k),(k,-k,k,k),(k,k,-k,k),(-k,k,-k,-k)):f.cyl('woodd',(a,b,z),(c,d,z),.09,6);f.cyl('woodd',(a,b,z),(c*(1+.07),d*(1+.07),z-2.4),.06,5)
    f.box('wood',-2.1,-2.1,H,2.1,2.1,H+.15)
    for e in(-1,1):f.box('red',-2.1,e*2.05-.04,H+.95,2.1,e*2.05+.04,H+1.05);f.box('red',e*2.05-.04,-2.1,H+.95,e*2.05+.04,2.1,H+1.05)
    for a in(-1,1):
        for b in(-1,1):f.cyl('woodd',(a*1.7,b*1.7,H),(a*1.7,b*1.7,H+3),.1,6)
    curve(f,'tile1',3.4,3.4,H+3,1.7,1,.5,6);f.cyl('brs',(0,0,H+1.5),(0,0,H+2.5),.42,12,.25);E['NIGHT'] and f.ball('gloW',(1.3,1.3,H+2.2),.22,1.2,8)
def arcade(E,q):       # 锦街市场：木拱架着玻璃顶
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']);w,d=q['w'],q['d'];hw,hd=(w/2,d/2);n=6;r=random.Random(int(q['x0']));f.box('st',-hw-1,-hd,-.3,hw+1,hd,.2+.006*(q['id']%2))
    for e in(-1,1):            # 两边的摊子：箱子叠起来，上面斜着摆货，各家一块布
        u=-hw+.5
        while u<hw-2:
            l=r.uniform(2.2,3.6);l=min(l,hw-u);v=e*(hd-.75);c=r.choice(NOREN);g=r.choice(['org','fl0','geo','lem','th4','nor2','lfg','paper'])
            bx(f,'wood',u,v-.5,0,u+l-.3,v+.5,.7);n_=int((l-.4)/.24)
            for i in range(n_):
                for j in range(4):f.ball(g if (i//3)%2 else r.choice([g,g,'nor4','th3']),(u+.2+i*.24,v+e*(.36-j*.24),.8+.09*(3-j)),.125,.85,8)
            if r.random()<.75:
                Q=[(u-.1,v+e*.55,2.75),(u+l-.2,v+e*.55,2.75),(u+l-.2,v-e*.8,2.3),(u-.1,v-e*.8,2.3)];f.quad(c,Q);q2=[Q[3],Q[2],(Q[2][0],Q[2][1],2.05),(Q[3][0],Q[3][1],2.05)];f.quad(c,q2);[f.cyl('woodd',(a,v-e*.75,0),(a,v-e*.75,2.3),.05,6) for a in(u,u+l-.3)]
            f.cyl('gloW' if E['NIGHT'] else 'paper',(u+l/2,v-e*.75,1.75),(u+l/2,v-e*.75,2.1),.14,10)
            u+=l+r.uniform(.2,.7)
    for i in range(int(w/4)+1):
        u=-hw+w*i/int(w/4)
        for e in(-1,1):f.cyl('woodd',(u,e*(hd-.2),0),(u,e*(hd-.2),4.4),.13,8)
        P=[(u,(hd-.2)*math.cos(math.pi*k/10),4.4+2.0*math.sin(math.pi*k/10)) for k in range(11)]
        for a,b in zip(P,P[1:]):f.cyl('woodd',a,b,.1,6)
        c=f(u,0,4.4);f.cyl('woodd',(u,-hd+.2,4.4),(u,hd-.2,4.4),.08,6);f.cyl('gloW' if E['NIGHT'] else 'paper',(u,0,3.3),(u,0,3.95),.26,12)
        if i%2==0 and E['NIGHT']:E['lamp'](f(u,0,3.1),260,'#ffbe70',.3)
    for k in range(10):
        a,b=[(hd*math.cos(math.pi*t/10),4.45+2.05*math.sin(math.pi*t/10)) for t in(k,k+1)];Q=[(-hw,a[0],a[1]),(hw,a[0],a[1]),(hw,b[0],b[1]),(-hw,b[0],b[1])];f.quad('gls1' if not E['NIGHT'] else 'glsD',Q)
def bigb(E,q):       # 学校、医院、车站、货场：一样的瓦和木格，只是长
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.05);w,d=q['w'],q['d'];hw,hd=w/2,d/2;NI=E['NIGHT'];R=random.Random(int(w*7+d));f._wm='pl0';fl=max(1,q['fl']);h=.4+fl*3.3;f.box('st',-hw-.1,-hd-.1,-4,hw+.1,hd+.1,.5);f.box('pl0',-hw,-hd,.5,hw,hd,h)
    for s,l in(('f',hw),('b',hw),('l',hd),('r',hd)):
        P=face_(f,s,hw,hd);n=max(2,round(2*l/3))
        for j in range(fl):
            z=.5+j*3.3;B(f,P,'woodd',-l,0,z+2.95,l,.08,z+3.15)
            for i in range(n):c=-l+2*l*(i+.5)/n;B(f,P,'glsN' if NI and R.random()<.5 else 'gls0',c-1,.0,z+.8,c+1,.05,z+2.5);[B(f,P,'woodd',c+t-.04,.0,z+.75,c+t+.04,.1,z+2.55) for t in(-1,-.5,0,.5,1)]
        for i in range(n+1):t=-l+2*l*i/n;B(f,P,'woodd',t-.1,0,.5,t+.1,.09,h)
    ru=w>=d;rz=roof(f,'tile0',w,d,h,ru,.26,.8,.6);light(f,ru,(w if ru else d)*.32,rz-.3,NI,True,R,1.7)
# —— 旧宫、晚钟寺、晾布的高架：这座城自己的样子 ——
def two(f,m,Q):f.quad(m,Q);f.quad(m,Q[::-1])
def nave(E,f,M,cx,hw,hl,z0,ze,zr,NI,open_=.8,prow=2.2,tile='tile1',n=8,over=1.5,lit=True):      # 一条长屋：很陡、往里凹的屋顶，屋脊两头往外探，山墙整面是纸窗
    cyl=E['cyl'];g='glsN' if NI and lit else 'paper';pr=lambda t:(t*(hw+over),ze-.55+(zr-ze+.55)*(1-t)**1.55);ed=lambda t:hl+.7+prow*(1-t)**1.3
    W=lambda s,l,z:M(cx+s,l)+(z,)
    zat=lambda s:pr(min(1,abs(s)/(hw+over)))[1]-.25
    for e in(-1,1):
        for i in range(n):
            a,b=pr(i/n),pr((i+1)/n);p,q=ed(i/n),ed((i+1)/n)
            two(f,tile,[W(e*a[0],-p,a[1]),W(e*b[0],-q,b[1]),W(e*b[0],q,b[1]),W(e*a[0],p,a[1])])
            two(f,'woodd',[W(e*a[0],-p+.1,a[1]-.3),W(e*b[0],-q+.1,b[1]-.3),W(e*b[0],q-.1,b[1]-.3),W(e*a[0],p-.1,a[1]-.3)])
            for k in(-1,1):                                         # 山墙边上一道白灰
                two(f,'w9',[W(e*a[0],k*p,a[1]+.16),W(e*b[0],k*q,b[1]+.16),W(e*b[0],k*q,b[1]-.34),W(e*a[0],k*p,a[1]-.34)]);two(f,'w9',[W(e*a[0],k*p,a[1]+.16),W(e*b[0],k*q,b[1]+.16),W(e*b[0],k*(q-.5),b[1]+.16),W(e*a[0],k*(p-.5),a[1]+.16)])
        two(f,'w9',[W(e*hw,-hl,z0),W(e*hw,hl,z0),W(e*hw,hl,zat(hw)),W(e*hw,-hl,zat(hw))])
        m=max(3,round(hl/2))
        for i in range(m+1):l=-hl+2*hl*i/m;f.cyl('woodd',W(e*(hw+.05),l,z0),W(e*(hw+.05),l,zat(hw)),.17,7)
        for i in range(m):l=-hl+2*hl*(i+.5)/m;two(f,g,[W(e*(hw+.06),l-hl/m*.7,z0+1),W(e*(hw+.06),l+hl/m*.7,z0+1),W(e*(hw+.06),l+hl/m*.7,zat(hw)-.7),W(e*(hw+.06),l-hl/m*.7,zat(hw)-.7)])
    k=max(4,2*round(hw/1.5))
    for e in(-1,1):
        L=e*hl;wh=hw*open_
        for i in range(k):
            a,b=-hw+2*hw*i/k,-hw+2*hw*(i+1)/k;mid=abs(a+b)/2<wh;two(f,'w9',[W(a,L,z0),W(b,L,z0),W(b,L,zat(b)),W(a,L,zat(a))])
            if mid:two(f,g,[W(a+.09,L+e*.06,z0+.9),W(b-.09,L+e*.06,z0+.9),W(b-.09,L+e*.06,zat(b)-.6),W(a+.09,L+e*.06,zat(a)-.6)])
        for i in range(k+1):a=-hw+2*hw*i/k;f.cyl('woodd',W(a,L+e*.1,z0),W(a,L+e*.1,zat(a)),.15 if i%2 else .2,6)
        z=z0+2.9
        while z<zr-1.5:
            t=1-((z+.3-ze+.55)/(zr-ze+.55))**(1/1.55) if z>ze-.55 else 1;s=min(hw,t*(hw+over));f.cyl('woodd',W(-s,L+e*.14,z),W(s,L+e*.14,z),.12,6);z+=2.6
        two(f,'woodd',[W(-1.1,L+e*.2,z0),W(1.1,L+e*.2,z0),W(1.1,L+e*.2,z0+2.7),W(-1.1,L+e*.2,z0+2.7)])
    p=W(0,-ed(0),zr+.15);q=W(0,ed(0),zr+.15);f.cyl('w9',p,q,.26,8)
def raised(E,f,M,cx,z,L,NI,a=1.1,h=1.7):                                     # 屋脊上抬起来的纸窗，跟织布人家的一样
    g='glsN' if NI else 'paper'
    def b(m,s0,l0,z0,s1,l1,z1):p,q=M(cx+s0,l0),M(cx+s1,l1);bx(f,m,p[0],p[1],z0,q[0],q[1],z1)
    b(g,-a,-L,z-2,a,L,z+h);n=round(2*L/1.2);[b('woodd',-a-.06,-L+2*L*i/n-.06,z-2,a+.06,-L+2*L*i/n+.06,z+h) for i in range(n+1)]
    for e in(-1,1):two(f,'tile1',[M(cx+e*(a+.7),-L-.6)+(z+h-.3,),M(cx+e*(a+.7),L+.6)+(z+h-.3,),M(cx,L+.9)+(z+h+1.2,),M(cx,-L-.9)+(z+h+1.2,)])
    f.cyl('w9',M(cx,-L-.95)+(z+h+1.25,),M(cx,L+.95)+(z+h+1.25,),.18,7)
def palace(E,q):       # 枫林旧宫：全城第一座大织屋，三条长屋并在一起，中间最高
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.05);w,d=q['w'],q['d'];NI=E['NIGHT'];s,l=min(w,d),max(w,d);hl=l/2;f.box('st',-w/2-1.2,-d/2-1.2,-3,w/2+1.2,d/2+1.2,1.1)
    if s>20:                   # 山墙一排排朝着白砂，中间高，往两边低下去
        M=(lambda a,b:(a,b)) if w>d else (lambda a,b:(b,a));h=s/2
        for e in(-1,1):nave(E,f,M,e*21.4,4,h-4,1.1,5.6,13.5,NI,.75,1.6);nave(E,f,M,e*12.2,4.7,h-2.4,1.1,8,20,NI,.75,2.3,over=1.2)
        nave(E,f,M,0,6.8,h-.6,1.1,11.5,30,NI,.86,3.6,n=11,over=1.3);raised(E,f,M,0,30,5,NI)
    else:M=(lambda a,b:(b,a)) if w>d else (lambda a,b:(a,b));k=s/12;nave(E,f,M,0,s/2-1.2*k,hl-1.2,.9,1+3.6*k,1+9.2*k if l>20 else 1+7*k,NI,.8,1.5*k,over=1.3*k)
def bell(E,q):         # 晚钟寺五层塔：八面，越往上越细，最上一层四面敞开，挂着晚钟
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']);NI=E['NIGHT'];g='glsN' if NI else 'paper';R=lambda r,z:[(r*math.cos((i+.5)*math.pi/4),r*math.sin((i+.5)*math.pi/4),z) for i in range(8)]
    def ring(m,a,b):
        for i in range(8):j=(i+1)%8;two(f,m,[a[i],a[j],b[j],b[i]])
    f.box('st',-6.5,-6.5,-3,6.5,6.5,.7);ring('st',R(6.4,.7),R(5.9,1.6));ring('st',R(5.9,1.6),R(0.01,1.6))
    Z=[1.6,10.5,18.5,25.5,31.5];r=[5.5,4.35,3.65,3.15,2.8]
    for k in range(4):
        z0,z1,a,b=Z[k],Z[k+1],r[k],r[k+1]
        for u in range(3):                         # 往里收的弧
            t0,t1=u/3,(u+1)/3;c=lambda t:a+(b-a)*(1-(1-t)**1.6);ring('w9',R(c(t0),z0+(z1-z0)*t0),R(c(t1),z0+(z1-z0)*t1))
            for p,s in zip(R(c(t0)+.05,z0+(z1-z0)*t0),R(c(t1)+.05,z0+(z1-z0)*t1)):f.cyl('woodd',p,s,.16,6)
        ring('tile1',R(b+1.25,z1-.75),R(b+.05,z1+.35));ring('woodd',R(b+1.25,z1-.8),R(b,z1-.5));ring('w9',R(b+.1,z1+.3),R(b+.1,z1+.55))
        for i in range(8):                        # 长窗，顶上是尖拱，每层转一面
            an=(i+1)*math.pi/4
            if k and (i+k)%2:continue
            c=lambda t:(a+(b-a)*(1-(1-t)**1.6))*math.cos(math.pi/8)+.12;hh=z1-z0;wd=1.15-.12*k;co,si=math.cos(an),math.sin(an)
            def P(u,t):v=c(t);return(v*co-u*si,v*si+u*co,z0+hh*t)
            T=[(-1,.14),(-1,.62),(-.55,.70),(0,.70),(.55,.70),(1,.62),(1,.14)]
            if k==0 and i==1:T=[(u*1.3,max(.0,t-.16)) for u,t in T]
            L=[P(u*wd,t) for u,t in T];two(f,'wood' if k==0 and i==1 else g,L)
            for x,y in zip(L,L[1:]+L[:1]):f.cyl('woodd',x,y,.09,6)
            lo=T[0][1];f.cyl('woodd',P(0,lo),P(0,T[3][1]),.06,5);[f.cyl('woodd',P(-wd,t),P(wd,t),.05,5) for t in(.29,.42,.55)]
    z=31.5;ring('woodd',R(3.7,z+.4),R(3.7,z+.6));ring('wood',R(3.7,z+.6),R(.01,z+.6))
    for p,s in zip(R(3.5,z+1.7),R(3.5,z+1.7)[1:]+R(3.5,z+1.7)[:1]):f.cyl('woodd',p,s,.09,6)
    for p,s in zip(R(3.5,z+.6),R(3.5,z+1.7)):f.cyl('woodd',p,s,.08,6)
    for p,s in zip(R(2.75,z+.6),R(2.75,z+6.4)):f.cyl('woodd',p,s,.24,7)
    f.cyl('brs',(0,0,z+1.7),(0,0,z+4.6),1.6,18,.95);f.ball('brs',(0,0,z+4.6),.95,.6,12);f.cyl('woodd',(-2.6,0,z+5.6),(2.6,0,z+5.6),.2,6);f.cyl('woodd',(0,0,z+4.7),(0,0,z+5.6),.1,6)
    if NI:[f.ball('gloW',(2.0*math.cos(t),2.0*math.sin(t),z+5.1),.3,1.2,8) for t in(.8,2.37,3.94,5.5)]
    pr=[(5.0,5.6),(3.9,6.7),(2.7,8.6),(1.6,11.0),(.7,13.6),(.12,15.4)]
    for (a,c),(b,e) in zip(pr,pr[1:]):
        ring('tile1',R(a,z+c),R(b,z+e))
        for p,s in zip(R(a,z+c+.08),R(b,z+e+.08)):f.cyl('w9',p,s,.1,6)
    ring('woodd',R(5.0,z+5.55),R(2.6,z+6.4));f.ball('brs',(0,0,z+15.7),.42,1.2,10)
DRY={5866:17,5872:28,5876:19,5840:22,5880:30,5887:18,5890:24,5893:20,5881:16,18564:22,10213:23,5895:25,5883:19,5961:22}      # 染坊：编号→高
DPOS={}
def drying(E,q):       # 染坊后面的晾布架：长布要整条垂下来吹干，不能折，所以架子高
    H=DRY[q['id']];ru=q['w']>q['d'];o=(q['w'] if ru else q['d'])*.5-2.6;R=random.Random(q['id']);x,y=((-o if R.random()<.5 else o),0) if ru else (0,-o)
    g0=E['Fr'](q['x'],q['y'],q['a'],q['z']);W=g0(x,y,0);DPOS[q['id']]=[W[0],W[1],q['a'],q['z'],H,q['street']];__import__('json').dump(DPOS,open('/tmp/t/晾布架.json','w'),default=float);f=E['Fr'](W[0],W[1],q['a'],q['z']);a=2.3
    P=lambda i,j,z:(i*(a-.45*z/H),j*(a-.45*z/H),z)
    for i in(-1,1):
        for j in(-1,1):f.cyl('woodd',P(i,j,0),P(i,j,H),.2,7,.14)
    n=max(2,round((H-6)/5.5))
    for k in range(n+1):
        z=6+(H-6)*k/n;C=[P(-1,-1,z),P(1,-1,z),P(1,1,z),P(-1,1,z)]
        for p,s in zip(C,C[1:]+C[:1]):f.cyl('woodd',p,s,.11,6)
        if k<n:
            z2=6+(H-6)*(k+1)/n
            for j in(-1,1):f.cyl('woodd',P(j,-1,z),P(j,1,z2),.06,5)
    t=H;s=a+.5
    for e in(-1,1):two(f,'tile1',[(e*s,-s-.3,t),(e*s,s+.3,t),(0,s+.6,t+2.1),(0,-s-.6,t+2.1)]);two(f,'woodd',[(e*s,-s-.2,t-.12),(e*s,s+.2,t-.12),(0,s+.5,t+1.98),(0,-s-.5,t+1.98)])
    f.cyl('w9',(0,-s-.65,t+2.15),(0,s+.65,t+2.15),.14,7)
    c0=R.randrange(5)
    for k in range(4):                        # 四条长布，两排，长短不一样
        u=(-.95,.95)[k//2];v=(-.85,.85)[k%2];c=['nor0','nor2','nor3','pl2','nor1','nor4'][(c0+k)%6];lo=max(5.8,H-.4-(H-6.2)*R.uniform(.45,1));m=8;pv=None
        for i in range(m+1):
            z=H-.4-(H-.4-lo)*i/m;sw=.5*(i/m)**2*math.sin(i*.6+k+1);L=[(u+sw*.5,v-.62+sw,z),(u+sw*.5,v+.62+sw,z)]
            if pv:two(f,c,[pv[0],pv[1],L[1],L[0]])
            pv=L

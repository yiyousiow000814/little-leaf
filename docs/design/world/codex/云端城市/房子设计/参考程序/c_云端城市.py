import math,random
import oas,shu
from streets import nm
TITLE='云端城市'
NAR=('上环一巷',)
P=dict(nexp=1.25,rel=1,lowhor=1,noclouds=1,exp=-.3,amb=1.05,sunC='#ffe9cc',org=(14240,3190),land='#a3b57c',trees=['round'],cut='云端',sea=False,sky=('#7ba6d2','#f6e3da'),watc='#7d9a9c',
rc={'人行道石板':'#cfc8bd','巷子':'#c7bfb4','步道红砖':'#cbbdb0','柏油（大街）':'#a9a7a4'},pc=dict(dvp='#c8bfb0',dvg='#c8bfb0',dvs='#c8bfb0',dvf='#c8bfb0',dvl='#c8bfb0',dve='#c8bfb0',gravelc='#c8bfb0',floe='#a3b57c',water='#7d9a9c',pkwalk='#c9beac',walk='#cbc1b2',court='#cfc4b4',plaza='#d6cdc0',snowlot='#a9b98c',terrace='#aebc84',yard='#b7bd9c'),
sun={'纸鸢阶':(300,30),'流云阶':(300,26),'日出阶':(250,30),'望云阶':(200,34),'中环':(250,36),'上环':(290,24),'风铃广场':(285,30),'星象学院':(300,34),'集雨塔':(230,34),'纸鸢小学':(290,30),'天边栈道':(290,22),'高处':(300,30),'房子':(300,34)},
pave=[(n,'slab',(0,1),None) for n in('星图阶','日出阶','纸鸢阶','流云阶','望云阶','北风阶')]+[('风铃大道','cob',(0,1),None),('下环','cob',(0,1),None),('中环','cob',(0,1),None),('上环','slab',(0,1),None)])
STY=dict(kind='pl',walls=['#efe8dc'],paint=['#7d97ad'],trim='woodd',base='wall',two=.42,shopfl=[1,2,2],fence='wood',hedge='leaf3')
V={'流云阶':('流云阶',.16,26,.3,1.8,-1.5,20,70),'日出阶':('日出阶',.2,22,.2,1.75,4.2,19,60),'纸鸢阶':('纸鸢阶',.42,24,.4,1.75,3,20,60),'望云阶':('望云阶',.3,22,.3,1.75,3.4,19,60),'中环':('中环',.32,24,1.8,1.75,3.4,20,60),'上环':('上环',.55,26,1,1.75,2.6,20,60),'风铃广场':((-24,-43,2.6),(-4,-67,7),15,(-12,-55),60),'星象学院':((226,-112,1.9),(252,-126,6),18,(238,-118),60),'集雨塔':((-74,-207,2.2),(-54,-228,4.5),18,(-60,-220),60),'纸鸢小学':((-150,103,1.9),(-170,124,2.4),18,(-160,114),60),'高处':((300,-300,290),(-60,20,0),25,None,0)}
CLOUD=434
import numpy as np
def GROUND(im,b,H):                          # 高处和陡的地方露出灰石头，草地深浅不匀
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    k=4;w,h=max(2,im.size[0]//k),max(2,im.size[1]//k);X,Y=np.meshgrid(np.linspace(b[0],b[2],w),np.linspace(b[1],b[3],h));Z=H(X,Y);e=5;s=np.hypot((H(X+e,Y)-H(X-e,Y))/(2*e),(H(X,Y+e)-H(X,Y-e))/(2*e));n=np.sin(X*.05+np.sin(Y*.031)*2)*np.sin(Y*.043+np.sin(X*.027)*2)
    D=np.hypot(X,Y);a=np.clip((s-.42)/.35,0,1)*np.clip((D-330)/60,0,1);a=np.maximum(a,np.clip((Z-625+n*22)/70,0,1)*np.clip((D-330)/60,0,1));r=np.array([150,148,152.]);r2=np.array([174,168,164.]);t=(.5+.5*np.sin(Z*.16+n*1.5))[...,None];c=r*(1-t)+r2*t;sn=np.clip((Z-800+n*30)/60,0,1)[...,None];c=c*(1-sn)+np.array([240,242,246.])*sn
    im=im.convert('RGB');A=np.asarray(im.resize((w,h),Image.BILINEAR),float);g=((A[...,1]>A[...,0]*1.04)&(A[...,1]>A[...,2]*1.2)).astype(float);q=gaussian_filter(n+np.random.RandomState(3).normal(0,1.4,n.shape),1.5)*.5;G=np.array([150,164,104.])*(1+.09*q)[...,None];G2=np.where((q>.45)[...,None],np.array([176,176,120.]),G)
    im.paste(Image.fromarray(G2.clip(0,255).astype('uint8')).resize(im.size,Image.BICUBIC),(0,0),Image.fromarray((g*150).astype('uint8')).resize(im.size,Image.BICUBIC))
    im.paste(Image.fromarray(c.clip(0,255).astype('uint8')).resize(im.size,Image.BICUBIC),(0,0),Image.fromarray((a*g*255).astype('uint8')).resize(im.size,Image.BICUBIC));return im
def MATS(E):
    m=E['mat'];NI=E['NIGHT']
    for i,c in enumerate(('#f1ebe1','#efe7dc','#ecd9cf','#d9e0e6','#e3d9e6','#efe4d0')):m('w%d'%i,c,'earth',var=.09)
    for i,c in enumerate(('#7f93a8','#8c8fa6','#93889c','#7c9a9b','#9aa0a6')):m('r%d'%i,c,'brick',E['shade'](c,.88),bw=.2,rh=.2,mt=.012,mc=E['shade'](c,.6),var=.2)
    m('st','#a7a39b','stone','#97938b',bw=.55,rh=.28,mt=.025,mc='#7d796f',var=.14);m('ed','#c4beb2','stone','#b6b0a4',bw=1.2,rh=.4,mt=.01,mc='#8f8a80',var=.1);m('stp','#c9c1b3','stone','#bdb5a7',bw=1.1,rh=.7,mt=.012,mc='#938c7f',var=.12)
    m('cop','#7fa596',var=.12,rough=.6);m('po','#7a5d45',var=.12);m('pl','#f2ece0',var=.06);m('dark','#2b2a30',var=0);m('bras','#c39a55',rough=.4,var=.08,metal=.4);m('rib','#d8d2c4',var=.05)
    m('gl','#55646c' if not NI else '#ffbf66',rough=.25,var=0,**(dict(em=.36) if NI else {}));m('gld','#4b5960' if not NI else '#1b2430',rough=.25,var=0)
    for i,c in enumerate(('#a8473a','#d09a3c','#3f6f8f','#5b7f58','#7a5a8c','#c8775e','#3f7f80')):m('dr%d'%i,c,var=.12)
    m('cs','#fbf7f6' if not NI else '#7288a8',var=.02,rough=1,em=.26 if not NI else 0);m('wtr','#7d9a9c',rough=.08,var=.05);m('fol','#7f8a6a',var=.15)
def ring(w,d,rc,n=7):                       # 圆角的平面，rc 到半宽就是圆
    rc=min(rc,w/2-.01,d/2-.01);o=[]
    for cx,cy,a0 in((w/2-rc,d/2-rc,0),(-w/2+rc,d/2-rc,90),(-w/2+rc,-d/2+rc,180),(w/2-rc,-d/2+rc,270)):
        for i in range(n+1):a=math.radians(a0+90*i/n);o.append((cx+rc*math.cos(a),cy+rc*math.sin(a)))
    return o
def loft(E,f,m,pr,w,d,rc,cap=True,sm=True,n=7):    # pr: (往外几米, 高)
    F=E['face'];prev=None;sl=0
    for o,z in pr:
        Q=ring(max(.06,w+2*o),max(.06,d+2*o),max(.03,rc+o),n)
        if prev:
            po,pz,PQ=prev;h=math.hypot(o-po,z-pz);u=0;U=ring(w+1,d+1,rc+.5,n)
            for i in range(len(Q)):
                j=(i+1)%len(Q);l=math.dist(U[i],U[j])
                if l>1e-4:F(m,[f(*PQ[i],pz),f(*PQ[j],pz),f(*Q[j],z),f(*Q[i],z)],[(u,sl),(u+l,sl),(u+l,sl+h),(u,sl+h)],sm)
                u+=l
            sl+=h
        prev=(o,z,Q)
    if cap:F(m,[f(*q,z) for q in Q],None,False)
def at_(w,d,rc,a):                          # 从中心朝 a 方向打到墙上：点和朝外的角度
    Q=ring(w,d,rc,12);c,s=math.cos(a),math.sin(a)
    for p,q in zip(Q,Q[1:]+Q[:1]):
        ex,ey=q[0]-p[0],q[1]-p[1];D=c*ey-s*ex
        if abs(D)<1e-9:continue
        t=(p[0]*ey-p[1]*ex)/D;k=(p[0]*s-p[1]*c)/D
        if t>0 and -1e-6<=k<=1+1e-6:return t*c,t*s,math.atan2(-ex,ey)
def sub(E,f,ang,x,y,na,z):X=f(x,y,z);return E['Fr'](X[0],X[1],ang+na-math.pi/2,X[2])   # 墙上一点的坐标架：v 朝外
def arch(E,g,m,w,h,v,z=0,n=8):                # 圆头的一片
    P=[(-w/2,z),(w/2,z)]+[(w/2*math.cos(math.pi*i/n),z+h-w/2+w/2*math.sin(math.pi*i/n)) for i in range(n+1)]
    E['face'](m,[g(u,v,k) for u,k in P]);E['face'](m,[g(u,v,k) for u,k in P][::-1])
def win(E,g,near,lit,w=.8,h=1.15):
    arch(E,g,'ed',w+.24,h+.2,.07,-.1);arch(E,g,'gl' if lit else 'gld',w,h,.1)
    if near:g.box('pl',-.025,.09,0,.025,.13,h);g.box('pl',-w/2,.09,h*.52,w/2,.13,h*.52+.05)
    g.box('ed',-w/2-.2,.0,-.2,w/2+.2,.24,-.08)
def chime(E,g,s=1,n=6):                        # 门口的风铃，真的大小，每家不同
    R=E['random'];L=R.uniform(.22,.42)*s;g.cyl('rib',(0,0,0),(0,0,-.14),.008,4);g.cyl(R.choice(['bras','po','dr2','dr0']),(0,0,-.14),(0,0,-.17),.11*s,12)
    for i in range(n):a=i*math.tau/n;r=.085*s;g.cyl('bras',(r*math.cos(a),r*math.sin(a),-.2),(r*math.cos(a),r*math.sin(a),-.2-L*(.7+.3*((i*5)%n)/n)),.014*s,6)
    g.cyl('rib',(0,0,-.17),(0,0,-.3-L),.006,4);g.box(R.choice(['dr0','dr1','dr3','pl']),-.045,-.004,-.42-L,.045,.004,-.28-L)
def hat(E,g,m,w,d,rc,z,R,near,dome):           # 斗笠一样的屋顶，边上微微翘起，一圈水槽
    a=min(w,d)/2;H=a*(.95 if not dome else .72);pr=[(.62,.02),(.5,-.03),(.1,.18)]
    K=((.82,.17),(.64,.36),(.44,.6),(.25,.83),(.1,.97),(.04,1)) if not dome else ((.86,.36),(.68,.64),(.46,.85),(.22,.97),(.05,1))
    pr+=[(-(1-r)*a,.1+H*h) for r,h in K];loft(E,g_z(E,g,z),m,pr,w,d,rc);G=g_z(E,g,z)
    loft(E,G,'pl',[(-.05,-.02),(.5,-.05),(.62,0)],w,d,rc,False)
    if near:Q=ring(w+1.28,d+1.28,rc+.64,7);[G.cyl('cop',(*p,.0),(*q,.0),.055,6) for p,q in zip(Q,Q[1:]+Q[:1]) if math.dist(p,q)>.01]
    G.cyl('cop',(0,0,H),(0,0,H+.32),.2,12,.1);G.ball('cop',(0,0,H+.4),.13,1,10);return z+H
class g_z:                                     # 抬高 z 的坐标架
    def __init__(s,E,f,z):s.f=f;s.z=z
    def __call__(s,a,b,c):return s.f(a,b,c+s.z)
    def cyl(s,m,a,b,*k):s.f.cyl(m,(a[0],a[1],a[2]+s.z),(b[0],b[1],b[2]+s.z),*k)
    def ball(s,m,c,*k):s.f.ball(m,(c[0],c[1],c[2]+s.z),*k)
def house(E,q):
    role=q['role'];k=q['kind'];f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.05);R=E['random'];R.seed(int(q['x0']*31+q['y0']*17));R=random.Random(int(q['x0']*31+q['y0']*17));near=E['nr'](q['x'],q['y'],48);det=E['nr'](q['x'],q['y'],130);NI=E['NIGHT'];w,d=q['w'],q['d'];big=k in('tower','silo');rnd_=q['rt'] in('dome','cone') or big;rc=min(w,d)/2 if rnd_ else (.35 if q['ru'] and w>13 else min(1.5,min(w,d)*.2))
    if role=='canopy':role='shed'
    wl=R.choice(['w0','w0','w0','w1','w1','w2','w3','w4','w5']);rf=R.choice(['r0','r0','r1','r2','r3','r4']);sch=k=='school' or q['name']=='星象学院';fl=max(1,q['fl']);A=q['a']
    if big:                                    # 塔：照地图的层数，普通的圆塔
        H=min(fl,8)*2.9;tw=.985;loft(E,f,'st',[(.12,-6),(.12,1.0)],w,d,rc);loft(E,f,wl,[(0,1.0),(-.35,H)],w,d,rc);hat(E,f,rf,w-.7,d-.7,rc-.35,H,R,det,False)
        if det:
            for i in range(1,fl):
                for a in range(3 if k=='tower' else 1):b=a*2.1+i*.9+.4;x,y,na=at_(w-.7*i/fl,d-.7*i/fl,rc-.35*i/fl,b);win(E,sub(E,f,A,x,y,na,i*2.9+.9),near,R.random()<.5,.7,1.1)
            if k=='tower':dr(E,f,q,w,d,rc,R,near,NI)
        if q['name']=='风铃塔' or '塔' in(q['name'] or '') and k=='tower' and det:   # 屋檐下一圈小风铃
            n=26 if q['name']=='风铃塔' else 9
            for i in range(n):a=i*math.tau/n;r=w/2+.12;chime(E,sub(E,f,A,r*math.cos(a),r*math.sin(a),a,H-.02),1.5 if q['name']=='风铃塔' else 1.2,5)
        return
    z=.45;h=3.0 if role!='shed' else 2.3;tier=det and False
    loft(E,f,'st',[(.1,-6),(.1,z)],w,d,rc);W,D,rc_=w,d,rc
    two=fl>1 and role!='shed' and min(w,d)>5.5
    loft(E,f,wl,[(0,z),(-.03,z+h)],w,d,rc)
    H=z+h
    if two:                                    # 楼上缩进去一圈，留出一圈露台种菜
        ins=min(1.35,min(w,d)*.15);loft(E,f,'ed',[(.02,H-.02),(.22,H),(.22,H+.12),(.0,H+.12)],w,d,rc);loft(E,f,wl,[(-.02,H+.1),(-.02,H+.55),(-.16,H+.55),(-.16,H+.1)],w,d,rc,False)
        W,D,rc_=w-2*ins,d-2*ins,max(.35,rc-ins);loft(E,f,wl,[(0,H),(-.03,H+2.7)],W,D,rc_)
        if near:
            Q=ring(w-.9,d-.9,max(.3,rc-.45),7);N=len(Q)
            for i in range(0,N):
                p=Q[i];qn=Q[(i+1)%N];l=math.dist(p,qn);m_=max(1,int(l/.55))
                for j in range(m_):
                    if R.random()<.7:t=j/m_;X=f(p[0]+(qn[0]-p[0])*t,p[1]+(qn[1]-p[1])*t,H+.5);[oas.leafs(R.choice(['rt1','rt2','rt3']),(X[0]+R.uniform(-.2,.2),X[1]+R.uniform(-.2,.2),X[2]+R.uniform(-.05,.25)),R.uniform(.14,.26),R) for _ in range(4)]
        H1=H;H+=2.7
        if det:
            for a in(.5,1.57,2.64,4.1,5.3):x,y,na=at_(W,D,rc_,a+R.uniform(-.1,.1));win(E,sub(E,f,A,x,y,na,H1+.85),near,R.random()<.55,.7,1.1)
    rz=hat(E,f,rf,W,D,rc_,H,R,det,q['rt']=='dome')
    if not det or role=='shed':return
    main=q['main'];n=0
    for a in((2.55,.6,3.5,-.4,4.71,5.6,4.0) if main else (.8,2.3,3.6,5.5)):
        x,y,na=at_(w,d,rc,a+R.uniform(-.08,.08));win(E,sub(E,f,A,x,y,na,1.35),near,R.random()<.55)
    if not main:return
    dr(E,f,q,w,d,rc,R,near,NI)
    if q['role']=='shop':
        for a in(1.57-.62,1.57+.62):
            x,y,na=at_(w,d,rc,a);g=sub(E,f,A,x,y,na,1.0);win(E,g,near,True,1.5,1.6)
            if near:E['crate'](g,0,.75,-1.0,.9,R.choice(['org','leaf1','red','lem']))
    if near:                                   # 接雨的石缸，水从屋檐的槽流下来
        a=R.choice([-.55,3.7]);x,y,na=at_(w,d,rc,a);g=sub(E,f,A,x,y,na,0);t=H if not two else H1;g.cyl('cop',(0,.1,t-.1),(0,.1,1.5),.045,7);g.cyl('cop',(0,.1,1.5),(0,.6,1.32),.045,7);g.cyl('ed',(0,.72,-1.5),(0,.72,1.15),.52,18,.58);g.cyl('po',(0,.72,1.15),(0,.72,1.2),.6,18)
        if R.random()<.5:x,y,na=at_(w,d,rc,.95);X=f(x*1.12,y*1.12,0);E['pot'](X[0],X[1],X[2],1.1,R.choice(['geo','hyd','lem','white']))
def dr(E,f,q,w,d,rc,R,near,NI):
    x,y,na=at_(w,d,rc,math.pi/2);g=sub(E,f,q['a'],x,y,na,.45);c='dr%d'%R.randrange(7)
    arch(E,g,'ed',1.6,2.65,.08,-.05);arch(E,g,c,1.18,2.4,.13);g.box('ed',-1.0,-.1,-2,1.0,.75,-.02);g.box('ed',-1.15,.7,-2.2,1.15,1.15,-.22)
    if not near:return
    for u in(-.3,0,.3):g.box('dark',u-.008,.13,.1,u+.008,.145,1.7)
    g.ball('bras',(.42,.18,1.05),.045,1,8)
    e=R.choice([-1,1]);g.cyl('po',(e*1.05,.0,2.5),(e*1.05,.62,2.62),.028,6);chime(E,E['Fr'](*g(e*1.05,.56,0)[:2],R.uniform(0,3),g(0,0,2.6)[2]),1.15)
    g.box('dark',-e*1.05-.09,.05,2.0,-e*1.05+.09,.25,2.3);g.box('lit' if NI else 'gl',-e*1.05-.065,.07,2.03,-e*1.05+.065,.27,2.27)
    if NI and R.random()<.75:E['lamp'](g(-e*1.05,.6,2.1),70,'#ffc27a',.1)
HOUSE=house
def bent(E,x,y,z,s=1,ms=('rt0','rt1','rt1','rt2','rt3')):   # 风从西边来，树都往东歪
    R=random.Random(int(x*13+y*7));D=math.hypot(x-E['cam'][0],y-E['cam'][1]);h=R.uniform(2.6,3.6)*s;b=R.uniform(-.35,.35);c,g=math.cos(b),math.sin(b);P=[(x+c*k*s,y+g*k*s,z+u*h) for k,u in((0,-.1),(.12,.35),(.55,.72),(1.25,1.0))]
    for i in range(3):E['cyl']('trunk',P[i],P[i+1],(.2-.04*i)*s,8,(.16-.04*i)*s)
    B=[]
    for i in range(6):
        k=.7+i*.52;o=R.uniform(-1,1)*(1.0 if i<4 else .5);p=(x+(c*k-g*o)*s,y+(g*k+c*o)*s,z+h+(.15+.12*i+R.uniform(-.15,.2))*s);B.append((p,(1.38-.11*i)*s));E['cyl']('trunk',P[2],p,.07*s,5,.03*s)
    if D>150:[E['ball'](ms[1],p,r,.6,8,.1) for p,r in B];return
    for p,r in B:
        E['ball'](ms[0],p,r*.5,.6,8,.1)
        for _ in range(190 if D<45 else 70):
            u=R.uniform(-.8,1);a=R.uniform(0,6.283);k=r*R.uniform(.6,1.08);v=math.sqrt(1-u*u);oas.leafs(R.choice(ms if u>-.2 else(ms[0],ms[-1])),(p[0]+k*v*math.cos(a)*1.25,p[1]+k*v*math.sin(a),p[2]+k*u*.72),.26 if D<45 else .44,R)
def ROUND(E,x,y,z,s):bent(E,x,y,z,s*1.05)
def PINE(E,x,y,z,s):bent(E,x,y,z,s*.95,('rt0','rt3','rt3','rt1','rt0'))
def FENCE(E,f,L_,z0,z1,ht):                  # 院墙：矮矮的石头墙
    F=E['face'];t=.16
    for v,s in((t,1),(-t,-1)):
        Q=[f(0,v,z0-.3),f(L_,v,z1-.3),f(L_,v,z1+.62),f(0,v,z0+.62)];F('st',Q if s<0 else Q[::-1],[(0,0),(L_,0),(L_,.9),(0,.9)] if s<0 else [(0,.9),(L_,.9),(L_,0),(0,0)])
    F('ed',[f(-.05,-t-.04,z0+.62),f(L_+.05,-t-.04,z1+.62),f(L_+.05,t+.04,z1+.62),f(-.05,t+.04,z0+.62)]);[F('ed',[f(-.05,e*(t+.04),z0+.54),f(L_+.05,e*(t+.04),z1+.54),f(L_+.05,e*(t+.04),z1+.62),f(-.05,e*(t+.04),z0+.62)][::-e]) for e in(-1,1)];[f.box('ed',u-.22,-.22,z-.4,u+.22,.22,z+.69+random.random()*.05) for u,z in((0,z0),(L_,z1))]
HEDGE=lambda E,f,L_,z0,z1,ht:shu.hedge(E,f,L_,z0,z1,ht*.8)
def PRE(E):MATS(E);oas.mats(E);shu.mats(E,('#6f9160','#88aa6a','#a8c27e','#5f8059'))
def sea(E):                                  # 云海：城下面的山谷常年是云
    R=random.Random(11);cx,cy=E['cam'][:2];H=E['H'];E['face']('cs',[(-9000,9000,CLOUD-10),(9000,9000,CLOUD-10),(9000,-9000,CLOUD-10),(-9000,-9000,CLOUD-10)])
    X0,X1,Y0,Y1=-380,380,-440,445;a0=math.atan2(E['tgt'][1]-cy,E['tgt'][0]-cx)
    for i in range(1500):
        a=a0+R.uniform(-1.1,1.1);r=60+2600*R.random()**1.6;x,y=cx+r*math.cos(a),cy+r*math.sin(a);inn=X0<x<X1 and Y0<y<Y1
        if inn and H(x,y)>CLOUD-6:continue
        s=R.uniform(14,46)*(1+r/1100);E['ball']('cs',(x,y,CLOUD-9+R.uniform(-5,4)-s*.08),s,R.uniform(.3,.5),16,.03)
def stairs(E,n):                              # 石阶、一边一条水沟、一边一根牵手的绳
    L=E['SL'][n];w=E['W'][n]/2;H=E['H'];t=0;R=random.Random(len(n)*7+int(L.length));up=H(*L.coords[-1][:2])>H(*L.coords[0][:2]);Pp=None;k=0
    while t<L.length-.5:
        x,y,tx,ty=nm(L,t)
        if E['ok'](x,y,170):
            zz=max(H(x,y),H(x+tx*.8,y+ty*.8))+.04;f=E['Fr'](x,y,math.atan2(ty,tx),zz);f.box('stp',-.02,-w+.35,-1.4,.84,w,.05);f.box('wtr',-.02,-w+.08,-1.4,.84,-w+.35,-.10);f.box('ed',-.02,-w-.1,-1.4,.84,-w+.08,.12);f.box('ed',-.02,w,-1.4,.84,w+.18,.12)
            if k%5==0 and not any(q!=n and L2.distance(E['Point'](x,y))<E['W'][q]/2+2 for q,L2 in E['SL'].items()):
                a=f(.4,w+.09,.0);b=f(.4,w+.09,1.05);E['cyl']('po',a,b,.05,7);E['ball']('po',b,.075,1,8)
                if Pp and math.dist(Pp,b)<6:E['rope']('rib',Pp,b,.13,.022,8)
                if E['nr'](x,y,45) and k%10==0:chime(E,E['Fr'](b[0],b[1],0,b[2]-.02),.62,4)
                Pp=b
            elif k%5==0:Pp=None
            if E['nr'](x,y,60) and R.random()<.5:
                e=R.choice([-1,1]);X=f(.4,e*(w+.5),-.05);oas.tuft(R.choice(['rt1','rt2','fol']),(X[0],X[1],H(X[0],X[1])-.03),R.uniform(.15,.4),R)
        t+=.82;k+=1
def gardens(E):                              # 房子旁边一小块一小块石头围的菜地，按坡一级一级
    from shapely import STRtree
    from shapely.geometry import box
    from shapely.affinity import rotate,translate
    ox,oy=P['org'];B=[g.buffer(.25) for k in('房子','路面') for g,_ in E['R'][k]]+[g for g,p in E['R']['地块'] if p['kind'][:2]=='dv' or p['kind'] in('pkwalk','walk','court','plaza','deck','tact','water')];T=STRtree(B);H=E['H'];n=0
    for q in E['HS']:
        if not q['main'] or not E['ok'](q['x'],q['y'],85) or q['kind']=='tower':continue
        R=random.Random(int(q['x0']*7+q['y0']*3));f=E['Fr'](q['x'],q['y'],q['a'],0);hw,hd=q['w']/2,q['d']/2;done=0
        for u,v in((hw+2.2,0),(-hw-2.2,0),(hw+2.2,2.6),(-hw-2.2,2.6),(hw+1,-hd-1.6),(-hw,-hd-1.6),(0,-hd-2),(hw+2.2,-2.6),(-hw-2.2,-2.6),(2.5,-hd-4),(-2.5,-hd-4),(hw+4.8,0),(-hw-4.8,0),(hw*.7,hd+2.2),(-hw*.7,hd+2.2)):
            x,y,_=f(u,v,0);L_,W_=R.uniform(2.2,3.2),R.uniform(1.1,1.5);b=translate(rotate(box(-L_/2-.2,-W_/2-.2,L_/2+.2,W_/2+.2),q['a'],use_radians=True),x+ox,y+oy)
            if done>=4 or R.random()<.25 or math.hypot(x-E['cam'][0],y-E['cam'][1])<5 or len(T.query(b,predicate='intersects')):continue
            B.append(b);T=STRtree(B);done+=1;g=E['Fr'](x,y,q['a'],0);z=max(H(*g(a*L_/2,c*W_/2,0)[:2]) for a in(-1,1) for c in(-1,1))+.12;g=E['Fr'](x,y,q['a'],z);g.box('st',-L_/2,-W_/2,-2.5,L_/2,W_/2,.12);g.box('soil',-L_/2+.14,-W_/2+.14,.0,L_/2-.14,W_/2-.14,.15)
            m=R.choice(['rt1','rt2','rt1','rt3']);fl=R.choice([None,None,'white','lem','geo','hyd'])
            if not E['nr'](x,y,60):g.box(m,-L_/2+.25,-W_/2+.25,.1,L_/2-.25,W_/2-.25,.35);continue
            for i in range(int(L_/.42)):
                for j in(-.3,.3):
                    X=g(-L_/2+.35+i*.42,j,.13);oas.tuft(m,X,R.uniform(.2,.34),R)
                    if fl and R.random()<.5:E['ball'](fl,(X[0],X[1],X[2]+.27),.07,.8,6)
SC=(-170,126)
def things(E):
    H,Fr,ok,SL,W,cyl,ball=[E[k] for k in('H','Fr','ok','SL','W','cyl','ball')];R=random.Random(5);NI=E['NIGHT'];VW=E['VW'].replace('夜','');P_=E['person'];OX,OY=E['OX'],E['OY']
    sea(E)
    for n in('星图阶','日出阶','纸鸢阶','流云阶','望云阶','北风阶'):stairs(E,n)
    for g,p in E['R']['小物件']:               # 地图上的云朵树，画成被风吹歪的树
        if p['kind']=='cloudtree':
            x,y=g.x-OX,g.y-OY
            if ok(x,y,200 if E['NEAR'] else 900) and math.hypot(x-E['cam'][0],y-E['cam'][1])>9:bent(E,x,y,H(x,y),1.15)
    gardens(E)
    if ok(-5,-65,120):                         # 风铃广场
        for a,c,h in((.4,'pc1',1),(.9,'pc2',.7),(1.3,'pc3',1),(2.2,'pc5',1),(2.5,'pc1',.7),(3.4,'pc2',1)):x,y=-5+13*math.cos(a+.6),-65+13*math.sin(a+.6);P_(x,y,H(x,y),a,c,h=h,ear=1+int(a*3)%3)
    if ok(*SC,80):                             # 小学：球都系着绳子
        for a,b,c in((-1,-3,'dr0'),(3,1,'dr1'),(-4,2,'dr2')):
            x,y=SC[0]+a,SC[1]+b;z=H(x,y);P_(x,y,z,a,'pc%d'%(abs(a)%3+1),h=.72,ear=1+abs(b)%3);X=(x+1.6,y-.6,z+1.9);ball(c,X,.17,1,12);E['rope']('rib',(x+.2,y,z+.55),X,.25,.01,8)
    if ok(-51,-237,90):                        # 集雨塔旁边的雾网：云穿过去，水珠挂在网上滴进石槽
        for i in range(5):
            x,y=-66+i*5.2,-222+i*1.0;z=H(x,y);f=Fr(x,y,.2,z);[f.cyl('po',(e*2.2,0,-.5),(e*2.2,0,3.6),.07,7) for e in(-1,1)];f.cyl('po',(-2.2,0,3.55),(2.2,0,3.55),.04,6)
            for j in range(23):u=-2.15+j*.195;f.box('rib',u,-.006,1.0,u+.03,.006,3.5)
            for j in range(13):f.box('rib',-2.2,-.006,1.0+j*.2,2.2,.006,1.025+j*.2)
            f.box('ed',-2.3,-.25,.35,2.3,.25,.62);f.box('wtr',-2.2,-.17,.6,2.2,.17,.64)
    if VW in SL:
        E['folk'](VW,[(9,.6,'pc1'),(10.5,-.3,'pc5'),(18,-.5,'pc2'),(27,.4,'pc3')])
        L=SL[VW]
        if '阶' not in VW:
            for _ in range(int(L.length*1.2)):
                x,y,tx,ty=nm(L,R.uniform(0,L.length));o=R.choice([-1,1])*(W[VW]/2+R.uniform(.1,1.1));x,y=x-ty*o,y+tx*o
                if ok(x,y,48):oas.tuft(R.choice(['rt1','rt2','fol']),(x,y,H(x,y)-.02),R.uniform(.12,.34),R)

DOTS=[(n,7,['#7a5d45'],.4,'dot') for n in('流云阶','望云阶','日出阶','星图阶','纸鸢阶','北风阶')]
CHG=[('圆的白房子','山上风大，房子盖成圆角，风从旁边滑过去。屋顶像斗笠，雨水流进一圈铜槽，再流进门边的石缸','s',('中环',.35)),('六条石阶','一边一根绳，云来的时候牵着走；一边一条水沟，雨水顺着流','s',('流云阶',.35)),('门口的风铃','每家的声音不一样，云里看不见路，听着就知道到家了','s',('上环',.55)),('菜地','石头围成一小块一小块，按坡一级一级，在屋子旁边','s',('下环',.8)),('风铃塔','原地：普通的圆塔，屋檐下一圈小风铃，大风铃拿掉','b',13),('集雨塔和雾网','塔不动，旁边五张网，云穿过去，水珠滴进石槽','p',(-51,-237)),('星象学院','原地，圆楼，屋顶的大星球仪拿掉','b',16),('纸鸢小学','原地，球都系着绳子','p',(-166,120))]
MD="""# 云端城市：云里走路

不靠放大的东西。大风铃、大星球仪、大纸鸢、五层圆拱全部拿掉。路、台阶、地形、房子的位置和每一处设施都不动。

## 样子从哪里来
这座城在半山腰，下面的山谷常年是云。云每天都会漫上来，一来就看不见路，风也大，山上又没有河。住在这里的人慢慢想出几个办法：房子盖成圆的，风从旁边滑过去；屋顶收雨水；石阶边拉一根绳，云来了牵着走；每家门口挂一只声音不同的风铃，听着就知道到家了。

## 房子
- 圆的，或者方的但四个角都是圆的，照地图原来的大小和形状。底下是灰石头，墙是抹得不太平的白灰泥，有的带一点粉、浅蓝、淡紫或奶黄，都很淡。
- 屋顶像斗笠，少数是圆顶。小石片铺的，蓝灰、灰紫、青灰。屋檐一圈铜槽，长了绿锈，一根铜管把水接进门边有木盖的石缸。
- 大约四成是两层，楼上缩进去一圈，留出来的地方种菜。
- 窗小，圆头，石框。门是圆头木门，颜色鲜明，每家不同：红、黄、蓝、绿、紫、青。云里先看见的就是门的颜色。
- 门边一只风铃，三四十厘米，竹管、铜管或木片，声音每家不同。另一边一盏小灯。

## 每个地方
- **六条石阶：** 真的一级一级。一边是木桩和绳，每隔几根桩挂一只更小的铃，手碰到绳就会响。另一边是窄水沟，下雨时水流下来。
- **上环、中环、下环：** 旧石板路，矮石墙，墙不高，看得到下面的云。
- **风铃塔：** 普通的圆塔，照地图的高度，屋檐下挂一圈小风铃。广场空着，坐的人不多。
- **集雨塔：** 旁边立五张雾网，三米半高。云穿过网，水珠滴进石槽。
- **纸鸢小学：** 圆的教室，圆顶。球都系着绳子，不然会掉到云里。
- **星象学院、别的圆塔、天边栈道、缆车站、悬空花园：** 照原来的，用同一种墙和屋顶。

## 树、地、云
- 风总从西边来，树都往东歪，不高，树冠偏在一边。
- 草地，房子边有石头围的小菜地。城外的山往上变成灰石头，最高处有雪。
- 云海在城的西南下方，比最低的房子低一点，慢慢动。有时候漫上来，把下环以下盖住一会儿。

跟别的地方分开：盐湾和盐田村是白的方屋，风沙驿是土圆顶，这里是白灰泥圆屋加石片斗笠顶。

图是大概的样子，细节由 Codex 决定。
"""

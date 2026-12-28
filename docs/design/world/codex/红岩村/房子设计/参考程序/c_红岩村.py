import math,random
import cun,fang,oas,shu
import numpy as np
TITLE='红岩村'
P=dict(org=(15130,6900),land='#c2946a',verge='#a39a62',chip='#a85f41',shd=.36,trees=['bush','bush','round'],wood=-.25,horizon='#c08058',sea=False,cut='红岩村',ts=.7,sky=('#6a9cc4','#f0dcc0'),
pc=dict(park='#c4a06e',garden='#c9a673',jgarden='#c9a673',court_d='#cf9d72',walk='#cfa27a',court='#cfa27a',green='#b5a566',pkwalk='#cda078'),rc={'人行道石板':'#cfa680','巷子':'#c9966c','步道红砖':'#b9775a','柏油（大街）':'#b08a70'},
sun={'主街':(250,26),'金线巷':(262,30),'晒碗巷':(235,38),'画盘巷':(262,26),'崖边巷':(290,18),'峡谷':(310,30),'龙窑':(300,22),'高处':(250,34),'陶窑':(230,34)},
pave=[(n,'shard',(0,1),None) for n in('金线巷','晒碗巷','画盘巷','崖边巷')]+[('主街','shard',(0,1),12.4)])
cun.bank(P);P['trees']=['round','round','cactus']
ALIAS={'金线巷':(15040,6925),'晒碗巷':(15065,6995),'画盘巷':(15059,7038)}
CUT={'主街':('东望公路',(15022,6862),(15246,6992),1)}
STY=dict(kind='adobe',walls=['#cf9a5e'],paint=['#3f6f74'],trim='woodd',base='basec',fence='woodd',hedge='leaf3',two=.12)
V={'主街':('主街',.27,22,-3.2,1.75,2.4,20,60),'金线巷':('金线巷',.6,-24,-.3,1.7,2,20,60),'晒碗巷':('晒碗巷',.3,26,.4,1.7,2,20,60),'画盘巷':('画盘巷',.25,24,.4,1.7,2.2,20,60),'崖边巷':('崖边巷',.5,30,.3,1.75,2,20,75),'崖边巷夜':('崖边巷',.55,26,.3,1.7,2,20,60),'龙窑':((-134.5,-131.5,1.8),(-117,-133.6,2.3),18,(-118,-131),58),'龙窑夜':((-134.5,-131.5,1.8),(-117,-133.6,2.3),18,(-118,-131),58),'峡谷':((92,-168,2.6),(48,-82,-9),24,(60,-100),90),'主街2':('主街',.5,24,2.2,1.8,2.6,20,60),'主街3':('主街',.62,-24,-2.5,1.8,2.4,20,60),'金线巷2':('金线巷',.6,-24,-.3,1.7,2,20,60),'高处':((-150,190,95),(20,-10,0),28,None,0)}
FAR=420
STRATA=['#9a5a44','#a8674c','#b27a5a','#8f4f3e','#b98a68','#9f6049','#c9a582','#8a4c3c','#ad7253','#a5694f']
def GROUND(im,b,H):           # 陡的地方露出一层一层的红岩
    from PIL import Image
    k=3;w,h=max(2,im.size[0]//k),max(2,im.size[1]//k);X,Y=np.meshgrid(np.linspace(b[0],b[2],w),np.linspace(b[1],b[3],h));Z=H(X,Y);e=1.5;gx,gy=(H(X+e,Y)-H(X-e,Y))/(2*e),(H(X,Y+e)-H(X,Y-e))/(2*e);s=np.hypot(gx,gy);a=np.clip((s-.3)/.4,0,.9)
    z=Z+1.2*np.sin(X*.021)+.8*np.sin(Y*.03+1)+.35*np.sin(X*.17+Y*.11);r=np.random.RandomState(4);cut=np.cumsum(r.uniform(.8,5.5,120));cut-=0;i=np.searchsorted(cut,z-60)%200;pal=np.array([[int(c[j:j+2],16) for j in(1,3,5)] for c in STRATA],float);ix=r.randint(0,len(pal),400);col=pal[ix[i]]*(.96+.04*np.sin(z*2.3))[...,None]
    L=Image.fromarray(col.clip(0,255).astype('uint8')).resize(im.size,Image.BICUBIC);M=Image.fromarray((a*255).astype('uint8')).resize(im.size,Image.BICUBIC);im=im.convert('RGB');im.paste(L,(0,0),M);return im
def MATS(E):
    m=E['mat'];v=.12;NI=E['NIGHT']
    for n,c in(('w0','#d6b186'),('w1','#cda276'),('w2','#e2c9a0'),('w3','#c18a66'),('w4','#d9b594'),('b0','#b5694a'),('b1','#e8cfa4'),('b2','#c79255'),('b3','#b07a68')):m(n,c,'earth',var=v)
    for n,c,k in(('ro','#b56a48','#9d5637'),('ro1','#a65d40','#8d4b32'),('ro2','#c27c56','#aa6844'),('kb','#a0533a','#87422d')):m(n,c,'brick',k,bw=.24,rh=.09,mt=.012,mc='#d0a680',var=.2)
    m('st','#9a5e46','stone','#87503b',bw=.8,rh=.24,mt=.03,mc='#6b3f30',var=.16);m('ea2','#c98f62','earth',var=.1)
    for i,c in enumerate(('#a9775a','#8f5f48','#b98866','#7d5444')):m('sg%d'%i,c,var=.16)
    for n,c in(('dark','#2a1c16'),('soot','#3a2a24'),('po','#6d4c36'),('po2','#8b6748'),('raw','#cdb496'),('raw2','#bfa283'),('ter','#b5653f'),('ter2','#c98258'),('ash','#8f867a')):m(n,c,var=.12)
    m('gl0','#3f6f74',rough=.25,var=.12);m('gl1','#6b8f6a',rough=.25,var=.12);m('gl2','#d9b98a',rough=.35,var=.08);m('gl3','#5a3a2c',rough=.25,var=.1);m('d0','#4f7376',var=.14);m('d1','#7a4f36',var=.14);m('d2','#8c3f2c',var=.12)
    m('win2','#5a4638' if not NI else '#ffb050',rough=.3,var=0,**(dict(em=.4) if NI else {}));m('fire','#ff9a3c',var=0,em=3 if NI else .8)
    m('bsh','#8d8a50',var=.2);m('bsh2','#a39a5c',var=.2)
SV=BASE=dict(wall=['w0','w1','w2'],roof=['ro','ro1'],shape='shed',base='st',plinth=.5,h=2.7,pitch=.12,trim='po',door=['d1'],chim=None,fascia='po',soffit='po2',shedw='po2',fl2=0)
def vault(f,m,c,s,v0,v1,z,rise,wm,th=.15,n=12,over=.0,ends=True,along=False,front='w0'):
    # 砖拱：跨度 s，从 v0 到 v1；along 时沿 u 方向
    F=(lambda a,l,h:f(a,l,h)) if not along else (lambda a,l,h:f(l,a,h));E=f.__class__
    A=[(c-s/2*math.cos(math.pi*i/n),z+rise*math.sin(math.pi*i/n)**.85) for i in range(n+1)];O=[(c-(s/2+th)*math.cos(math.pi*i/n),z-.0+(rise+th)*math.sin(math.pi*i/n)**.85) for i in range(n+1)]
    q=lambda m,Q:FA(m,[F(*p) for p in Q])
    for (a,b),(d,e) in zip(O,O[1:]):q(m,[(a,v0,b),(a,v1,b),(d,v1,e),(d,v0,e)])
    if ends:
        for v,sg in((v0,-1),(v1,1)):
            t=.16;B=[(c-(s/2+.02)*math.cos(math.pi*i/n),z+(rise+.26)*math.sin(math.pi*i/n)**.85) for i in range(n+1)]   # 两头的墙比拱高一点
            q(front if v==v1 else wm,[(a,v+sg*t,b) for a,b in B]);q(wm,[(a,v-sg*.12,b) for a,b in B])
            for (a,b),(d,e) in zip(B,B[1:]):q('b1' if v==v1 else wm,[(a,v+sg*t,b),(a,v-sg*.12,b),(d,v-sg*.12,e),(d,v+sg*t,e)])
def arch(f,P,m,t,z,w,h,o=0,fr=None,g=.02):         # 拱形的门窗
    r=w/2
    if fr:FAN(f,P,fr,t,z-.0,r+.13,h+.13,g+o)
    FAN(f,P,m,t,z,r,h,g+o+.03)
def FAN(f,P,m,t,z,r,h,o):
    s=h-r;Q=[(t-r,z),(t+r,z)]+[(t+r*math.cos(a*math.pi/12),z+s+r*math.sin(a*math.pi/12)) for a in range(13)];FA(m,[f(*P(a,o),b) for a,b in Q])
    for (a,b),(c,d) in zip(Q,Q[1:]+Q[:1]):FA(m,[f(*P(a,o),b),f(*P(a,-.05),b),f(*P(c,-.05),d),f(*P(c,o),d)])
def vessel(f,u,v,z,s,m,k=0):                     # 几种坛子
    p=[[(.16,0),(.34,.2),(.38,.45),(.26,.68),(.15,.76),(.19,.84)],[(.12,0),(.2,.12),(.42,.5),(.36,.75),(.2,.9),(.24,.98)],[(.2,0),(.26,.3),(.24,.7),(.13,.95),(.16,1.05)],[(.14,0),(.3,.14),(.42,.34),(.44,.38)]][k%4]
    for i,((a,b),(c,d)) in enumerate(zip(p,p[1:])):f.cyl(m if not isinstance(m,tuple) else m[0 if i<2 else 1],(u,v,z+b*s),(u,v,z+d*s),a*s,14,c*s,False)
    f.cyl('dark',(u,v,z+p[-1][1]*s-.05*s),(u,v,z+p[-1][1]*s-.04*s),p[-1][0]*s*.92,14)
def house(E,q):
    global FA;FA=E['face'];role=q['role']
    if q['kind']=='kiln':return kiln(E,q)
    if role=='canopy' or(role=='shed'):E['C'].SV=BASE;return fang.house(E,q)
    R=random.Random(int(q['x0']*31+q['y0']*17));near=E['nr'](q['x'],q['y'],60);det=E['nr'](q['x'],q['y'],150);NI=E['NIGHT'];f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.05);w,d=q['w'],q['d'];hw,hd=w/2,d/2;shop=role=='shop' and q['main']
    wm=R.choice(['w0','w0','w1','w1','w2','w3','w4']);rm=R.choice(['ro','ro','ro1','ro2']);H=2.75 if role!='wing' else 2.35;fl=2 if q['fl']>1 and w>5 else 1
    al=(R.random()<.3 or role=='wing') and w>=d*.9 and not shop;L,D=(d,w) if al else (w,d);n=max(1,round(L/4.0));s=L/n;rise=s*.36
    f.box('st',-hw-.14,-hd-.14,-6,hw+.14,hd+.14,R.choice([.35,.55,.9]));f.box(wm,-hw,-hd,0,hw,hd,H)
    k=0;z=R.uniform(.9,1.3)                      # 每次补墙用的泥不是同一个坑里挖的
    while z<H-.3 and k<R.choice([1,1,2,3]):
        t=R.uniform(.12,.5);o=.012+.006*k;f.box(R.choice(['b0','b1','b2','b3','w2','w3']),-hw-o,-hd-o,z,hw+o,hd+o,min(H-.05,z+t));z+=t+R.uniform(.15,.7);k+=1
    top=H;hi=R.randrange(n) if fl>1 else -1
    for i in range(n):
        c=-L/2+(i+.5)*s;zz=H
        if i==hi:
            zz=H+2.3;b=(-hw,c-s/2,hw,c+s/2) if al else (c-s/2,-hd,c+s/2,hd*.45);f.box(wm,b[0],b[1],H-.2,b[2],b[3],zz);v1=(D/2 if al else hd*.45);v0=-D/2
        else:v0,v1=-D/2,D/2
        vault(f,rm,c,s-.1,v0+.12,v1-.12,zz,rise,wm,along=al,front=wm)
        if not det:continue
        if al:
            for e in(-1,1):P_=fang.face_(f,'r' if e>0 else 'l',hw+.04,hd);t=-c if e>0 else c;arch(None or f,P_,'win2',t,zz-.75 if i==hi else 1.0,.8,1.25,.0,'b1') if s>2.6 and i!=hi else None;pots(f,P_,t,zz+rise*.32,R)
        else:
            P_=fang.face_(f,'f',hw,(hd if i!=hi else hd*.45)+.04);pots(f,P_,c,zz+rise*.34,R)
            if i==hi:arch(f,P_,'win2',c,H+.55,1.0,1.45,0,'b1')
        f.cyl('sg0',f_l(al,c,-D*.3,zz+rise),f_l(al,c,-D*.3,zz+rise+.55),.17,10,.14) if i==0 and R.random()<.5 else None
    if not det:return
    dm=R.choice(['d0','d0','d1','d1','d2']);P=fang.face_(f,'f',hw,hd);cs=[-L/2+(i+.5)*s for i in range(n)] if not al else [(-.5+(i+.5)/max(2,round(w/3)))*w for i in range(max(2,round(w/3)))];di=R.randrange(len(cs)) if role!='wing' else -1
    for i,c in enumerate(cs):
        if shop:
            W_=min(s-1.0,2.9)
            if i==di:arch(f,P,dm,c,0,1.15,2.3,.0,'b1');continue
            arch(f,P,'win2',c,.55,W_,1.95,0,'b1')
            for j in(-1,1):fang.B(f,P,'po',c+j*W_/6-.035,.02,.55,c+j*W_/6+.035,.08,2.2)
            fang.B(f,P,'st',c-W_/2-.2,.0,0,c+W_/2+.2,.75,.5)
            if near:
                for j in range(int(W_/.42)):vessel(f,c-W_/2+.25+j*.42,hd+.38+R.uniform(-.1,.12),.5,R.uniform(.35,.75),R.choice(['ter','ter2','gl2',('ter','gl0'),('ter2','gl1'),'gl3','raw']),R.randrange(4))
        elif i==di:arch(f,P,dm,c,0,1.1,2.25,0,R.choice(['b1','b1','w2']));fang.B(f,P,'st',c-.8,0,-.8,c+.8,.5,.1)
        else:arch(f,P,'win2',c,.95,.95,1.3,0,'b1');fang.B(f,P,'po',c-.02,.04,.95,c+.02,.08,2.2);R.random()<.4 and near and vessel(f,c,hd+.16,.98,.3,R.choice(['ter','gl2','gl0']),R.randrange(3))
    for sd,l in(('l',d),('r',d)):
        if not al and l>4:P_=fang.face_(f,sd,hw,hd);[arch(f,P_,'win2',t,1.1,.75,1.05,0,'b1') for t in((0,) if l<8 else(-l/4,l/4))]
    if near and role!='wing' and not shop:
        for _ in range(R.choice([0,2,3,5])):u=R.choice([-1,1])*hw*R.uniform(.55,1);p=f(u,hd+R.uniform(.5,1.1),0);g=E['Fr'](p[0],p[1],0,E['H'](p[0],p[1]));vessel(g,0,0,0,R.uniform(.5,1.05),R.choice(['ter','ter2','ter',('ter','gl0'),'gl3']),R.randrange(4))
    if q['name'] in('陶窑','金线陶窑'):f.cyl('kb',(-hw*.55,-hd*.5,H),(-hw*.55,-hd*.5,H+3.6),.75,18,.5);f.cyl('soot',(-hw*.55,-hd*.5,H+3.6),(-hw*.55,-hd*.5,H+3.66),.42,16)
def f_l(al,a,l,z):return (l,a,z) if al else (a,l,z)
def pots(f,P,t,z,R):                             # 拱下面嵌三五个烧歪的罐子，口朝外，通风
    n=R.choice([1,3,3,5])
    for i in range(n):
        u=t+(i-(n-1)/2)*.34;zz=z-abs(i-(n-1)/2)**2*.05
        for m,r,o in(('ter2',.13,.05),('dark',.09,.056)):FA(m,[f(*P(u+r*math.cos(a*math.pi/6),.14+o),zz+r*math.sin(a*math.pi/6)) for a in range(12)])
def dome(E,x,y,z,r):
    f=E['Fr'](x,y,2.6,z);f.cyl('st',(0,0,-2),(0,0,.4),r+.1,24);f.cyl('kb',(0,0,.4),(0,0,1.3),r,24);f.ball('kb',(0,0,1.3),r,.85,24);f.cyl('kb',(0,0,1.2+r*.8),(0,0,2.1+r*.85),.32,12,.26);arch(f,fang.face_(f,'f',0,r-.08),'soot',0,0,1.0,1.5,.12,'kb')
def kiln(E,q):
    i=q['id'];R=random.Random(7);H=E['H']
    G=[((-126,-137),(-85,-126),(2133,2135)),((95.5,22),(138.5,10),(16565,16567))]
    if i in(2138,2253):return dome(E,q['x'],q['y'],q['z'],2.6 if i==2138 else 1.9)
    for A,B,(a,mid) in G:
        if i!=mid:continue
        if H(*A)>H(*B):A,B=B,A                   # 低的一头是火口
        l=math.dist(A,B);an=math.atan2(B[1]-A[1],B[0]-A[0]);n=14;W_=1.75
        z=[max(H(A[0]+(B[0]-A[0])*t/n+ex*3*math.sin(an),A[1]+(B[1]-A[1])*t/n+ex*3*math.cos(an)) for ex in(-1,0,1)) for t in range(n+1)]
        for k in range(n+1):z[k]=max(z[k],z[0]+k/n*max(2.2,H(*B)-H(*A)))
        P=[E['Fr'](A[0]+(B[0]-A[0])*k/n,A[1]+(B[1]-A[1])*k/n,an,z[k]) for k in range(n+1)];K=10;S=[(W_*1.12,-3),(W_*1.12,.5)]+[(W_*math.cos(math.pi*j/K),.55+1.75*math.sin(math.pi*j/K)) for j in range(K+1)]+[(-W_*1.12,.5),(-W_*1.12,-3)]
        for a_,b_ in zip(P,P[1:]):
            for (y0,h0),(y1,h1) in zip(S,S[1:]):FA('st' if h0<=.5 and h1<=.55 else 'kb',[a_(0,y0,h0),b_(0,y0,h0),b_(0,y1,h1),a_(0,y1,h1)])
        for f_ in(P[0],P[-1]):FA('kb',[f_(0,*s_) for s_ in S])
        g=P[0];Fq=lambda t,o:(-o,t);arch(g,Fq,'fire',0,.25,.9,1.05,.05,'soot');E['lamp'](g(-1.2,0,.9),260 if E['NIGHT'] else 90,'#ff8a34',.4)
        for k in range(1,n):
            f_=P[k]
            for e in(-1,1):
                Pq=lambda t,o,e=e:(t*e*-1,e*(W_*1.0+o))
                if k%4==2:arch(f_,Pq,'soot',0,.05,.85,1.6,.12,'kb')
                else:
                    y=e*W_*.8;f_.cyl('soot' if (k+e)%3 else 'fire',(0,y,1.62),(0,y+e*.12,1.7),.1,10)
        t=P[-1];t.box('kb',-.9,-1.1,0,.5,1.1,2.9);t.cyl('kb',(-.2,0,2.9),(-.2,0,4.6),.6,14,.45);t.cyl('soot',(-.2,0,4.6),(-.2,0,4.65),.38,14)
        for k in range(3,n-1,3):                 # 上半截有木棚遮雨
            a_,b_=P[k],P[k+3] if k+3<=n else P[n];lb=3*l/n
            for e in(-1,1):a_.cyl('po',(0,e*3.0,-1.5),(0,e*3.0,2.9),.1,7)
            for e in(-1,1):
                Q=[a_(-.3,e*3.7,2.75),a_(lb+.1,e*3.7,2.75+z[min(n,k+3)]-z[k]),a_(lb+.1,0,3.85+z[min(n,k+3)]-z[k]),a_(-.3,0,3.85)];FA('ro2',Q);FA('po2',[(x,y,h-.1) for x,y,h in Q][::-1])
        for e in(-1,1):                          # 柴、出窑的缸
            for k in(1,4,7,10):
                f_=P[k];y=e*3.4;zz=lambda u:H(*f_(u,y,0)[:2])-f_(0,0,0)[2]
                if (k+e)%2:
                    for a_ in range(7):
                        for h in range(4):f_.cyl('po2' if (a_+h)%3 else 'po',(-1+a_*.24,y-.45,zz(0)+.12+h*.2),(-1+a_*.24,y+.45,zz(0)+.12+h*.2),.1,7)
                else:
                    for a_ in range(9):u,v=R.uniform(-1.4,1.4),y+e*R.uniform(-.3,1.2);p=f_(u,v,0);g=E['Fr'](p[0],p[1],0,H(p[0],p[1]));vessel(g,0,0,0,R.uniform(.55,1.1),R.choice(['ter','ter2','gl3',('ter','gl0'),'raw']),R.randrange(4))
HOUSE=house
def FENCE(E,f,L_,z0,z1,ht):                      # 院墙是用烧旧的匣钵一个个垒的
    global FA;FA=E['face'];R=random.Random(int(L_*91+z0*37));p=f(L_/2,0,0);D=math.hypot(p[0]-E['cam'][0],p[1]-E['cam'][1]);h=ht*R.uniform(.85,1.25)
    if D>55:f.quad('sg0',[(0,-.12,z0-.3),(L_,-.12,z1-.3),(L_,-.12,z1+h),(0,-.12,z0+h)]);f.quad('sg0',[(0,.12,z0-.3),(L_,.12,z1-.3),(L_,.12,z1+h),(0,.12,z0+h)]);f.quad('sg2',[(0,-.12,z0+h),(L_,-.12,z1+h),(L_,.12,z1+h),(0,.12,z0+h)]);return
    r=.165;n=max(1,int(L_/(2*r)));k=max(2,round(h/.24))
    f.quad('ea2',[(0,0,z0-.3),(L_,0,z1-.3),(L_,0,z1+h*.9),(0,0,z0+h*.9)])
    for i in range(n):
        u=(i+.5)*L_/n;z=z0+(z1-z0)*u/L_-.1
        for j in range(k-(R.random()<.12)):f.cyl(R.choice(['sg0','sg0','sg1','sg2','sg3']),(u+R.uniform(-.01,.01),R.uniform(-.02,.02),z+j*.24),(u,0,z+j*.24+.225),r*.97,10,r*.93)
        if R.random()<.05:oas.tuft('bsh',f(u,0,z+k*.24),.22,R)
def HEDGE(E,f,L_,z0,z1,ht):FENCE(E,f,L_,z0,z1,ht)
def ROUND(E,x,y,z,s):                            # 干地的矮树：金合欢，伞一样平，叶子疏
    if s<.8 or (int(x*7+y*3)%3):
        R=random.Random(int(x*5+y))
        for i in range(5):
            a=R.uniform(0,6.28);E['ball']('bsh' if i%2 else 'bsh2',(x+.4*math.cos(a),y+.4*math.sin(a),z+.25),R.uniform(.25,.5),.7,7,.15)
        return
    shu.broad(E,x,y,z,s*.95,h=3.0,r=2.7,core=.3,flat=.25,ms=('bsh2','rt2','rt1','rt1'),leaf=.2,dens=.8)
PALM=ROUND
def PRE(E):MATS(E);oas.mats(E);shu.mats(E,('#66763c','#7d8c4a','#959c58','#5a6936'))
def board(E,x,y,a,R,n=3,L=2.6):                  # 晾坯的木架：碗和罐子是湿的泥色
    H=E['H'];f=E['Fr'](x,y,a,H(x,y))
    for u in(-L*.45,L*.45):f.box('po',u-.05,-.22,-.3,u+.05,.22,.3+n*.42)
    for h in range(n):
        z=.35+h*.42;f.box('po2',-L/2,-.24,z,L/2,.24,z+.05);k=R.randrange(4);s=[.32,.3,.3,.42][k];m=R.choice(['raw','raw','raw2'])
        for i in range(int(L/.38)):
            if R.random()<.12:continue
            for v in(-.11,.11):vessel(f,-L/2+.22+i*.37,v,z+.05,s*R.uniform(.9,1.05),m,k)
def things(E):
    global FA;FA=E['face'];H,Fr,ok,SL,W=[E[k] for k in('H','Fr','ok','SL','W')];R=random.Random(5);VW=E['VW'].replace('夜','');nm=__import__('streets').nm;P_=E['person']
    side=[]
    if E['NEAR']:
        for i,(x,y) in enumerate(shu.spots(E,[n for n in('主街','金线巷','晒碗巷','画盘巷','崖边巷') if n in SL],19,(.8,3.5),110)):
            if i%3<2:shu.broad(E,x,y,H(x,y),R.uniform(.75,1.05),h=3.1,r=2.9,core=.3,flat=.3,ms=('rt0','rt1','rt2','rt3'),leaf=.2)
    for n,step,pr in(('晒碗巷',7,.75),('画盘巷',10,.4),('金线巷',11,.4),('主街',17,.5)):
        if n not in SL or not(VW==n):continue
        L=SL[n]
        for i in range(int(L.length/step)):
            x,y,tx,ty=nm(L,i*step+R.uniform(0,3));e=R.choice([-1,1]);w=W[n]/2+(.35 if n!='主街' else -1.2);px,py=x-ty*w*e,y+tx*w*e
            if R.random()>pr or not ok(px,py,60):continue
            board(E,px,py,math.atan2(ty,tx)+(0 if e>0 else math.pi),R,R.choice([2,3,3]))
    if VW in SL:
        L=SL[VW];E['folk'](VW,[(9,.7,'pc3'),(10,-.1,'pc1'),(18,-.8,'pc5'),(25,.5,'pc2')])
        for _ in range(int(L.length*2.2)):
            x,y,tx,ty=nm(L,R.uniform(0,L.length));o=R.choice([-1,1])*(W[VW]/2+R.uniform(-.2,.8));x,y=x-ty*o,y+tx*o
            if ok(x,y,50):oas.tuft(R.choice(['bsh','bsh2']),(x,y,H(x,y)-.02),R.uniform(.1,.26),R)
    if VW=='龙窑':
        for k in range(4):board(E,-121+k*5.2,-127+k*1.4,.27,R,3,3.4)
        for x,y,c in((-129.5,-134,'pc3'),(-121,-129.5,'pc1'),(-112,-127.5,'pc5')):P_(x,y,H(x,y),R.uniform(0,6),c,ear=R.randint(1,3),skin='sk%d'%R.randint(1,4))

DOTS=[('晒碗巷',11,['#e3c49a'],.6,'dot'),('画盘巷',12,['#e3c49a'],.6,'dot'),('金线巷',12,['#e3c49a'],.6,'dot')]
CHG=[('砖拱屋顶的房子','村里的人会砌窑，盖房子也照砌窑的办法，屋顶是一道一道砖拱','s',('金线巷',.6)),('匣钵院墙','烧窑用旧的圆钵，一个个垒成矮墙，位置照原来的院墙','s',('晒碗巷',.3)),('晒碗的木架','巷子边，湿的碗和罐子在上面晾干','s',('晒碗巷',.55)),('西边的长窑','五节接成一条真的长窑，三米高，一头是火口，一头是烟囱，龙头拿掉','bb',(2135,2133,2134,2136,2137)),('陶窑','原地，屋后一根普通大小的砖烟囱','b',2013),('崖边巷','房子后面就是峡谷，一层一层的红岩露出来','s',('崖边巷',.62)),('主街','踩实的红土，碎陶片混在土里，店门口的石台上摆坛子','s',('主街',.42))]
MD="""# 红岩村：照砌窑的办法盖房子

不靠放大的东西。龙头窑、九米宽的大碗、大陶罐叠成的门、加高的窑筒全部拿掉。路、房子的位置和每一处设施都不动。

## 样子从哪里来
这里没有大树，盖不起木头屋顶。村里的人最会的是砌窑，所以屋顶也照砌窑的办法，用砖砌成一道一道的拱。墙用泥抹，每次补墙用的泥不是同一个坑里挖的，颜色差一点，一条一条留下来，看着就像后面峡谷里的岩层。

## 房子
- 一层为主，偶尔一间有两层。一间小屋一道拱，大一点的两三道拱并排。拱顶是红砖，前面的墙比拱高一点，边上抹白泥。
- 墙脚是红岩石，墙是土黄、米色、淡红，每面墙一两条别的泥色，不要更多。
- 门窗是拱形的，门有旧蓝绿色和木色。拱下面嵌三五个烧歪的罐子，口朝外，用来通风。
- 院墙是匣钵墙：烧窑时装碗的圆钵，用旧了就垒成矮墙，高低不齐，缝里长草。

## 每个地方
- **主街：** 踩实的红土路，碎陶片混在土里。店的拱门开得大，门前石台上摆自己烧的坛子，都是平常大小。
- **金线巷、晒碗巷、画盘巷：** 安静，住人。晒碗巷的木架最多，湿的碗在上面晾。金线巷的名字留着，补碗的事在裂冰修补铺里看得到。
- **崖边巷：** 靠北一排房子的后面就是峡谷。
- **西边的长窑：** 五节连成一条，低的一头是火口，高的一头是烟囱，两侧有小火眼，上半截有木棚。旁边是柴和刚出窑的缸。东边那条同样做法。
- **峡谷：** 陡的地方露出岩层，粗细不一，颜色差得不多。
- **树：** 少，矮而平，叶子疏。

跟沙漠绿洲分开：绿洲是平顶的土屋，这里是砖拱屋顶、红石墙脚、匣钵院墙。

图是大概的样子，细节由 Codex 决定。
"""

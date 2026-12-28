import math,random
import cun,fang,oas,shu
TITLE='热带岛屿'
P=dict(org=(6880,15060),land='#a3b862',trees=['palm','palm','round'],wood=.25,cut='椰风',ts=1.0,pc=dict(beach='#eadbb2',sand='#eadbb2',sandlot='#d9c79c',court='#d9c79c',walk='#dcc9a0'),rc={'人行道石板':'#d9c9a4','巷子':'#dac8a0','柏油（大街）':'#d3c19a','步道红砖':'#d5bf95'},
sun={'椰风路':(255,26),'贝风巷':(230,40),'椰子巷':(250,34),'藤编巷':(265,30),'水上屋':(290,24),'晚风坪':(300,11),'海风食堂':(300,22),'高处':(240,34),'雨水场':(230,40)},
pave=[('椰风路','soil',(0,1),None),('贝风巷','soil',(0,1),None),('藤编巷','soil',(0,1),None),('椰子巷','soil',(0,1),None)]+[(n,'soil',(0,1),None) for n in('贝风巷一巷','贝风巷二巷','贝风巷三巷','藤编巷一巷','椰子巷一巷')])
cun.bank(P)
STY=dict(kind='pl',walls=['#e6dccb'],paint=['#5f7f6a'],fence='wood',base='wall',hedge='leaf3',two=.0)
V={'椰风路':('椰风路',.42,32,2.4,1.8,2.4,22,65),'贝风巷':('贝风巷',.32,30,.6,1.75,2.6,20,60),'椰子巷':('椰子巷',.3,30,.5,1.75,2.2,20,60),'藤编巷':('藤编巷',.155,24,.3,1.7,2.8,20,65),'藤编巷夜':('藤编巷',.155,24,.3,1.7,2.8,20,65),
'水上屋':((163,165.6,2.85),(208,177.5,2.7),19,(195,172),75),'水上屋夜':((163,165.6,2.85),(208,177.5,2.7),19,(195,172),75),'晚风坪':((-78.5,178.5,3.3),(-90,164.5,2.5),18,(-88,168),55),'海风食堂':((56.4,-11.4,2.75),(66.5,3,2.9),17,(63,-4),60),'雨水场':((-40,-136,2),(-64,-162,3),22,(-54,-150),55),'高处':((-150,560,230),(40,60,0),26,None,0)}
def MATS(E):
    m=E['mat'];v=.1;NI=E['NIGHT']
    for n,c in(('w0','#e9e0cd'),('w1','#e8d5c2'),('w2','#dfe0cb'),('w3','#ead9ae'),('w4','#d9e2dc')):m(n,c,var=v)
    for n,c,k in(('v0','#c79a58','#9a7238'),('v1','#d3ab6c','#a67e44'),('v2','#b08a56','#836237'),('v3','#a59676','#7d7056')):m(n,c,'brick',k,bw=.16,rh=.08,mt=.012,mc=k,var=.14,**(dict(em=.09) if NI and n in('v0','v1') else {}))
    for n,c,k in(('ro','#a89d88','#958a74'),('ro1','#978b76','#837862'),('ro2','#b8aa8c','#a39573')):m(n,c,'brick',k,bw=.16,rh=.3,mt=.02,mc='#5f5748',var=.2)
    m('po','#7a5b3c',var=.16);m('po2','#8f7350',var=.16);m('fl','#b08c5c','brick','#a07d4e',bw=2.4,rh=.16,mt=.01,mc='#6f5535',var=.1);m('st','#c9bda2','stone','#bbae92',bw=.55,rh=.3,mt=.035,mc='#94886d',var=v);m('st2','#c9bda2','stone','#bbae92',bw=.55,rh=.3,mt=.035,mc='#94886d',var=v)
    m('dark','#2c241c',var=v);m('in','#8a6a45' if not NI else '#d99a52',var=.15,**(dict(em=.05) if NI else {}));m('jarc','#a8643f',var=.14);m('jard','#8d5236',var=.14);m('lidw','#a08254',var=.1);m('d0','#5f8f8a',var=.14);m('d1','#8a5f3a',var=.12);m('w9','#e4dcc8',var=v);m('ham','#d8c7a0',var=.05);m('ham2','#b86a4a',var=.08)
    for i,c in enumerate(('#5c8a40','#74a04a','#8db458','#4c7838')):m('rt%d'%i,c,var=.2,rough=.7)
    for i,c in enumerate(('#3f7f8f','#c56a45','#e2b254','#ece4cf')):m('cn%d'%i,c,var=.1)
SV=BASE=dict(wall=['w0','w0','w1','w2'],roof=['ro','ro','ro1','ro2'],shape='hip',base='st',plinth=.35,h=2.7,pitch=.36,eave=.8,trim='po',door=['d1','d0'],chim=None,win=(1.1,1.0),shut='v0',shedw='v3',fascia='po',soffit='po2',fl2=0)
def screen(f,Pp,m,t0,t1,z0,z1,a):      # 编的窗板，上边挂着，用一根棍子撑出去
    h=z1-z0;o=math.sin(a)*h;zb=z1-math.cos(a)*h;Q=[(*Pp(t0,.05),z1),(*Pp(t1,.05),z1),(*Pp(t1,.05+o),zb),(*Pp(t0,.05+o),zb)];f.quad(m,Q);f.quad(m,Q[::-1])
    for A,B in((Q[0],Q[3]),(Q[1],Q[2]),(Q[2],Q[3])):f.cyl('po2',A,B,.025,5)
    if a>.3:f.cyl('po',(*Pp((t0+t1)/2,.05),z0),(*Pp((t0+t1)/2,.03+o),zb+.03),.018,5)
def jar(f,u,v,z=0,s=1,lid=True):       # 接雨水的大陶缸
    p=[(.22,0),(.4,.22),(.46,.5),(.4,.78),(.27,.92),(.3,1.0)]
    for (a,b),(c,d) in zip(p,p[1:]):f.cyl('jarc' if (u*7)%2<1.3 else 'jard',(u,v,z+b*s),(u,v,z+d*s),a*s,16,c*s)
    if lid:f.cyl('lidw',(u,v,z+1.0*s),(u,v,z+1.05*s),.33*s,14)
def hammock(f,a,b,R):
    m=R.choice(['ham','ham','ham2']);n=9;C=[]
    for i in range(n+1):
        t=i/n;c=[a[j]+(b[j]-a[j])*t for j in range(3)];c[2]-=.75*math.sin(math.pi*t);C.append((c,.42*math.sin(math.pi*t)**.6))
    l=math.hypot(b[0]-a[0],b[1]-a[1]);nx,ny=-(b[1]-a[1])/l,(b[0]-a[0])/l
    for (c,w),(d,x) in zip(C,C[1:]):
        for e in(-1,1):
            Q=[(c[0],c[1],c[2]-.12),(d[0],d[1],d[2]-.12),(d[0]+nx*x*e,d[1]+ny*x*e,d[2]+.1),(c[0]+nx*w*e,c[1]+ny*w*e,c[2]+.1)];f.quad(m,Q);f.quad(m,Q[::-1])
def rooftwo(f,S,rm,w,d,z):             # 两层屋顶，热气从中间的缝里走掉
    fang.roof(f,S,rm,w,d,z,w>=d,'hip','po2');ph=min(w,d)*S['pitch']
    if min(w,d)>5 and random.Random(int(w*991+d*77)).random()<.6:
        k=min(w,d)*.36;W=(w-min(w,d)+k,k) if w>=d else (k,d-min(w,d)+k);zz=z+ph-k*S['pitch']+.42;f.box('dark',-W[0]/2+.1,-W[1]/2+.1,zz-.6,W[0]/2-.1,W[1]/2-.1,zz);fang.roof(f,dict(S,eave=.42,th=.1),rm,W[0],W[1],zz,W[0]>=W[1],'hip','po2')
def house(E,q):
    role=q['role'];nm=q['name']
    if nm=='海风食堂':return hall(E,q)
    if role not in('home','shop','wing') or max(q['w'],q['d'])>17:E['C'].SV=dict(BASE,ver=1.8 if role not in('shed','ware','canopy') else 0);return fang.house(E,q)
    R=random.Random(int(q['x0']*31+q['y0']*17));near=E['nr'](q['x'],q['y'],62);det=E['nr'](q['x'],q['y'],140);NI=E['NIGHT'];water=q['z']<=1.15 and E['H'](q['x'],q['y'])<.6
    p=.42 if not water else .3;f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.02);w,d=q['w'],q['d'];hw,hd=w/2,d/2;H=2.95 if role!='wing' else 2.6;S=dict(fang.S0,**BASE);rm=R.choice(BASE['roof']);wl=R.choice(['w0','w0','w0','w1','w2','w3','w4']);shop=role=='shop' and q['main'];vv=R.choice(['v0','v0','v1','v2','v3'])
    rooftwo(f,dict(S,eave=1.0 if role!='wing' else .7),rm,w,d,H)
    if water:
        f.box('fl',-hw-.1,-hd-.1,p-.2,hw+.1,hd+.1,p)
        for i in range(int(w/2.4)+1):
            for j in range(int(d/2.4)+1):u,v=-hw+.1+(w-.2)*i/int(w/2.4),-hd+.1+(d-.2)*j/int(d/2.4);f.cyl('po',(u,v,-5),(u,v,p-.1),.12,7)
    else:f.box('st',-hw-.12,-hd-.12,-4,hw+.12,hd+.12,p-.02);f.box('fl',-hw,-hd,p-.02,hw,hd,p+.01)
    if not det:f.box(wl,-hw+.02,-hd+.02,p,hw-.02,hd-.02,1.3);f.box('in',-hw+.05,-hd+.05,1.3,hw-.05,hd-.05,H);return
    fd=hd-min(d*.55,3.6)      # 前面的敞厅，后面是睡觉的房间
    if q['main']:f.box(vv,-hw+.06,-hd+.06,p,hw-.06,fd,H-.05);f.box('dark',-.9 if R.random()<.5 else hw*.3,fd,p,(.0 if R.random()<.5 else hw*.3+.9),fd+.02,p+2)
    else:f.box('in',-hw+.12,-hd+.12,p,hw-.12,hd-.12,H-.05)
    dt=R.choice([-1,1])*w*.17
    for sd,l in(('f',w),('b',w),('l',d),('r',d)):
        Pp=fang.face_(f,sd,hw,hd);n=max(2,round(l/2.1));fr=sd=='f' and q['main'];jd=min(n-1,int((dt+l/2)/l*n))
        for i in range(n+1):t=-l/2+.08+(l-.16)*i/n;fang.B(f,Pp,'po',t-.075,-.14,p-.1,t+.075,.02,H+.05)
        fang.B(f,Pp,'po',-l/2,-.13,H-.14,l/2,.02,H+.02)
        for i in range(n):
            a,b=-l/2+l*i/n+.08,-l/2+l*(i+1)/n-.08
            if fr and (i==jd or shop):
                if shop and i!=jd:fang.B(f,Pp,'fl',a,-.6,p,b,.35,p+.72);near and goods(E,f,Pp,a,b,p+.72,R)
                continue
            fang.B(f,Pp,wl,a-.02,-.12,p-.02,b+.02,-.0,p+.82);fang.B(f,Pp,'po2',a-.02,-.14,p+.82,b+.02,.04,p+.88)
            r=R.random();z0,z1=p+.9,H-.16
            back=sd=='b' or(sd in'lr' and q['main'] and (a+b)/2*(1 if sd=='r' else -1)>-fd)   # 睡觉的一边多半关着
            if r<(.62 if back else .16):screen(f,Pp,vv,a,b,z0,z1,.04)
            elif r<(.95 if back else .78):screen(f,Pp,vv,a,b,z0,z1,R.uniform(.75,1.15))
    if not q['main']:return
    f.box('st',dt-.75,hd+.1,-2,dt+.75,hd+.55,p-.2) if not water else [f.box('po2',dt-.35,hd+.12+k*.2,p-.35-k*.28,dt+.35,hd+.32+k*.2,p-.3-k*.28) for k in range(6)]
    if near and R.random()<(.7 if NI else 1):f.ball('lit',(0,(fd+hd)/2,H-.7),.16,1,10);E['nr'](q['x'],q['y'],45) and E['lamp'](f(0,(fd+hd)/2,H-.9),55 if NI else 40,'#ffbe74',.16)
    if not near:return
    vm=(fd+hd)/2             # 敞厅里的东西
    if not shop:
        u=-math.copysign(w*.22,dt);f.cyl('po2',(u,vm,p),(u,vm,p+.34),.08,7);f.cyl('fl',(u,vm,p+.34),(u,vm,p+.4),.55,16);[f.cyl(R.choice(['cn0','cn1','cn2','cn3']),(u+a_,vm+b_,p+.4),(u+a_,vm+b_,p+.5),.07,9,.12) for a_,b_ in((-.2,.1),(.2,-.1),(.05,.25))]
        for k in range(3):f.cyl(R.choice(['ham2','cn0','ham','cn2']),(u+math.cos(k*2.1)*.95,vm+math.sin(k*2.1)*.8,p),(u+math.cos(k*2.1)*.95,vm+math.sin(k*2.1)*.8,p+.1),.27,12)
        if R.random()<.55 and w>6:hammock(f,(hw-.1,hd-.15,p+1.6),(hw-2.7,fd+.05,p+1.65),R)
        for k in range(3):f.ball('jarc',(-hw+.4+k*.45,fd+.25,p+.18),.17,1.1,9)
    if not water:
        for k in range(R.choice([1,1,2,3])):jar(f,(hw+.55)*(1 if dt<0 else -1),hd-.2-k*1.0,0,R.uniform(.85,1.1))
        if R.random()<.65:oas.leafs and plant(E,f,-math.copysign(hw*.7,-dt),hd+.75,R)
    if R.random()<.35:                # 晾着的布
        a,b=f(-hw*.9,hd+.75,2.5),f(-.4,hd+.75,2.5);oas.line(E,a,b,R,max(3,int(hw)))
def goods(E,f,Pp,a,b,z,R):
    c=(a+b)/2;k=R.choice(['fruit','bask','jar','bask','fruit'])
    for i in range(3):
        t=a+.35+(b-a-.7)*i/2;x,y=Pp(t,-.1)
        if k=='jar':f.cyl(R.choice(['jarc','cn0','cn3']),(x,y,z),(x,y,z+.3),.12,10,.16)
        else:
            f.cyl('v1',(x,y,z),(x,y,z+.24),.2,14,.27)
            if k=='fruit':m=R.choice(['org','lem','rt2','cn1']);[f.ball(m,(x+R.uniform(-.15,.15),y+R.uniform(-.15,.15),z+.28),.085,1,8) for _ in range(9)]
def plant(E,f,u,v,R):         # 大叶子：芋叶、芭蕉
    x,y,_=f(u,v,0);z=E['H'](x,y);h=R.uniform(.9,1.9)
    for i in range(9):
        a=i*2.4;e=R.uniform(.35,1);T=(x+math.cos(a)*.5*e,y+math.sin(a)*.5*e,z+h*(1.1-.5*e));E['cyl']('leaf1',(x,y,z),T,.025,5);c,s=math.cos(a),math.sin(a);l=.55*h;w=.24*h
        for q in(-1,1):Q=[T,(T[0]+c*l*.45-s*w*q,T[1]+s*l*.45+c*w*q,T[2]+.05),(T[0]+c*l,T[1]+s*l,T[2]-.35*l),(T[0]+c*l*.45,T[1]+s*l*.45,T[2]-.06)];E['face']('rt%d'%(1+i%2),Q);E['face']('rt%d'%(1+i%2),Q[::-1])
def hall(E,q):
    print('hall',{k:q[k] for k in('x','y','a','w','d','z')})
    #                # 海风食堂：长长的敞厅，灶在后面，桌子朝海
    S=dict(fang.S0,**BASE);f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.6);w,d=q['w'],q['d'];hw,hd=w/2,d/2;R=random.Random(3);H=3.3;p=.4;f.box('st',-hw-.3,-hd-.3,-4,hw+.3,hd+.3,p-.02);f.box('fl',-hw-.2,-hd-.2,p-.02,hw+.2,hd+.2,p+.01);rooftwo(f,dict(S,eave=1.3),'ro',w,d,H)
    for a in(-1,1):
        n=max(2,round(d/2.8))
        for i in range(n+1):f.cyl('po',(a*(hw-.1),-hd+.1+(d-.2)*i/n,p),(a*(hw-.1),-hd+.1+(d-.2)*i/n,H),.11,8)
        n=max(2,round(w/2.8))
        for i in range(1,n):f.cyl('po',(-hw+w*i/n,a*(hd-.1),p),(-hw+w*i/n,a*(hd-.1),H),.11,8)
    k=1.9;f.box('w0',-hw+.1,-hd+.05,p,hw-.1,-hd+.2,p+1.7);f.box('w0',-hw*.75,-hd+.3,p,hw*.75,-hd+1.2,p+.8)
    for i in range(4):u=-hw*.6+i*hw*.4;f.cyl('dark',(u,-hd+.75,p+.8),(u,-hd+.75,p+1.05),.25,14,.33);i%2==0 and f.ball('w9',(u,-hd+.75,p+1.02),.26,.4,12)
    f.box('fl',-hw*.8,-hd+2.1,p+.85,hw*.8,-hd+2.6,p+.93)
    for i in range(9):f.cyl(R.choice(['cn0','cn1','cn2','cn3']),(-hw*.7+i*hw*.17,-hd+2.35,p+.93),(-hw*.7+i*hw*.17,-hd+2.35,p+1.0),.1,10,.17)
    for v in[x_ for x_ in(-hd+4.6,-hd+7.4,-hd+10) if x_<hd-.7]:table(E,f,-hw*.72,hw*.72,v,p,R)
    if not E['NIGHT']:
        for u in(-3,3):
            for v in(-1,3):E['lamp'](f(u,v,2.6),130,'#fff0d8',1.2)
    for i,(u,v) in enumerate(((-3.4,-hd+5.35),(-2.7,-hd+6.65),(-1.2,-hd+5.35),(2.6,-hd+6.65),(-3.2,-hd+9.25),(1.1,-hd+9.25),(1.8,-hd+9.25))):
        t=f(u,v,p-.2);E['person'](t[0],t[1],t[2],q['a']+(math.pi if (v+hd)%2.8<1.2 else 0),['pc1','pc5','pc2','pc3'][i%4],ear=1+i%3,skin='sk%d'%(1+i%4),h=[.95,.75,1][i%3])
    for u in(-hw*.4,hw*.4):f.cyl('po',(u,hd*.2,H),(u,hd*.2,H-.7),.012,4);f.cyl('v1',(u,hd*.2,H-.95),(u,hd*.2,H-.65),.3,14,.1);f.ball('lit',(u,hd*.2,H-.95),.09,1,8);E['lamp'](f(u,hd*.2,H-1.1),110,'#ffc47a',.12)
def table(E,f,a,b,v,z,R,mats=False,food=1):
    h=.72 if not mats else .36;f.box('fl',a,v-.38,z+h-.05,b,v+.38,z+h);[f.box('po2',u-.05,v-.28,z,u+.05,v+.28,z+h-.05) for u in(a+.3,b-.3)]
    if not mats:[f.box('po2',a+.1,v+e*.72-.14,z+.4,b-.1,v+e*.72+.14,z+.45) for e in(-1,1)];[f.box('po2',u-.05,v+e*.72-.1,z,u+.05,v+e*.72+.1,z+.4) for e in(-1,1) for u in(a+.4,b-.4)]
    for i in range(int((b-a)/.42*food)):
        u=a+.25+i*.42/food;e=R.uniform(-.24,.24);m=R.choice(['cn0','cn1','cn2','cn3','jarc']);r=R.choice([.09,.12,.17]);f.cyl(m,(u,v+e,z+h),(u,v+e,z+h+.07),r*.6,11,r);f.ball(R.choice(['org','rt2','w9','lem','cn1']),(u,v+e,z+h+.06),r*.7,.5,8)
HOUSE=house
def PRE(E):MATS(E);oas.mats(E);shu.cocomats(E);E['mat']('flr','#d95f6a',var=.1);E['mat']('fly','#f0b84a',var=.1)
def PALM(E,x,y,z,s):shu.coco(E,x,y,z,s*.95)
def ROUND(E,x,y,z,s):shu.broad(E,x,y,z,s*1.15,h=3.4,r=3.6)
def HEDGE(E,f,L_,z0,z1,ht):shu.hedge(E,f,L_,z0,z1,ht*1.05,fl=('flr','fly'))
SKIP=[(-92,160,17)]
def raintree(E,x,y,z,s=1,seed=4):     # 雨树：枝往外伸得很宽，叶子薄薄一层，像伞
    R=random.Random(seed);cyl=E['cyl'];tips=[]
    def br(p,d,l,r,n):
        q=p
        for i in range(3):
            d=[d[0]+R.uniform(-.13,.13),d[1]+R.uniform(-.13,.13),d[2]+(-.05 if n<2 else .08)];k=math.sqrt(sum(v*v for v in d));d=[v/k for v in d];t=tuple(q[j]+d[j]*l/3 for j in range(3));cyl('trunk',q,t,r*(1-.12*i),max(6,int(12-n*2)),r*(1-.12*(i+1)));q=t
            if n<=1:tips.append(q)
        if n==0:return
        a0=R.uniform(-.2,.2)
        for e in((-1,1) if n>1 else (-1,0,1)):
            a=math.atan2(d[1],d[0])+e*R.uniform(.35,.65)+a0;up=R.uniform(.12,.4);br(q,[math.cos(a),math.sin(a),up],l*R.uniform(.62,.82),r*.62,n-1)
    cyl('trunk',(x,y,z-.4),(x+.1,y,z+.9*s),.85*s,16,.6*s);cyl('trunk',(x+.1,y,z+.9*s),(x+.15,y,z+2.5*s),.6*s,16,.58*s)
    for i in range(6):a=i*1.05+R.uniform(-.2,.2);E['ball']('trunk',(x+.75*s*math.cos(a),y+.75*s*math.sin(a),z+.05),.33*s,.8,9);br((x+.15,y,z+2.35*s),[math.cos(a),math.sin(a),R.uniform(.55,.95)],3.3*s,.3*s,3)
    print('枝',len(tips))
    for t in tips:
        for _ in range(16):
            a,b=R.uniform(0,6.28),R.uniform(0,1)**.5*1.25*s;oas.leafs('rt%d'%R.choice([0,1,1,2,3]),(t[0]+b*math.cos(a),t[1]+b*math.sin(a),t[2]+R.uniform(-.05,.55)*s),.27*s,R)
def things(E):
    H,Fr,ok,SL,W,cyl,ball,rope=[E[k] for k in('H','Fr','ok','SL','W','cyl','ball','rope')];R=random.Random(5);NI=E['NIGHT'];VW=E['VW'].replace('夜','');nm=__import__('streets').nm;P_=E['person']
    OX,OY=E['OX'],E['OY']
    for g,p in E['R']['小物件']:
        x,y=g.x-OX,g.y-OY
        if ok(x,y,260) and E['NEAR'] and p['kind'] in('boat','sailer','punt','lighter','dhow'):cun.boat(E,x,y,p.get('angle') or 0,R.choice(['cn0','cn1','cn3']),.0 if H(x,y)<.4 else H(x,y)+.25)
    if E['NEAR']:                # 面包树、芒果树，枝伸到路上来，路有一半在影子里
        for i,(x,y) in enumerate(shu.spots(E,['椰风路','贝风巷','椰子巷','藤编巷'],15,(1.0,4.5),130)):
            if math.hypot(x+92,y-160)<18:continue
            if i%4==3:shu.coco(E,x,y,H(x,y),1.05)
            else:shu.broad(E,x,y,H(x,y),R.uniform(1.0,1.45),h=3.9,r=3.5,fruit='fly' if i%3==0 else None)
    if VW=='晚风坪' or ok(-92,160,60):
        x,y=-92,160;z=H(x,y);raintree(E,x,y,z,1.5)
        f=Fr(-86,168,.25,H(-86,168)+.03)
        for a,b,v,m in((-5.2,-1.9,0,0),(-1.8,1.3,.12,0),(1.4,4.6,-.08,0)):table(E,f,a,b,v,0,R,food=1)       # 各家搬来的桌子，高低宽窄不一样
        L=[(-4.3,-1),(-3.2,1),(-2.4,-1),(-.9,1),(-.3,-1),(1.0,1),(2.0,1),(2.6,-1),(3.9,1)]
        for i,(u,e) in enumerate(L):p=f(u,e*.78,0);P_(p[0],p[1],p[2]-.24,.25+(math.pi if e>0 else 0),['pc1','pc2','pc3','pc5','pc6'][i%5],ear=1+i%3,skin='sk%d'%(1+i%4),h=R.choice([.72,.95,1]))
        for u,v,a,c in((-6.6,1.8,1,'pc2'),(6.2,.6,1.6,'pc5')):p=f(u,v,0);P_(p[0],p[1],H(p[0],p[1]),a,c,ear=1);q=E['Fr'](p[0],p[1],a,H(p[0],p[1]));q.cyl('jarc',(0,.36,.72),(0,.36,.9),.13,12,.2)
        for i in range(5):u=-5+i*2.4;p=f(u,R.uniform(-.6,.6),3.0+R.uniform(-.3,.5));cyl('po',p,(p[0],p[1],p[2]+2.6),.008,4);cyl('v1',(p[0],p[1],p[2]-.2),(p[0],p[1],p[2]+.1),.17,14,.12);ball('lit',(p[0],p[1],p[2]-.12),.1,1,9);E['lamp']((p[0],p[1],p[2]-.25),75,'#ffbe74',.1)
    if VW=='藤编巷':       # 藤条靠着墙晒，编到一半的篮子放在门口
        L=SL['藤编巷']
        for i in range(int(L.length/8)):
            if R.random()<.4:continue
            x,y,tx,ty=nm(L,i*8+R.uniform(0,4));e=R.choice([-1,1]);w=W['藤编巷']/2+.55;px,py=x-ty*w*e,y+tx*w*e;f=Fr(px,py,math.atan2(ty,tx)+(0 if e>0 else math.pi),H(px,py))
            if R.random()<.5:
                f.cyl('po',(-1.3,.2,-.2),(-1.3,.2,1.5),.05,6);f.cyl('po',(1.3,.2,-.2),(1.3,.2,1.5),.05,6);f.cyl('po',(-1.5,.2,1.42),(1.5,.2,1.42),.04,6)
                for k in range(34):u=-1.35+k*.08;f.cyl(['v1','v2','v0'][k%3],(u,.2,1.45),(u+R.uniform(-.1,.1),-.25+R.uniform(-.1,.1),0),.013,4)
            else:
                for k in range(R.choice([2,3,4])):u=-.9+k*.6;r=R.uniform(.2,.32);f.cyl(R.choice(['v0','v1','v2']),(u,0,0),(u,0,r*1.5),r*.8,16,r);f.cyl('dark',(u,0,r*1.45),(u,0,r*1.52),r*.92,14)
    if VW=='雨水场':pass
    if VW in SL:                 # 路边长进来的草
        L=SL[VW]
        for _ in range(int(L.length*5)):
            x,y,tx,ty=nm(L,R.uniform(0,L.length));o=R.choice([-1,1])*(W[VW]/2+R.uniform(-.35,1.2));x,y=x-ty*o,y+tx*o
            if ok(x,y,60):oas.tuft(R.choice(['rt1','rt2','rt2']),(x,y,H(x,y)-.02),R.uniform(.12,.34),R)
    if VW in SL:E['folk'](VW,[(9,1.0,'pc1'),(10,.2,'pc5'),(19,-1.1,'pc2'),(27,.7,'pc3')])
    if VW=='海风食堂':
        for x,y,a,c in((66,2,3,'pc1'),(68,-9,2,'pc5')):P_(x,y,H(x,y),a,c,ear=2)
    if VW=='水上屋':
        for x,y,c in((206,146,'pc1'),(207.2,146.8,'pc2')):P_(x,y,1.12,R.uniform(0,6),c,ear=1,h=.9)

DOTS=[('椰风路',15,['#74a04a','#8db458'],-3,'dot'),('贝风巷',14,['#74a04a','#8db458'],-2,'dot'),('藤编巷',14,['#c79a58'],-2,'dot')]
CHG=[('敞开的房子','半截墙，上面是编的窗板，撑出去就是一片影子','s',('贝风巷',.36)),('椰风路','土路，芒果树和面包树的枝伸到路上','s',('椰风路',.47)),('藤编巷','藤条靠着栏杆晒，晚上灯光从编的窗板透出来','s',('藤编巷',.3)),('晚风坪','原地：一棵很宽的雨树，各家搬来的桌子拼在一起','p',(-92,160)),('海风食堂','原地重做：长长的敞厅，灶在后面，海龟屋顶拿掉','p',(60,-6)),('水上屋','同一种房子站在木桩上，梯子下到水里','p',(228,178)),('陶缸','每家屋檐下接雨水的缸，一到三个','s',('椰子巷',.4)),('风车山','照原来的风车，不加高，山坡空着','p',(-463,-216))]
MD="""# 热带岛屿：没有关上的房子

不靠放大的东西。海龟屋顶、大独木舟、藤编的长隧道、加高的风车全部拿掉。路、房子的位置和每一处设施都不动。

## 样子从哪里来
岛上一年到头都热，风从海上来。所以房子不关起来：墙只砌到腰，上面是自己编的窗板，白天用一根棍子撑出去，风就穿过整间屋子，撑出去的窗板又给墙脚一片影子。晚上放下来，屋里的灯从编的缝里透出来。

## 房子
- 矮而宽，一层。屋檐很深，木片屋顶被太阳晒成灰白色。大一点的房子有两层屋顶，热气从中间的缝走掉。不是每家都有。
- 前面一半是敞厅：矮桌、坐垫、吊床，路过的人看得到。后面一半是睡觉的房间，用编的墙隔开。
- 半截墙抹白灰，一家稍微偏粉，一家稍微偏绿。窗板的颜色有新有旧。
- 屋角放陶缸接雨水，一到三个。岛上没有河。

## 每个地方
- **椰风路：** 踩实的沙土路，不铺石板。芒果树和面包树种在路边，枝伸到路上，一路有一半在影子里。
- **贝风巷、椰子巷：** 开花的树篱比人矮，看得到里面的敞厅。路边的草自己长进来。
- **藤编巷：** 藤条靠着架子晒，编到一半的篮子放在门口。晚上最好看。
- **晚风坪：** 原来那棵大树换成一棵枝伸得很宽的雨树。各家搬自己的桌子来，高低宽窄都不一样，拼成一条。谁煮多了就端过来。几盏灯挂在树枝上。
- **海风食堂：** 原地重做。长长的敞厅，灶在后面，坐着就看得到海。
- **水上屋：** 跟岸上是同一种房子，站在木桩上。栈桥没有栏杆装饰。
- **店：** 前面整片打开，货摆在台子上。

跟别的村分开：椰影岛是高脚竹屋、尖的棕榈顶，长滩村是木板屋和铁皮顶，盐田村是白屋顶。这里是矮的、敞开的、有编窗板的房子。

图是大概的样子，细节由 Codex 决定。
"""

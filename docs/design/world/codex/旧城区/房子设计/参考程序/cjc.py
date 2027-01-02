import math,random
import cun,fang,oas,shu
from fang import face_,B
TITLE='旧城区'
import pickle as _p,os as _o
_g=_p.load(open('/tmp/w/jcs.pkl','rb'));NEWV=any(a.endswith('新') for a in __import__('sys').argv);FLR=_g['new'] if NEWV else _g['now'];JOIN={A[0] for A,r in _g['J']} if NEWV else set()
def EDIT(R):
    if not NEWV:return
    B={p.get('id'):(k,p) for k,(g_,p) in enumerate(R['房子'])};drop=set()
    for i,w in _g['WG']:
        if i in B:B[i][1]['parts']=B[i][1]['parts']+[w]
    for A,r in _g['J']:
        if any(i not in B for i in A):continue
        P=[]
        for i in A:
            m=_g['F'][i];P+=[q for q in B[i][1]['parts'] if (q['x'],q['y'],q['w'])!=(m['x'],m['y'],m['w'])]
        f=B[A[0]][1];f['parts']=[r]+P
        for i in A[1:]:drop.add(B[i][0])
    R['房子']=[t for k,t in enumerate(R['房子']) if k not in drop]

P=dict(fine=1,org=(10410,10290),land='#9fae72',verge='#8f9f62',trees=['round','round','round'],cut='旧城',sea=True,rc={'人行道石板':'#cfc4ae','巷子':'#c5b9a2','步道红砖':'#bfa88c','柏油（大街）':'#a8a298'},pc=dict(pkwalk='#cdbf9f',walk='#cbbda0',court='#c9bca2'),
sun={'学者街':(225,40),'酒桶街':(130,46),'钟匠街':(150,44),'城墙根':(200,36),'一百零八级':(200,26),'中环街':(140,30),'水手街':(300,28),'修道院花园':(250,28),'大钟楼':(240,30),'高处':(240,30),'铜壶街':(255,30),'石砖街':(200,40)},
pave=[(n,'cob',(0,1),None) for n in('学者街','酒桶街','钟匠街','铜壶街','石砖街','水手街','内环街','中环街','外环街','城墙根','铁锚巷','绳索巷','木桶巷','灯油巷','海雾巷')]+[(n,'slab',(0,1),None) for n in('修道院街','东门大街','西门大街','北门大街','一百零八级')])
cun.bank(P)
STY=dict(kind='stone',walls=['#d9cfba'],paint=['#3f6f63'],trim='white',base='wall',fence='iron',hedge='leaf3',two=.0,shopfl=[2,3,3])
V={'学者街':('学者街',.465,18,.3,1.7,3.6,18,55),'酒桶街':('酒桶街',.27,17,.2,1.7,3.2,18,55),'钟匠街':('钟匠街',.4,20,.3,1.7,4,18,55),'铜壶街':('铜壶街',.45,20,.3,1.7,3.6,18,55),'铜壶街夜':('铜壶街',.45,20,.3,1.7,3.6,18,55),'城墙根':('城墙根',.3,20,.2,1.7,3,18,60),'中环街':('中环街',.32,24,1.4,1.75,3.6,19,60),'一百零八级':((103,-79.5,2.6),(330,12,4),24,(130,-62),75),'一百零八级夜':((103,-79.5,2.6),(330,12,4),24,(130,-62),75),'大钟楼':((-249,-66,2),(-287,-88,15),15,(-262,-74),60),'大钟楼夜':((-249,-66,2),(-287,-88,15),15,(-262,-74),60),'修道院花园':((-225.5,133.5,1.75),(-233,120,2.3),17,(-230,126),45),'水手街':('水手街',.5,24,1.2,1.75,3,19,60),'石砖街':('石砖街',.4,20,.3,1.7,3.6,18,55),'近高处':((-150,175,75),(-235,30,8),30,None,0),'近高处2':((-130,-330,85),(-215,-190,10),30,None,0),'高处':((-260,330,190),(-262,-40,0),26,None,0)}
def MATS(E):
    m=E['mat'];v=.12;NI=E['NIGHT']
    # 底层：几百年前的大石头。往上每一代人用自己的料
    for n,c,k in(('g0','#b3a78f','#9f937c'),('g1','#a89d88','#958a75'),('g2','#bcae92','#a89a7f')):m(n,c,'stone',k,bw=.75,rh=.36,mt=.025,mc='#7d725f',var=v)
    for n,c,k in(('h0','#d3bf98','#c2ad86'),('h1','#c8b48f','#b5a17c'),('h2','#dccaa6','#cbb890')):m(n,c,'stone',k,bw=.42,rh=.2,mt=.018,mc='#a08e6e',var=v)
    for n,c in(('p0','#e0d2b4'),('p1','#d8c09a'),('p2','#d9b99a'),('p3','#cfc7b0'),('p4','#c9a988')):m(n,c,var=v)
    m('br0','#a8694f','brick','#945a43',bw=.24,rh=.08,mt=.014,mc='#c4ac90',var=.2)
    for n,c,k in(('ro','#8a5f4c','#765041'),('ro1','#7a6354','#685447'),('ro2','#96705a','#825f4c'),('ro3','#6f675c','#5f584f')):m(n,c,'brick',k,bw=.17,rh=.2,mt=.012,mc='#4f4238',var=.25)
    m('tr','#cdbd9d',var=.1);m('tr2','#b3a58a',var=.1);m('wdk','#5a4433',var=.14);m('wd2','#7a5d42',var=.14);m('ir','#33332f',var=.05);m('dark','#2a2620',var=.05);m('ea2','#c9b999','earth',var=.1)
    m('gl','#4e5b60' if not NI else '#ffb85c',rough=.25,var=0,**(dict(em=.34) if NI else {}));m('gld','#3f484c' if not NI else '#1d262e',rough=.25,var=0);m('led','#5c5448',var=.05);m('cop','#6f9a86',rough=.5,var=.16);m('gold','#b8934a',rough=.35,var=.1)
    for i,c in enumerate(('#4f6f62','#7a4238','#3f5668','#8a7048','#5f6a4a','#6b5240')):m('sh%d'%i,c,var=.14)
    for i,c in enumerate(('#a8483c','#c9963c','#3f6f8c','#5f8a5c')):m('sg%d'%i,c if not NI else c,rough=.2,var=0,**(dict(em=.5) if NI else {}))
    m('st','#b3a78f','stone','#9f937c',bw=.75,rh=.36,mt=.025,mc='#7d725f',var=v)
SV=BASE=dict(wall=['h0','h1','g0'],roof=['ro','ro1','ro2'],shape='gable',base='g1',plinth=.4,h=3.2,pitch=.42,trim='tr',door=['sh0','sh5'],chim='h1',fascia='wdk',soffit='wdk',shedw='h1',fl2=0,win=(.9,1.3))
def win(f,Pp,t,z,w,h,near,shut=None,blind=False,arch=False):
    if blind:B(f,Pp,'tr2',t-w/2-.1,0,z-.1,t+w/2+.1,.03,z+h+.1);B(f,Pp,'br0' if random.random()<.5 else 'g1',t-w/2,.0,z,t+w/2,.045,z+h);return
    B(f,Pp,'tr',t-w/2-.13,0,z-.02,t+w/2+.13,.05,z+h+.16);B(f,Pp,'gl' if random.random()<.42 else 'gld',t-w/2,.0,z,t+w/2,.065,z+h);B(f,Pp,'tr',t-w/2-.2,0,z-.14,t+w/2+.2,.14,z-.01)
    if near:
        B(f,Pp,'tr',t-.045,.0,z,t+.045,.1,z+h);B(f,Pp,'tr',t-w/2,.0,z+h*.62,t+w/2,.1,z+h*.62+.08)
        for k in range(1,4):B(f,Pp,'led',t-w/2+w*k/4-.008,.06,z,t-w/2+w*k/4+.008,.075,z+h)
        for k in range(1,int(h/.24)):B(f,Pp,'led',t-w/2,.06,z+k*.24-.008,t+w/2,.075,z+k*.24+.008)
    if shut:
        for e in(-1,1):B(f,Pp,shut,t+e*(w/2+.12),.05,z-.02,t+e*(w/2+.12+w*.5),.1,z+h+.02)
def FAN(f,Pp,m,t,z,r,h,o,back=-.05):
    FA=f.fc;s=max(0,h-r);Q=[(t-r,z),(t+r,z)]+[(t+r*math.cos(a*math.pi/12),z+s+r*math.sin(a*math.pi/12)) for a in range(13)];FA(m,[f(*Pp(a,o),b) for a,b in Q])
    for (a,b),(c,d) in zip(Q,Q[1:]+Q[:1]):FA(m,[f(*Pp(a,o),b),f(*Pp(a,back),b),f(*Pp(c,back),d),f(*Pp(c,o),d)])
def ivy(E,f,Pp,t0,t1,z,R):
    for _ in range(int((t1-t0)*z*26)):
        t=R.uniform(t0,t1);h=z*R.random()**1.3*(1-.35*abs((t-(t0+t1)/2)/(t1-t0)*2));u,v=Pp(t,R.uniform(.02,.16));oas.leafs(R.choice(['rt0','rt1','rt1','rt2']),f(u,v,h),R.uniform(.14,.24),R)
def lantern(E,f,Pp,t,z,NI,lit=True):
    a=Pp(t,0);b=Pp(t,.75);f.cyl('ir',(*a,z),(*b,z+.05),.022,5);f.cyl('ir',(*a,z-.35),(*b,z+.02),.015,5);f.cyl('ir',(*b,z+.05),(*b,z-.1),.012,4);f.cyl('ir',(*b,z-.1),(*b,z-.02),.17,6,.03);f.cyl('lit' if NI else 'gld',(*b,z-.42),(*b,z-.1),.09,6,.14);f.cyl('ir',(*b,z-.46),(*b,z-.42),.1,6)
    if NI and lit:E['lamp'](f(*Pp(t,.95),z-.5),110,'#ffb45e',.12)
def house(E,q):
    role=q['role'];k=q['kind'];f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.05);f.fc=E['face']
    if q['id']==82:return clock(E,f,q)
    if k=='chapel':return church(E,f,q)
    if k=='tower':return tower(E,f,q)
    if role in('shed','canopy') or k in('station','temple') or(role=='ware' and min(q['w'],q['d'])>9):E['C'].SV=BASE;return fang.house(E,q)
    R=random.Random(int(q['x0']*31+q['y0']*17));random.seed(int(q['x0']*7+q['y0']));near=E['nr'](q['x'],q['y'],48);det=E['nr'](q['x'],q['y'],120);NI=E['NIGHT'];w,d=q['w'],q['d'];shop=role=='shop' and q['main']
    fl=q['fl'];_=R.choice([0,0,0,1,-1]) if q['main'] and fl>1 else 0;fl=FLR.get(q['id'],fl);fl=fl if role!='wing' else min(2,max(1,fl-1));two=q['id'] in JOIN;_u=[R.uniform(2.55,2.95) for _ in range(5)];hs=[3.3]+_u[:fl-1]
    ms=[R.choice(['g0','g0','g1','g2'])];_s=int(q['x0']*31+q['y0']*17)
    for i in range(1,fl):
        Rk=random.Random(_s+977*i);t=R.__class__(_s+5).choice(['h0','h2','p0','p1','p2','p3','p4','fr','fr','br0']);b=Rk.choice([ms[-1] if i==1 else 'p1','h0','h0','h1','h2','p0','p1','p2','p3']);ms.append(b if i<fl-1 or fl<3 else t)
    R=random.Random(_s+3)
    z=0;W_,D_=w,d;sc=R.choice(['sh0','sh1','sh2','sh3','sh4','sh5']);P0=None
    f.box('g1',-w/2-.08,-d/2-.08,-6,w/2+.08,d/2+.08,.35)
    for i in range(fl):
        R=random.Random(_s+31*i+1);h=hs[i];fr=ms[i]=='fr'
        if i and q['main']:
            j=R.choice([0,0,.0,.22,.35]) if fr or R.random()<.35 else 0
            if j:
                hd=D_/2+j;f.box('wdk' if fr else 'tr2',-W_/2,-D_/2,z-.16,W_/2,hd,z+.02)
                if det:
                    for u in range(int(W_/.9)+1):uu=-W_/2+.12+u*(W_-.24)/max(1,int(W_/.9));f.box('wdk' if fr else 'tr2',uu-.08,D_/2,z-.42,uu+.08,hd-.04,z-.14)
                off=j
            else:off=0
        else:off=0
        P0=D_/2+off if i==0 or off else P0
        mat_='p0' if fr else ms[i];b=(-W_/2,-D_/2,W_/2,(P0 if off or i else D_/2));f.box(mat_,b[0],b[1],z,b[2],b[3],z+h)
        if i and not off and ms[i]!=ms[i-1]:f.box('tr2',b[0]-.05,b[1]-.05,z-.07,b[2]+.05,b[3]+.05,z+.07)
        if det:
            for sd,l in(('f',W_),('b',W_),('l',D_),('r',D_)):
                if sd!='f' and l<3.4:continue
                Pp=face_(f,sd,W_/2,b[3] if sd=='f' else D_/2)
                if fr:
                    n=max(2,round(l/1.15))
                    for u in range(n+1):t=-l/2+.07+(l-.14)*u/n;B(f,Pp,'wdk',t-.07,-.01,z,t+.07,.035,z+h)
                    for zz in(z+.07,z+.85,z+h-.1):B(f,Pp,'wdk',-l/2,-.01,zz-.06,l/2,.04,zz+.07)
                    if near:
                        for u in(0,n-1):
                            t0=-l/2+.07+(l-.14)*u/n;t1=t0+(l-.14)/n;f.fc('wdk',[f(*Pp(t0,.045),z+.1),f(*Pp(t0+.14,.045),z+.1),f(*Pp(t1,.045),z+.8),f(*Pp(t1-.14,.045),z+.8)])
                if i==0 and sd=='f':continue
                n=max(1,round(l/R.choice([2.2,2.6,3.0])));ww,wh=R.uniform(.8,1.05),min(h-1.25,R.uniform(1.2,1.6));sh=R.uniform(-.15,.15) if n<4 else 0;S=sc if R.random()<.55 and sd=='f' and not fr else None
                for u in range(n):
                    t=(u-(n-1)/2)*l/n+sh;bl_=R.random()<(.08 if sd=='f' else .3)
                    win(f,Pp,t,z+.85,ww,wh,near and sd!='b',S if ww*1.05+.3<l/n-ww else None,bl_)
                    if near and sd=='f' and not bl_ and R.random()<.28:
                        B(f,Pp,'wd2',t-ww/2,.08,z+.72,t+ww/2,.3,z+.9)
                        for _ in range(16):u_,v_=Pp(t+R.uniform(-.5,.5)*ww,.2+R.uniform(-.1,.12));oas.leafs('rt1',f(u_,v_,z+.95+R.uniform(-.05,.12)),.12,R);R.random()<.5 and f.ball(R.choice(['geo','geo','white']),(u_,v_,z+1.04+R.uniform(-.04,.1)),.05,.8,6)
        if i and off:D_=2*0+D_
        z+=h
    R=random.Random(_s+9)
    H=z;ru=q['ru'];dd=(P0 or d/2)+d/2;cy=((P0 or d/2)-d/2)/2;g=E['Fr'](*f(0,cy,0)[:2],q['a'],q['z']+.05);top='p0' if ms[-1]=='fr' else ms[-1];pt=R.uniform(.52,.72)*(1 if min(w,dd)<9 else .75);S=dict(fang.S0,**BASE,**{})
    S.update(pitch=pt,eave=.32,rake=.12,th=.14);rz=fang.roof(g,S,R.choice(['ro','ro','ro1','ro1','ro2','ro3']),w,dd,H,ru,'gable',top)
    if not det:
        if q['main']:g.box('h1',w*.3,-.35,H,w*.3+.7,.35,rz+.8)
        return
    # 烟囱
    for c in range(R.choice([1,1,2])):u,v=((w/2-.5)*(1 if c else -1),0) if ru else (w*.28*(1 if c else -1),-dd/2+.6);g.box(R.choice(['h1','br0','g1']),u-.4,v-.32,H-.2,u+.4,v+.32,rz+.9);[g.cyl('ro2',(u+e*.2,v,rz+.9),(u+e*.2,v,rz+1.25),.12,8,.1) for e in(-1,1)]
    # 老虎窗
    if ru and dd>5.5 and q['main']:
        n=max(1,round(w/3.4));k=2*pt
        for u in range(n):
            if R.random()<.25:continue
            t=(u-(n-1)/2)*w/n;y0=dd/2-.75;z0=H+(dd/2-y0)*k;y1=max(.2,y0-1.5/k);g.box('p0',t-.55,y1,z0-.3,t+.55,y0,z0+1.15)
            for e in(-1,1):Q=[(t+e*.72,y0+.18,z0+1.05),(t+e*.72,y1-.4,z0+1.05),(t,y1-.7,z0+1.65),(t,y0+.18,z0+1.65)];g.fc=E['face'];g.fc('ro1',[g(*a) for a in Q])
            g.fc('p0',[g(t-.55,y0,z0+1.15),g(t+.55,y0,z0+1.15),g(t,y0,z0+1.6)]);win(g,lambda a,o:(a,y0+o),t,z0+.15,.7,.85,near)
    elif not ru and rz-H>2.2:
        for sd in('f','b'):win(g,face_(g,sd,w/2,dd/2),0,H+.5,.7,1.0,near)
    if not q['main']:
        return
    # 底层：石拱
    Pp=face_(f,'f',w/2,d/2);n=max(1,round(w/3.1));di=R.randrange(n);f.fc=E['face']
    for u in range(n):
        t=(u-(n-1)/2)*w/n;bw=w/n
        if u==di or (two and u==(0 if di>=n/2 else n-1)):
            r=.62;FAN(f,Pp,'tr',t,0,r+.2,2.55,.06);FAN(f,Pp,R.choice(['wd2','wdk',sc]),t,0,r,2.35,.09);B(f,Pp,'tr2',t-1,0,-.8,t+1,.45,.12);B(f,Pp,'ir',t+.35,.09,1.0,t+.42,.14,1.12)
        elif shop:
            r=min(1.35,bw/2-.3);FAN(f,Pp,'tr',t,.0,r+.18,2.95,.05);FAN(f,Pp,'gl',t,.55,r,2.2,.08);B(f,Pp,sc,t-r,.05,.0,t+r,.12,.62)
            for e in(-.34,.34):B(f,Pp,sc,t+e*r-.03,.07,.6,t+e*r+.03,.12,2.65)
            B(f,Pp,sc,t-r,.07,1.95,t+r,.12,2.03)
        elif R.random()<.22:     # 堵起来的旧拱门，里面开了一扇小窗
            r=min(1.1,bw/2-.35);FAN(f,Pp,'tr2',t,0,r+.18,2.75,.03);FAN(f,Pp,R.choice(['h1','br0','g1']),t,0,r,2.55,.045);win(f,Pp,t,1.15,.6,.8,near)
        else:win(f,Pp,t,1.05,.85,1.25,near,None,R.random()<.12)
    if shop and near:
        for u in range(R.choice([1,2,3])):E['crate'](f,(R.random()-.5)*w*.8,d/2+.6,0,.9,R.choice(['org','leaf1','red','lem']))
    if near and R.random()<.45:lantern(E,f,Pp,((di-(n-1)/2)*w/n+1.05),2.9,NI,R.random()<.6)
    if near and R.random()<.22:t=R.choice([-1,1])*w*.36;ivy(E,f,Pp,t-1.0,t+1.0,R.uniform(4,H*.95),R)
    if near and not shop:
        for _ in range(R.choice([0,0,1,2])):p=f(R.uniform(-.45,.45)*w,d/2+.35,0);E['pot'](p[0],p[1],E['H'](p[0],p[1]),R.uniform(.6,1),R.choice(['geo','hyd']))
        if R.random()<.25:u=R.uniform(-.3,.3)*w;f.box('tr2',u-.7,d/2+.02,-.4,u+.7,d/2+.42,.45)
def clock(E,f,q):       # 大钟楼：普通的石塔，跟地图一样高，铜绿的顶
    s=min(q['w'],q['d'])/2;f.box('g0',-s,-s,-5,s,s,9);f.box('tr2',-s-.2,-s-.2,8.8,s+.2,s+.2,9.3);a=s*.9;f.box('h1',-a,-a,9.3,a,a,20);f.box('tr2',-a-.15,-a-.15,19.8,a+.15,a+.15,20.3);b=s*.84;f.box('h0',-b,-b,20.3,b,b,28.5);f.box('tr',-b-.4,-b-.4,28.4,b+.4,b+.4,29)
    for sd in'fblr':
        Pp=face_(f,sd,s,s);FAN(f,Pp,'tr',0,0,2.1,5.4,.1);FAN(f,Pp,'dark',0,0,1.75,5.0,.14)
        Pa=face_(f,sd,a,a)
        for z in(11,15.2):FAN(f,Pa,'tr',0,z,.75,2.6,.06);FAN(f,Pa,'gld',0,z,.5,2.3,.1)
        Pc=face_(f,sd,b,b);C=lambda m,r,o,z=24.4:f.fc(m,[f(*Pc(r*math.cos(k*math.pi/18),o),z+r*math.sin(k*math.pi/18)) for k in range(36)])
        C('tr2',2.5,.1);C('gold',2.25,.14);C('p0' if not E['NIGHT'] else 'lit2',2.05,.18)
        for k in range(12):an=k*math.pi/6;r=.13 if k%3 else .2;f.fc('ir',[f(*Pc(1.72*math.sin(an)+r*math.cos(j*.785),.2),24.4+1.72*math.cos(an)+r*math.sin(j*.785)) for j in range(8)])
        for an,l,w in((5.35,1.15,.1),(1.05,1.6,.07)):dx,dz=math.sin(an),math.cos(an);f.fc('ir',[f(*Pc(-dz*w,.22),24.4+dx*w),f(*Pc(dz*w,.22),24.4-dx*w),f(*Pc(dx*l+dz*w*.3,.22),24.4+dz*l-dx*w*.3),f(*Pc(dx*l-dz*w*.3,.22),24.4+dz*l+dx*w*.3)])
    c=b*.78;f.box('dark',-c+.5,-c+.5,29,c-.5,c-.5,33.2)
    for e in(-1,1):
        for g in(-1,0,1):
            f.box('h0',e*c-.35 if e>0 else -c-.35,g*c-.35,29,e*c+.35 if e>0 else -c+.35,g*c+.35,33.2);f.box('h0',g*c-.35,e*c-.35,29,g*c+.35,e*c+.35,33.2)
    f.box('tr',-c-.6,-c-.6,33.2,c+.6,c+.6,33.7);f.ball('gold',(0,0,30.8),1.0,1,16)
    n=[(c+.5,33.7),(c*.72,35.2),(c*.5,37.6),(c*.2,41),(.05,45)]
    for (r0,z0),(r1,z1) in zip(n,n[1:]):
        for k in range(4):a0,a1=k*math.pi/2+math.pi/4,(k+1)*math.pi/2+math.pi/4;u=1.414;f.fc('cop',[f(r0*u*math.cos(a0),r0*u*math.sin(a0),z0),f(r0*u*math.cos(a1),r0*u*math.sin(a1),z0),f(r1*u*math.cos(a1),r1*u*math.sin(a1),z1),f(r1*u*math.cos(a0),r1*u*math.sin(a0),z1)])
def tower(E,f,q):       # 城墙上的圆塔，教堂的方塔
    r=min(q['w'],q['d'])/2
    if q['id'] in(85,86):
        f.box('h0',-r,-r,-3,r,r,27);[f.box('tr',-r-.15,-r-.15,z,r+.15,r+.15,z+.35) for z in(9,18,26.8)]
        for sd in'fblr':
            Pp=face_(f,sd,r,r);[(FAN(f,Pp,'tr',t,z,.55,3.4,.06),FAN(f,Pp,'gld',t,z,.36,3.1,.1)) for z in(10.5,20.5) for t in(-r*.42,r*.42)]
        for k in range(4):a0,a1=k*math.pi/2+math.pi/4,(k+1)*math.pi/2+math.pi/4;u=1.5*r;f.fc('ro3',[f(u*math.cos(a0),u*math.sin(a0),27),f(u*math.cos(a1),u*math.sin(a1),27),f(0,0,36)])
        return
    f.cyl('g1',(0,0,-6),(0,0,10.5),r*1.02,24,r*.94);f.cyl('tr2',(0,0,10.3),(0,0,10.9),r*1.08,24);f.cyl('g0',(0,0,10.9),(0,0,12.4),r*1.02,24)
    f.cyl('ro1' if q['r']<.6 else 'ro3',(0,0,12.4),(0,0,17.5),r*1.2,24,.05)
    for k in range(8):a=k*math.pi/4;f.box('dark',r*.98*math.cos(a)-.18,r*.98*math.sin(a)-.18,5.5,r*.98*math.cos(a)+.18,r*.98*math.sin(a)+.18,6.9)
def church(E,f,q):
    w,d=q['w'],q['d'];hw,hd=w/2,d/2;lo=q['area_'] if 'area_' in q else w*d;low='修道院'==q['name'];H=4.2 if low else 13;f.box('g0',-hw,-hd,-4,hw,hd,1.2);f.box('h0',-hw,-hd,0,hw,hd,H);along=w>=d
    fang.roof(f,dict(fang.S0,**dict(BASE,pitch=.42 if low else .72,eave=.4,rake=.1)),'ro1',w,d,H,along,'gable','h0');mn=min(w,d);ph=mn*(.42 if low else .72)
    for sd,l in(('f',w),('b',w),('l',d),('r',d)):
        Pp=face_(f,sd,hw,hd);sidew=(sd in'fb')==along;n=max(1,round(l/(4.6 if not low else 3.4)))
        if sidew:
            for i in range(n+1):
                t=-l/2+l*i/n
                if not low:B(f,Pp,'h1',t-.45,0,-3,t+.45,1.3,H*.55);B(f,Pp,'h1',t-.4,0,H*.55,t+.4,.8,H*.82)
                if i<n:
                    c=t+l/n/2
                    if low:FAN(f,Pp,'tr',c,0,1.35,3.4,.08);FAN(f,Pp,'dark',c,0,1.1,3.1,.12)
                    else:FAN(f,Pp,'tr',c,3.6,1.05,7.2,.08);FAN(f,Pp,'gl',c,3.8,.82,6.8,.12);[B(f,Pp,'sg%d'%((i+k)%4),c-.7+(k%3)*.5,.1,4.2+k*.9,c-.35+(k%3)*.5,.14,4.8+k*.9) for k in range(6)]
        elif not low:
            FAN(f,Pp,'tr',0,0,1.9,5.6,.12);FAN(f,Pp,'wdk',0,0,1.5,5.1,.16);C=lambda m,r,o:f.fc(m,[f(*Pp(r*math.cos(k*math.pi/16),o),10.3+r*math.sin(k*math.pi/16)) for k in range(32)]);C('tr',2.6,.1);C('gl',2.25,.15)
            for k in range(12):a=k*math.pi/6;f.fc('sg%d'%(k%4),[f(*Pp(1.5*math.cos(a)+.38*math.cos(j*.785),.18),10.3+1.5*math.sin(a)+.38*math.sin(j*.785)) for j in range(8)])
HOUSE=house
def ROUND(E,x,y,z,s):shu.broad(E,x,y,z,s*1.1,h=3.6,r=3.2,core=.45)
def HEDGE(E,f,L_,z0,z1,ht):shu.hedge(E,f,L_,z0,z1,ht)
def PRE(E):MATS(E);E['mat']('lav','#8f7fb8',var=.12);E['mat']('soil','#6f5842',var=.15);oas.mats(E);shu.mats(E,('#4f7038','#668a48','#83a35c','#456433'));E['mat']('lit2','#ffe2ac',var=0,em=.8)
def flyarch(E,n,t,z,w=1.1,m='h1',room=False):     # 两边房子互相撑着的石拱
    nm=__import__('streets').nm;x,y,tx,ty=nm(E['SL'][n],t);zz=E['H'](x,y);f=E['Fr'](x,y,math.atan2(ty,tx),zz);f.fc=E['face'];s=E['W'][n]/2+.6;K=10;ex=1.6
    A=[(-s*math.cos(math.pi*k/K),z+1.3*math.sin(math.pi*k/K)) for k in range(K+1)];T=z+1.3+(.35 if not room else 3.2)
    for e in(-1,1):
        u=e*w/2
        for (a,b),(c,d) in zip(A,A[1:]):f.fc(m,[f(u,a,b),f(u,c,d),f(u,c,T),f(u,a,T)])
        for v in(-1,1):f.box(m,-w/2,v*s if v>0 else -s-ex,z-.5,w/2,s+ex if v>0 else -s,T)
    for (a,b),(c,d) in zip(A,A[1:]):f.fc('tr2',[f(-w/2,a,b),f(w/2,a,b),f(w/2,c,d),f(-w/2,c,d)])
    f.box('tr2',-w/2-.06,-s-ex,T,w/2+.06,s+ex,T+.12)
    if room:
        S=dict(fang.S0,**dict(BASE,pitch=.6,eave=.25));fang.roof(f,S,'ro1',w,2*s+2*ex,T,False,'gable',m)
        for e in(-1,1):Pp=(lambda a,o,e=e:(e*(w/2+o),a*e));[win(f,Pp,t_,z+2.0,.75,1.2,True) for t_ in(-1.0,1.0)]
def things(E):
    H,Fr,ok,SL,W,cyl,ball=[E[k] for k in('H','Fr','ok','SL','W','cyl','ball')];R=random.Random(5);NI=E['NIGHT'];VW=E['VW'].replace('新','').replace('高','').replace('环街','中环街').replace('中中','中').replace('夜','');nm=__import__('streets').nm;P_=E['person'];OX,OY=E['OX'],E['OY']
    for g,p in E['R']['线状物']:          # 城墙
        if p['kind']!='wall':continue
        for h in getattr(g,'geoms',[g]):
            c=[(a-OX,b-OY) for a,b,*_ in h.coords]
            for a,b in zip(c,c[1:]):
                l=math.dist(a,b)
                if l<.3 or not ok(*a,700 if not E['NEAR'] else 260):continue
                f=Fr(*a,math.atan2(b[1]-a[1],b[0]-a[0]),0);z0,z1=H(*a),H(*b);z=(z0+z1)/2;f.box('g1',-.3,-1.1,min(z0,z1)-3,l+.3,1.1,z+8.6);f.box('tr2',-.3,-1.25,z+8.5,l+.3,1.25,z+8.75)
                if ok(*a,120):[f.box('g0',u*1.9,e*1.1-.22,z+8.75,u*1.9+1.15,e*1.1+.22,z+9.75) for u in range(int(l/1.9)+1) for e in((-1,1))]
    for n,ts in(('酒桶街',(.36,.52,.7)),('钟匠街',(.5,.72)),('学者街',(.62,)),('铜壶街',(.6,)),('城墙根',(.2,.36,.5,.66)),('石砖街',(.5,))):
        for i,t in enumerate(ts):
            t*=SL[n].length;x,y,_,_=nm(SL[n],t)
            if ok(x,y,140) and W[n]<6 and n!='城墙根':flyarch(E,n,t,3.7+.3*(i%2),[1.0,3.4,.9][(i+len(n)+len(ts))%3],['h1','h0','g0'][i%3],(i+len(ts))%3==1)
    if ok(173,-62,240):                    # 一百零八级：石阶、两边矮墙、墙头坐得下人
        L=SL['一百零八级'];w=W['一百零八级']/2;t=0;z=None
        while t<L.length-.5:
            x,y,tx,ty=nm(L,t);h=max(H(x+tx*a-ty*b,y+ty*a+tx*b) for a in(0,1.2) for b in(-w,0,w))+.1;z=h if z is None else min(z,h) if h<z else z;f=Fr(x,y,math.atan2(ty,tx),h);k=int(t/1.2);f.box(['h1','tr2','h0'][k%3],-.02,-w,-2,1.24,w,0)
            for e in(-1,1):f.box('g0',-.05,e*(w+.25)-.25,-2.5,1.25,e*(w+.25)+.25,.62);f.box('tr2',-.05,e*(w+.25)-.3,.62,1.25,e*(w+.25)+.3,.72)
            if k%14==6:
                p=(0,w+.25,.7);f.cyl('ir',p,(0,w+.25,3.1),.05,7);f.cyl('ir',(0,w+.25,3.55),(0,w+.25,3.75),.2,6,.03);f.cyl('lit' if NI else 'gld',(0,w+.25,3.1),(0,w+.25,3.55),.11,6,.17);NI and E['lamp'](f(0,w-.3,2.9),160,'#ffb45e',.12)
            t+=1.2
        for t,e in((24,1),(52,-1),(88,1),(120,-1),(150,1)):x,y,tx,ty=nm(L,t);x,y=x-ty*5.5*e,y+tx*5.5*e;shu.broad(E,x,y,H(x,y),1.2,core=.4)
    if VW=='一百零八级':
        for t,o,cc,e,h in((25,.5,'pc1',1,1),(26,-.4,'pc2',2,.95),(38,.3,'pc3',3,.75),(52,-.5,'pc5',1,1)):x,y,tx,ty=nm(SL[VW],t);P_(x-ty*o,y+tx*o,H(x,y)+.33,math.atan2(ty,tx)-1.57,cc,ear=e,h=h)
    elif VW in SL:
        E['folk'](VW,[(7,.5,'pc1'),(8,-.3,'pc5'),(14,-.7,'pc2'),(22,.5,'pc3'),(29,-.4,'pc6')])
    if VW=='大钟楼':
        for x,y,c in((-262,-74,'pc1'),(-263.2,-73,'pc3'),(-270,-66,'pc5'),(-268,-84,'pc2')):P_(x,y,H(x,y),R.uniform(0,6),c,ear=R.randint(1,3),skin='sk%d'%R.randint(1,4))
    if ok(-231,122,60):                    # 修道院：药草一畦一畦，中间一口井，一棵老梨树
        x,y=-231,122;z=H(x,y);f=Fr(x,y,.12,z);f.cyl('g0',(0,0,-.5),(0,0,.85),1.1,16);f.cyl('dark',(0,0,.8),(0,0,.86),.85,16);[f.cyl('wdk',(e*1.0,0,.5),(e*1.0,0,2.6),.07,6) for e in(-1,1)];f.cyl('wdk',(-1.1,0,2.5),(1.1,0,2.5),.09,8);f.cyl('ir',(.1,0,2.5),(.1,0,1.3),.01,4);f.cyl('wd2',(.1,0,1.0),(.1,0,1.3),.14,10,.17)
        for i in(-2,-1,1,2):
            for j in(-1,0,1):
                if (i,j)==(0,0):continue
                a,b=i*3.4,j*4.2;m=R.choice([('lav',),('rt2','white'),('rt1',),('rt2','lem'),('lav',),('rt3',)]);f.box('tr2',a-1.25,b-1.7,-.3,a+1.25,b+1.7,.14);f.box('soil',a-1.12,b-1.57,-.2,a+1.12,b+1.57,.17)
                for u in range(5):
                    for v in range(8):oas.tuft('rt2' if m[0]=='lav' else m[0],f(a-.95+u*.47,b-1.4+v*.4,.15),R.uniform(.24,.4),R);len(m)>1 and R.random()<.5 and f.ball(m[1],(a-.95+u*.47,b-1.4+v*.4,.5),.06,.8,6);m[0]=='lav' and [f.cyl('lav',(a-.95+u*.47+e,b-1.4+v*.4,.35),(a-.95+u*.47+e*1.6,b-1.4+v*.4,.68),.035,5) for e in(-.1,0,.1)]
        shu.broad(E,*f(7.5,-7,0),1.35,seed=3,core=.4,ms=('rt1','rt2','rt2','rt0'))
        P_(*f(1.9,1.0,0)[:2],z,3.5,'pc6',ear=2);P_(*f(-4.4,2.4,0)[:2],z,1.5,'pc1',ear=1,h=.95)

DOTS=[]
CHG=[('一层一层长高的老屋','城墙围着，不能往外盖，每一代人就在上面加一层，每层的石头和泥都不一样','s',('学者街',.45)),('撑着巷子的石拱','两边老屋互相撑住，有的拱上面还有一间房','s',('酒桶街',.45)),('大钟楼','原地：普通的石塔，照地图的高度，钟面没有数字，铜绿的顶','b',82),('一百零八级','石阶两边加矮墙，墙头坐得下人，晚上几盏灯','s',('一百零八级',.4)),('修道院花园','一畦一畦的药草、一口井、一棵老梨树，日晷拿掉','p',(-231,122)),('城墙根','墙和屋子之间的小路，草长进来','s',('城墙根',.4)),('水手街','同样的老屋，门和窗板多几种颜色，瓶子里的船拿掉','s',('水手街',.5))]
MD="""# 旧城区：每一代人加一层

不靠放大的东西。书本门、大酒桶、瓶子里的船、大日晷、露出齿轮的钟楼全部拿掉。路、地形、城墙、房子的位置和每一处设施都不动。

## 样子从哪里来
城被一圈城墙围着，不能往外盖。人多了，就在自己家上面加一层。一代人加一层，用自己那时候买得起的料。所以一间房子从下往上看，就是这家人几百年的事。

## 房子
- 最下面一层是大块的老石头，拱形的门和店面。中间是小一点的石头，或者抹灰。最上面一层是抹灰、砖，偶尔是木架。层和层之间有一条石线，有的一层比下面多伸出来一点，用木头或石头托着。
- 两到四层，高低不一样。屋顶斜，旧瓦，褐色、暗红、灰，有的有小老虎窗。烟囱很多。
- 窗有石框，中间十字，小格玻璃。每层的窗不对齐。有的窗和旧拱门被砖头或石头堵起来，拱门里另外开一扇小窗。
- 颜色都是石头和旧泥的颜色，只有门和窗板有颜色，都旧了：暗绿、暗红、灰蓝。大约一半的房子有窗板。
- 有的墙爬着藤，有的窗台有一盆花，不要每家都有。

## 每个地方
- **窄的老街（学者街、酒桶街、钟匠街、铜壶街、石砖街）：** 两边老屋用石拱互相撑住，一条街一到三个，有的拱上面还有一间房。墙上的铁灯，晚上有的亮有的不亮。
- **三条环街：** 宽一点，住家和店。
- **大钟楼：** 普通的石塔，照地图的高度。钟面没有数字，只有点。广场空着，摆市集的时候才满。
- **城墙根：** 一边是老屋，一边是城墙，中间一条石板小路和草。
- **一百零八级：** 从城门外下到河边，两边矮墙，走累了坐在墙头。看得到下城和海。
- **修道院花园：** 药草一畦一畦，中间一口井，一棵老梨树。
- **下城（水手街一带）：** 同一种老屋，矮一点，抹灰多一点。
- **旧城大教堂、修道院、三座城门：** 照原来的，不改。

跟别的地方分开：海边小镇是晒淡的灰泥高屋和浅瓦，渡口村是高石基的木架屋。这里是石头，一层一层不一样。

图是大概的样子，细节由 Codex 决定。
"""

import sys as _s
V.update({'环街高':('中环街',.32,40,2.2,10,6,24,80),'水手街高':('水手街',.45,30,1.2,1.75,5,18,60),'近屋顶':((-75,150,34),(-150,75,8),30,None,0),'东门大街':('东门大街',.55,-30,1.0,1.75,5,18,60)});P['sun'].update({'东门大街':(200,38),'环街高':(140,34),'水手街高':(300,34)})
V.update({k+'新':v for k,v in list(V.items())});P['sun'].update({k+'新':v for k,v in list(P['sun'].items())})

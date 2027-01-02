import math,random
import cun,fang,oas
TITLE='海边小镇'
P=dict(org=(6500,11380),land='#a8b471',trees=['round','round','pine'],wood=-.1,cut='海边小镇',pc=dict(beach='#dfcda2',sand='#dfcda2'),
sun={'港口':(200,24),'石阶':(250,30),'码头路':(262,17),'退潮':(255,20),'渔网巷':(235,42),'鱼市场':(110,24),'贝壳街':(240,38),'高处':(225,36),'防波堤':(215,20),'后巷':(240,48),'码头路2':(262,17),'码头路3':(262,17),'退潮2':(255,20),'渔网巷2':(250,34)},
pave=[('渔网巷','cob',(0,1),None),('帆布巷','cob',(0,1),None),('海星石阶','slab',(0,1),3),('灯塔石阶','slab',(0,1),3),('盐罐巷','slab',(0,1),None),('鱼市坡','cob',(0,1),7)])
cun.bank(P)
STY=dict(kind='pl',walls=['#efe8d8'],paint=['#5f7f6a'],fence='wall',base='wall',two=.0)
NOSHOP=('食堂',)
MK=(-14,22)
V={'港口':((-3,158,2.6),(-8,30,11),24,(-5,60),130),'防波堤':((95,292,3.2),(20,40,16),30,(40,120),220),'石阶':('灯塔石阶',.30,30,.2,1.75,-1.0,24,75),'码头路':('码头路',.8,30,-3,1.75,2.4,22,75),'退潮':((58,60,1.6),(88,84,1.4),22,(75,66),60),
'渔网巷':('渔网巷',.66,22,-.3,1.7,1.4,22,60),'渔网巷2':('渔网巷',.25,20,-.3,1.7,2.0,22,60),'鱼市场':((13,38,1.8),(-13,22,3.4),21,(-8,28),55),'码头路2':('码头路',.47,30,3.5,1.75,2.4,22,75),'码头路3':('码头路',.8,30,-3,1.75,2.4,22,75),'港口夜':((-3,150,2.6),(-8,30,9),26,(-5,60),130),'退潮0':((58,60,1.6),(88,84,1.4),22,(75,66),60),'贝壳街':('贝壳街',.452,26,1.6,1.75,3.2,22,65),'后巷':('海星石阶',.35,18,.1,1.75,.4,20,60),'高处':((-150,430,170),(10,-60,0),28,None,0)}
D=[('b0','#2f6f86'),('b1','#3f7a5e'),('b2','#a5452f'),('b3','#d9a03c'),('b4','#e8e0cc'),('b5','#274a66')]
def MATS(E):
    m=E['mat'];v=.1
    for n,c in(('w0','#e6d3b0'),('w1','#e3c79c'),('w2','#e8dcc4'),('w3','#dfb58c'),('w4','#d99f80'),('w5','#cf8a5c'),('w6','#c9b58f')):m(n,c,var=v)
    m('ro','#b5714a','brick','#a5633f',bw=.24,rh=.34,mt=.03,mc='#7d472c',var=.16);m('ro1','#a96a4a','brick','#975a3c',bw=.24,rh=.34,mt=.03,mc='#70402a',var=.16);m('ro2','#c08560','brick','#b07550',bw=.24,rh=.34,mt=.03,mc='#86543a',var=.16)
    m('st','#a59c89','stone','#988f7c',bw=.7,rh=.32,mt=.03,mc='#7b7363',var=v);m('st2','#b3a994','stone','#a69c87',bw=.6,rh=.3,mt=.03,mc='#857c6a',var=v);m('weed','#5d6b3a',var=.2);m('w9','#ece6d6',var=v);m('iron2','#3a3d3c',var=.05);m('dark','#2c241c',var=v);m('stain','#c4ae88',var=.12)
    for n,c in D:m(n,c,var=.1)
SV=BASE=dict(wall=['w0','w0','w2','w1','w0','w3','w2','w1','w4','w0','w2','w5','w6'],roof=['ro','ro','ro1','ro2'],base='st2',plinth=.45,trim='w9',lintel=None,h=3.1,pitch=.19,eave=.38,rake=.06,th=.12,fl2=0,chim='w2',chimp=.5,win=(.85,1.35),fascia='ro1',soffit='woodd',awn='canv',shedw='st2')
HI={'码头路':[3,3,4,2,3],'贝壳街':[2,3,3,2],'鱼市坡':[3,2,3],'灯光街':[2,2,3]}
def house(E,q):
    q=dict(q);r=random.Random(int(q['x0']*13+q['y0']*7));c=D[r.choice([0,0,1,1,2,3,4,5])][0]
    if q['name']=='鱼市场':return market(E,q)
    if q['name']=='小潮灯塔':return light(E,q)
    if q['role'] in('home','shop') and q['main'] and min(q['w'],q['d'])<13:q['fl']=max(q['fl'],r.choice(HI.get(q['street'],[1,2,2,3])))
    elif q['role']=='wing':q['fl']=r.choice([1,2])
    E['C'].SV=dict(BASE,door=[c],shut=c,dk=.55 if E['NIGHT'] else 0);fang.house(E,q)
    if not E['nr'](q['x'],q['y'],60) or q['role'] not in('home','shop') or not q['main']:return
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.05);hw,hd=q['w']/2,q['d']/2;box=f.box
    for i in range(1,q['fl']):      # 阳台、晾衣绳、花
        z=3.1+(i-1)*2.6;k=r.random()
        if k<.3:
            u=r.choice([-1,1])*hw*.42;w=min(1.3,hw*.5);box('w9',u-w,hd,z-.02,u+w,hd+.85,z+.1)
            for j in range(int(w*2/.16)+1):f.cyl('iron2',(u-w+j*.16,hd+.82,z+.1),(u-w+j*.16,hd+.82,z+1),.012,4)
            for e in(-1,1):f.cyl('iron2',(u+e*w,hd,z+1),(u+e*w,hd+.82,z+1),.018,4)
            f.cyl('iron2',(u-w,hd+.82,z+1),(u+w,hd+.82,z+1),.02,5)
            if r.random()<.6:E['pot'](*f(u+w*.6,hd+.5,z+.1),.8,'geo')
        elif k<.62:
            for e in(-1,1):f.cyl('iron2',(e*hw*.72,hd,z+.55),(e*hw*.72,hd+.5,z+.6),.018,5)
            oas.line(E,f(-hw*.72,hd+.5,z+.6),f(hw*.72,hd+.5,z+.6),r,max(3,int(hw*1.3)))
    if r.random()<.5:                 # 墙脚被海风咬掉的灰泥
        for _ in range(3):u=r.uniform(-hw+.3,hw-.9);w=r.uniform(.3,.8);box('stain',u,hd,.3,u+w,hd+.012,r.uniform(.6,1.3))
def market(E,q):      # 鱼市场：砖柱、瓦顶、四面开着
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.05);w,d=q['w']/2,q['d']/2;R=random.Random(3);n=max(4,round(q['w']/4.2));f.box('st2',-w-.6,-d-.6,-4,w+.6,d+.6,.04);S=dict(fang.S0,**BASE)
    for i in range(n+1):
        u=-w+2*w*i/n
        for e in(-1,1):f.box('st2',u-.3,e*d-.3,-.5,u+.3,e*d+.3,.9);f.box('w0',u-.24,e*d-.24,.9,u+.24,e*d+.24,4.2);f.cyl('woodd',(u,e*d,3.1),(u,e*(d-1.3),4.25),.07,6)
        f.box('woodd',u-.1,-d,4.0,u+.1,d,4.25)
        if i<n:
            for v in(-d*.42,d*.42):
                c=u+w/n;f.box('st2',c-1.4,v-.7,0,c+1.4,v+.7,.78);f.box('ice',c-1.3,v-.6,.78,c+1.3,v+.6,.9)
                for a in range(6):
                    for b in range(3):uu,vv=c-1.1+a*.42,v-.4+b*.4;k=R.choice(['fish','fish','hyd2','b2']);f.ball(k,(uu,vv,.96),.13,.4,8);f.quad(k,[(uu+.12,vv,.97),(uu+.24,vv-.08,.97),(uu+.24,vv+.08,.97)])
                if R.random()<.6:E['crate'](f,c-.6,v+1.1,0,1,'fish')
                f.cyl('iron2',(c,v,4),(c,v,3.0),.015,5);f.cyl('b1',(c,v,2.85),(c,v,3.05),.28,14,.08);f.ball('lit',(c,v,2.84),.09,1,8);v>0 and i%2==0 and E['lamp'](f(c,0,3.2),260,'#ffe2b0',.4)
    fang.roof(f,dict(S,pitch=.2,eave=1.0,rake=.7),'ro',2*w,2*d,4.25,True,'hip','w0')
def light(E,q):
    f=E['Fr'](q['x'],q['y'],0,q['z']);f.cyl('st2',(0,0,-1),(0,0,1.2),3.7,28,3.5);f.cyl('w9',(0,0,1.2),(0,0,16.8),3.1,32,1.9);f.cyl('w9',(0,0,16.8),(0,0,17.1),2.7,28)
    for i in range(24):a=math.tau*i/24;f.cyl('iron2',(2.55*math.cos(a),2.55*math.sin(a),17.1),(2.55*math.cos(a),2.55*math.sin(a),18.1),.025,4)
    f.cyl('lit',(0,0,17.1),(0,0,19.2),1.25,16);f.cyl('b1',(0,0,19.2),(0,0,20.6),1.6,20,.1)
HOUSE=house
def PRE(E):MATS(E);oas.mats(E)
BOATS=[(-14,96,.3),(-18,108,.5),(8,88,1.2),(12,104,1.7),(9,122,1.5),(-22,84,2.6),(24,96,.2),(30,112,-.3),(-34,100,.1),(-12,132,1.4),(16,140,1.6),(40,128,.4),(-44,118,.9),(52,110,.1)]
def things(E):
    H,Fr,ok,SL,W,cyl,ball,rope,box=[E[k] for k in('H','Fr','ok','SL','W','cyl','ball','rope','box')] if 'box' in E else [E[k] for k in('H','Fr','ok','SL','W','cyl','ball','rope')]+[None]
    R=random.Random(5);NI=E['NIGHT'];VW=E['VW'].replace('夜','');nm=__import__('streets').nm;P_=E['person'];COL=['b0','b1','b2','b3','b5']
    for i,(x,y,a) in enumerate(BOATS):
        if ok(x,y,300) and H(x,y)<.3:sboat(E,x,y,a,.02,COL[i%5],R,mast=i%3==0)
    if E['ok'](75,66,150):      # 退潮：小船躺在沙上，网晒在木架上
        for i,(x,y,a) in enumerate(((58,68,.5),(64,74,.9),(73,72,.35),(84,78,.7),(95,82,.55),(103,90,.8))):
            if H(x,y)>-.2:sboat(E,x,y,a,H(x,y)+.12,COL[(i*2)%5],R,tilt=.22*(-1)**i,mast=i%3==1)
        for k in range(4):
            x,y=62+k*8.5,56+k*4.2;f=Fr(x,y,.5,H(x,y))
            for u in(-3,0,3):f.cyl('wood',(u,0,-.3),(u+.05,0,2.1),.06,6)
            f.cyl('wood',(-3.2,0,2.0),(3.2,0,2.05),.045,6);net(f,-3,3,2.0,1.5,R)
    for n,step in(('渔网巷',9),):      # 网晾在两边屋子之间，不是每一段都有
        if VW!=n:continue
        L=SL[n]
        for i in range(int(L.length/step)):
            if R.random()<.35:continue
            x,y,tx,ty=nm(L,i*step+R.uniform(0,3));w=W[n]/2+.7;e=R.choice([-1,1]);f=Fr(x-ty*w*e,y+tx*w*e,math.atan2(ty,tx)+(0 if e>0 else math.pi),H(x-ty*w*e,y+tx*w*e));l=R.uniform(1.6,2.6)
            for u in(-l,l):f.cyl('woodd',(u,0,-.3),(u,0,2.3),.055,6)
            f.cyl('woodd',(-l-.2,0,2.2),(l+.2,0,2.2),.04,6);net(f,-l,l,2.18,R.uniform(1.2,1.8),R)
            for j in range(5):f.ball(R.choice(['org','fl0','white','teal']),(R.uniform(-l,l),-.35+R.uniform(-.15,.15),.13),.13,1,9)
    for n in('石阶','后巷'):
        pass
    for n in('灯塔石阶','海星石阶'):
        if ok(*SL[n].interpolate(.45,normalized=True).coords[0],190):E['steps'](n,pots=False)
    if VW in('石阶','后巷','渔网巷','盐罐巷'):     # 门口的花盆，有的人家多，有的没有
        for q in E['HS']:
            if q['main'] and q['role']=='home' and E['nr'](q['x'],q['y'],45) and R.random()<.55:
                f=Fr(q['x'],q['y'],q['a'],0)
                for _ in range(R.choice([1,2,4])):p=f(R.uniform(-.45,.45)*q['w'],q['d']/2+.45,0);E['pot'](p[0],p[1],H(p[0],p[1]),R.uniform(.5,.95),R.choice(['geo','geo','hyd']))
    if VW in('石阶','后巷'):
        n={'石阶':'灯塔石阶','后巷':'海星石阶'}[VW];L=SL[n]
        for t in range(int(L.length*.3),int(L.length*.9),13):
            x,y,tx,ty=nm(L,t+R.uniform(-3,3));w=4.2;a=(x-ty*w,y+tx*w);b=(x+ty*w,y-tx*w);z=H(x,y)+4.6
            if R.random()<.75:oas.line(E,(*a,z+R.uniform(-.4,.4)),(*b,z+R.uniform(-.4,.4)),R,7)
    # 码头路靠海一边：石头护岸、系船的铁桩、旧灯
    L=SL['码头路']
    for i in range(int(L.length/9)):
        x,y,tx,ty=nm(L,i*9);
        if not ok(x,y,120) or R.random()<.3:continue
        w=W['码头路']/2+2.6
        for e in(1,-1):
            px,py=x-ty*w*e,y+tx*w*e
            if H(px-ty*14*e,py+tx*14*e)<.6 and H(px,py)>.4:
                f=Fr(px,py,math.atan2(ty,tx),H(px,py));f.cyl('iron2',(0,0,-.2),(0,0,.5),.13,10);f.cyl('iron2',(0,0,.5),(0,0,.6),.19,10)
                if i%3==0:f.cyl('woodd',(1.5,0,-.2),(1.5,0,3.9),.07,7);f.cyl('b1',(1.5,-.35 if e>0 else .35,3.5),(1.5,-.35 if e>0 else .35,3.75),.2,10,.05);f.ball('lit',(1.5,-.35 if e>0 else .35,3.46),.1,1,8);NI and E['lamp'](f(1.5,-.35*e,3.3),120,'#ffc47a',.1)
                elif i%3==1:[f.cyl('rope',(-1.4,.2,j*.09),(-1.4,.2,.09+j*.09),.36-.03*(j%2),12) for j in range(3)];E['crate'](f,1.2,.1,0,1,'fish')
    if VW in('石阶','后巷'):E['folk']({'石阶':'灯塔石阶','后巷':'海星石阶'}[VW],[(11,.4,'pc1'),(21,-.5,'pc2'),(22,.3,'pc5')])
    elif VW in SL:E['folk'](VW,[(9,1.2,'pc1'),(10,.4,'pc5'),(16,-1.4,'pc2'),(24,.9,'pc3'),(33,-1.8,'pc6')])
    if VW=='鱼市场':
        for i in range(9):x,y=R.uniform(-22,2),R.uniform(20,33);P_(x,y,H(x,y)+.05,0,R.choice(['pc1','pc2','pc3','pc5']),ear=R.randint(1,3),skin=R.choice(['sk1','sk2','sk3']))
    if VW=='退潮':
        for x,y,c in((66,66,'pc1'),(67.2,66.6,'pc2'),(80,72,'pc5')):P_(x,y,H(x,y),R.uniform(0,6),c,ear=2)
    if VW in('港口','防波堤'):
        for x,y,c in((-4,118,'pc1'),(-6,121,'pc3')):P_(x,y,1.1,1,c,ear=1)
def net(f,u0,u1,z,h,R):
    n=int((u1-u0)/.16);m=R.choice(['net','net2'])
    sag=lambda t:h*(.75+.25*math.sin(t*3+R_))
    R_=R.uniform(0,6)
    for i in range(n+1):
        t=i/n;f.cyl(m,(u0+(u1-u0)*t,.0,z),(u0+(u1-u0)*t+.12*math.sin(i),.12*math.sin(i*.7),z-sag(t)),.009,3)
    for j in range(int(h/.16)):f.cyl(m,(u0,.03*math.sin(j),z-j*.16),(u1,.03*math.cos(j),z-j*.16-.02),.008,3)
    f.cyl('rope',(u0,0,z),(u1,0,z),.02,5)
def sboat(E,x,y,a,z,m,R,tilt=0,mast=False):     # 三种颜色的小渔船，船漆和家里的门同一桶
    f0=E['Fr'](x,y,a,z);ct,st=math.cos(tilt),math.sin(tilt)
    f=lambda u,v,w:f0(u,v*ct-w*st,v*st+w*ct);n=12;L=2.7;fa=E['face']
    hw=lambda t:1.0*(1-max(0,(t-.45)/.55)**2.2)*(.82+.18*min(1,t/.3));sh=lambda t:.72+.42*max(0,t-.55)**2*3+.08*(1-t)
    S=lambda t:[(0,-.18),(.55*hw(t),-.1),(.88*hw(t),.25),(hw(t),sh(t)-.14),(hw(t)*1.02,sh(t))]
    T=[i/n for i in range(n+1)]
    for t,t2 in zip(T,T[1:]):
        A,B=S(t),S(t2);u,u2=-L+2*L*t,-L+2*L*t2
        for k in range(4):
            c=['b4','b4',m,'w9'][k]
            for e in(-1,1):Q=[f(u,e*A[k][0],A[k][1]),f(u2,e*B[k][0],B[k][1]),f(u2,e*B[k+1][0],B[k+1][1]),f(u,e*A[k+1][0],A[k+1][1])];fa(c,Q,None,True);fa('wood',Q[::-1],None,True)
        fa('wood',[f(u,-A[2][0]*.95,.2),f(u2,-B[2][0]*.95,.2),f(u2,B[2][0]*.95,.2),f(u,A[2][0]*.95,.2)])
    A=S(0);fa(m,[f(-L,-A[4][0],A[4][1]),f(-L,-A[2][0],A[2][1]),f(-L,0,-.18),f(-L,A[2][0],A[2][1]),f(-L,A[4][0],A[4][1])]);fa(m,[f(-L,-A[4][0],A[4][1]),f(-L,-A[2][0],A[2][1]),f(-L,0,-.18),f(-L,A[2][0],A[2][1]),f(-L,A[4][0],A[4][1])][::-1])
    for u in(-1.5,-.1,1.2):
        w=hw((u+L)/2/L)*.97;Q=[f(u-.15,-w,.5),f(u+.15,-w,.5),f(u+.15,w,.5),f(u-.15,w,.5)];fa('wood',Q);fa('wood',Q[::-1])
    if mast:E['cyl']('woodd',f(.5,0,0),f(.45,0,4.2),.05,7,.03);E['cyl']('canv',f(.5,.02,1.2),f(-1.9,.05,1.35),.13,8,.09)

G_=['#d58a62','#c06f4c','#cf8a5c','#e0a070']
DOTS=[('码头路',14,['#2f6f86','#a5452f','#3f7a5e'],-2,'dot')]
CHG=[('港边的一排高屋','灰泥墙，两到四层，颜色晒淡了，门和窗板跟自家的船同一桶漆','s',('码头路',.47)),('沙滩和晒网场','退潮时小船躺在沙上，网晒在木架上','p',(82,68)),('鱼市场','原地重做：砖柱、瓦顶、四面开着','b',59),('渔网巷','有的人家门前晾网，坐着补','s',('渔网巷',.62)),('灯塔石阶','门口的花盆，两边拉过去的晾衣绳','s',('灯塔石阶',.4)),('海星石阶','窄，一直是影子，下到码头路就看到水','s',('海星石阶',.5)),('贝壳街','两边是店，楼上住人','s',('贝壳街',.475)),('小潮灯塔','原地重做：白塔，绿顶，不涂条纹','b',63),('沙堤公园','沙地、松树、几条翻过来的旧船，沉船和滑梯拿掉','p',(214,-108))]
MD="""# 海边小镇：从海上认得出自己的家

不靠放大的东西。大章鱼、船头门、天上的大鱼、公园里的沉船全部拿掉。路、房子的位置和 47 处设施都不动。

## 样子从哪里来
这里的人靠捕鱼过日子。船漆贵，刷完船剩下的那一点，就拿来刷门和窗板，所以一家的船和一家的门是同一个颜色。天快黑时从海上回来，先看到的是自己家的窗板。

## 房子
- 灰泥墙，颜色很接近：米黄、沙色、淡杏色，偶尔一间橘红。都被太阳晒淡了，墙脚被海风咬掉一点灰泥。
- 窄而高。港边两到四层，紧紧挨着，越往坡上越矮。屋顶是土色瓦，不太斜。
- 窗是直的，两边木窗板，蓝、绿、砖红、黄、白。阳台很小，铁栏杆，放一盆花或者晾衣服。不是每家都有。

## 每个地方
- **港边（码头路）：** 一排高屋对着水，从木栈桥回头看，整个镇都在眼前。晚上只有一半的窗亮着，灯影掉在水里。
- **沙滩和晒网场：** 退潮时小船歪在沙上，网晒在木架上。大部分沙滩是空的。
- **鱼市场：** 在原来的地方重做。砖柱，瓦顶，四面开着，石台上铺冰。早上最忙，下午用水冲干净。
- **渔网巷：** 有的人家门前架着网，坐着补，旁边几个浮球。巷子尽头看得到海。
- **两条石阶：** 从坡上走下来，两边是人家的门，花盆，头上几条晾衣绳。
- **贝壳街：** 两边是店，楼上住人。店门口摆一点货，街中间空着。
- **小潮灯塔：** 白塔，绿顶，不涂红白条。
- **沙堤公园：** 沙地、松树、几条翻过来的旧船，小孩自己会玩。

图是大概的样子，细节由 Codex 决定。
"""

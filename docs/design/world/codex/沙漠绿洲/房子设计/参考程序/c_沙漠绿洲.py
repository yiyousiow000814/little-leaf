import math,random
from th import *
import oas
TITLE='沙漠绿洲';G=globals()
P=dict(rel=1,real=1,noclouds=1,org=(14000,7800),land='#d9ab6c',sunE=4.8,amb=.8,sunC='#ffe2b4',nexp=2.3,exp=.4,sea=False,shd=.3,horizon='#d2ac75',trees=['palm'],wood=-.6,sky=('#6f9fbd','#f4e0bd'),basec='#b07a52',
sun={'双月井':(262,20),'驼队路':(255,20),'地毯市集':(205,58),'香料大街':(262,14),'枣园':(262,15),'树下':(285,13),'渠边':(262,14),'湖边':(275,11),'巷口':(262,24),'住家巷':(270,20),'廊下':(262,18)},cut='沙漠绿洲',pc=dict(park='#c9b67a',garden='#cdb079',oasis='#c8ac70',green='#c9b67a',date1='#b89f63',date2='#b89f63',date3='#b89f63',court_d='#d5b481',walk='#d9bd8c',court='#d3b17c',plaza_d='#dcb67c'),rc={'人行道石板':'#d8bb8a','巷子':'#d2af78','步道红砖':'#cda874','柏油（大街）':'#cbae7f'},pave=[('香料大街','dust',(0,1),None)])
BOX=(13534,7318,14385,8262)
import sys
if 'plan' in sys.argv[0]:P['land']='#e6c78e'
P['vexp']={'高处':-.05,'集会堂':.3}
ALIAS={'住家巷':(14175,7752)}
STY=dict(kind='adobe',walls=['#c79c6a'],paint=['#2f6f8f'],fence='wood',hedge='leaf3',base='basec')
WELL=(100,-109);FLAT=[(100,-109,6.4,9,0,5.7,3.8)]
V={'双月井':((90.2,-98.6,5.0),(101.5,-110.5,-.6),23,(96,-106),46),'水边':((92.8,-103.5,.9),(104,-113.5,-.3),19,(97,-108),40),'驼队路':('驼队路',.27,-22,-3.3,1.75,1.0,24,60),'地毯市集':('地毯市集',.355,22,.4,1.65,2.2,22,55),'香料大街':('香料大街',.4705,24,3.6,1.7,1.5,28,60),'枣园':((74,-398,2.1),(100,-250,9),24,(76,-388),46),'集会堂':((199,-88,2),(218,-109,5.2),21,(207,-96),50),'住家巷':('住家巷',.25,22,.2,1.7,2.0,23,50),'廊下':('香料大街',.4765,20,-7.1,1.65,1.7,24,50),'树下':((112.3,-114.9,1.95),(97.5,-107,.55),21,(104,-111),46),'渠边':('驼队路',.12,-20,5.6,1.15,1.1,24,55),'湖边':((58,-262,2.0),(92,-370,5),26,None,0),'巷口':('住家巷',.6,-20,.8,1.6,1.9,26,50),'高处':((-95,175,128),(62,-190,0),31,None,0)}
PRE=lambda E:(oas.mats(E),[E['mat'](a,b,var=.08) for a,b in(('sp1','#d08a2e'),('sp2','#a83c24'),('sp3','#d9b03a'),('sp4','#7f8440'),('sp5','#7a4a2a'),('sack','#b89a6c'))])
HOUSE=oas.house;PALM=oas.palm
def chan(E):
    # 驼队路旁的水渠，从高处往北流到香料大街
    from streets import nm
    L=E['SL']['驼队路'];w=E['W']['驼队路']/2+.95;C=[]
    for t in range(4,int(L.length*.40),2):x,y,tx,ty=nm(L,t);C.append((x+ty*w,y-tx*w))
    return C[::-1]+[(71.5,-160),(76.5,-200),(79,-238)]
def things(E):
    bind(E,G);R=random.Random(8);H=E['H'];NI=E['NIGHT'];F=oas.folk
    if E['NEAR']:oas.yards(E,random.Random(5))
    # 双月井：一口能走下去的老井，一口打水的小井，旁边是后来加的水槽
    if ok(*WELL,120) or not E['NEAR']:
        f,wl,sp_=oas.oldwell(E,*WELL);x,y=WELL
        oas.smallwell(E,x+9.5,y+5.5) if E['NEAR'] else 0
        for a,b,s in((-9.6,-10.6,1.0),(-11.4,-8.2,.85),(3.6,-9.0,1.05),(13.5,3.0,.9),(-2.0,-13.5,.8)):oas.palm(E,x+a,y+b,H(x+a,y+b),s)
        if E['NEAR']:
            oas.oldtrough(E,x-8.6,y-4.4,1.25,5.6,1.1,'ston',R=R);oas.oldtrough(E,x-7.0,y-8.9,.95,3.4,.95,'ston2',R=R)
            oas.shrub(E,x+8.5,y-3.2,H(x+8.5,y-3.2),3.1,R)
            oas.mass(Fr(x+8.6,y-2.0,.25,H(x+8.6,y-2.0)),-2.2,-.35,2.2,.35,-1,.42,'ea3',0,.2,5,par=0)
            for dx,c,s in((-1.2,'rb0','cl0'),(-.3,'rb2','cl1'),(1.3,'rb3','cl0')):F(E,x+8.6+dx,y-2.0+dx*.25+.25,.2+R.uniform(-.5,.5)-.0,c,s,(1,.1),sit=True)
            pt=lambda d,a:(x+sp_(d,a)[0]*math.cos(a),y+sp_(d,a)[0]*math.sin(a),sp_(d,a)[1])
            for d,a,c,s,car in((5,-.6,'rb1','cl0','jar'),(3,-1.25,'rb4','cl1',None),(1,-.35,'rb2','cl0','head')):p=pt(d,a);F(E,p[0],p[1],a+math.pi/2+R.uniform(-.6,.6),c,s,(1,p[2]),carry=car)
            for d,a in((0,-1.35),(0,-1.5),(5,-.95)):p=pt(d,a);q=E['Fr'](p[0],p[1],0,H(p[0],p[1])+p[2]);oas.jar(q,0,0,0,R.uniform(.55,.8),'pot')
            oas.camel(E,x-11.6,y-5.0,-.25,rug=False);oas.camel(E,x-10.2,y-10.6,.35,rug=False);F(E,x-10.6,y-7.4,2.0,'rb0','cl0')
            for a,b,c in((-5.6,-11.8,1),(-4.6,-10.9,2.5),(-6.4,-12.9,.2),(14,8,2)):oas.goat(E,x+a,y+b,c,R)
            z=lambda a,b:H(x+a,y+b)
            for a,b in((10.5,-8.5),(16.2,-6.4)):cyl('pole',(x+a,y+b,z(a,b)-.4),(x+a+.1,y+b,z(a,b)+2.0),.05,6)
            oas.line(E,(x+10.6,y-8.5,z(10.5,-8.5)+1.95),(x+16.3,y-6.4,z(16.2,-6.4)+1.9),R,6)
            F(E,x+12.2,y-7.0,3.4,'rb4','cl0');F(E,x+9.4,y+7.1,2.8,'rb1','cl1',carry=None);F(E,x+2,y+9,1,'rb0','cl0',.68);F(E,x+3.1,y+9.6,3,'rb3','cl1',.62)
            for _ in range(26):a,b=R.uniform(-13,15),R.uniform(-13,12);(math.hypot(a,b)>7.5) and ball(R.choice(['ston','ea2']),(x+a,y+b,H(x+a,y+b)),R.uniform(.06,.2),.6,6,.2)
            if NI:
                oas.moon(E,E['cam'],(100,-109),21,0,20)
                for d,a in((0,-.15),(5,-1.15)):p=pt(d,a);q=(p[0],p[1],H(p[0],p[1])+p[2]+.35);cyl('cop2',(q[0],q[1],q[2]-.33),(q[0],q[1],q[2]-.12),.08,8);ball('lit',q,.09,1.3,8);E['lamp'](q,170,'#ffad5a',.08)
    oas.lake(E)
    # 水渠和沿水的树
    C=chan(E);oas.channel(E,C)
    n=0
    for i in range(3,len(C)-1,5):
        x,y=C[i];a,b=C[i+1];l=math.hypot(a-x,b-y);nx,ny=(b-y)/l,-(a-x)/l
        cx,cy=x+nx*1.35,y+ny*1.35
        from shapely.geometry import Point
        if not ok(cx,cy,110 if E['NEAR'] else 900) or math.hypot(cx-E['cam'][0],cy-E['cam'][1])<8 or any(math.hypot(q['x']-cx,q['y']-cy)<math.hypot(q['w'],q['d'])/2+.6 for q in E['HS']):continue
        n+=1;oas.basin(E,cx,cy,1.2)
        if n%3==2:oas.shrub(E,cx,cy,H(cx,cy)+.1,1.15,R,'pomr')
        else:oas.palm(E,cx,cy,H(cx,cy)+.05,.9)
    # 地毯市集：棕榈枝棚
    if ok(-63,-40,150):
        L=E['SL']['地毯市集'];w=W['地毯市集']/2+1.5
        from streets import nm
        t=L.length*.24;k=0
        while t<L.length*.66:
            ln=R.uniform(5.5,8.5);x,y,tx,ty=nm(L,t+ln/2);z=H(x,y);f=Fr(x,y,math.atan2(ty,tx),z);h=4.4+.45*R.random();dn=R.uniform(.55,.9);gone=R.random()<.16
            for u in(-ln/2+.15,ln/2-.15):
                for e in(-1,1):f.cyl('pole',(u,e*w,-.8),(u,e*(w-.04),h+.05),.085,8)
                f.cyl('pole',(u,-w-.35,h-.03),(u,w+.35,h+.03),.075,8)
            for v in(-w*.92,-w*.32,w*.32,w*.92):f.cyl('pole',(-ln/2-.2,v,h+.08),(ln/2+.2,v+R.uniform(-.15,.15),h+.08),.05,7)
            if not gone:oas.reed(f,-ln/2,-w,ln/2,w,h+.15,R,.2,dn)
            for _ in range(R.choice([0,1,1,2])):   # 破的地方用旧布补
                cu,cv,a_,b_=R.uniform(-ln*.3,ln*.3),R.uniform(-w*.5,w*.5),R.uniform(.7,1.4),R.uniform(.8,1.5);cm=R.choice(['cl0','cl1','cl1','rb2'])
                for i in range(4):
                    for j in range(4):
                        g=lambda i,j:(cu-a_+2*a_*i/4,cv-b_+2*b_*j/4,h+.2-.25*math.sin(math.pi*i/4)*math.sin(math.pi*j/4));Q=[g(i,j),g(i+1,j),g(i+1,j+1),g(i,j+1)];f.quad(cm,Q);f.quad(cm,Q[::-1])
            if NI:
                for u in(-1.5,1.5):p=f(u,0,h-.9);cyl('cop2',(p[0],p[1],p[2]+.3),(p[0],p[1],p[2]+.9),.012,4);lantern(p,.8,'cop2');E['lamp'](p,60,'#ffad5a',.1)
            for e in(-1,1):   # 毯子：挂在墙边的横杆上，卷着立着，叠着
                for u in([-ln*.28,ln*.22]):
                    if R.random()<.5:rug(E,f,u,e*(w-.12),e,R)
            if k%3==1:
                g=Fr(*f(R.uniform(-1,1),(w-1.1)*(1 if k%4 else -1),0)[:2],f.a+(math.pi if k%4 else 0),H(*f(0,w-1,0)[:2]));flatrug(g,0,0,1.0,1.7,R.randrange(6))
            t+=ln+R.uniform(.4,1.6);k+=1
        for dt,o,c,s,cr in((7.6,-1.2,'rb0','cl0',None),(8,1.3,'rb1','cl0','jar'),(13,.2,'rb4','cl0',None),(19,-.9,'rb2','cl0',None),(26,.8,'rb0','cl3','head')):walk(E,'地毯市集',dt,o,c,s,cr)
    if '香料大街' in E['VW']:
        for dt,o,c,s,cr in((9,4.6,'rb0','cl2',None),(12,6.0,'rb1','cl0',None),(13,5.6,'rb4','cl0',None),(19,4.2,'rb2','cl0','head'),(26,5.0,'rb3','cl1',None),(16,-4.8,'rb0','cl3',None),(33,-1,'rb2','cl0',None)):walk(E,'香料大街',dt,o,c,s,cr)
    if '香料大街' in E['VW'] or '廊下' in E['VW']:spice(E,random.Random(12))
    if '住家巷' in E['VW']:
        for dt,o,c,s,cr in((11,-.5,'rb1','cl0','head'),(17,.7,'rb3','cl0',None)):walk(E,'住家巷',dt,o,c,s,cr)
        x,y,a=pos(E,'住家巷',14,1.1);oas.goat(E,x,y,a,R);x,y,a=pos(E,'住家巷',15,.6);oas.goat(E,x,y,a+2,R)
    if '廊下' in E['VW']:
        for dt,o,c,s,cr in((8,-7.0,'rb0','cl0',None),(13,-7.8,'rb1','cl0','jar'),(12,-3,'rb2','cl0',None),(18,-2.5,'rb4','cl1',None)):walk(E,'香料大街',dt,o,c,s,cr)
    if '驼队路' in E['VW']:
        for dt,o,c,s,cr in((8,2.2,'rb0','cl0','jar'),(12,1.2,'rb2','cl0',None),(20,-3.2,'rb1','cl0',None),(30,-2.4,'rb4','cl0',None)):walk(E,'驼队路',dt,o,c,s,cr)
        x,y,a=pos(E,'驼队路',15,1.8);oas.camel(E,x,y,a,rug=False);x,y,a=pos(E,'驼队路',20.5,1.5);oas.camel(E,x,y,a+.1,rug=False)
    if '湖边' in E['VW']:
        for a,b,c,q,cr in((61.5,-268.5,'rb1','cl0',None),(62.8,-268.8,'rb0','cl2',None),(71,-271,'rb2','cl0','head')):F(E,a,b,-1.4,c,q,1,carry=cr)
        for a,b in((66,-269),(67.2,-268.2)):oas.goat(E,a,b,-1.2,R)
    if '枣园' in E['VW']:garden(E,R)
    else:groves(E,R)
SPOT=[]
def json_spot():
    import json;json.dump(SPOT,open('/tmp/t/spot.json','w'))
def free(E,x,y,r):
    for q in E['HS']:
        c,s=math.cos(q['a']),math.sin(q['a']);u,v=(x-q['x'])*c+(y-q['y'])*s,-(x-q['x'])*s+(y-q['y'])*c;pd=max(0,oas.porchdep(E,q)) if q['main'] else 0
        if abs(u)<q['w']/2+.6 and -q['d']/2-r*.6<v<q['d']/2+pd+r*.55:return False
    return True
def spice(E,R):
    # 香料大街：晒在地上的香料、坐着卖的人、布袋、草棚。中间留给走路和驼队
    from streets import nm
    from shapely.geometry import Point
    H=E['H'];L=E['SL']['香料大街'];w=E['W']['香料大街']/2;t=L.length*.36;S=['sp1','sp2','sp3','sp4','sp5']
    while t<L.length*.72:
        for e in(-1,1):
            if R.random()<.22:continue
            o=w+R.uniform(.95,1.25);x,y,tx,ty=nm(L,t+R.uniform(-1,1));x,y=x-ty*o*e,y+tx*o*e
            if math.hypot(x-E['cam'][0],y-E['cam'][1])<5.6:continue
            if not free(E,x,y,2.1) or any(E['SL'][n].distance(Point(x,y))<E['W'][n]/2+1 for n in E['SL'] if n!='香料大街'):continue
            SPOT.append((x,y,math.atan2(ty,tx)))
            f=Fr(x,y,math.atan2(ty,tx)+(0 if e>0 else math.pi)+R.uniform(-.12,.12),H(x,y)+.02);k=R.choice([0,0,1,1,2,3])
            zz=lambda u,v:H(*f(u,v,0)[:2])-f.z
            if k<2:      # 草席上晒着、摆着
                n=R.choice([2,3,3]);ln=n*1.05
                f.box('mat1',-ln/2-.15,-.75,-.2,ln/2+.15,.75,.01)
                for i in range(n):
                    u=-ln/2+.52+i*1.05;c=S[(i+R.randrange(5))%5]
                    if k==0:
                        f.cyl('mat1',(u,0,.05),(u,0,.12),.46,16,.5);f.cyl(c,(u,0,.1),(u,0,.15),.44,16,.38)      # 圆竹匾，薄薄一层
                    else:
                        for v in(-.35,.32):f.cyl(R.choice(['mat1','sack','sack']),(u,v,.0),(u,v,.42),.2,12,.23);f.cyl(S[R.randrange(5)],(u,v,.4),(u,v,.6),.21,12,.04)   # 敞口布袋
                p=f(R.uniform(-.6,.6),1.15,0);oas.folk(E,p[0],p[1],f.a+math.pi+R.uniform(-.4,.4),R.choice(['rb0','rb2','rb4','rb1']),R.choice(['cl0','cl2']),(1,H(p[0],p[1])*0+.02),sit=True)
                if R.random()<.6:
                    h=2.25+R.uniform(-.1,.2)
                    for u in(-ln/2-.3,ln/2+.3):
                        for v,hh in((-.95,h-.25),(1.35,h+.15)):f.cyl('pole',(u,v,-.4),(u+R.uniform(-.06,.06),v,hh),.045,6)
                    if R.random()<.5:oas.reed(f,-ln/2-.4,-1.2,ln/2+.4,1.5,h,R,.16,.95)
                    else:
                        c=R.choice(['cl0','cl1','cl2']);N=6
                        g=lambda i,j:(-ln/2-.35+(ln+.7)*i/N,-1.1+2.5*j/N,h-.25+.4*j/N-.22*math.sin(math.pi*i/N)*math.sin(math.pi*j/N))
                        for i in range(N):
                            for j in range(N):Q=[g(i,j),g(i+1,j),g(i+1,j+1),g(i,j+1)];f.quad(c,Q);f.quad(c,Q[::-1])
            elif k==2:   # 卸下来的货
                for i in range(R.randrange(4,8)):u,v=R.uniform(-1.1,1.1),R.uniform(-.5,.5);f.ball(R.choice(['sack','sack','mat1']),(u*.7,v,.2+.3*(i>4)),R.uniform(.26,.36),.8,12)
            else:
                for i in range(4):oas.jar(f,-.9+i*.6,R.uniform(-.2,.2),0,R.uniform(.5,.9),'pot')
        t+=R.uniform(3.6,5.6)
    json_spot()
    for dt,o,c,q in((14,1.2,'rb2','cl0'),(17,-1.0,'rb0','cl1'),(18,-.4,'rb3','cl0'),(24,1.6,'rb1','cl0'),(30,-1.4,'rb4','cl2'),(31,-.8,'rb0','cl0'),(38,1,'rb2','cl1')):walk(E,'香料大街',dt,o,c,q,R.choice([None,None,'head','jar']))
    x,y,a=pos(E,'香料大街',22,.2);oas.camel(E,x,y,a+math.pi,rug=False);x,y,a=pos(E,'香料大街',27.5,.5);oas.camel(E,x,y,a+math.pi+.1,rug=False)
def pos(E,n,dt,o):
    from shapely.geometry import Point
    from streets import nm
    L=E['SL'][n];c,t=E['cam'],E['tgt'];q=L.project(Point(c[0],c[1]));s=1 if L.project(Point(t[0],t[1]))>=q else -1;x,y,tx,ty=nm(L,q+s*dt);return x-ty*o*s,y+tx*o*s,math.atan2(ty*s,tx*s)
def walk(E,n,dt,o,c,s,cr):x,y,a=pos(E,n,dt,o);oas.folk(E,x,y,a+rnd.choice([math.pi/2,-math.pi/2])+rnd.uniform(-.4,.4),c,s,rnd.uniform(.95,1.05),carry=cr)
RP=[('cl2','cl0','cl3'),('cl3','cl0','cl2'),('cl1','cl2','cl0'),('rb4','cl1','rb1'),('cl0','cl2','cl1'),('rb1','cl0','cl2')]
def pat(i,j,N,M,p):
    e=min(i,j,N-1-i,M-1-j)
    if e==0:return p[0]
    if e==1:return p[1] if (i+j)%2 else p[2]
    if e==2:return p[0]
    a=abs((i-3)%8-4)+abs(j-(M-1)/2);return p[2] if a<2 else (p[1] if a<3.2 else p[0])
def flatrug(f,u,v,w,l,k):
    N,M=22,13;p=RP[k];[f.quad(pat(i,j,N,M,p),[(u-w+2*w*j/M,v-l+2*l*i/N,.05),(u-w+2*w*(j+1)/M,v-l+2*l*i/N,.05),(u-w+2*w*(j+1)/M,v-l+2*l*(i+1)/N,.05),(u-w+2*w*j/M,v-l+2*l*(i+1)/N,.05)]) for i in range(N) for j in range(M)]
def rug(E,f,u,v,e,R):
    z=E['H'](*f(u,v,0)[:2])-f.z;k=R.random()
    if k<.78:   # 搭在横杆上
        w,l=R.uniform(.6,.8),R.uniform(1.5,1.9);top=z+2.25;p=RP[R.randrange(6)];N,M=20,11
        for uu in(u-w-.15,u+w+.15):f.cyl('pole',(uu,v,z-.3),(uu,v,top+.12),.05,7)
        f.cyl('pole',(u-w-.3,v,top),(u+w+.3,v,top),.045,7)
        for i in range(N):
            for j in range(M):
                a=lambda i,j:(u-w+2*w*j/M,v-e*(.07+.03*math.sin(j*.9+i*.2)*(i/N)),top+.05-l*i/N);q=[a(i,j),a(i,j+1),a(i+1,j+1),a(i+1,j)];m=pat(i,j,N,M,p);f.quad(m,q);f.quad(m,q[::-1])
    else:
        for i in range(5):f.cyl(R.choice(['cl2','cl3','cl1','rb4','cl0']),(u-.6+i*.3,v-e*.1,z),(u-.6+i*.3,v+e*.12,z+R.uniform(1.3,1.8)),.12,12)
        for i in range(5):f.box(RP[i][0],u-.5,min(v-e*.35,v-e*1.05),z+.08*i,u+.45,max(v-e*.35,v-e*1.05),z+.08*i+.07)
def groves(E,R):
    from shapely.geometry import Point
    for g,p in E['R']['地块']:
        if not str(p['kind']).startswith('date'):continue
        x0,y0,x1,y1=[v-o for v,o in zip(g.bounds,P['org']*2)]
        for i in range(int((x1-x0)/6)+1):
            for j in range(int((y1-y0)/6)+1):
                x,y=x0+i*6+R.uniform(-.6,.6),y0+j*6+R.uniform(-.6,.6)
                if not ok(x,y,420) or not g.contains(Point(x+14000,y+7800)):continue
                oas.palm(E,x,y,H(x,y),1)
                f=Fr(x+3,y+3,0,H(x+3,y+3));f.box(['pt1','pom','pt2','pt3'][(i+j)%4],-2,-2,-.5,2,2,.35)
def garden(E,R):
    # 枣椰园三层：高的枣椰，中间石榴橄榄，地上一格一格的菜
    x0,y0=60,-392;H=E['H']
    for i in range(7):
        for j in range(4):
            x,y=x0+i*5.2,y0+4+j*5.2;z=H(x,y)
            if y>-366:continue
            f=E['Fr'](x,y,0,z)
            for a in range(4):g=E['Fr'](x,y,a*math.pi/2,z);g.box('ea2',-2.05,2.05,-.4,2.3,2.3,.14)
            f.box('soil',-2.05,-2.05,-.4,2.05,2.05,.04)
            m=['pt2','pt3','pom','pt1'][(i*3+j)%4]
            for r_ in range(5):
                for c_ in range(7):oas.tuft(m,f(-1.7+c_*.56+R.uniform(-.08,.08),-1.6+r_*.8,.03),R.uniform(.3,.5),R)
            if (i+j)%2==0:oas.palm(E,x+2.5,y+2.5,H(x+2.5,y+2.5),1.0)
            elif (i*2+j)%3==0:oas.shrub(E,x-2.4,y+2.4,H(x-2.4,y+2.4),1.2,R,'pomr')
    oas.channel(E,[(x0+2.6+i*5.2-.0,-394+0*i) for i in range(1,8)],.45,90,9)
    for x,y,c,s,cr in((79,-388,'rb1','cl0',None),(84,-383.5,'rb0','cl2','jar'),(71.5,-383,'rb2','cl0',None)):oas.folk(E,x,y,R.uniform(0,6),c,s,1,carry=cr)
DOTS=[]
CHG=[('出水口：驼队客栈前','水从东边高坡的地下暗渠进城，在这里第一次露面，走远路的人先喝一口','s',('驼队路',.38)),
('双月井','一口能走下去的老井，一口用绳打水的小井；旁边两条旧水槽给骆驼和羊喝','p',(76,-93)),
('驼队路北段的水渠','半米宽的石渠贴着路边往低处流，枣椰和石榴只沿着它长','s',('驼队路',.2)),
('往湖边的路','洗过东西的水最后流去湖边浇地，树跟着水一直走到湖','p',(77,-205)),
('枣椰园','最高是枣椰，中间是石榴，地上一格一格种菜，一层给一层遮阴','p',(80,-415)),
('地毯市集','巷子上搭棕榈枝棚，有的破了用旧布补；毯子只挂在卖的人门口','s',('地毯市集',.45)),
('香料大街','有的店接出土拱廊，有的只搭草棚，有的没开门；路面铺土色的旧石板','s',('香料大街',.45)),
('蓝顶集会堂','原地重做：厚土墙，圆顶改小，蓝釉砖只贴在顶上，白天不刺眼','b',107)]
MD="""# 沙漠绿洲：跟着水走（方向稿）

不靠放大的东西。特色来自水、影子、土墙和过日子的方法，所有东西都是真实大小。路、房子的位置和 43 处设施都不动。

## 一条水，管整座城
水从东边高坡的地下暗渠进城，按高低往下流：先给人喝，再给牲口喝，再洗东西，最后浇树。树只长在有水的地方，没有水的地方只有土墙和影子。
1. 驼队客栈前的出水口：第一口水，海拔约 107。
2. 双月井：村里最老的一口井，不太圆，半径约 5 米，只有一边有踏步能走到水边。后来旁边又挖了一口小井，用绳子打水。两口井，晚上两个月亮，所以叫双月井。旁边两条旧石槽给骆驼和羊喝，一棵大树下面有土凳，大家等水时坐着。
3. 驼队路北段：路边半米宽的石渠，每隔六米多有石板可以跨过去，过香料大街时走石板下面。沿渠种枣椰和石榴。
4. 往湖边的路：水继续往下，浇路边和湖边的树。
5. 湖对岸的枣椰园：上层枣椰，中层石榴，下层一格一格的菜。

## 每条街遮太阳的方法不同
- 地毯市集：棕榈枝棚高低不齐，有的地方破了，用旧布补。毯子一到两米，只挂在卖的人门口。
- 香料大街：有钱的店接出土拱廊，别家搭草棚，有的什么都没有，也有几家没开门。太阳就是用来晒香料的：两边人行道上铺草席，竹匾里薄薄一层辣椒、姜黄和籽，人坐在旁边卖，累了就拉一块旧布遮一遮。车道一直空着，给车和驼队。
- 驼队路：树荫。南段没有水，也就没有树，只有房子的影子。
- 住家的巷子：靠厚墙和窄巷，没有装饰。

## 感觉比清单重要
下面不是要逐项检查的规则。做的时候看画面：站在那里舒不舒服，想不想走进去。
傍晚坐在井边那棵树下，太阳很低，影子拉得很长，有人上来打水，骆驼在远处喝水。巷子里一边是影子，一边墙还亮着，羊自己走回家。湖边没有做什么，只有水、枣椰和对面的沙丘。
院墙照地图上每家院子的边。有的墙里探出石榴，有的屋顶晾着衣服，有的店今天没开。空的地方就让它空着。

## 房子
- 手抹的土墙，圆角，下面厚上面薄，颜色都是很接近的土色，偶尔一间刷白。
- 窗小而深，木格子。墙顶有的伸出木梁，有的有一排三角小孔。
- 二楼常常只盖一半，另一半是晒枣、晾布的平台。
- 少数几家有风塔，高两三米。
- 蓝顶集会堂：厚墙，圆顶改小，蓝釉砖只在顶上。

图是大概的样子，细节由 Codex 决定。水管、电线、路灯和车道还没有查。
"""
def draw2(d,l,px):
    from shapely.geometry import LineString,Point
    import streets,rp,sys
    from streets import nm
    R_=rp.load('沙漠绿洲');SL,W=streets.streets(R_,14000,7800,{},{});rd=random.Random(4)
    c=chan(dict(SL=SL,W=W));a=[(26.6,3),(60,-20),(110,-60)]
    d.line(l(c),fill='#f3e6c8',width=int(3.4*px));d.line(l(c),fill='#2f93a8',width=max(3,int(1.9*px)))
    def tr(x,y,r=2.1):
        for k in range(1):u,v=l([(x,y)])[0];q=r*px;d.ellipse((u-q*.7,v-q*.5,u+q*1.2,v+q*1.3),fill='#a98f58');d.ellipse((u-q,v-q,u+q,v+q),fill=rd.choice(['#5f8f42','#6f9f4a','#527f3a']))
    L=LineString(c);t=3
    while t<L.length:
        p,q=L.interpolate(t),L.interpolate(min(L.length,t+1));n=math.hypot(q.x-p.x,q.y-p.y) or 1;tr(p.x+(p.y-q.y)/n*-1.6,p.y+(q.x-p.x)/n*-1.6);t+=8
    for g,p in R_['地块']:
        if str(p['kind']).startswith('date'):
            x0,y0,x1,y1=g.bounds
            for i in range(int((x1-x0)/6)+1):
                for j in range(int((y1-y0)/6)+1):
                    x,y=x0+i*6,y0+j*6
                    if g.contains(Point(x,y)):
                        d.polygon(l([(x-14000+3+a_,y-7800+3+b_) for a_,b_ in((-2.2,-2.2),(2.2,-2.2),(2.2,2.2),(-2.2,2.2))]),fill=['#8fae5a','#a8b866','#7d9f50'][(i+j)%3]);tr(x-14000,y-7800,1.9)
    x,y=WELL;u,v=l([WELL])[0]
    ob=lambda r:l([(x+r*(1+.07*math.sin(2*a+1)+.035*math.sin(3*a+.4))*math.cos(a),y+r*(1+.07*math.sin(2*a+1)+.035*math.sin(3*a+.4))*math.sin(a)) for a in [math.tau*k/40 for k in range(40)]])
    for r_,c_ in((6.4,'#c9b08a'),(5.0,'#a58c69'),(3.4,'#2f93a8')):d.polygon(ob(r_),fill=c_)
    for dx,dy,a,ln in((-8.6,-4.4,1.25,5.6),(-7.0,-8.9,.95,3.4)):p=[(x+dx+e*ln/2*math.cos(a),y+dy+e*ln/2*math.sin(a)) for e in(-1,1)];d.line(l(p),fill='#b59b78',width=int(1.8*px));d.line(l(p),fill='#2f93a8',width=max(2,int(.9*px)))
    u,v=l([(x+9.5,y+5.5)])[0];q=1.6*px;d.ellipse((u-q,v-q,u+q,v+q),fill='#a58c69');q*=.6;d.ellipse((u-q,v-q,u+q,v+q),fill='#2f93a8')
    for a,b in((-9.6,-10.6),(-11.4,-8.2),(3.6,-9.0),(13.5,3.0),(-2,-13.5),(8.5,-3.2)):tr(x+a,y+b)
    L=SL['地毯市集'];w=W['地毯市集']/2+1.5;t=L.length*.24
    while t<L.length*.66:
        a,b,tx,ty=nm(L,t);d.line(l([(a-ty*w,b+tx*w),(a+ty*w,b-tx*w)]),fill='#8a6a3c',width=max(2,int(.5*px)));t+=1.05
    from shapely.affinity import translate
    L=SL['香料大街']
    for g,p in R_['房子']:
        if rd.random()<.4:continue
        if p.get('street')=='香料大街' and p['kind'] not in('shed','canopy','footbridge') and p.get('parts') and L.distance(translate(g,-14000,-7800))<W['香料大街']/2+9:
            h=translate(g,-14000,-7800);b=h.buffer(2.2,join_style=2).difference(h);z=L.buffer(W['香料大街']/2+1.2);b=b.difference(z);k=min(h.minimum_rotated_rectangle.exterior.coords,key=lambda q:L.distance(Point(q)));b=b.intersection(L.buffer(L.distance(h)+.3))
            for q in getattr(b,'geoms',[b]):
                if q.geom_type=='Polygon' and q.area>1:d.polygon(l(list(q.exterior.coords)),fill='#a5573a')

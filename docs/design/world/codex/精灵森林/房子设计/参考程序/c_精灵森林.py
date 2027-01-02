# 精灵森林：屋子是跟树商量着长出来的
import math,random,sys,os,numpy as np,gx,jing,anime
from gx import DAY,DUSK,NITE,BLUE,DAWN
import tk;tk.DEDUP=True
TITLE='精灵森林';OUT='新_精灵森林'
V_=sys.argv[2] if len(sys.argv)>2 else ''
DARK=V_[-1:]=='夜';GLO='#d6ff9a'
__import__('streets').PAT['mossp']=('#9a9468',['#a39c70','#8f9464','#a89f78','#86905e'],'soil')
P=dict(org=(2980,3900),land='#6f9a68',trees=['round'],wood=-9,noclouds=True,sea=False,watc='#5fb8a8',horizon='#5d8a66',lowhor=True,chip='#8a9a70',rc={'石砖':'#a6a888','平石收边':'#9aa07c','巷子':'#9a9c74','人行道石板':'#a6a888','步道红砖':'#a6a888'},pc=dict(glowpool='#4fb8a8',glade='#8fb46a',deck='#a08a60',fern='#5f9458',herb='#86a860',mossbed='#7fae58'),
 pave=[(k,'mossp',(0,1),None) for k in('月光小径','苔径','萤火小径','沿池小路','苔石小径')])
STY=dict(kind='pl',walls=['#c8b48a'],paint=['#7a6a4a'],two=.0,shopfl=[1,1,1])
NTREE=0
A=dict(DAY,sun=(205,48),grass=('#7fae6a','#548a60'),water=['#c4f0da','#8fdcc6','#54bfae','#2f9c98','#22808a'],fog='#c8e6d2',fogd=600,rip=.012,refl=.6,spk=-.9,shc='#86b0c0',bounce='#a4c08a',aoc='#5f9a98',shk=.84)
NT=dict(NITE,fog='#2f6a86',fogd=520,shc='#3f74a8',shk=.56,sunc='#9fd4ee',sunk=.62,aoc='#34608c',bounce='#4a7a8a',grass=('#4a8078','#386a6c'),water=['#7ae8d0','#46c8bc','#2a9cac','#1f7898','#1a5880'],lampc='#d8ff9a',sky=['#5f9ab4','#3f78a0','#285a8c','#1c4274','#142e5a'])
KIND={'远望':dict(sun=(232,30),refl=.28,fogd=11000,fogh=400,fog='#cfe6e6'),'远望夜':dict(NT,fogd=700),'古树':dict(sun=(196,46),fogd=1500),'苔径':dict(sun=(120,50),fogd=420,fog='#cfeac4'),'树屋':dict(sun=(190,46),fogd=480),'藤桥':dict(sun=(225,40),fogd=480)}
if DARK:A.update(NT)
A.update(KIND.get(V_,{}))
if V_=='萤光池夜':A.update(refl=.30,water=['#b4ffe6','#6ff0d8','#3fd0cc','#2aa8bc','#1f84a4'])
FAR={'远望':620,'远望夜':620,'古树':330}.get(V_,250)
V={'远望':((-2560,560,-18),(-10,-30,345),21,(0,0),90),'古树':((-58,248,13.0),(-10,-30,172),15,(-45,200),70),'树屋':((-259,-35,2.0),(-266.5,-60,92.8),18,(-264,-48),50),'藤桥':((219.4,-90.4,9.1),(196,-138,111.6),17,(208,-112),70),'苔径':('苔径',.225,40,.2,1.8,9,18,60),'萤光池夜':((66,214,15),(6,-30,152),15,(40,150),90),'萤火小径夜':('萤火小径',.195,-40,.2,1.8,14,17,60),'听叶学堂夜':((-205,24,2.0),(-190,0,93.4),18,(-197,12),50)}
CLEAR=[(V[V_][0][0],V[V_][0][1],9)] if V_ in V and not isinstance(V[V_][0],str) else []
if V_[:2]=='远望':P.pop('horizon',0)
if V_[:2]=='远望':CLEAR=[(-405,180,46)]
_G={}
def LEVEL(Gs,R,OX,OY,hx,hy):          # 萤光池的底往下挖一点
    from shapely.geometry import Point
    _G['a']=(Gs.copy(),OX,OY,hx,hy);g=[g for g,p in R['地块'] if p['kind']=='glowpool'][0].buffer(-2.5);x0,y0,x1,y1=g.bounds
    for j in range(int(y0/6-hy)-1,int(y1/6-hy)+2):
        for i in range(int(x0/6-hx)-1,int(x1/6-hx)+2):
            if g.contains(Point((i+hx+.5)*6,(j+hy+.5)*6)):Gs[j,i]-=3.2
def HP(x,y):
    from scipy.ndimage import map_coordinates as mc
    G,OX,OY,hx,hy=_G['a'];return float(mc(G,[[(y+OY)/6-.5-hy],[(x+OX)/6-.5-hx]],order=1,mode='nearest')[0])
def INWAY(x,y,D):          # 镜头和要看的东西之间不长树
    if isinstance(V[V_][0],str) or V_[:2]=='远望':return False
    (a,b,_),(p,q,_)=V[V_][:2];L=math.hypot(p-a,q-b);u=((x-a)*(p-a)+(y-b)*(q-b))/L;v=abs((x-a)*(q-b)-(y-b)*(p-a))/L;return -2<u<L and v<WAY.get(V_,.26)*u+1.5
WAY={'古树':.60,'萤光池夜':1.0,'树屋':.30}
def MATS(E):
    m=E['mat'];gx.base(E,dict(bk0='#8a7458',bk1='#6f5c4a',bk2='#9a8464',bg0='#94805f',bg1='#7f6c54',bgx='#86725a',ms0='#8fc25c',ms1='#6aa658',lv0='#7cb25a',lv1='#5f9c5c',lv2='#a4c766',bkd='#66543f',rs0='#b4b6a0',rs1='#9aa088',rs2='#c4bfa6',wv0='#c9ac74',wv1='#b2935f',dkw='#5a4636',hol='#4f4a40',vn='#6f9a4c',cap='#d8f0dc',mst='#efe6cc',rk='#9aa894',gw0='#ffe6a2'))
    for n,c,d in(('lfa','#5faa68','#3f8458'),('lfb','#7cbc64','#589650'),('lfc','#48987a','#317a68'),('lfe','#94cc66','#6aa652'),('lfg2','#b8dc70','#8cb858'),('lfx0','#7fc062','#5c9c54'),('lfx1','#93cc66','#6aa858'),('lfx2','#66b06a','#478a60')):m(n,c,var=0);m(n+'d',d,var=0)
    m('lgf','#6fb25c',var=0);m('lgg','#92c662',var=0);m('gloL','#efffb8',em=1.05,var=0);m('gloT','#a4ffe4',em=1.0,var=0);m('grf','#6fa062',var=0);m('fal','#e0fff2',var=0)
def HOUSE(E,q):
    if q['main'] and q['kind']=='tree_house' and E['dc'](q['x'],q['y'])<FAR+60:jing.home(E,q)
def FENCE(E,f,L,z0,z1,ht):pass
HEDGE=FENCE
def PRE(E):MATS(E);__import__('oas').mats(E)
def things(E):
    jing.SHADOW=V_ not in('藤桥','苔径','树屋')          # 树冠底下的光本来就是散的，这几张不要整片盖黑
    H=E['H'];r=random.Random(5);dc=E['dc'];OX,OY=E['OX'],E['OY']
    [jing.stones(E,k) for k in E['SL'] if k!='环林公路'];V_[:2]!='远望' and jing.oversteps(E)
    V_[:2]=='远望' and jing.wide(E);V_[:2]!='远望' and print('树',jing.forest(E,FAR));jing.giant(E,-10,-30);jing.ropes(E)
    if dc(40,145)<260 or V_[:2]=='远望':jing.pool(E)
    for g,p in E['R']['地块']:
        if p['kind']=='water' and g.area<2000:z=H(g.centroid.x-OX,g.centroid.y-OY);gx.sheet(E,g,lambda a,b,z=z:z+.25,6,300)
    for g,p in E['R']['小物件']:
        x,y=g.x-OX,g.y-OY;D=dc(x,y);k=p['kind'];s=int(abs(x*7+y*3))
        if D>140 or D<2.5:continue
        if k=='leaflamp':jing.leaflamp(E,x,y,H(x,y),s)
        elif k=='fern':jing.fern(E,x,y,H(x,y),.9,s,D<40)
        elif k in('mushroom','glowshroom','mushlog'):[jing.shroom(E,x+r.uniform(-.8,.8),y+r.uniform(-.8,.8),H(x,y),r.uniform(.5,1.2),s+i) for i in range(4)]
        elif k=='glow' and D<110:E['ball']('gloL' if s%2 else 'gloT',(x,y,H(x,y)+.12),.10,.7,7);jing.glow(E,x,y,H(x,y)+.3,1.3,.4 if DARK else .10)
        elif k=='stone':E['ball']('rk',(x,y,H(x,y)+.9),1.0,1.7,10);E['ball']('ms0',(x,y,H(x,y)+2.3),.7,.4,8)
        elif k=='lily':[E['ball']('ms1',(x+r.uniform(-1,1),y+r.uniform(-1,1),jing.LVZ(E,x,y)+.05),r.uniform(.35,.6),.12,9) for i in range(4)]
    from shapely.geometry import Point
    from shapely.prepared import prep
    from shapely.ops import unary_union
    near=Point(E['cam'][0]+OX,E['cam'][1]+OY).buffer(80);NO=prep(unary_union([g.buffer(.5) for g,_ in E['R']['路面'] if g.intersects(near)]+[g.buffer(.2) for g,p in E['R']['地块'] if p['kind'] in('glowpool','water') and g.intersects(near) and g.area<20000]+[g.buffer(-1) for g,_ in E['R']['房子'] if g.intersects(near)]))
    P_=[]
    for i in range(5200 if V_[:2]!='远望' else 0):          # 林地：蕨、小草、蘑菇、苔石
        a=r.uniform(0,6.283);d=3+70*r.random()**1.25;x,y=E['cam'][0]+math.cos(a)*d,E['cam'][1]+math.sin(a)*d
        if NO.contains(Point(x+OX,y+OY)):continue
        z=H(x,y);k=r.random();gl=math.hypot(x+10,y+30)<98
        if k<(.06 if gl else .30):d>4.5 and jing.fern(E,x,y,z,r.uniform(.45,1.0),i,d<25)
        elif (.315 if gl else .30)<k<.325:jing.shroom(E,x,y,z,r.uniform(.25,.7),i,r.random()<.5)
        elif k<.35:s=r.uniform(.2,.6);E['ball']('ms%d'%(i%2),(x,y,z),s,.6,8)
        else:P_.append((x,y,z))
    if P_:
        for m,Q in(('lgf',P_[::2]),('lgg',P_[1::2])):
            Q=np.array([q for q in Q for _ in range(6)],float);R_=np.random.RandomState(4);Q[:,:2]+=R_.normal(0,.55,(len(Q),2));anime.blades(m,Q,.36,.035,.3,seed=3)
    if V_ in('苔径','树屋','古树','藤桥'):          # 从叶缝里斜斜照下来的光
        sx,sy=math.sin(math.radians(A['sun'][0])),-math.cos(math.radians(A['sun'][0]));cx,cy=V_=='苔径' and E['ctr'] or V[V_][1][:2] if not isinstance(V[V_][0],str) else E['ctr']
        for i in range(13 if V_!='古树' else 7):
            w=10 if V_!='古树' else 21;x,y=cx+r.uniform(-w,w)*1.5,cy+r.uniform(-w,w)*1.5;x+=(0 if w<20 else (-150,-120,-175,120,150,175,-95)[i]);z=H(x,y);h=60 if V_!='古树' else 190;anime.SHAFT.append(((x+sx*h*.55,y+sy*h*.55,z+h),(x,y,z),(.8 if w<20 else 7),(1.5 if w<20 else 12),r.uniform(.3,.55)*(1 if w<20 else .6),'#fff2b4' if V_!='听叶学堂夜' else '#ffd49a'))
    n=300 if DARK and V_[:2]!='远望' else 60
    for i in range(n):          # 萤火虫
        a=r.uniform(0,6.283);d=r.uniform(6,75);x,y=E['cam'][0]+math.cos(a)*d,E['cam'][1]+math.sin(a)*d;jing.glow(E,x,y,H(x,y)+r.uniform(.4,5),r.uniform(.12,.3),.95 if DARK else .4,r.choice(['#f0ffa0','#d0ff9a','#a8ffe0']))
    if DARK:
        for i in range(26):a=r.uniform(0,6.28);d=r.uniform(25,130);x,y=E['cam'][0]+math.cos(a)*d,E['cam'][1]+math.sin(a)*d;anime.puff(x,y,H(x,y)+1.2,9,.10,'#4fa8b0')
    per=lambda x,y,a,c,e=0,z=None:E['person'](x,y,H(x,y) if z is None else z,a,c,ear=e,skin='sk1')
    if V_=='听叶学堂夜':[per(a,b,t,k,1) for a,b,t,k in((-197,14,2.6,'paper'),(-195.6,13.4,3.4,'nor3'),(-189,10,.4,'th3'))];E['lamp']((-192,9,H(-192,9)+2.6),160,'#ffd98a',.6);jing.glow(E,-192,8,H(-192,8)+1.5,4,.3,'#ffd98a')
    if V_=='藤桥':a,b=(223,-83),(199,-132);[per(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,2.7 if t<.5 else -.4,k,1,H(*a)*(1-t)+H(*b)*t+8.8-4*54.6*.055*t*(1-t)) for t,k in((.42,'paper'),(.62,'th3'))]
    if V_=='古树':per(-44,205,2.9,'nor3',0);per(-41.5,204,3.2,'paper',0);per(-30,150,2.6,'th3',1)
    if V_=='苔径':E['folk']('苔径',[(13,-.6,'paper'),(24,.8,'th3')])
    if V_=='萤火小径夜':E['folk']('萤火小径',[(11,-.6,'paper'),(12.2,.5,'th3')])
DOTS=[]
CHG=[('古树','大小照地图：树干 108 米宽，树冠将近三公里，全村都在树下','p',(-10,-30)),('萤光池','树根横在水里，把水拦成高低不同的一层一层','p',(46,140)),('树屋','活树干当墙，每间高低和样子都不同','b',128),('听叶学堂','最粗的几棵树之一，外面挂着四间小课室','b',147),('叶书阁','跟学堂一样粗，书放在树心，最干','b',148),('补物屋','你同意过的样板，不动','b',150),('林子','古树下面长着平常的树，疏一点，抬头看得到大树冠','p',(-60,170)),('小路','踩出来的泥路，河石大小不一，不铺方砖','s',('苔径',.5))]
def draw2(d,l,px):          # 地图上本来就有的树根和树干，画出来看大小
    for g in jing.rootpolys():
        for q in getattr(g,'geoms',[g]):d.polygon(l(q.exterior.coords),fill='#9a7a54')
    for R_,k in((56,'#6d5138'),(46,'#83623f'),(34,'#a88459')):d.polygon(l([(jing.GX+math.cos(t/40*6.2832)*R_,jing.GY+math.sin(t/40*6.2832)*R_) for t in range(40)]),fill=k)
MD=open('/tmp/t/精灵森林_新设计.md').read() if os.path.exists('/tmp/t/精灵森林_新设计.md') else ''

draw0=draw2          # 现在的地图上也有这些树根

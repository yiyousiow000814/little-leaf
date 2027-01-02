# 两张图纸，数字全部从 chta.py 读，四面图直接从 17288.glb 画
import math,json
from PIL import Image,ImageDraw,ImageFont
import chta as c
K='#3d3a45';G='#8d8894';BG='#fbf7ee';RED='#c9452f'
FT=lambda s:ImageFont.truetype(c.FONT,s);COL=json.load(open('颜色.json'))
class S:
    def __init__(s,w,h,t,sub):s.i=Image.new('RGB',(w,h),BG);s.d=ImageDraw.Draw(s.i);s.t(80,50,t,64);s.t(82,136,sub,32,G)
    def t(s,x,y,a,z=30,c=K,an='la'):s.d.multiline_text((x,y),a,font=FT(z),fill=c,anchor=an if '\n' not in a else None,spacing=14) if '\n' in a else s.d.text((x,y),a,font=FT(z),fill=c,anchor=an)
    def l(s,*p,c=K,w=3):s.d.line(p,fill=c,width=w)
    def h(s,x0,x1,y,a,ext=0):
        s.l(x0,y,x1,y,c=G,w=2)
        for x in(x0,x1):s.l(x-8,y+8,x+8,y-8,w=3);ext and s.l(x,y,x,y+ext,c='#cfc8bd',w=2)
        s.t((x0+x1)/2,y-6,a,27,K,'ms')
    def v(s,y0,y1,x,a,ext=0):
        s.l(x,y0,x,y1,c=G,w=2)
        for y in(y0,y1):s.l(x-8,y+8,x+8,y-8,w=3);ext and s.l(x,y,x+ext,y,c='#cfc8bd',w=2)
        m=Image.new('RGBA',(400,44),(0,0,0,0));ImageDraw.Draw(m).text((200,22),a,font=FT(27),fill=K,anchor='mm');m=m.rotate(90,expand=True);s.i.paste(m,(int(x-40),int((y0+y1)/2-200)),m)
    def arrow(s,*p,c=RED,w=7):
        s.l(*p,c=c,w=w);x0,y0,x1,y1=p[-4:];a=math.atan2(y1-y0,x1-x0);s.d.polygon([(x1+14*math.cos(a),y1+14*math.sin(a))]+[(x1+24*math.cos(a+q),y1+24*math.sin(a+q)) for q in(2.5,-2.5)],fill=c)
    def n(s,x,y,a):s.d.ellipse((x-24,y-24,x+24,y+24),fill=RED);s.t(x,y,str(a),30,'#ffffff','mm')
f2=lambda v:('%.2f'%v).rstrip('0').rstrip('.')
# ---- 第一张：四面
P=72;s=S(3600,2560,'长桥镇停车塔 17288：外形和尺寸','单位是米。四面图直接从做好的模型画出来，不是另外画的')
gy=2230;xs={}
for nm,x,u0 in(('正面',300,-5.3),('右面',1290,-6.2),('后面',2560,-5.3)):
    im=Image.open(f'out/立面_{nm}.png');im=im.resize((round(im.size[0]*P/100),round(im.size[1]*P/100)),Image.LANCZOS);Y=gy-round(25.1*P)
    from PIL import ImageChops
    s.i.paste(im,(x,Y),ImageChops.invert(im.convert('L')).point(lambda v:255 if v>1 else 0));xs[nm]=x-u0*P;s.l(x-40,gy+2,x+im.size[0]+40,gy+2,w=5);s.t(x+im.size[0]/2,gy+150,nm,44,K,'mm')
X=xs['正面'];z=lambda v:gy-v*P
s.h(X-4*P,X+4*P,gy+70,'门面宽 8');s.v(z(24.8),gy,X-5.75*P,'总高 24.8',60);s.v(z(22.25),z(0),X+5.3*P,'屋檐下横梁 22.25');s.t(X,z(1.5),'大门',27,'#ffffff','mm');s.t(X,z(1.05),'2.9 宽 2.6 高',25,'#ffffff','mm')
# 转盘和右面
X=xs['右面'];s.h(X,X+8.4*P,gy+70,'深 8.4')
s.h(X-5.45*P,X-.45*P,gy+70,'圆盘直径 5');s.v(z(3.9),z(0),X+9.3*P,'一楼 3.9');s.v(z(7.64),z(3.9),X+9.3*P,'每段 3.74')
for i,(x,y,t) in enumerate((( -2.0,23.35,'红滑轮，车动它就转'),)):pass
notes=[('正面',-3.3,21.0,1),('正面',1.35,5.9,2),('正面',-4.9,7.6,3),('正面',-1.38,6.5,4),('右面',.9,13.3,5),('右面',6.45,16.8,6),('右面',3.5,2.4,7)]
for n_,u,zz,k in notes:s.n(xs[n_]+u*P,z(zz),k)
T=['1 通风百叶：里面停车，要风不要景，所以用绿铁百叶，不开大窗','2 红色配重：车升上去它就降下来。最低离地 4.75，不会碰到人','3 信号臂：平的是等一等，斜下来是可以开进来','4 翻牌：还有几个空位，跟车站的翻牌一样做法','5 人字铁架：用旧海桥拆下来的铁，接头有铁板和铆钉','6 楼梯间的小窗：只有这里开玻璃窗，给修机器的人照路','7 一楼用旧枕木板，下面一米是石头，耐碰']
for i,t in enumerate(T):s.t(3400-0 if 0 else 82+1180*(i//3) ,2440-0 if 0 else 2425+40*(i%3) ,t,27)
# 颜色
for i,(k,n) in enumerate((('wa0','墙'),('gr','铁架'),('grl','百叶、铆钉'),('rf0','屋顶、雨棚'),('arm','配重、信号臂'),('slp','旧枕木'),('sto','石头'),('dr0','大门'),('dr2','人走的门'),('dr1','修理门'))):
    x=1560+200*i;s.d.rounded_rectangle((x,60,x+176,124),10,fill=COL[k],outline=K,width=2);s.t(x+88,148,n,25,K,'mm');s.t(x+88,180,COL[k],23,G,'mm')
s.i.save('图纸1.png')
# ---- 第二张：剖面、平面、走法
s=S(3600,2520,'长桥镇停车塔 17288：车怎么进、怎么升','单位是米。车照长桥镇自己的车画：长 5.21，宽 2.14，高 2.03')
P=46;X=560;gy=1420;z=lambda v:gy-v*P;u=lambda a:X+a*P
s.t(X,230,'剖面（从街上往里看）',40,K,'mm')
def R_(x0,y0,x1,y1,f=None,o=K,w=3):s.d.rectangle((min(x0,x1),min(y0,y1),max(x0,x1),max(y0,y1)),fill=f,outline=o,width=w)
s.d.rectangle((u(-9.5),gy,u(9.5),z(-20)),fill='#e4d9c3');R_(u(-4.25),z(.0),u(4.25),z(c.PIT-.3),'#cfc8c2');R_(u(-3.75),z(.0),u(3.75),z(c.PIT),'#f4efe6')
R_(u(-4),z(22.5),u(4),gy,COL['wa0']);R_(u(-3.75),z(22.3),u(3.75),gy,'#f4efe6');s.d.polygon([(u(-4.4),z(22.38)),(u(0),z(24.8)),(u(4.4),z(22.38))],fill=COL['rf0'],outline=K)
def car(x,zz,hh,cl):
    k=P;s.d.rounded_rectangle((u(x)-1.07*k,z(zz+.12+hh*.62),u(x)+1.07*k,z(zz+.3)),8,fill=cl,outline=K,width=2);s.d.rounded_rectangle((u(x)-.82*k,z(zz+.12+hh),u(x)+.82*k,z(zz+.12+hh*.58)),9,fill='#cfdbe2',outline=K,width=2)
    for e in(-1,1):s.d.rectangle((u(x+e*.9)-6,z(zz+.5),u(x+e*.9)+6,z(zz+.12)),fill='#3a3a46')
cl=['#7f909c','#c8a26a','#8fae94','#b9736a','#6f8bab'];n=0
for L in(c.UP,c.DN):
    for zz,h in L:
        for e in(-1,1):
            x=e*c.CX;s.d.rectangle((u(x)-1.18*P,z(zz+.12),u(x)+1.18*P,z(zz)),fill='#4c4658');n+=1
            if n not in(2,5,8,11,13,18,20,23,26,29,31,36):car(x,zz,2.03 if h==c.TALL else 1.6,cl[n*7%5])
for e in(-1,1):s.l(u(e*1.3),z(22.3),u(e*1.3),z(c.PIT),c=COL['gr'],w=6)
s.l(u(-4.0),gy,u(-1.3),gy,w=7);s.l(u(1.3),gy,u(4),gy,w=7);s.l(u(-9.5),gy,u(-4),gy,w=5);s.l(u(4),gy,u(9.5),gy,w=5)
for a in(u(-.5),u(.5)):s.l(a,z(23.3),a,z(11),w=3)
zz=8.6;s.d.rectangle((u(-1.18),z(zz+.12),u(1.18),z(zz)),fill='#4c4658');car(0,zz,2.03,COL['gls0']);s.l(u(-.5),z(11),u(-1.18),z(zz+.05));s.l(u(.5),z(11),u(1.18),z(zz+.05))
s.d.ellipse((u(-.62),z(23.97),u(.62),z(22.73)),fill=COL['arm'],outline=K,width=3);s.arrow(u(0),z(13.4),u(0),z(15.4));s.arrow(u(1.35),z(9.9),u(2.1),z(9.9))
s.v(z(c.TOP),z(3.0),u(-5.3),'地上 9 层，18 格');s.v(gy,z(c.DN[-1][0]),u(-5.3),'地下 9 层，18 格')
s.v(z(c.UP[0][0]+c.TALL),z(3),u(5.5),'高格 2.3');s.v(z(c.UP[-1][0]+c.LOW),z(c.UP[-1][0]),u(5.5),'矮格 1.9');s.v(z(3),gy,u(5.5),'一楼 3')
s.t(u(4.6),z(c.PIT)-8,'坑底 '+f2(c.PIT),27,K,'ls');s.t(u(2.9),z(24.3),'机器间',27)
s.t(u(-8.3),z(c.PIT)+60,'高格 14 个给高的车，矮格 22 个给 1.75 以下的车。\n坑壁是混凝土，坑底有抽水泵。',28)
# 平面
P=92;cx0,cy0=1800,1010
def plan(cx,cy,ground):
    U=lambda a:cx+a*P;V=lambda b:cy+b*P;r=lambda a,b,a1,b1,f=None,o=K,w=3:R_(U(a),V(b),U(a1),V(b1),f,o,w)
    r(-4,-4.2,4,4.2,COL['gr'] if 0 else '#6c6674');r(-3.75,-3.95,3.75,3.95,'#f4efe6');r(-3.74,c.SPLIT-.1,3.74,c.SPLIT,'#6c6674')
    for k in(0,1):
        v1=c.SPLIT-.13-(k*.91);x0=2.3-17*.27
        for i in range(18):s.l(U(x0+i*.27),V(v1),U(x0+i*.27),V(v1-.85),c=G,w=2)
        s.d.rectangle((U(x0),V(v1-.85),U(2.3),V(v1)),outline=K,width=2)
    for e in(-1,1):
        for b in(-1.98,3.78):r(e*1.37-.06,b-.06,e*1.37+.06,b+.06,COL['gr'])
    return U,V,r
def topcar(x,y,a,cl='#7f909c',ppm=None):
    k=P;m=Image.new('RGBA',(int(6*k),int(6*k)),(0,0,0,0));d=ImageDraw.Draw(m);q=3*k
    d.rounded_rectangle((q-1.07*k,q-2.6*k,q+1.07*k,q+2.6*k),34,fill=cl,outline=K,width=3);d.rounded_rectangle((q-.85*k,q-1.15*k,q+.85*k,q-.5*k),12,fill='#cfdbe2',outline=K,width=2);d.rounded_rectangle((q-.85*k,q+1.35*k,q+.85*k,q+1.8*k),12,fill='#cfdbe2',outline=K,width=2);d.rounded_rectangle((q-.85*k,q-.42*k,q+.85*k,q+1.28*k),14,outline=K,width=2)
    m=m.rotate(a,resample=Image.BICUBIC);s.i.paste(m,(int(x-q),int(y-q)),m)
cx1=1900;s.t(cx1,370,'停车的一层',40,K,'mm');U,V,r=plan(cx1,cy0-170,False)
for e in(-1,1):s.d.rectangle((U(e*2.5-1.18),V(c.CV-2.8),U(e*2.5+1.18),V(c.CV+2.8)),fill='#b9b3bd',outline=K,width=3);topcar(U(e*2.5),V(c.CV),0,cl[1 if e>0 else 2])
s.d.rectangle((U(-1.18),V(c.CV-2.8),U(1.18),V(c.CV+2.8)),fill='#f4efe6',outline=G,width=3);s.t(U(0),V(c.CV)-60,'车升上来\n往左或往右推',26) if 0 else None
s.t(U(0),V(.0),'车升到这里',26,K,'mm');s.arrow(U(-.3),V(.9),U(-1.0),V(.9));s.arrow(U(.3),V(.9),U(1.0),V(.9));s.t(U(0),V(1.7),'往左或往右推',26,K,'mm');s.h(U(-4),U(4),V(-4.2)-26,'8');s.v(V(-4.2),V(4.2),U(-4)-30,'8.4');s.t(U(-3.6),V(4.35),'每层左右各停一辆。后面是修理楼梯，\n5 跑，每跑 18 级，每级高 0.208、深 0.27。\n车板 2.36 宽，5.6 长。',28)
# 楼梯上面
s.t(2980,370,'楼梯最上面的平台（高 18.75）',40,K,'mm');U,V,r=plan(2980,cy0-170,False);r(-3.74,-3.94,.55,-3.05,'#ddd3c4');r(-3.74,-3.94,-2.29,-2.16,'#ddd3c4');s.l(U(-2.29),V(-3.05),U(.55),V(-3.05),U(.55),V(-3.94),c=RED,w=7);r(-.2,-3.85,.2,-3.75,K)
s.t(U(0),V(1),'这边是停车的格子，\n隔着墙，走不过去',28);s.t(U(-3.6),V(4.35),'红线是栏杆，高 1.05。正中有直梯，上到机器间。\n机器间地板上的两个口，四周也有栏杆。\n修理门平时锁着，里面一推就开，客人不走这里。',28)
A=['信号臂斜下来，大门开着，车直直开上圆盘，再开到车板上停稳','铁栅门收起来，人从自己那边的小门走出来','人在门外按绿钮。里面还有人，机器就不会动','大门和铁栅门关好，信号臂抬平，车板才走，红色配重往反方向走','到了空的一层，车板连车往左或往右推进格里']
Bb=['在门外按绿钮，坐在雨棚下的长凳等','车板连车停稳以后，铁栅门收起来，小门和大门才打开','从小门进去上车，倒车退到圆盘上','圆盘转半圈，车头朝街，直直开走，不用倒车上街']
def wrap(t,n=30):return [t[i:i+n] for i in range(0,len(t),n)]
def steps(L,x,y):
    for i,t in enumerate(L):
        s.n(x+24,y+22,i+1)
        for q in wrap(t):s.t(x+66,y+4,q,30);y+=42
        y+=34
s.t(1380,1790,'停车',38);s.t(2500,1790,'取车',38);steps(A,1380,1870);steps(Bb,2500,1870)
s.i.save('图纸2.png')
# ---- 第三张：人怎么走
s=S(3600,1800,'长桥镇停车塔 17288：人怎么走','单位是米。红线是关着的门和栏杆，蓝线是人走的路')
BL='#2f6fb5'
def ground(cx,here):
    s.t(cx,300,'车板在，车刚停好' if here else '车板走了',46,K,'mm');U,V,r=plan(cx,820,True);T0=V(c.TAB[1]);R0=c.TAB[2]*P
    s.d.rectangle((U(-4.1),V(4.2),U(4.1),V(10.2)),fill='#e6ddcf');s.d.rectangle((U(-3.1),V(4.22),U(3.1),V(10.2)),fill='#ddd3c4');s.d.ellipse((U(0)-R0,T0-R0,U(0)+R0,T0+R0),fill='#c9c6cc',outline=COL['dr2'],width=8);s.t(U(0),T0,'圆盘',30,K,'mm')
    r(-1.45,3.9,1.45,4.25,'#f4efe6','#f4efe6')
    for u in(c.DL,c.DR):r(u-.46,3.9,u+.46,4.25,'#f4efe6','#f4efe6')
    if here:r(-1.18,c.CV-2.8,1.18,c.CV+2.8,'#b9b3bd');topcar(U(0),V(c.CV),0)
    else:r(-1.3,c.SPLIT,1.3,3.72,'#4c4658');s.t(U(0),V(.9),'坑，很深',34,'#ffffff','mm')
    s.d.rectangle((U(-3.85),V(4.34),U(-2.87),V(4.76)),fill=COL['slp'],outline=K,width=2);s.d.rectangle((U(1.74),V(4.26),U(2.22),V(4.4)),fill=COL['sgG'],outline=K,width=2)
    def door(u,h,op,col):                     # h 铰链在哪边
        a=u+h*.46
        if op:s.l(U(a),V(4.25),U(a-h*.18),V(5.13),c=col,w=12)
        else:s.l(U(u-.46),V(4.2),U(u+.46),V(4.2),c=RED,w=14)
    door(c.DL,-1,here,COL['dr2']);door(c.DR,1,here,COL['dr2']);s.l(U(4.05),V(-3.61),U(4.05),V(-2.69),c=RED,w=14)
    for e in(-1,1):
        if here:r(e*1.33-.05,3.0,e*1.33+.05,3.7,COL['grl'])
        else:s.l(U(e*1.33),V(-1.95),U(e*1.33),V(3.75),c=RED,w=10)
    if not here:s.l(U(-1.45),V(4.1),U(1.45),V(4.1),c=RED,w=14)
    def path(*p):
        for a,b in zip(p[:-2],p[1:-1]):s.l(U(a[0]),V(a[1]),U(b[0]),V(b[1]),c=BL,w=8)
        s.arrow(U(p[-2][0]),V(p[-2][1]),U(p[-1][0]),V(p[-1][1]),c=BL,w=8)
    if here:
        path((-1.35,.6),(-2.0,.6),(-2.0,5.6),(-2.95,5.6));path((1.35,.6),(2.75,.6),(2.75,5.6),(2.2,5.3))
        s.t(U(-3.65),V(-1.2),'左边下车的人\n走左边小门',28);s.t(U(1.5),V(-1.2),'右边下车的人\n走右边小门',28)
    else:
        path((-3.3,5.9),(-3.3,5.0));s.t(U(-3.65),V(-1.2),'里面没有人',28);s.t(U(1.9),V(-1.2),'里面没有人',28);s.t(U(-3.65),V(.1),'万一有人\n没出来，\n一推小门\n就出去',28);path((-1.95,2.2),(-2.1,3.8));path((2.4,2.2),(2.8,3.8))
    s.t(U(-3.95),V(5.9 if not here else 5.9),'长凳',28);s.t(U(2.0),V(5.9),'按钮',28);s.l(U(1.98),V(4.5),U(2.3),V(5.8),c=G,w=2);s.l(U(-3.5),V(4.85),U(-3.6),V(5.85),c=G,w=2) if here else None
    s.t(U(4.25),V(-3.35),'修理门，\n平时锁着',28);s.t(U(0),V(4.65),'大门开着' if here else '大门关着',28,K,'mm');s.h(U(1.18 if here else 1.35),U(3.74),V(1.5),'2.4' if not here else '2.5')
ground(820,True);ground(2120,False)
X=2860;s.t(X,420,'规矩',40)
y=510
for i,t in enumerate(['车板不停在一楼，大门、小门、铁栅门从外面都打不开。','小门和修理门从里面永远推得开。推开了，车板马上停。','里面还有人，按了绿钮也不会动。按钮旁边有窗，看得见里面。','里面左右各有一个红钮，一按就停。','大门是给车走的，车停好以后后面太窄，人走小门。','铁栅门高 1.9。一楼的坑只有这两边和大门口，后面是墙。']):
    s.n(X+24,y+22,i+1)
    for q in wrap(t,19):s.t(X+66,y+4,q,30);y+=44
    y+=30
s.i.save('图纸3.png')
# ---- 第四张：门、窗、按钮、雨棚铁架近看
import numpy as np,看模型 as km
T=km.load('out/17288.glb')
def crop(box,ppm,ax=0,sx=1,az=2,sz=1,keep=None):
    I,Z=km.view([(v,cc) for v,cc,_ in T if keep is None or keep(v)],ax,sx,1,az,sz,ppm,box);e=np.zeros(Z.shape)
    for a in(0,1):e=np.maximum(e,np.abs(np.roll(Z,1,a)+np.roll(Z,-1,a)-2*Z)>.004)
    e[:2]=e[-2:]=0;e[:,:2]=e[:,-2:]=0;I=I*(1-.45*e[...,None]);return Image.fromarray((I*255).astype('uint8'))
s=S(3600,2300,'长桥镇停车塔 17288：门、窗、按钮、雨棚铁架','单位是厘米。图直接从 17288.glb 画出来。只有近看的模型做到这么细，远看的模型没有')
def put(x,y,box,ppm,t,**k):
    im=crop(box,ppm,**k);s.i.paste(im,(x,y));s.d.rectangle((x,y,x+im.size[0],y+im.size[1]),outline=K,width=3);s.t(x+im.size[0]/2,y-44,t,38,K,'mm')
    return (lambda u:x+(u-box[0])*ppm),(lambda z:y+(box[3]-z)*ppm)
F=lambda v:(v[:,2]>-.6).all() and (v[:,2]<.5).all()
U,V=put(190,330,(-2.9,-1.5,-.02,2.45),640,'人走的门（左边，右边是镜像）',keep=F)
s.h(U(-2.66),U(-1.74),V(-.02)+70,'门洞 92');s.v(V(2.2),V(0),110,'门框里高 220');s.v(V(1.08),V(0),U(-1.5)+80,'把手高 108')
U,V=put(1330,330,(-3.62,-2.84,1.28,2.45),760,'窗（左）',keep=F)
s.h(U(-3.44),U(-3.02),V(1.28)+70,'窗洞 42');s.v(V(2.3),V(1.4),U(-2.84)+80,'90')
U,V=put(2240,330,(1.72,2.24,.88,1.47),1500,'按钮箱',keep=F)
s.h(U(1.815),U(2.145),V(.88)+70,'箱宽 33');s.v(V(1.37),V(.95),U(2.24)+80,'42');s.t(U(1.98),V(.88)+130,"钮心离地 112",28,K,"mm")
U,V=put(1330,1440,(-2.1,.15,2.35,3.95),350,'雨棚铁架（从右边看）',ax=2,sx=-1,az=0,sz=1,keep=lambda v:abs(v[:,0].mean()-1.72)<.09 and (v[:,2]>-.02).all())
s.t(1330,2030,'下头钉在贴墙的铁条，上头钉在斜梁，离地最低 245',28)
N=['门：上半玻璃分四格，下半五条木板。三个合页、把手、钥匙孔、踢脚板。里面有一条横的推杆。','窗：两扇往里退 5，石窗台往外 13，下面有滴水线。左边里面有半截窗帘。','按钮：左边绿钮「开始」，右边红钮「停」加黄底。上面左灯绿是可以开，右灯橙是车在动。钮凸出来 2，看得出可以按。','雨棚：四支铁架，屋面从墙边开始，没有缝。','石板：一块一块，缝 2，高出地面 4.5，车进来的那边是斜面，地低一点也接得上。']
for i,t in enumerate(N):
    y=1480+sum(44*len(wrap(q,24))+26 for q in N[:i]);s.n(2290,y+20,i+1)
    for j,q in enumerate(wrap(t,24)):s.t(2335,y+2+44*j,q,29)
s.i.save('图纸4.png')

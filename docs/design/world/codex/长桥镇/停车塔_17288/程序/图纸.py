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
s.t(cx0,370+0*0,'一楼和门前',40,K,'mm');U,V,r=plan(cx0,cy0-170,True)
T0=V(c.TAB[1]);R0=c.TAB[2]*P;s.d.rectangle((U(-3.1),V(4.2),U(3.1),V(10.2)),fill='#ddd3c4',outline=K,width=2)
r(-1.45,3.9,1.45,4.25,'#f4efe6','#f4efe6');s.d.rectangle((U(-1.18),V(c.CV-2.8),U(1.18),V(c.CV+2.8)),fill='#b9b3bd',outline=K,width=3);s.t(U(0),V(c.CV),'车板\n2.36 宽\n5.6 长',28) if 0 else s.t(U(0),V(c.CV),'车板 2.36 × 5.6',26,K,'mm')
s.d.ellipse((U(0)-R0,T0-R0,U(0)+R0,T0+R0),fill='#c9c6cc',outline=COL['dr2'],width=8);RR=math.hypot(5.21/2,1.07)*P
for a in range(0,360,8):s.d.arc((U(0)-RR,T0-RR,U(0)+RR,T0+RR),a,a+4,fill=RED,width=4)
topcar(U(0),T0,0);r(2.39,3.95,3.51,4.2,COL['dr2']);r(3.75,-2.69,4.0,-3.61,COL['dr1']);r(-3.5,3.95,-2.0,4.2,'#cfdbe2');r(-3.6,.2,-3.15,2.2,COL['slp']);r(3.54,2.9,3.74,3.5,COL['sgG'])
s.t(U(-2.55),V(-.9),'给人走\n2.4 宽',28);s.t(U(1.62),V(-.9),'给人走\n2.4 宽',28);s.t(U(-3.05),V(1.0),'长凳',26);s.t(U(2.5),V(3.0),'按钮',26)
s.h(U(-4),U(4),V(-4.2)-26,'8');s.v(V(-4.2),V(4.2),U(-4)-30,'8.4');s.t(U(3.25),T0+150,'红虚线：车在圆盘上\n转一圈扫到的地方，\n离墙 13 厘米',28);s.t(U(4.1),V(-3.3),'修理门',26);s.t(U(3.25),V(4.35),'人走的门',26)
s.arrow(U(0),V(11.5),U(0),V(10.5))
cx1=3000;s.t(cx1,370,'停车的一层',40,K,'mm');U,V,r=plan(cx1,cy0-170,False)
for e in(-1,1):s.d.rectangle((U(e*2.5-1.18),V(c.CV-2.8),U(e*2.5+1.18),V(c.CV+2.8)),fill='#b9b3bd',outline=K,width=3);topcar(U(e*2.5),V(c.CV),0,cl[1 if e>0 else 2])
s.d.rectangle((U(-1.18),V(c.CV-2.8),U(1.18),V(c.CV+2.8)),fill='#f4efe6',outline=G,width=3);s.t(U(0),V(c.CV)-60,'车升上来\n往左或往右推',26) if 0 else None
s.t(U(0),V(.0),'车升到这里',26,K,'mm');s.arrow(U(-.3),V(.9),U(-1.0),V(.9));s.arrow(U(.3),V(.9),U(1.0),V(.9));s.t(U(0),V(1.7),'往左或往右推',26,K,'mm');s.h(U(-4),U(4),V(-4.2)-26,'8');s.t(U(-3.6),V(4.35),'每层左右各停一辆。后面是修理楼梯，\n5 跑，每跑 18 级，每级高 0.208、深 0.27，\n客人不走这里。',28)
# 走法
s.t(1280,2010,'停车',38);s.t(2460,2010,'取车',38)
A=['信号臂斜下来，车直直开上圆盘，再开进大门停在车板上','人下车，左右都有 2.4 米宽，从大门或黄色小门走出来','人按一下按钮，铁栅门和大门关好，信号臂抬平','车板升上去或降下去，红色配重往反方向走','到了空的一层，车板连车往左或往右推进格里']
Bb=['人在长凳坐着等，车板连车送回一楼','铁栅门打开，人上车，倒车退到圆盘上','圆盘转半圈，车头朝街','信号臂斜下来，直直开走，不用倒车上街']
def wrap(t,n=32):return [t[i:i+n] for i in range(0,len(t),n)]
for L,x in((A,1280),(Bb,2460)):
    y=2090
    for i,t in enumerate(L):
        s.n(x+24,y+22,i+1)
        for q in wrap(t):s.t(x+66,y+4,q,30);y+=42
        y+=34
s.i.save('图纸2.png')

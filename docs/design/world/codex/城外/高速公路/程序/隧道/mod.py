"""高速隧道：两个洞的里面、洞口、挖坡、洞口外面 34 米的护栏。TUN=名字 python3 mod.py"""
from base import *
from PIL import Image,ImageDraw,ImageFont
import time;T0=time.time()
LAMPS=[];NICHE=[];GLOW=[];GEAR=dict(名字=cfg.Q['名'],原点=[OX,OZ],风机=[],名牌=[],逃生门=[],凹洞=[],牌=[],车道灯=[]);ORG={}
G=.004
# ---- 沿线放什么（两个洞错开一点也行，这里一样，逃生门才会对上）
XS=[LEN*(i+1)/(int(LEN//400)+2) for i in range(int(LEN//400)+1)] if LEN>=300 else []          # 逃生门：隔不超过 200 米，到洞口也不超过 200
XS=[round(x/4)*4+2. for x in XS]
NS=[float(x) for x in np.linspace(45,LEN-45,max(1,int(round((LEN-90)/50))+1))];NS=[round(x/4)*4+2. for x in NS]          # 凹洞在两盏灯中间
NS=[x+(8 if any(abs(x-c)<6 for c in XS) else 0) for x in NS]
ES=[x+(25 if i+1<len(NS) else 0) for i,x in enumerate(NS[:-1])]+[18.,LEN-18.];ES=sorted(round(x/4)*4+2. for x in ES)          # 逃生方向牌
FS=[round(LEN*(i+.5)/max(2,int(round(LEN/150)))/4)*4. for i in range(max(2,int(round(LEN/150))))] if LONG>1 else []          # 风机
NW,NH,ND=2.0,2.30,.80;XW,XH=1.7,2.25;LDH=1.25
# ---- 牌子的贴图
K=256;NR=4+2*len(ES)+2;im=Image.new('RGB',(8*K,NR*K),C['逃生']);dr=ImageDraw.Draw(im);FT=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s);wh='#f4f1e6';gr=C['逃生']
def man(cx,cy,k,c,f=1):
    L=lambda p,wd:(dr.line([(cx+f*x*k,cy+y*k) for x,y in p],fill=c,width=int(wd*k),joint='curve'),[dr.ellipse((cx+f*x*k-wd*k/2,cy+y*k-wd*k/2,cx+f*x*k+wd*k/2,cy+y*k+wd*k/2),fill=c) for x,y in p])
    dr.ellipse((cx+f*10*k-13*k,cy-62*k,cx+f*10*k+13*k,cy-36*k),fill=c);L([(2,-24),(-8,14)],24);L([(4,-26),(28,-10),(44,-20)],10);L([(-2,-24),(-28,-16),(-34,6)],10);L([(-6,14),(20,26),(14,58)],13);L([(-8,14),(-20,40),(-48,44)],13)
def arr(x0,x1,y,c,t=16):dr.line((x0,y,x1,y),fill=c,width=t);s=1 if x1>x0 else -1;dr.polygon([(x1+s*26,y),(x1-s*16,y-34),(x1-s*16,y+34)],fill=c)
def sgn(ob,c,u,v,w,h,cell):
    n=np.cross(u,v);V=[c-u*w/2-v*h/2,c+u*w/2-v*h/2,c+u*w/2+v*h/2,c-u*w/2+v*h/2];x,y,a,b=cell;U=np.array([(x,y+b),(x+a,y+b),(x+a,y),(x,y)])/[8.,NR];put(ob,'牌',V,[(0,1,2),(0,2,3)],U,(1,1,1),n)
# 固定的几格：(0,0) 电话+灭火器 2×1.1；(2,0) 隧道三角 2×2；(4,0) 逃生门大牌 2×2；(6,0) 分流牌 1×3；(7,0) 黄黑斜条 1×3；(0,2) 长度 2×1
dr.rectangle((0,0,2*K-1,int(1.1*K)),fill=wh);dr.rectangle((10,10,K-4,int(1.1*K)-10),fill=C['电话']);dr.rectangle((K+4,10,2*K-11,int(1.1*K)-10),fill=C['消防'])
cx,cy=K//2+2,int(.55*K);dr.arc((cx-72,cy-66,cx+72,cy+50),200,340,fill=wh,width=30)
for q in(-1,1):dr.rounded_rectangle((cx+q*58-24,cy-40,cx+q*58+24,cy+2),8,fill=wh)
dr.rounded_rectangle((cx-52,cy+2,cx+52,cy+72),14,fill=wh);dr.ellipse((cx-22,cy+16,cx+22,cy+60),fill=C['电话'])
cx=K+K//2;dr.rounded_rectangle((cx-34,cy-34,cx+34,cy+84),14,fill=wh);dr.rectangle((cx-12,cy-62,cx+12,cy-30),fill=wh);dr.line((cx-46,cy-66,cx+30,cy-66),fill=wh,width=14);dr.line((cx+20,cy-56,cx+62,cy-30,cx+62,cy+30),fill=wh,width=12,joint='curve')
x0=2*K;dr.rectangle((x0,0,x0+2*K-1,2*K-1),fill='#c23b32')          # 前面有隧道：红边白底三角
dr.polygon([(x0+K,86),(x0+2*K-76,2*K-58),(x0+76,2*K-58)],fill=wh);q=(x0+K,370);dr.pieslice((q[0]-92,q[1]-104,q[0]+92,q[1]+80),180,360,fill='#23282a');dr.rectangle((q[0]-92,q[1]-14,q[0]+92,q[1]+62),fill='#23282a');dr.pieslice((q[0]-60,q[1]-70,q[0]+60,q[1]+50),180,360,fill=wh);dr.rectangle((q[0]-60,q[1]-12,q[0]+60,q[1]+62),fill=wh);dr.polygon([(q[0]-44,q[1]+62),(q[0]-12,q[1]-40),(q[0]+12,q[1]-40),(q[0]+44,q[1]+62)],fill='#23282a');dr.line((q[0],q[1]+56,q[0],q[1]-30),fill=wh,width=7)
x0=4*K;dr.rectangle((x0,0,x0+2*K-1,2*K-1),fill=wh);dr.rectangle((x0+16,16,x0+2*K-17,2*K-17),fill=gr);dr.rectangle((x0+300,96,x0+2*K-58,2*K-90),fill=wh);man(x0+236,2*K//2+10,2.5,wh,1)
x0=6*K;dr.rectangle((x0,0,x0+K-1,3*K-1),fill=wh);dr.rectangle((x0+10,10,x0+K-11,3*K-11),fill='#4f8a68')
for y in(150,384,618):dr.polygon([(x0+44,y-20),(x0+K/2,y+74),(x0+K-44,y-20),(x0+K-44,y-84),(x0+K/2,y+10),(x0+44,y-84)],fill=wh)
x0=7*K;dr.rectangle((x0,0,x0+K-1,3*K-1),fill='#e9b93a')
for y in range(-300,3*K+300,150):dr.polygon([(x0,y),(x0+K/2,y+128),(x0+K-1,y),(x0+K-1,y+75),(x0+K/2,y+203),(x0,y+75)],fill='#33322f')
dr.rectangle((x0+K,0,x0+2*K,3*K),fill=gr)
dr.rectangle((0,2*K,2*K-1,3*K-1),fill='#c23b32');dr.rectangle((12,2*K+12,2*K-13,3*K-13),fill=wh);dr.text((K,2.5*K),f'{int(LEN)} m',font=FT(150 if LEN<1000 else 122),fill='#23282a',anchor='mm')
# 逃生门上的牌、推拉、灭火器、卷盘、SOS
CN=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',s)
for x0,f in((0,1),(2*K,-1)):y0=3*K;dr.rectangle((x0,y0,x0+2*K-1,y0+K-1),fill=gr);man(x0+K-f*112,y0+K//2+4,1.72,wh,f);arr(x0+K+f*22,x0+K+f*186,y0+K//2,wh,30)
for x0,a_,b_ in((4*K,'推','PUSH'),(6*K,'拉','PULL')):dr.rectangle((x0,3*K,x0+2*K-1,4*K-1),fill=wh);dr.text((x0+108,3.5*K),a_,font=CN(168),fill=gr,anchor='mm');dr.text((x0+352,3.5*K),b_,font=FT(84),fill=gr,anchor='mm')
def ext(cx,cy,k,c):dr.rounded_rectangle((cx-34*k,cy-34*k,cx+34*k,cy+84*k),14*k,fill=c);dr.rectangle((cx-12*k,cy-62*k,cx+12*k,cy-30*k),fill=c);dr.line((cx-46*k,cy-66*k,cx+30*k,cy-66*k),fill=c,width=int(14*k));dr.line((cx+20*k,cy-56*k,cx+62*k,cy-30*k,cx+62*k,cy+30*k),fill=c,width=int(12*k),joint='curve')
rd=C['消防'];dr.rectangle((2*K,2*K,4*K-1,3*K-1),fill=rd);ext(2*K+K//2-6,2*K+K//2-10,1.12,wh);cx,cy=3*K+K//2-14,2*K+K//2-10
for r in(84,60,36):dr.ellipse((cx-r,cy-r,cx+r,cy+r),outline=wh,width=13)
dr.ellipse((cx-13,cy-13,cx+13,cy+13),fill=wh);dr.line((cx+78,cy,cx+96,cy+40,cx+96,cy+96),fill=wh,width=13,joint='curve');dr.line((cx+96,cy+90,cx+96,cy+112),fill=wh,width=24)
x0=4*K;dr.rectangle((x0,2*K,x0+2*K-1,3*K-1),fill=C['电话']);dr.text((x0+176,2.49*K),'SOS',font=FT(128),fill=wh,anchor='mm');cx,cy=x0+2*K-104,int(2.5*K)-4
dr.arc((cx-62,cy-58,cx+62,cy+46),200,340,fill=wh,width=26);[dr.rounded_rectangle((cx+q*50-21,cy-34,cx+q*50+21,cy+2),7,fill=wh) for q in(-1,1)];dr.rounded_rectangle((cx-44,cy+2,cx+44,cy+62),12,fill=wh);dr.ellipse((cx-19,cy+13,cx+19,cy+51),fill=C['电话'])
y0=(NR-2)*K;y1=(NR-1)*K;dr.rectangle((0,y1,K-1,y1+K-1),fill=wh);dr.rectangle((0,y1,K-1,y1+66),fill='#2f6fa8');dr.text((K//2,y1+33),'ABC',font=FT(50),fill=wh,anchor='mm');[dr.text((34,y1+92+i*56),str(i+1),font=FT(44),fill='#23282a',anchor='mm') for i in range(3)];[dr.rounded_rectangle((68,y1+76+i*56,K-22,y1+110+i*56),6,fill='#8a938c') for i in range(3)]
dr.rectangle((K,y1,3*K-1,y1+K-1),fill=wh);dr.text((2*K,y1+.25*K),'按下通话',font=CN(104),fill='#c23b32',anchor='mm')
row=0
exec(open('tube.py').read())
for T.k,T.n in((-1,'左'),(1,'右')):mk.WHO[0]=T.n;bore()
mk.WHO[0]='外';mk.TAG[0]=''
import pickle;pickle.dump(mk.PARTS,open(OUT+'零件.pkl','wb'))
exec(open('street.py').read());exec(open('mouth.py').read());exec(open('vent.py').read());exec(open('plants.py').read())
im.save(OUT+'牌子.png')
exec(open('bake.py').read())

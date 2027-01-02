"""高速的牌子：整条用一张图（共用/路牌.png）。python3 signs.py 出图。格子：名字 → (x,y,宽,高) 像素；实物多大在 SZ（米）"""
from PIL import Image,ImageDraw,ImageFont
import math,json,sys
W,H=2048,2048;im=Image.new('RGB',(W,H),'#1f7552');d=ImageDraw.Draw(im);GR='#1f7552';WH='#f6f4ea';BK='#23282a';RD='#c23b32';BL='#2467a8';YL='#f0b52e'
CN=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',s);EN=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
CELL={};SZ={}
def cell(n,x,y,w,h,sz,bg):CELL[n]=(x,y,w,h);SZ[n]=sz;d.rectangle((x,y,x+w-1,y+h-1),fill=bg)
def bold(xy,s,f,c,a='mm',k=2):d.text(xy,s,font=f,fill=c,anchor=a,stroke_width=k,stroke_fill=c)
def frame(x,y,w,h,c=WH,m=12,r=34,t=7):d.rounded_rectangle((x+m,y+m,x+w-m-1,y+h-m-1),r,outline=c,width=t)
def arrow(cx,cy,k,a,c=WH):          # a：0 朝上，顺时针
    P=[(-16,80),(16,80),(16,-10),(52,-10),(0,-86),(-52,-10),(-16,-10)];q=math.radians(a);d.polygon([(cx+(x*math.cos(q)-y*math.sin(q))*k,cy+(x*math.sin(q)+y*math.cos(q))*k) for x,y in P],fill=c)
def gantry(n,x,y,no,names,right):          # 6.4×2.7 米
    cell(n,x,y,1280,540,(6.4,2.7),GR);frame(x,y,1280,540);d.rounded_rectangle((x+52,y+46,x+392,y+178),20,fill=WH);bold((x+150,y+112),'出口',CN(92),GR);d.text((x+318,y+112),str(no),font=EN(104),fill=GR,anchor='mm')
    bold((x+430,y+112),names[0],CN(138),WH,'lm',3);bold((x+430,y+252),names[1],CN(92),WH,'lm',2);d.line((x+52,y+326,x+1228,y+326),fill=WH,width=5)
    if right=='arrow':arrow(x+190,y+428,1.02,-45);bold((x+360,y+430),'由此驶出  EXIT',CN(104),WH,'lm',2)
    else:d.text((x+70,y+430),right,font=EN(128),fill=WH,anchor='lm');bold((x+620,y+434),'靠左  KEEP LEFT',CN(80),WH,'lm',2)
gantry('预告',0,0,4,('海边小镇','麦丘'),'450 m')
gantry('出口',0,548,4,('海边小镇','麦丘'),'arrow')
def ring(n,x,y,t,w=300,sz=.95):
    cell(n,x,y,w,w,(sz,sz),RD);k=w/300;d.ellipse((x+2,y+2,x+w-3,y+w-3),fill=RD);d.ellipse((x+38*k,y+38*k,x+w-38*k,y+w-38*k),fill=WH)
    if t:d.text((x+w/2,y+w/2-2),t,font=EN(int(132*k)),fill=BK,anchor='mm')
ring('限速70',1288,0,'70');ring('限速50',1288,308,'50')
def slash(x,y,w):q=.354*w*.86;d.line((x+w/2-q,y+w/2-q,x+w/2+q,y+w/2+q),fill=RD,width=int(w*.085))
ring('行人',1596,0,'');cx,cy=1596+150,150;d.ellipse((cx-16,cy-86,cx+16,cy-54),fill=BK);[d.line(p,fill=BK,width=t,joint='curve') for p,t in(((cx,cy-44,cx-4,cy+14),30),((cx-2,cy+10,cx+22,cy+40,cx+28,cy+80),16),((cx-6,cy+10,cx-18,cy+44,cx-40,cy+76),16),((cx,cy-40,cx+28,cy-14,cx+42,cy-2),11),((cx-2,cy-40,cx-30,cy-10,cx-30,cy+10),11))];slash(1596,0,300)
ring('自行车',1596,308,'');cx,cy=1596+150,308+158;[d.ellipse((cx+q*52-34,cy-4,cx+q*52+34,cy+64),outline=BK,width=10) for q in(-1,1)];d.line((cx-52,cy+30,cx-22,cy-28,cx+36,cy-28,cx+6,cy+30,cx-52,cy+30),fill=BK,width=9,joint='curve');d.line((cx+52,cy+30,cx+32,cy-48,cx+52,cy-56),fill=BK,width=9,joint='curve');d.line((cx+6,cy+30,cx-26,cy-44),fill=BK,width=9);d.line((cx-44,cy-46,cx-12,cy-46),fill=BK,width=11);slash(1596,308,300)
cell('禁止驶入',1288,616,300,300,(.95,.95),RD);d.ellipse((1290,618,1585,913),fill=RD);d.rectangle((1338,742,1538,792),fill=WH)
def tri(n,x,y,fn):
    cell(n,x,y,360,324,(1.10,.99),RD);d.polygon([(x+180,y+58),(x+312,y+292),(x+48,y+292)],fill=WH);fn(x+180,y+214)
def tun(cx,cy):d.pieslice((cx-58,cy-66,cx+58,cy+50),180,360,fill=BK);d.rectangle((cx-58,cy-9,cx+58,cy+58),fill=BK);d.pieslice((cx-38,cy-46,cx+38,cy+30),180,360,fill=WH);d.rectangle((cx-38,cy-9,cx+38,cy+58),fill=WH);d.polygon([(cx-27,cy+58),(cx-7,cy-22),(cx+7,cy-22),(cx+27,cy+58)],fill=BK)
def deer(cx,cy):[d.line(p,fill=BK,width=t,joint='curve') for p,t in(((cx-44,cy+14,cx+18,cy+4),32),((cx+16,cy+2,cx+36,cy-34),16),((cx+30,cy-38,cx+56,cy-30),14),((cx-50,cy+12,cx-70,cy+48),9),((cx-40,cy+16,cx-38,cy+60),9),((cx+20,cy+10,cx+44,cy+34,cx+38,cy+52),9),((cx+12,cy+12,cx+10,cy+60),9),((cx+32,cy-44,cx+22,cy-76),6),((cx+38,cy-44,cx+48,cy-74),6),((cx+28,cy-60,cx+40,cy-66),5),((cx+44,cy-62,cx+56,cy-64),5))]
def merge(cx,cy):d.line((cx+12,cy+62,cx+12,cy-20),fill=BK,width=18);d.polygon([(cx+12,cy-62),(cx-16,cy-14),(cx+40,cy-14)],fill=BK);d.line((cx-44,cy+62,cx-44,cy+34,cx+6,cy+4),fill=BK,width=14,joint='curve')
tri('隧道',0,1096,tun);tri('鹿',368,1096,deer);tri('汇入',736,1096,merge)
def sub(n,x,y,t,w=300,sz=(.95,.38)):cell(n,x,y,w,120,sz,RD);d.rectangle((x+8,y+8,x+w-9,y+111),fill=WH);d.text((x+w/2,y+60),t,font=EN(64),fill=BK,anchor='mm')
sub('150 m',1288,924,'150 m');sub('300 m',1596,924,'300 m')
cell('停车湾',1596,616,300,300,(1.2,1.2),BL);frame(1596,616,300,300,m=10,r=26,t=6);d.text((1596+84,616+104),'P',font=EN(130),fill=WH,anchor='mm');d.rounded_rectangle((1596+140,616+58,1596+276,616+146),14,fill='#e8842e');d.text((1596+208,616+102),'SOS',font=EN(50),fill=WH,anchor='mm');d.text((1596+150,616+222),'500 m',font=EN(72),fill=WH,anchor='mm')
cell('弯道',1104,1096,300,360,(.75,.90),YL)
d.polygon([(1104+70,1096+40),(1104+170,1096+40),(1104+250,1096+180),(1104+170,1096+320),(1104+70,1096+320),(1104+150,1096+180)],fill=BK)
cell('起点',1412,1096,620,360,(3.1,1.8),GR);frame(1412,1096,620,360,m=10,r=30,t=6);bold((1412+310,1096+120),'叶脉高速',CN(122),WH,k=3);d.text((1412+310,1096+236),'YEMAI EXPRESSWAY',font=EN(46),fill=WH,anchor='mm');d.text((1412+310,1096+304),'70 km/h',font=EN(42),fill=WH,anchor='mm')
for i,t in enumerate(('6.7','6.8','6.9','7.1')):x=i*172;cell('里程'+t,x,1464,164,220,(.30,.40),GR);frame(x,1464,164,220,m=6,r=16,t=4);d.text((x+82,1464+78),t[0],font=EN(92),fill=WH,anchor='mm');d.text((x+82,1464+166),t[1:],font=EN(62),fill=WH,anchor='mm')
cell('里程7',700,1464,300,420,(.60,.84),GR);frame(700,1464,300,420,m=9,r=24,t=6);d.text((850,1464+170),'7',font=EN(230),fill=WH,anchor='mm');d.text((850,1464+350),'km',font=EN(76),fill=WH,anchor='mm')
cell('靠左',1008,1464,300,300,(.90,.90),BL);d.ellipse((1010,1466,1305,1761),fill=BL);arrow(1158,1614,1.25,-135)
cell('终点',1412,1464,620,300,(3.1,1.5),GR);frame(1412,1464,620,300,m=10,r=30,t=6);bold((1412+310,1464+110),'高速终点',CN(112),WH,k=3);d.text((1412+310,1464+220),'1 km',font=EN(76),fill=WH,anchor='mm')
if __name__=='__main__':
    o=sys.argv[1] if len(sys.argv)>1 else '工作目录/高速/gd/高速隧道/共用/路牌.png';im.save(o);json.dump(dict(图=[W,H],格子=CELL,大小=SZ),open(o[:-4]+'.json','w'),ensure_ascii=False)

"""里程牌（每 100 米一块）、弯道牌：路牌2.png"""
import sys,json
sys.path.insert(0,'工作目录/高速/mk')
from PIL import Image,ImageDraw,ImageFont
EN=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s);W=2048;im=Image.new('RGB',(W,2640),'#1f7552');d=ImageDraw.Draw(im);WH='#f6f4ea';CELL={};SZ={};i=0
for k in range(1,403):
    big=k%10==0;w,h=72,98;x,y=(i%28)*73,(i//28)*99;i+=1;n=f'K{k/10:g}';CELL[n]=(x,y,w,h);SZ[n]=(.60,.82) if big else (.40,.54);d.rectangle((x,y,x+w-1,y+h-1),fill='#1f7552');d.rounded_rectangle((x+3,y+3,x+w-4,y+h-4),9,outline=WH,width=2)
    a,b=divmod(k,10);d.text((x+w/2,y+36),str(a),font=EN(40 if a<10 else 36),fill=WH,anchor='mm');d.text((x+w/2,y+75),'km' if big else f'.{b}',font=EN(24 if big else 30),fill=WH,anchor='mm')
for j,(n,m) in enumerate((('弯道右',1),('弯道左',-1))):
    x,y=j*310,1560;CELL[n]=(x,y,300,360);SZ[n]=(.75,.90);d.rectangle((x,y,x+299,y+359),fill='#f0b52e');P=[(70,40),(170,40),(250,180),(170,320),(70,320),(150,180)];d.polygon([(x+(a if m>0 else 300-a),y+b) for a,b in P],fill='#23282a')
im2=Image.new('RGB',(W,2640),'#1f7552');im2.paste(im,(0,0));im=im2;d=ImageDraw.Draw(im)
CN=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',s);GR='#1f7552'
def bold(xy,s,f,c,a='mm',k=2):d.text(xy,s,font=f,fill=c,anchor=a,stroke_width=k,stroke_fill=c)
def gan(n,x,y,no,names,r):          # 6.4×2.7 米，这里每米 105 像素
    w,h=672,284;k=.525;CELL[n]=(x,y,w,h);SZ[n]=(6.4,2.7);d.rectangle((x,y,x+w-1,y+h-1),fill=GR);d.rounded_rectangle((x+6,y+6,x+w-7,y+h-7),18,outline=WH,width=4);d.rounded_rectangle((x+27,y+24,x+206,y+94),11,fill=WH)
    if no.isdigit():bold((x+80,y+59),'出口',CN(48),GR,k=1);d.text((x+168,y+59),no,font=EN(54),fill=GR,anchor='mm')
    else:bold((x+116,y+59),'立交',CN(50),GR,k=1)
    bold((x+226,y+59),names[0],CN(70),WH,'lm',2);bold((x+226,y+132),names[1],CN(48),WH,'lm',1);d.line((x+27,y+171,x+w-28,y+171),fill=WH,width=3)
    if r=='arrow':
        import math;P=[(-16,80),(16,80),(16,-10),(52,-10),(0,-86),(-52,-10),(-16,-10)];q=math.radians(-45);d.polygon([(x+100+(a*math.cos(q)-b*math.sin(q))*.53,y+225+(a*math.sin(q)+b*math.cos(q))*.53) for a,b in P],fill=WH);bold((x+190,y+226),'由此驶出  EXIT',CN(54),WH,'lm',1)
    else:d.text((x+37,y+226),r,font=EN(66),fill=WH,anchor='lm');bold((x+326,y+228),'靠左  KEEP LEFT',CN(42),WH,'lm',1)
for j,(n,no,nm_) in enumerate((('渡口村口','1',('渡口村','小叶镇南')),('绿洲北口','8',('沙漠绿洲','松林牧场')),('风口立交','立',('旧城区','海边小镇')),('风口立交2','立',('森林小镇','小叶镇')))):
    for i_,(p,r) in enumerate((('预告','450 m'),('出口','arrow'))):q=j*2+i_;gan(p+n,640+(q%2)*680 if q<2 else (q-2)%3*680,1560 if q<2 else 2048-0+((q-2)//3)*288,no,nm_,r)
im.save('路牌2.png');json.dump(dict(图=[W,2640],格子=CELL,大小=SZ),open('路牌2.json','w'),ensure_ascii=False);print('格子',len(CELL))

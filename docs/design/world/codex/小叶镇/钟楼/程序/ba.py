# 改前改后放一起：python3 ba.py 改前.jpg 改后.jpg x0,y0,x1,y1 出.jpg 标题
import sys
from PIL import Image,ImageDraw,ImageFont
a,b,box,out,t=sys.argv[1:6];box=tuple(map(int,box.split(',')));W=1700;k=W/(box[2]-box[0]);H=round((box[3]-box[1])*k)
f='/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
F=lambda s:ImageFont.truetype(f,s)
o=Image.new('RGB',(W,2*H+70+14),'#fffaf0');d=ImageDraw.Draw(o);d.text((24,16),t,font=F(32),fill='#27404a')
for i,(p,n) in enumerate(((a,'改前'),(b,'改后'))):
    y=70+i*(H+14);o.paste(Image.open(p).crop(box).resize((W,H),Image.LANCZOS),(0,y));d.rounded_rectangle((20,y+20,140,y+76),12,fill='#27404a');d.text((40,y+24),n,font=F(38),fill='white')
o.save(out,quality=94);print(out,o.size)

from PIL import Image,ImageDraw,ImageFont
import math
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',s)
D='图/';I='/tmp/tn/in/';O='/tmp/tn/out/图_'
def pair(n,a,b,t,ta,tb):
    w,h=1500,844;c=Image.new('RGB',(w*2+20,h+130),'#fbfaf6');d=ImageDraw.Draw(c);d.text((24,16),t,font=F(40),fill='#222')
    for i,(p,q) in enumerate(((a,ta),(b,tb))):c.paste(Image.open(p).convert('RGB').resize((w,h),3),(i*(w+20),122));d.text((i*(w+20)+24,74),q,font=F(30),fill='#555')
    c.save(D+n+'.jpg',quality=92)
def one(n,a,t):
    im=Image.open(a).convert('RGB');c=Image.new('RGB',(im.width,im.height+80),'#fbfaf6');c.paste(im,(0,80));ImageDraw.Draw(c).text((26,18),t,font=F(38),fill='#222');c.save(D+n+'.jpg',quality=92)
pair('1_东岸_设计图和成品',I+'1_枫林隧道口_东边.jpg',O+'东岸_设计角度.png','东岸洞口，同一个角度','以前的设计图','新的成品（Godot 测试场景，真实的地形和轨道）')
pair('2_西岸_设计图和成品',I+'1_枫林隧道口_西边.jpg',O+'西岸_设计角度.png','西岸洞口，同一个角度','以前的设计图','新的成品（Godot 测试场景，真实的地形和轨道）')
T='（Godot 测试场景）'
one('3_东岸_人站着看',O+'东岸_人眼.png','东岸，人站着看'+T);one('4_西岸_人站着看',O+'西岸_人眼.png','西岸，人站着看'+T);one('5_洞里',O+'洞里.png','洞里，灯每 10 米一盏'+T);one('6_河面上方',O+'河面上方.png','从河面上方看，两岸的洞口、小路和栏杆'+T);one('7_从洞里往外看',O+'洞里_往外.png','从洞里往外看'+T)

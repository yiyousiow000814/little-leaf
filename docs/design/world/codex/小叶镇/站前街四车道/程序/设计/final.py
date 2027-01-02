import sys
from PIL import Image,ImageDraw,ImageFont
D='/mnt/project-files/story/站前街四车道/';F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',s)
def head(im,t):
  o=Image.new('RGB',(im.width,im.height+64),'#26302c');o.paste(im,(0,64));ImageDraw.Draw(o).text((22,16),t,font=F(28),fill='#f6f1e4');return o
g=lambda n:Image.open(f'/tmp/x/v6/big/{n}.jpg').convert('RGB')
L=[('AR','1_箭头近看','灯火巷口的箭头、让行线和大三角'),('Y3','2_灯火巷口俯视','灯火巷口，从上往下看'),('U1','3_掉头的地方','离东头 439 米，掉头的地方'),('D1','4_掉头的地方俯视','掉头的地方，从上往下看'),('D5','5_巴士站','巴士停位凹进人行道'),('I2','6_红绿灯路口','林边小路和小巷的红绿灯路口'),('A3','7_往车站看','紫色房子和早市街口，往小叶车站看')]
for n,f,t in L:head(g(n),'设计图，在最新的游戏场景里试装｜'+t).save(D+f'第六版_{f}.jpg',quality=92);print(f)
T=[('T80','早市街、河岸路口'),('D1','掉头的地方'),('T670','公园路口西边'),('T870','林边小路的红绿灯路口'),('T950','离东头 962 米的小巷'),('T1050','街的西头')]
m=Image.new('RGB',(1700*2//2*2,0+1000*3//2*2//2*2//1))
W,H=1275,750;m=Image.new('RGB',(W*2,(H+46)*3),'#26302c');d=ImageDraw.Draw(m)
for i,(n,t) in enumerate(T):
  x,y=i%2*W,i//2*(H+46);d.text((x+14,y+8),t,font=F(24),fill='#f6f1e4');q=g(n).crop((85,0,1615,900)) if n=='T870' else g(n).crop((0,100,1530,1000)) if n=='T1050' else g(n);m.paste(q.resize((W,H),1),(x,y+46))
head(m,'设计图，在最新的游戏场景里试装｜六段从上往下看').save(D+'第六版_8_六段俯视.jpg',quality=90)

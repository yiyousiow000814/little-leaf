# 画框里的狗、本子里的两碗汤（自己画的）
from PIL import Image,ImageDraw,ImageFilter
import math,random
def cv(w,h,c):k=4;im=Image.new('RGB',(w*k,h*k),c);return im,ImageDraw.Draw(im),k
def done(im,n,w,h):im.resize((w,h),Image.LANCZOS).save(f'tex/{n}.png')
W,H=440,560;im,d,k=cv(W,H,'#f6ebcf');E=lambda x,y,a,b,c:d.ellipse([(x-a)*k,(y-b)*k,(x+a)*k,(y+b)*k],fill=c);Pg=lambda p,c:d.polygon([(x*k,y*k) for x,y in p],fill=c)
d.rectangle([0,360*k,W*k,H*k],fill='#dfc27c');E(220,372,330,60,'#e9cf8c')
for i in range(60):
    x=random.Random(i).uniform(0,W);y=random.Random(i+99).uniform(370,540);d.line([x*k,y*k,(x+6)*k,(y-26)*k],fill='#c9a657',width=5)
E(220,490,112,190,'#c98d55');E(220,520,64,140,'#f7ead2')             # 身
d.chord([142*k,296*k,298*k,362*k],12,168,fill='#6f8a96');d.chord([150*k,284*k,290*k,338*k],5,175,fill='#cf955c');E(220,366,13,13,'#e0b64e');E(150,206,34,78,'#8f5c36');E(290,206,34,78,'#8f5c36')               # 耳
E(220,225,92,92,'#cf955c');E(220,270,52,50,'#f9efdc');Pg([(205,140),(235,140),(230,250),(210,250)],'#f9efdc')
for s in(-1,1):E(220+s*40,220,13,16,'#43302a');E(220+s*40+4,214,4.5,5,'#ffffff');E(220+s*62,258,13,8,'#eab08c')
E(220,262,17,12,'#43302a');E(215,258,5,3,'#8d7468')
d.arc([(192)*k,(262)*k,(220)*k,(290)*k],10,170,fill='#5b4036',width=14);d.arc([(220)*k,(262)*k,(248)*k,(290)*k],10,170,fill='#5b4036',width=14);E(220,296,12,15,'#e58a86')
pass
done(im.filter(ImageFilter.GaussianBlur(2)),'狗',W,H)
def page(n,big):
    im,d,k=cv(400,560,'#fbf3dc')
    for i in range(3 if big else 0):pass
    cx,cy,r=200,190,(105 if big else 78);ln='#6b5040'
    d.chord([(cx-r)*k,(cy-r*.9)*k,(cx+r)*k,(cy+r*.9)*k],0,180,fill='#7f9fb4',outline=ln,width=9);d.ellipse([(cx-r)*k,(cy-r*.25)*k,(cx+r)*k,(cy+r*.25)*k],fill='#e6b467',outline=ln,width=9)
    q=random.Random(3)
    for i in range(9):x=cx+q.uniform(-.7,.7)*r;y=cy+q.uniform(-.12,.12)*r;d.ellipse([(x-9)*k,(y-5)*k,(x+9)*k,(y+5)*k],fill=q.choice(['#e07c3a','#f5e2a4','#88a85a']))
    for j in(-1,0,1):
        P=[((cx+j*36+10*math.sin(t/5))*k,(cy-60-t*2.2)*k) for t in range(28)];d.line(P,fill='#c9b69a',width=10)
    for i in range(4):    # 画的材料，不是字
        x=70+i*85;y=390
        if i==0:d.polygon([((x-10)*k,(y-34)*k),((x+12)*k,(y-34)*k),(x*k,(y+36)*k)],fill='#e68a42',outline=ln);d.line([x*k,(y-34)*k,(x-8)*k,(y-58)*k],fill='#7ea052',width=14);d.line([x*k,(y-34)*k,(x+10)*k,(y-56)*k],fill='#7ea052',width=14)
        elif i==1:d.ellipse([(x-28)*k,(y-22)*k,(x+28)*k,(y+24)*k],fill='#e6c886',outline=ln,width=6)
        elif i==2:d.ellipse([(x-20)*k,(y-20)*k,(x+20)*k,(y+24)*k],fill='#cf7c50',outline=ln,width=6);d.line([x*k,(y-20)*k,x*k,(y-44)*k],fill='#8a9a50',width=12)
        else:
            d.rectangle([(x-18)*k,(y-20)*k,(x+18)*k,(y+28)*k],fill='#f4efe4',outline=ln,width=6);d.rectangle([(x-14)*k,(y-32)*k,(x+14)*k,(y-20)*k],fill='#a9b4b6',outline=ln,width=6)
            if not big:d.line([(x-34)*k,(y-44)*k,(x+34)*k,(y+40)*k],fill='#c94f3e',width=22);d.line([(x+34)*k,(y-44)*k,(x-34)*k,(y+40)*k],fill='#c94f3e',width=22)
    if not big:
        for x,y,a,b in((200,500,16,13),(178,480,7,9),(193,470,7,9),(209,470,7,9),(224,480,7,9)):d.ellipse([(x-a)*k,(y-b)*k,(x+a)*k,(y+b)*k],fill='#a9805a')
    done(im.filter(ImageFilter.GaussianBlur(2)),n,400,560)
page('本子左',1);page('本子右',0)

# 外面四面的尺寸图：正交照片 + 门窗尺寸。100 像素 = 1 米，地板 = 高 0
import sys
from PIL import Image,ImageDraw,ImageFont
FP='/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc';F=lambda s:ImageFont.truetype(FP,s);INK='#3a3550';BL='#2f5f9a';mm=lambda v:str(int(round(v*1000)))
W=dict(正面=[('店窗 左',-3.35,.80,3.2,1.95),('店窗 右',.55,.80,3.2,1.95),('大门',4.16,0,1.0,2.15),('二楼窗',-4.05,3.95,.85,1.09),('二楼窗',0,3.95,.85,1.09),('二楼窗',4.05,3.95,.85,1.09)],
 后面=[('厨房',-3.6,1.05,.85,1.15),('厕所',1.9,1.35,.5,.75),('爸妈房',-3.6,3.95,.85,1.15),('爸妈洗澡间',.115,4.35,.6,.75),('孩子洗澡间',1.86,4.35,.6,.75),('楼梯',3.6,3.95,.85,1.15),('出风口',-2.10,2.45,.2,.2)],
 左面=[('茶室',1.6,.95,.85,1.15),('茶室',4.8,.95,.85,1.15),('厨房',7.7,.95,.85,1.15),('二楼厨房 两扇并',1.6,3.95,1.53,1.15),('爸妈房',7.7,3.95,.85,1.15),('出风口',3.01,5.28,.2,.2)],右面=[('窗边小台',4.8,.95,1.0,1.15)])
E_=dict(正面=(1,-5.4,5.4,'u'),后面=(-1,-5.4,5.4,'u'),左面=(1,0,9.6,'v'),右面=(-1,0,9.6,'v'))
S0=Image.new('RGB',(3307,2339),'#fffdf7');d0=ImageDraw.Draw(S0);d0.rectangle([40,40,3267,2299],outline=INK,width=4);d0.text((80,60),'2012 桥头茶亭 · 外面四面 · 门窗尺寸',font=F(54),fill=INK);d0.text((80,135),'正着看，没有透视。尺寸：毫米，高从一楼地板量（海拔 78.72 米）。右面只有一扇窗，阁楼没有窗，不要加爬藤。',font=F(28),fill='#6a6480')
for i,n in enumerate(('正面','右面','后面','左面')):
    im=Image.open(f'/室内/gd/o/face_{n}.png').convert('RGB').resize((1500,1320));sx,a,b,ax=E_[n];cx=0 if ax=='u' else 4.8;X=lambda q:750+(q-cx)*100*(sx if n!='左面' else -1)*(1 if n!='右面' else -1);Y=lambda z:1320/2-(z-5.4)*100
    # 右面：从右边看，v 往右变大；左面：v 往左变大
    d=ImageDraw.Draw(im)
    d.rectangle([0,1190,1500,1320],fill='#fffdf7')
    def hd(p,q,y,t,c=INK):
        x0,x1=sorted((X(p),X(q)));d.line([(x0,y),(x1,y)],fill=c,width=2);[d.line([(x-7,y+7),(x+7,y-7)],fill=c,width=3) for x in(x0,x1)];d.text(((x0+x1)/2,y-4),t,font=F(20),fill=c,anchor='mb')
    def vd(p,q,x,t,c=INK):
        y0,y1=sorted((Y(p),Y(q)));d.line([(x,y0),(x,y1)],fill=c,width=2);[d.line([(x-7,y+7),(x+7,y-7)],fill=c,width=3) for y in(y0,y1)];d.text((x+6,(y0+y1)/2),t,font=F(20),fill=c,anchor='lm')
    hd(a,b,1290,mm(b-a));L=sorted({round(v,3) for w in W[n] if w[2]<3 and w[0]!='出风口' for v in(w[1]-w[3]/2,w[1]+w[3]/2)});P=[a]+L+[b]
    for p,q in zip(P,P[1:]):hd(p,q,1255,mm(q-p))
    U=sorted({round(v,3) for w in W[n] if w[2]>3 and w[0]!='出风口' for v in(w[1]-w[3]/2,w[1]+w[3]/2)})
    if U:
        P=[a]+U+[b]
        for p,q in zip(P,P[1:]):hd(p,q,1215,mm(q-p),BL)
        d.text((8,1196),'楼上',font=F(20),fill=BL)
    d.text((8,1236),'楼下',font=F(20),fill=INK);x=min(X(a),X(b))-95
    for p,q,t in((0,3.2,'3200'),(3.2,5.7,'2500'),(5.7,10.36,'4660')):vd(p,q,x,t)
    for nm,c,z,w,h in W[n]:
        x0,x1=sorted((X(c-w/2),X(c+w/2)));d.rectangle([x0,Y(z+h),x1,Y(z)],outline='#b5402f',width=2);t=f'{nm}\n宽{mm(w)} 高{mm(h)}\n底{mm(z)}'
        yy=Y(z)+4 if nm not in('店窗 左','店窗 右','大门') else Y(z+h)+70;bb=d.multiline_textbbox(((x0+x1)/2,yy),t,font=F(18),anchor='ma',align='center');d.rectangle([bb[0]-3,bb[1]-2,bb[2]+3,bb[3]+2],fill='#fffdf7');d.multiline_text(((x0+x1)/2,yy),t,font=F(18),fill='#b5402f',anchor='ma',align='center')
    d.text((12,8),n+('（街那边）' if n=='正面' else '（对着碎石空地）' if n=='右面' else ''),font=F(34),fill=INK);im=im.resize((1150,1012));S0.paste(im,(300+i%2*1560,200+i//2*1035))
S0.save('/茶亭/sheets/A-02_外面四面.png')
S0.resize((1654,1170)).save('/室内/gd/o/e.jpg')

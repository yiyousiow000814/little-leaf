#!/usr/bin/env python3
"""把图排成一张，每格左上角写字。python3 照片并排写字.py 出图.jpg 每行几张 单格宽 图片=标签 图片=标签 …
例：python3 照片并排写字.py 正门.jpg 2 1200 设计/正门.jpg=设计图 试_正门.png=Godot测试场景
印出：出图的大小。图比例不同会从中间裁成第一张的比例。需要 Pillow 和一个中文字体（环境变量 FONT，默认自动找）。"""
import sys,os,subprocess
from PIL import Image,ImageDraw,ImageFont
out,n,w,*L=sys.argv[1:];n,w=int(n),int(w);F=os.environ.get('FONT') or (subprocess.run(['fc-match','-f','%{file}',':lang=zh-cn'],capture_output=True,text=True).stdout)
ft=ImageFont.truetype(F,max(16,w//38));S=[q.rsplit('=',1) for q in L];a=Image.open(S[0][0]);h=round(w*a.height/a.width);g=8
im=Image.new('RGB',(n*w+(n-1)*g,((len(S)+n-1)//n)*(h+g)-g),'white')
for i,(p,t) in enumerate(S):
    q=Image.open(p).convert('RGB');k=max(w/q.width,h/q.height);q=q.resize((round(q.width*k),round(q.height*k)),Image.LANCZOS);x0,y0=(q.width-w)//2,(q.height-h)//2;q=q.crop((x0,y0,x0+w,y0+h))
    if t:
        d=ImageDraw.Draw(q);b=d.textbbox((0,0),t,font=ft);p_=w//100;d.rounded_rectangle((p_,p_,b[2]+3*p_,b[3]+2.4*p_),p_//2,fill=(40,60,75));d.text((2*p_,1.5*p_),t,font=ft,fill='white')
    im.paste(q,(i%n*(w+g),i//n*(h+g)))
im.save(out,quality=90);print(os.path.basename(out),im.size)

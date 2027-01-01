import sys;from PIL import Image,ImageDraw,ImageFont
# python3 sheetm.py 每行几张 每张宽 名字:机位,机位 …
c,w=int(sys.argv[1]),int(sys.argv[2]);L=[(a.split(':')[0],b) for a in sys.argv[3:] for b in a.split(':')[1].split(',')];h=w*9//16;s=Image.new('RGB',(c*w,-(-len(L)//c)*(h+2)));d=ImageDraw.Draw(s);f=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',15)
for n,(k,a) in enumerate(L):
    try:s.paste(Image.open(f'/home/user/tn/t/{k}/gd/图_{a}.png').convert('RGB').resize((w,h)),(n%c*w,n//c*(h+2)))
    except Exception:pass
    d.text((n%c*w+5,n//c*(h+2)+3),k+' '+a,fill='#c00',font=f)
s.save('/tmp/s.jpg',quality=88)

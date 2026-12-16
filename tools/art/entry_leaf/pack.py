import json,os
from PIL import Image
sheet=Image.new('RGBA',(20*116,19*116))
data=[]
for i,f in enumerate([1]+list(range(45,424))):
 a=Image.open('fix/%04d.png'%f)
 x,y,w,h=a.getbbox()
 w-=x;h-=y
 assert w<=112 and h<=112,(f,w,h)
 px=i%20*116+2;py=i//20*116+2
 sheet.paste(a.crop((x,y,x+w,y+h)),(px,py))
 data.append([px,py,x,y,w,h])
sheet.save('leaf.webp',lossless=True,method=5)
json.dump(data,open('atlas.json','w'),separators=(',',':'))

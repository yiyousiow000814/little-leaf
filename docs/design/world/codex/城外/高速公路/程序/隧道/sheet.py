"""把几张照片拼一张：python3 sheet.py 出.jpg 列数 图1 图2…"""
import sys
from PIL import Image
o,n,L=sys.argv[1],int(sys.argv[2]),sys.argv[3:];I=[Image.open(f).convert('RGB') for f in L];w=1900//n
I=[i.resize((w,i.height*w//i.width),Image.LANCZOS) for i in I];h=max(i.height for i in I);S=Image.new('RGB',(w*n,h*((len(I)+n-1)//n)))
for k,i in enumerate(I):S.paste(i,(k%n*w,k//n*h))
S.save(o,quality=90)

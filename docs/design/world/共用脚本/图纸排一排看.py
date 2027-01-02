# 一夹 PNG 缩小排成几张大图，快快看一遍：python3 图纸排一排看.py 图纸夹 每张几格 出图前缀
import glob,sys
from PIL import Image
f=sorted(glob.glob(sys.argv[1]+'/*.png'));n=int(sys.argv[2]);c=2 if n==4 else 3
for k in range(0,len(f),n):
    g=f[k:k+n];o=Image.new('RGB',(1950,(len(g)+c-1)//c*(1950//c*3//4)),'white')
    for i,p in enumerate(g):
        im=Image.open(p).convert('RGB');im.thumbnail((1950//c-8,1950//c*3//4-8));o.paste(im,(i%c*(1950//c),i//c*(1950//c*3//4)))
    o.save(f'{sys.argv[3]}{k//n}.jpg',quality=90)
print(len(f))

# 很多张图纸 PNG 合成一本 PDF：python3 尺寸图合一本.py 出.pdf 图.png 图.png …（按给的次序；自动缩到 A3 200 点）
import sys,os
from PIL import Image
P=sys.argv[2:];I=(Image.open(p).convert('RGB') for p in P);a=next(I);a.save(sys.argv[1],save_all=True,append_images=I,resolution=200,quality=82);print(len(P),'页',round(os.path.getsize(sys.argv[1])/1048576,1),'MB')

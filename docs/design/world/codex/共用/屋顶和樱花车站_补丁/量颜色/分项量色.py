#!/usr/bin/env python3
"""分项量色：每一项（铁轨、草、树、天空、木、石…）分开跟设计图比，任何一项超过标准就是不合格。
用法：python3 分项量色.py 项目.json 设计图.jpg 游戏1.jpg [游戏2.jpg …]
项目.json：{"草":{"框":[[x0,y0,x1,y1],…],"挑":"绿","标准":20},…}  框是 0..1 的比例；挑：绿、粉、蓝、不写=全部
比的是暗部（20%）、中间、亮部（80%）三个颜色，取三个的平均差（0..255）。"""
import json,sys
import numpy as np
from PIL import Image
J=json.load(open(sys.argv[1]));F=sys.argv[2:]
def load(f):return np.asarray(Image.open(f).convert('RGB').resize((1600,900),Image.LANCZOS)).astype(float)
def pick(a,k):
    r,g,b=a.T
    if k=='绿':return a[(g>r+3)&(g>b+12)]
    if k=='粉':return a[(r>g+22)&(b>g+4)]
    if k=='蓝':return a[(b>r+15)]
    return a
def three(im,v):
    a=np.concatenate([im[int(y0*900):int(y1*900),int(x0*1600):int(x1*1600)].reshape(-1,3) for x0,y0,x1,y1 in v['框']]);n=len(a);a=pick(a,v.get('挑'))
    if len(a)<30:return None,0
    l=a@[.3,.59,.11];o=a[np.argsort(l)];m=len(o);return [np.median(o[int(m*p):max(int(m*p)+5,int(m*(p+.2)))],0) for p in(.1,.4,.7)],len(a)/n
h=lambda c:'#%02x%02x%02x'%tuple(int(round(x)) for x in c)
I=[load(f) for f in F];bad=[0]*len(F)
for k,v in J.items():
    D,s=three(I[0],v);out=[f'{k:<5} 标准{v["标准"]:>3}  设计 '+' '.join(map(h,D))+f' 占{s:.0%}']
    for i,im in enumerate(I[1:],1):
        G,s=three(im,v)
        if G is None:out.append('没有');bad[i]+=1;continue
        d=np.mean([np.abs(a-b).mean() for a,b in zip(D,G)]);ok=d<=v['标准'];bad[i]+=not ok;out.append(f'{" " if ok else "✗"}{d:4.0f} '+' '.join(map(h,G))+f' 占{s:.0%}')
    print(' | '.join(out))
for f,b in list(zip(F,bad))[1:]:print(f.split('/')[-2],'不合格',b,'项' if b else '项，全部合格')

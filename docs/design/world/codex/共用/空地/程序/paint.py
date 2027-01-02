"""地面的笔触图，四边接得上。一张 1024 像素，铺 4 米。
R 草的笔触（亮暗），G 草叶朝天那一点亮光，B 土的颗粒，A 小石子（亮度，0 是没有石子）"""
import sys,math,random
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
N=1024;Q=2;M=N*Q
rnd=random.Random(5)
def wrap(im,r):
    a=np.array(im).astype(np.float32);p=np.pad(a,64,mode='wrap')
    return np.array(Image.fromarray(p.astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)))[64:-64,64:-64]
def put(d,pts,v):
    xs=[p[0] for p in pts];ys=[p[1] for p in pts]
    for ox in (-M,0,M):
        for oy in (-M,0,M):
            if max(xs)+ox<0 or min(xs)+ox>M or max(ys)+oy<0 or min(ys)+oy>M:continue
            d.polygon([(x+ox,y+oy) for x,y in pts],fill=v)
g=Image.new('L',(M,M),112);d=ImageDraw.Draw(g);t=Image.new('L',(M,M),0);dt=ImageDraw.Draw(t)
def blade(x,y,a,l,w,v,tip):
    b=a+rnd.uniform(-.5,.5);mx,my=x+math.cos(a)*l*.55,y+math.sin(a)*l*.55;ex,ey=mx+math.cos(b)*l*.45,my+math.sin(b)*l*.45
    nx,ny=-math.sin(a)*w,math.cos(a)*w
    put(d,[(x-nx*.7,y-ny*.7),(mx-nx,my-ny),(ex,ey),(mx+nx,my+ny),(x+nx*.7,y+ny*.7)],v)
    if tip:put(dt,[(mx-nx*.6,my-ny*.6),(ex,ey),(mx+nx*.6,my+ny*.6)],tip)
for lay,(n,lo,hi) in enumerate([(2600,40,86),(2300,104,150),(1500,165,235)]):
    for _ in range(n):
        x,y=rnd.random()*M,rnd.random()*M;a0=rnd.random()*6.283
        for k in range(rnd.randint(3,6)):
            blade(x+rnd.uniform(-15,15),y+rnd.uniform(-15,15),a0+rnd.uniform(-1.1,1.1),rnd.uniform(40,92),rnd.uniform(4.,7.4),rnd.randint(lo,hi),rnd.randint(90,230) if lay==2 else 0)
s=Image.new('L',(M,M),128);ds=ImageDraw.Draw(s)
for _ in range(2600):
    x,y=rnd.random()*M,rnd.random()*M;r=rnd.uniform(5,34);v=rnd.randint(100,158)
    put(ds,[(x+math.cos(i*.785)*r*rnd.uniform(.6,1.2),y+math.sin(i*.785)*r*rnd.uniform(.5,1.)) for i in range(8)],v)
s=Image.fromarray(wrap(s,5).astype(np.uint8));ds=ImageDraw.Draw(s)
for _ in range(1500):
    x,y=rnd.random()*M,rnd.random()*M;r=rnd.uniform(1.5,5)
    put(ds,[(x+math.cos(i*1.05)*r,y+math.sin(i*1.05)*r*.8) for i in range(6)],rnd.choice((84,96,168,186)))
p=Image.new('L',(M,M),0);dp=ImageDraw.Draw(p)
for _ in range(900):
    x,y=rnd.random()*M,rnd.random()*M;r=rnd.uniform(5,17) if rnd.random()<.8 else rnd.uniform(17,28)
    o=[(math.cos(i*.7+.2)*r*rnd.uniform(.8,1.1),math.sin(i*.7+.2)*r*rnd.uniform(.65,.9)) for i in range(9)];v=rnd.randint(150,205)
    put(dp,[(x+a+2,y+b+3) for a,b in o],70);put(dp,[(x+a,y+b) for a,b in o],v);put(dp,[(x+a*.6-r*.16,y+b*.6-r*.2) for a,b in o],min(255,v+32))
ch=[i.resize((N,N),Image.LANCZOS) for i in (Image.fromarray(wrap(g,1.2).astype(np.uint8)),t,s,p)]
Image.merge('RGBA',ch).save(sys.argv[1])
Image.merge('RGB',(ch[0],ch[2],ch[3])).save(sys.argv[1]+'_look.png')

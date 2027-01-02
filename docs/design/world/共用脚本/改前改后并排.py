# 船的改前改后并排：python3 改前改后并排.py 改前夹 改后夹 角度.json 出的夹 [名…]
import os,sys;P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../codex/共用/船/图纸/程序');sys.path.insert(0,P);sys.argv=[os.path.abspath(a) if '/' in a else a for a in sys.argv];os.chdir(P)   # 用船图纸那边的程序
if not os.path.exists('ras.so'):os.system('gcc -O3 -shared -fPIC ras.c -o ras.so -lm')
# 角度.json：{名:{"标题":"…","场景":"湖","角度":[["斜前方",[眼],[看],视角],…]}}；只印做好的文件名
import sys,json,os,tempfile
from paint3d import *
from PIL import ImageDraw,ImageFont
from multiprocessing import Pool
A,B,J,O=sys.argv[1:5];V=json.load(open(J));T=tempfile.gettempdir()
def f(a):n,k,i=a;_,e,t,v=V[n]['角度'][i];picture(S(f'{(A,B)[k]}/{n}.glb'),e,t,v,800,520,V[n].get('场景','湖'),2).save(f'{T}/ba_{n}_{k}_{i}.png')
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',s)
if __name__=='__main__':
  for n in sys.argv[5:] or V:
    c=V[n]['角度']
    with Pool(4) as p:p.map(f,[(n,k,i) for k in(0,1) for i in range(len(c))],1)
    Z=Image.new('RGB',(1660,140+585*len(c)),'white');q=ImageDraw.Draw(Z);q.text((20,14),V[n].get('标题',n),fill='black',font=F(40));q.text((20,76),'改前',fill='black',font=F(32));q.text((840,76),'改后',fill='black',font=F(32))
    for i,r in enumerate(c):
      q.text((20,124+i*585),r[0],fill='black',font=F(28))
      for k,x in((0,20),(1,840)):Z.paste(Image.open(f'{T}/ba_{n}_{k}_{i}.png'),(x,162+i*585))
    os.makedirs(O,exist_ok=True);Z.save(f'{O}/{n}_改前改后.jpg',quality=88);print(f'{n}_改前改后.jpg')

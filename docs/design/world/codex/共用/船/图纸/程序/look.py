# 一条船拍几张拼一起：python3 look.py 夹 角度.json 名 出.jpg [只拍第几张,…] [档]；每张 760×520，一行三张
import sys,json,os,paint3d
if os.environ.get('FRONT'):paint3d.FRONT=True   # FRONT=1：背面不画，跟游戏一样
from paint3d import *
from multiprocessing import Pool
D,J,n,o=sys.argv[1:5];C=json.load(open(J))[n]['角度'];K=[int(x) for x in sys.argv[5].split(',')] if len(sys.argv)>5 and sys.argv[5]!='-' else list(range(len(C)));L=sys.argv[6] if len(sys.argv)>6 else '近'
def f(i):_,e,t,v=C[i];return picture(S(f'{D}/{n}.glb',L),e,t,v,760,520,'湖',2)
if __name__=='__main__':
  with Pool(4) as p:I=p.map(f,K,1)
  w=min(3,len(K));Z=Image.new('RGB',(w*766,(len(K)+w-1)//w*526));[Z.paste(m,(i%w*766,i//w*526)) for i,m in enumerate(I)];Z.save(o,quality=90)

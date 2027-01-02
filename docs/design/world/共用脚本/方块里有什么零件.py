# 列出一个方块里有哪些零件：python3 方块里有什么零件.py glb 档 x0 x1 y0 y1 z0 z1 [最大长度]
import os,sys;P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../codex/共用/船/图纸/程序');sys.path.insert(0,P);sys.argv=[os.path.abspath(a) if '/' in a else a for a in sys.argv];os.chdir(P)   # 用船图纸那边的程序
if not os.path.exists('ras.so'):os.system('gcc -O3 -shared -fPIC ras.c -o ras.so -lm')
import sys;from fixbow import *;from facing import comps
f,lod=sys.argv[1:3];b=np.array([float(a) for a in sys.argv[3:9]]).reshape(3,2);mx=float(sys.argv[9]) if len(sys.argv)>9 else 99;g=G(f)
for l,i,nm,t in g.nodes():
  if l!=lod:continue
  for k,q in enumerate(g.M[g.j['nodes'][i]['mesh']]):
    P=q['POSITION'][0][g.T(q)].astype(float)+t;c=comps(P);mt=g.j['materials'][g.j['meshes'][g.j['nodes'][i]['mesh']]['primitives'][k]['material']]['name']
    for z in range(c.max()+1):
      p=P[c==z].reshape(-1,3);a,o=p.min(0),p.max(0)
      if (a<b[:,1]).all() and (o>b[:,0]).all() and (o-a).max()<mx:print(nm,k,mt,len(p)//3,a.round(3).tolist(),o.round(3).tolist())

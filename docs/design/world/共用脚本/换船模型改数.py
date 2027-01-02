# 换了船的模型，把 船.json 和 说明.md 的面数、绘制次数、KB、部分中心、转轴改对：python3 换船模型改数.py 船夹 新模型夹 写|看 名…
import os,sys;P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../codex/共用/船/图纸/程序');sys.path.insert(0,P);sys.argv=[os.path.abspath(a) if '/' in a else a for a in sys.argv];os.chdir(P)   # 用船图纸那边的程序
if not os.path.exists('ras.so'):os.system('gcc -O3 -shared -fPIC ras.c -o ras.so -lm')
import json,os,re,sys,struct
from fixlook import G;import numpy as np
S,NEW,WR=sys.argv[1:4];NA=sys.argv[4:];raw=open(S+'/模型/船.json').read();J=json.loads(raw);md=open(S+'/说明.md').read()
for k in J:
  n=k['船']
  if n not in NA:continue
  def cen(f):
    g=G(f);r={};m0=0
    for l,i,nm,t in g.nodes():
      q=g.M[g.j['nodes'][i]['mesh']]
      if l=='近':
        m0+=len([1 for p in q if len(g.T(p))]);V=np.concatenate([p['POSITION'][0][np.unique(g.T(p))] for p in q if len(g.T(p))])+t;r[nm]=((V.min(0)+V.max(0))/2,np.array(t))
    b=g.nodes();c=[sum(len(g.T(p)) for l,i,_,_ in g.nodes() if l==w for p in g.M[g.j['nodes'][i]['mesh']]) for w in('近','中','远')]
    return r,m0,c
  o,m1,c1=cen(f'{S}/模型/{n}.glb');r,m,c=cen(f'{NEW}/{n}.glb');f2=lambda v:[round(float(v[0]),2),round(float(-v[2]),2),round(float(v[1]),2)]
  print(n,c1,m1,c,m);[print('  ',a,f2(o[a][0]),f2(r[a][0]),'轴',f2(o[a][1]),f2(r[a][1]),'记',k['部分'].get(a),k['转轴'].get(a)) for a in r]
  l=re.search(r'\| '+re.escape(n)+r' \|.*',md).group(0);l2=re.sub(r'\| \d+ / \d+ / \d+ \|',f"| {c[0]} / {c[1]} / {c[2]} |",l,count=1);assert f"| {c[0]} / {c[1]} / {c[2]} |" in l2
  if m!=k['绘制次数']:assert l2.endswith(f"| {k['绘制次数']} |"),l2;l2=l2[:-len(f"{k['绘制次数']} |")]+f'{m} |'
  md=md.replace(l,l2);print(l2);k['近中远面数']=c;k['绘制次数']=m;k['KB']=round(os.path.getsize(f'{NEW}/{n}.glb')/1024)
  for a in r:
    if f2(r[a][0])!=f2(o[a][0]):k['部分'][a]=f2(r[a][0]) if a!='竹篙' else f2(r[a][1])
    if a in k['转轴'] and f2(r[a][1])!=f2(o[a][1]):k['转轴'][a]=f2(r[a][1])
  print(json.dumps(k,ensure_ascii=False))
o=json.loads(raw);same=[x for x in(1,2,4,None) if json.dumps(o,ensure_ascii=False,indent=x).strip()==raw.strip()];print('缩进',same)
if WR=='写':open(S+'/模型/船.json','w').write(json.dumps(J,ensure_ascii=False,indent=same[0])+('\n' if raw.endswith('\n') else ''));open(S+'/说明.md','w').write(md)

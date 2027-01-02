# 几套图纸共用：零件表、数.json、形状的说法
import json,re,eng,numpy as np
AXN=dict(X='左右',Y='上下',Z='前后')
def words_size(p):return ' × '.join(f'{x*1000:.4g}' if x<9.999 else f'{x*1000:.0f}' for x in p.size)
def words(s):
  k=s['形']
  if k=='方块':return f'方块，沿{AXN[s["推的方向"]]}推出来'+(f'，四角圆 {s["角圆"]:g}' if s['角圆']>.3 else '，直角')
  if k=='薄片':return '一张薄片，没有厚度'
  if k=='方框':return f'方框，边宽 {s["边宽"][0]:g}，中间空 {s["里面开口"][0]:g} × {s["里面开口"][1]:g}，外角圆 {s["角圆"]:g}'
  if k=='旋转体':
    q=s['剖线'];n=s['边数'];t='；'.join(f'{2*r:g}@{h:g}' for h,r in (q if len(q)<=10 else [q[int(i)] for i in np.linspace(0,len(q)-1,10)]))
    return (f'{"四五六七八"[n-4]}角形，' if n<=8 else '')+f'绕{AXN[s["轴"]]}的轴转出来。直径@位置：{t}'+('（全部在 数.json）' if len(q)>10 else '')
  if k=='板':return f'一块外形不规则的板，厚向是{AXN[s["厚向"]]}，外线在 数.json'
  if k=='斜条':return f'斜着的一根，从 {tuple(s["从"])} 到 {tuple(s["到"])}，长 {s["长"]:g}，截面 {s["截面"][0]:g} × {s["截面"][1]:g}'
  q=np.array(s['各处'])
  if len(q)==9 and np.ptp(q[:,1:3],axis=0).max()<1.2:
    a,b=q[0],q[-1];return f'直的，沿{AXN[s["长向"]]}，截面从 {a[3]:g} × {a[4]:g} 到 {b[3]:g} × {b[4]:g}'
  return f'弯的。沿{AXN[s["长向"]]}九处截面在 数.json'
def slant(p):   # 斜着的直条：主轴方向的方盒子
  V=p.V-p.V.mean(0);w,A=np.linalg.eigh(V.T@V);Q=V@A;L=np.ptp(Q,axis=0);i=np.argsort(L);a=A[:,i[2]]
  if L[i[2]]<4*L[i[1]] or max(abs(a))>.996:return None
  c=p.V.mean(0)+A@((Q.max(0)+Q.min(0))/2);e=a*L[i[2]]/2;f=c-e;g=c+e
  if f[1]>g[1]:f,g=g,f
  # 两头外面必须是平的方条，检查所有点都在盒子的边上
  T=p.pr['P'][p.I];ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1).sum()/2;l=L[i];full=2*(l[0]*l[1]+l[0]*l[2]+l[1]*l[2])
  if not .86*full<ar<1.05*full:return None
  return dict(形='斜条',从=[round(float(x),4) for x in f],到=[round(float(x),4) for x in g],长=round(float(l[2])*1000,1),截面=[round(float(l[1])*1000,1),round(float(l[0])*1000,1)])
def shape(p):return slant(p) or eng.shape(p)
def spread(g):
  c=np.array([p.rgb for p in g]);a=c.mean(0);l=c.sum(1);return eng.hexc(a),eng.hexc(c[l.argmin()]),eng.hexc(c[l.argmax()])
def number(ps,key=None,tol=.0025,many=('石块','瓦片','小木件','编的竹片')):
  # 分种、编号。散的零件（石块这些）只算一种，大小写范围
  G=[]
  for n in many:
    g=[p for p in ps if p.name==n]
    if g:G.append(g)
  G=eng.group([p for p in ps if p.name not in many],tol=tol)+G
  G.sort(key=key or (lambda g:-max(p.hi[1] for p in g)))
  for i,g in enumerate(G,1):
    g.sort(key=lambda p:(-round(p.c[1],3),round(p.c[0],3),p.c[2]))
    for p in g:p.no=i
  return G
def table(name,G,sh,many,head,path,mats=True):
  T=[f'# {name}：零件表','',head,'','| 号 | 零件 | 件数 | 宽 × 高 × 前后 | 中心 | 形状和做法 | 材质和色号 |','|---|---|---|---|---|---|---|'];J=[]
  for i,g in enumerate(G,1):
    p=g[0];a,lo,hi=spread(g);col=f'`{a}`' if lo==hi or np.abs(np.array([q.rgb for q in g])-p.rgb).max()<.02 else f'`{a}`，深的 `{lo}`，浅的 `{hi}`'
    if getattr(p,'hex','x')=='':col=''
    if p.name in many:
      S=np.array([q.size for q in g])*1000;z=' × '.join(f'{x:.0f}～{y:.0f}' for x,y in zip(S.min(0),S.max(0)));T.append(f'| {i} | {p.name} | {len(g)} | {z} | 每一块都在 数.json | {getattr(p,"how","大小不一，一块一块排，缝约 10")} | {p.label} {col} |')
      J.append(dict(号=i,名字=p.name,件数=len(g),材质=p.mat,色号=a,每一件=[dict(大小=[round(float(x)*1000,1) for x in q.size],中心=[round(float(x),4) for x in q.c],色=eng.hexc(q.rgb)) for q in g]));continue
    s=sh[i];T.append(f'| {i} | {p.name} | {len(g)} | {words_size(p)} | '+'；'.join('('+', '.join(f'{x+0:.3f}' for x in q.c+0.)+')' for q in g[:4])+('……' if len(g)>4 else '')+f' | {words(s)} | {p.label} {col} |')
    J.append(dict(号=i,名字=p.name,件数=len(g),材质=p.mat,色号=a,大小=[round(float(x)*1000,1) for x in p.size],中心=[[round(float(x),4) for x in q.c] for q in g],形状=s))
  open(path,'w').write('\n'.join(T)+'\n');return J

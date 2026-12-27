from pathlib import Path
import json,sys,tarfile
from shapely.geometry import shape,box,mapping
root=Path(sys.argv[1])
ext=box(8060,6850,9440,7360)
out={}
with tarfile.open(root/'world.tar.xz','r:xz') as t:
 for x in t:
  k=x.name.split('/')[-1].split('.')[0]
  if k not in '房子 房子高度 道路高度 小物件 路面 地标和店铺 线状物 地块 道路 交通网 停车场 过马路设施 铁路 水面 桥和隧道'.split():continue
  rows=json.load(t.extractfile(x))
  if 'features' in rows:
   a=[]
   for r in rows['features']:
    g=r['geometry'];p=g['coordinates']
    while type(p[0])==list:p=p[0]
    if not(7990<p[0]<9520 and 6790<p[1]<7420) and k in ['小物件','地标和店铺','房子']:continue
    q=shape(g)
    if q.intersects(ext):
     if k in ['路面','地块','水面']:r['geometry']=mapping(q.buffer(0).intersection(ext))
     a.append(r)
   rows=a
  elif k=='道路高度':rows=[r for r in rows['道路'] if any(7980<q[0]<9520 and 6800<q[1]<7420 for q in r['线形'])]
  elif k=='房子高度':rows={str(r[0]):r[1:] for r in rows['房子']}
  out[k]=rows
(root/'zone.json').write_text(json.dumps(out,ensure_ascii=False),encoding='utf8')

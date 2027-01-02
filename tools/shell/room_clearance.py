"""Check fitted island door sweeps against the rendered home meshes, in metres."""
import json, struct, zlib
from math import sin, cos
from pathlib import Path
from hinge_clearance import check
check(False)
import numpy as np
import shapely as sh
from shapely.affinity import rotate,translate

root=Path(__file__).resolve().parents[2]/'game/shell'
meta=json.loads((root/'homes.json').read_bytes())
shell={}
def chunk():
 _,b=struct.unpack('<II',fp.read(8))
 return zlib.decompress(fp.read(b))
with (root/'homes.bin').open('rb') as fp:
 chunk()
 for k,n in meta['groups']:
  t=np.frombuffer(chunk(),'<f4').reshape(-1,3,3)
  chunk();chunk()
  if '_door' not in k and '_roller' not in k:shell[k]=t[:,:,[0,2,1]]
def band(t,lo,hi):
 # Restrict each triangle to the height band before projecting it.
 t=t[(t[:,:,2].max(1)>lo)&(t[:,:,2].min(1)<hi)]
 pts=[]
 for tri in t:
  p=[]
  for j,b in enumerate(tri):
   a=tri[j-1]
   if lo<=b[2]<=hi:p.append(b[:2])
   for h in (lo,hi):
    if min(a[2],b[2])<h<max(a[2],b[2]):
     p.append((a+(b-a)*(h-a[2])/(b[2]-a[2]))[:2])
  if p:pts.append(sh.MultiPoint(p).convex_hull)
 return sh.STRtree(pts)
bad=[]
for key,d in meta['doors'].items():
 if d['turn']:continue
 a=d['yaw']
 basis=np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])
 p=np.array(d['center'])-[0,0,1.062]
 x,y,_=(np.array(d['hinge'])-p)@basis
 t=np.concatenate([m for k,m in shell.items() if k.startswith(key.split('_')[0])])
 t=(t-p)@basis
 t=t[((t.min(1)[:,:2]<[1.82,.35])&(t.max(1)[:,:2]>[-.72,-1.32])).all(1)]
 r=d['width']/2
 # 1 mm contact tolerance along the stiles and bottom guide.
 parts=[('panel',.034,2.091,sh.box(-r+.001,-.032,r-.001,.032))]
 parts.append(('pull',.935,1.097,sh.box(-r+.02,-.044,-r+.084,.044)))
 for k in (-.43,.43):
  parts.append(('hanger',1.894,2.279,sh.box(k-.038,.026,k+.038,.063)))
  parts.append(('wheel',2.225,2.334,sh.box(k-.054,-.023,k+.054,.023)))
 for part,lo,hi,shape in parts:
  tree=band(t,lo,hi)
  for i in range(181):
   u=i/180
   pose=translate(rotate(shape,-d['turn']*u,origin=(x,y),use_radians=True),d['travel']*u)
   hits=tree.query(pose,predicate='intersects')
   if len(hits):
    print('collision',key,part,i,sh.bounds(tree.geometries[hits])[:3])
    bad.append((key,part))
    break
 print(key, 'positions 181', [v[0] for v in parts])
assert not bad,bad

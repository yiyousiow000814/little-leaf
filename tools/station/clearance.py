"""Inspect rendered triangles in the doorway, not only collision proxies."""
from pathlib import Path
import json, zlib, struct, io, math
import numpy as np
src=Path("game/station")
d=json.loads((src/"street.json").read_bytes())
chunks=[]
for bank in ['street','rooms']:
 b=io.BytesIO(zlib.decompress((src/(bank+'.bin')).read_bytes()[4:]))
 def n():return struct.unpack('<I',b.read(4))[0]
 for j in range(n()):
  name=b.read(n()).decode();nv,ni=n(),n()
  v=np.frombuffer(b.read(nv*12),'<f').reshape(-1,3)
  b.seek(nv*28,1)
  idx=np.frombuffer(b.read(ni*4),'<i').reshape(-1,3)
  if not name.startswith("kit_"):chunks.append((name,v,idx,v.min(0),v.max(0)))
def clip(t):
 pts=list(t)
 for axis,sign,limit in [(0,1,.34),(0,-1,.34),(2,1,end),(2,-1,1.94),(1,-1,-.11),(1,1,1.92)]:
  poly=[]
  for j,pt in enumerate(pts):
   v,u=pts[j-1],pt
   a,b=v[axis]*sign-limit,u[axis]*sign-limit
   if (a>0)!=(b>0):poly.append(v+(u-v)*(a/(a-b)))
   if b<=0:poly.append(u)
  if not poly:return False
  pts=poly
 return True
fails=[]
for p in d["spaces"]:
 a=p['yaw']; c,s=math.cos(a),math.sin(a)
 basis=np.array([[c,0,s],[0,1,0],[-s,0,c]])
 at=np.array([p['x'],p['y'],p['z']])
 offset=np.array([p['door'],0,p['depth']/2])
 door=at+basis@offset
 for name,v,idx,mi,ma in chunks:
  if (mi>door+[10,2,10]).any() or (ma<door-[10,6,10]).any():continue
  va=(v-door)@basis
  t=va[idx];lo=t.min(1);hi=t.max(1)
  end=1.82 if p['side_entry'] else p['approach']+.12
  hit=(lo[:,0]<.34)&(hi[:,0]>-.34)&(lo[:,2]<end)&(hi[:,2]>-1.94)&(lo[:,1]<1.92)&(hi[:,1]>.11)
  if not hit.any():continue
  if not any(clip(t1) for t1 in t[hit]):continue
  print(p["id"],name,hit.sum(),lo[hit].min(0).round(3),hi[hit].max(0).round(3))
  fails.append(p["id"])
print("Doorway conflicts",len(set(fails)))
assert not fails

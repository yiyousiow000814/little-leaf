"""Local rural pads outside the #740 town platform lists.

Keep horizontal positions and signatures. The surface normal for the already
parked vehicle and its marking comes solely from the new pad.
"""
import json,struct
from pathlib import Path
from collections import defaultdict
import numpy as np
from scipy.ndimage import map_coordinates

def align(height,dem):
 p=Path("game/terrain/crossings")
 dir=Path("game/terrain/power/solar")
 spans=json.loads((p/'index.json').read_bytes())["pages"]
 banks=defaultdict(dict)
 changes=defaultdict(list)
 def load(name):
  i,n=spans[name][:2]
  with (p/'pages.bin').open('rb') as f:
   f.seek(i)
   return json.loads(f.read(n))
 configs=[
   ('13_43',3461.63,11031.59,13.963,-.003,-.039,[(3462.17,11031.68),(3460.27,11035.82),(3458.36,11039.96),(3475.27,11032.69),(3473.37,11036.83),(3471.46,11040.97),(3469.56,11045.11),(3467.66,11049.24)]),
   ('55_21',14225.02,5518.18,257.91,.037,-.01,[(14222.25,5522.02),(14225.32,5518.65),(14225.71,5504.15),(14226.02,5508.69)])]
 for key,cx,cz,level,dx,dz,subset in configs:
  data=load(key)
  bays=[r for r in data["bayg"] if (r[0],r[2]) in subset]
  assert len(bays)==len(subset)
  def weight(x,z):
   dist=1e3
   for xx,_,zz,a,*_rest in bays:
    c,s=np.cos(a),np.sin(a)
    u=abs((x-xx)*c+(z-zz)*s)
    v=abs((z-zz)*c-(x-xx)*s)
    dist=min(dist,np.hypot(max(u-2.235,0),max(v-3.085,0)))
   t=np.clip((dist-1.22)/(4.5 if cx<4000 else 6.5),0.,1.)
   return 1-t*t*(3-2*t)
  def h(x,z):return level+(x-cx)*dx+(z-cz)*dz
  # Stay away from the neighbouring lanes, also keep the closest
  # lamp and booth foundations unchanged.
  points={}
  for xx in range(int(cx)-28,int(cx)+29):
   for zz in range(int(cz)-26,int(cz)+29):
    k=weight(xx,zz)
    if k<=0:continue
    old=height(xx,zz)
    final=h(xx,zz)*k+old*(1.-k)
    points[xx,zz]=final
    delta=final-map_coordinates(dem,[[(zz-3)/6.],[(xx-3)/6.]],order=1)[0]
    ix,tx=divmod(xx-3,768)
    iz,tz=divmod(zz-3,768)
    assert tx and tz
    banks[f"{ix}_{iz}.bin"][tz*769+tx]=delta
  # Only the bearing plane changes. Do not alter the geometry or original plan.
  for kind,items in data.items():
   for row in items:
    x,y,z,a=row[:4]
    k=weight(x,z)
    if k<=0:continue
    if kind.startswith(('bay','car','solcan')):
     if k<1:
      print('Edge',kind,row[:3],round(k,3))
      continue
     new_height=h(x,z)
     if kind.startswith('car'):new_height+=.014
    else:
     if kind in ('psign','lamp','giveway','booth','boom'):continue
     new_height=h(x,z)*k+(1-k)*height(x,z)
    changes[key].append([kind,x,z,round(new_height,5),dx,dz])
  print(key,len(points),len(changes[key]))
 with (dir/'pads.bin').open('wb') as f:
  for name,values in sorted(banks.items()):
   f.write(struct.pack('<16sI',name.encode(),len(values)))
   for idx,delta in sorted(values.items()):f.write(struct.pack('<If',idx,delta))
 (dir/'parking_rows.json').write_text(json.dumps(changes,separators=(',',':'))+'\n',encoding='utf8',newline='\n')
 return { (x,z):h for values in changes.values() for kind,x,z,h,_,_ in values if kind=="solcan"}

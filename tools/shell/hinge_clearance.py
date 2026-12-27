"""Full mesh sweep for trial homes. Requires numpy and python-fcl."""
import json, struct, zlib
from pathlib import Path
from math import sin, cos
import numpy as np
import fcl
root=Path(__file__).resolve().parents[2]/'game/shell'
meta=json.loads((root/'homes.json').read_bytes())
meshes={}
def chunk():
 _,b=struct.unpack('<II',fp.read(8))
 return zlib.decompress(fp.read(b))
with (root/'homes.bin').open('rb') as fp:
 chunk()
 for k,n in meta['groups']:
  meshes[k]=np.frombuffer(chunk(),'<f4').reshape(-1,3,3)[:,:,[0,2,1]]
  chunk();chunk()

def model(tris):
 b=fcl.BVHModel()
 n=len(tris)
 b.beginModel(n,n*3)
 b.addSubModel(np.ascontiguousarray(tris.reshape(-1,3),dtype=float),np.arange(n*3,dtype=np.int32).reshape(n,3))
 b.endModel()
 return fcl.CollisionObject(b)

def rotation(a):
 return np.array([[cos(a),-sin(a),0.],[sin(a),cos(a),0.],[0.,0.,1.]])

def check(paired):
 errors=[]
 doors=meta['doors']
 for key,d in doors.items():
  if bool('pair' in d)!=paired or not d['turn'] or paired and key.endswith('R'):continue
  keys=[key,key[:-1]+'R'] if paired else [key]
  center=np.array(d.get('focus',d['center']))
  t=np.concatenate([m for k,m in meshes.items() if k.startswith(key.split('_')[0]) and '_door' not in k and '_roller' not in k])-center
  t=t[((t.min(1)<1.38)&(t.max(1)>-1.38)).all(1)]
  fixed=model(t)
  pins=[np.array(doors[k]['hinge'])-center for k in keys]
  leaves=[model(meshes[k]-center-pin) for k,pin in zip(keys,pins)]
  for k,pin in zip(keys,pins):
   spec=doors[k]
   delta=rotation(-spec['yaw'])@(pin+center-spec['center'])
   assert abs(abs(delta[0])-spec['width']/2-.002)<1e-6
   assert abs(delta[1]+spec['depth']/2+.0075)<1e-6
  faults={}
  for i in range(361):
   for leaf,pin,k in zip(leaves,pins,keys):
    leaf.setTransform(fcl.Transform(rotation(-doors[k]['turn']*i/360),pin))
   pairs=[(k,o,fixed) for k,o in zip(keys,leaves)]
   if paired:pairs.append(('meeting',*leaves))
   for kind,a,b in pairs:
    res=fcl.CollisionResult()
    if fcl.collide(a,b,fcl.CollisionRequest(num_max_contacts=3,enable_contact=True),res):
     point=rotation(-d['yaw'])@res.contacts[0].pos
     faults.setdefault(kind,[]).append((i,point.round(4).tolist()))
  print(keys,361,{k:(len(v),v[0],v[-1]) for k,v in faults.items()},flush=True)
  errors.extend(faults.keys())
 assert not errors,errors

if __name__=='__main__':
 check(False)
 check(True)

"""Check the exact mesh footprint incl. mirrors and actual wheel contact, not just collision proxies."""
import os,sys
from pathlib import Path
rev=Path(os.environ['CAFE_OUT'])
import numpy as np, json, struct, zlib
sys.path.insert(0,'tools/shell')
m=json.loads(Path("game/shell/island.json").read_bytes())
with open("game/shell/island.bin","rb") as fp:
 def data():
  n,b=struct.unpack('<II',fp.read(8));return zlib.decompress(fp.read(b))
 h=np.frombuffer(data(),'<f4').reshape(613,739)
import shapely as sh
from survey import load
survey=load(Path('tools/world_map/data/world_data.tar.xz'))
from frontage import residential_survey,plan
def raw(layer):
 for f in survey[layer+'.geojson']['features']:yield f['properties'],sh.geometry.shape(f['geometry'])
features=residential_survey(raw)
buildings=sh.union_all([g.buffer(0) for _,g in features('房子')])
walk=plan(features,sh.MultiPoint([h['door'] for h in m['homes']]))[2]
# Compare against the same paved triangles used by the driving scene.
# For uncovered tyres bound both possible diagonals of each terrain cell.
from paved_surface import heights
def support(points):
 q=points-[5457,15711]
 i,j=np.floor(q).astype(int).T
 u,v=(q-np.floor(q)).T
 a,b,c,d=h[j,i],h[j,i+1],h[j+1,i+1],h[j+1,i]
 cross=np.stack([np.minimum(u,v),np.maximum(0.,u+v-1)])
 soil=a+(b-a)*u+(d-a)*v+(a+c-b-d)*cross
 return np.maximum(soil,heights(points)).ravel()
with open('game/shell/cars.bin','rb') as fp:
 shapes={}
 for key in json.loads(Path('game/shell/cars.json').read_bytes()):
  v=np.frombuffer(data(),'<f4').reshape(-1,3)
  n=np.frombuffer(data(),'<f4').reshape(-1,3)
  rgba=np.frombuffer(data(),'u1').reshape(-1,4)
  tri=np.frombuffer(data(),'<i4').reshape(-1,3)
  assert tri.min()>=0 and tri.max()<len(v) and len(v)==len(n)==len(rgba) and np.isfinite(v).all()
  assert abs(v[:,1].min())<.004,(key,v[:,1].min())
  shapes[key]=v
 assert not fp.read()
 envelopes=[];contacts=[];records=[];wheels=[]
 for i,(key,x,y,z,a,c) in enumerate(m["cars"]):
  v=shapes[key]
  r=v[:,::2]@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])+np.array([x,z])
  hull=sh.convex_hull(sh.multipoints(r))
  if key=='Harvest':
   print('pickup clearance from walk',hull.distance(walk))
   assert hull.disjoint(walk)
  tread=v[:,1]<.006
  ds=support(r[tread])-y
  # Each wheel must have at least one contact, including the actual
  # tyre mesh offset, regardless of the terrain cell diagonal.
  local=v[tread]
  gaps=local[:,1]-ds.reshape(2,-1)
  for sx in (-1,1):
   for sz in (-1,1):
    mask=(sx*local[:,0]>0)&(sz*local[:,2]>0)
    nearest=gaps[:,mask].min(axis=1)
    assert max(abs(nearest))<.012,(key,sx,sz,nearest)
    wheels.append(nearest)
  if np.max(abs(ds))>=.012:print("wheel contact",key,float(min(ds)),float(max(ds)))
  contacts.extend(ds)
  envelopes.append(hull)
  records.append([key,*np.ptp(v,axis=0).astype(float),min(ds),max(ds),hull.distance(buildings)])
 print('meshes',len(shapes),'placed',len(envelopes),'minimum distances', min(a.distance(b) for i,a in enumerate(envelopes) for b in envelopes[i+1:]), min(a.distance(buildings) for a in envelopes),'contact range',min(contacts),max(contacts))
 print('tyres',len(wheels),'signed gap range (mm)',np.min(wheels)*1000,np.max(wheels)*1000)
 assert max(map(abs,contacts))<.012
 assert len(set(c[0]for c in m["cars"]))==len(m["cars"])==45
 assert all(q.distance(buildings)>.7 for q in envelopes)
 assert all(q.distance(r)>2 for i,q in enumerate(envelopes)for r in envelopes[i+1:])
 (rev/'contacts.json').write_text(json.dumps(records))
 (rev/'actual.json').write_text(json.dumps({k:np.ptp(v,axis=0).astype(float).tolist() for k,v in shapes.items()}))

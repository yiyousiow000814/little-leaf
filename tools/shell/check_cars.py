"""Check the exact mesh footprint incl. mirrors and actual wheel contact, not just collision proxies."""
import os,sys
from pathlib import Path
rev=Path(os.environ['CAFE_OUT'])
import numpy as np, json, struct, zlib,math
sys.path.insert(0,'tools/shell')
from fleet_specs import specs
m=json.loads(Path("game/shell/island.json").read_bytes())
with open("game/shell/island.bin","rb") as fp:
 def data():
  n,b=struct.unpack('<II',fp.read(8));return zlib.decompress(fp.read(b))
 h=np.frombuffer(data(),'<f4').reshape(613,739);data();col=np.frombuffer(data(),'<f4').reshape(-1,3,3)
def ground(x,z):
 x-=5457;z-=15711
 i=int(x);j=int(z);u=x-i;v=z-j
 return float((h[j,i]*(1-u)+u*h[j,i+1])*(1-v)+(h[j+1,i]*(1-u)+u*h[j+1,i+1])*v)
from shapely.geometry import box,shape,Point
import shapely as sh
from shapely.affinity import rotate,translate
from survey import load
survey=load(Path('tools/world_map/data/world_data.tar.xz'))
from frontage import residential_survey
def raw(layer):
 for f in survey[layer+'.geojson']['features']:yield f['properties'],shape(f['geometry'])
buildings=sh.union_all([g.buffer(0) for _,g in residential_survey(raw)('房子')])
# The unloading bay is an independent triangulated surface. Measure the
# wheel contact height against those triangles, not the soil underneath.
with open("game/shell/island.bin","rb") as fp:
 for j in range(3):data()
 for group,size in m['groups']:
  xyz=data()
  if group=='DriveService':
   delivery=np.frombuffer(xyz,'<f4').reshape(-1,3,3).astype(float)
   break
  data();data()
dxy=delivery[:,:,[0,2]]
service=sh.union_all(sh.polygons(dxy))
def top(x,z):
 for tri in delivery[sh.covers(sh.polygons(dxy),Point(x,z))]:
  a,b,c=tri
  n=np.cross(b-a,c-a)
  if abs(n[1])>1.e-8:return a[1]-((x-a[0])*n[0]+(z-a[2])*n[2])/n[1]
 raise AssertionError(('no support',x,z))
foot=[]
for i,(key,x,y,z,a,c) in enumerate(m["cars"]):
 L,W,H,B,R=specs[key]
 ca,sa=math.cos(a),math.sin(a)
 diff=np.array([ground(x+u*ca-v*sa,z+u*sa+v*ca)-y for u in [-B/2,B/2] for v in [-W/2,W/2]])
 q=translate(rotate(box(-L/2,-W/2,L/2,W/2),a,(0,0),True),x,z)
 if q.distance(buildings)<.05 or max(abs(diff))>.081 or any(q.intersects(w) for w in foot):print(i, key,round(q.distance(buildings),2),diff.round(2))
 foot.append(q)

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
 import shapely as sh
 envelopes=[];contacts=[];records=[]
 for i,(key,x,y,z,a,c) in enumerate(m["cars"]):
  v=shapes[key]
  r=v[:,::2]@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])+np.array([x,z])
  hull=sh.convex_hull(sh.multipoints(r))
  pts=r[v[:,1]<.006]
  paved=any(math.hypot(u-x,v-z)<.02 for _,_,_,u,v,_,_ in m['parked'])
  if service.covers(Point(x,z)):
   ds=[top(*q)-y for q in pts]
   print('service mesh wheel contacts',len(ds),min(ds),max(ds))
  else:ds=[ground(*q)-y+(.049 if paved else 0) for q in pts]
  contacts.extend(ds)
  envelopes.append(hull)
  records.append([key,*np.ptp(v,axis=0).astype(float),min(ds),max(ds),hull.distance(buildings)])
 print('meshes',len(shapes),'placed',len(envelopes),'minimum distances', min(a.distance(b) for i,a in enumerate(envelopes) for b in envelopes[i+1:]), min(a.distance(buildings) for a in envelopes),'contact range',min(contacts),max(contacts))
 assert max(map(abs,contacts))<.012
 assert len(set(c[0]for c in m["cars"]))==len(m["cars"])==45
 assert all(q.distance(buildings)>.7 for q in envelopes)
 assert all(q.distance(r)>2 for i,q in enumerate(envelopes)for r in envelopes[i+1:])
 (rev/'contacts.json').write_text(json.dumps(records))
 (rev/'actual.json').write_text(json.dumps({k:np.ptp(v,axis=0).astype(float).tolist() for k,v in shapes.items()}))

import sys, json, zlib, struct, subprocess, numpy as np, shapely as sh
from pathlib import Path
from functools import lru_cache
from scipy.ndimage import map_coordinates
def get(name,path):
 return json.loads(subprocess.check_output(['git','show',f'47e367ad:docs/design/world/codex/{name}/地图/{path}']))
p=Path('game/terrain/atlas')
def chunk(f):
 _,n=struct.unpack('<II',f.read(8)); return zlib.decompress(f.read(n))
with (p/'full.bin').open('rb') as f:base=np.frombuffer(chunk(f),'<f4').reshape(2934,4668)
@lru_cache(None)
def lift(a,b):
 f=p/f'{a}_{b}.bin'
 if f.exists():
  with f.open('rb') as q:return np.frombuffer(chunk(q),'<f4').reshape(769,769)
 return np.zeros((769,769))
def sample(v):
 xy=np.array(v).reshape(-1,2)-3
 h=map_coordinates(base,(xy[:,::-1]/6).T,order=1)
 for a,b in np.unique((xy//768).astype(int),axis=0):
  m=((xy//768)==[a,b]).all(axis=1)
  h[m]+=map_coordinates(lift(a,b),(xy[m]-[a*768,b*768])[:,::-1].T,order=1)
 return h
targets={'渡口村':[11215,11216,11217,11218,11219],'雪山村庄':[2585,2301,4620,1969],'云端城市':[8256,8219],'旧城区':[3386],'沙漠绿洲':[5796],'西湾村':[11495]}
sites=[]
p0=Path('game/terrain/terraces')
p0.mkdir(exist_ok=True)
dirs={**{i:(-1,-.4) for i in range(11215,11220)},2585:(-1,0),2301:(-1,0),4620:(-1,.5),1969:(-1,0),8256:(0,1),8219:(-1,-1),3386:(1,0),5796:(-1,0),11495:(0,-1)}
for n,ids in targets.items():
 heights={i[0]:i[1] for i in get(n,'房子高度.json')['房子']}
 homes={i['properties']['id']:(sh.geometry.shape(i['geometry']),sh.Point(i['properties'].get('door',[-1,-1]))) for i in get(n,'房子.geojson')['features']}
 roads=[sh.geometry.shape(i['geometry']) for i in get(n,'路面.geojson')['features']]
 for id in ids:
  g,door=homes[id]
  h=heights[id]
  bounds=g.buffer(17)
  block=sh.union_all([i for i in roads+[v[0] for k,v in homes.items() if k!=id] if i.intersects(bounds)])
  sh.prepare(block)
  poly=sh.orient_polygons(g.minimum_rotated_rectangle)
  pts=np.array(poly.exterior.coords)
  for a,b in zip(pts,pts[1:]):
   v=b-a
   L=np.linalg.norm(v)
   u=v/L
   w=np.array([u[1],-u[0]])
   if sh.LineString([a,b]).distance(door)<1.:continue
   if w@dirs[id]<.88:continue
   q=(a+b)/2
   sites.append([id,q[0],h,q[1],*w])
   width=L-.08
   while width>1.8:
    test=sh.LineString([q-u*width/2,q+u*width/2])
    depth=min(5.8,test.distance(block)-.16)
    if depth>.68:break
    width-=.5
   depth=max(0,depth)
   xx=np.linspace(-width/2,width/2,9)
   d=sample(q+xx[:,None]*u+w*depth)
   print(id,round(width,2),round(depth,2),round(h-d.min(),2))
   sites[-1].extend([width,depth,float(min(d.min(),sample(q+xx[:,None]*u+w*.28).min()))])
assert len(sites)==14,len(sites)
(p0/'site.json').write_bytes(json.dumps(sites).encode())

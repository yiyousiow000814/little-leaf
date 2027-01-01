"""Repair hillside contamination of the buried road. Retain the path above it."""
from pathlib import Path
import struct,json,zlib
import numpy as np
from scipy.spatial import cKDTree
def read(p):return json.loads(p.read_bytes())
pave=Path('game/terrain/paving')
raw=(pave/'index.bin').read_bytes()
bores=read(Path('game/terrain/tunnels/bore.json'))
def nearby(k):
 route=np.array(bores[k])
 xy=route[:,:2]
 tree=cKDTree(xy)
 for id,(path,x,z,X,Z,start,size,total,n) in enumerate(struct.iter_unpack('<4sffffIIII',raw)):
  if (xy.max(0)<[x-20,z-20]).any() or (xy.min(0)>[X+20,Z+20]).any():continue
  with (pave/(path.rstrip(b'\0').decode()+'.bin')).open('rb') as fp:
   fp.seek(start); data=zlib.decompress(fp.read(size))
  v=np.frombuffer(data[:12*n],'<f4').reshape(-1,3)
  uv=np.frombuffer(data[12*n:20*n],'<f4').reshape(-1,2)
  dist,ix=tree.query(v[:,[0,2]])
  keep=(dist<route[0,3]+.3)&(ix>0)&(ix<len(xy)-1)
  if keep.any(): yield route,id,v,uv,keep,ix,dist

a,page,v,uv,m,ix,d=next(nearby(26))
assert page==413 and len(v)==25940
# Recover the cross section at each paving vertex from the centreline.
# Kerb and asphalt side quads have two points per x/z (top and toe).
tri=np.flatnonzero(m & (ix>=5)&(ix<=54)&(v[:,1]<a[ix,2]+8)&(uv[:,0]!=14))
side={}
for i in tri:
 if uv[i,0] in (0,9):
  key=tuple(v[i,[0,2]])
  side[key]=max(side.get(key,-1),v[i,1])
changes=[]
for i in tri:
 x,h,z=v[i]
 t=ix[i]
 seg=a[t-1:t+2]
 u=np.diff(seg[:,:2],axis=0)
 frac=np.clip(((np.array([x,z])-seg[:-1,:2])*u).sum(1)/(u*u).sum(1),0,1)
 j=np.linalg.norm(seg[:-1,:2]+u*frac[:,None]-[x,z],axis=1).argmin()
 y=seg[j,2]+frac[j]*(seg[j+1,2]-seg[j,2])
 kind=int(uv[i,0])
 y+={6:.12,0:.12,10:.023,16:-.006}.get(kind,0)
 if kind in (0,9):y+=h-side[(x,z)]
 if kind==16 and d[i]>6.22:y-=.136
 if h>y+.012:
  changes.append([int(i),round(float(y),5)])
print(len(changes),'repaired vertices')

# The cart path above the tunnel cut a hole in the asphalt and both
# pavements in the original 2D union. Restore the missing lower polygons.
import shapely as sh
entry=list(struct.iter_unpack('<4sffffIIII',raw))[page]
data=zlib.decompress((pave/'C2.bin').read_bytes()[entry[5]:])
faces=np.frombuffer(data[len(v)*20:],'<i4').reshape(-1,3)
road=a[34:50,:2]
axis=sh.LineString(road)
def top(kind):
 t=faces[(uv[faces[:,0],0]==kind)&m[faces].any(1)]
 return sh.union_all(sh.polygons(v[t][:,:,[0,2]]))
trail=top(14)
lanes=axis.buffer(6,cap_style='flat')
patch=[]
for kind,strip in [(3,lanes),(6,axis.buffer(9,cap_style='flat').difference(lanes))]:
 gap=strip.intersection(trail.buffer(.01)).difference(top(kind))
 for face in sh.get_parts(sh.constrained_delaunay_triangles(gap.segmentize(.66))):
  if face.area<.000001:continue
  for x,z in sh.get_coordinates(face)[:3]:
   height=np.interp(axis.project(sh.Point(x,z)),np.r_[0,np.linalg.norm(np.diff(road,axis=0),axis=1).cumsum()],a[34:50,2])
   patch.append([round(float(x),5),round(float(height+(.12 if kind==6 else 0)),5),round(float(z),5),kind])
# Close the vertical face between the 12 cm footway and the asphalt.
for edge in sh.get_parts(lanes.boundary.intersection(trail.buffer(.01))):
 points=sh.get_coordinates(edge.segmentize(.45))
 wall=[]
 for x,z in points:
  level=np.interp(axis.project(sh.Point(x,z)),np.r_[0,np.linalg.norm(np.diff(road,axis=0),axis=1).cumsum()],a[34:50,2])
  wall.append([[round(float(x),5),round(float(level+y),5),round(float(z),5),0] for y in (-.02,.12)])
 for (bottom,cap),(end,top_edge) in zip(wall,wall[1:]):
  patch.extend([bottom,cap,top_edge,top_edge,end,bottom])
print(len(patch)//3,'lower road triangles')

def block(fp):
 n,k=struct.unpack('<II',fp.read(8))
 return zlib.decompress(fp.read(k))
def street():
 for path in sorted(Path("game/town").glob('*/streets??.bin')):
  meta=read(path.with_name('streets.json'))
  with path.open('rb') as fp:
   for kind,_ in meta['streams'][int(path.stem[-2:])]:
    pos=fp.tell()
    v=np.frombuffer(block(fp),'<f4').reshape(-1,3,3)
    for _ in range(3):fp.seek(int.from_bytes(fp.read(8)[4:],'little'),1)
    if not len(v):continue
    low=v.min((0,1))[[0,2]];high=v.max((0,1))[[0,2]]
    for i in range(24,45):
     a=np.array(bores[i])
     if (a[:,:2].max(0)<low-12).any() or (a[:,:2].min(0)>high+12).any():continue
     m=v.mean(1)
     d,j=cKDTree(a[:,:2]).query(m[:,[0,2]])
     mask=(j>0)&(j<len(a)-1)&(d<a[0,3]+.6)&(abs(m[:,1]-a[j,2])<1.2)
     if mask.any():yield i,path.relative_to('game').as_posix(),kind,pos,v,mask

sections={}
for i,p,k,o,v,m in street():
 if k in ('Asphalt','Marking','Kerb','Sidewalk','SandRoad'):
  sections.setdefault(p,{})[str(o)]=int({'Asphalt':3,'Sidewalk':6,'Kerb':0,'Marking':10,'SandRoad':8}[k])
Path('game/terrain/tunnels/road.json').write_text(json.dumps([changes,sections,patch],separators=(',',':'))+'\n',encoding='utf8',newline='\n')

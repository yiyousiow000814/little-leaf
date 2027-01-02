from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
import struct,sys,csv,collections,json
sys.path.insert(0,'tools/country')
from places import read,ROOT
def base(q,x,z):
 atlas=ROOT/'terrain/atlas'
 with (atlas/'full.bin').open('rb') as f:dem=read(f).reshape(2934,4668)
 floor=map_coordinates(dem,((z-3)/6,(x-3)/6),order=1).astype(float)
 changes=collections.defaultdict(list)
 for name in ('rooms/soil','rooms/thresholds','rooms/crossing56','outland/grade','terraces/soil','rooms/sill_grade','places/station_grade','elder/soil','places/station_fill','places/oldcity_grade','places/star_ground','places/snow4626'):
  with (ROOT/'terrain'/(name+'.bin')).open('rb') as f:
   while tag:=f.read(16):
    count,=struct.unpack('<I',f.read(4))
    changes[tag.rstrip(b'\0').decode()].append(np.frombuffer(f.read(count*8),'<u4,<f4'))
 tiles=np.stack(((x-3)//768,(z-3)//768),axis=-1).astype(int)
 for i,j in np.unique(tiles,axis=0):
  key=f'{i}_{j}.bin'
  if not (atlas/key).exists():continue
  with (atlas/key).open('rb') as f:lift=read(f).copy()
  for block in changes.get(key,[]):lift[block['f0']]=block['f1']
  ids=np.where((tiles[:,0]==i)&(tiles[:,1]==j))[0]
  floor[ids]+=map_coordinates(lift.reshape(769,769),[z[ids]-3-j*768,x[ids]-3-i*768],order=1)
 return floor
def sample(q,pts):
 t=cKDTree(pts)
 road=np.memmap(q/'roads.dat',dtype='<f4',mode='r').reshape(-1,3)
 hits=collections.defaultdict(list)
 for slug,k,off,n in csv.reader((q/'roads.csv').open()):
  start=int(off)//12
  v=road[start:start+int(n)].reshape(-1,3,3)
  a=v[:,:,0];b=v[:,:,2]
  lo=np.array([a.min(),b.min()]);hi=np.array([a.max(),b.max()])
  idx=t.query_ball_point((lo+hi)*.5,(hi-lo).max()*.5+.01,p=np.inf)
  if not idx:continue
  xmin,xmax,zmin,zmax=a.min(1),a.max(1),b.min(1),b.max(1)
  for i in idx:
   x,z=pts[i]
   sel=(x>=xmin)&(x<=xmax)&(z>=zmin)&(z<=zmax)
   if not sel.any():continue
   w=v[sel].astype(float)
   o,p,r=w.transpose(1,0,2)
   normal=np.cross(r-o,p-o)
   good=abs(normal[:,1])>.75*np.linalg.norm(normal,axis=1)
   if not good.any():continue
   w=w[good]
   xz=w[:,:,[0,2]]
   A=np.stack((xz[:,1]-xz[:,0],xz[:,2]-xz[:,0]),axis=2)
   uv=np.einsum('kij,kj->ki',np.linalg.inv(A),pts[i]-xz[:,0])
   valid=(uv.min(1)>=-1.e-6)&(uv.sum(1)<=1.000001)
   y=w[:,0,1]+np.sum((w[:,1:,1]-w[:,0:1,1])*uv,axis=1)
   for h in y[valid]:hits[i].append((float(h),slug+'/'+k))
 return hits

def calculate(q,prefix='',out='height'):
 f=list(csv.reader((q/(prefix+'points.csv')).open(encoding='utf-8-sig')))[1:]
 pts=np.array([row[1:3]for row in f],dtype=float)
 heights=base(q,*pts.T)
 hits=sample(q,pts)
 summary=collections.Counter()
 with (q/(out+'.csv')).open('w',newline='') as fw,(q/(out+'all.json')).open('w') as fa:
  wr=csv.writer(fw,lineterminator='\n');wr.writerow(['id','x','y','z','source'])
  for i,(x,z) in enumerate(pts):
   hh=hits[i]
   upper=[e for e in hh if abs(e[0]-heights[i])<.87]
   if not upper and hh:
    l=min(hh,key=lambda e:abs(e[0]-heights[i]))
    upper=[e for e in hh if abs(e[0]-l[0])<.25]
   if upper:
    y,source=max(upper);summary['roads']+=1
   else:
    y=heights[i];source='terrain';summary['terrain']+=1
   if abs(y-heights[i])>.87:summary['high']+=1
   wr.writerow([f[i][0],x,round(y,4),z,source])
  json.dump([heights.tolist(),hits],fa)
 print(summary)
if __name__=='__main__':
 calculate(Path(sys.argv[1]),*sys.argv[2:])

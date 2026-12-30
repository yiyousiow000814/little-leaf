"""Independent check of legacy lampglass geometry. Run from repo root."""
from pathlib import Path
import json
import zlib,struct,numpy as np
from scipy.spatial import cKDTree
p=Path("game/terrain/places")
d=json.loads((p/'world_lamps.json').read_text("utf8"))
with (p/'lamp_meshes.bin').open('rb') as f:
 n,m=struct.unpack('<II',f.read(8));md=json.loads(f.read(n));blob=zlib.decompress(f.read())
g={};offset=0
for name,(na,nb,*_) in md.items():
 offset+=na*120
 g[name]=np.unique(np.frombuffer(blob,offset=offset,dtype='<f4',count=nb*9).reshape(-1,3),axis=0)
 offset+=nb*120
from scipy.spatial.transform import Rotation
with (p/'wear.bin').open('rb') as f:
 n,m=struct.unpack('<II',f.read(8));uploads=json.loads(f.read(n))[0];buf=zlib.decompress(f.read())
def old(folder):
 for j,stream in enumerate(json.loads((folder/'town_traffic.json').read_bytes())['streams']):
  with (folder/f'town_traffic{j:02}.bin').open('rb') as f:
   for key,_ in stream:
    at=f.tell()
    for i in range(4):
     n,m=struct.unpack('<II',f.read(8))
     if key in ('lampglass','LampWeakA','LampWeakB') and i==0:
      v=np.frombuffer(zlib.decompress(f.read(m)),dtype='<f4').reshape(-1,3).copy()
      for span in uploads.get(Path(f.name).relative_to("game").as_posix(),[]):
       if span[0]==at:
        _,_,ix,cnt,start,size=span[:6]
        v[3*ix:3*(ix+cnt)]=np.frombuffer(buf,'<f4',size*9,offset=start).reshape(-1,3)
      if folder.name=='onsen':
       v[np.linalg.norm(v[:,[0,2]]-[23071.5,7026.5],axis=1)<.48]+=[1.13,.18951,.47]
      yield v
     else:f.seek(m,1)
err=[];ok=0; peak=0.
for path in Path('game/town').glob('*/town_traffic.json'):
 slug=path.parent.name
 if slug=='sylvan':continue
 pts=np.concatenate(list(old(path.parent)))
 tree=cKDTree(pts)
 for r in d['old']:
  if slug!=r[6] or r[10] in d['missing'] or r[3]==1 or d['wear'].get(str(r[10]))=='out' or str(r[10]) in d['variants']:continue
  model=slug if slug in ['leaf','oasis','coast'] else 'glowlamp/云端城市' if r[3]==3 else 'gaslamp/旧城区' if r[3]==2 or slug in ['oldcity','crane'] else 'lamp/星川'
  a=r[4];c=np.cos(a);s=np.sin(a)
  dv=np.array(r[7:10])-r[0:3]-np.array([0,.19,0]);w=dv.copy();w[1]=0;le=np.linalg.norm(w)
  tilt=np.eye(3)
  if le>.071 and dv[1]>2 and (model.startswith(('lamp/','gaslamp/')) or model=='coast'):
   if model=='coast':c,s=w[0]/le,w[2]/le
   tilt=Rotation.from_rotvec(np.cross([0,1,0],w/le)*np.arctan2(le,dv[1])).as_matrix().T
  xyz=g[model]@np.array([[c,0,s],[0,1,0],[-s,0,c]])@tilt+r[7:10]
  if model=='coast' and le>.071:xyz-=tilt[1]*.007
  m=tree.query(xyz)[0].max()
  peak=max(peak,m)
  if m>.004:err.append((r[10],slug,round(m,3)))
  else:ok+=1
print('matched',ok,'over_4mm',len(err),'maximum_m',peak)
assert not err,err
assert ok>0

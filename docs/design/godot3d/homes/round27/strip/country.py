from pathlib import Path
import json,csv
base=Path("game/terrain/crossings")
a=json.loads(Path("game/terrain/places/world_lamps.json").read_bytes())
b=json.loads((base/"index.json").read_bytes())
data=(base/'pages.bin').read_bytes()
slots={}
for page,entry in b['pages'].items():
 o,l=entry[:2]
 for k,items in json.loads(data[o:o+l]).items():
  if k in ('lamp','lantern','gaslamp'):
   for r in items:
    key=(k,r[0],r[2])
    assert key not in slots
    slots[key]=(page,r)
active={(a['kinds'][r[3]],r[0],r[2]):r for r in a['old'] if r[6]=='outland'}
import struct,zlib,numpy as np
moved={('lamp',5314.95,9158.65):('lamp',5312.36,9160.79),('lamp',16285.14,12560.56):('lamp',16286.35,12558.97)}
assert len(active)==len(slots)==446 and {moved.get(k,k) for k in slots}==active.keys()
assert all(r[-1] in a['missing'] for r in active.values())
d=Path(__file__).parent
with (d/'country.csv').open('w',encoding='utf8',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['page','kind','old_x','old_z','world_x','world_z','id','state'])
 for k,(p,row) in sorted(slots.items()):
  target=moved.get(k,k)
  i=active[target][-1]
  w.writerow([p,*k,*target[1:],i,'held' if i in a['skip'] else 'world'])
raw=Path('game/terrain/places/lamp_meshes.bin').read_bytes()
n,size=struct.unpack_from('<II',raw)
index=json.loads(raw[8:8+n])
bank=zlib.decompress(raw[8+n:])
assert len(bank)==size
p=0
r=next(r for r in a['new'] if r[-1]==2403)
for k,(count,panes,*_) in index.items():
 if k=='glowlamp/云端城市':
  xyz=np.frombuffer(bank,'<f4',count*9,p).reshape(-1,3,3)*r[5]
  hit=xyz[(xyz[:,:,1].min(1)<1.93)&(xyz[:,:,1].max(1)>1.359)]
  radius=np.hypot(hit[:,:,0],hit[:,:,2]).max()
  print('2403',len(hit),radius,.24221-radius)
  assert radius<.24221
  break
 p+=120*(count+panes)
else:raise AssertionError('lamp template missing')

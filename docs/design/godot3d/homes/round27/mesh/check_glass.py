"""Match projected glass to moved triangle vertices before the small radial emission skin."""
from collections import defaultdict
import csv
import json
from pathlib import Path
import struct
import sys
import zlib

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

p=Path("game/terrain/places")
d=json.loads((p/'world_lamps.json').read_text("utf8"))
with (p/'lamp_meshes.bin').open('rb') as f:
    n,m=struct.unpack('<II',f.read(8))
    md=json.loads(f.read(n))
    blob=zlib.decompress(f.read())
    assert len(blob)==m
g={};offset=0
for name,(na,nb,*_) in md.items():
    offset+=na*120
    g[name]=np.unique(np.frombuffer(blob,offset=offset,dtype='<f4',count=nb*9).reshape(-1,3),axis=0)
    offset+=nb*120

by_id=defaultdict(list)
with Path(sys.argv[1]).open('rb') as f:
    while header:=f.read(8):
        id_,n=struct.unpack('<II',header)
        assert 0<n<10000 and 10000<id_<20000
        by_id[id_].append(np.frombuffer(f.read(n*36),dtype='<f4',count=n*9).reshape(-1,3))

shifts=json.loads((p/'lamp_shifts.json').read_bytes())
expected={item[2] for name,chunks in shifts.items() if "town_traffic" in name
          for _,batch in chunks.values() for item in batch if item[3]}
assert set(by_id)==expected, set(by_id)^expected

results=[]
registry={r[10]:r for r in d["old"]}
for number,parts in sorted(by_id.items()):
    r=registry[number]
    slug=r[6]
    if d["wear"].get(str(number))=="out":
        results.append([number,slug,"out",""])
        continue
    tree=cKDTree(np.concatenate(parts))
    # Test pane shape only. The city-specific paint on the frame is irrelevant.
    if slug in ('leaf','oasis','coast'):model=slug
    elif r[3]==3:model='glowlamp/云端城市'
    elif r[3]==2 or slug in ('oldcity','crane'):model='gaslamp/旧城区'
    else:model='lamp/星川'
    a=r[4];c=np.cos(a);s=np.sin(a)
    dv=np.array(r[7:10])-r[0:3]-np.array([0,.19,0]);w=dv.copy();w[1]=0;le=np.linalg.norm(w)
    tilt=np.eye(3)
    if le>.071 and dv[1]>2 and (model.startswith(('lamp/','gaslamp/')) or model=='coast'):
        if model=='coast':c,s=w[0]/le,w[2]/le
        tilt=Rotation.from_rotvec(np.cross([0,1,0],w/le)*np.arctan2(le,dv[1])).as_matrix().T
    xyz=g[model]@np.array([[c,0,s],[0,1,0],[-s,0,c]])@tilt+r[7:10]
    if model=='coast' and le>.071:xyz-=tilt[1]*.007
    m=tree.query(xyz)[0].max()
    results.append([number,slug,model,round(m,7)])
    if m>.004:print(r,'max',m)
with Path(__file__).with_name('glass.csv').open('w',encoding='utf-8-sig',newline='') as f:
    out=csv.writer(f)
    out.writerow(['编号','区','复用的灯罩','顶点最大误差米'])
    out.writerows(results)
errors=[r[-1] for r in results if r[-1]!='']
print('moved',len(results),'tested',len(errors),'max_m',max(errors),'over_4mm',sum(e>.004 for e in errors))
assert len(results)>0 and max(errors)<.004

"""Measure the 54 moved footings and both preview sets on streamed road faces."""
import sys
from pathlib import Path
import csv, json
import numpy as np

sys.path.insert(0,'docs/design/godot3d/homes/round26/clear')
import height

w=Path(sys.argv[1])
tab=json.loads(Path('game/terrain/places/world_lamps.json').read_bytes())
now={r[-1]:r for r in tab['new']+tab['old']}
changed=json.loads((w/'probeids.json').read_bytes())
targets=[int(r[0])for r in list(csv.reader((w/'targets.csv').open(encoding='utf8')))[1:]]
allids=sorted(set(changed+targets))
pts=np.array([[now[i][0],now[i][2]]for i in allids])
slabs=height.sample(w,pts)
with (w/'heights.csv').open('w',encoding='utf-8-sig',newline='')as f:
 g=csv.writer(f,lineterminator='\n');g.writerow('编号 地区 位置变化 X Y 海拔 实测海拔 误差 铺面来源'.split())
 for k,i in enumerate(allids):
  x,y,z=now[i][:3]
  v,source=max(slabs[k]);diff=round(y-v,6)
  if abs(diff)>.005:print('high',i,y,v,slabs[k])
  g.writerow([i,now[i][6],int(i in changed),x,z,y,round(v,6),diff,source])
print(len(changed),len(allids))
assert len(allids)==130 and len(changed)==54

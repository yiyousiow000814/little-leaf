from pathlib import Path
import csv
import json
import sys
import subprocess
import numpy as np

sys.path.insert(0,'docs/design/godot3d/homes/round26/clear')
import height

# Execute alongside the terrain exporter, never through the game scene.
folder=Path(sys.argv[1])
data=json.loads(Path('game/terrain/places/world_lamps.json').read_bytes())
styles=json.loads(Path('game/terrain/places/lamp_styles.json').read_bytes())
records={str(int(r[10])):r for r in data['new']+data['old']}
targets=list(csv.DictReader((folder/'targets.csv').open(encoding='utf8')))
assert {r['id'] for r in targets} == set(styles)
for zone in ('小叶镇','星川'):
    features=json.loads(subprocess.check_output(['git','-c','gc.auto=0','show',
        'b081c648:docs/design/world/codex/'+zone+'/地图/小物件.geojson']))['features']
    design={tuple(p['geometry']['coordinates'][:2]):p['properties'] for p in features if 'style' in p['properties']}
    for row in targets:
        if not row['style'].startswith(zone):continue
        uid=row['id']
        actual=records[uid]
        spec=design[float(row['map_x']),float(row['map_z'])]
        assert [spec['style'],spec['face']]==styles[uid]==[row['style'],float(row['face'])]
        assert actual[:3]==[float(row[k])for k in ('x','y','z')]
        assert int(uid) not in data['skip']
pts=np.array([[float(r['x']),float(r['z'])] for r in targets])
hits=height.sample(folder,pts)
with (folder/'heights.csv').open('w',encoding='utf8',newline='')as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow('id x z installed slab difference mesh'.split())
    for i,r in enumerate(targets):
        y,source=max(hits[i])
        delta=float(r['y'])-y
        out.writerow([r['id'],*pts[i],r['y'],round(y,7),round(delta,7),source])
        assert abs(delta)<.0001
print(len(targets),'verified')

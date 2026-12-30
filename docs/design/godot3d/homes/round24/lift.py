"""Compare the two lower glass lift footprints with the upper lobby.
Run from repository root with Shapely 2.x and the #740 commit in local Git.
"""
import json
import subprocess
from shapely.geometry import box, Polygon, LineString
from shapely.ops import unary_union

revision = '37e10e893787820e1b5db0454df545f44c68767a'
path = 'docs/design/world/codex/星川/房子设计/大房子/大房子.json'
data = json.loads(subprocess.check_output(['git','show',revision+':'+path]))
base, top = sorted([x for x in data if x['编号']==13307], key=lambda x:x['里面'][0]['地板高'])
bottom, lobby = base['里面'][0], top['里面'][0]
assert all(base['位置'][k]==top['位置'][k] for k in ('门面正中','往右','往屋里','一楼地板海拔'))
landing = box(*next(x['范围'] for x in lobby['房间'] if x['名']=='空中大堂'))
shafts = [x for x in bottom['房间'] if '上空中大堂' in x['名']]
assert len(shafts)==2
for m in lobby['墙']:
    if m['底']>2.15:continue
    panel = unary_union([Polygon(r[0],r[1:]).buffer(0) for b in m['块'] for r in b['形']])
    for s in shafts:
        shaft=box(*s['范围'])
        start,_,end,front=shaft.bounds
        print(s['名'], shaft.distance(landing), m['底'],m['顶'],
              panel.intersection(LineString([((start+end)/2,front),((start+end)/2,19)])).wkt,
              panel.intersection(box(start,front,end,19)).area)
print('upper transfer doors', [x for x in lobby['门'] if x['向']=='u' and abs(x['在']-18)<1])

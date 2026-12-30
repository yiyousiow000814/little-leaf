"""Do not count intermediate indoor levels as completed round trips."""
from pathlib import Path
import csv
import json
import sys
import numpy as np
import subprocess

source=json.loads(subprocess.check_output(["git","-c","gc.auto=0","show",
 "fcb84282:docs/design/world/codex/精灵森林/房子设计/房子/树屋.json"]))
trees={str(h["编号"]):h for h in source}
rows={}
output=Path(__file__).parent
for i,folder in enumerate(map(Path,sys.argv[1:])):
    spec={r['id']:r for r in json.loads((folder/'routes.json').read_bytes())}
    lines=(folder/'paths.jsonl').read_bytes().splitlines()
    with (folder/'walk.csv').open() as f:
        records=list(csv.DictReader(f))
    assert len(records)==len(lines)
    for row,line in zip(records,lines):
        slug,key,levels,detail,feet=json.loads(line)
        if key in rows:assert rows[key][1]['reason']=='stream_wait'
        house=trees[key]
        route=spec[key]
        assert slug==row['area']=='sylvan' and key==row['id']
        assert len(levels)==int(row['reached'])
        assert route['storeys']==int(row['storeys'])==len(house['里面'])
        if feet:
            feet=np.array(feet)
            assert len(feet)==int(row["steps"])+1
            assert np.linalg.norm(feet[0,[0,2]]-route['gates'][0][1][0])<.005
            assert np.linalg.norm(np.diff(feet[:,[0,2]],axis=0),axis=1).max()<.054
            if row['result']=='pass':
                assert len(levels)==route['storeys'] and row['stage']=='return' and not detail
                assert np.linalg.norm(feet[-1]-feet[0])<=.01
                assert np.abs(np.diff(feet[:,1])).max()<=.297
                actual=feet[levels,1]
                expected=np.array([l['底'] for l in house['里面']])+route['gates'][0][0][1]
                assert abs(actual-expected).max()<=.105
        rows[key]=[i,row,'out' in route]
assert len(rows)==24
with (output/'checks.csv').open('w',encoding='utf8',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['id','platform','storeys','reached','result','stage','reason','steps','metres',
                     'max_rise','start_x','start_z','end_x','end_z','end_h','retry'])
    for key in sorted(rows):
        index,r,external=rows[key]
        writer.writerow([key,int(external),*list(r.values())[2:-1],index])
good=[k for k,(_,r,ext) in rows.items() if r['result']=='pass']
print("return",good,"steps",sum(int(rows[k][1]['steps']) for k in good),
      "metres",round(sum(float(rows[k][1]['metres']) for k in good),3),
      "levels",sum(int(rows[k][1]['reached']) for k in good))
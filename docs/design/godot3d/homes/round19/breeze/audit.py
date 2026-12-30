"""Audit and archive the measured routes. No control over Godot or the walker."""
import csv
import hashlib
import json
from pathlib import Path
import sys
import numpy as np

folder=Path(sys.argv[1])
dest=Path(__file__).parent
routes=json.loads((folder/"routes.json").read_bytes())
with (dest.parent/"routes"/"checks.csv").open(encoding="utf-8-sig") as f:
    old={r["id"]:r for r in csv.DictReader(f) if r["area"]=="breeze" and r["result"]=="review"}
with (folder/"walk.csv").open(encoding="utf-8-sig") as f:
    records=list(csv.DictReader(f))
visits=[json.loads(line) for line in (folder/"paths.jsonl").read_bytes().splitlines()]
assert len(records)==len(routes)==len(visits)==len(old)==22
audit=[]
for r,row,visit in zip(routes,records,visits):
    slug,key,levels,detail,feet=visit
    tray=old[key]
    assert slug==row["area"]=="breeze" and key==r["id"]==row["id"]
    assert len(levels)==int(row["storeys"])==1 and row["result"]=="pass" and row["stage"]=="return" and not detail
    assert len(feet)==int(row["steps"])+1
    feet=np.asarray(feet)
    x,y,z,a,b,*_=r["gates"][0][0]
    assert max(abs(x-float(tray["door_x"])),abs(z-float(tray["door_z"])))<.003
    dx=feet[levels[0],0]-x
    dz=feet[levels[0],2]-z
    depth=dx*b-dz*a
    delta=np.diff(feet,axis=0)
    horizontal=np.linalg.norm(delta[:,[0,2]],axis=1).max()
    rise=np.abs(delta[:,1]).max()
    gap=np.linalg.norm(feet[-1]-feet[0])
    assert depth>2.34 and horizontal<.054 and rise<=.17 and gap<.01
    # Direction points cannot count as a visit to the stair. Check the
    # outbound footprint against the actual landing and successive treads.
    profiles={
        6966: [2.819-.159*i for i in range(8)],
        7222: [2.003,1.852,1.701],
        7279: [2.210,2.045,1.880,1.715],
        6378: [28.710-.165*i for i in range(11)],
        6740: [2.737-.167*i for i in range(5)],
        6696: [19.274+.169*i for i in range(5)]
    }
    profile=profiles[int(feet[0,0])]
    before=feet[:levels[0],1]
    for h in profile:
        match=np.flatnonzero(abs(before-h)<.002)
        assert len(match), (key,h)
        before=before[match[0]+1:]
    audit.append([key,r["use"],tray["start_x"],tray["start_z"],row["start_x"],row["start_z"],x,z,y,
                  *feet[levels[0]].round(4), round(depth,4),len(delta),row["metres"],round(gap,6),
                  round(horizontal,6),round(rise,6),row["result"]])
with (dest/"measurements.csv").open("w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f,lineterminator="\n")
    w.writerow("id,use,previous_x,previous_z,start_x,start_z,door_x,door_z,door_h,inside_x,inside_h,inside_z,depth,steps,metres,return_gap,max_step,max_rise,result".split(","))
    w.writerows(audit)
print("routes",hashlib.sha256((folder/"routes.json").read_bytes()).hexdigest())
print("Count steps metres gap xy rise",len(audit),sum(r[13] for r in audit),round(sum(float(r[14]) for r in audit),3),*[float(max(r[i] for r in audit)) for i in [15,16,17]])

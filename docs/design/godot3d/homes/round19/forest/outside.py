"""Replay the 24 original tests, supplying the outdoor deck stairs for split homes."""
from pathlib import Path
import json
import sys
import subprocess
import numpy as np

src,dst=map(Path,sys.argv[1:3])
data=json.loads(subprocess.check_output(["git","-c","gc.auto=0","show",
 "fcb84282:docs/design/world/codex/精灵森林/房子设计/房子/树屋.json"]))
trees={h["编号"]:h for h in data}
routes=[r for name in ["0058-star","0059-sylvan"] for r in json.loads((src/name/"routes.json").read_bytes()) if r["slug"]=="sylvan"]
assert len(routes)==24
for r in routes:
    h=trees[int(r["id"])]
    if "在" not in h["里面"][-1]:continue
    p=h["位置"]
    axes=np.asarray([p["往右"],p["往屋里"]])
    def xyz(uv,z):
        east,north=np.asarray(uv)@axes+p["门面正中"]
        return [east,float(z+p["一楼地板海拔"]),north]
    stair=h["外观"]["外面的楼梯"]
    steps=[]
    for u,v,angle,z in stair["级"]:
        steps.append(xyz([u,v],z))
        for landing in stair["平台"]:
            if landing["高"]==z:
                steps.extend(xyz(pt,z) for pt in landing["中线"][1:-1])
    room=h["里面"][-1]
    door=next(d for d in room["门"] if d["种"]=="平台门")
    a=np.deg2rad(door["朝"])
    axis=np.array([np.cos(a),np.sin(a)])
    r["out"]=[steps,xyz(door["中"]+axis*.54,room["底"]),xyz(door["中"]-axis*.73,room["底"])]
dst.mkdir(parents=True,exist_ok=True)
(dst/"routes.json").write_text(json.dumps(routes),encoding="utf8")

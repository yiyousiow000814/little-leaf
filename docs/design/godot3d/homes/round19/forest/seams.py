"""Independent confirmation of seam coverage in the stored patch and actual hits."""
import json
from pathlib import Path
import csv
import sys
import numpy as np
import shapely as sh
import subprocess

sys.path.insert(0,str(Path("tools/country").resolve()))
from forest_wells import SPEC, PLACES
from entry_audit import decode
here=Path(__file__).parent
data=json.loads(subprocess.check_output(["git","-c","gc.auto=0","show",SPEC]))
homes={h["编号"]:h for h in data}
rows=list(csv.DictReader((here/"landings.csv").open(encoding="utf8")))
layers=decode(PLACES/"sylvan_landings.bin",True)[1]
mesh=np.concatenate([p for _,ops in layers.values() for tag,p in ops if tag<0])
top=mesh[mesh[:,0,4]>.99]
for row in rows:
    h=homes[int(row["id"])]
    p=h["位置"]
    axes=np.array([p["往右"],p["往屋里"]])
    def world(local):return np.asarray(local)@axes+p["门面正中"]
    level=float(row["storey_height"])
    if level==6.4:
        q=h["外观"]["平台"]
        area=sh.Polygon(world(q["边"]),[world(r) for r in q["洞"]]).buffer(0)
        interior=area.buffer(-.12)
    else:
        q=next(x for x in h["外观"]["外面的楼梯"]["平台"] if x["高"]==level)
        interior=sh.LineString(world(q["中线"]))
        area=interior.buffer(.58,cap_style=2).buffer(.05)
    deck=top[abs(top[:,0,1]-(p["一楼地板海拔"]+level-.012))<.0001]
    union=sh.union_all(sh.polygons(deck[:,:,[0,2]])).buffer(0)
    assert union.buffer(.0001).covers(interior)
    assert (union.intersection(area).difference(area.buffer(-.012))).area<1.e-5
print("Verified panels",len(rows))
folder=Path(sys.argv[1])
paths={r[1]:r for r in (json.loads(line) for line in (folder/"paths.jsonl").read_bytes().splitlines())}
visits=[]
for name,x,y,z in [("125",2943.931,98.08,3720.965),("136",3172.397,100.28,3646.546)]:
    feet=np.array(paths[name][-1])
    spot=feet[np.argmin(np.linalg.norm(feet[:,[0,2]]-[x,z],axis=1))]
    assert np.linalg.norm(spot-[x,y-.012,z])<.001
    visits.append([name,x,z,y,*spot.round(6),*feet[-1].round(6)])
with (here/"footfalls.csv").open("w",encoding="utf8",newline="") as f:
    writer=csv.writer(f,lineterminator="\n")
    writer.writerow(["id","gap_x","gap_z","deck_height","hit_x","hit_y","hit_z","end_x","end_y","end_z"])
    writer.writerows(visits)
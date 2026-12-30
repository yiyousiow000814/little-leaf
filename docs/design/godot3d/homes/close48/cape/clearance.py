"""Compare engine footprints to the exact #740 street polygons."""
from pathlib import Path
import csv
import json
import math
import subprocess
import shapely as sh
from shapely.affinity import affine_transform

HERE = Path(__file__).resolve().parent
SOURCE = "f26bba94:docs/design/world/codex/城外/格子/C6/路面.geojson"
NAMES = {("12183","0"):"bench_1", ("12183","1"):"bench_2",
         ("12186","0"):"rack", ("12186","1"):"bike", ("2021","0"):"crate"}


def main():
    source = json.loads(subprocess.check_output(["git","-c","gc.auto=0","show",SOURCE]))
    roads = [(f["properties"]["material"],sh.geometry.shape(f["geometry"]).buffer(0))
             for f in source["features"]]
    homes = json.loads(Path("game/terrain/cape/index.json").read_bytes())["anchors"]
    with (HERE/"clearance.csv").open("w",encoding="utf-8",newline="") as out:
        table = csv.writer(out,lineterminator="\n")
        table.writerow(["id","part","material","distance_m","overlap_m2"])
        with (HERE/"items.csv").open(encoding="utf-8") as f:
            for obj in csv.DictReader(f):
                key = obj["id"]
                name = NAMES.get((key,obj["part"]))
                if not name:continue
                x,_,z,_,_,a = homes[key][:6]
                c,s = math.cos(a),math.sin(a)
                bbox = sh.box(*(float(obj[k]) for k in ["local_left","local_back","local_right","local_front"]))
                shape = affine_transform(bbox,[c,-s,s,c,x,z])
                for kind,geometry in roads:
                    gap = shape.distance(geometry)
                    if gap>4:continue
                    area = shape.intersection(geometry).area
                    if name in ("bike","crate") or kind=="柏油":assert area==0
                    table.writerow([key,name,kind,round(gap,4),round(area,4)])

if __name__=="__main__":
    main()

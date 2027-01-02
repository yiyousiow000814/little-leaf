"""Build an ordered, deduplicated list of door probes for the two #740 lists."""
from pathlib import Path
import csv
import json
import math
import subprocess
import sys


def prepare(folder, revision):
    def design(name):
        return subprocess.check_output(["git","show",revision+":docs/design/world/codex/"+name])

    def sheet(name):
        return list(csv.reader(design("共用/"+name+".csv").decode("utf-8-sig").splitlines()))[1:]

    doors=json.loads((folder/"axes.json").read_bytes())
    move={(a,k):row for a,k,*row in sheet("往后退的住家")}
    steps={(a,k):row for a,k,*row in sheet("台阶压到人行道的房子")}
    todo=move.keys() | steps.keys()
    records=[]
    for area in sorted({a for a,k in todo}):
        data=json.loads(design(area+"/地图/房子.geojson"))
        houses={str(t["properties"]["id"]): t["properties"] for t in data["features"]}
        heights={str(row[0]):float(row[1]) for row in json.loads(design(area+"/地图/房子高度.json"))["房子"]}
        for a,k in sorted(todo):
            if area!=a:
                continue
            place=houses.get(k,{})
            point=place.get("door")
            grade=heights.get(k)
            offset=steps.get((a,k))
            target=round(grade-float(offset[-2]),3) if offset and grade is not None else None
            candidates=doors.get(k,[])
            def gap(row):
                return math.dist(row[1:3],point) if point else 0.
            best=min(candidates,key=gap) if candidates else None
            records.append([area,k,(a,k) in move,offset is not None,place.get("use",""),
                            round(gap(best),4) if best and point else None,target,best])
    assert len(records)==4141 and len(move)==138 and len(steps)==4004
    records.sort(key=lambda row:(row[0],int(row[7][1]//65),row[7][2]) if row[7] else (row[0],0,0))
    (folder/"queue.json").write_bytes(json.dumps(records,ensure_ascii=False).encode())
    print(len(records),sum(row[7] is None for row in records))


if __name__=="__main__":
    prepare(Path(sys.argv[1]),sys.argv[2])

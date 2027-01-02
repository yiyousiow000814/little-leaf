"""Reconcile observed round trips against both prior inventories, separately."""
import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / name).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write(name, rows):
    with (ROOT / name).open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def reconcile():
    walks = {}
    for section in ("forest","cherry","coast","maple","old"):
        source = section+"/walk.csv"
        for row in read(source):
            if row["result"]!="pass":
                continue
            assert row["stage"]=="return" and int(row["steps"])>0
            assert int(row["reached"])==int(row["storeys"])>0
            assert float(row["max_rise"])<=.2971
            assert math.hypot(float(row["start_x"])-float(row["end_x"]),
                              float(row["start_z"])-float(row["end_z"]))<.011
            k=row["area"],row["id"]
            assert k not in walks
            walks[k]=dict(row,proof=source)
    main=read("../round23/remaining.csv")
    left, added=[],[]
    for r in main:
        key=r["area"],r["id"]
        if key in walks:
            added.append(walks[key])
        else:
            r["latest"]="../round23/"+r["latest"]
            assert (ROOT/r["latest"]).is_file()
            left.append(r)
    assert len(added)==3 and len(left)==26
    write("remaining.csv",left)
    write("added.csv",added)
    review=read("../round23/rooms/review.csv")
    source=read("../round23/ledger.csv")
    checks={(x["地区"],x["编号"]):x for x in review}
    trips=[]
    for x in source:
        key=x["地区"],x["编号"]
        x["本轮结论"]=x["本次"]
        if x["本次"]!="未测":
            continue
        x["本轮结论"]=checks[key]["本次核查"]
        if key in walks:
            trips.append(walks[key])
            x["本轮结论"]="通过"
            x["复核说明"]=walks[key]["proof"]
        elif x["编号"] in ["13306","13363","2234","57","1330702"]:
            x["本轮结论"]="待补图"
            x["复核说明"]={"13306":"below/README.md","13363":"below/README.md",
                "2234":"old/README.md","57":"station/README.md","1330702":"lift.md"}[x["编号"]]
        elif x["本轮结论"]=="需外梯":
            rows=[r for r in read("towers/walk.csv") if r["id"]==x["编号"]]
            assert rows
            x["本轮结论"]="外梯往返" if all(r["result"]=="pass" for r in rows) else "外梯未全通"
            x["复核说明"]="towers/README.md"
    assert len(trips)==9 and len(source)==306
    write("rooms.csv",trips)
    write("ledger.csv",source)
    from collections import Counter
    print("house routes",6734-len(left),"remaining",len(left))
    print("separate design list",Counter(x["本轮结论"] for x in source))


if __name__=="__main__":
    reconcile()

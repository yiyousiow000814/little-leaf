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
    for area in "bay cloud country kasa oasis rooms snow sylvan village".split():
        source=area+"/walk.csv"
        for r in read(source):
            k = r["area"], r["id"]
            assert k not in walks
            if r["result"]=="pass":
                assert r["stage"]=="return" and int(r["steps"])>0
                assert int(r["reached"])==int(r["storeys"])>0
                assert float(r["max_rise"])<=.2971
                assert math.hypot(float(r["start_x"])-float(r["end_x"]),float(r["start_z"])-float(r["end_z"]))<.011
            walks[k]=dict(r,proof=source)
    for source in ("cloud/before-walk.csv","village/sandpost.csv"):
        for r in read(source):
            walks.setdefault((r["area"],r["id"]),dict(r,proof=source))
    cases=read("../round22/remaining.csv")
    added, pending = [], []
    for item in cases:
        k=item["area"],item["id"]
        if k not in walks:
            assert k in [("crane","213"),("sylvan","125"),("star","184")]
            source={"crane":"crane","sylvan":"forest","star":"starinside"}[k[0]]
            pending.append(dict(item,latest="../round22/"+source+"/README.md"))
        elif walks[k]["result"]=="pass":
            added.append(walks[k])
        else:
            pending.append(dict(item,latest=walks[k]["proof"].split("/")[0]+"/README.md"))
    assert len(pending)+len(added)==len(cases)==64
    assert all((ROOT/x["latest"]).is_file() for x in pending)
    write("added.csv",added)
    write("remaining.csv",pending)
    ledger=read("../round22/ledger.csv")
    review={(r["地区"],r["编号"]):r for r in read("rooms/review.csv")}
    assert len(review)==57
    for row in ledger:
        k=row["地区"],row["编号"]
        row["本次"]=row["现状"]
        row["复核说明"]=""
        if row["现状"]=="未测":
            row["复核说明"]=review[k]["说明"]
            if k in walks and walks[k]["result"]=="pass":
                row["本次"]="通过"
                row["复核说明"]=walks[k]["proof"]
    from collections import Counter
    write("ledger.csv",ledger)
    print("new",len(added),"passed",6670+len(added),"pending",len(pending))
    print("ledger",Counter(x["本次"] for x in ledger))


if __name__=="__main__":
    reconcile()

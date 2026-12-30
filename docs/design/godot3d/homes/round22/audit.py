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
    keys = {}
    for area in "cherry crane dock forest leaf old outland rooms star starinside".split():
        path = area+"/walk.csv"
        for r in read(path):
            if r["result"] != "pass":
                continue
            assert r["stage"] == "return" and int(r["steps"]) > 0
            assert 0 < int(r["reached"]) == int(r["storeys"])
            assert float(r["max_rise"]) <= .2971
            assert math.hypot(float(r["end_x"])-float(r["start_x"]),
                              float(r["end_z"])-float(r["start_z"])) < .011
            k = r["area"], r["id"]
            assert k not in keys
            keys[k] = dict(r, proof=path)
    cases = read("../round20/locations.csv")
    pending, passed, sea = [], [], []
    for item in cases:
        k = item["area"], item["id"]
        if k == ("outland", "13566"):
            k = "cherry", "13566"
        if k in keys:
            passed.append(dict(previous_area=item["area"], **keys[k]))
        elif k[0]=="outland" and 16707<=int(k[1])<=16711:
            sea.append(item)
        else:
            pending.append(item)
    assert len(cases)==len(pending)+len(passed)+len(sea)==111
    assert len(sea)==5
    write("added.csv",passed)
    write("remaining.csv",pending)
    write("boat.csv",sea)
    ledger = read("../round20/ledger.csv")
    for item in ledger:
        k = item["地区"], item["编号"]
        item["上轮"] = item.pop("本轮")
        item["现状"] = item["上轮"]
        item["复测"] = ""
        if k in keys:
            item["现状"] = "通过"
            item["复测"] = keys[k]["proof"]
        if k == ("outland","13567"):
            item["现状"] = "城外副本撤下"
            item["复测"] = "outland/fixtures.csv"
    write("ledger.csv",ledger)
    from collections import Counter
    print("routes",len(passed),len(pending),len(sea),Counter(x["previous_reason"] for x in pending))
    print("design",Counter(x["现状"] for x in ledger))
    print("newly tested",sum(x["现状"]=="通过" and x["上轮"]!="通过" for x in ledger))


if __name__ == "__main__":
    reconcile()

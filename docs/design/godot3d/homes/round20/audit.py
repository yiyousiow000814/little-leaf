"""Combine disjoint route ledgers. A pass is by complete real walk, not a collision-free marker."""
from pathlib import Path
from collections import Counter
import json
import math
import csv

root = Path(__file__).resolve().parent


def read(path):
    with (root/path).open(encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def write(name, rows):
    with (root/name).open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def key(r):
    return r["area"], r["id"]


def verified(r):
    if r["result"] != "pass":
        return False
    assert r["stage"] == "return"
    assert int(r["storeys"]) == int(r["reached"]) > 0
    assert int(r["steps"]) > 0 and float(r["max_rise"]) <= .2971
    assert math.hypot(float(r["end_x"])-float(r["start_x"]),
                      float(r["end_z"])-float(r["start_z"])) <= .011
    assert r.get("verified", "1") == "1"
    return True


def reconcile():
    original = read("../round19/confirm/pending.csv")
    pending = {key(v):v for v in original}
    assert len(pending) == len(original) == 198
    passed = {}
    for path in ("../round19/grade/outland/followup/street-walk.csv", "../round19/leaf14/checks.csv",
                 "../round19/maple/checks.csv", "../round19/cranewalk/walk.csv", "../round19/inside/walk.csv",
                 "../round19/snow2218/checks.csv", "star20/walk.csv", "star20aisles/walk.csv",
                 "Forest20/walk.csv", "Test20/walk.csv", "Alt20/walk.csv", "City20/walk.csv", "Ways21/walk.csv", "ped/shops/walk.csv",
                 "approach/walk.csv", "../round21/villages/walk.csv", "../round21/villages/extra/walk.csv"):
        for r in read(path):
            if not verified(r):
                continue
            ident = key(r)
            if "followup" in path:
                ident = ("outland", r["id"])
            if ident not in pending:
                continue  # e.g. 17363 is a neighbouring regression control
            assert pending[ident]["storeys"] == r["storeys"]
            passed.setdefault(ident, dict(source_area=ident[0], id=ident[1], loaded_area=r["area"],
                storeys=r["storeys"], metres=r["metres"], steps=r["steps"],
                start_x=r["start_x"], start_z=r["start_z"], max_rise=r["max_rise"], proof=path))
    write("passed.csv", sorted(passed.values(), key=lambda x:(x["source_area"],x["id"])))
    rest = [v for v in original if key(v) not in passed]
    write("pending.csv", rest)
    cases = json.loads((root/"../round19/confirm/routes.json").read_bytes())
    sites = {(c["slug"], c["id"]):c for c in cases}
    locations = []
    for item in rest:
        door, starts = sites[key(item)]["gates"][0][:2]
        locations.append(dict(area=item["area"], id=item["id"], use=item["use"],
                              door_x=door[0], door_z=door[2], door_y=door[1],
                              street_x=starts[0][0], street_z=starts[0][1],
                              previous_stage=item["stage"], previous_reason=item["reason"]))
    write("locations.csv", locations)
    print("198:",len(passed), len(rest), Counter(v["source_area"] for v in passed.values()))
    print("unresolved:",Counter(v["reason"] for v in rest))

    ledger = read("../round19/matching2/quay/ledger.csv")
    account = {(r["地区"],r["编号"]):r for r in ledger}
    assert len(account) == len(ledger) == 306
    for r in ledger:
        r["本轮"] = r["结果"]
        r["新证据"] = ""
    for path in ("../round19/public3/walk.csv", "../round19/public4/walk.csv",
                 "../round19/maple_halls/checks.csv", "../round19/portal/current.csv",
                 "../round19/grade/outland/open/walk.csv", "Match20/walk.csv", "../round21/maple/walk.csv"):
        for update in read(path):
            if not verified(update):
                continue
            r = account[key(update)]
            if r["本轮"] != "通过":
                r.update(本轮="通过", 新证据=path)
    for site in read("../round19/grade/outland/open/sites.csv"):
        if site["result"] == "animal_shelter":
            r = account["outland",site["id"]]
            assert r["本轮"] == "待查"
            r.update(本轮="动物小屋", 新证据="../round19/grade/outland/open/sites.csv")
    write("ledger.csv", ledger)
    print("306:", Counter(v["本轮"] for v in ledger))
    print([(r["地区"],r["编号"]) for r in ledger if r["本轮"]=="待查"])


if __name__ == "__main__":
    reconcile()

"""Export active-service wall-time curves. Never pool with the fixed fixture."""
import argparse
import csv
from itertools import accumulate
import json
import math
from pathlib import Path
import statistics

from geometry_budget import inventory, check_migrated, check_resident, check_routes

LIMITS = (14170, 16670, 33330, 50000, 100000)
TEXTURE = "sheets_native_planes_"
POPULATIONS = {"WLM": (4, 2), "WM": (22, 30), "W104M": (74, 30)}


def distribution(us):
    if not us or any(type(v) is not int or v <= 0 for v in us):
        raise ValueError("Missing or invalid complete frame")
    ordered = sorted(us)
    count = len(us)
    summary = dict(frames=count, elapsed_s=sum(us)/1e6, fps=1e6/statistics.mean(us),
                   max_ms=max(us)/1000, worst_frame=us.index(max(us))+1)
    for p in (50, 95, 99, 99.9):
        summary[f"p{p}_ms"] = ordered[math.ceil(p*count/100)-1]/1000
    for divisor in (100, 1000):
        tail = ordered[-math.ceil(count/divisor):]
        summary[f"low_{100/divisor:g}_fps"] = 1e6/statistics.mean(tail)
    for limit in LIMITS:
        summary[f"over_{limit}_us"] = sum(t > limit for t in ordered)
    longest = current = end = 0
    for i, t in enumerate(us, 1):
        current = current+t if t*60 > 1000000 else 0
        if current > longest:
            longest, end = current, i
    summary.update(longest_below_60_s=longest/1e6, streak_end_frame=end)
    return summary


def curve(us):
    times = [0, *accumulate(us)]
    start = 0
    for i, t in enumerate(us, 1):
        while times[start+1] <= times[i]-1000000 and start+1 < i:
            start += 1
        yield (i, times[i]/1e6, t/1000, 1e6/t, (i-start)*1e6/(times[i]-times[start]))


def validate(d):
    receipt = d["supervision"]
    scene = receipt["scenario"]
    staff, guests = POPULATIONS[scene.removeprefix(TEXTURE)]
    rows = d["data"]
    n = len(rows)
    phases = receipt["phases"]
    if (not receipt["run_id"] or "/native-" not in receipt["source"]
            or [p[0] for p in phases] != ["preparation", "warmup", "active-service", "finished"]
            or phases[-1][2]-phases[-2][2] != n or d["live_frames"] != n
            or d["size"] != "(1360, 880)" or d.get("captures") or d.get("isolated") or "route_replay" in d
            or d["errors"] or receipt["hidden"] or d["info"][1] or d["info"][3]
            or d["active_setup"]["staff"] != staff or d["active_setup"]["guests"] != guests):
        raise ValueError("Incomplete service run")
    for key in ("before","after"):
        state = d[key]
        if (not state["open"] or state["paused"] or not state["writes_suppressed"]
                or not state["visible"] or state["cap"] or state["vsync"]):
            raise ValueError("Unmatched runtime")
    duration = sum(row[0] for row in rows)
    if duration < 300000000 or duration-rows[-1][0] >= 300000000:
        raise ValueError("Expected first complete frame across five minutes")
    if abs((phases[-1][1]-phases[-2][1])*1e6-duration)>1000000:
        raise ValueError("Phase clock disagreement")
    samples = iter(d["service_samples"])
    elapsed = next_sample = 0
    for i,(row,tick,scope) in enumerate(zip(rows,d["ticks"],d["exclusive_us"],strict=True)):
        if (tick[0] != i+d["ticks"][0][0] or tick[3] != staff
                or min(row[0],row[5],row[6]) <= 0 or len(scope) != len(d["exclusive_names"])
                or any(v < 0 for v in scope) or (i and tick[1] < d["ticks"][i-1][1])):
            raise ValueError(f"Invalid sample at {i+1}")
        elapsed += row[0]
        if elapsed >= next_sample:
            sample = next(samples, None)
            if (not sample or sample[:3] != [i, elapsed, tick[1]]
                    or len(sample[4]) != tick[2] or len({g[0] for g in sample[4]}) != tick[2]
                    or sum(inventory(sample[5]).values()) != staff):
                raise ValueError(f"Unmatched service state at {i+1}")
            next_sample = elapsed+250000
    if next(samples, None) is not None or d["ticks"][-1][1] <= d["ticks"][0][1]:
        raise ValueError("Extra service states or stationary clock")
    if "navigation" in d:
        check_routes(d["navigation"])
    if scene.startswith(TEXTURE):
        check_resident(d, settled=False)
        sheets = d["sheets"]
        if (not sheets["traffic"] or not sheets["items"] or not sheets["rings"]
                or not (sheets["actors"] or (sheets["poses"] and sheets["pose_layers"]))
                or set(inventory(sheets["stations"])) != {"stove","sink","beverage"}):
            raise ValueError("Missing sprite family")
        for key in ("legacy","fallbacks"):
            for identity in inventory(sheets[key]):
                if identity.removeprefix("item/").split("/")[0] in {"stove","sink","beverage"}:
                    raise ValueError("Migrated station fallback")
    elif "sheets" in d:
        raise ValueError("Unexpected texture arm")


def summarize(d):
    us = [row[0] for row in d["data"]]
    result = distribution(us)
    ticks = d["ticks"]
    samples = d["service_samples"]
    phases = {g[1] for s in samples for g in s[4]}
    actions = {action for s in samples for action in s[5]}
    served = d["after"]["served"]-d["before"]["served"]
    first = {g[0] for g in samples[0][4]}
    arrivals = len({g[0] for s in samples for g in s[4]}-first)
    stages = dict(order="taking_order" in actions, cook="cooking" in actions,
                  serve=bool({"serving","placing_plate"} & actions), eat="eating" in phases,
                  payment=served>0 and ("taking_payment" in actions or "paying" in phases),
                  clean=bool({"washing","wiping","collecting"} & actions), turnover=arrivals>0)
    result.update(served=served,new_guests=arrivals,activity=stages,actions=sorted(actions),
                  phases=sorted(phases), actor_range=[f(t[2]+t[3] for t in ticks) for f in (min,max)],
                  unfocused=sum(not t[4] for t in ticks),simulation_s=ticks[-1][1]-d["before"]["clock"],
                  calls=statistics.mean(row[5] for row in d["data"]),
                  primitives=statistics.mean(row[6] for row in d["data"]),
                  scope_ms={key:statistics.mean(col)/1000 for key,col in
                            zip(d["exclusive_names"],zip(*d["exclusive_us"]),strict=True)})
    if "sheets" in d:
        result["dispatch_ms"] = d["frame_dispatch_us"]/len(us)/1000
        result["inventory"] = d["sheets"]
    return result


def export(root, output):
    combined = {}
    output.mkdir()
    seen = set()
    common = None
    for name in POPULATIONS:
        for prefix in ("",TEXTURE):
            key = prefix+name
            path = root/key
            d = json.loads((path/"result.json").read_bytes())
            validate(d)
            receipt = d["supervision"]
            if (receipt["scenario"] != key or receipt["run_id"] in seen or any(path.glob("*.png"))
                    or "ERROR:" in (path/"engine.log").read_text()):
                raise ValueError("Duplicate, captured or failed run")
            seen.add(receipt["run_id"])
            signature = [receipt["source"],d["adapter"],d["driver"],d["display"],d["engine"],"navigation" in d]
            if common is not None and signature != common:
                raise ValueError("Unmatched stage or device")
            common = signature
            combined[key] = summarize(d)
            us = [row[0] for row in d["data"]]
            with (output/(key+".csv")).open("w",newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["frame","elapsed_s","ms","fps","rolling_1s_fps","tick",
                                 "simulation_s","guests","staff","focused","calls","primitives",
                                 *[label+"_us" for label in d["exclusive_names"]]])
                for i,item in enumerate(curve(us)):
                    writer.writerow([*item,*d["ticks"][i],*d["data"][i][5:7],*d["exclusive_us"][i]])
    (output/"summary.json").write_text(json.dumps(combined,indent=2)+"\n")
    for row in combined.values():
        if "inventory" in row:
            check_migrated(row["inventory"])
    if any(not all(row["activity"].values()) or row["unfocused"] for row in combined.values()):
        raise ValueError("Check turnover, activity or focus before using the diagnostic curves")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    export(args.root,args.output)

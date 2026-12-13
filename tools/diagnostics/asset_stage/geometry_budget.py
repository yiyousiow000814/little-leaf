"""Cost ceilings for independently accepted, complete sprite fixtures only."""
from hashlib import sha256
import json
import math
from statistics import mean


def count(value, minimum=0):
    if type(value) is not int or value < minimum:
        raise ValueError("Invalid renderer counter")
    return value


def inventory(values):
    if not isinstance(values, dict) or any(not isinstance(k, str) or not k.strip() for k in values):
        raise ValueError("Missing asset identity")
    return {key: count(v, 1) for key, v in values.items()}


def check_migrated(sheet):
    for table in ("legacy", "fallbacks"):
        for key in inventory(sheet[table]):
            if (key.removeprefix("item/").split("/")[0] in {"stove","sink","beverage"}
                    or key.startswith(("head/view/0/","head/view/3/",'rig/["head",'))
                    or key.startswith("rig/dry/") or key in {"rig/bubble","rig/impatient","rig/blocked"}):
                raise ValueError("Migrated art returned to painter: "+key)


def check_resident(row, *, settled):
    """Unchanged layout only. Active service can legitimately shift chairs."""
    before = row["installed_start"]
    after = row["installed_end"]
    if len(before) != 4 or len(after) != 5:
        raise ValueError("Incomplete retained inventory counters")
    for value in [*before, *after]:
        count(value)
    if (before[0] != 1 or before[:2] != after[:2] or not after[4]
            or after[2] - before[2] != count(row["live_frames"], 1)
            or after[3] < before[3] or (settled and before[3] != after[3])):
        raise ValueError("Static reconstruction, binding or missed live presentation")


def check_routes(nav):
    """A warmed interior fixture must stay on the installed graph."""
    if (count(nav["warm_builds"], 1) != 1 or count(nav["builds"]) != 1
            or count(nav["revision"]) != 1 or count(nav["fallback_searches"])
            or count(nav["pair_bytes"]) != 324 * 324 * 4 * (2 if nav["guest_shared"] else 3)
            or any(count(nav["prior_"+k]) != count(nav["old_"+k]) for k in ("paths", "origins"))):
        raise ValueError("Unexpected navigation rebuild, search or legacy cache change")


def metrics(row):
    if "isolation" in row or "/isolate-" in row.get("supervision", {}).get("source", ""):
        raise ValueError("Isolation runs cannot qualify a renderer")
    data = row["data"]
    sheet = row["sheets"]
    if len(data) != 150 or row["live_frames"] != 150:
        raise ValueError("Incomplete sprite fixture")
    result = {}
    for name, index in (("primitives", 6), ("calls", 5), ("frame_us", 0)):
        seq = [frame[index] for frame in data]
        if any(type(n) not in (float, int) or not math.isfinite(n) or n <= 0 for n in seq):
            raise ValueError("Invalid " + name)
        if index:
            result[name] = mean(seq)
            result[name + "_peak"] = max(seq)
        else:
            for p in (50, 95, 99):
                result[f"p{p}_ms"] = sorted(seq)[math.ceil(p * len(seq)/100)-1]/1000
    result["actor_dispatch_and_paint_ms"] = count(row["frame_dispatch_us"], 1)/150000
    result["world_shape_builds"] = count(sheet["world_shape_builds"])
    for key in ("legacy", "fallbacks"):
        result[key] = inventory(sheet[key])
    for key in ("builds", "binds", "sorts"):
        result[key] = count(sheet[key], 1)
    result["coverage"] = {k: count(sheet[k]) for k in ("actors", "poses", "pose_layers", "rings", "items", "traffic")}
    stations = inventory(sheet["stations"])
    for name, passes in stations.items():
        result["coverage"]["station/"+name] = passes
    check_migrated(sheet)
    if not sheet["actors"] and not (sheet["poses"] and sheet["pose_layers"]):
        raise ValueError("No character presentation")
    return result


def enforce(row, path, digest, reference):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError("Changed renderer budget")
    budget = json.loads(raw)
    expected = row["supervision"]
    if (budget["review"] != "accepted" or budget["reference"] != reference
            or budget["scenario"] != expected["scenario"] or budget["assets"] != expected["assets"]
            or budget["camera"] != row["camera_digest"] or budget["adapter"] != row["adapter"]):
        raise ValueError("Unreviewed or mismatched renderer budget")
    limits = budget["limits"]
    for name, actual in metrics(row).items():
        bound = limits[name]
        if name == "coverage":
            if inventory_with_zero(bound) != actual:
                raise ValueError("Changed sprite coverage")
        elif name in ("legacy", "fallbacks"):
            allowed = inventory(bound)
            if any(n > allowed.get(asset, 0) for asset, n in actual.items()):
                raise ValueError("Unexpected " + name + " " + repr(actual))
        elif type(bound) not in (float, int) or not math.isfinite(bound) or actual > bound:
            raise ValueError(f"Exceeded {name} limit")


def inventory_with_zero(values):
    return {key: count(value) for key, value in values.items()}

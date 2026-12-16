"""Read only diagnostic isolation receipts. Never admit them as service runs."""
from pathlib import Path
import json
from statistics import mean
from geometry_budget import check_migrated, check_resident, check_routes
from service_curves import distribution

CASES = ("static", "simulation", "backdrop", "sprites", "presentation", "complete")


def validate_bypass(row, arm, actors):
    mode, ticks, live, swaps, motion, bodies, hands, draws, shown, changes, moves, _, cells, ambient = row["isolation"]
    simulation = arm in ("simulation", "complete")
    playback = arm in ("backdrop", "sprites", "presentation")
    poses = arm in ("presentation", "complete")
    sprite = arm in ("sprites", "backdrop")
    sheet = row["sheets"]
    if (any(type(n) is not int or n < 0 for n in row["isolation"][1:])
            or mode != arm or arm not in CASES or ticks != 150 or live != 150*simulation
            or motion != 150*poses or swaps != 150*playback
            or bodies != 150*actors*(arm == "sprites") or draws != bodies+hands+ambient
            or (hands and arm != "sprites") or shown != draws or bool(cells) != sprite or bool(ambient) != sprite
            or (arm == "sprites" and min(changes, moves) <= 0)
            or any(bool(sheet[k]) != poses for k in ("poses", "pose_layers", "rings"))
            ):
        raise ValueError("Wrong workload or incomplete actor bypass")
    if len(row["exclusive_names"]) > 2:
        costs = dict(zip(row["exclusive_names"], map(sum, zip(*row["exclusive_us"])), strict=True))
        for key, expected in [
                ("main._animate_staff", simulation), ("main._tick_live_service", simulation),
                ("illustrated_cafe.update_motion", poses), ("asset_cafe._present_people", poses),
                ("asset_cafe.character", poses), ("asset_cafe._paint_native_character", poses)]:
            if bool(costs[key]) != expected:
                raise ValueError("Unexpected scope execution: "+key)


def read(folder: Path, arm, actors, reference):
    d = json.loads((folder/"result.json").read_bytes())
    sup = d["supervision"]
    data = d["data"]
    if ("ERROR:" in (folder/"engine.log").read_text(errors="replace") or d["errors"] or sup["hidden"]
            or "/isolate-" not in sup["source"] or sup["phases"][-2][0] != "diagnostic"
            or d.get("captures") or "route_replay" in d or d["size"] != "(1360, 880)"
            or any(len(rows) != 150 for rows in (data, d["setup_cpu_ms"], d["exclusive_us"]))
            or d["actors"] != actors or d["live_frames"] != 150
            or d["sheets"]["traffic"] != 150*64 or d["planes"][-1] != 150
            or any(not state["focused"] or not state["visible"] or state["vsync"] or state["paused"]
                   or state["staff"]+state["guests"] != actors or state["guests"] != 30
                   for state in (d["before"], d["after"]))
            or any(abs(sum(t)-frame[0]) >= 100 for t, frame in zip(d["exclusive_us"], data))):
        raise ValueError("Diagnostic incomplete: "+str(folder))
    for key in ("engine", "adapter", "driver", "display", "renderer", "camera_digest", "setup", "switches"):
        if d[key] != reference[key]:
            raise ValueError("Incompatible "+key)
    if sup["assets"] != reference["supervision"]["assets"] or sup["source"] != reference["supervision"]["source"]:
        raise ValueError("Different assets or code")
    check_resident(d, settled=True)
    check_routes(d["navigation"])
    check_migrated(d["sheets"])
    validate_bypass(d, arm, actors)
    timings = [x[0] for x in data]
    return dict(distribution(timings), mean_ms=mean(timings)/1000,
                before_draw_ms=mean(x[0]-x[2] for x in data)/1000,
                draw_interval_ms=mean(x[2] for x in data)/1000,
                setup_cpu_ms=mean(d["setup_cpu_ms"]), draws=mean(x[5] for x in data),
                primitives=mean(x[6] for x in data), witness=d["isolation"],
                run_id=sup["run_id"], source=sup["source"],
                scopes_ms={k: mean(v)/1000 for k, v in zip(d["exclusive_names"], zip(*d["exclusive_us"]), strict=True)})

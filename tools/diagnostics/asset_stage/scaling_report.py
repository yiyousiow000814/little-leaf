"""Compare like-for-like instrumented populations, separately from service runs."""
import argparse
import json
from pathlib import Path
from statistics import mean, median

from geometry_budget import check_migrated, check_resident, check_routes
from scaling import CASES
from service_curves import distribution

HOME = "_staff_idle_cell/for peer in staff_states"
GUESTS = "_staff_idle_cell/for guest_id in service_guests"
RETIRE = "_retire_service_station_references/for worker in staff_states"
PEERS = "_available_work_route_length/for index in _staff_work_peers(cell,frame_claims)"
ACTIVE = "_animate_staff/for other_index in active_station_peers"
SCOPES = ("main._animate_staff", "asset_cafe._present_live")


PEER_BUILD = "_staff_work_peers/for peer in staff_states.size()"


def guard(visits, staff):
    # Roster-backed, settled, routed fixture only. Detached callers can
    # legitimately do a linear identity lookup outside this contract.
    for key in (HOME, GUESTS, RETIRE, "identity fallback"):
        if visits.get(key, 0):
            raise ValueError(f"Repeated global lookup: {key}")
    # Assignment (including floor releases) and movement each lazily
    # initialize one cell index. Local peer lists remain unrestricted.
    if visits.get(PEER_BUILD, 0) > 2*staff:
        raise ValueError("Repeated full endpoint indexing")
    if visits.get("roster mutation") != staff or not visits.get("identity query"):
        raise ValueError("Missing identity probe or repeated roster build")


def analyze(row, case, candidate):
    samples = row["scale_samples"]
    data = row["data"]
    sup = row["supervision"]
    names = row["exclusive_names"]
    staff, guests = CASES[case]
    if (row["errors"] or sup["hidden"] or row["scale_case"] != case
            or row["actors"] != staff + guests or row["live_frames"] != 48
            or sup["scenario"] != "sheets_native_planes_WM" or "full" in row
            or any(not state["focused"] or not state["visible"] or state["vsync"] or state["paused"]
                   or not state["writes_suppressed"] or (state["staff"], state["guests"]) != (staff, guests)
                   for state in (row["before"], row["after"]))
            or any(len(v) != 48 for v in [data, samples, row["exclusive_us"]])
            or "/scale-" not in sup["source"] or "route_replay" in row
            or not row["end_visible"] or row["switches"] != ["sheets", "native", "planes"]):
        raise ValueError(f"Invalid instrumented fixture: {case}")
    check_routes(row["navigation"])
    check_migrated(row["sheets"])
    check_resident(row, settled=True)
    for sample, costs, frame in zip(samples, row["exclusive_us"], data):
        if (tuple(sample[4:]) != (staff, guests) or len(costs) != len(names)
                or abs(sum(costs) - frame[0]) >= 100 or min(frame[5:7]) <= 0
                or any(not sample[0].get(str(names.index(scope))) for scope in SCOPES)):
            raise ValueError(f"Incomplete frame: {case}")
        if candidate:
            guard(sample[2], staff)
    functions = {}
    for index, name in enumerate(names):
        functions[name] = dict(
            calls=mean(s[0].get(str(index), 0) for s in samples),
            inclusive_ms=mean(s[1].get(str(index), 0) for s in samples)/1000 if index >= 2 else None,
            exclusive_ms=mean(s[index] for s in row["exclusive_us"])/1000)
    visits = {k: mean(s[2].get(k, 0) for s in samples)
              for k in sorted(set().union(*(s[2] for s in samples)))}
    return dict(distribution([f[0] for f in data]), functions=functions, visits=visits,
                mean_ms=mean(f[0] for f in data)/1000, staff_ms=functions[SCOPES[0]]["inclusive_ms"],
                presentation_ms=functions[SCOPES[1]]["inclusive_ms"], memory_start=row["scale_memory_start"],
                peak_static_bytes=max(s[3] for s in samples), navigation=row["navigation"],
                draws=mean(f[5] for f in data), primitives=mean(f[6] for f in data),
                sheets=row["sheets"], run_id=sup["run_id"])


def compare(before, after):
    rounds = sorted(p.name for p in before.iterdir() if p.is_dir())
    if len(rounds) < 2 or set(rounds) != {p.name for p in after.iterdir() if p.is_dir()}:
        raise ValueError("Need paired repeat directories")
    sources, ids, environment, results = {}, set(), {}, {}
    for label, root in [("before", before), ("after", after)]:
        previous = {}
        results[label] = {}
        for case, sizes in CASES.items():
            runs = []
            for index in rounds:
                folder = root/index/case
                row = json.loads((folder/"result.json").read_bytes())
                sup = row["supervision"]
                source = sup["source"]
                config = {key: row[key] for key in ("engine", "driver", "renderer", "adapter", "size",
                          "display", "backend", "switches", "setup", "camera_digest", "exclusive_names")}
                config.update(assets=sup["assets"], instrumentation=source.split("/")[-2:])
                if (environment and environment != config or sources.setdefault(label, source) != source
                        or sup["run_id"] in ids or "ERROR:" in (folder/"engine.log").read_text(errors="replace")):
                    raise ValueError(f"Mixed, duplicated or failed sample: {folder}")
                environment = config
                ids.add(sup["run_id"])
                runs.append(analyze(row, case, label == "after"))
            metrics = {k: median(run[k] for run in runs) for k in
                       ("mean_ms", "staff_ms", "presentation_ms", "p50_ms", "p95_ms", "p99_ms",
                        "max_ms", "draws", "primitives", "peak_static_bytes")}
            axis = case.rstrip("0123456789")
            delta = {}
            if axis in previous:
                count, prior = previous[axis]
                delta = {k: (metrics[k]-prior[k])/(sum(sizes)-count)
                         for k in ("mean_ms", "staff_ms", "presentation_ms", "p95_ms")}
            previous[axis] = sum(sizes), metrics
            results[label][case] = dict(sizes=sizes, runs=runs, medians=metrics, per_added_actor=delta)
    return dict(environment=environment, sources=sources, results=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("before", "after", "output"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    report = compare(args.before, args.after)
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False)+"\n")

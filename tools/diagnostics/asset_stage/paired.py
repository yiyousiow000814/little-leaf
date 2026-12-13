"""Pool raw complete frames after checking the two same-host arm sets."""
import argparse
import json
import math
from pathlib import Path
import statistics

from measure import timings


def signature(data):
    def checkpoint(name):
        state = dict(data[name])
        state.pop("stats")  # dynamic FPS text
        if not state["focused"] or not state["visible"]:
            raise ValueError("Interrupted run or hidden HUD")
        return state
    return (data["engine"], data["driver"], data["display"], data["adapter"],
            "navigation" in data, data["size"], data["range"], data.get("camera_digest"), checkpoint("before"), checkpoint("after"))


def pool(paths, expected=None):
    durations = []
    actors = []
    sheets = []
    for path in paths:
        timings(path)
        data = json.loads(path.read_text(encoding="utf-8"))
        if "navigation" in data:
            from geometry_budget import check_routes
            check_routes(data["navigation"])
        if "sheets" in data:
            from geometry_budget import metrics, check_resident
            if data["supervision"]["scenario"] in ("sheets_native_planes_WM", "sheets_native_planes_W104M"):
                check_resident(data, settled=True)
            sheets.append(metrics(data))
        current = signature(data)
        if expected is None:
            expected = current
        if expected != current:
            raise ValueError(f"Different engine, camera or endpoints in {path}")
        durations.extend(row[0] for row in data["data"])
        actors.extend(row[2]+row[5] for row in data["presentation_us"])
    durations.sort()
    result = {"frames": len(durations), "fps": 1e6/statistics.mean(durations),
              "late": sum(v > 14170 for v in durations),
              "adapter_input_and_rig_ms": statistics.mean(actors)/1000}
    for p in (50, 95, 99):
        result[f"p{p}"] = durations[math.ceil(len(durations)*p/100)-1]/1000
    if sheets:
        if len(sheets) != len(paths):
            raise ValueError("Mixed texture arm")
        # The replay adapter timers are unused by the native artist.
        result.pop("adapter_input_and_rig_ms")
        result["geometry_runs"] = sheets
    return expected, result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--control", nargs="+", required=True, type=Path)
    parser.add_argument("--trial", nargs="+", required=True, type=Path)
    gate = parser.add_mutually_exclusive_group(required=True)
    gate.add_argument("--diagnostic", action="store_true", help="Cost evidence only, no gameplay claim")
    gate.add_argument("--witnesses", type=Path, help="Independent review manifest keyed by timing directory")
    args = parser.parse_args()
    paths = args.control+args.trial
    if (len(args.control) != len(args.trial) or len(args.control) < 2
            or len({p.resolve() for p in paths}) != len(paths)):
        parser.error("Use balanced independent pairs and at least two runs per arm")
    if not args.diagnostic:
        if any(path.name != "result.json" for path in paths):
            parser.error("Only the verified result.json may enter a gameplay pool")
        from verify_frames import qualify, read
        from test_integrity import enforce
        witnesses = json.loads(args.witnesses.read_bytes())
        if len({p.parent.name for p in paths}) != len(paths):
            parser.error("Ambiguous receipt names")
        home = args.witnesses.parent
        proof = witnesses["controls"]
        controls = [home/proof[name] for name in ("measured", "replay", "reference", "fault")]
        enforce(*controls, proof["reviewed_sha256"])
        control = read(controls[0])
        seen = set()
        configurations = {}
        for path in paths:
            current = read(path.parent)
            if current["supervision"]["run_id"] in seen:
                parser.error("Repeated timing receipt")
            seen.add(current["supervision"]["run_id"])
            for key in ("engine", "renderer", "adapter", "display", "driver", "size"):
                if current[key] != control[key]:
                    parser.error("Controls on different device or renderer")
            guard = current["supervision"]
            if guard["source"] != control["supervision"]["source"]:
                parser.error("Control source drift")
            side = "control" if path in args.control else "trial"
            parameters = (guard["scenario"], current["switches"], guard["assets"])
            if configurations.setdefault(side, parameters) != parameters:
                parser.error("Variant or resource drift within arm")
            entry = witnesses["timing"][path.parent.name]
            if entry["independent_review"] != "accepted" or entry["artwork"] != "accepted":
                parser.error("Reference not qualified for complete gameplay")
            qualify(path.parent, args.witnesses.parent / entry["replay"],
                    args.witnesses.parent / entry["reference"], entry["reviewed_sha256"])
            if "sheets" in current:
                from geometry_budget import enforce as enforce_geometry
                enforce_geometry(current, home / entry["geometry"], entry["geometry_sha256"],
                                 entry["reviewed_sha256"])
    reference, left = pool(args.control)
    _, right = pool(args.trial, reference)
    print(json.dumps({"diagnostic_only": args.diagnostic, "control": left, "trial": right}, indent=2))

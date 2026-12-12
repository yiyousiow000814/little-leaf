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
            data["size"], data["range"], data.get("camera_digest"), checkpoint("before"), checkpoint("after"))


def pool(paths, expected=None):
    durations = []
    actors = []
    for path in paths:
        timings(path)
        data = json.loads(path.read_text(encoding="utf-8"))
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
    return expected, result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--control", nargs="+", required=True, type=Path)
    parser.add_argument("--trial", nargs="+", required=True, type=Path)
    args = parser.parse_args()
    paths = args.control+args.trial
    if (len(args.control) != len(args.trial) or len(args.control) < 2
            or len({p.resolve() for p in paths}) != len(paths)):
        parser.error("Use balanced independent pairs and at least two runs per arm")
    reference, left = pool(args.control)
    _, right = pool(args.trial, reference)
    print(json.dumps({"control": left, "trial": right}, indent=2))

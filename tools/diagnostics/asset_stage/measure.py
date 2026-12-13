"""Read Godot lab receipts. Never mix capture or debug rows into timing."""
import argparse
import json
import math
import statistics
from pathlib import Path


def timings(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if "route_replay" in data:raise ValueError("Navigation witness cannot be timed")
    receipt = data.get("supervision")
    if receipt and (receipt["hidden"] or receipt["phases"][-2][0] != "timing"):
        raise ValueError("Suppressed, hidden or diagnostic presentation")
    if data["errors"] or data["info"][1] or data["info"][3]:
        raise ValueError(f"invalid presentation receipt {path}")
    if data.get("captures") or data.get("isolated") or any(path.parent.glob("*.png")):
        raise ValueError(f"capture only {path}")
    if data["size"] != "(1360, 880)" or len(data["data"]) != 150:
        raise ValueError("Unexpected viewport or frame count")
    browser = data.get("browser")
    if browser and (not browser["focused"] or browser["focusLog"] or browser["visibility"] != "visible"):
        raise ValueError("Interrupted Web measurement")
    for key in ("before", "after"):
        if key in data and data[key]["save_calls"]:
            raise ValueError("Synthetic save attempted")
    columns = list(zip(*data["data"], strict=True))
    frame = sorted(columns[0])
    if any(type(t) not in (int, float) or not math.isfinite(t) or t <= 0 for t in frame):
        raise ValueError("Invalid frame clock")
    result = {"sample": path.parent.name, "adapter": data["adapter"],
              "fps": 1e6 / statistics.mean(frame),
              "misses": sum(t > 14170 for t in frame),
              "visible_start": data["visible"], "visible_end": data["end_visible"],
              "calls": statistics.mean(columns[5]), "primitives": statistics.mean(columns[6]),
              "object_delta_max": max(columns[7]), "engine_bytes_peak": max(columns[8])}
    for p in (50, 95, 99):
        result[f"p{p}_ms"] = frame[math.ceil(len(frame)*p/100)-1]/1000
    if "presentation_us" in data:
        labels = ("camera", "root", "inputs", "traffic", "order", "rig")
        phases = data["presentation_us"]
        if len(phases) != len(frame):
            raise ValueError("Incomplete stage samples")
        for row, split in zip(data["data"], phases, strict=True):
            if sum(split[1:]) != row[3]:
                raise ValueError("Presentation counters do not reconcile")
        for name, times in zip(labels, zip(*phases, strict=True), strict=True):
            result[name+"_ms"] = statistics.mean(times)/1000
        result["other_update_ms"] = (statistics.mean(columns[1])-statistics.mean(columns[3]))/1000 - result["camera_ms"]
    result["draw_interval_ms"] = statistics.mean(columns[2])/1000
    result["gap_ms"] = (statistics.mean(frame)-statistics.mean(columns[1])-statistics.mean(columns[2]))/1000
    return {k: round(v, 4) if isinstance(v, float) else v for k, v in result.items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipts", type=Path, nargs="+")
    for file in parser.parse_args().receipts:
        print(json.dumps({"diagnostic_only": True, **timings(file)}, ensure_ascii=False))

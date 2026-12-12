"""Admission to a paired gameplay report requires a reviewed, independent replay.

The raw timing file is evidence of cost only. No verification receipt, no
admission. A clean result is still conditional on the reviewed reference.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

from measure import timings
from paired import signature


def require(condition, message):
    if not condition:
        raise ValueError(message)


def film(directory):
    with Image.open(directory / "film.png") as image:
        require(image.size == (1700, 1650), "truncated montage")
        pixels = np.asarray(image.convert("RGB"))
    frames = pixels.reshape(15, 110, 10, 170, 3).transpose(0, 2, 1, 3, 4).reshape(150, 110, 170, 3)
    return frames


def differences(a, b):
    # Suppress only the live FPS indicator. The HUD cannot witness a world.
    changes = np.any(a != b, axis=3)
    changes[:, 12:22, :15] = False
    return {int(i): int(n) for i, n in enumerate(changes.sum((1, 2))) if n}


def inspect(frames):
    # Fast structural negatives are independent of the reference.
    world = frames[:, 30:101, 20:150]
    for i, image in enumerate(world):
        if np.max(np.ptp(image, axis=(0, 1))) < 5:
            raise ValueError(f"blank world at {i}")
        if i and np.array_equal(world[i-1], image):
            raise ValueError(f"frozen world at {i}")


def read(directory):
    row = json.loads((directory / "result.json").read_text(encoding="utf-8"))
    guard = row.get("supervision")
    require(guard and guard["source"] and not guard["hidden"], "missing supervision or hidden layers")
    require(not row["errors"] and not row["info"][1] and not row["info"][3], "incomplete run")
    require(row["camera_digest"][0] == 396 and not row.get("world", {}).get("uncovered"), "incomplete camera")
    require(len(row["data"]) == 150 and not row["isolated"], "incomplete workload")
    phases = guard["phases"]
    require(phases[0][0] == "preparation" and phases[-3][0] == "warmup" and phases[-1][0] == "finished", "phase order")
    require(phases[-2][2]-phases[-3][2] == 48 and phases[-1][2]-phases[-2][2] == 150, "frame count")
    for log in ("native.log", "renderer.log"):
        path = directory / log
        if path.exists():
            require("ERROR:" not in path.read_text(errors="replace"), "engine error")
    if "browser" in row:
        browser = row["browser"]
        require(browser["focused"] and not browser["focusLog"] and browser["visibility"] == "visible", "focus loss")
    return row


def qualify(measured, replay, reference, expected_digest):
    require(len({p.resolve() for p in (measured, replay, reference)}) == 3, "distinct runs required")
    metric = timings(measured / "result.json")
    timed = read(measured)
    source = timed["supervision"]
    require(source["phases"][-2][0] == "timing", "diagnostic arm")
    require(source["scenario"].split("_")[-1] in {"WM","WLM","QE","QLE","WEk","WLEk","GEi","GLEi","W104Ek"}, "unsupported workload")
    nonces = {source["run_id"]}
    for directory in (replay, reference):
        row = read(directory)
        check = row["supervision"]
        require(check["run_id"] not in nonces and len(check["run_id"]) == 32, "copied witness")
        nonces.add(check["run_id"])
        require(check["phases"][-2][0] == "visual", "wrong witness phase")
        require(check["scenario"] == "watch_"+source["scenario"], "different experiment")
        require(check["assets"] == source["assets"] and check["source"] == source["source"], "different build")
        require(signature(row) == signature(timed), "different endpoints")
        for key in ("actors","info","ground","ground_changes","painter","terrain","detail","dining","vertical"):
            if key == "painter":
                require({k:v for k,v in row.get(key, {}).items() if k != "usec"} ==
                        {k:v for k,v in timed.get(key, {}).items() if k != "usec"}, "different painter")
            else:
                require(row.get(key) == timed.get(key), "different "+key)
    require(hashlib.sha256((reference/"film.png").read_bytes()).hexdigest() == expected_digest, "unreviewed reference")
    original = film(reference)
    tested = film(replay)
    inspect(original)
    inspect(tested)
    mismatch = differences(original, tested)
    require(not mismatch, f"render mismatch {mismatch}")
    for index in (48, 122, 197):
        samples = []
        for folder in (reference, replay):
            with Image.open(folder / f"{index}.png") as image:
                require(image.size == (1360, 880), "wrong checkpoint resolution")
                array = np.array(image.convert("RGBA"))
                array[100:160, :110] = 0
                samples.append(array)
        require(np.array_equal(*samples), f"checkpoint mismatch {index}")
    return metric


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("measured", "replay", "reference"):
        parser.add_argument(field, type=Path)
    parser.add_argument("--reviewed-sha256", required=True)
    args = parser.parse_args()
    print(json.dumps(qualify(args.measured, args.replay, args.reference, args.reviewed_sha256)))

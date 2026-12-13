"""Compare live artist images with the original on the same device and camera."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

from paired import signature
from verify_frames import read, require


def compare(original, candidate):
    scenario = json.loads((original / "result.json").read_bytes())["supervision"]["scenario"]
    sweep = scenario in ("GZ", "GLZ", "W104Z")
    before, after = [read(folder, sweep=sweep) for folder in (original, candidate)]
    if sweep:
        # The production zoom probe hides the HUD in both arms. Never use
        # these frames for gameplay admission, which requires a visible HUD.
        for key in ("engine", "driver", "display", "adapter", "size", "range", "camera_digest"):
            require(before[key] == after[key], f"different {key}")
        for key in ("before", "after"):
            states = []
            for row in before, after:
                state = dict(row[key])
                state.pop("stats")
                require(state["focused"] and not state["visible"], "unexpected capture state")
                states.append(state)
            require(states[0] == states[1], "different game endpoints")
    else:
        require(signature(before) == signature(after), "different game endpoints or camera")
    for row in before, after:
        require(row["supervision"]["phases"][-2][0] == "visual", "expected visual run")
        require(row["live_frames"] == 150, "missing live artist")
    a, b = before["supervision"], after["supervision"]
    require(a["source"] == b["source"] and a["run_id"] != b["run_id"], "build or nonce")
    require(before["renderer"] == after["renderer"], "different renderer")
    require("planes" not in before["switches"] and
            after["switches"].count("planes") == 1 and
            b["scenario"].replace("bundled_packets_", "packets_").replace("packets_compiled_", "compiled_").replace("compiled_persistent_", "persistent_").replace("persistent_cast_", "cast_").replace("cast_planes_", "planes_").replace("planes_", "") == a["scenario"], "expected only plane switch")
    require(before["actors"] == after["actors"] > 0, "different workload")
    if a["scenario"].startswith("watch_"):
        if "cast" in after["switches"]:
            samples = after.get("layer_samples", {})
            require(set(samples) == {"0", "74", "149"} and all(samples.values()) and
                    samples == before.get("layer_samples"), "different character alpha or contacts")
        for row in before, after:
            require(len(row["full"]) == 150 and len(set(row["full"])) == 150, "incomplete film")
        changed = [n for n, (x, y) in enumerate(zip(before["full"], after["full"], strict=True)) if x != y]
        print("Full frames differing after FPS mask", changed)
    else:
        require(a["scenario"].endswith("Z"), "missing camera sweep")
        changed = []
    for key in ("trace", "cameras"):
        if key in before or key in after:
            require(before[key] == after[key], f"mismatched {key}")
    for tick in (48, 122, 197):
        pixels = []
        for directory in original, candidate:
            with Image.open(directory / f"{tick}.png") as image:
                require(image.size == (1360, 880), "wrong viewport")
                pixels.append(np.array(image.convert("RGBA"), dtype=np.int16))
        delta = np.abs(pixels[0] - pixels[1]).max(axis=2)
        if a["scenario"].startswith("watch_"):
            delta[100:160, :110] = 0
        print("Tick", tick, "changed pixels", np.count_nonzero(delta), "maximum", delta.max())
        if delta.any():
            changed.append(tick)
    require(not changed, "visual differences remain")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("original", type=Path)
    cli.add_argument("candidate", type=Path)
    args = cli.parse_args()
    compare(args.original, args.candidate)

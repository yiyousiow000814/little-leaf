"""Exercise the real gameplay gate with an intact triplet and a fault replay.

Run this once per source/device using pan_GEi and the matching fault_pan_GEi.
Only temporary copies are mutated. No engine, screenshot or clock is started.
A successful result certifies the controls, never the artwork or the frame rate.
"""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from PIL import Image

from verify_frames import differences, film, qualify, require


FAULTS = {
    20: "vehicles", 23: "world", 42: "characters", 67: "furniture", 86: "walls",
    101: "terrain", 111: "frozen movement", 120: "staff rings",
}


def receipt(folder):
    return json.loads((folder / "result.json").read_bytes())


def invalid_receipts(row, replay):
    """Change just one field in a previously accepted timing receipt."""
    edits = [
        (("renderer",), "invalid", "different renderer"),
        (("world", "uncovered"), 1, "missing world"),
        (("supervision", "phases", -2, 0), "preparation", "diagnostic"),
        (("camera_digest", 1), "0" * 64, "different endpoints"),
        (("supervision", "assets", "terrain.bin"), "0" * 64, "different build"),
        (("supervision", "phases", -2, 0), "suppression", "diagnostic"),
        (("data",), row["data"][:-1], "frame count"),
        (("data", 1, 0), 0, "Invalid frame clock"),
        (("supervision", "hidden"), [41], "hidden"),
        (("supervision", "run_id"), replay["supervision"]["run_id"], "copied witness"),
    ]
    for path, value, reason in edits:
        test = deepcopy(row)
        target = test
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = value
        yield test, reason


def reject(measured, replay, reference, digest, reason):
    try:
        qualify(measured, replay, reference, digest)
    except ValueError as exc:
        if reason not in str(exc):
            raise AssertionError(f"Expected {reason!r}, got {exc!r}") from exc
    else:
        raise AssertionError(f"Accepted invalid evidence: {reason}")


def check_fault_source(timed, clean, damaged, reviewed):
    guard = damaged["supervision"]
    source = timed["supervision"]
    require(source["scenario"] == "pan_GEi", "expected live pan_GEi pressure")
    require(guard["scenario"] == "fault_pan_GEi" and guard["phases"][-2][0] == "suppression",
            "fault replay required")
    require(guard["source"] == source["source"] and guard["assets"] == source["assets"],
            "foreign fault assets or build")
    require(len({r["supervision"]["run_id"] for r in (timed, clean, damaged, reviewed)}) == 4,
            "reused fault run")
    for key in ("engine", "driver", "display", "adapter", "renderer", "size", "camera_digest",
                "range", "actors", "info", "terrain", "ground", "dining", "detail"):
        require(damaged[key] == clean[key], f"different fault workload: {key}")
    require(len(damaged["full"]) == 150, "incomplete fault replay")
    changed = {i for i, (a, b) in enumerate(zip(clean["full"], damaged["full"], strict=True)) if a != b}
    require(changed == set(FAULTS), f"unexpected fault frames: {sorted(changed)}")


def enforce(measured, replay, reference, fault, reviewed_sha256):
    """Fail closed if the positive control or any independent negative fails."""
    qualify(measured, replay, reference, reviewed_sha256)
    timed, clean, damaged, reviewed = map(receipt, (measured, replay, fault, reference))
    check_fault_source(timed, clean, damaged, reviewed)
    intact, broken = film(replay), film(fault)
    changes = differences(intact, broken)
    with TemporaryDirectory(prefix="leaf-integrity-") as temp:
        root = Path(temp)
        path = root / "result.json"
        for row, reason in invalid_receipts(timed, clean):
            path.write_text(json.dumps(row), encoding="utf-8")
            reject(root, replay, reference, reviewed_sha256, reason)

        # Retain clean metadata and checkpoints. A suppression label, log or
        # another missing layer must never cause a false positive here.
        for index in (48, 122, 197):
            shutil.copyfile(replay / f"{index}.png", root / f"{index}.png")
        shutil.copyfile(replay / "film.png", root / "film.png")
        shutil.copyfile(replay / "result.json", path)
        qualify(measured, root, reference, reviewed_sha256)
        for offset in FAULTS:
            row = deepcopy(clean)
            row["full"][offset] = damaged["full"][offset]
            path.write_text(json.dumps(row), encoding="utf-8")
            # Even a defect missed by every downsampled pixel must fail.
            if offset == 23:
                shutil.copyfile(replay / "film.png", root / "film.png")
                reject(measured, root, reference, reviewed_sha256, "full frame mismatch")
            frames = intact.copy()
            frames[offset] = broken[offset]
            raster = frames.reshape(15, 10, 110, 170, 3).transpose(0, 2, 1, 3, 4)
            Image.fromarray(raster.reshape(1650, 1700, 3)).save(root / "film.png", compress_level=1)
            reason = "full frame mismatch"
            if offset in changes:
                reason = "blank world" if offset == 23 else f"render mismatch {{{offset}:"
            reject(measured, root, reference, reviewed_sha256, reason)
    return {"invalid_receipts_rejected": 10,
            "faults_rejected": {name: changes.get(i, 0) for i, name in FAULTS.items()}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("measured", "replay", "reference", "fault"):
        parser.add_argument(field, type=Path)
    parser.add_argument("--reviewed-sha256", required=True)
    print(json.dumps(enforce(**vars(parser.parse_args())), indent=2))

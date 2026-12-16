"""Admission to a paired gameplay report requires a reviewed, independent replay.

The raw timing file is evidence of cost only. No verification receipt, no
admission. A clean result is still conditional on the reviewed reference.
"""
import argparse
import hashlib
import json
import re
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


# Admission is scoped to reviewed compiler outputs, including the optional
# replacement textures. A walls-only replay cannot qualify the shirt pack.
WALL_PACK = "7808948f6d94e98008e84e2b223dc2a54de2f754ade9670b3ac038bcd4b51164"
CLOTHING_PACK = "7c12cb2b9d2f93962222365f779d8b47ddbc0cab837f56a2c27a7a0438309ad1"
RIBBONS = "59f0c9bbd982fcffd3a2a899cc1a4b29837dc40ad24983156044bf0c1361e5d5"


def check_cast(row):
    require("planes" in row["switches"] and "cast" in row, "inactive cast")
    presented, original, reused, rigs, fallback, caps, retained, frames = row["cast"]
    counts = [presented, original, reused, rigs, caps, retained, frames]
    require(all(type(v) is int and v >= 0 for v in counts) and
            presented >= frames == 150 and rigs > 0 and caps > 0 and
            isinstance(fallback, dict) and
            all(type(v) is int and v > 0 for v in fallback.values()) and
            original == sum(fallback.values()), "incomplete character coverage")
    if "watch" in row["switches"]:
        samples = row.get("layer_samples", {})
        require(set(samples) == {"0", "74", "149"} and all(samples.values()),
                "missing character checkpoints")
        for rows in samples.values():
            for order, actor, staff, hits, contacts in rows:
                require(type(order) is int and type(actor) is int and type(staff) is bool and
                        len(hits) == 6 and all(type(hit) is int and hit in (0, 1) for hit in hits) and
                        len(contacts) == 1 and type(contacts[0]) is int, "invalid layer sample")


def check_planes(row):
    assets = row["supervision"]["assets"]
    require(assets.get("steam.bin") == RIBBONS, "wrong steam")
    pack = assets.get("cafe_planes.bin")
    require(pack in (WALL_PACK, CLOTHING_PACK), "unreviewed wall pack")
    if "atlas_cells" in row or "atlas_pixels" in row:
        require(pack == WALL_PACK and "sprites" not in row and "decoded_bytes" not in row,
                "mixed renderer receipts")
        require(type(row.get("atlas_cells")) is int and row["atlas_cells"] > 0 and
                type(row.get("atlas_pixels")) is int and 0 < row["atlas_pixels"] <= 64 * 1024 * 1024 and
                re.fullmatch("[0-9a-f]{64}", assets.get("traffic.bin", "")), "missing live atlas")
        return
    if pack == WALL_PACK:
        require(row["sprites"] == [0, 0, 0, {}], "unexpected sprite substitution")
        return
    offered, resident, builds, calls = row["sprites"]
    require(offered == 75 and 0 < resident == builds == len(calls) <= offered, "sprite lifetime")
    require(all(type(v) is int and v > 0 for v in calls.values()), "empty draw")
    require("ring" in calls and all(any(key.startswith(prefix) for key in calls)
            for prefix in ("register-", "shirt-", "apron-", "strap-", "case-")), "unused sprite family")


def check_persistent(row):
    switches = row["switches"]
    if "persistent" in switches:
        enabled, residents, moves, batches, pairs, total, visible, stations, skipped = row["persistent"]
        require("cast" in switches and enabled is True and residents > 0 and moves >= 0 and batches > 0 and
                pairs > 0 and total >= visible > 0 and total > 0 and stations >= 0 and skipped >= 0,
                "inactive persistent backend")
    else:
        require("persistent" not in row, "unexpected backend")


def read(directory, *, sweep=False):
    row = json.loads((directory / "result.json").read_text(encoding="utf-8"))
    guard = row.get("supervision")
    require(guard and guard["source"] and not guard["hidden"], "missing supervision or hidden layers")
    require(not row["errors"] and not row["info"][1] and not row["info"][3], "incomplete run")
    *switches, mode = guard["scenario"].split("_")
    require(not set(switches)-{"watch","sharp","sheets","bundled","packets","compiled","persistent","cast","planes","pan","zoom","split","clear","unlit","ring","reuse","apron","native","steam"},
            "forbidden variant")
    require(row["switches"] == switches and row["renderer"], "different switch set")
    require(row["camera_digest"][0] == 396 and len(row["camera_digest"][1]) == 64, "incomplete camera")
    if sweep:
        require(mode in ("GZ", "GLZ", "W104Z") and guard["phases"][-2][0] == "visual", "wrong sweep")
    elif not mode.endswith("M"):
        world = row["world"]
        require(world["uncovered"] == 0 and world["camera_changes"] == 198 and world["chunks"] > 1, "missing world")
        require(row["actors"] > 0 and row["layers"] > 0 and guard["assets"], "missing assets")
        if mode.startswith("G"):
            require(row["dining"][0] > 0 and row["detail"][1] > 0 and row["ground"][0] > 0, "incomplete G")
    if mode.endswith("M"):
        require(row.get("live_frames") == 150, "stale or missing native draw")
    require(("bundled" in switches) == ("bundled" in row), "wrong bundle configuration")
    if "bundled" in switches:
        witness = row["bundled"]
        require("packets" in switches and isinstance(witness, list) and len(witness) == 11 and
                witness[0] is True and all(type(n) is int and n >= 0 for n in witness[1:]) and
                min(witness[2], witness[3]) > 0, "missing live index reuse")
    require(("packets" in switches) == ("packets" in row), "wrong packet configuration")
    if "packets" in switches:
        require("compiled" in switches and "persistent" in switches and row["packets"][0] is True and
                row["packets"][1] > 0, "missing packet execution")
    check_persistent(row)
    if "cast" in switches:
        check_cast(row)
    else:
        require("cast" not in row, "unexpected cast")
    if "planes" in switches:
        check_planes(row)
        count, fallback, _, ribbons, witnessed = row["planes"]
        require(count == 84 and witnessed == 150 and not fallback and ribbons and (mode.endswith("M") or sweep), "missing live components")
    require(("sheets" in switches) == ("sheets" in row), "wrong texture path")
    if "sheets" in switches:
        sheet = row["sheets"]
        from geometry_budget import metrics
        metrics(row)
        require(set(switches) in ({"sheets","native","planes"},{"watch","sheets","native","planes"})
                and row["backend"] == [False, True, False] and sheet["traffic"] > 0
                and sheet["binds"] >= sheet["builds"] > 0 and sheet["sorts"] > 0
                and re.fullmatch("[0-9a-f]{64}", guard["assets"]["traffic.bin"])
                and all(type(v) is int and v > 0 for v in sheet["fallbacks"].values()), "inactive texture path")
    if "native" in switches:
        require(row["vertical"][0] >= 150 and row["vertical"][1] == 0, "inactive terrain")
    require(row["start"] == guard["phases"][-2][2], "unexpected first frame")
    require(row.get("end_ticks") == 198, "short tick trace")
    require(len(row["data"]) == 150 and not row["isolated"], "incomplete workload")
    phases = guard["phases"]
    require(phases[0][0] == "preparation" and phases[-3][0] == "warmup" and phases[-1][0] == "finished", "phase order")
    # Non-service warmup starts during process_frame, before its first draw.
    # Service starts after a post_draw. 396 camera vectors witness 198 calls.
    service = "L" in mode
    expected = ["preparation"]
    if service:
        expected.extend(["service pre-roll · hidden art", "service pre-roll · restore 30"])
        require(phases[2][2]-phases[1][2] == 1409 and phases[3][2]-phases[2][2] == 30, "pre-roll count")
    require([v[0] for v in phases[:-3]] == expected, "invalid pre-roll")
    require(phases[-2][2]-phases[-3][2] == (48 if service else 47), "warmup count")
    require(phases[-1][2]-phases[-2][2] == 150, "frame count")
    for log in ("native.log", "renderer.log", "engine.log"):
        path = directory / log
        if path.exists():
            require("ERROR:" not in path.read_text(errors="replace"), "engine error")
    if "browser" in row:
        browser = row["browser"]
        require(browser["focused"] and not browser["focusLog"] and browser["visibility"] == "visible", "focus loss")
    return row


def reference_digest(directory):
    result = hashlib.sha256()
    for name in ("result.json", "film.png", "48.png", "122.png", "197.png"):
        result.update(hashlib.sha256((directory / name).read_bytes()).digest())
    return result.hexdigest()


def qualify(measured, replay, reference, expected_digest):
    require(all((p / "result.json").is_file() for p in (measured, replay, reference)), "missing receipt")
    require(len({p.resolve() for p in (measured, replay, reference)}) == 3, "distinct runs required")
    metric = timings(measured / "result.json")
    timed = read(measured)
    source = timed["supervision"]
    require(source["phases"][-2][0] == "timing", "diagnostic arm")
    require(source["scenario"].split("_")[-1] in {"WM","WLM","QE","QLE","WEk","WLEk","GEi","GLEi","W104Ek"}, "unsupported workload")
    nonces = {source["run_id"]}
    witnesses = []
    for directory in (replay, reference):
        row = read(directory)
        witnesses.append(row)
        check = row["supervision"]
        require(check["run_id"] not in nonces and len(check["run_id"]) == 32, "copied witness")
        nonces.add(check["run_id"])
        require(check["phases"][-2][0] == "visual", "wrong witness phase")
        require(check["scenario"] == "watch_"+source["scenario"], "different experiment")
        require(check["assets"] == source["assets"] and check["source"] == source["source"], "different build")
        require(signature(row) == signature(timed), "different endpoints")
        for key in ("renderer","backend","sheets","bundled","packets","compiled","world","actors","info","ground","ground_changes","painter","terrain","detail","dining","vertical","persistent","cast","planes","sprites","decoded_bytes","atlas_cells","atlas_pixels","live_frames"):
            if key == "painter":
                require({k:v for k,v in row.get(key, {}).items() if k != "usec"} ==
                        {k:v for k,v in timed.get(key, {}).items() if k != "usec"}, "different painter")
            else:
                require(row.get(key) == timed.get(key), "different "+key)
    if "cast" in timed["switches"]:
        require(witnesses[0]["layer_samples"] == witnesses[1]["layer_samples"],
                "different replay alpha or contacts")
    require(reference_digest(reference) == expected_digest, "unreviewed reference")
    hashes = []
    for clip in (replay, reference):
        digests = read(clip).get("full", [])
        require(len(digests) == 150 and all(re.fullmatch("[0-9a-f]{64}", x) for x in digests),
                "missing full frame digest")
        require(len(set(digests)) == 150, "frozen full frame")
        hashes.append(digests)
        frames = film(clip)
        for index, sample in enumerate((48, 122, 197)):
            with Image.open(clip / f"{sample}.png") as image:
                frame = np.array(image.convert("RGB"))
                require(frame.shape == (880, 1360, 3), "checkpoint dimensions")
                # Godot samples at the integer center for an exact 8x downscale.
                expected = frame[4::8, 4::8]
                require(np.array_equal(frames[sample-48], expected), "unrelated checkpoint")
                frame[100:160, :110] = 0
                require(hashlib.sha256(frame.tobytes()).hexdigest() == digests[sample-48],
                        "invalid checkpoint digest")
    original = film(reference)
    tested = film(replay)
    inspect(original)
    inspect(tested)
    mismatch = differences(original, tested)
    require(not mismatch, f"render mismatch {mismatch}")
    require(hashes[0] == hashes[1], "full frame mismatch")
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

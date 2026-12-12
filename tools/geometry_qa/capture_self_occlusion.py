"""Capture and qualify the neutral actor's torso/paw ownership in native pixels."""

from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
from statistics import median
import subprocess

from .visibility import FrameStamp, isolated_pixel_owner, sample_captured_png


FIXTURE = "tests/geometry_qa/capture_self_occlusion.gd"
ARTIST = "scripts/rendering/directional_character_art.gd"
MUTATION = "far paw painted over torso"
PARTS = ("front-far", "front-near", "back-far", "back-near")
EXPECTED = {"far": "torso", "near": "paw"}
PASSES = ("background", "paw", "torso", "both", "both-repeat")
CONTROL_PASSES = ("both", "both-repeat")
VIEWPORT = (520, 420)
ORIGIN = (260, 355)
CROP = (204, 239, 112, 80)
SCALE = 4
RECEIPT = "self_occlusion_pixels.json"


def inject_layer_fault(source: bytes) -> bytes:
    """Move only the diagnostic neutral far paw's paint after the torso."""
    rear = b"  else:paw(far_shoulder,far_tip,shadow,4.4)"
    torso = b'  if not retain_body_part("torso",species,cloth,staff):draw_torso(species,cloth)'
    if any(source.count(site) != 1 for site in (rear, torso)):
        raise ValueError("Far-paw or torso mutation anchor moved or is ambiguous.")
    newline = b"\r\n" if b"\r\n" in source else b"\n"
    return source.replace(rear, rear.replace(b"else:", b"elif not relaxed:"), 1).replace(
        torso, torso + newline + b"  if relaxed:paw(far_shoulder,far_tip,shadow,4.4)", 1,
    )


def stage(root: Path, destination: Path, *, vanilla: bool, reverse_layer: bool) -> dict:
    from tools.build.project_layout import stage_project

    root = root.resolve()
    destination = destination.resolve()
    if destination.is_relative_to(root) or destination.exists():
        raise ValueError("Stage this probe in a new directory outside the repository.")
    changes = subprocess.check_output(
        ["git", "-C", str(root), "status", "--porcelain", "--untracked-files=all",
         "--", "game", "platform/web", FIXTURE], text=True,
    )
    if changes:
        raise ValueError("The probe requires clean tracked production and fixture inputs.")
    revision, tree = subprocess.check_output(
        ["git", "-C", str(root), "rev-parse", "HEAD", "HEAD^{tree}"], text=True,
    ).split()
    stage_project(root, destination, tests=True, ignore=shutil.ignore_patterns(".godot", "__pycache__"))
    artist = destination / ARTIST
    original = artist.read_bytes()
    observed = inject_layer_fault(original) if reverse_layer else original
    if reverse_layer:
        artist.write_bytes(observed)
    source = {
        "source_revision": revision, "source_tree": tree,
        "capture_mode": "vanilla" if vanilla else "isolation",
        "artist_sha256": sha256(original).hexdigest(),
        "observed_artist_sha256": sha256(observed).hexdigest(),
        "fixture_sha256": sha256((destination / FIXTURE).read_bytes()).hexdigest(),
        "mutation": MUTATION if reverse_layer else None,
    }
    (destination / "self_occlusion_source.json").write_text(
        json.dumps(source, indent=2) + "\n", encoding="utf-8",
    )
    return source


def _pass_index(receipt: dict, expected_passes) -> dict:
    if receipt["failures"]:
        raise ValueError("Native self-occlusion rendering reported failures.")
    frames = receipt["frames"]
    index = {(row["part"], row["pass"]): row for row in frames}
    if len(index) != len(frames) or set(index) != {
        (part, name) for part in PARTS for name in expected_passes
    }:
        raise ValueError("Wrong, missing or duplicate self-occlusion passes.")
    draw_frames = [row["draw_frame"] for row in frames]
    if draw_frames != sorted(set(draw_frames)) or not draw_frames or draw_frames[0] <= 0:
        raise ValueError(f"The probe did not observe distinct completed draw frames: {draw_frames}.")
    if any(
        not row["requested_pass"] == row["submitted_pass"] == count
        for count, row in enumerate(frames, 1)
    ):
        raise ValueError("A completed draw frame did not contain the requested painter pass.")
    if any(row["file"] != f"{part}-{name}.png" for (part, name), row in index.items()):
        raise ValueError("Unexpected self-occlusion PNG file name.")
    return index


def _validate_provenance(isolated: dict, vanilla: dict, revision: str | None) -> None:
    source = isolated["source"]
    control = vanilla["source"]
    fields = (
        "source_revision", "source_tree", "artist_sha256", "observed_artist_sha256",
        "fixture_sha256", "mutation",
    )
    if source["capture_mode"] != "isolation" or control["capture_mode"] != "vanilla" or any(
        source[field] != control[field] for field in fields
    ):
        raise ValueError("Diagnostic and pristine capture inputs do not match.")
    if (
        not re.fullmatch(r"[0-9a-f]{40}", source["source_revision"])
        or not re.fullmatch(r"[0-9a-f]{40}", source["source_tree"])
        or any(not re.fullmatch(r"[0-9a-f]{64}", source[field]) for field in fields[2:5])
        or (revision is not None and source["source_revision"] != revision)
        or source["mutation"] not in (None, MUTATION)
        or (source["artist_sha256"] == source["observed_artist_sha256"]) != (source["mutation"] is None)
    ):
        raise ValueError("Stale or invalid self-occlusion source identity.")
    if any(isolated[key] != vanilla[key] for key in ("engine", "adapter", "viewport", "origin", "crop", "scale")):
        raise ValueError("The render engine or diagnostic camera did not match the pristine control.")
    if (
        tuple(isolated["viewport"]) != VIEWPORT or tuple(isolated["origin"]) != ORIGIN
        or tuple(isolated["crop"]) != CROP or isolated["scale"] != SCALE
    ):
        raise ValueError("The probe ran with an unexpected viewport or actor transform.")


def _registration(part: str, baseline, paw_only, parity: bool) -> dict:
    """Compare middle of straight neutral paw to the authored local centerline."""
    pose_corner = {
        "front-far": (6, -26.5), "front-near": (-7, -24),
        "back-far": (-6, -26.5), "back-near": (7, -24),
    }
    local_x, local_y = pose_corner[part]
    expected_x = ORIGIN[0] + SCALE * local_x
    center_y = int(ORIGIN[1] + SCALE * (local_y + 5.25))
    left, _, width, _ = CROP
    centers = []
    for y in range(center_y - 1, center_y + 2):
        changed = [x for x in range(left, left + width)
                   if baseline.rgba[x, y] != paw_only.rgba[x, y]]
        # A straight opaque paw has one interior span. Missing or ambiguous
        # contributors cannot establish registration, even when some pixels match.
        if changed and changed == list(range(changed[0], changed[-1] + 1)):
            centers.append((changed[0] + changed[-1] + 1) * 0.5)
    center = median(centers) if parity and len(centers) == 3 else None
    return {
        "asset_id": "species:2", "part": part, "rule": "GEO37",
        "status": "UNKNOWN" if center is None else "PASS" if abs(center - expected_x) <= 1 else "FAIL",
        "expected_center_x": expected_x, "measured_center_x": center, "tolerance_px": 1,
        "scan_rows": [center_y - 1, center_y, center_y + 1],
        "scope": "Horizontal centerline registration of a neutral direct-painter paw at integer 4× transform.",
        "screenshots_sha256": {
            "background": baseline.artifact_sha256, "paw": paw_only.artifact_sha256,
        },
    }


def analyze(isolation: Path, vanilla: Path, revision: str | None = None) -> dict:
    """Require stable distinguishable pixels and full crop parity with direct production painting."""
    receipts = [json.loads((path / RECEIPT).read_text(encoding="utf-8")) for path in (isolation, vanilla)]
    isolated, control = receipts
    _validate_provenance(isolated, control, revision)
    source = isolated["source"]
    isolated_index, control_index = map(_pass_index, receipts, (PASSES, CONTROL_PASSES))
    left, top, width, height = CROP
    pixels = tuple((x, y) for y in range(top, top + height) for x in range(left, left + width))
    rows, registration = [], []
    for index, part in enumerate(PARTS):
        stamp = FrameStamp(source["source_revision"], part, index, isolated["adapter"], VIEWPORT)
        files = [(isolation / isolated_index[part, name]["file"]) for name in PASSES]
        files += [(vanilla / control_index[part, name]["file"]) for name in CONTROL_PASSES]
        frames = [sample_captured_png(file, stamp, pixels, (left, top)) for file in files]
        if any(len(frame.rgba) != len(pixels) for frame in frames):
            raise ValueError(f"PNG crop does not contain all required pixels for {part}.")
        baseline, paw_only, torso_only, composites, duplicate, pristine, pristine_repeat = frames
        parity = composites.rgba == duplicate.rgba == pristine.rgba == pristine_repeat.rgba
        registration.append(_registration(part, baseline, paw_only, parity))
        owners = {
            pixel: owner for pixel in pixels
            if (owner := isolated_pixel_owner(
                pixel, baseline, paw_only, torso_only, composites, duplicate, ("paw", "torso"),
            )) is not None
        } if parity else {}
        stable = {key: [] for key in ("paw", "torso")}
        for (x, y), owner in owners.items():
            if all(owners.get((x + dx, y + dy)) == owner for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                stable[owner].append((x, y))
        expected = EXPECTED[part.split("-")[1]]
        unexpected = "torso" if expected == "paw" else "paw"
        status = "FAIL" if stable[unexpected] else "PASS" if stable[expected] else "UNKNOWN"
        rows.append({
            "asset_id": "species:2", "part": part, "rule": "GEO33", "status": status,
            "expected_front": expected, "completed_crop_parity": parity,
            "stable_overlap_pixels": {key: len(points) for key, points in stable.items()},
            "counterexamples": stable[unexpected][:12],
            "screenshots_sha256": {f"{file.parent.name}/{file.name}": frame.artifact_sha256
                                   for file, frame in zip(files, frames)},
        })
    return {
        "source_revision": source["source_revision"], "mutation": source["mutation"],
        "engine": isolated["engine"], "adapter": isolated["adapter"],
        "scope": "Neutral species 2 front/back torso and paw attachment layering, direct native painter.",
        "results": rows, "registration": registration,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("--destination", type=Path)
    choice.add_argument("--capture", type=Path)
    parser.add_argument("--pristine-capture", type=Path)
    parser.add_argument("--vanilla", action="store_true")
    parser.add_argument("--reverse-layer", action="store_true")
    parser.add_argument("--revision")
    args = parser.parse_args()
    if args.destination is not None:
        if args.pristine_capture is not None or args.revision is not None:
            parser.error("Pristine capture and revision arguments apply to analysis.")
        root = Path(__file__).resolve().parents[2]
        result = stage(root, args.destination, vanilla=args.vanilla, reverse_layer=args.reverse_layer)
        passed = True
    else:
        if args.pristine_capture is None or args.vanilla or args.revision is None:
            parser.error("Analysis requires pristine capture and exact expected source revision.")
        result = analyze(args.capture, args.pristine_capture, args.revision)
        cases = result["results"]
        if args.reverse_layer:
            if result["mutation"] != MUTATION:
                parser.error("Expected optical evidence from the far-paw layering mutation.")
            result["detected"] = all(
                row["status"] == ("FAIL" if row["part"].endswith("-far") else "PASS")
                for row in cases
            )
            passed = result["detected"]
        else:
            if result["mutation"] is not None:
                parser.error("Mutation captures require --reverse-layer.")
            passed = all(row["status"] == "PASS" for row in cases)
    print(json.dumps(result, indent=2))
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

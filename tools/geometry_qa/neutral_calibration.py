"""Measure the three-species neutral native calibration packet."""

from __future__ import annotations

import argparse
from collections.abc import Mapping
from dataclasses import asdict
from hashlib import sha256
import json
from math import atan2, degrees, dist, isfinite
from pathlib import Path
import re

from .anatomy import skeleton
from .anatomy_capture import AnatomyComparison, POSITION_PX
from .visibility import FrameStamp, sample_captured_png


CAPTURE_OBSERVER = "tests/geometry_qa/capture_neutral_calibration.gd"
SOURCE_ANATOMY = "docs/art-audio/art-scale-contact-011.md#historical-ratio-registry-observed-proposed-accepted"
SPECIES = ("bunny", "fox", "bear")
EXPECTED_FACING = {
    "south": (False, -1), "east": (False, 1), "north": (True, 1), "west": (True, -1),
}
VIEWPORT = (1360, 880)


def _finite(value):
    if type(value) not in (int, float):
        return False
    try:
        return isfinite(value)
    except OverflowError:
        return False


def _point(value):
    if isinstance(value, list) and len(value) == 2 and all(_finite(x) for x in value):
        return tuple(value)
    return None


def _pair_int(value):
    return value if isinstance(value, list) and len(value) == 2 and all(type(x) is int for x in value) else None


def _artifact(directory, record):
    filename = record.get("file")
    expected_sha = record.get("sha256")
    if (
        not isinstance(filename, str) or not re.fullmatch(r"[a-z0-9-]+\.png", filename)
        or not isinstance(expected_sha, str) or not re.fullmatch(r"[0-9a-f]{64}", expected_sha)
    ):
        raise ValueError("Invalid neutral calibration artifact name or digest")
    path = directory / filename
    if path.resolve().parent != directory.resolve() or sha256(path.read_bytes()).hexdigest() != expected_sha:
        raise ValueError(f"Neutral calibration artifact digest mismatch: {filename}")
    return path


def _packet(receipt, directory, source_revision):
    if not isinstance(receipt, Mapping) or not re.fullmatch(r"[0-9a-f]{40}", source_revision):
        raise ValueError("Expected a neutral receipt object and full source revision")
    if receipt.get("schema_version") != 2 or receipt.get("source_revision") != source_revision:
        raise ValueError("Neutral calibration schema or source revision mismatch")
    display = receipt.get("display")
    adapter = receipt.get("adapter")
    engine = receipt.get("engine")
    if (
        not all(isinstance(value, str) and value for value in (display, adapter, engine))
        or display == "headless" or receipt.get("viewport") != list(VIEWPORT)
        or receipt.get("wall_detail") is not False or receipt.get("generated_idle") is not True
        or receipt.get("player_save_used") is not False or type(receipt.get("save_requests")) is not int
        or receipt["save_requests"] != 0
    ):
        raise ValueError("Neutral calibration requires a generated native capture in normal wall mode")
    fixture_sha = receipt.get("fixture_sha256")
    if not isinstance(fixture_sha, str) or not re.fullmatch(r"[0-9a-f]{64}", fixture_sha):
        raise ValueError("Neutral calibration must identify the staged fixture")
    if receipt.get("measurement_scope") not in {
        "visible native composite delta, including any cast shadow",
        "native directional painter delta with the actor left in scene",
    }:
        raise ValueError("Neutral calibration must state the pixel measurement scope")
    frames = receipt.get("frames")
    controls = receipt.get("review_controls")
    if not isinstance(frames, list) or not isinstance(controls, list) or len(controls) != 2:
        raise ValueError("Neutral calibration requires complete frames and two same-scene controls")
    if any(not isinstance(frame, Mapping) for frame in frames):
        raise ValueError("Neutral calibration frame is invalid")
    expected_cases = {
        f"{level}-{facing}-{label}.png"
        for level in ("play", "review") for facing in EXPECTED_FACING
        for label in (("lineup",) if level == "play" else ("lineup", *SPECIES))
    }
    observed_cases = {frame.get("file") for frame in frames if isinstance(frame.get("file"), str)}
    if len(frames) != len(expected_cases) or observed_cases != expected_cases:
        raise ValueError("Neutral calibration species, facing or zoom frame is missing")
    for frame in frames:
        _artifact(directory, frame)
    return frames, controls


def _crop(directory, source_revision, adapter, record):
    if not isinstance(record, Mapping):
        raise ValueError("Neutral measurement crop metadata is invalid")
    origin = _pair_int(record.get("origin_px"))
    size = _pair_int(record.get("size_px"))
    anchor = _point(record.get("anchor_pixels"))
    scale = record.get("art_to_screen")
    frame = record.get("completed_draw_frame")
    if (
        origin is None or size is None or anchor is None or not _finite(scale) or scale <= 0
        or type(frame) is not int or frame <= 0 or min(origin) < 0 or min(size) < 3
        or any(start + length > bound for start, length, bound in zip(origin, size, VIEWPORT))
        or any(not start <= point < start + length for start, length, point in zip(origin, size, anchor))
    ):
        raise ValueError("Neutral measurement crop has invalid bounds, scale, frame or anchor")
    path = _artifact(directory, record)
    stamp = FrameStamp(source_revision, "neutral-calibration", frame, adapter, tuple(size))
    pixels = [(x, y) for y in range(size[1]) for x in range(size[0])]
    image = sample_captured_png(path, stamp, pixels)
    if len(image.rgba) != len(pixels):
        raise ValueError("Neutral measurement crop does not decode to the declared dimensions")
    coordinates = (tuple(origin), tuple(size), anchor, scale)
    return coordinates, image


def _extent(control, control_repeat, active, active_repeat):
    captures = (control, control_repeat, active, active_repeat)
    coordinates = control[0]
    if any(crop[0] != coordinates for crop in captures):
        return None, "Actor and empty repeated crops do not share exact coordinates"
    a, a_repeat, b, b_repeat = (crop[1] for crop in captures)
    if a.stamp.frame >= a_repeat.stamp.frame or b.stamp.frame >= b_repeat.stamp.frame:
        return None, "Control and actor repeat frames must be independently completed"
    if a.rgba != a_repeat.rgba or b.rgba != b_repeat.rgba:
        return None, "Same-scene repeat pixels changed; actor attribution is ambiguous"
    changed = [pixel for pixel, color in b.rgba.items() if color != a.rgba[pixel]]
    if not changed:
        return None, "No visible actor contribution relative to the same scene without the actor"
    (ox, oy), (width, height), (ax, ay), scale = coordinates
    x0, x1 = min(x for x, _ in changed), max(x for x, _ in changed)
    y0, y1 = min(y for _, y in changed), max(y for _, y in changed)
    if x0 == 0 or y0 == 0 or x1 == width - 1 or y1 == height - 1:
        return None, "Visible changes reach a measurement crop edge"
    # Treat pixel boxes as half-open. Report sampling granularity separately
    # from geometric tolerance, and keep the cast shadow in this visible delta.
    return {
        "pixel_bounds_xyxy": [ox + x0, oy + y0, ox + x1 + 1, oy + y1 + 1],
        "changed_px": len(changed),
        "width_art": (x1 + 1 - x0) / scale,
        "height_art": (y1 + 1 - y0) / scale,
        "above_anchor_interval_art": [(ay - oy - y0 - 1) / scale, (ay - oy - y0) / scale],
        "below_anchor_art": (oy + y1 + 1 - ay) / scale,
        "art_unit_per_screen_px": 1 / scale,
        "actor_crop_sha256": b.artifact_sha256,
        "empty_crop_sha256": a.artifact_sha256,
    }, ""


def _limb_vector(anchors, first, second):
    p = anchors[first]
    q = anchors[second]
    return q[0] - p[0], q[1] - p[1]


def measure_neutral(receipt, directory, *, expected_source_revision):
    """Return measured native observations with unresolved aesthetic criteria."""
    frames, raw_controls = _packet(receipt, directory, expected_source_revision)
    adapter = receipt["adapter"]
    controls = [_crop(directory, expected_source_revision, adapter, row) for row in raw_controls]
    results = []
    silhouettes = []
    normalized_scale = None
    fixed_anchor = None
    for frame in frames:
        level, facing, label = frame["file"].removesuffix(".png").split("-")
        if frame.get("facing") != facing or frame.get("zoom_review_level") != level:
            raise ValueError("Neutral frame case label does not agree with its metadata")
        actors = frame.get("actors")
        if not isinstance(actors, list) or any(not isinstance(actor, Mapping) for actor in actors):
            raise ValueError("Neutral frame actors are invalid")
        expected_species = list(SPECIES) if label == "lineup" else [label]
        if [actor.get("species") for actor in actors] != expected_species:
            raise ValueError("Neutral frame species do not match the arranged case")
        if frame.get("wall_detail", False) is not False:
            raise ValueError("Unexpected wall mode in neutral calibration")
        zoom, ui_scale = frame.get("zoom"), frame.get("ui_scale")
        if not all(_finite(value) and value > 0 for value in (zoom, ui_scale)):
            raise ValueError("Neutral frame has invalid presentation scale")
        if label == "lineup":
            tiles = [_point(actor.get("anchor_tiles")) for actor in actors]
            if any(tile is None for tile in tiles) or len({sum(tile) for tile in tiles}) != 1:
                raise ValueError("Neutral lineup ground anchors do not share one depth")
        invalid = False
        for actor in actors:
            geometry = actor.get("geometry")
            fields = ("walking", "action", "seat_mix", "facing_back", "mirror")
            actual = {key: geometry.get(key) for key in fields} if isinstance(geometry, Mapping) else {}
            back, mirror = EXPECTED_FACING[facing]
            expected = dict(zip(fields, (False, "idle", 0, back, mirror)))
            matches = (
                actual.get("walking") is False and actual.get("facing_back") is back
                and type(actual.get("mirror")) in (int, float) and actual == expected
            )
            if not matches:
                invalid = True
                results.append(AnatomyComparison(
                    f"species:{SPECIES.index(actor['species'])}", "GEO21",
                    f"{level}/{facing}/{label}/pose-witness", "FAIL",
                    actual, expected, frame["file"],
                    "The completed frame did not submit the requested neutral pose and facing.",
                    True,
                ))
        if label == "lineup" or invalid:
            continue
        actor = actors[0]
        anchor = _point(actor.get("anchor_pixels"))
        if anchor is None:
            raise ValueError("Neutral review anchor is missing")
        scale = zoom * ui_scale
        if fixed_anchor is None:
            fixed_anchor, normalized_scale = anchor, scale
        if dist(anchor, fixed_anchor) > POSITION_PX or abs(scale - normalized_scale) > POSITION_PX:
            raise ValueError("Neutral review solos must share a screen anchor and art scale")
        asset_id = f"species:{SPECIES.index(label)}"
        case = f"neutral/{facing}"

        def record(rule, subject, status, measured, expected, evidence, reason="", *, probe=False):
            results.append(AnatomyComparison(
                asset_id, rule, f"{case}/{subject}", status, measured, expected, evidence, reason, probe,
            ))

        crops = [_crop(directory, expected_source_revision, adapter, frame.get(key))
                 for key in ("measurement", "measurement_repeat")]
        pair = frame.get("body_hidden_controls")
        if receipt["measurement_scope"] == "native directional painter delta with the actor left in scene":
            if not isinstance(pair, list) or len(pair) != 2:
                raise ValueError("Both directional-painter control frames are required")
            comparisons = [_crop(directory, expected_source_revision, adapter, item) for item in pair]
        else:
            comparisons = controls
        bounds, issue = _extent(*comparisons, *crops)
        if bounds is not None:
            silhouettes.append({"species": label, "facing": facing, **bounds})
        record("GEO06", "visible-extent", "UNKNOWN", bounds,
               "Appropriate approved neutral silhouette reference and measurement bands",
               frame["file"], issue or "Directional painter extent measured; visual size acceptance remains open")

        raw = actor["geometry"].get("near_far_anchors")
        if not isinstance(raw, Mapping):
            raise ValueError("Neutral painter anchor collection is missing")
        anchors = {name: point for name, coords in raw.items() if (point := _point(coords)) is not None}
        metrics = {}
        angles = {}
        for side in ("near", "far"):
            for limb, start, end, expected_length in (("arm", "shoulder", "hand", 10.5), ("leg", "hip", "foot", 9.5)):
                first, second = f"{side}_{start}", f"{side}_{end}"
                graph = skeleton(anchors, {first: None, second: first}, POSITION_PX)
                status = "UNKNOWN" if graph.passed is None else "PASS" if graph.passed else "FAIL"
                record("GEO21", f"{side}/{limb}/local-link", status, graph.measured, graph.expected,
                       CAPTURE_OBSERVER, "One or both projected anchors missing" if graph.passed is None else "", probe=True)
                measured = None
                if first in anchors and second in anchors:
                    measured = dist(anchors[first], anchors[second])
                    dx, dy = _limb_vector(anchors, first, second)
                    if measured > POSITION_PX:
                        angles[f"{side}_{limb}_segment_deg"] = degrees(atan2(dx, dy))
                metrics[f"{side}_{limb}_length_art"] = measured
                status = "UNKNOWN" if measured is None else "PASS" if abs(measured - expected_length) <= POSITION_PX else "FAIL"
                record("GEO24", f"{side}/{limb}/projected-length", status, measured,
                       {"authored_neutral_length_art": expected_length, "coordinate_rounding_art": POSITION_PX},
                       SOURCE_ANATOMY, "One or both projected anchors missing" if measured is None else "", probe=True)
            shoulder, hip = f"{side}_shoulder", f"{side}_hip"
            if shoulder in anchors and hip in anchors:
                metrics[f"{side}_shoulder_to_hip_art"] = dist(anchors[shoulder], anchors[hip])
        for part in ("shoulder", "hip"):
            near, far = f"near_{part}", f"far_{part}"
            if near in anchors and far in anchors:
                metrics[f"{part}_span_art"] = dist(anchors[near], anchors[far])
        record("GEO22", "body-proportions", "UNKNOWN", metrics,
               "Approved species and facing-specific neutral proportions", CAPTURE_OBSERVER,
               "Landmark distances measured; anatomical proportion ranges remain open")
        record("GEO23", "joint-angles", "UNKNOWN", angles,
               "Reviewed neutral segment tilt ranges for the visible shoulder–hand and hip–foot axes", CAPTURE_OBSERVER,
               "Segment tilts from screen-down are available. Neutral arm and leg drawings do not expose intermediate joints.")
    statuses = {item.status for item in results if item.probe}
    capture_status = "FAIL" if "FAIL" in statuses else "PASS" if statuses == {"PASS"} and len(silhouettes) == 12 else "UNKNOWN"
    return {
        "source_revision": expected_source_revision,
        "fixture_sha256": receipt["fixture_sha256"],
        "probe_status": capture_status,
        "scope": receipt["measurement_scope"],
        "review_scale_art_to_screen": normalized_scale,
        "silhouettes": silhouettes,
        "findings": [asdict(item) for item in results],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture-directory", type=Path, required=True)
    parser.add_argument("--source-revision", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    receipt = json.loads((args.capture_directory / "neutral.json").read_text(encoding="utf-8"))
    result = measure_neutral(receipt, args.capture_directory, expected_source_revision=args.source_revision)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"Neutral calibration {result['probe_status']}: {len(result['silhouettes'])}/12 stable visual measurements")
    return int(result["probe_status"] != "PASS")


if __name__ == "__main__":
    raise SystemExit(main())

"""Evaluate staged native chef geometry against scoped independent contracts."""

from __future__ import annotations

import argparse
from collections.abc import Mapping
from dataclasses import asdict, dataclass
import json
from math import dist, isfinite, pi
from pathlib import Path
import re

from .anatomy import Band, BodyMeasure, JointLimit, contacts, joint_limit, proportions, skeleton


CAPTURE_MARKER = "GEOMETRY_QA_CHARACTER_ANCHORS "
CAPTURE_OBSERVER = "tests/geometry_qa/capture_character_anchors.gd"
FIXTURE_ID = "generated-cafe-cooking"
SOURCE_ANATOMY = "docs/art-audio/art-scale-contact-011.md#shared-contact-geometry"
SOURCE_CONTACT = "tests/presentation/test_gentle_cooking.gd"
POSITION_PX = 0.001  # Binary32 painter coordinates and a short frame translation.
CONTACT_PX = 0.5  # Existing whole-hand silhouette fixture margin.
TIME_SECONDS = 0.000001
SAMPLE_STEP = 0.025
SAMPLE_COUNT = 13


def elbow_bend(points, action, limb, mirror):
    """Signed projected branch only. The full angle domain grants no art limits."""
    expected = {"action": action, "limb": limb, "plane": "screen y down", "mirror": mirror}
    if (limb not in ("near", "far") or mirror not in (-1, 1)
            or not all(k in points for k in ("shoulder", "elbow", "hand"))):
        return None, "missing arm or facing", expected
    if action in ("cooking", "cooking_fallback", "collecting_plate"):
        # The hanging elbow lies below the shoulder-hand chord. Its signed
        # side reverses when the wrist crosses the shoulder, even on one arm.
        dx = points["hand"][0] - points["shoulder"][0]
        if abs(dx) <= POSITION_PX:
            return None, "vertical chord has no lower branch", expected
        side = 1 if dx > 0 else -1
    elif action in ("washing", "dropping_dishes"):
        # Opposing grips stay on their own branch through a wrist crossing.
        side = 1 if limb == "near" else -1
    else:
        return None, "undeclared joint plane", expected
    screen = {k: (mirror * points[k][0], points[k][1]) for k in ("shoulder", "elbow", "hand")}
    expected["side"] = side * mirror
    result = joint_limit(screen, JointLimit("shoulder", "elbow", "hand", Band(0, pi), side * mirror),
                         length_tolerance=POSITION_PX, angle_tolerance=1e-6)
    return result.passed, {"joint": result.measured, "screen_px": screen}, expected


@dataclass(frozen=True)
class AnatomyComparison:
    asset_id: str
    rule: str
    case: str
    status: str
    measured: object
    expected: object
    evidence: str
    reason: str = ""
    probe: bool = True


def _number(value):
    if type(value) not in (int, float):
        return None
    try:
        return value if isfinite(value) else None
    except OverflowError:
        return None


def _mapping(value):
    return value if isinstance(value, Mapping) else {}


def _point(value):
    if isinstance(value, list) and len(value) == 2 and all(_number(x) is not None for x in value):
        return tuple(value)
    return None


def _points(group):
    return {
        name: point for name, value in _mapping(group).items()
        if (point := _point(value)) is not None
    }


def _position(points, offset, name):
    point = points.get(name)
    if point is None or offset is None:
        return None
    return point[0] + offset[0], point[1] + offset[1]


def _exact_length(points, first, second, expected):
    return proportions(points, {
        "length": BodyMeasure((first, second), Band(expected, expected)),
    }, length_tolerance=POSITION_PX, ratio_tolerance=0)["length"]


def _frames(receipt, source_revision):
    if not isinstance(receipt, Mapping) or not re.fullmatch(r"[0-9a-f]{40}", source_revision):
        raise ValueError("Expected native receipt object and a full exact source revision")
    if receipt.get("schema_version") != 2 or receipt.get("fixture") != FIXTURE_ID:
        raise ValueError("Invalid or unsupported anatomy capture schema")
    if receipt.get("source_revision") != source_revision:
        raise ValueError("Anatomy capture source revision mismatch")
    display = receipt.get("display_server")
    engine = receipt.get("engine_version")
    if not isinstance(display, str) or not display or display == "headless" or not isinstance(engine, str) or not engine:
        raise ValueError("Anatomy capture requires the native Godot renderer")
    if (
        receipt.get("observation") != "production_directional_character_draw_return"
        or receipt.get("actor_anchors_space") != "artist-local projected pixels before draw transform"
        or receipt.get("grip_anchors_space") != "body-local projected pixels before draw transform"
        or receipt.get("support_anchors_space") != "actor-relative unmirrored projected pixels"
        or receipt.get("viewport_pixels") != [1360, 880]
    ):
        raise ValueError("Anatomy capture coordinate convention or viewport mismatch")
    if (
        receipt.get("player_save_used") is not False or type(receipt.get("save_requests")) is not int
        or receipt["save_requests"] != 0 or receipt.get("errors") != []
    ):
        raise ValueError("Anatomy capture is not an error-free generated scene")
    if receipt.get("sample_step_seconds") != SAMPLE_STEP:
        raise ValueError("Unexpected step in anatomy capture")
    samples = receipt.get("samples")
    if not isinstance(samples, list) or len(samples) != 1 + SAMPLE_COUNT:
        raise ValueError("Anatomy capture requires a neutral frame and thirteen cooking frames")
    rows = []
    previous_frame = 0
    for index, frame in enumerate(samples):
        frame = _mapping(frame)
        phase = "neutral" if index == 0 else "cooking"
        draw_frame = frame.get("completed_draw_frame")
        if frame.get("phase") != phase or type(draw_frame) is not int or draw_frame <= previous_frame:
            raise ValueError("Anatomy capture phase or completed-frame ordering is invalid")
        if index and (type(frame.get("sample")) is not int or frame["sample"] != index - 1):
            raise ValueError("Anatomy capture cooking sample order is invalid")
        previous_frame = draw_frame
        actors = frame.get("actors")
        if not isinstance(actors, list) or any(not isinstance(actor, Mapping) for actor in actors):
            raise ValueError("Anatomy capture actor list is missing or invalid")
        base = [actor for actor in actors if actor.get("reach_overlay") is False]
        if len(base) != 1:
            raise ValueError("Anatomy capture requires exactly one base chef per frame")
        actor = base[0]
        actions = {"idle", "standby"} if phase == "neutral" else {"cooking"}
        species = actor.get("species_index")
        if (
            actor.get("role") != "chef" or not isinstance(actor.get("action"), str) or actor["action"] not in actions
            or type(species) is not int or species < 0
        ):
            raise ValueError("Anatomy capture chef identity or action is invalid")
        if rows and rows[0][1]["species_index"] != species:
            raise ValueError("Anatomy capture mixed different species across frames")
        rows.append((frame, actor))
    return rows


def compare_anatomy(receipt, *, expected_source_revision):
    """Return scoped checks. Unmeasured physical anatomy remains UNKNOWN."""
    frames = _frames(receipt, expected_source_revision)
    asset = f"species:{frames[0][1]['species_index']}"
    outcomes = []

    def record(rule, case, passed, measured, expected, evidence, reason="", *, probe=True):
        status = "UNKNOWN" if passed is None else "PASS" if passed else "FAIL"
        if passed is None and not reason:
            reason = "Required projected anchors or calibration are missing"
        outcomes.append(AnatomyComparison(asset, rule, case, status, measured, expected, evidence, reason, probe))

    def length(rule, case, points, first, second, expected):
        result = _exact_length(points, first, second, expected)
        record(rule, case, result.passed, result.measured,
               {"length_px": expected, "tolerance_px": POSITION_PX}, SOURCE_ANATOMY)

    neutral = _points(frames[0][1].get("anchors"))
    for side in ("near", "far"):
        for limb, proximal, distal in (("arm", "shoulder", "hand"), ("leg", "hip", "foot")):
            chain = {
                f"{side}_{proximal}": None,
                f"{side}_{distal}": f"{side}_{proximal}",
            }
            result = skeleton(neutral, chain, POSITION_PX)
            record("GEO21", f"neutral/{side}/{limb}/local-link", result.passed,
                   result.measured, result.expected, CAPTURE_OBSERVER)
        length("GEO24", f"neutral/{side}/compact-arm", neutral,
               f"{side}_shoulder", f"{side}_hand", 10.5)

    previous_cooking_seconds = None
    for index, (frame, actor) in enumerate(frames[1:]):
        prefix = f"cooking/{index}"
        points = _points(actor.get("anchors"))
        grip = _points(actor.get("grip"))
        grip_origin = _point(actor.get("grip_origin"))
        input_target = _point(actor.get("grip_target_input"))
        hand = _position(grip, grip_origin, "hand")
        shoulder = _position(grip, grip_origin, "shoulder")
        target = _position(grip, grip_origin, "grip_target")
        side = actor.get("grip_side")
        selected_hand = points.get(f"{side}_hand") if side in ("near", "far") else None
        selected_shoulder = points.get(f"{side}_shoulder") if side in ("near", "far") else None
        result = skeleton(grip, {"shoulder": None, "elbow": "shoulder", "hand": "elbow"}, POSITION_PX)
        record("GEO21", f"{prefix}/local-arm-chain", result.passed, result.measured, result.expected, CAPTURE_OBSERVER)
        passed, measured, expected = elbow_bend(grip, "cooking", side, _number(actor.get("mirror")))
        record("GEO23", f"{prefix}/bend", passed, measured, expected, CAPTURE_OBSERVER)
        length("GEO24", f"{prefix}/upper-arm", grip, "shoulder", "elbow", 5.5)
        length("GEO24", f"{prefix}/forearm", grip, "elbow", "hand", 6.5)

        # Triangle inequality gives a necessary radial condition. It leaves
        # joint-angle limits and workspace obstacles to their own rules.
        radius = None if shoulder is None or input_target is None else dist(shoulder, input_target)
        reachable = radius is not None and Band(1.0, 12.0).contains(radius, CONTACT_PX)
        record("GEO26", f"{prefix}/radial-reach", reachable if radius is not None else None,
               radius, {"radius_px": [1.0, 12.0], "tolerance_px": CONTACT_PX}, SOURCE_ANATOMY)
        values = {
            "hand": hand, "reach_input": input_target, "painter_target": target,
            "exported_hand": selected_hand, "shoulder": shoulder, "exported_shoulder": selected_shoulder,
        }
        result = contacts({name: value for name, value in values.items() if value is not None}, {
            "grip_to_requested_handle": ("hand", "reach_input", CONTACT_PX),
            "painter_target_to_requested_handle": ("painter_target", "reach_input", POSITION_PX),
            "grip_to_exported_hand": ("hand", "exported_hand", POSITION_PX),
            "grip_shoulder_to_exported_shoulder": ("shoulder", "exported_shoulder", POSITION_PX),
        })
        record("GEO27", f"{prefix}/handle-anchor", result.passed, result.measured, result.expected, SOURCE_CONTACT)

        clock = _number(actor.get("cooking_seconds"))
        source_clock = _number(frame.get("job_elapsed_seconds"))
        delta = clock - previous_cooking_seconds if clock is not None and previous_cooking_seconds is not None else None
        error = abs(clock - source_clock) if clock is not None and source_clock is not None else None
        valid = None
        if error is not None and (index == 0 or delta is not None):
            valid = clock >= 0 and error <= TIME_SECONDS
            if delta is not None:
                valid = valid and abs(delta - SAMPLE_STEP) <= TIME_SECONDS
        record("GEO28", f"{prefix}/fixed-step-clock", valid,
               {"clock_delta_seconds": delta, "renderer_to_job_clock_error_seconds": error},
               {"step_seconds": SAMPLE_STEP, "tolerance_seconds": TIME_SECONDS}, CAPTURE_OBSERVER)
        previous_cooking_seconds = clock

        slots = _mapping(actor.get("shoe_slots"))
        slot_pair = [slots.get("near"), slots.get("far")]
        valid_slots = None
        if all(isinstance(slot, str) and slot in {"left", "right"} for slot in slot_pair):
            valid_slots = slot_pair[0] != slot_pair[1]
        record("GEO30", f"{prefix}/distinct-support-slots", valid_slots,
               slot_pair, {"left_and_right_once": True}, CAPTURE_OBSERVER)
        for shoe in ("near", "far"):
            slot = slots.get(shoe)
            support = _mapping(_mapping(actor.get("support")).get(slot)) if slot in ("left", "right") else {}
            ground = _point(support.get("ground"))
            origin = _point(actor.get("position"))
            observed = points.get(f"{shoe}_shoe")
            mirror = _number(actor.get("mirror"))
            planted = support.get("planted") is True
            gap = None
            if planted and ground is not None and origin is not None and observed is not None and mirror in (-1, 1):
                gap = dist(observed, (origin[0] + mirror * ground[0], origin[1] + ground[1]))
            record("GEO30", f"{prefix}/{shoe}-planted-anchor", gap <= POSITION_PX if gap is not None else None,
                   gap, {"projected_contact_margin_px": POSITION_PX}, CAPTURE_OBSERVER,
                   "No measured planted shoe reference for this sample" if gap is None else "",
                   probe=support.get("planted") is not False)

    for rule, case, reason in (
        ("GEO21", "complete-skeleton", "Full hierarchy of visible anchors and attachment transforms requires review"),
        ("GEO22", "species-proportions", "No independently approved species head, torso and limb proportions"),
        ("GEO23", "species-joint-limits", "No independently approved projected joint limits by facing and action"),
        ("GEO24", "all-pose-limbs", "One grip and one neutral frame leave other poses and foreshortening unmeasured"),
        ("GEO25", "body-envelope", "Anchor receipt contains no authorized contours or collision envelopes"),
        ("GEO26", "workspace-reach", "Radial reach leaves joint limits and obstacles unmeasured"),
        ("GEO27", "surface-contacts", "Paint anchor receipt leaves rendered contact and non-cooking interactions unmeasured"),
        ("GEO28", "continuous-motion", "Four clock samples leave continuous visual motion unmeasured"),
        ("GEO29", "swept-volume", "No colliding envelopes or continuous path evidence in this receipt"),
        ("GEO30", "balance-and-floor", "Shoe centers leave sole contours, floor planes and balance unmeasured"),
    ):
        record(rule, case, None, None, case, CAPTURE_OBSERVER, reason, probe=False)
    return tuple(outcomes)


def probe_status(rows):
    """Rank scoped observations separately from unqualified full-rule coverage."""
    observed = [row for row in rows if row.probe]
    if any(row.status == "FAIL" for row in observed):
        return "FAIL"
    if not observed or any(row.status == "UNKNOWN" for row in observed):
        return "UNKNOWN"
    shoe_sides = {
        row.case.split("/")[-1] for row in observed
        if row.rule == "GEO30" and row.status == "PASS"
    }
    return "PASS" if {"near-planted-anchor", "far-planted-anchor"} <= shoe_sides else "UNKNOWN"


def load_capture(log):
    candidates = [line.removeprefix(CAPTURE_MARKER) for line in log.splitlines() if line.startswith(CAPTURE_MARKER)]
    if len(candidates) != 1:
        raise ValueError("Expected exactly one native anatomy capture marker")
    return json.loads(candidates[0])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--log", type=Path, required=True)
    parser.add_argument("--source-revision", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    log = args.log.read_text(encoding="utf-8")
    if any(line.lstrip().startswith(("ERROR:", "SCRIPT ERROR:")) for line in log.splitlines()):
        raise ValueError("Native anatomy log contains a Godot execution error")
    rows = compare_anatomy(load_capture(log), expected_source_revision=args.source_revision)
    status = probe_status(rows)
    args.output.write_text(json.dumps({
        "source_revision": args.source_revision,
        "fixture": FIXTURE_ID,
        "probe_status": status,
        "findings": [asdict(row) for row in rows],
    }, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return int(status != "PASS")


if __name__ == "__main__":
    raise SystemExit(main())

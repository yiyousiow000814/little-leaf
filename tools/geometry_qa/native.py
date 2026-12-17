"""Capture production coordinate APIs in a disposable engine project."""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import shutil
from tempfile import TemporaryDirectory, gettempdir

from .coordinates import CAPTURE_MARKER, CAPTURE_OBSERVER, compare_coordinates


@dataclass(frozen=True)
class Mutation:
    id: str
    path: str
    before: bytes
    after: bytes
    rule: str
    case: str

    def inject(self, source):
        if source.count(self.before) != 1:
            raise ValueError(f"{self.id}: production mutation anchor is missing or ambiguous")
        return source.replace(self.before, self.after, 1)


MUTATIONS = (
    Mutation(
        "wall detail unit scale", "scripts/rendering/illustrated_cafe.gd",
        b"tile*=1.55", b"tile*=1.54", "GEO02", "camera/wall_detail/tile",
    ),
    Mutation(
        "projection angle", "scripts/rendering/illustrated_cafe.gd",
        b"(x+z)*tile.y)-Vector2(0,h*ui_scale",
        b"(x+z)*tile.y*0.85)-Vector2(0,h*ui_scale", "GEO03", "camera/landscape/projection",
    ),
    Mutation(
        "coordinate or unit conversion", "scripts/rendering/kitchen_worktop_geometry.gd",
        b"const WORKTOP_HEIGHT := 20.0", b"const WORKTOP_HEIGHT := 21.0", "GEO02", "heights/kitchen",
    ),
    Mutation(
        "rotation origin", "scripts/rendering/illustrated_furniture.gd",
        b"var q=Vector2(x,z).rotated(turn*PI/2.0)",
        b"var q=Vector2(x-.125,z).rotated(turn*PI/2.0)+Vector2(.125,0)",
        "GEO05", "furniture/plain/1/pivot",
    ),
    Mutation(
        "picking region", "scripts/rendering/illustrated_cafe.gd",
        b"return Vector2i(screen_to_world(p).floor())",
        b"return Vector2i(screen_to_world(p))", "GEO38", "picking/ground_cells",
    ),
    Mutation(
        "camera resize anchoring", "scripts/rendering/illustrated_cafe.gd",
        b"pan_offset+=inspection.get_center()-iso(resize_anchor.x,resize_anchor.y)",
        b"pan_offset+=(inspection.get_center()-iso(resize_anchor.x,resize_anchor.y))*.5",
        "GEO36", "transition/resize_anchors",
    ),
)


SPATIAL_MUTATIONS = (
    Mutation(
        "footprint: wrong dining rotation", "scripts/gameplay/cafe_dining_sets.gd",
        b"var direction:Vector2i=DIRECTIONS[posmod(rot,4)]",
        b"var direction:Vector2i=DIRECTIONS[posmod(rot+1,4)]",
        "GEO16", "dining/table_set/0/preview",
    ),
    Mutation(
        "collision: segment crosses solid wall", "scripts/core/cafe_model.gd",
        b"return _wall_collision.crosses(a,b)", b"return false", "GEO18", "door/wall_cross",
    ),
    Mutation(
        "clearance: actor cannot pass plant", "scripts/core/cafe_model.gd",
        b"const STAFF_PLACEMENT_RADIUS := 0.30", b"const STAFF_PLACEMENT_RADIUS := 0.36",
        "GEO18", "clearance/plant_body_clear",
    ),
    Mutation(
        "footprint: displaced single preview", "scripts/core/cafe_model.gd",
        b'return [{"id":id if id>=0 else -100,"kind":kind,"x":x,"z":z,"rot":rot}]',
        b'return [{"id":id if id>=0 else -100,"kind":kind,"x":x+1,"z":z,"rot":rot}]',
        "GEO16", "tile/plant/0/preview",
    ),
    Mutation(
        "clearance: walkable rug blocks actor placement", "scripts/core/cafe_model.gd",
        b'if str(part.kind)=="rug":continue', b'if str(part.kind)=="invalid_rug":continue',
        "GEO18", "clearance/rug_body_overlap",
    ),
    Mutation(
        "navigation: ignore wall edges in point routes", "scripts/core/cafe_model.gd",
        b" and (built_walls.is_empty() or not edge_blocked(current,next)):\n\t\t\t\tprevious[next] = current",
        b":\n\t\t\t\tprevious[next] = current",
        "GEO20", "routes/closed_partition",
    ),
)

ASSEMBLY_MUTATIONS = (
    Mutation(
        "dimensions: shortened door aperture", "scripts/gameplay/cafe_wall_openings.gd",
        b"center+direction*float(attachment.width)*.5", b"center+direction*float(attachment.width)*.48",
        "GEO06", "hosted/x/door/aperture",
    ),
    Mutation(
        "support: grate penetrates the pan", "scripts/rendering/illustrated_furniture.gd",
        b"point(q.x*PAN_WIDTH,q.y*PAN_WIDTH,34)", b"point(q.x*PAN_WIDTH,q.y*PAN_WIDTH,35)",
        "GEO13", "stove/0/grate-support",
    ),
    Mutation(
        "assembly: dining seat on the wrong side", "scripts/gameplay/cafe_dining_sets.gd",
        b'"x":x+direction.x', b'"x":x-direction.x', "GEO15", "dining/table_set/1/members",
    ),
    Mutation(
        "assembly: detached dining seat accepted", "scripts/gameplay/cafe_dining_sets.gd",
        b" or orientation(table,seat)!=rot:", b":", "GEO15", "dining/table_set/0/binding",
    ),
)

DRINK_MUTATIONS = (
    Mutation(
        "containment: liquid wider than vessel", "scripts/rendering/illustrated_cafe.gd",
        b"var wide=2.3+.7*level", b"var wide=5.5+.7*level",
        "GEO19", "drinks/2/shallow/liquid_envelope",
    ),
    Mutation(
        "containment: stream misses cup", "scripts/rendering/illustrated_cafe.gd",
        b"line(rim-Vector2(0,.5),rim+Vector2(0,1.3)", b"line(rim-Vector2(-6,.5),rim+Vector2(6,1.3)",
        "GEO19", "drinks/0/half/rim_entry",
    ),
)


# Reverse only the perpendicular component of the elbow. Neither endpoint
# nor either circle radius changes. The sink solver serves both dish actions.
BEND_MUTATIONS = (
    Mutation("reflected cooking elbow", "scripts/rendering/cooking_tool_pose.gd",
             b"elbow=shoulder+axis*along+side*bend", b"elbow=shoulder+axis*along-side*bend",
             "GEO23", "calibration/cooking/0/turn-0/0s/bend"),
    Mutation("reflected pickup elbow", "scripts/rendering/directional_character_art.gd",
             b"elbow=shoulder+axis*along+side*bend", b"elbow=shoulder+axis*along-side*bend",
             "GEO23", "calibration/collecting_plate/turn-2/2/10/selected/bend"),
    Mutation("reflected sink elbows", "scripts/rendering/cafe_sink_wash_art.gd",
             b"elbow=shoulder+axis*distance*.5+bend", b"elbow=shoulder+axis*distance*.5-bend",
             "GEO23", "calibration/washing/turn-1/1/7/far/bend"),
    Mutation("reflected spatula elbow", "scripts/rendering/cooking_tool_pose.gd",
             b"elbow=shoulder+arm_axis*along+below*bend", b"elbow=shoulder+arm_axis*along-below*bend",
             "GEO23", "calibration/cooking_fallback/east/default/0/0/bend"),
    Mutation("shortened spatula reach", "scripts/rendering/cooking_tool_pose.gd",
             b"var reach=float(motion.reach)", b"var reach=float(motion.reach)-.1",
             "GEO23", "calibration/cooking_fallback/east/default/0/0/angle"),
    Mutation("detached washing rim", "scripts/rendering/illustrated_cafe.gd",
             b"outlined_ellipse(at,Vector2(14.0,6.4)", b"outlined_ellipse(at+Vector2(40,0),Vector2(14.0,6.4)",
             "GEO27", "calibration/washing/turn-0/0/lifted-rim"),
)

SWEEP_MUTATIONS = (
    Mutation("brush misses visible peel", "scripts/rendering/illustrated_cafe.gd",
             b"var brush:Vector2=at+pose.brush", b"var brush:Vector2=at+pose.brush+Vector2(60,0)",
             "GEO27", "sweeping/north/last-contact"),
)


def mutation_suite(suite):
    if suite == "bend":
        from . import calibration_spatial as spatial
        return spatial.CAPTURE_OBSERVER, spatial.CAPTURE_MARKER, spatial.compare_calibration_spatial, BEND_MUTATIONS
    if suite == "sweep":
        from . import sweep_runtime as sweep
        return sweep.CAPTURE_OBSERVER, sweep.CAPTURE_MARKER, sweep.compare_sweep, SWEEP_MUTATIONS
    if suite == "coordinate":
        return CAPTURE_OBSERVER, CAPTURE_MARKER, compare_coordinates, MUTATIONS
    if suite == "assembly":
        from . import assembly_runtime

        def assembly_checks(payload, *, expected_source_revision):
            return tuple(
                MutationCheck(row.rule, row.case, row.check.passed, row.check.measured, row.check.expected)
                for row in assembly_runtime.compare_assembly(payload, expected_source_revision)
            )

        return assembly_runtime.CAPTURE_OBSERVER, assembly_runtime.CAPTURE_MARKER, assembly_checks, ASSEMBLY_MUTATIONS
    if suite == "spatial":
        from . import spatial_runtime
        return spatial_runtime.CAPTURE_OBSERVER, spatial_runtime.CAPTURE_MARKER, spatial_runtime.compare_spatial, SPATIAL_MUTATIONS
    if suite == "drinks":
        from . import spatial_drinks
        return spatial_drinks.CAPTURE_OBSERVER, spatial_drinks.CAPTURE_MARKER, spatial_drinks.compare_drinks, DRINK_MUTATIONS
    raise ValueError(f"Invalid geometry mutation suite: {suite}")


@dataclass(frozen=True)
class MutationCheck:
    rule: str
    case: str
    passed: bool | None
    measured: object
    expected: object

    @property
    def status(self):
        return "UNKNOWN" if self.passed is None else "PASS" if self.passed else "FAIL"


def _run(command, log, env, timeout):
    with log.open("wb") as output:
        result = subprocess.run(
            command, stdout=output, stderr=subprocess.STDOUT, env=env, timeout=timeout,
        )
    lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
    if result.returncode or any(line.lstrip().startswith(("ERROR:", "SCRIPT ERROR:")) for line in lines):
        print("\n".join(lines[-24:]), flush=True)
        raise RuntimeError(f"Godot failed or reported an error. See {log}")
    return lines


def _capture(command, output, env, revision, observer=CAPTURE_OBSERVER, marker=CAPTURE_MARKER, args=()):
    lines = _run(command + ["--script", "res://" + observer, *args], output, env, 90)
    captures = [line.removeprefix(marker) for line in lines if line.startswith(marker)]
    if len(captures) != 1:
        raise RuntimeError(f"Expected one capture from {observer}. See {output}")
    receipt = json.loads(captures[0])
    if receipt.get("source_revision") != revision:
        raise RuntimeError("Godot returned an unexpected source revision.")
    return receipt


def verify_action_fault(suite, mutation, control, comparisons):
    """Require every intended fault and preserve unrelated controls during offline replay too."""
    action = mutation.case.split("/")[1]
    actions = ("washing", "dropping_dishes") if action == "washing" else (action,)
    metric = mutation.case.split("/")[-1]
    expected = {case for rule, case in control if rule == mutation.rule and case.endswith("/" + metric)
                and (suite == "sweep" or case.split("/")[1] in actions)}
    actual = {row.case for row in comparisons if row.status == "FAIL" and row.rule == mutation.rule}
    if (not expected or expected != actual or {(row.rule, row.case) for row in comparisons} != set(control)
            or any(row.status == "UNKNOWN" or (row.status == "FAIL" and row.rule != mutation.rule)
                   for row in comparisons)):
        raise ValueError(f"{mutation.id}: expected only {len(expected)} {metric} faults, "
                           f"found {len(actual)} failures. Check the captured mutation.")
    return len(actual)


def _verify_exact_faults(mutation, control, comparisons, failures, scope):
    if (not failures.issubset(control) or len(comparisons) != len(control)
            or {(r.rule, r.case) for r in comparisons} != set(control)
            or any(r.status != ("FAIL" if (r.rule, r.case) in failures else "PASS") for r in comparisons)):
        raise ValueError(f"{mutation.id}: missing or unexpected failures across {scope}")
    return len(failures)


def verify_spatial_fault(mutation, control, comparisons):
    """Confirm every changed direction, collision and unaffected spatial case."""
    from .assembly_runtime import DINING_KINDS
    from .spatial import footprint

    from .spatial_runtime import SINGLE_TILES

    rotated = {}
    if mutation.case == "dining/table_set/0/preview":
        # The mutant advances only the seat offset. Both members must retain
        # their requested kind, rotation and table anchor.
        for kind, (_, seat) in DINING_KINDS.items():
            for turn in range(4):
                (cell,) = footprint([(0, 1)], (4, 4), turn + 1)
                parts = [["table", 4, 4, turn], [seat, *cell, turn]]
                for field in (("preview",) if seat == "bench" else ("preview", "installed")):
                    rotated[f"dining/{kind}/{turn}/{field}"] = parts
        failures = {("GEO16", case) for case in rotated}
        failures.update({("GEO16", "clearance/dining_unowned_seat"),
                         ("GEO18", "clearance/dining_occupied_seat")})
    elif mutation.case == "routes/closed_partition":
        failures = {("GEO20", "routes/closed_partition"), ("GEO20", "routes/open_partition")}
    elif mutation.case == "door/wall_cross":
        failures = {("GEO18", f"door/{case}") for case in
                    ("wall_cross", "wall_cross_reverse", "door_diagonal_into_jamb")}
    elif mutation.case == "clearance/plant_body_clear":
        failures = {("GEO18", f"clearance/plant_body_{case}") for case in ("clear", "corner_clear")}
        failures.update(("GEO18", f"tile/{kind}/{turn}/{actor}")
                        for kind in SINGLE_TILES if kind != "rug"
                        for turn in range(4) for actor in ("staff", "guest"))
    elif mutation.case == "clearance/rug_body_overlap":
        failures = {("GEO18", "clearance/rug_body_overlap")}
        failures.update(("GEO18", f"tile/rug/{turn}/{actor}")
                        for turn in range(4) for actor in ("staff", "guest"))
    elif mutation.case == "tile/plant/0/preview":
        failures = {("GEO16", f"tile/{kind}/{turn}/preview")
                    for kind in SINGLE_TILES for turn in range(4)}
    else:
        raise ValueError(f"Unreviewed spatial mutation: {mutation.id}")
    count = _verify_exact_faults(mutation, control, comparisons, failures, "spatial cases")
    for row in comparisons:
        if mutation.case == "routes/closed_partition" and (row.rule, row.case) in failures:
            detour = next(r.measured for r in comparisons if r.case == "routes/detour")
            if not detour or row.measured != detour:
                raise ValueError(f"{mutation.id}: expected the unobstructed detour at {row.case}")
        if row.case.startswith("tile/") and (row.rule, row.case) in failures:
            _, kind, turn, field = row.case.split("/")
            expected = [[kind, 5, 4, int(turn)]] if field == "preview" else [False] * 7
            if kind == "rug" and field in ("staff", "guest"):
                from .spatial_runtime import tile_reference
                expected = tile_reference("plant", int(turn))[field]
            if row.measured != expected:
                raise ValueError(f"{mutation.id}: incorrect fault at {row.case}")
        if row.case in rotated and row.measured != rotated[row.case]:
            raise ValueError(f"{mutation.id}: expected a quarter turn at {row.case}")
    return count


def verify_drink_fault(mutation, control, comparisons):
    """Require actual negative clearance at every affected vessel or visible pour."""
    pours = ("shallow", "quarter", "half", "three_quarters")
    if mutation.case.endswith("/liquid_envelope"):
        turns, phases = range(4), (*pours, "filled", "ready")
        metric, key = "liquid_envelope", "clearance_px"
    elif mutation.case.endswith("/rim_entry"):
        turns, phases = (0, 3), pours
        metric, key = "rim_entry", "crossing_clearance_px"
    else:
        raise ValueError(f"Unreviewed drink mutation: {mutation.id}")
    failures = {("GEO19", f"drinks/{turn}/{phase}/{metric}") for turn in turns for phase in phases}
    count = _verify_exact_faults(mutation, control, comparisons, failures, "drink phases")
    for row in comparisons:
        if (row.rule, row.case) in failures:
            clearance = row.measured.get(key) if isinstance(row.measured, dict) else None
            if clearance is None or not clearance < 0:
                raise ValueError(f"{mutation.id}: no measured escape at {row.case}")
    return count


def verify_dining_fault(mutation, control, comparisons):
    """Check every affected orientation and retain all unaffected assembly controls."""
    from .assembly_runtime import DINING_KINDS

    if mutation.case.endswith("/members"):
        # Reversing the x displacement breaks only east/west links. The
        # translated, reconnected pair has turned one more quarter turn.
        targets = (("members", (1, 3)), ("reconnect", (0, 2)))
    elif mutation.case.endswith("/binding"):
        targets = (("binding", range(4)),)
    else:
        raise ValueError(f"Unreviewed dining mutation: {mutation.id}")
    failures = {("GEO15", f"dining/{kind}/{turn}/{metric}") for kind in DINING_KINDS
                for metric, turns in targets for turn in turns}
    return _verify_exact_faults(mutation, control, comparisons, failures, "dining variants")


def _check_mutations(command, project, output, env, revision, baseline, suite="coordinate"):
    observer, marker, comparator, mutations = mutation_suite(suite)
    controls = comparator(baseline, expected_source_revision=revision)
    control = {(row.rule, row.case): row.status for row in controls}
    if not control or any(status != "PASS" for status in control.values()):
        for row in controls:
            if row.status != "PASS":
                print(f"{suite} {row.case} {row.status}: {row.measured} / {row.expected}")
        raise RuntimeError(f"{suite} control must pass before detecting injected faults.")
    findings = {}
    for index, mutation in enumerate(mutations, 1):
        target = project / mutation.path
        original = target.read_bytes()
        changed = mutation.inject(original)
        target.write_bytes(changed)
        try:
            receipt = _capture(command, output / f"{suite}-mutation-{index}.log", env, revision, observer, marker)
        finally:
            target.write_bytes(original)
        key = (mutation.rule, mutation.case)
        comparisons = comparator(receipt, expected_source_revision=revision)
        matched = [row for row in comparisons if (row.rule, row.case) == key]
        if suite in ("bend", "sweep"):
            count = verify_action_fault(suite, mutation, control, comparisons)
            print(f"{mutation.id} rejected {count} faults with unrelated probes intact")
        if suite == "assembly" and mutation.rule == "GEO15":
            count = verify_dining_fault(mutation, control, comparisons)
            print(f"{mutation.id} rejected {count} faults with unrelated probes intact")
        if suite == "drinks":
            count = verify_drink_fault(mutation, control, comparisons)
            print(f"{mutation.id} rejected {count} faults with unrelated probes intact")
        if suite == "spatial":
            count = verify_spatial_fault(mutation, control, comparisons)
            print(f"{mutation.id} rejected {count} faults with unrelated probes intact")
        findings[mutation.id] = {
            "detected": len(matched) == 1 and matched[0].status == "FAIL",
            "control": control[key],
            "source": mutation.path,
            "original_sha256": sha256(original).hexdigest(),
            "mutated_sha256": sha256(changed).hexdigest(),
            "observation": asdict(matched[0]) if len(matched) == 1 else None,
            "capture": receipt,
        }
    (output / f"{suite}-mutations.json").write_text(
        json.dumps({"suite": suite, "source_revision": revision, "findings": findings}, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Production {suite} mutations detected:",
          sum(result["detected"] for result in findings.values()), "/", len(findings))
    if not all(result["detected"] for result in findings.values()):
        raise RuntimeError(f"The detector missed a {suite} mutation.")


def _render_reflection(command, project, output, env, revision, baseline):
    """Paired disposable render. A contact or length failure invalidates the control."""
    from . import anatomy_capture as anatomy
    mutation = BEND_MUTATIONS[0]
    target = project / mutation.path
    original = target.read_bytes()
    fault_dir = output / "reflected"
    fault_dir.mkdir(exist_ok=True)
    try:
        target.write_bytes(mutation.inject(original))
        fault = _capture(command, fault_dir / "anatomy.log",
                         dict(env, GEOMETRY_MOTION_OUTPUT=str(fault_dir)), revision,
                         anatomy.CAPTURE_OBSERVER, anatomy.CAPTURE_MARKER,
                         ("--", "--visual-qa", "--fresh-review", "--skip-intro", "--skip-tutorial"))
    finally:
        target.write_bytes(original)
    rows = anatomy.compare_anatomy(fault, expected_source_revision=revision)
    failures = {row.case for row in rows if row.status == "FAIL"}
    expected = {f"cooking/{i}/bend" for i in range(anatomy.SAMPLE_COUNT)}
    for normal, reflected in zip(baseline["samples"][1:], fault["samples"][1:]):
        for key in ("scale_px", "job_elapsed_seconds", "station_id", "logical_position_tiles"):
            if normal[key] != reflected[key]:
                raise RuntimeError(f"Unpaired render at {normal['sample']} for {key}")
    (fault_dir / "control.json").write_text(json.dumps({
        "source_revision": revision, "mutation": mutation.id, "failures": sorted(failures),
        "observations": [asdict(row) for row in rows if row.probe],
    }, indent=2) + "\n", encoding="utf-8")
    if failures != expected or any(row.probe and row.status == "UNKNOWN" for row in rows):
        raise RuntimeError(f"Expected only {len(expected)} reflected elbows. See reflected/control.json")
    print(f"Paired native frames rejected {len(failures)} reflected elbows at unchanged scale")


def _cottage_study(command, project, output, env, revision, observer):
    """#594 diagnostic only: keep stock A intact. B is never a qualification result."""
    name = "scripts/rendering/directional_character_art.gd"
    target = project / name
    if (target.is_symlink() or target.stat().st_nlink != 1 or not target.resolve().is_relative_to(project.resolve())
            or (project / "geometry_qa_disposable.txt").read_text().strip() != revision):
        raise RuntimeError("Cottage comparison requires an isolated stamped copy")
    original = target.read_bytes()
    original_sha = sha256(original).hexdigest()
    if original_sha != "acc37c9ca66381dae56ec740e366b3f610c884b3517e8180297b4619462680ea":
        raise RuntimeError("Unexpected leg producer for this study")
    changes = [
        (
            'if bool(settings.get("grounded_feet",false)) and not bool(settings.get("dismounting",false)) and not side_profile:',
            'var dismounting=bool(settings.get("dismounting",false))\n if bool(settings.get("grounded_feet",false)) and not side_profile and (not dismounting or seated<1.0):',
        ),
        (
            ' near_axis=near_axis.lerp(seat_axis,seated).normalized();far_axis=far_axis.lerp(seat_axis,seated).normalized()',
            ' if dismounting and not near_slot.is_empty():\n  # A diner already has live foot targets as the chair releases. Turn the\n  # shoes along the short arc as the legs lower, not on the last frame.\n  near_axis=seat_axis.slerp(near_axis,1.0-seated)\n  far_axis=seat_axis.slerp(far_axis,1.0-seated)\n else:\n  near_axis=near_axis.lerp(seat_axis,seated).normalized();far_axis=far_axis.lerp(seat_axis,seated).normalized()',
        ),
        (
            'var blend=0.0 if bool(settings.get("dismounting",false)) else clampf(float(settings.get("blend",1.0 if walking else 0.0)),0,1)\n',
            'var blend=0.0 if dismounting else clampf(float(settings.get("blend",1.0 if walking else 0.0)),0,1)\n',
        ),
    ]
    changed = original
    for old, new in changes:
        if changed.count(old.encode()) != 1:
            raise RuntimeError("Unexpected dismount study anchor")
        changed = changed.replace(old.encode(), new.encode(), 1)
    candidate_sha = sha256(changed).hexdigest()
    if candidate_sha != "e91d2be64fbc1aa31f6451514b55581ba469aec1e60d3791de62c0d9eee86658":
        raise RuntimeError("Unexpected diagnostic source")
    files = {"controller": "scripts/main.gd", "actor": name, "observer": observer,
             "cafe": "scripts/rendering/illustrated_cafe.gd", "motion": "scripts/rendering/illustrated_motion.gd",
             "cooking": BEND_MUTATIONS[0].path}

    def sources():
        return {k: sha256((project / path).read_bytes()).hexdigest() for k, path in files.items()}

    def views(directory, expected):
        for lane in ("side", "rear"):
            observation = _capture(
                command, directory / f"cottage-{lane}.log", dict(env, GEOMETRY_MOTION_OUTPUT=str(directory)), revision,
                observer, "GEOMETRY_QA_COTTAGE ",
                ("--", "--visual-qa", "--fresh-review", "--skip-intro", "--skip-tutorial", f"--cottage-{lane}"),
            )
            if observation.get("rear") is not (lane == "rear") or sources() != expected:
                raise RuntimeError(f"Unexpected Cottage {lane} witness")
        evidence = {}
        for case in ("side", "rear0", "rear1"):
            path = directory / f"dismount-{case}" / "sequence.json"
            data = json.loads(path.read_bytes())
            if data["revision"] != revision or any(data[k + "_sha256"] != s for k, s in expected.items() if k != "cooking"):
                raise RuntimeError(f"Unbound {case} sequence")
            evidence[case] = data
        return evidence

    before = sources()
    baseline = views(output, before)
    destination = output / "study-B-only"
    destination.mkdir(exist_ok=True)
    during = dict(before, actor=candidate_sha)
    try:
        target.write_bytes(changed)
        if sources() != during:
            raise RuntimeError("Unexpected diagnostic producer set")
        candidate = views(destination, during)
    finally:
        target.write_bytes(original)
        after = sources()
        if after != before or target.read_bytes() != original:
            raise RuntimeError("Cottage study failed to restore the original producer")
    for case, control in baseline.items():
        study = candidate[case]
        if any(control[k] != study[k] for k in control if k not in ("actor_sha256", "frames")):
            raise RuntimeError(f"Camera or identity changed: {case}")
        if len(control["frames"]) != len(study["frames"]):
            raise RuntimeError(f"Unpaired sample count: {case}")
        for a, b in zip(control["frames"], study["frames"]):
            if any(a[k] != b[k] for k in ("step", "cell", "progress", "phase", "planted", "file")):
                raise RuntimeError(f"Changed gameplay trace at {case} step {a['step']}")
    (destination / "diagnostic.json").write_text(json.dumps({
        "scope": "Temporary native B, not the committed game or an approval. A is the unchanged game.",
        "source_revision": revision, "producer": name, "changes": changes, "files": files,
        "original": before, "study": during, "restored": after,
    }, indent=2) + "\n", encoding="utf-8")


def main():
    from tools.build.project_layout import stage_project

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--mutations", action="store_true")
    parser.add_argument("--headless-probes", action="store_true")
    display = parser.add_mutually_exclusive_group()
    display.add_argument("--character-anchors", action="store_true")
    display.add_argument("--turnout", action="store_true")
    args = parser.parse_args()
    if (args.character_anchors or args.turnout) and (args.mutations or args.headless_probes):
        parser.error("The rendered probe runs separately on a native display")
    root = Path.cwd()
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    source_args = ["game", "platform", "tests/geometry_qa", "tests/fixtures/role_fixture.gd"]
    if args.character_anchors:
        source_args += ["tests/persistence/test_save_log.gd", "tests/fixtures/startup-retry-v15.json"]
    changes = subprocess.check_output(
        ["git", "status", "--porcelain", "--untracked-files=all", "--", *source_args],
        text=True,
    )
    if changes:
        raise SystemExit("Geometry capture requires clean committed fixture and game sources.")
    godot = str(args.godot.resolve())
    toolchain = json.loads((root / "tools/ci/toolchain.json").read_text(encoding="utf-8"))
    version = subprocess.check_output([godot, "--version"], text=True).strip()
    if not version.startswith(toolchain["godot"]["runtime_prefix"]):
        raise SystemExit(f"Geometry capture requires the pinned official engine. Found {version}.")
    output = args.out.resolve()
    if any(output.is_relative_to(root / name) for name in ("game", "platform", ".git")):
        raise SystemExit("Capture output must be outside production paths.")
    output.mkdir(parents=True, exist_ok=True)

    # Godot shader-cache leaves can exceed MAX_PATH even in a normal
    # Windows profile. Keep extended paths private to Python cleanup.
    directory = gettempdir()
    prefix = ""
    if os.name == "nt" and not directory.startswith("\\\\"):
        prefix = "\\\\?\\"
    with TemporaryDirectory(dir=prefix + directory, prefix="saveguard-geo-") as temporary:
        scratch = Path(temporary.removeprefix(prefix))
        project = scratch / "project"
        stage_project(root, project, tests=True, ignore=shutil.ignore_patterns(".godot", "__pycache__"))
        env = {
            **os.environ, "GEOMETRY_QA_SOURCE_REVISION": revision,
            "HOME": str(scratch / "home"), "APPDATA": str(scratch / "appdata"),
            "LOCALAPPDATA": str(scratch / "localappdata"),
            "XDG_DATA_HOME": str(scratch / "data"), "XDG_CONFIG_HOME": str(scratch / "config"),
            "XDG_CACHE_HOME": str(scratch / "cache"),
        }
        command = [godot, "--headless", "--audio-driver", "Dummy", "--path", str(project)]
        _run(command + ["--editor", "--import"], output / "import.log", env, 240)
        if args.character_anchors or args.turnout:
            (project / "geometry_qa_disposable.txt").write_text(revision + "\n", encoding="utf-8")
            command.remove("--headless")
            if args.character_anchors:
                # Share only the existing native display, not the anatomy profile or review-start flags.
                guard = scratch / "log-profile"
                frame = output / "native-primary.png"
                log_env = dict(env, LL_LOG_GUARD=guard.as_posix(), LL_LOG_FRAME=frame.as_posix(),
                               APPDATA=str(guard / "appdata"), XDG_DATA_HOME=str(guard / "data"))
                witness = _capture(command, output / "native-primary.log", log_env, revision,
                                   "tests/persistence/test_save_log.gd", "NATIVE_LOG_FRAME ",
                                   ("--", "--visual-qa", "--skip-intro", "--skip-tutorial", "--capture-native-log"))
                if (witness["frame_sha256"] != sha256(frame.read_bytes()).hexdigest()
                        or witness["source_sha256"] != sha256((root / "tests/fixtures/startup-retry-v15.json").read_bytes()).hexdigest()
                        or witness["main_sha256"] != sha256((root / "game/scripts/main.gd").read_bytes()).hexdigest()):
                    raise RuntimeError("Native Save Log witness does not match the current input, source or frame")
            if args.turnout:
                from .turnout import capture_pair
                capture_pair(command, project, output.resolve(), env, revision, _capture)
                return
            from . import anatomy_capture
            env["GEOMETRY_MOTION_OUTPUT"] = str(output.resolve())
            receipt = _capture(
                command, output / "anatomy.log", env, revision,
                anatomy_capture.CAPTURE_OBSERVER, anatomy_capture.CAPTURE_MARKER,
                ("--", "--visual-qa", "--fresh-review", "--skip-intro", "--skip-tutorial"),
            )
            (output / "anatomy-capture.json").write_text(json.dumps(receipt) + "\n", encoding="utf-8")
            project_source = project / BEND_MUTATIONS[0].path
            before_fault = project_source.read_bytes()
            _render_reflection(command, project, output, env, revision, receipt)
            # Temporary #568 A/B study only. Never sample the injected elbow.
            if project_source.read_bytes() != before_fault:
                raise RuntimeError("Cottage capture requires the original producer")
            _cottage_study(command, project, output, env, revision, anatomy_capture.CAPTURE_OBSERVER)
            return

        receipt = _capture(command, output / "coordinates.log", env, revision)
        (output / "coordinates.json").write_text(json.dumps(receipt) + "\n", encoding="utf-8")
        if args.mutations:
            _check_mutations(command, project, output, env, revision, receipt)
        if args.headless_probes:
            from . import assembly_runtime, calibration_spatial, spatial_drinks, spatial_runtime, sweep_runtime
            if args.mutations:
                from . import furniture_regions
                furniture_regions.capture(project, output, lambda name: _capture(
                    command, output / f"furniture-{name}.log", env, revision,
                    furniture_regions.OBSERVER, "FURNITURE_REGIONS "))
            if args.mutations:
                baseline = _capture(command, output / "bend.log", env, revision,
                                    calibration_spatial.CAPTURE_OBSERVER, calibration_spatial.CAPTURE_MARKER)
                (output / "bend.json").write_text(json.dumps(baseline) + "\n", encoding="utf-8")
                _check_mutations(command, project, output, env, revision, baseline, "bend")
            for label, module in (("assembly", assembly_runtime), ("spatial", spatial_runtime), ("drinks", spatial_drinks),
                                  ("sweep", sweep_runtime)):
                receipt = _capture(command, output / f"{label}.log", env, revision,
                                   module.CAPTURE_OBSERVER, module.CAPTURE_MARKER)
                (output / f"{label}.json").write_text(json.dumps(receipt) + "\n", encoding="utf-8")
                if label == "sweep":
                    checks = sweep_runtime.compare_sweep(receipt, expected_source_revision=revision)
                    (output / "sweep-checks.json").write_text(
                        json.dumps([asdict(row) for row in checks], indent=2) + "\n", encoding="utf-8")
                    if any(row.status != "PASS" for row in checks):
                        raise RuntimeError("Missing or failed sweep evidence. See sweep-checks.json")
                if args.mutations:
                    _check_mutations(command, project, output, env, revision, receipt, label)


if __name__ == "__main__":
    main()

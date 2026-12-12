"""Stage a disposable native exterior oak capture using the production painter."""

from __future__ import annotations

import argparse
from hashlib import sha256
import json
from math import isclose
from pathlib import Path
import shutil
import subprocess

from tools.geometry_qa.visibility import FrameStamp, isolated_pixel_owner, sample_captured_png


ACTOR_SITE = 'var key="guest_%s"%actor.id if is_guest else str(actor.key)'
TREE_SITE = 'var ground:Vector2=entry.position'
FIXTURE = 'tests/geometry_qa/capture_oak_visibility.gd'
ORDER_SITE = b"and float(scenery_trees[next_tree].depth)<=entry.position.x+entry.position.y:"
ORDER_FAULT = (
    b'and (str(scenery_trees[next_tree].tree_id)=="street_oak" '
    b'or float(scenery_trees[next_tree].depth)<=entry.position.x+entry.position.y):'
)
ARTIST = 'scripts/rendering/illustrated_cafe.gd'


def hide_gate_source(raw: bytes) -> bytes:
    """Insert draw-only gates after queue sorting; leave entries and depths intact."""
    eol = "\r\n" if b"\r\n" in raw else "\n"
    source = raw.decode("utf-8").replace("\r\n", "\n")
    sites = (
        (
            "\t\t" + ACTOR_SITE + "\n",
            '\t\tif key=="geo_qa_actor" and bool(get_meta("geo_qa_hide_actor",false)):continue\n',
        ),
        (
            "func _draw_depth_tree(entry:Dictionary):\n\t" + TREE_SITE + "\n",
            '\tif ground.is_equal_approx(Vector2(-13.1,1.5)) and bool(get_meta("geo_qa_hide_oak",false)):return\n',
        ),
    )
    for anchor, insertion in sites:
        if source.count(anchor) != 1:
            raise ValueError("Production oak capture hook moved; review the draw-only gate location.")
        source = source.replace(anchor, anchor + insertion)
    return source.replace("\n", eol).encode("utf-8")


def inject_order_fault(source: bytes) -> bytes:
    """Force the street oak into the rear paint group without touching depth values."""
    if source.count(ORDER_SITE) != 1:
        raise ValueError("Street oak ordering mutation anchor moved or is ambiguous.")
    return source.replace(ORDER_SITE, ORDER_FAULT, 1)


def stage(root: Path, destination: Path, *, vanilla: bool = False, reverse_order: bool = False) -> dict:
    from tools.build.project_layout import stage_project

    root, destination = root.resolve(), destination.resolve()
    if destination.is_relative_to(root):
        raise ValueError("Stage the diagnostic outside the repository tree.")
    if destination.exists():
        raise FileExistsError(destination)
    status = subprocess.check_output([
        "git", "-C", str(root), "status", "--porcelain", "--untracked-files=all",
        "--", "game", "platform/web", FIXTURE,
    ], text=True)
    if status:
        raise ValueError("Capture requires a clean tracked production and fixture tree.")
    revision = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    tree = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD^{tree}"], text=True).strip()
    stage_project(root, destination, tests=True, ignore=shutil.ignore_patterns(".godot", "__pycache__"))
    artist = destination / ARTIST
    original = artist.read_bytes()
    observed_artist = inject_order_fault(original) if reverse_order else original
    instrumented = observed_artist if vanilla else hide_gate_source(observed_artist)
    artist.write_bytes(instrumented)
    receipt = {
        "source_revision": revision,
        "source_tree": tree,
        "capture_mode": "vanilla" if vanilla else "isolation",
        "artist_sha256": sha256(original).hexdigest(),
        "observed_artist_sha256": sha256(observed_artist).hexdigest(),
        "mutation": "reversed painter order" if reverse_order else None,
        "staged_artist_sha256": sha256(instrumented).hexdigest(),
        "fixture_sha256": sha256((destination / FIXTURE).read_bytes()).hexdigest(),
        "fixture": FIXTURE,
    }
    (destination / "oak_source.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    return receipt


PASS_NAMES = ("background", "actor", "oak", "both", "both-repeat")
OAK_OFFSETS = (-.6, -.36, -.18, 0., .18, .36, .6)
EXPECTED_CASES = tuple(f"oak-{index:02d}" for index in range(len(OAK_OFFSETS)))


def analyze(capture: Path, vanilla: Path) -> dict:
    """Audit stable two-object winners in the existing street order scope.

    The order reference is the exterior street contract in
    docs/development/depth-occlusion.md. This does not establish trunk/canopy
    spatial proxy accuracy. It measures whichever opaque parts created the
    distinguishable overlap in a standing-actor case.
    """
    receipt = json.loads((capture / "oak_capture.json").read_text(encoding="utf-8"))
    control = json.loads((vanilla / "oak_capture.json").read_text(encoding="utf-8"))
    if receipt["failures"] or control["failures"]:
        raise ValueError("Native oak fixture reported capture failures.")
    source = receipt["source"]
    pristine_source = control["source"]
    for key in ("source_revision", "source_tree", "artist_sha256", "fixture_sha256"):
        if source[key] != pristine_source[key]:
            raise ValueError("Pristine and diagnostic sources do not match.")
    observed_sha = source.get("observed_artist_sha256", source["artist_sha256"])
    control_sha = pristine_source.get("observed_artist_sha256", pristine_source["artist_sha256"])
    mutation = source.get("mutation")
    if (mutation != pristine_source.get("mutation") or mutation not in (None, "reversed painter order")
        or observed_sha != control_sha or (observed_sha == source["artist_sha256"]) != (mutation is None)):
        raise ValueError("Captures have mismatched production mutation provenance.")
    if (
        source["capture_mode"] != "isolation" or pristine_source["capture_mode"] != "vanilla"
        or pristine_source["staged_artist_sha256"] != observed_sha
        or source["staged_artist_sha256"] == observed_sha
    ):
        raise ValueError("Expected a disposable diagnostic and unchanged production control.")
    for key in ("engine", "adapter", "tree_world", "cases"):
        if receipt[key] != control[key]:
            raise ValueError("Pristine and diagnostic captures did not use the same scene and renderer.")
    cases = receipt["cases"]
    if tuple(case["sample"] for case in cases) != EXPECTED_CASES:
        raise ValueError("Oak capture cases are incomplete or out of order.")
    oak = receipt["tree_world"]
    for case, offset in zip(cases, OAK_OFFSETS):
        position = case["actor_world"]
        if len(oak) != 2 or len(position) != 2 or not all(
            isclose(actual - base, offset, abs_tol=2e-6, rel_tol=0.)
            for actual, base in zip(position, oak)
        ):
            raise ValueError(f"{case['sample']}: actor did not occupy the specified crossing position")
    rows = receipt["frames"]
    if {(row["sample"], row["pass"]) for row in rows} != {
        (sample, pass_name) for sample in EXPECTED_CASES for pass_name in PASS_NAMES
    } or len(rows) != len(EXPECTED_CASES) * len(PASS_NAMES):
        raise ValueError("Missing, unexpected or duplicated native oak capture passes.")
    frames_by_key = {(row["sample"], row["pass"]): row for row in rows}
    pristine_rows = control["frames"]
    pristine_keys = {(row["sample"], row["pass"]) for row in pristine_rows}
    if pristine_keys != {
        (sample, name) for sample in EXPECTED_CASES for name in ("both", "both-repeat")
    } or len(pristine_rows) != len(pristine_keys):
        raise ValueError("Pristine production controls are missing or duplicated.")
    pristine_by_key = {(row["sample"], row["pass"]): row for row in pristine_rows}
    evidence = []

    adapter = receipt["adapter"]
    revision = receipt["source"]["source_revision"]
    for index, case in enumerate(cases):
        sample = case["sample"]
        records = [frames_by_key[(sample, name)] for name in PASS_NAMES]
        pristine_records = [pristine_by_key[(sample, name)] for name in ("both", "both-repeat")]
        x0, y0 = records[0]["crop_origin"]
        width, height = records[0]["crop_size"]
        viewport = tuple(records[0]["viewport"])
        if any(
            (row["crop_origin"], row["crop_size"], tuple(row["viewport"]))
            != ([x0, y0], [width, height], viewport)
            for row in records + pristine_records
        ):
            raise ValueError("Oak observation passes must share one crop and viewport.")
        expected_files = tuple(sample + "-" + name + ".png" for name in PASS_NAMES)
        pristine_files = tuple(sample + "-" + name + ".png" for name in ("both", "both-repeat"))
        if (tuple(row["file"] for row in records) != expected_files
            or tuple(row["file"] for row in pristine_records) != pristine_files):
            raise ValueError("Unexpected oak screenshot filename.")
        pixels = tuple((x, y) for y in range(y0, y0 + height) for x in range(x0, x0 + width))
        stamp = FrameStamp(revision, sample, index, adapter, viewport)
        frames = [sample_captured_png(capture / name, stamp, pixels, (x0, y0)) for name in expected_files]
        production = [sample_captured_png(vanilla / name, stamp, pixels, (x0, y0)) for name in pristine_files]
        composite = frames[3]
        actual = {
            pixel: owner
            for pixel in pixels
            if composite.rgba.get(pixel) == production[0].rgba.get(pixel) == production[1].rgba.get(pixel)
            and (owner := isolated_pixel_owner(pixel, *frames, ("actor", "oak"))) is not None
        }
        delta = 2.0 * OAK_OFFSETS[index]
        # The existing exterior contract orders the oak before street actors
        # at equal world depth. Isolated passes are required even at the tie.
        expected_owner = "actor" if delta >= -1e-9 else "oak"
        witnesses = {"actor": [], "oak": []}
        for (x, y), owner in actual.items():
            if all(actual.get((x + dx, y + dy)) == owner for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                witnesses[owner].append((x, y))
        counterexamples = witnesses["oak" if expected_owner == "actor" else "actor"]
        status = "FAIL" if counterexamples else "PASS" if witnesses[expected_owner] else "UNKNOWN"
        evidence.append({
            "sample": sample,
            "status": status,
            "world_depth_difference": delta,
            "expected_front": expected_owner,
            "stable_interior_pixels": {owner: len(points) for owner, points in witnesses.items()},
            "counterexamples": counterexamples[:12],
            "capture_sha256": {name: frame.artifact_sha256 for name, frame in zip(expected_files, frames)},
            "pristine_capture_sha256": {
                name: frame.artifact_sha256 for name, frame in zip(pristine_files, production)
            },
        })
    return {
        "source_revision": revision,
        "artist_sha256": source["artist_sha256"],
        "tree_world": oak,
        "mutation": mutation,
        "renderer": adapter,
        "engine": receipt["engine"],
        "scope": "Standing exterior actor versus street oak. Stable opaque order witnesses only.",
        "results": evidence,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--destination", type=Path, help="Stage a new disposable game project")
    action.add_argument("--capture", type=Path, help="Analyze completed native screenshots")
    parser.add_argument("--vanilla", action="store_true", help="Stage an unchanged production painter for a control")
    parser.add_argument("--pristine-capture", type=Path, help="Matching completed screenshots from --vanilla")
    parser.add_argument("--reverse-order", action="store_true", help="Inject or qualify the disposable paint-order fault")
    arguments = parser.parse_args()
    if arguments.capture is not None:
        if arguments.pristine_capture is None or arguments.vanilla:
            parser.error("--capture requires --pristine-capture; --vanilla applies only to --destination")
        report = analyze(arguments.capture.resolve(), arguments.pristine_capture.resolve())
        if arguments.reverse_order:
            if report["mutation"] != "reversed painter order":
                parser.error("--reverse-order requires the matching staged mutation captures")
            report["detected"] = any(
                case["status"] == "FAIL" and case["expected_front"] == "oak"
                for case in report["results"]
            )
            passed = report["detected"] and any(
                case["status"] == "PASS" and case["expected_front"] == "actor"
                for case in report["results"]
            )
        else:
            if report["mutation"] is not None:
                parser.error("Mutation captures require --reverse-order")
            passed = all(case["status"] == "PASS" for case in report["results"])
        print(json.dumps(report, indent=2))
        if not passed:
            raise SystemExit(1)
    else:
        root = Path(__file__).resolve().parents[2]
        if arguments.pristine_capture is not None:
            parser.error("--pristine-capture applies only to --capture")
        print(json.dumps(stage(root, arguments.destination.resolve(), vanilla=arguments.vanilla,
                               reverse_order=arguments.reverse_order), indent=2))


if __name__ == "__main__":
    main()

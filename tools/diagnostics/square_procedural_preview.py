"""Optional PR 633 procedural screenshot/pointer evidence. No bake, release or merge."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import types
from pathlib import Path

REPO = "yiyousiow000814/little-leaf"
MAIN = "afe06530434da8593965f92be1a191b6f703d687"
PRECEDING = "4b8c1d7e550e8ddaf63112496f78cc12d047029f"
EVENT_BEFORE = "5fd3b7908fed788d3f35b7052f477bde3e356eb3"
REVIEWED_SQUARE = "c408ef8ff0a92673cff73b7f29f6977e16a0deff"
REF = "art/011-empty-dining-0257e518"
BASE = "90281947ea45cf269b5d3c25c56a4f1b27b36852"
BASE_TREE = "04ebf43c08c2e8693bdcff6f887c2e80c2060998"
SQUARE_TREE = "022352193e8f27e4c40f7d4669010f80154e3a63"
WORKFLOW = ".github/workflows/geometry-qa.yml"
WORKFLOW_BARE_SHA = "831a9a94435c0465fcf8db18e7612c455b4d545649be0103e86fc514b2912623"
WORKFLOW_JOB_SHA = "e460a8f2805f73a437e43925c01aea7a6d347d69ad0da9f035a483ebcfa2bff5"
DRIVER = "tools/diagnostics/square_procedural_preview.py"
CAPTURE = "tests/diagnostics/capture_square_procedural_preview.gd"
CAPTURE_SHA = "f6dfe8c983fad7c6320bfd6d6b46c2fcbf173286ffa0aa447440717a41802f03"
CAPTURE_NAME = "private_square_witness.gd"
EXACT_SQUARE_DIFF = {
    "game/scripts/gameplay/dining_placement.gd": "92212da6a4b6b4c4d3eb2442b3503c64cf842dd2",
    "game/scripts/rendering/illustrated_cafe.gd": "95f5ab571832c4372adeb193d0c937a3ea7a1e14",
    "game/scripts/rendering/dining_style_art.gd": "f5bbdeaa5a6f8f742648730c52f6f388c1a53446",
    "game/scripts/rendering/table_work_contact.gd": "5ba017e0162695692165d8d1b056f3acdb02ddca",
    "game/scripts/rendering/furniture_static_atlas.gd": "0e4e7cb157f221da84f9ee7322bf067ccec37ab0",
    "game/scripts/gameplay/cafe_dining_sets.gd": "0347141a679cf2f02362df4d0b3d6ece0cd665c0",
    "game/scripts/core/cafe_model.gd": "5677d2205342a4325d22856e574a78f278ffa7dc",
    "tools/geometry_qa/production_inventory.py": "71e2ad50aef72098ef18dd894a88cb0bd60c31fe",
    "tools/geometry_qa/master_geometry.json": "a795c931843a7569e7bb2c1f578bb7862dc69cb8",
    "tests/geometry_qa/capture_assembly.gd": "aab052b61ce3ecf8d4804fe782c26ef033e53609",
    "tools/geometry_qa/dining.py": "56844b958ffabd2b064f6efae727bca754e43dd6",
    "tests/rendering/test_dining_docking.gd": "d5167ae0c2eb097641b0e0995cd216866cd816da",
    "tests/rendering/test_dining_placement.gd": "5939d224b04a9c3a35a6a978ffe2b65915648089",
    "tests/rendering/test_dining_service_plane.gd": "4a9d7e08bc12e9ab60165dc19bc2f0011657b79c",
    "tests/presentation/test_decorate_furniture_picking.gd": "64c3ed61f011cbeea32e99a25d779056b762ac15",
    "tests/geometry_qa/test_square_dining.py": "34a94db54950b4ec5b5577783448faf333bb3f1e",
    "tests/geometry_qa/test_production_inventory.py": "4a86bfe8cd268d830f8a0fdbc76342f0f396eadf"
}
OLD_WITNESS = PRECEDING + ":tools/diagnostics/tabletop_visual_review.py"
OLD_WITNESS_SHA = "c4ce255df14ffc9e7d7430248ab913a6bebd06cbedc9f19088bb0c3b1bf68a83"
ENGINE_SHA = "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3"
KINDS = ("center", "first-side", "second-side", "new-crown", "exposed-wall")
WINDOW = (1360, 880)
NATIVE_INPUTS = 527
CAP_BYTES = 14_000_000

if not __debug__:
    raise RuntimeError("Source and scope assertions are mandatory.")


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def oid(kind, payload):
    return hashlib.sha1(f"{kind} {len(payload)}\0".encode() + payload).hexdigest()



def tree_hash(leaves):
    """Recompute the Git tree object ID from a recursive ls-tree leaf map."""
    root = {}
    for path, (mode, blob) in leaves.items():
        *parents, name = path.split("/")
        node = root
        for part in parents:
            node = node.setdefault(part, {})
            assert isinstance(node, dict)
        assert name not in node
        node[name] = (mode, blob)

    def emit(node):
        def key(pair):
            name, value = pair
            return name.encode("utf-8") + (b"/" if isinstance(value, dict) else b"")
        body = bytearray()
        for name, value in sorted(node.items(), key=key):
            mode, hex_oid = ("40000", emit(value)) if isinstance(value, dict) else value
            body.extend(mode.encode("ascii") + b" " + name.encode("utf-8") + b"\0")
            body.extend(bytes.fromhex(hex_oid))
        return oid("tree", bytes(body))

    return emit(root)


def bind(repo):
    assert os.environ["GITHUB_REPOSITORY"] == REPO and os.environ["GITHUB_EVENT_NAME"] == "pull_request"
    assert os.environ["GITHUB_RUN_ATTEMPT"] == "1" and os.environ["GITHUB_REF"] == "refs/pull/633/merge"
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_bytes())
    pr = event["pull_request"]
    head = pr["head"]["sha"]
    expected_synthetic = os.environ["GITHUB_SHA"]
    assert all(re.fullmatch("[0-9a-f]{40}", p) for p in (head, expected_synthetic))
    assert event["action"] == "synchronize" and event["number"] == pr["number"] == 633
    assert event["before"] == EVENT_BEFORE and event["after"] == head
    assert pr["draft"] is True and pr["state"] == "open" and pr.get("auto_merge") is None
    assert pr["head"]["ref"] == REF and pr["base"]["ref"] == "main"
    assert pr["head"]["repo"]["full_name"] == pr["base"]["repo"]["full_name"] == event["repository"]["full_name"] == REPO
    assert not pr["head"]["repo"]["private"] and not pr["base"]["repo"]["private"]
    blob = subprocess.check_output(["git", "-C", str(repo), "show", OLD_WITNESS], timeout=10)
    assert sha(blob) == OLD_WITNESS_SHA
    helper = types.ModuleType("previous_exact_public_x11_witness")
    exec(compile(blob, "<source-bound previous X11 helpers>", "exec"), helper.__dict__)

    # Direct parent contracts identify the true synthetic checkout, not stale PR metadata.
    assert helper.git(repo, "rev-parse", "HEAD").decode().strip() == expected_synthetic
    assert helper.raw_parents(repo, "HEAD") == [MAIN, head]
    assert helper.raw_parents(repo, head) == [EVENT_BEFORE]
    assert helper.raw_parents(repo, EVENT_BEFORE) == [REVIEWED_SQUARE]
    square_commit = REVIEWED_SQUARE
    assert helper.raw_parents(repo, square_commit) == [PRECEDING]
    assert helper.raw_parents(repo, PRECEDING) == [BASE]
    assert not helper.git(repo, "status", "--porcelain", "--untracked-files=all")
    before, square = helper.leaves(repo, BASE), helper.leaves(repo, square_commit)
    assert helper.git(repo, "rev-parse", BASE + "^{tree}").decode().strip() == BASE_TREE == tree_hash(before)
    assert helper.git(repo, "rev-parse", square_commit + "^{tree}").decode().strip() == SQUARE_TREE == tree_hash(square)
    helper.require_scope(before, square, EXACT_SQUARE_DIFF)
    assert len(EXACT_SQUARE_DIFF) == 17
    assert all(path.endswith((".gd", ".py", ".json")) and
               path.startswith(("game/scripts/", "tests/", "tools/geometry_qa/"))
               for path in EXACT_SQUARE_DIFF)
    assert before["game/data/prebaked_atlas_manifest.json"] == square["game/data/prebaked_atlas_manifest.json"]
    before_project, square_project = helper.native_project_index(before), helper.native_project_index(square)
    assert len(before_project) == len(square_project) == NATIVE_INPUTS
    assert len({p for p in before_project if before_project[p] != square_project[p]}) == 7

    # P's shipped game and existing normal test source are the exact ROUND control.
    event_tree = helper.leaves(repo, head)
    assert helper.leaves(repo) == event_tree
    assert tree_hash(event_tree) == helper.git(repo, "rev-parse", "HEAD^{tree}").decode().strip()
    assert set(event_tree) - set(before) == {CAPTURE, DRIVER} and not set(before) - set(event_tree)
    assert {path for path in before if before[path] != event_tree[path]} == {WORKFLOW}
    assert all(event_tree[path][0] == "100644" for path in (CAPTURE, DRIVER, WORKFLOW))
    old_workflow = helper.git(repo, "show", f"{BASE}:{WORKFLOW}")
    new_workflow = helper.git(repo, "show", f"HEAD:{WORKFLOW}")
    assert sha(old_workflow) == WORKFLOW_BARE_SHA and new_workflow.startswith(old_workflow)
    assert sha(new_workflow[len(old_workflow):]) == WORKFLOW_JOB_SHA
    capture = helper.git(repo, "show", f"HEAD:{CAPTURE}")
    assert sha(capture) == CAPTURE_SHA and oid("blob", capture) == event_tree[CAPTURE][1]
    local_driver = (repo / DRIVER).read_bytes()
    assert oid("blob", local_driver) == event_tree[DRIVER][1]
    report = dict(draft=True, previous_draft=EVENT_BEFORE, event_head=head, actual_synthetic=expected_synthetic,
                  main=MAIN, round_source=BASE, round_tree=BASE_TREE, square_source=square_commit,
                  square_tree=SQUARE_TREE, runtime_project_inputs=NATIVE_INPUTS, normal_pr_source="round_control_only",
                  canonical_qualification=False, source_assets_changed=False)
    return helper, before, square, capture, report


def stage(repo, project, index, capture, helper):
    project.mkdir()
    runtime = helper.native_project_index(index)
    # Use only immutable public repository objects. Neither the candidate checkout
    # nor any private overlay/archive can supply a runtime file.
    with subprocess.Popen(["git", "-C", str(repo), "cat-file", "--batch"], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE) as data:
        assert data.stdin is not None and data.stdout is not None
        for relative, (_, expected) in sorted(runtime.items()):
            data.stdin.write(expected.encode("ascii") + b"\n")
            data.stdin.flush()
            blob_id, kind, size = data.stdout.readline().decode("ascii").split()
            assert blob_id == expected and kind == "blob" and size.isdecimal()
            remaining = int(size)
            hashvalue = hashlib.sha1(f"blob {remaining}\0".encode())
            dest = project / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("xb") as stream:
                while remaining:
                    piece = data.stdout.read(min(remaining, 128 * 1024))
                    assert piece
                    hashvalue.update(piece)
                    stream.write(piece)
                    remaining -= len(piece)
            assert data.stdout.read(1) == b"\n" and hashvalue.hexdigest() == expected
        data.stdin.close()
        assert data.wait(timeout=15) == 0
    assert {f.relative_to(project).as_posix() for f in project.rglob("*") if f.is_file()} == set(runtime)
    with (project / CAPTURE_NAME).open("xb") as stream:
        stream.write(capture)


def xdotool(*args):
    return subprocess.check_output(["xdotool", *args], text=True, timeout=4).strip()


def physical_arm(command, env, out, helper):
    physical = []
    with (out / "godot.log").open("xb") as log:
        child = subprocess.Popen(command, env=env, stdout=log, stderr=subprocess.STDOUT)
        try:
            for turn in range(4):
                for index, name in enumerate(KINDS):
                    ordinal = turn * len(KINDS) + index + 1
                    stem = out / f"native-click-{ordinal}"
                    request, down, ack = (stem.with_suffix(ext) for ext in (".json", ".down", ".ack"))
                    helper.wait_for(request.is_file, child, 17, f"physical tabletop request {turn}/{name}")
                    row = json.loads(request.read_bytes())
                    assert row["label"] == f"{turn}/{name}" and row["click"] == ordinal
                    assert (row["width"], row["height"]) == WINDOW and not row["under_ui"]
                    px, py = row["point"]
                    assert int(px) == px and int(py) == py and 0 <= px < WINDOW[0] and 0 <= py < WINDOW[1]
                    window, x, y = helper.capture_window(*WINDOW)
                    assert int(xdotool("getwindowpid", window)) == child.pid, "Never send input to any other window"
                    point = [x + int(px), y + int(py)]
                    xdotool("windowfocus", "--sync", window)
                    xdotool("mousemove", "--sync", *(str(v) for v in point))
                    time.sleep(.095)
                    before = helper.physical_pointer()
                    assert before == point
                    began = time.monotonic_ns()
                    try:
                        xdotool("mousedown", "1")
                        helper.wait_for(down.is_file, child, 3, "Actual Godot button-down")
                        time.sleep(.055)
                    finally:
                        xdotool("mouseup", "1")
                    ended = time.monotonic_ns()
                    after = helper.physical_pointer()
                    assert after == point and ended - began >= 55_000_000, "X11 pointer must remain stable"
                    physical.append(dict(label=row["label"], point=[int(px), int(py)], global_before=before,
                                         global_after=after, global_expected=point, down_ns=began, up_ns=ended))
                    ack.write_text("Verified physical X11 pair.\n")
            assert child.wait(timeout=22) == 0
        finally:
            if child.poll() is None:
                child.terminate()
                try:
                    child.wait(timeout=6)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait(timeout=6)
            (out / "x11-events.json").write_text(json.dumps(physical, indent=2))


def independently_verify(out, lane, tree, helper):
    from PIL import Image
    observed = json.loads((out / "witness.json").read_text())
    events = json.loads((out / "x11-events.json").read_text())
    assert observed["lane"] == lane and observed["tree"] == tree and observed["display"] == "X11"
    assert observed["scope"] == "procedural_only_no_atlas_or_service" and observed["fresh_write_suppressed"]
    assert observed["renderer"] == "gl_compatibility" and not observed["failures"]
    assert observed["point_count"] == len(events) == 20 and len(observed["turns"]) == 4
    for turn, record in enumerate(observed["turns"]):
        assert record["turn"] == turn and record["first"] != record["second"]
        shot = record["play"]
        name = f"t{turn}-play.png"
        assert shot["file"] == name and shot["viewport"] == list(WINDOW) and shot["player_play_frame"]
        assert shot["furniture_atlas_state"] == "cold" and abs(shot["scale"] - 1) <= .005
        assert sha((out / name).read_bytes()) == shot["sha256"]
        with Image.open(out / name) as image:
            image.load()
            assert image.size == (318, 225)
        assert len(record["physical_picks"]) == len(KINDS)
        for j, (k, case) in enumerate(zip(KINDS, record["physical_picks"], strict=True)):
            event = events[turn * len(KINDS) + j]
            assert case["label"] == event["label"] == f"{turn}/{k}" and case["kind"] == k
            assert case["actual_pointer"] == event["point"] and not case["under_ui"]
            down, up = case["device_events"]
            assert down["pressed"] and not up["pressed"] and down["device"] == up["device"]
            assert down["mask"] & 1 and not up["mask"] & 1 and 10000 <= up["time_usec"] - down["time_usec"] <= 550000
            assert event["global_before"] == event["global_after"] == event["global_expected"]
            for raw in (down, up):
                for point in (raw["position"], raw["actual_pointer"]):
                    assert max(abs(a-b) for a,b in zip(point, event["point"], strict=True)) <= 1
            assert case["selected"] == case["direct_hit"].get("item", -1)
            if k == "exposed-wall":
                wall = case["direct_hit"]["wall"]
                assert case["selected"] < 0 and case["wall"] == "x:4:0"
                assert (wall["axis"], wall["x"], wall["z"]) == ("x", 4, 0)
            elif k == "center" or lane == "square":
                expect = record["first"] if k == "first-side" else record["second"]
                assert case["selected"] == expect and not case["wall"]
            elif k == "new-crown":
                assert case["selected"] != record["second"]
            if lane == "square" and turn == 0 and k in ("new-crown", "exposed-wall"):
                selection = case["selection_frame"]
                assert selection["file"] == f"t0-picked-{k}.png" and not selection["player_play_frame"]
                assert selection["viewport"] == list(WINDOW) and selection["crop"] == shot["crop"]
                assert sha((out / selection["file"]).read_bytes()) == selection["sha256"]
                with Image.open(out / selection["file"]) as frames:
                    frames.load()
                    assert frames.size == (318, 225)
            else:
                assert "selection_frame" not in case
    return {**observed, "external_x11_pointer_cycles": events}


def matched_strips(out, results, helper):
    from PIL import Image, ImageChops
    for turn, (old, new) in enumerate(zip(results["baseline"]["turns"], results["square"]["turns"], strict=True)):
        assert old["first"] == new["first"] and old["second"] == new["second"]
        assert old["play"]["crop"] == new["play"]["crop"], "Unmatched camera/crop"
        assert max(abs(a-b) for a,b in zip(old["play"]["camera"], new["play"]["camera"], strict=True)) <= .25
        for prior, proposed in zip(old["physical_picks"], new["physical_picks"], strict=True):
            assert prior["label"] == proposed["label"] and prior["actual_pointer"] == proposed["actual_pointer"]
        before = out / "baseline" / old["play"]["file"]
        after = out / "square" / new["play"]["file"]
        with Image.open(before) as a, Image.open(after) as b:
            delta = ImageChops.difference(a.convert("RGB"), b.convert("RGB"))
            mark = next(case["actual_pointer"] for case in new["physical_picks"] if case["kind"] == "new-crown")
            x, y = (int(mark[i]) - new["play"]["crop"][i] for i in range(2))
            assert 3 <= x < a.width-3 and 3 <= y < a.height-3
            assert delta.crop((x-3, y-3, x+4, y+4)).getbbox(), "No changed actual Play pixels at the newly selected tabletop"
        helper.combine_images([(before, f"Previous round, real 1x, T{turn}"),
                               (after, f"Proposed square, real 1x, T{turn}")],
                              out / f"round-vs-square-t{turn}.png")



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-check-only", action="store_true")
    parser.add_argument("--godot", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[2]
    helper, base, square, capture, binding = bind(repo)
    print(json.dumps(binding, sort_keys=True), flush=True)
    if args.source_check_only:
        assert not args.godot and not args.output
        return
    godot = args.godot.resolve(strict=True)
    runner = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    output = args.output.resolve()
    assert godot == runner / "square-engine" / "godot" and helper.digest(godot) == ENGINE_SHA
    assert output == runner / "square-proof" and not output.exists()
    auth = Path(os.environ.get("XAUTHORITY", "/missing")).resolve()
    assert re.fullmatch(r":[0-9]+", os.environ.get("DISPLAY", "")) and not os.environ.get("WAYLAND_DISPLAY")
    assert auth.name == "Xauthority" and auth.parent.name.startswith("xvfb-run.") and auth.is_file()
    assert auth.parent.stat().st_uid == os.getuid() and auth.parent.stat().st_mode & 0o077 == 0
    assert shutil.disk_usage("/tmp").free >= 1024**3
    with tempfile.TemporaryDirectory(prefix="saveguard-633-square-", dir="/tmp") as stage_dir:
        root = Path(stage_dir)
        results = {}
        for lane, tree, index in (("baseline", BASE_TREE, base), ("square", SQUARE_TREE, square)):
            evidence = root / lane
            evidence.mkdir()
            with tempfile.TemporaryDirectory(prefix="stage-", dir=root) as lane_dir:
                work = Path(lane_dir)
                project = work / "game"
                stage(repo, project, index, capture, helper)
                env = helper.isolated_env(work / "profile")
                env.update(TMPDIR=str(work), LIBGL_ALWAYS_SOFTWARE="1", LL_SQUARE_LANE=lane,
                           LL_SQUARE_OUTPUT=str(evidence), LL_SQUARE_TREE=tree)
                base_args = [str(godot), "--audio-driver", "Dummy", "--path", str(project)]
                helper.run_logged(base_args + ["--headless", "--editor", "--import", "--quit"],
                                  evidence / "import.log", env, 120)
                physical_arm(base_args + ["--display-driver", "x11", "--rendering-method", "gl_compatibility",
                            "--position", "0,0", "--max-fps", "30", "--script", f"res://{CAPTURE_NAME}",
                            "--", "--visual-qa", "--fresh-review", "--skip-intro", "--skip-tutorial", "--legacy-furniture"],
                            env, evidence, helper)
                results[lane] = independently_verify(evidence, lane, tree, helper)
        matched_strips(root, results, helper)
        allowed = [root / lane / f"t{turn}-play.png" for lane in ("baseline", "square") for turn in range(4)]
        allowed += [root / "square" / f"t0-picked-{name}.png" for name in ("new-crown", "exposed-wall")]
        allowed += [root / f"round-vs-square-t{turn}.png" for turn in range(4)]
        assert len(allowed) == 14 and all(p.is_file() and not p.is_symlink() for p in allowed)
        assert sum(p.stat().st_size for p in allowed) <= CAP_BYTES
        output.mkdir()
        for path in allowed:
            label = path.name if path.parent == root else f"{path.parent.name}-{path.name}"
            shutil.copyfile(path, output / label)
        (output / "verified.json").write_text(json.dumps({"binding": binding, "mode": "native 1x procedural only",
            "atlas_qualified": False, "service_qualified": False, "production_approved": False,
            "play_frames": 8, "selection_frames": 2, "physical_clicks": 40, "capture_and_input": results}, indent=2))


if __name__ == "__main__":
    main()

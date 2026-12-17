"""Capture and verify the source-bound #633 native tabletop zoom sharpness witness."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import tempfile
import time
from pathlib import Path


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def picture(folder: Path, row: dict) -> Image.Image:
    from PIL import Image

    name = row["file"]
    assert name == Path(name).name and name.endswith(".png"), name
    path = folder / name
    assert digest(path) == row["file_sha256"], f"moved or altered {name}"
    im = Image.open(path).convert("RGB")
    x, y, w, h = row["crop"]
    fw, fh = row["viewport"]
    assert im.size == (w, h) and min(x, y) >= 0 and x + w <= fw and y + h <= fh
    return im


def make_strip(folder: Path, rows: list[dict], label: str, target: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont

    thumbs = [picture(folder, row) for row in rows]
    assert len(thumbs) == 4 and all(im.size == (188, 156) for im in thumbs)
    assert all(abs(row["scale"] - 1.0) < .005 and row["live_world"] for row in rows)
    coords = [row["table_center"] for row in rows]
    assert all(max(c[k] for c in coords) - min(c[k] for c in coords) <= 2.0 for k in (0, 1)), "different camera"
    padding, gutter, header, footer = 12, 12, 25, 26
    board = Image.new("RGB", (2 * padding + 4 * 188 + 3 * gutter, padding + header + 156 + footer), "#f6f2e7")
    font = ImageFont.load_default()
    ink = "#394136"
    ImageDraw.Draw(board).text((padding, 11), label, fill=ink, font=font)
    tags = ("T0 / chair +Z", "T1 / chair -X", "T2 / chair -Z", "T3 / chair +X")
    for i, im in enumerate(thumbs):
        x = padding + i * (188 + gutter)
        board.paste(im, (x, padding + header))
        ImageDraw.Draw(board).text((x, padding + header + 162), tags[i], fill=ink, font=font)
    with target.open("xb") as f:
        board.save(f, format="PNG")


def verify(folder: Path, source: str, tree: str, strip: Path | None) -> dict:
    doc = json.loads((folder / "witness.json").read_bytes())
    assert doc["source_claim"] == source and doc["tree_claim"] == tree
    assert doc["mode"] in ("strip", "close", "cross") and doc["lane"] in ("baseline", "candidate")
    # Engine.get_version_info().string is different from the --version banner.
    # The executable SHA check in native_evidence separately binds the build.
    assert doc["engine"] == "4.6.3-stable (official)", doc["engine"]
    assert doc["display"] == "X11" and doc["save_writes_suppressed"] and not doc["failures"], doc["failures"]
    by_file = {row["file"]: row for row in doc["captures"]}
    assert len(by_file) == len(doc["captures"]), "duplicate capture"
    for row in by_file.values():
        picture(folder, row).close()
    result = dict(source=source, tree=tree, engine=doc["engine"], backend=doc["gpu"], mode=doc["mode"],
                  lane=doc["lane"], files=[(r["file"], r["file_sha256"]) for r in doc["captures"]])
    if doc["mode"] == "strip":
        keys = [f"basic-oak-t{i}.png" for i in range(4)]
        rows = [by_file[key] for key in keys]
        assert [row["turn"] for row in rows] == list(range(4))
        assert all(row["viewport"] == [1360, 880] and row["live_world"] and not row["editing"] for row in rows)
        assert "basic-oak-normal-full.png" in by_file
        result["camera_centers"] = [row["table_center"] for row in rows]
        result["normal_rgb"] = {}
        for row in rows:
            im = picture(folder, row)
            assert row["crop"] == [586, 419, 188, 156], "not the prior native 1x crop"
            whole = hashlib.sha256(im.tobytes()).hexdigest()
            body = hashlib.sha256(im.crop((61, 40, 127, 106)).tobytes()).hexdigest()
            assert [whole, body] == PRIOR_NORMAL_RGB[row["file"]], (row["file"], whole, body, "native 1x prior parity")
            result["normal_rgb"][row["file"]] = [whole, body]
        if strip is not None:
            make_strip(folder, rows, f"Little Leaf / Basic Oak / native 1x / {doc['lane']} / {source[:8]}", strip)
            result["strip_sha256"] = digest(strip)
    elif doc["mode"] == "close":
        play = by_file["basic-oak-close-play.png"]
        for key, editing in (("basic-oak-close-play.png", False), ("basic-oak-close-wood-pick.png", True),
                             ("basic-oak-close-through-pick.png", True)):
            row = by_file[key]
            assert row["viewport"] == [1920, 1080] and row["editing"] == editing
            assert abs(row["scale"] - 6.0) < .005 and row["turn"] == 0
            assert max(abs(a - b) for a, b in zip(play["table_center"], row["table_center"])) <= 4.0
        # Labeled normal framing is not magnifying a cropped screenshot: this
        # entire conservative table-and-chair crop fits the native x6 viewport.
        cx, cy = play["table_center"]
        assert 0 <= cx - 94 * 6 and cx + 94 * 6 <= 1920
        assert 0 <= cy - 91 * 6 and cy + 65 * 6 <= 1080
        result["camera_centers"] = [play["table_center"]]
        wood, hole = (doc["notes"][k] for k in ("wood_pick", "old_stem_pick"))
        assert wood["selected_table_id"] > 0 and wood["wall"] == ""
        assert wood["pointer"] != hole["pointer"]
        physical = json.loads((folder / "native-clicks.json").read_bytes())
        assert [r["label"] for r in physical] == ["wood", "former_stem"]
        for item, proof in zip((wood, hole), physical):
            native = item["native"]
            assert native["actual_pointer"] == proof["window_point"]
            assert proof["global_pointer_before"] == proof["global_pointer_after"] == proof["expected_global_pointer"]
            assert proof["expected_global_pointer"] == [sum(pair) for pair in zip(proof["window_offset"], proof["window_point"])]
            assert 10_000_000 <= proof["up_ns"] - proof["down_ns"] <= 550_000_000
            assert [event["pressed"] for event in native["device_events"]] == [True, False]
            assert native["device_events"][0]["mask"] & 1 and not native["device_events"][1]["mask"] & 1
            for event in native["device_events"]:
                assert max(abs(a - b) for a, b in zip(event["actual_pointer"], proof["window_point"])) <= 1
        assert wood["native"]["direct_hit"]["item"] == wood["selected_table_id"] and not wood["native"]["under_ui"]
        wall = hole["native"]["direct_hit"]["wall"]
        assert hole["selected_table_id"] < 0 and hole["wall"] == "x:3:0"
        assert (wall["axis"], wall["x"], wall["z"]) == ("x", 3, 0)
        assert [r["window_point"] for r in physical] == [[970, 468], [1043, 355]], "different physical pointer points from V4"
        result["picks"] = {"wood": wood, "old_stem": hole, "physical_trace": physical}
        result["edge_fidelity"] = "Inspect original native x6 pixels side by side; capture validation is not style approval."
    else:
        scales = [3.9, 4.0, 4.1, 4.0, 3.9]
        steps = doc["notes"]["crossing"]
        assert [step["requested_scale"] for step in steps] == scales
        assert [step["step"] for step in steps] == list(range(len(scales)))
        assert len(by_file) == 2 * len(scales)
        centers = []
        for i, scale in enumerate(scales):
            step = steps[i]
            first, settled = [by_file[f"cross-{i}-{when}.png"] for when in ("first", "settled")]
            assert first["table_center"] == settled["table_center"]
            cx, cy = first["table_center"]
            assert max(abs(cx - 970), abs(cy - 630)) <= 2
            centers.append(first["table_center"])
            assert step["first"] == step["settled"]
            owner = step["first"]
            assert owner["depth_slot"] >= 0 and owner["owners"] == 1 and owner["visible"], owner
            assert owner["native_atlas"] == (doc["lane"] == "baseline" or scale <= 4.0), owner
            interiors = []
            for row in (first, settled):
                assert row["viewport"] == [1920, 1080] and row["crop"] == [750, 390, 440, 420]
                assert row["live_world"] and not row["editing"] and row["turn"] == 0
                assert abs(row["scale"] - scale) < .005
                image = picture(folder, row)
                x, y = round(cx - 750), round(cy - 390 - 27 * row["scale"])
                r, g, b = image.getpixel((x, y))
                assert r > g > b and r > 145 and r - b > 28, (i, row["file"], (r, g, b), "not oak at the first/settled frame")
                interiors.append(image.crop((x - 14, y - 6, x + 15, y + 7)).tobytes())
            assert interiors[0] == interiors[1], (i, "first-frame oak centre changed after settling")
        assert len({step["first"]["depth_slot"] for step in steps}) == 1, "painter order moved at a tier crossing"
        result.update(camera_centers=centers, crossings=steps)
    return result


MAIN = ("afe06530434da8593965f92be1a191b6f703d687", "dd1acd1d274f3bdb40f346e10a3209d8718d68e1")
STOCK = ("0c4d9ccb5b4cdeb8dbe178865b250364f885d119", "41303c835414bd26300e9cc1cb6a8cf8f1e8870d")
REVIEWED = ("90281947ea45cf269b5d3c25c56a4f1b27b36852", "04ebf43c08c2e8693bdcff6f887c2e80c2060998")
ENGINE_SHA = "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3"
PRIOR_SERVICE = {
    "run": 49975320487, "artifact": 17080541667,
    "archive_sha256": "4ea33a9ce0031b138065c09e547c31ed7575dfc61961ae10c783257b6e390d9a",
    "candidate": "a729781b74d1e6c634007714272ae5113ae898f5", "tree": STOCK[1],
    "scope": "Prior native 2x play remains separate; no service takes place in this zoom witness."
}
PRIOR_NORMAL_RGB = {
    "basic-oak-t0.png": [
        "094133874dd0152b1a5a8f5a6bf5d87af41b82028135668e445810e40e96861b",
        "a7185cc90c2b7a5e1b46c5616756051b191b79e3e7d1bab2ffdd6ccf2aa8a043"
    ],
    "basic-oak-t1.png": [
        "135c896d6ab94d2dca8ceec831776ce0b69da48a3c0af012c036b987b0453710",
        "5a5c9ec8f9b9b445082633d7ea7946dce9ce1251abe3531eccb3ceb5824c5c44"
    ],
    "basic-oak-t2.png": [
        "850e75158b9daeabc83ca3745d71c136db6f81e32b34e132580747d8f9ddbddb",
        "025c8181a9c5601d7cd885623965a3e6e9b0680e80ebbbb924ec41fc93a63084"
    ],
    "basic-oak-t3.png": [
        "beed49d84bd90f7414e0d7369d7842c295a24d69a472a8cf34aa4f1952944dd6",
        "37d48107448ecaf7f13568edcdc87cee82c5b52eded846b8d420c04c6d9f47dd"
    ]
}
SHARP_GAME_AND_TEST = {
    "game/scripts/rendering/asset_cafe.gd": "5047297701f0107490a1082b189975d5b6c5bf32",
    "tests/rendering/test_dining_docking.gd": "f025b096093c757c8ea09a40a18afc23b7724a55"
}
ORDINARY_WATER_REGISTRY = {
    "tools/geometry_qa/production_inventory.py": "fda482cca058b00eac9a27c984a915411cb3ce65",
    "tests/geometry_qa/test_production_inventory.py": "2cdc3bf2c907cbef5c89dc8c2e14f61f58334867"
}
EXACT_PRODUCTION_DIFF = {**SHARP_GAME_AND_TEST, **ORDINARY_WATER_REGISTRY}
CAPTURE = "tests/diagnostics/capture_bare_tabletop.gd"
WORKFLOW = ".github/workflows/geometry-qa.yml"
WITNESS_PATHS = {CAPTURE, "tools/diagnostics/tabletop_visual_review.py"}

if not __debug__:
    raise RuntimeError("Source and result assertions must be enabled for this witness.")
HOLD_DIRS = {"HOME": "home", "XDG_DATA_HOME": "data", "XDG_CONFIG_HOME": "config", "XDG_CACHE_HOME": "cache"}
WINDOW_TITLE = "Little Leaf tabletop source-bound witness"


def git(root: Path, *args: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(root), *args])


def leaves(root: Path, revision: str = "HEAD") -> dict[str, tuple[str, str]]:
    rows = {}
    for row in git(root, "ls-tree", "-rz", revision).split(b"\0"):
        if not row:
            continue
        fields, path = row.split(b"\t", 1)
        mode, kind, oid = fields.decode("ascii").split(" ")
        assert kind == "blob" and mode in ("100644", "100755"), path
        rows[path.decode("utf-8")] = (mode, oid)
    return rows


def require_witness_only(old, new) -> None:
    added = set(new) - set(old)
    removed = set(old) - set(new)
    changed = {path for path in set(old) & set(new) if old[path] != new[path]}
    assert added == WITNESS_PATHS and not removed and changed == {WORKFLOW}, dict(added=sorted(added), removed=sorted(removed), changed=sorted(changed))
    assert all(new[path][0] == "100644" for path in WITNESS_PATHS | {WORKFLOW})


def raw_parents(root: Path, revision: str) -> list[str]:
    header = git(root, "cat-file", "-p", revision).split(b"\n\n", 1)[0]
    return [line.removeprefix(b"parent ").decode() for line in header.splitlines() if line.startswith(b"parent ")]


def bind(root: Path):
    event_head = os.environ["REVIEW_PR_HEAD"]
    synthetic = os.environ["GITHUB_SHA"]
    assert re.fullmatch("[0-9a-f]{40}", event_head) and re.fullmatch("[0-9a-f]{40}", synthetic)
    assert git(root, "rev-parse", "HEAD").decode().strip() == synthetic
    assert raw_parents(root, "HEAD") == [MAIN[0], event_head]
    assert raw_parents(root, event_head) == [REVIEWED[0]]
    assert raw_parents(root, REVIEWED[0]) == [STOCK[0]]
    assert not git(root, "status", "--porcelain", "--untracked-files=all"), "dirty actual review checkout"
    info = {}
    for lane, expected in (("main", MAIN), ("baseline", STOCK), ("candidate", REVIEWED)):
        actual = tuple(git(root, "rev-parse", expected[0], expected[0] + "^{tree}").decode().splitlines())
        assert actual == expected, (lane, actual)
        info[lane] = leaves(root, expected[0])
    original, sharp = info["baseline"], info["candidate"]
    require_scope(original, sharp, EXACT_PRODUCTION_DIFF)
    require_scope(native_project_index(original), native_project_index(sharp), {
        "scripts/rendering/asset_cafe.gd": SHARP_GAME_AND_TEST["game/scripts/rendering/asset_cafe.gd"]})
    assert original["game/data/prebaked_atlas_manifest.json"] == sharp["game/data/prebaked_atlas_manifest.json"]
    merged = leaves(root)
    assert merged == leaves(root, event_head), "actual synthetic checkout differs from test-only source"
    require_witness_only(sharp, merged)
    original_workflow = git(root, "show", f"{REVIEWED[0]}:{WORKFLOW}")
    witness_workflow = git(root, "show", f"HEAD:{WORKFLOW}")
    suffix = witness_workflow.removeprefix(original_workflow)
    assert witness_workflow.startswith(original_workflow) and suffix.startswith(b"\n  native-tabletop:\n")
    assert not any(line.startswith(b"  ") and not line.startswith(b"    ") for line in suffix.splitlines()[2:]), "existing Geometry jobs must remain untouched"
    report = {
        "synthetic_pr": synthetic, "synthetic_tree": git(root, "rev-parse", "HEAD^{tree}").decode().strip(),
        "actual_parents": [MAIN[0], event_head], "witness_parent": REVIEWED, "sharp_baseline": STOCK, "base": MAIN,
        "exact_test_only_paths": {path: merged[path][1] for path in sorted(WITNESS_PATHS | {WORKFLOW})},
        "exact_production_changes": EXACT_PRODUCTION_DIFF, "native_inputs_each": 527, "prior_service": PRIOR_SERVICE,
        "ordinary_water_registry_changes": ORDINARY_WATER_REGISTRY, "canonical_manifest_blob": sharp["game/data/prebaked_atlas_manifest.json"][1],
        "authority": "Actual native X11 Play/Decorate; not a canonical atlas replay, browser run, or low-end GPU benchmark",
    }
    print(json.dumps(report, indent=2), flush=True)
    return info, report


def git_blob(path: Path) -> str:
    assert path.is_file() and not path.is_symlink(), str(path)
    payload = path.read_bytes()
    return hashlib.sha1(f"blob {len(payload)}\0".encode() + payload).hexdigest()


def require_scope(before, after, expected):
    assert before.keys() == after.keys(), "unapproved paths added or removed"
    assert {path: after[path][1] for path in before if before[path] != after[path]} == expected
    assert all(before[path][0] == after[path][0] == "100644" for path in expected)


def native_project_index(index):
    expected = {}
    for source, entry in index.items():
        if source.startswith("game/"):
            target = source.removeprefix("game/")
        elif source.startswith("platform/web/"):
            target = source.removeprefix("platform/")
        else:
            continue
        assert target not in expected and not any(part in ("", ".", "..") for part in target.split("/"))
        assert entry[0] == "100644"
        expected[target] = entry
    assert len(expected) == 527, "unexpected reviewed native project closure"
    return expected


def stage(root: Path, index, path: Path) -> int:
    # Read exact Git blobs into a disposable profile; no checkout overlays or player data.
    path.mkdir()
    expected = {target: row[1] for target, row in native_project_index(index).items()}
    with subprocess.Popen(["git", "-C", str(root), "cat-file", "--batch"], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE) as data:
        assert data.stdin is not None and data.stdout is not None
        for target, expected_oid in expected.items():
            data.stdin.write(expected_oid.encode() + b"\n")
            data.stdin.flush()
            oid, kind, size = data.stdout.readline().decode("ascii").split()
            assert oid == expected_oid and kind == "blob" and size.isdecimal()
            remaining = int(size)
            blob_hash = hashlib.sha1(f"blob {remaining}\0".encode())
            file = path / target
            file.parent.mkdir(parents=True, exist_ok=True)
            with file.open("xb") as opened:
                while remaining:
                    piece = data.stdout.read(min(remaining, 128 * 1024))
                    assert piece, "truncated data from checked Git blob"
                    opened.write(piece)
                    blob_hash.update(piece)
                    remaining -= len(piece)
            assert data.stdout.read(1) == b"\n" and blob_hash.hexdigest() == expected_oid, target
        data.stdin.close()
        assert data.wait(timeout=15) == 0
    staged = {file.relative_to(path).as_posix() for file in path.rglob("*") if file.is_file()}
    assert staged == set(expected), "untracked/missing game inputs in the disposable project"
    fixture = path / "tabletop_witness.gd"
    assert not fixture.exists()
    fixture.write_bytes(git(root, "show", f"HEAD:{CAPTURE}"))
    assert git_blob(fixture) == leaves(root)[CAPTURE][1]
    return len(expected)


def isolated_env(path: Path) -> dict[str, str]:
    path.mkdir()
    env = dict(os.environ)
    for name, folder in HOLD_DIRS.items():
        dest = path / folder
        dest.mkdir()
        env[name] = str(dest)
    return env


def run_logged(args, log: Path, env, timeout: int) -> None:
    with log.open("xb") as f:
        rc = subprocess.run(args, env=env, stdout=f, stderr=subprocess.STDOUT, timeout=timeout).returncode
    assert rc == 0, (str(log), rc, log.read_text(errors="replace")[-2400:])


def wait_for(predicate, child: subprocess.Popen, timeout: float, label: str):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline and child.poll() is None:
        value = predicate()
        if value:
            return value
        time.sleep(.08)
    raise RuntimeError(f"{label}: timed out or exited, child return code {child.poll()}")


def capture_window(width: int = 1360, height: int = 880) -> tuple[str, int, int]:
    text = subprocess.check_output(["xwininfo", "-name", WINDOW_TITLE], text=True, timeout=4)
    found = re.search(r"^xwininfo: Window id: (0x[0-9a-f]+)\s", text, re.M)
    assert found, "identified native window must belong to this isolated display"
    window = found.group(1)
    numbers = {}
    for key in ("Absolute upper-left X", "Absolute upper-left Y", "Width", "Height"):
        found = re.search(rf"^\s*{key}:\s*(-?\d+)\s*$", text, re.M)
        assert found, key
        numbers[key] = int(found.group(1))
    x, y = numbers["Absolute upper-left X"], numbers["Absolute upper-left Y"]
    assert (numbers["Width"], numbers["Height"]) == (width, height)
    assert 0 <= x <= 2048 - width and 0 <= y <= 1200 - height
    return window, x, y


def physical_pointer() -> list[int]:
    text = subprocess.check_output(["xdotool", "getmouselocation", "--shell"], text=True, timeout=4)
    point = dict(line.split("=", 1) for line in text.splitlines() if "=" in line)
    return [int(point["X"]), int(point["Y"])]


def preserve_close(captures: Path, out: Path) -> None:
    # Intermediate original game pixels remain useful if a later actual click
    # fails proof. Job outcome and verified.json still reject the full witness.
    for file in sorted(captures.iterdir()):
        if file.name in {"witness.json", "native-clicks.json"} or re.fullmatch(r"basic-oak-close-[a-z-]+\.png", file.name):
            shutil.copyfile(file, out / file.name)


def close_real_clicks(cmd, env, captures: Path, evidence: Path) -> None:
    controls = []
    with (evidence / "godot.log").open("xb") as log:
        game = subprocess.Popen(cmd, env=env, stdout=log, stderr=subprocess.STDOUT)
        try:
            for ordinal, label in ((1, "wood"), (2, "former_stem")):
                request = captures / f"native-click-{ordinal}.json"
                wait_for(request.is_file, game, 30, f"real X11 click request {label}")
                item = json.loads(request.read_bytes())
                assert item["label"] == label and item["click"] == ordinal
                assert (item["width"], item["height"]) == (1920, 1080)
                px, py = item["point"]
                assert int(px) == px and int(py) == py and 0 <= px < 1920 and 0 <= py < 1080
                window, x, y = capture_window(1920, 1080)
                pid = subprocess.check_output(["xdotool", "getwindowpid", window], text=True, timeout=4)
                assert int(pid.strip()) == game.pid, "refuse clicks outside the game process"
                point = [x + int(px), y + int(py)]
                subprocess.run(["xdotool", "windowfocus", "--sync", window], timeout=4, check=True)
                subprocess.run(["xdotool", "mousemove", "--sync", *(str(v) for v in point)], timeout=4, check=True)
                time.sleep(.095)  # Let the actual no-button move complete before pressing.
                before = physical_pointer()
                assert before == point
                down_time = time.monotonic_ns()
                try:
                    subprocess.run(["xdotool", "mousedown", "1"], timeout=4, check=True)
                    wait_for((captures / f"native-click-{ordinal}.down").is_file, game, 3, "Godot input-down acknowledgement")
                    time.sleep(.055)
                finally:
                    subprocess.run(["xdotool", "mouseup", "1"], timeout=4, check=True)
                up_time = time.monotonic_ns()
                after = physical_pointer()
                assert after == point, "mouse moved during actual X11 button cycle"
                controls.append({"label": label, "window_point": [int(px), int(py)], "expected_global_pointer": point,
                                 "global_pointer_before": before, "global_pointer_after": after,
                                 "down_ns": down_time, "up_ns": up_time, "window_offset": [x, y], "godot_pid": game.pid})
                (captures / f"native-click-{ordinal}.ack").write_text("Actual XTest button pair completed.\n")
            rc = game.wait(timeout=22)
            assert rc == 0, (rc, (evidence / "godot.log").read_text(errors="replace")[-4000:])
        finally:
            (captures / "native-clicks.json").write_text(json.dumps(controls, indent=2) + "\n")
            if game.poll() is None:
                game.terminate()
                try:
                    game.wait(timeout=7)
                except subprocess.TimeoutExpired:
                    game.kill()
                    game.wait(timeout=7)
            preserve_close(captures, evidence)


def combine_images(paths, output: Path, *, points=None) -> None:
    from PIL import Image, ImageDraw

    images = [Image.open(path).convert("RGB") for path, _ in paths]
    assert len(images) == 2 and images[0].size == images[1].size
    w, h = images[0].size
    result = Image.new("RGB", (w * 2 + 24, h + 38), "#f6f2e7")
    pen = ImageDraw.Draw(result)
    for n, (image, (_, title)) in enumerate(zip(images, paths)):
        x, y = 6 + n * (w + 12), 31
        result.paste(image, (x, y))
        pen.text((x + 5, 9), title, fill="#394136")
        if points is not None:
            px, py = (round(coord) for coord in points[n])
            pen.ellipse((x + px - 9, y + py - 9, x + px + 9, y + py + 9), outline="#fcf6ba", width=3)
    result.save(output)


def native_evidence(root: Path, godot: Path, evidence: Path, inputs, binding) -> None:
    assert evidence.is_dir() and not list(evidence.iterdir()), "expected new evidence folder only"
    assert os.environ.get("DISPLAY") and digest(godot) == ENGINE_SHA, "expected original pinned native Godot"
    (evidence / "bindings.json").write_text(json.dumps(binding, indent=2) + "\n")
    # No personal user data, repo writes, network game services, or uploads from here.
    # The workflow owns this disposable runner directory and uploads only the evidence folder.
    work = Path(tempfile.mkdtemp(prefix="saveguard-633-visual-", dir="/tmp"))
    all_results = {}
    for lane, source in (("baseline", STOCK), ("candidate", REVIEWED)):
        lane_evidence = evidence / lane
        lane_evidence.mkdir()
        index = inputs[lane]
        project = work / f"{lane}-game"
        n = stage(root, index, project)
        env = isolated_env(work / f"{lane}-import")
        run_logged(
            [str(godot), "--headless", "--audio-driver", "Dummy", "--path", str(project), "--editor", "--import", "--quit"],
            lane_evidence / "import.log", env, 105
        )
        all_results[lane] = {"staged_production_git_blobs": n}
        for mode in ("strip", "close", "cross"):
            env = isolated_env(work / f"{lane}-{mode}")
            row_evidence = lane_evidence / mode
            row_evidence.mkdir()
            captures = work / f"{lane}-{mode}-capture"
            captures.mkdir()
            env.update(LL_633_MODE=mode, LL_633_LANE=lane, LL_633_OUTPUT=str(captures),
                       LL_633_SOURCE=source[0], LL_633_TREE=source[1])
            cmd = [str(godot), "--display-driver", "x11", "--rendering-method", "gl_compatibility",
                   "--audio-driver", "Dummy", "--position", "0,0", "--path", str(project)]
            cmd.extend(["--max-fps", "30"])
            cmd += ["--script", "res://tabletop_witness.gd", "--", "--visual-qa", "--fresh-review", "--skip-intro", "--skip-tutorial"]
            if mode == "close":
                close_real_clicks(cmd, env, captures, row_evidence)
            else:
                run_logged(cmd, row_evidence / "godot.log", env, 64)
            strip_file = row_evidence / "native-four-facing-strip.png" if mode == "strip" else None
            result = verify(captures, *source, strip_file)
            assert result["lane"] == lane and result["mode"] == mode
            for name, _ in result["files"]:
                shutil.copyfile(captures / name, row_evidence / name)
            shutil.copyfile(captures / "witness.json", row_evidence / "witness.json")
            all_results[lane][mode] = result

    for mode in ("strip", "close", "cross"):
        prior, revised = (all_results[lane][mode]["camera_centers"] for lane in ("baseline", "candidate"))
        assert len(prior) == len(revised)
        assert all(abs(a - b) <= 2 for p, q in zip(prior, revised) for a, b in zip(p, q)), "different before/after view"
    old, new = evidence / "baseline", evidence / "candidate"
    for key, title in (("play", "Live Play"), ("through-pick", "Actual click selected the rear wall")):
        file = f"basic-oak-close-{key}.png"
        points = None
        if key != "play":
            points = [all_results[lane]["close"]["picks"]["old_stem"]["pointer"] for lane in ("baseline", "candidate")]
        combine_images(
            [(old / "close" / file, f"Previous atlas / native x6 / {title}"),
             (new / "close" / file, f"Proposed sharp tabletop / native x6 / {title}")],
            evidence / f"same-camera-x6-{key}.png", points=points
        )
    for i, scale in enumerate((3.9, 4.0, 4.1, 4.0, 3.9)):
        combine_images(
            [(old / "cross" / f"cross-{i}-first.png", f"Previous / {scale}x native first frame"),
             (new / "cross" / f"cross-{i}-first.png", f"Sharp candidate / {scale}x native first frame")],
            evidence / f"same-camera-cross-{i}.png"
        )
    (evidence / "verified.json").write_text(json.dumps(
        {"current": all_results, "prior_service": PRIOR_SERVICE}, indent=2) + "\n")
    print("Native tabletop sharpness witness complete. Review the unscaled before/after pixels for art quality.", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-bindings", action="store_true")
    parser.add_argument("--godot", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    project_root = Path(__file__).resolve().parents[2]
    info, binding = bind(project_root)
    if not args.check_bindings:
        assert args.godot and args.output, "--godot and --output are required for native capture"
        native_evidence(project_root, args.godot.resolve(), args.output.resolve(), info, binding)

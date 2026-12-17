"""Capture and verify the source-bound #633 native tabletop furniture witness."""
from __future__ import annotations

import argparse
import hashlib
import io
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


def opening_frame_error(video: Path, screenshot) -> float:
    from PIL import Image, ImageChops, ImageStat

    encoded = subprocess.check_output(
        ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-i", str(video),
         "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], timeout=20
    )
    with Image.open(io.BytesIO(encoded)) as img:
        assert img.size == screenshot.size == (1360, 880)
        # Judge the actual visible cafe, not lossy UI text. This rejects an
        # accidentally recorded black or outside-of-window frame.
        crop = (280, 250, 1080, 780)
        x = img.convert("RGB").crop(crop).resize((80, 53), Image.Resampling.BILINEAR)
        y = screenshot.crop(crop).resize((80, 53), Image.Resampling.BILINEAR)
        return max(ImageStat.Stat(ImageChops.difference(x, y)).mean)


def verify(folder: Path, source: str, tree: str, video: Path | None, strip: Path | None) -> dict:
    doc = json.loads((folder / "witness.json").read_bytes())
    assert doc["source_claim"] == source and doc["tree_claim"] == tree
    assert doc["mode"] in ("strip", "close", "service") and doc["lane"] in ("baseline", "candidate")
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
        if doc["lane"] == "candidate":
            assert hole["selected_table_id"] < 0 and hole["wall"].startswith("x:")
        result["picks"] = {"wood": wood, "old_stem": hole}
        result["edge_fidelity"] = "Inspect original native x6 pixels side by side; capture validation is not style approval."
    elif doc["mode"] == "service":
        items = {row["stage"]: row for row in doc["markers"]}
        expected = ("empty", "seat", "plate_pickup_lead_in", "served", "cleared")
        assert tuple(items) == expected and len(doc["markers"]) == len(items)
        empty, seat, lead, served, cleared = (items[name] for name in expected)
        assert seat["wall_ms"] < lead["wall_ms"] < served["wall_ms"] and lead["plate_owner"] == "staff"
        assert [a["engine_frame"] for a in (empty, seat, served, cleared)] == sorted(set(
            a["engine_frame"] for a in (empty, seat, served, cleared)))
        assert empty["wall_ms"] < seat["wall_ms"] < served["wall_ms"] < cleared["wall_ms"]
        assert served["guest_id"] == seat["guest_id"] == cleared["guest_id"]
        assert served["signed_plain_water"] and served["plate_owner"] == served["drink_owner"] == "table"
        def ownership(expected):
            return {"fixed_table_count": 1, "plate_rim_count": expected, "signed_glass_count": expected}

        assert doc["notes"]["empty_commands"] == ownership(0) and served["commands"] == ownership(1)
        assert cleared["commands"] == ownership(0)
        assert cleared["payouts"] == [[served["guest_id"], 200]] and not cleared["remaining_visible_meal"]
        wall_seconds = (cleared["wall_ms"] - seat["wall_ms"]) / 1000
        engine_seconds = cleared["animation_time"] - seat["animation_time"]
        assert .88 <= engine_seconds / wall_seconds <= 1.12, "timing drift; do not call the clip real-speed evidence"
        result.update(wall_seconds=wall_seconds, engine_seconds=engine_seconds, marks=doc["markers"])
        assert {"service-empty.png", "service-served.png", "service-cleared.png"} == set(by_file)
        for row in by_file.values():
            cx, cy = row["table_center"]
            assert row["viewport"] == [1360, 880] and row["crop"] == [0, 0, 1360, 880]
            assert row["live_world"] and not row["editing"] and abs(row["scale"] - 2.0) < .005
            assert 188 <= cx <= 1172 and 182 <= cy <= 750, "physical tabletop crop clipped"
        if doc["notes"]["video_gate"]:
            assert video is not None and video.is_file() and video.stat().st_size > 1000
            cmd = ["ffprobe", "-v", "error", "-count_frames", "-show_entries", "format=duration:stream=width,height,r_frame_rate,nb_read_frames",
                   "-select_streams", "v:0", "-of", "json", str(video)]
            info = json.loads(subprocess.check_output(cmd, text=True))
            assert info["streams"][0]["width"] == 1360 and info["streams"][0]["height"] == 880
            assert info["streams"][0]["r_frame_rate"] == "30/1"
            dur = float(info["format"]["duration"])
            assert cleared["wall_ms"] / 1000 + .45 <= dur <= cleared["wall_ms"] / 1000 + 6, "truncated or wrong movie"
            frames = int(info["streams"][0]["nb_read_frames"])
            assert .93 <= frames / (dur * 30) <= 1.05, "recorded video frame coverage does not fit 30 fps"
            camera_error = opening_frame_error(video, picture(folder, by_file["service-empty.png"]))
            assert camera_error <= 20, f"recorded window does not match actual opening scene: {camera_error}"
            result.update(video_duration=dur, video_sha256=digest(video), video_frames=frames,
                          opening_capture_mean_channel_error=camera_error,
                          review_lead_in_seconds=max(0., lead["wall_ms"]/1000 - 2.0))
        else:
            assert {"service-empty.png", "service-served.png", "service-cleared.png"} == set(by_file)
            result["video"] = "Not recorded. Do not present stills as an uninterrupted animation."
    else:
        raise ValueError(doc["mode"])
    return result


STOCK = ("afe06530434da8593965f92be1a191b6f703d687", "dd1acd1d274f3bdb40f346e10a3209d8718d68e1")
REVIEWED = ("a729781b74d1e6c634007714272ae5113ae898f5", "41303c835414bd26300e9cc1cb6a8cf8f1e8870d")
ENGINE_SHA = "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3"
INITIAL_WITNESS = ("ef382b3a142d319891b15f14eae83ce55b01bcd1", "8f39eea75aff3314299f271b3d8f9c73c7a28e93")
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


def bind(root: Path):
    event_head = os.environ["REVIEW_PR_HEAD"]
    synthetic = os.environ["GITHUB_SHA"]
    assert re.fullmatch("[0-9a-f]{40}", event_head) and re.fullmatch("[0-9a-f]{40}", synthetic)
    assert git(root, "rev-parse", "HEAD").decode().strip() == synthetic
    # Query the actual checked-out Git object; a shallow log omits parents.
    header = git(root, "cat-file", "-p", "HEAD").split(b"\n\n", 1)[0]
    parents = [line.removeprefix(b"parent ").decode() for line in header.splitlines() if line.startswith(b"parent ")]
    assert parents == [STOCK[0], event_head], (parents, STOCK[0], event_head)
    head_header = git(root, "cat-file", "-p", event_head).split(b"\n\n", 1)[0]
    head_parents = [line.removeprefix(b"parent ").decode() for line in head_header.splitlines() if line.startswith(b"parent ")]
    assert head_parents == [INITIAL_WITNESS[0]], "expected the one verifier correction directly on the initial witness"
    first = git(root, "cat-file", "-p", INITIAL_WITNESS[0]).split(b"\n\n", 1)[0]
    first_parents = [line.removeprefix(b"parent ").decode() for line in first.splitlines() if line.startswith(b"parent ")]
    assert first_parents == [REVIEWED[0]], "initial witness must descend directly from the exact receipt head"
    assert git(root, "rev-parse", INITIAL_WITNESS[0] + "^{tree}").decode().strip() == INITIAL_WITNESS[1]
    initial_leaves = leaves(root, INITIAL_WITNESS[0])
    correction_leaves = leaves(root, event_head)
    assert set(initial_leaves) == set(correction_leaves)
    assert {key for key in correction_leaves if initial_leaves[key] != correction_leaves[key]} == {WORKFLOW, "tools/diagnostics/tabletop_visual_review.py"}, "correction must not modify any game or capture input"
    info = {}
    for lane, expected in (("baseline", STOCK), ("candidate", REVIEWED)):
        actual = tuple(git(root, "rev-parse", expected[0], expected[0] + "^{tree}").decode().splitlines())
        assert actual == expected, (lane, actual)
        info[lane] = leaves(root, expected[0])
    assert not git(root, "status", "--porcelain", "--untracked-files=normal"), "dirty witness checkout"
    merged = leaves(root)
    require_witness_only(info["candidate"], merged)
    assert correction_leaves == merged, "unexpected discrepancy between corrected PR head and actual synthetic tree"
    original_workflow = git(root, "show", f"{REVIEWED[0]}:{WORKFLOW}")
    witness_workflow = git(root, "show", f"HEAD:{WORKFLOW}")
    suffix = witness_workflow.removeprefix(original_workflow)
    assert witness_workflow.startswith(original_workflow) and suffix.startswith(b"\n  native-tabletop:\n")
    assert not any(line.startswith(b"  ") and not line.startswith(b"    ") for line in suffix.splitlines()[2:]), "existing Geometry jobs must remain untouched"
    report = {
        "synthetic_pr": synthetic, "synthetic_tree": git(root, "rev-parse", "HEAD^{tree}").decode().strip(),
        "actual_parents": parents, "test_only_head_parents": head_parents, "initial_witness": INITIAL_WITNESS,
        "initial_witness_parents": first_parents, "baseline": STOCK, "candidate": REVIEWED,
        "exact_test_only_paths": {path: merged[path][1] for path in sorted(WITNESS_PATHS | {WORKFLOW})},
        "authority": "X11 only; not a canonical atlas replay, browser run, or low-end GPU benchmark",
    }
    print(json.dumps(report, indent=2), flush=True)
    return info, report


def git_blob(path: Path) -> str:
    assert path.is_file() and not path.is_symlink(), str(path)
    payload = path.read_bytes()
    return hashlib.sha1(f"blob {len(payload)}\0".encode() + payload).hexdigest()


def stage(root: Path, index, path: Path) -> int:
    # Read the two authenticated Git objects directly. No checkout overlays,
    # historical writable mount, ignored player files, or extra clones.
    path.mkdir()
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
        expected[target] = entry[1]
    assert len(expected) == 527, "unexpected reviewed native project closure"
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


def capture_window() -> tuple[int, int]:
    text = subprocess.check_output(["xwininfo", "-name", WINDOW_TITLE], text=True, timeout=4)
    numbers = {}
    for key in ("Absolute upper-left X", "Absolute upper-left Y", "Width", "Height"):
        found = re.search(rf"^\s*{key}:\s*(-?\d+)\s*$", text, re.M)
        assert found, key
        numbers[key] = int(found.group(1))
    x, y = numbers["Absolute upper-left X"], numbers["Absolute upper-left Y"]
    assert (numbers["Width"], numbers["Height"]) == (1360, 880)
    assert 0 <= x <= 2048 - 1360 and 0 <= y <= 1200 - 880
    return x, y


def record_service(cmd, env, captures: Path, evidence: Path) -> Path:
    progress = captures / "recorder.progress"
    motion = evidence / "native-full-visit.mp4"
    recorder = None
    with (evidence / "godot.log").open("xb") as g_log, (evidence / "recorder.log").open("xb") as r_log:
        game = subprocess.Popen(cmd, env=env, stdout=g_log, stderr=subprocess.STDOUT)
        try:
            wait_for((captures / "recorder-wait").is_file, game, 40, "native window")
            x, y = capture_window()
            display = os.environ["DISPLAY"]
            assert re.fullmatch(r":\d+(?:\.\d+)?", display), "isolated Xvfb display required"
            recorder = subprocess.Popen(
                ["ffmpeg", "-nostdin", "-n", "-hide_banner", "-loglevel", "warning", "-progress", str(progress),
                 "-f", "x11grab", "-draw_mouse", "0", "-framerate", "30", "-video_size", "1360x880",
                 "-i", f"{display}+{x},{y}", "-c:v", "libx264", "-preset", "ultrafast",
                 "-threads", "2", "-pix_fmt", "yuv420p", "-b:v", "450k", "-maxrate", "550k", "-bufsize", "1M",
                 "-movflags", "+faststart", str(motion)], stdout=r_log, stderr=subprocess.STDOUT
            )

            def recording():
                assert recorder.poll() is None, f"recorder exited: {recorder.returncode}"
                if progress.exists():
                    return re.search(r"^frame=\s*[1-9]\d*\s*$", progress.read_text(errors="replace"), re.M)
                return False

            wait_for(recording, game, 12, "actual first video frame")
            (captures / "recorder-ready").write_text("A real window frame has reached the recorder.\n")
            rc = game.wait(timeout=192)
            assert rc == 0 and recorder.poll() is None, (rc, recorder.poll())
        finally:
            if game.poll() is None:
                game.terminate()
                try:
                    game.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    game.kill()
                    game.wait(timeout=8)
            if recorder is not None and recorder.poll() is None:
                recorder.send_signal(signal.SIGINT)
                try:
                    recorder.wait(timeout=12)
                except subprocess.TimeoutExpired:
                    recorder.kill()
                    recorder.wait(timeout=8)
                    raise RuntimeError("recorder did not finalize the uninterrupted clip")
    assert recorder is not None and recorder.returncode in (0, 255), "no finalized recorder output"
    return motion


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
        for mode in ("strip", "close", "service") if lane == "candidate" else ("strip", "close"):
            env = isolated_env(work / f"{lane}-{mode}")
            row_evidence = lane_evidence / mode
            row_evidence.mkdir()
            captures = work / f"{lane}-{mode}-capture"
            captures.mkdir()
            env.update(LL_633_MODE=mode, LL_633_LANE=lane, LL_633_OUTPUT=str(captures),
                       LL_633_SOURCE=source[0], LL_633_TREE=source[1])
            cmd = [str(godot), "--display-driver", "x11", "--rendering-method", "gl_compatibility",
                   "--audio-driver", "Dummy", "--position", "0,0", "--path", str(project)]
            if mode != "service":
                cmd.extend(["--max-fps", "30"])
            cmd += ["--script", "res://tabletop_witness.gd", "--", "--visual-qa", "--fresh-review", "--skip-intro", "--skip-tutorial"]
            video = None
            if mode == "service":
                env["LL_633_RECORD_GATE"] = str(captures / "recorder-ready")
                video = record_service(cmd, env, captures, row_evidence)
            else:
                run_logged(cmd, row_evidence / "godot.log", env, 64)
            strip_file = row_evidence / "native-four-facing-strip.png" if mode == "strip" else None
            result = verify(captures, *source, video, strip_file)
            assert result["lane"] == lane and result["mode"] == mode
            for name, _ in result["files"]:
                shutil.copyfile(captures / name, row_evidence / name)
            shutil.copyfile(captures / "witness.json", row_evidence / "witness.json")
            all_results[lane][mode] = result

    for mode in ("strip", "close"):
        prior, revised = (all_results[lane][mode]["camera_centers"] for lane in ("baseline", "candidate"))
        assert len(prior) == len(revised)
        assert all(abs(a - b) <= 2 for p, q in zip(prior, revised) for a, b in zip(p, q)), "different before/after view"
    old = evidence / "baseline"
    new = evidence / "candidate"
    a, b = (all_results[lane]["close"]["picks"] for lane in ("baseline", "candidate"))
    combine_images(
        [(old / "close" / "basic-oak-close-play.png", "Original / native x6 / live Play"),
         (new / "close" / "basic-oak-close-play.png", "Bare tabletop / native x6 / live Play")],
        evidence / "same-camera-close.png"
    )
    combine_images(
        [(old / "close" / "basic-oak-close-through-pick.png", "Original / click at prior flower"),
         (new / "close" / "basic-oak-close-through-pick.png", "Bare tabletop / same click at visible wall")],
        evidence / "same-camera-pointer.png", points=[a["old_stem"]["pointer"], b["old_stem"]["pointer"]]
    )
    service = all_results["candidate"]["service"]
    lead = service["review_lead_in_seconds"]
    # A convenience excerpt only: preserve actual frame order and 1x cadence.
    # Stream-copy at the previous keyframe rather than interpolating or retiming.
    fast = new / "service" / "native-service-review-1x.mp4"
    run_logged(["ffmpeg", "-nostdin", "-n", "-hide_banner", "-loglevel", "error", "-ss", f"{lead:.3f}",
                "-i", str(new / "service" / "native-full-visit.mp4"), "-map", "0:v:0", "-c", "copy",
                "-movflags", "+faststart", str(fast)], new / "service" / "excerpt.log", {}, 45)
    service["excerpt"] = {"sha256": digest(fast), "seek_requested_seconds": lead,
                          "note": "Preceding native keyframe through finish; no retiming; full clip retained"}
    (evidence / "verified.json").write_text(json.dumps(all_results, indent=2) + "\n")
    print("Native tabletop witness complete; edge and style approval require normal-size and close game-frame review.", flush=True)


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

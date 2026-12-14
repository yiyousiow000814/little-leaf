"""Rebuild and validate the #597 Stove B asset in an empty directory, never in game/."""

from pathlib import Path
import argparse
import hashlib
import json
import os
import shutil
import subprocess

from PIL import Image

SOURCE = Path(__file__).resolve().parent
MANIFEST = json.loads((SOURCE / "manifest.json").read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(path, expected):
    if sha(path) != expected:
        raise ValueError(f"Digest mismatch: {path.name}")


def run(label, command, output, env):
    log = output / "logs" / (label + ".txt")
    print(label, flush=True)
    with log.open("w") as stream:
        result = subprocess.run(command, cwd=output, env=env, stdout=stream,
                                stderr=subprocess.STDOUT, timeout=1200)
    text = log.read_text(errors="replace")
    if result.returncode or "SCRIPT ERROR" in text:
        raise RuntimeError(f"{label} failed; see {log}")
    return text


def export(art, output, env, threads):
    for name in ("foundation", "residual", "finish", "pressure"):
        command = [art, "-b", "-t", str(threads), "--factory-startup", "--disable-autoexec"]
        if name == "foundation":
            command.append(str(output / "objects/Little-Leaf-Simmer.blend"))
        command.extend(["--python-exit-code", "11", "-P", str(SOURCE / f"render/{name}.py")])
        if name == "foundation":
            command.extend(["--", str(output / "still")])
        run(name, command, output, env)


def prepare(output):
    # The static artwork is rendered in a 384-square, floor-rooted frame. Animated
    # overlays already include the camera and alpha margins of their own channels.
    data = json.loads((SOURCE / "layout/atlas.json").read_bytes())
    fixed = json.loads((SOURCE / "layout/static.json").read_bytes())
    poses = json.loads((output / "still/observed.json").read_bytes())["refFrame"]
    anchors = json.loads((SOURCE / "layout/grips.json").read_bytes())
    locations = {}
    for key, cell in data["cells"].items():
        name = cell["name"]
        if name in fixed:
            record = fixed[name]
            path = output / "small" / name
            with Image.open(output / "still" / name) as src:
                image = src.convert("RGBA").crop(record["bounds"])
            assert hashlib.sha256(image.tobytes()).hexdigest() == record["pixel_sha256"]
            image.save(path)
            root = record["pivot"]
        elif key == "plate":
            path = output / "objects/Dish-T1-B.png"
            root = [256, 252]
        elif key.startswith("pearl-"):
            path = output / "objects/mist" / name
            root = [192, 156]
        elif "-heat-" in key:
            path = output / "tops" / name
            root = [192, 256]
        elif "-ports-" in key:
            path = output / "raw" / name
            root = [72, 160]
        elif "-vent-" in key:
            path = output / "padded" / name
            root = [96, 320]
        else:
            raise ValueError(key)
        left, top, width, height = cell["crop"]
        assert cell["pivot"] == [root[0] - left, root[1] - top]
        with Image.open(path) as src:
            rgba = src.convert("RGBA")
            tile = rgba.crop((left, top, left + width, top + height))
        assert hashlib.sha256(tile.tobytes()).hexdigest() == cell["rgba_x4_crop"], key
        if key.endswith("-handle") or "-heat-" in key:
            if "-heat-" in key:
                grip = anchors[key[1]]["rows"][str(int(key[-2:]))]["grip"]
            else:
                grip = poses[str(int(key[1]) + 5)]["palm"]
            assert cell["anchors"]["reach"] == [a + 4*b for a, b in zip(cell["pivot"], grip)]
        cell["source_sha256"] = sha(path)
        locations[key] = str(path)
    assert len(locations) == 402
    for turn in range(4):
        with Image.open(output / "raw" / f"ports-{turn}-00.png") as start:
            assert start.convert("RGBA").getbbox() is None
    (output / "layers.json").write_text(json.dumps(data))
    (output / "input-locations.json").write_text(json.dumps(locations))


def rebuild(args):
    output = args.output.resolve()
    project = args.project.resolve()
    if output.is_relative_to(project) or output.is_relative_to(SOURCE):
        raise ValueError("Use a new directory outside the project and source folders.")
    if args.threads < 1 or not __debug__:
        raise ValueError("Use positive thread count and do not disable assertions.")
    tools = [shutil.which(name) for name in (args.blender, args.godot)]
    if not all(tools):
        raise ValueError("Specify paths to Blender and Godot.")
    blender, godot = [str(Path(tool).resolve()) for tool in tools]
    for group, directory in (("editable_input_sha256", "sources"), ("layout_sha256", "layout")):
        for name, digest in MANIFEST[group].items():
            verify(SOURCE / directory / name, digest)
    output.mkdir(parents=True, exist_ok=False)
    for folder in ("logs", "objects", "raw", "padded", "tops", "small", "check/scripts/rendering",
                   "sandbox/config", "sandbox/cache", "sandbox/data", "sandbox/temp"):
        (output / folder).mkdir(parents=True)
    for name in MANIFEST["editable_input_sha256"]:
        shutil.copyfile(SOURCE / "sources" / name, output / "objects" / name)
    for name in ("asset_frames.gd", "atlas_sprite.gd"):
        rel = Path("scripts/rendering") / name
        shutil.copyfile(project / "game" / rel, output / "check" / rel)
    shutil.copyfile(SOURCE / "layout/measurements.json", output / "measurements.json")
    shutil.copyfile(SOURCE / "render/transport.gd", output / "check/transport.gd")
    (output / "check/project.godot").write_text("config_version=5\n")
    env = dict(os.environ, STOCK=str(output), LOOP=str(output), HEAT=str(output),
               HOME=str(output / "sandbox"), XDG_CONFIG_HOME=str(output / "sandbox/config"),
               XDG_DATA_HOME=str(output / "sandbox/data"), TMPDIR=str(output / "sandbox/temp"),
               XDG_CACHE_HOME=str(output / "sandbox/cache"), TEMP=str(output / "sandbox/temp"))
    target = MANIFEST["runtime_resource"]
    command = [godot, "--headless", "--path", str(output / "check"), "--script", "res://transport.gd"]
    run("dish", command, output, dict(env, BAKE="dish"))
    verify(output / "objects/Dish-T1-B.png", MANIFEST["original_input_sha256"]["Dish-T1-B.png"])
    export(blender, output, env, args.threads)
    prepare(output)
    for label, mode in (("bake", "yes"), ("reload", "no")):
        text = run(label, command, output, dict(env, BAKE=mode, EXPECTED=target["sha256"]))
        assert "VALIDATED B station + plate archive only:" in text
        verify(output / "stove_b.frames", target["sha256"])
    report = json.loads((output / "transport.json").read_bytes())
    assert report["cells"] == target["cells"] and report["critical"]["samples"] == 128
    print("PASS:", report["cells"], "cells,", report["critical"]["samples"], "samples,", target["sha256"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--project", type=Path, default=SOURCE.parents[3],
                        help="Repository providing the Godot loader (defaults to this checkout)")
    parser.add_argument("--blender", default="blender")
    parser.add_argument("--godot", default="godot")
    parser.add_argument("--threads", type=int, default=2)
    rebuild(parser.parse_args())

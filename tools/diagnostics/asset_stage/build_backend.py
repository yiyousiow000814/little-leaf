"""Rebuild the live backend inputs from the pinned game, without a player profile."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess

import stage
from verify_frames import WALL_PACK, RIBBONS, CLOTHING_PACK

STEAM = """extends SceneTree
func _initialize():
    var artist = preload("res://scripts/rendering/illustrated_furniture.gd").new()
    artist._prepare_stove_steam_meshes()
    var ribbons = []
    for mesh in artist._stove_steam_meshes:
        ribbons.append(mesh.surface_get_arrays(0))
    var stream = FileAccess.open(OS.get_cmdline_user_args()[0], FileAccess.WRITE)
    stream.store_var(ribbons)
    stream.close()
    quit()
"""


def build(root, engine, sprites=False):
    if root.is_relative_to(stage.ROOT):
        raise ValueError("Use a new directory outside the checkout")
    root.mkdir(parents=True)
    project = root / "game"
    stage.stage(project)
    profile = root / "profile"
    profile.mkdir()
    env = dict(os.environ, LEAF_PARTS_DIR=str(root / "walls"),
               GEOMETRY_QA_SOURCE_REVISION=stage.SOURCE)
    for key in ("HOME", "APPDATA", "LOCALAPPDATA", "XDG_CONFIG_HOME", "XDG_CACHE_HOME", "XDG_DATA_HOME"):
        env[key] = str(profile)

    def run(*args):
        subprocess.run([engine, "--path", project, "--audio-driver", "Dummy", *args],
                       check=True, env=env, timeout=180)

    env.pop("LITTLE_LEAF_PACK_PAGES", None)
    run("--headless", "--import")
    export = root / "capture_wall_planes.gd"
    export.write_bytes(stage.git("show", stage.SOURCE + ":tests/geometry_qa/capture_wall_planes.gd"))
    run("--script", export)
    steam = root / "steam.bin"
    planes = root / "cafe_planes.bin"
    script = root / "steam.gd"
    script.write_text(STEAM, encoding="utf-8")
    run("--headless", "--script", script, "--", steam)
    run("--headless", "--script", stage.HERE / "compile_planes.gd", "--",
        root / "walls", steam, planes)
    for path, expected in ((steam, RIBBONS), (planes, WALL_PACK)):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        print(path.name, digest)
        if digest != expected:
            raise ValueError("Different asset generation, stop before comparing")

    if sprites:
        # Preserve the original request split and insertion order for byte parity.
        producer = "79660b1f3304e0dff2941016c2199bcd5f2e265d"
        script = root / "capture_service_parts.gd"
        script.write_bytes(stage.git("show", producer + ":tests/geometry_qa/capture_service_parts.gd"))
        batches = json.loads((stage.HERE / "shirt_requests.json").read_bytes())
        for name, selection, requests in zip(("parts", "shirts"), ("", "appearance"), batches, strict=True):
            env.update(LEAF_PARTS_DIR=str(root / name), LEAF_PARTS_SET=selection,
                       LEAF_BAKE_REQUESTS=json.dumps(requests), GEOMETRY_QA_SOURCE_REVISION=producer)
            run("--script", script)
        loose = root / "loose.bin"
        run("--headless", "--script", stage.HERE / "compile_planes.gd", "--",
            root / "walls", steam, loose, root / "parts", root / "shirts")
        if hashlib.sha256(loose.read_bytes()).hexdigest() != CLOTHING_PACK:
            raise ValueError("Different loose layers, stop before comparing")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--engine", default=os.environ.get("GODOT_BIN", "godot"))
    parser.add_argument("--sprites", action="store_true")
    args = parser.parse_args()
    build(args.output.resolve(), args.engine, args.sprites)

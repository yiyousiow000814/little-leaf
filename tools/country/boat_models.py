"""Restore exactly the approved #740 sources and bake once with Godot 4.6.3."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import os
import subprocess

DESIGN = "36d29ea68c82fddcda972e82e35378a354bfe5b5"
SOURCE = f"{DESIGN}:docs/design/world/codex/共用/船/模型/"
HELD = {"共用_渡轮", "星川_水上巴士"}


def source(name):
    return subprocess.check_output(["git", "-c", "gc.auto=0", "show", SOURCE + name])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", default="godot")
    args = parser.parse_args()
    raw = json.loads(source("船.json"))
    approved = [None if row["船"] in HELD else row for row in raw]
    assert len(approved) == 23 and approved[5] is None and approved[20] is None
    output = Path("game/terrain/boats")
    with TemporaryDirectory(prefix="leaf-hulls-") as tmp:
        names = [row["船"] for row in approved if row]
        for name in names + ["共用_小渡轮_里面"]:
            path = Path(tmp, name + ".glb")
            path.write_bytes(source(path.name))
        data = json.dumps(approved, ensure_ascii=False, indent=1) + "\n"
        (output / "catalog.json").write_bytes(data.encode())
        subprocess.run([args.godot, "--headless", "--path", "game", "--script",
                        "res://terrain/boats/bake.gd"], env=dict(os.environ, HULLS=tmp), check=True)


if __name__ == "__main__":
    main()

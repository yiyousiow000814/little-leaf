"""Bake the exact approved third-batch #740 boats with Godot 4.6.3."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import os
import subprocess
from boat_ferry_rail_faces import build as build_ferry_rails
from boat_collision_faces import build as build_collisions

DESIGN = "cd550a02e1cb21732cafb89e80c88a70af2dde3a"
OLD_DESIGN = "b64759358e76a448eb40542ea690805cde18fb3a"
SOURCE_DIR = "docs/design/world/codex/共用/船/模型/"
ROOMS = (5, 16, 20)
ACCEPTED_FERRY = 20

def source(name, design=DESIGN):
    return subprocess.check_output(["git", "-c", "gc.auto=0", "show", f"{design}:{SOURCE_DIR}{name}"])

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", default="godot")
    parser.add_argument("--only", type=int, nargs="+", choices=range(23))
    args = parser.parse_args()
    old = [r for r in json.loads(source("船.json", OLD_DESIGN)) if not r["船"].endswith("_里面")]
    latest = {r["船"]:r for r in json.loads(source("船.json"))}
    approved = [latest[r["船"]] for r in old]
    assert len(approved) == 23 and approved[ACCEPTED_FERRY]["船"] == "共用_渡轮"
    # The accepted ferry bank is already exact, including its historic pane
    # trim. Leave its raw four SCNs untouched unless explicitly requested.
    selected = set(args.only if args.only is not None else (i for i in range(23) if i != ACCEPTED_FERRY))
    output = Path("game/terrain/boats")
    (output / "catalog.json").write_text(json.dumps(approved, ensure_ascii=False, indent=1) + "\n")
    build_ferry_rails(source, lambda n: source(n, OLD_DESIGN), output / "ferry_rail_faces.gd")
    build_collisions(source, output / "collision_faces.bin")
    with TemporaryDirectory(prefix="leaf-hulls-") as tmp:
        # One model per process; no editor or whole-map import needed.
        for i in sorted(selected):
            name=approved[i]["船"]
            names=[name]+([name+"_里面"] if i in ROOMS else [])
            for filename in names:
                path=Path(tmp,filename+".glb")
                path.write_bytes(source(path.name))
            subprocess.run([args.godot,"--headless","--path","game","--script","res://terrain/boats/bake.gd"],
                           env=dict(os.environ,HULLS=tmp,HULL_IDS=str(i)),check=True)
            for filename in names:
                Path(tmp,filename+".glb").unlink()

if __name__ == "__main__":
    main()

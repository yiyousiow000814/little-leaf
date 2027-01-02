"""Restore exactly the approved #740 sources and bake once with Godot 4.6.3."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import os
import subprocess
from boat_ferry_rail_faces import build as build_ferry_rails

DESIGN = "b64759358e76a448eb40542ea690805cde18fb3a"
CABIN_DESIGN = "3d5ce93d39dfa99ad561b55047b546088fefa2a6"
SOURCE_DIR = "docs/design/world/codex/共用/船/模型/"
CABIN_IDS = (20,)
ROOMS = (5, 16, 20)


def source(name, design=DESIGN):
    return subprocess.check_output(["git", "-c", "gc.auto=0", "show", f"{design}:{SOURCE_DIR}{name}"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", default="godot")
    parser.add_argument("--only", type=int, nargs="+", choices=range(23))
    args = parser.parse_args()
    approved = [r for r in json.loads(source("船.json")) if not r["船"].endswith("_里面")]
    assert len(approved) == 23
    latest = {r["船"]: r for r in json.loads(source("船.json", CABIN_DESIGN))}
    cabin_names = {approved[i]["船"] for i in CABIN_IDS}
    for i in CABIN_IDS:
        approved[i] = latest[approved[i]["船"]]
    selected = set(args.only or range(len(approved)))
    output = Path("game/terrain/boats")
    with TemporaryDirectory(prefix="leaf-hulls-") as tmp:
        names = [approved[i]["船"] for i in selected]
        for name in names + [approved[i]["船"] + "_里面" for i in ROOMS if i in selected]:
            path = Path(tmp, name + ".glb")
            design = CABIN_DESIGN if name.removesuffix("_里面") in cabin_names else DESIGN
            path.write_bytes(source(path.name, design))
        data = json.dumps(approved, ensure_ascii=False, indent=1) + "\n"
        build_ferry_rails(lambda n: source(n, CABIN_DESIGN), source, output / "ferry_rail_faces.gd")
        (output / "catalog.json").write_bytes(data.encode())
        subprocess.run([args.godot, "--headless", "--path", "game", "--script",
                        "res://terrain/boats/bake.gd"], env=dict(os.environ, HULLS=tmp, HULL_IDS=",".join(map(str, sorted(selected)))), check=True)


if __name__ == "__main__":
    main()

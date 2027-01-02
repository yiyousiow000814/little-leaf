"""Restore exactly the approved #740 sources and bake once with Godot 4.6.3."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import os
import subprocess

DESIGN = "b64759358e76a448eb40542ea690805cde18fb3a"
RICE_DESIGN = "98f1446f713b28570fc11d1896140d66313b6d2e"
SOURCE_DIR = "docs/design/world/codex/共用/船/模型/"
RICE = "千层湾_稻船"
ROOMS = (5, 16, 20)


def source(name, design=DESIGN):
    return subprocess.check_output(["git", "-c", "gc.auto=0", "show", f"{design}:{SOURCE_DIR}{name}"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", default="godot")
    parser.add_argument("--only", type=int, nargs="+", choices=range(23))
    args = parser.parse_args()
    approved = [r for r in json.loads(source("船.json")) if not r["船"].endswith("_里面")]
    assert len(approved) == 23 and approved[1]["船"] == RICE
    # Only the author's independently reviewed rice-boat replacement.
    rice = [r for r in json.loads(source("船.json", RICE_DESIGN)) if r["船"] == RICE]
    assert len(rice) == 1
    approved[1] = rice[0]
    selected = set(args.only or range(len(approved)))
    output = Path("game/terrain/boats")
    with TemporaryDirectory(prefix="leaf-hulls-") as tmp:
        names = [approved[i]["船"] for i in selected]
        for name in names + [approved[i]["船"] + "_里面" for i in ROOMS if i in selected]:
            path = Path(tmp, name + ".glb")
            path.write_bytes(source(path.name, RICE_DESIGN if name == RICE else DESIGN))
        data = json.dumps(approved, ensure_ascii=False, indent=1) + "\n"
        (output / "catalog.json").write_bytes(data.encode())
        subprocess.run([args.godot, "--headless", "--path", "game", "--script",
                        "res://terrain/boats/bake.gd"], env=dict(os.environ, HULLS=tmp, HULL_IDS=",".join(map(str, sorted(selected)))), check=True)


if __name__ == "__main__":
    main()

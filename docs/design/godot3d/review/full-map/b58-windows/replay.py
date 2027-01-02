"""Run from the repository root on the B58 baseline with both review commits fetched."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

BASE = "5c88dc0318bca07d7f251a8e5ac41f22e8becab5"
DATA = "64eba4685d8121abf1112169c34779a03b1e2df8"
DOCS = "ba53c334b2d731a2621ecf23bccb257e65a264f5"
HERE = Path(__file__).resolve().parent


def git(*args):
    return subprocess.check_output(["git", *args])


def verify():
    git("diff", "--quiet", BASE, "--", "game")
    files = json.loads(git("show", DOCS + ":docs/design/godot3d/review/B58/expected-manifest.json"))["files"]
    changes = git("diff", "--name-only", BASE, DATA).decode().splitlines()
    if len(files) != 10 or sorted(files) != sorted(changes):
        raise ValueError("Changed B58 file list")
    for key, ref in [("old_git_blob", BASE), ("candidate_git_blob", DATA)]:
        for name, record in files.items():
            if not name.startswith("game/") or git("rev-parse", ref + ":" + name).decode().strip() != record[key]:
                raise ValueError(name)
    return files


def replay(godot, dest):
    files = verify()
    print("B58 10/10 verified")
    if godot == "--verify":
        return
    out = Path(dest).resolve()
    out.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(HERE / "cases.json", out / "cases.json")
    with zipfile.ZipFile(out / "after.zip", "w", zipfile.ZIP_DEFLATED) as pack:
        for name in files:
            pack.writestr(name[5:], git("show", DATA + ":" + name))
    for mode in ("before", "after"):
        (out / mode).mkdir()
        probes = "11098" if mode == "before" else "456 11093 11098 11735 11738 11744"
        for script in ("rooms", "paths", "spot"):
            args = [godot, "--path", "game", "--windowed", "--resolution", "1920x1080",
                    "--disable-vsync", "--script", str(HERE / (script + ".gd")), "--", out.as_posix(), mode]
            if script == "spot":
                args.extend(probes.split())
            with (out / mode / (script + ".log")).open("wb") as log:
                subprocess.run(args, check=True, stdout=log, stderr=subprocess.STDOUT)


if __name__ == "__main__":
    replay(sys.argv[1], None if sys.argv[1] == "--verify" else sys.argv[2])

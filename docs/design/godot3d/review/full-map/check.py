"""Run the two independent full-map checks on the recorded base, never together."""

import argparse
import subprocess
import zipfile
from pathlib import Path


def git(*args):
    return subprocess.check_output(["git", *args])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("godot", type=Path)
    parser.add_argument("case", choices=("oasis", "grate"))
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    case = args.case
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    base = "1a940f1f83a"
    commit, keys = {
        "oasis": ("36b4f8d06da99b25a4be9e8a6863def4ec41fa97", ["fleet/road.gd"]),
        "grate": (
            "b4cae47f7975c3f0858c9e8fdbcf512beaf11f94",
            ["places/main.gd", "places/b21_grates.bin", "places/b21_crossings.gd"],
        ),
    }[case]
    if git("diff", "--name-only", base, "--", "game/").strip():
        raise SystemExit("Use a clean game matching " + base)
    if case == "grate" and Path("game/terrain/places/b21_grates.bin").exists():
        raise SystemExit("The baseline already contains a grate overlay")
    with zipfile.ZipFile(out / (case + "New.zip"), "x") as pack:
        for key in keys:
            file = "terrain/" + key
            pack.writestr(file, git("show", commit + ":game/" + file))
    runs = []
    for suffix in ("Old", "New"):
        root = out / (case + suffix)
        with root.with_suffix(".log").open("wb") as f:
            subprocess.run(
                [
                    args.godot,
                    "--path",
                    "game",
                    "--windowed",
                    "--disable-vsync",
                    "--resolution",
                    "1280x720",
                    "--quit-after",
                    "2500",
                    "--script",
                    Path(__file__).resolve().with_name(case + ".gd"),
                    "--",
                    root,
                ],
                check=True,
                stdout=f,
                stderr=subprocess.STDOUT,
            )
        lines = (
            root.with_suffix(".log")
            .read_text(encoding="utf8", errors="replace")
            .splitlines()
        )
        runs.append(lines)
        issues = [
            s for s in lines if s.startswith(("BLOCK ", "SCRIPT ERROR:", "ERROR:"))
        ]
        if issues:
            raise SystemExit(issues[:8])
        expected = 3 if case == "oasis" else 15
        if len(list(out.glob(root.name + "*.jpg"))) != expected:
            raise SystemExit("Missing frames: " + root.name)
        if case == "grate":
            if sum(l.startswith("PASS ") for l in lines) != 20:
                raise SystemExit("Missing crossing routes")
        elif sum(l.startswith("steps ") and ") 30 (" in l for l in lines) != 2:
            raise SystemExit("Check the two parking-space paths")
    if case == "grate":
        with (out / "signals.log").open("wb") as f:
            subprocess.run(
                [
                    args.godot,
                    "--path",
                    "game",
                    "--windowed",
                    "--disable-vsync",
                    "--resolution",
                    "1280x720",
                    "--quit-after",
                    "2500",
                    "--script",
                    Path(__file__).resolve().with_name("signals.gd"),
                    "--",
                    out / "grateNew",
                ],
                check=True,
                stdout=f,
                stderr=subprocess.STDOUT,
            )
        if len(list(out.glob("grateNew*_night*.jpg"))) != 12:
            raise SystemExit("Missing night views")
    if case == "oasis":
        old, new = [
            sorted(l for l in lines if l.startswith("model ")) for lines in runs
        ]
        removed = [
            l for l in old if "13654.78, 84.689, 7727.98" in l and "car_sha" in l
        ]
        if len(removed) != 1 or len(new) != 8 or sorted(new + removed) != old:
            raise SystemExit("Unexpected vehicle change")
    print("Recorded", case, "in", out, "Inspect images before accepting.")


if __name__ == "__main__":
    main()

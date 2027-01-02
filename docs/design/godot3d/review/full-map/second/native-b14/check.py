from pathlib import Path
import argparse
import subprocess as sp
import tempfile
import zipfile

BASE = "0b8f103e800418d4fda44a13c3c9d3f67a607987"
QA = "c282c5d34bb67bb36aa1e92c2b302f31ec3264ee"
CANDIDATE = "eccb44943a33254a3e881305d3fc91a201c71ae7"
SCRIPT = "docs/design/godot3d/review/B14/collision-recheck/b14_collision_recheck_full.gd"


def validate(mode, log):
    stops = [line for line in log.splitlines() if line.startswith("B14_ROUTE_STOP ")]
    required = [
        "Godot Engine v4.6.3.",
        "B14_FULL_CELLS props=11499 floor=11208 markings=11209 kind=2 props_active=true attached_before_native_move=0",
        "props_registered=true",
        f"B14_FULL_RESULT mode={mode} center_correct=12/12 clearance_correct=24/24 rays_correct=3/3",
    ]
    if any(t not in log for t in required) or any(
        t in log for t in ("B14_FULL_FAIL", "ERROR:", "B14_UNSUPPORTED_ROUTE", "B14_ROUTE_NOT_REGISTERED")
    ):
        raise ValueError(f"{mode}: check registration, support and totals")
    cell = 11499 if mode == "candidate" else 11209
    for site in (5431, 5432, 5433):
        if not any(line.startswith(f"B14_FULL_RAY {site} ") and
                   f"cell={cell} layer=8 correct=true" in line for line in log.splitlines()):
            raise ValueError(f"{mode}: invalid support at {site}")
    if len(stops) != (12 if mode == "candidate" else 0) or any(
        'valid_props_collision=true' not in line or '"cell": 11499' not in line or
        '"layer": 8' not in line for line in stops
    ):
        raise ValueError(f"{mode}: wrong obstacle")
    print(mode, "center 12/12, perimeter 24/24, rays 3/3")


def run(godot, output):
    sp.run(["git", "diff", "--exit-code", "--quiet", BASE, "--", "game"], check=True)
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / Path(SCRIPT).name
        script.write_bytes(sp.check_output(["git", "show", QA + ":" + SCRIPT]))
        pack = Path(tmp) / "candidate.zip"
        with zipfile.ZipFile(pack, "w", zipfile.ZIP_DEFLATED) as z:
            for name in ("terrain/places/main.gd", "terrain/places/b14_star_tables.bin"):
                z.writestr(name, sp.check_output(["git", "show", CANDIDATE + ":game/" + name]))
        for mode in ("original", "candidate"):
            args = [godot, "--path", "game", "--windowed", "--resolution", "1280x720",
                    "--disable-vsync", "--script", script, "--", mode]
            if mode == "candidate":
                args.append(pack)
            proc = sp.run(args, stdout=sp.PIPE, stderr=sp.STDOUT, timeout=130)
            (output / (mode + ".log")).write_bytes(proc.stdout)
            proc.check_returncode()
            validate(mode, proc.stdout.decode("utf-8", errors="replace"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--godot", help="Run from the repo root on the unmodified base")
    parser.add_argument("--output", type=Path, default=Path("b14-output"))
    args = parser.parse_args()
    if args.godot:
        run(args.godot, args.output)
    else:
        for mode in ("original", "candidate"):
            validate(mode, Path(__file__).with_name(mode + ".txt").read_text(encoding="utf-8"))

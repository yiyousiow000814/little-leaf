"""Re-run from a clean, imported full game checkout with Godot 4.6.3."""
import argparse
import json
import os
from pathlib import Path
import statistics
import subprocess
import time

from metrics import summary


def invoke(label, script, arg=None):
    folder = out / label
    folder.mkdir()
    env = os.environ.copy()
    for field in ("APPDATA", "LOCALAPPDATA"):
        local = folder / field.lower()
        local.mkdir()
        env[field] = str(local)
    if script == "gates":
        (folder / "expected.json").write_bytes((src / "expected.json").read_bytes())
    data = {"walk80": "walk80", "photo": "views"}.get(script, "shots")
    args = [str(src / (data + ".json"))]
    if arg:
        args.append(str(arg))
    size = "960x540" if script in ("walk80", "gates", "seams") else "1920x1080"
    cwd = base if label in ("base", "before", "skybefore") else candidate
    command = [exe, "--path", "game", "--windowed", "--resolution", size, "--disable-vsync",
               "--script", str(src / (script + ".gd")), "--", str(folder), *args]
    options = {}
    if os.name == "nt":
        startup = subprocess.STARTUPINFO()
        startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        startup.wShowWindow = 0
        options["startupinfo"] = startup
    print("Start", label, flush=True)
    with (folder / "trace.log").open("wb") as stdout, (folder / "error.log").open("wb") as stderr:
        p = subprocess.run(command, cwd=cwd, env=env, stdout=stdout, stderr=stderr, timeout=900, **options)
    result = f"{label} exit {p.returncode}"
    (folder / "result.txt").write_text(result + "\n")
    print(result, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("godot")
    parser.add_argument("base", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--phase", choices=["all", "after", "parking", "performance"], default="all")
    opts = parser.parse_args()
    src = Path(__file__).resolve().parent
    exe = str(Path(opts.godot).resolve())
    base, candidate, out = [d.resolve() for d in (opts.base, opts.candidate, opts.out)]
    out.mkdir(exist_ok=True, parents=True)
    if opts.phase == "all":
        for job in ["views:photo", "gates:gates", "walk:walk80", "detours:detours", "seams:seams",
                    "corner:corner", "extras:extras", "detail:detail", "oasis:oasis", "light:follow", "rid:rid", "touch:touch"]:
            invoke(*job.split(":"))
    if opts.phase in ("all", "performance"):
        for label in ("base", "run1", "run2", "run3"):
            invoke(label, "normal")
    if opts.phase != "parking":
        for house in ("11051", "11082", "11084"):
            series = [summary(out / f"run{i}" / (house + "day.us")) for i in (1, 2, 3)]
            assert all(x["seconds"] >= 60 for x in series)
            pct = statistics.median(100 * x["over"] / x["frames"] for x in series)
            print(house, pct, flush=True)
            if pct > 1.0:
                invoke("diag" + house[-2:], "diag", house)
    if opts.phase != "performance":
        for label in ("before", "after"):
            invoke(label, "paired")

        for label in ("skybefore", "skyafter"):
            invoke(label, "weather")

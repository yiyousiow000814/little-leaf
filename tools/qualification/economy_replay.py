"""Run the Basic decor crash scenario twice on a staged debug project.

python -m tools.qualification.economy_replay GODOT PROJECT NEW_OUTPUT --minutes 300
Keep output outside the project. --watch TICK emits pre/post call details.
"""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess

from .economy_basic import verify_path

PLAN = "plant,table_set,parcel"
POLICY = "tests/fixtures/economy-basic.json"
SCRIPT = "tests/diagnostics/replay_economy.gd"
FOUNDATION = "tests/building/storage_workstation_journey.gd"


def result(log, code):
    if "local_vector.h:206" in log and "_work_route_length" in log:
        raise ValueError("LocalVector route crash")
    if code or re.search(r"ERROR:|WARNING:|FATAL:|CrashHandlerException|FAIL ", log):
        raise ValueError("engine diagnostic or failed exit")
    rows = [line[7:] for line in log.splitlines() if line.startswith("INVEST ")]
    if len(rows) != 1:
        raise ValueError("missing or repeated completion")
    row = json.loads(rows[0])
    del row["ms"]
    return row


def compare(a, b):
    for x, y in zip(a, b):
        if x != y:
            raise ValueError(f"first difference at tick {x['tick']}: {x} vs {y}")
    if len(a) != len(b):
        raise ValueError("truncated replay")


def run(args, directory):
    home = directory/"saveguard"
    home.mkdir(parents=True)
    env = os.environ.copy()
    for key in ("HOME", "APPDATA", "LOCALAPPDATA", "USERPROFILE", "XDG_DATA_HOME",
                "XDG_CONFIG_HOME", "XDG_CACHE_HOME"):
        env[key] = str(home)
    cmd = [str(args.engine), "--headless", "--path", str(args.project), "--quit-after", "35",
           "--script", "res://"+SCRIPT, "--", "res://"+POLICY, PLAN, "300",
           str(args.minutes), "600", str(args.seed), str(args.watch)]
    (directory/"command.json").write_text(json.dumps(cmd))
    path = directory/"engine.log"
    with path.open("wb") as stream:
        proc = subprocess.run(cmd, env=env, stdout=stream, stderr=subprocess.STDOUT, timeout=1800)
    row = result(path.read_text(encoding="utf8"), proc.returncode)
    if (row["plan"], row["seat"], row["buffer"], row["seed"], len(row["samples"])) != (
            PLAN, 300, 600, args.seed, args.minutes+1) or "timeline" not in row:
        raise ValueError("wrong reproduction conditions")
    accounting = verify_path(row, json.loads((args.project/POLICY).read_text()))
    journal, = home.rglob("route.jsonl")
    trace = [json.loads(line) for line in journal.read_text().splitlines()]
    if [x["tick"] for x in trace] != list(range(0, args.minutes*600+1, 600)):
        raise ValueError("incomplete route observation")
    with journal.with_name("route-states.jsonl").open("rb") as snapshots:
        for entry, snapshot in zip(trace, snapshots, strict=True):
            if sha256(snapshot.rstrip(b"\r\n")).hexdigest() != entry["state"]:
                raise ValueError(f"damaged snapshot at tick {entry['tick']}")
    if (args.project/FOUNDATION).exists() and any(not x.get("foundation") for x in trace):
        raise ValueError("missing shared checkpoints")
    if not 0 < trace[-1]["hits"] < trace[-1]["calls"]:
        raise ValueError("missing cold or warm route coverage")
    print(directory.name, accounting, trace[-1], flush=True)
    return trace, row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("engine", "project", "output"):
        parser.add_argument(name, type=lambda x: Path(x).resolve())
    parser.add_argument("--minutes", type=int, default=300)
    parser.add_argument("--seed", type=int, default=540)
    parser.add_argument("--watch", type=int, default=-1)
    args = parser.parse_args()
    if args.minutes < 83:
        parser.error("allow at least 83 minutes for the parcel purchase")
    if args.output.is_relative_to(args.project):
        parser.error("choose fresh evidence storage outside project")
    args.output.mkdir(parents=True)
    files = [args.engine, args.project/POLICY, *args.project.rglob("*.gd")]
    if args.engine.name.endswith("_console.exe"):
        files.append(args.engine.with_name(args.engine.name.removesuffix("_console.exe")+".exe"))
    hashes = {str(p): sha256(p.read_bytes()).hexdigest() for p in files}
    (args.output/"inputs.json").write_text(json.dumps(hashes, sort_keys=True, indent=2))
    first, left = run(args, args.output/"first")
    second, right = run(args, args.output/"second")
    compare(first, second)
    if left != right:
        raise ValueError("transaction replay mismatch")
    print("MATCH", len(first), "checkpoints", len(left["timeline"]), "settlements")


if __name__ == "__main__":
    main()

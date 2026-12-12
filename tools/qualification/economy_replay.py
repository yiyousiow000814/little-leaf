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


def latest_boundary(home, seed):
    """A torn overwrite must never hide the other slot or report stale bytes."""
    valid = []
    for path in home.rglob("investment-*.slot"):
        with path.open("rb") as stream:
            digest, _, data = stream.readline().rstrip(b"\r\n").partition(b" ")
        if digest != sha256(data).hexdigest().encode():
            continue
        state = json.loads(data)
        if state["seed"] == seed:
            valid.append(dict(state, digest=digest.decode()))
    return max(valid, key=lambda x: x["sequence"], default=None)


def run(args, directory, interrupt=False):
    try:
        return execute(args, directory, interrupt)
    except Exception as error:
        if directory.exists():
            failure = dict(seed=args.seed, error=str(error),
                           boundary=latest_boundary(directory/"saveguard", args.seed))
            (directory/"failure.json").write_text(json.dumps(failure, indent=2))
        raise


def execute(args, directory, interrupt):
    home = directory/"saveguard"
    home.mkdir(parents=True)
    env = os.environ.copy()
    for key in ("HOME", "APPDATA", "LOCALAPPDATA", "USERPROFILE", "XDG_DATA_HOME",
                "XDG_CONFIG_HOME", "XDG_CACHE_HOME"):
        env[key] = str(home)
    cmd = [str(args.engine), "--headless", "--path", str(args.project), "--quit-after", "35",
           "--script", "res://"+SCRIPT, "--", "res://"+POLICY, PLAN, "300",
           str(args.minutes), "600", str(args.seed), str(args.watch)]
    if interrupt:
        cmd.append("capture-check")
    elif args.capture_check:
        cmd.append("verify-restart")
    (directory/"command.json").write_text(json.dumps(cmd))
    path = directory/"engine.log"
    with path.open("wb") as stream:
        proc = subprocess.run(cmd, env=env, stdout=stream, stderr=subprocess.STDOUT, timeout=1800)
    log = path.read_text(encoding="utf8", errors="replace")
    (directory/"exit.json").write_text(json.dumps({"code":proc.returncode}))
    if interrupt and proc.returncode == 3 and "CONTROLLED_STOP 601" in log and not re.search(
            r"ERROR:|WARNING:|FATAL:|CrashHandlerException|FAIL |INVEST ", log):
        raise InterruptedError("controlled stop before staff tick 601")
    row = result(log, proc.returncode)
    if (row["plan"], row["seat"], row["buffer"], row["seed"], len(row["samples"])) != (
            PLAN, 300, 600, args.seed, args.minutes+1) or "timeline" not in row:
        raise ValueError("wrong reproduction conditions")
    audited = row
    if args.capture_check:
        audited = dict(row, plan="plant,table_set")
    accounting = verify_path(audited, json.loads((args.project/POLICY).read_text()))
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
    parser.add_argument("--capture-check", action="store_true",
                        help="interrupt at tick 601 and verify a fresh two-minute replay")
    args = parser.parse_args()
    if args.capture_check:
        args.minutes = 2
    elif args.minutes < 83:
        parser.error("allow at least 83 minutes for the parcel purchase")
    if args.output.is_relative_to(args.project):
        parser.error("choose fresh evidence storage outside project")
    args.output.mkdir(parents=True)
    files = [args.engine, args.project/POLICY, *args.project.rglob("*.gd")]
    if args.engine.name.endswith("_console.exe"):
        files.append(args.engine.with_name(args.engine.name.removesuffix("_console.exe")+".exe"))
    hashes = {str(p): sha256(p.read_bytes()).hexdigest() for p in files}
    (args.output/"inputs.json").write_text(json.dumps(hashes, sort_keys=True, indent=2))
    if args.capture_check:
        stopped = args.output/"interrupted"
        try:
            run(args, stopped, interrupt=True)
        except InterruptedError:
            state = json.loads((stopped/"failure.json").read_text())["boundary"]
            if not state or (state["tick"], state["phase"], state["seed"]) != (601, "staff", args.seed):
                raise ValueError("missing interrupted boundary")
        else:
            raise ValueError("missing controlled interruption")
        prefix, = stopped.rglob("route.jsonl")
        first, _ = run(args, args.output/"restart")
        compare([json.loads(line) for line in prefix.read_text().splitlines()], first[:2])
        if "STAFF_BOUNDARY "+state["digest"] not in (args.output/"restart/engine.log").read_text():
            raise ValueError("restart differs at staff tick 601")
        print("CAPTURE_OK", state["tick"], state["digest"])
        return
    first, left = run(args, args.output/"first")
    second, right = run(args, args.output/"second")
    try:
        compare(first, second)
        if left != right:
            compare([{"tick":t, "payment":[i, amount]} for t, i, amount in left["timeline"]],
                    [{"tick":t, "payment":[i, amount]} for t, i, amount in right["timeline"]])
            raise ValueError("transaction replay mismatch")
    except ValueError as error:
        (args.output/"divergence.json").write_text(json.dumps(dict(seed=args.seed, error=str(error))))
        raise
    print("MATCH", len(first), "checkpoints", len(left["timeline"]), "settlements")


if __name__ == "__main__":
    main()

"""Collect production service receipts. Run outside ordinary CI on an imported project."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
PROBE = ROOT / "tests/diagnostics/measure_economy.gd"
LAYOUTS = "starter seat far decor debt stove chef waiter land mature team cleaner slow sparse".split()


def execute(exe, script, args, marker, timeout, *, project=None):
    with tempfile.TemporaryDirectory() as home:
        env = dict(os.environ, HOME=home, APPDATA=home, LOCALAPPDATA=home,
                   XDG_DATA_HOME=home, XDG_CONFIG_HOME=home, XDG_CACHE_HOME=home)
        cmd = [exe, "--headless", "--path", project or ROOT / "game", "--script", script, "--", *args]
        run = subprocess.run(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             timeout=timeout, encoding="utf-8")
    prefix = json.loads((ROOT / "tools/ci/toolchain.json").read_text())["godot"]["runtime_prefix"]
    if run.returncode or prefix not in run.stdout or any(
            token in run.stdout for token in ("ERROR:", "WARNING:", "SCRIPT ERROR")):
        raise RuntimeError(f"{script} {args}: {run.stdout[-1000:]}")
    receipt, = [json.loads(line[len(marker):]) for line in run.stdout.splitlines() if line.startswith(marker)]
    return receipt


def revision():
    subprocess.run(["git", "diff", "--quiet", "HEAD", "--", "game", "tests/diagnostics",
                    "tools/qualification"], cwd=ROOT, check=True)
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()


def collect(exe, layout, seed, minutes, policy=None):
    options = [layout, str(seed), str(minutes * 60)]
    if policy:
        options.append(str(policy.resolve()))
    receipt = execute(exe, PROBE, options, "ECONOMY ", max(120, minutes * 5))
    if len(receipt["samples"]) != minutes or (receipt["layout"], receipt["seed"]) != (layout, seed):
        raise ValueError("incomplete run")
    receipt["revision"] = revision()
    return receipt


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("godot")
    parser.add_argument("output", type=Path)
    parser.add_argument("--policy", type=Path)
    parser.add_argument("--minutes", type=int, default=60)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--seeds", type=int, nargs="+", default=[0, 11, 29])
    parser.add_argument("--layouts", choices=LAYOUTS, nargs="+", default=LAYOUTS)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)

    head = revision()
    policy_args = [str(args.policy.resolve())] if args.policy else []
    sale = execute(args.godot, PROBE.with_name("measure_resale.gd"), policy_args, "RESALE ", 60)
    sale["revision"] = head
    (args.output / "resale.json").write_text(json.dumps(sale), encoding="utf-8")

    def measure(pair):
        layout, seed = pair
        row = collect(args.godot, layout, seed, args.minutes, args.policy)
        if row["revision"] != head:
            raise ValueError("source changed during sweep")
        path = args.output / f"{layout}-{seed}.json"
        path.write_text(json.dumps(row), encoding="utf-8")
        print(path.name, row["samples"][-1], flush=True)

    with ThreadPoolExecutor(args.workers) as pool:
        list(pool.map(measure, [(x, s) for s in args.seeds for x in args.layouts]))

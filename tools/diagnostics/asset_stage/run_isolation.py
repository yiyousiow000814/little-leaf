"""Run disposable subsystem isolation. Requires the official debug Godot binary."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess

from isolate import prepare
from isolation_report import CASES, read


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def launch(engine, stage, folder, tape, scene, arm, replay=False):
    folder.mkdir(parents=True)
    profile = str(folder/"profile")
    env = dict(os.environ, LEAF_ROUTES="1", LEAF_ROUTE_REPLAY=str(int(replay)),
               LEAF_ARM=arm, LEAF_TAPE=str(tape), PERF_SCENE=scene, PERF_OUTPUT=str(folder))
    for key in ("HOME", "APPDATA", "LOCALAPPDATA", "XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_CACHE_HOME"):
        env[key] = profile
    log = folder/"engine.log"
    with log.open("wb") as stream:
        subprocess.run([engine, "--path", str(stage), "--resolution", "1360x880",
                        "--fixed-fps", "60", "--disable-vsync", "--audio-driver", "Dummy",
                        "--", "--fresh-review"], env=env, stdout=stream,
                       stderr=subprocess.STDOUT, timeout=420, check=True)
    row = json.loads((folder/"result.json").read_bytes())
    if ("ERROR:" in log.read_text(errors="replace") or row["errors"] or row["supervision"]["hidden"]
            or row["supervision"]["source"] != (stage/"candidate.sha").read_text().strip()
            or row["supervision"]["scenario"] != scene or row["isolation"][0] != arm):
        raise ValueError("Failed isolation run: "+str(folder))
    return row


def run(native, root, engine, software=False):
    if root.is_relative_to(Path(__file__).resolve().parents[3]):
        raise ValueError("Use a fresh directory outside the repository")
    root.mkdir()
    plain = root/"plain"
    trace = root/"trace"
    prepare(native, plain)
    if not software:
        prepare(native, trace, "trace")
    results = {}
    for actors in ([104] if software else [104, 52]):
        scene = "sheets_native_planes_"+("W104M" if actors == 104 else "WM")
        folder = root/str(actors)
        tape = folder/"frames.bin"
        record = launch(engine, plain, folder/"record", tape, scene, "record", True)
        if record["isolation"][5] != actors*150 or len(record["route_replay"]) != 150:
            raise ValueError("Incomplete actor recording")
        checksum = digest(tape)
        arms = ("sprites", "presentation", "complete") if software else CASES
        summary = {}
        for i in range(2 if software else 3):
            stage = trace if i == 2 else plain
            reference = None
            for arm in reversed(arms) if i == 1 else arms:
                work = folder/str(i)/arm
                row = launch(engine, stage, work, tape, scene, arm)
                if reference is None:
                    reference = row
                if row["camera_digest"] != record["camera_digest"]:
                    raise ValueError("Camera drift")
                summary[f"{i}/{arm}"] = read(work, arm, actors, reference)
        # Keep hash work out of measured intervals.
        for arm in arms:
            if arm not in ("static", "backdrop"):
                row = launch(engine, plain, folder/"witness"/arm, tape, scene, arm, True)
                if row["route_replay"] != record["route_replay"]:
                    raise ValueError("Different actor states: "+arm)
        if digest(tape) != checksum:
            raise ValueError("Recording changed during measurement")
        results[actors] = dict(tape_sha256=checksum, runs=summary)
    (root/"summary.json").write_text(json.dumps(results, indent=2, allow_nan=False)+"\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("native", type=Path)
    parser.add_argument("result", type=Path)
    parser.add_argument("--engine", default=os.environ.get("GODOT_BIN", "godot"))
    parser.add_argument("--software", action="store_true", help="Run only the three decisive 104 actor cases")
    args = parser.parse_args()
    run(args.native.resolve(), args.result.resolve(), args.engine, args.software)

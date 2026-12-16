"""List proposed local nonces and replay hashes. This never approves a run."""
import argparse
import hashlib
import json
from pathlib import Path

from backend_contract import MODES, bind
from verify_frames import read, reference_digest, require


def propose(first, second, source):
    pins = dict(source=source, runs={}, references={}, receipts={})
    for scene in ("WM", "WLM"):
        for prefix in MODES:
            mode = prefix + scene
            pins["references"][mode] = reference_digest(first / ("watch_" + mode))
            for name, directory in (("first", first), ("second", second)):
                for tag in (("", "watch_", "watch_zoom_") if name == "first" else ("", "watch_")):
                    key = tag + mode
                    row = read(directory / key)
                    label = name + "/" + key
                    run_id = row["supervision"]["run_id"]
                    require(run_id not in pins["runs"].values(), "reused receipt")
                    pins["runs"][label] = run_id
                    pins["receipts"][label] = (reference_digest(directory / key) if tag else
                                              hashlib.sha256((directory / key / "result.json").read_bytes()).hexdigest())
                    bind(row, key, pins, label)
    return pins


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("first", type=Path)
    cli.add_argument("second", type=Path)
    cli.add_argument("--expected-source", required=True, help="Independently rebuilt stage candidate.sha")
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    candidate = propose(args.first, args.second, args.expected_source)
    with args.out.open("x", encoding="utf-8") as stream:
        json.dump(candidate, stream, indent=2, sort_keys=True)

"""Replay consistency and costs only. No approval of an independent reference."""
import argparse
import hashlib
import json
from pathlib import Path
from statistics import mean

from compare_live import compare
from paired import pool
from verify_frames import qualify, read, reference_digest, require, RIBBONS, WALL_PACK

from backend_contract import MODES, bind


def review(first, second, contract):
    nonces = set()
    sources = set()
    for scene in ("WLM", "WM"):
        expected = None
        for prefix in MODES:
            mode = prefix + scene
            receipts = []
            for root in first, second:
                for tag in (("", "watch_", "watch_zoom_") if root == first else ("", "watch_")):
                    folder = root / (tag + mode)
                    row = read(folder)
                    label = ("first/" if root == first else "second/") + tag + mode
                    actual = (reference_digest(folder) if tag else
                              hashlib.sha256((folder / "result.json").read_bytes()).hexdigest())
                    require(contract["receipts"][label] == actual, "changed receipt " + label)
                    counts = bind(row, tag + mode, contract, label)
                    if counts:
                        print(label, counts)
                    guard = row["supervision"]
                    require(guard["scenario"] == tag + mode, "unexpected mode")
                    require(guard["run_id"] not in nonces, "duplicated receipt")
                    nonces.add(guard["run_id"])
                    sources.add(guard["source"])
                    require(len(sources) == 1, "mixed source")
                    if prefix:
                        assets = guard["assets"]
                        require(assets["cafe_planes.bin"] == WALL_PACK and assets["steam.bin"] == RIBBONS,
                                "unexpected input")
                        if tag:
                            compare(root / (tag + scene), folder)
                    if not tag:
                        receipts.append(row)
            replay, reference = [root / ("watch_" + mode) for root in (second, first)]
            digest = contract["references"][mode]
            require(reference_digest(reference) == digest, "changed pinned reference")
            for root in first, second:
                qualify(root / mode, replay, reference, digest)
            expected, summary = pool([root / mode / "result.json" for root in (first, second)], expected)
            frames = [sample for row in receipts for sample in row["data"]]
            film = "".join(read(reference)["full"]).encode()
            summary.pop("adapter_input_and_rig_ms")
            summary.update(mode=mode, source=guard["source"], draws=mean(v[5] for v in frames),
                           primitives=mean(v[6] for v in frames), reference=digest,
                           full=hashlib.sha256(film).hexdigest(), independently_reviewed=False)
            print(json.dumps(summary))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first", type=Path)
    parser.add_argument("second", type=Path)
    parser.add_argument("--contract", type=Path, required=True)
    args = parser.parse_args()
    review(args.first, args.second, json.loads(args.contract.read_bytes()))

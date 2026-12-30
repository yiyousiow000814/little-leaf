"""Replay the portal subset with the same controller as round19 matching.

Run from repository root. Accept no moved starts, altered heights or second gates.
"""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tools/country"))
import through_match as match

HERE = Path(__file__).resolve().parent
MATCHING = HERE.parent / "matching2"


def verify(trials):
    approved = json.loads((MATCHING / "routes.json").read_bytes())
    original = {(r["slug"], r["id"]): r for r in approved}
    seen = set()
    for route in trials:
        key = route["slug"], route["id"]
        assert key not in seen
        seen.add(key)
        expected = original[key]
        expected["detour"] = True
        if key == ("coast", "16605"):
            gate = expected["gates"][0][0]
            assert gate[5] == 2 and .46 + .185 < gate[5] / 2
            gate[0] += gate[3] * .46
            gate[2] += gate[4] * .46
        assert route == expected, key


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--godot", required=True)
    parser.add_argument("--all", action="store_true", help="Include five control sites")
    args = parser.parse_args()
    jobs = json.loads((HERE / ("all15.json" if args.all else "routes.json")).read_bytes())
    verify(jobs)
    out = args.folder.resolve()
    out.mkdir(parents=True, exist_ok=False)
    _, _, interiors = match.inventory()
    results = match.execute(out, jobs, args.godot)
    rows = [r for _, r in match.collect(results, interiors)]
    match.save(out / "current.csv", rows)
    print("Checked", len(rows), "verified", sum(r["verified"] for r in rows))

"""Replay the fixed native X11 atlas references on a clean revision, without writing a manifest."""
import argparse
import json
from pathlib import Path

from wall_atlas_qualification import render, verified_helpers
from wall_retention_native import ROOT, git, module, require


def verify(head):
    require(git("rev-parse", "HEAD") == head, "Unexpected source head")
    require(not git("status", "--porcelain", "--untracked-files=all", "--", "game", "platform", "tests", "tools"),
            "Stage a clean checkout before qualifying atlas inputs")
    native = verified_helpers(current_art=True)
    guard = module("atlas_guard", ROOT / "tools/qualification/verify_prebaked_atlases.py")
    prior = json.loads(guard.MANIFEST.read_text())
    for name in native.NAMES:
        asset = guard.asset(name)
        require(all(prior["atlases"][name][key] == value for key, value in asset.items()),
                f"{name}: review changed PNG/import separately")
    current = guard.sources()
    previous = prior["source_sha256"]
    # New dependencies are part of the replay and require explicit reviewed
    # additions in the subsequent provenance record. Never drop an old input.
    require(previous.keys() <= current.keys(), "Review removed producers separately")
    print(json.dumps({"new_producers": sorted(current.keys() - previous.keys())}))
    changes = {"game/" + path: value for path, value in current.items() if value != previous.get(path)}
    return native, changes


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-head", required=True)
    parser.add_argument("--godot", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    helpers, changes = verify(args.expected_head)
    print(json.dumps({"head": args.expected_head, "changed_producers": changes}))
    if not args.verify_only:
        render(args, helpers, args.expected_head, changes)

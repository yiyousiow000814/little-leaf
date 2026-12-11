"""Run offline Geometry QA against a Git checkout or a partial source snapshot."""
from __future__ import annotations

import argparse
from hashlib import sha1, sha256
import json
from dataclasses import asdict, is_dataclass
from pathlib import Path
import subprocess
import sys

from .registry import discover
from .report import RuleResult, Status, build_report


def _git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args]).decode("utf-8")


def _inputs(root, snapshot):
    if snapshot is not None:
        payload = json.loads(snapshot.read_text(encoding="utf-8"))
        blobs = payload["blobs"]
        for name, expected in blobs.items():
            candidate = (root / name).resolve()
            if not candidate.is_relative_to(root):
                raise ValueError(f"Invalid snapshot path: {name}")
            raw = candidate.read_bytes()
            actual = sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
            if actual != expected:
                raise ValueError(f"Snapshot blob mismatch: {name}")
        source_files = {
            p.relative_to(root).as_posix() for p in root.rglob("*")
            if p.is_file() and p.resolve() != snapshot.resolve()
        }
        if source_files != set(blobs):
            raise ValueError("Snapshot contains unbound or missing source files.")
        return payload["revision"], payload["paths"], (
            "Partial source snapshot. Full-tree and runtime evidence are unavailable.",
        )
    if Path(_git(root, "rev-parse", "--show-toplevel").strip()).resolve() != root:
        raise ValueError("Pass the repository root with --root.")
    revision = _git(root, "rev-parse", "HEAD").strip()
    changes = _git(
        root, "status", "--porcelain", "--untracked-files=all", "--", "game", "platform",
    )
    if changes:
        raise ValueError("Production paths differ from HEAD. Use a clean production tree.")
    return revision, _git(root, "ls-files", "-z", "--", "game").split("\x00"), ()


def _source_digest(root, relative_path):
    content = (root / relative_path).read_bytes()
    return f"{relative_path} (SHA-256 {sha256(content).hexdigest()})"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--source-snapshot", type=Path)
    parser.add_argument("--coordinate-capture", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--require-complete", action="store_true")
    args = parser.parse_args(argv)

    try:
        root = args.root.resolve()
        output = args.output.resolve()
        forbidden = (root,) if args.source_snapshot else (root / "game", root / "platform", root / ".git")
        if any(output.is_relative_to(path) for path in forbidden):
            raise ValueError("Output must be outside production and snapshot inputs.")
        revision, tracked, snapshot_issues = _inputs(root, args.source_snapshot)
        assets, registry_issues = discover(root, tracked)
        results, observation_issues = source_results(root, revision, assets)
        issues = snapshot_issues + registry_issues + observation_issues
        if args.coordinate_capture is not None:
            if args.source_snapshot is not None:
                raise ValueError("Runtime observations require a Git checkout.")
            results.extend(coordinate_results(args.coordinate_capture, revision))
        report = build_report(revision, assets, results, issues)
        output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    except (KeyError, OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"Geometry QA: {error}", file=sys.stderr)
        return 2

    counts = report["counts"]
    print(json.dumps({
        "revision": revision, "discovered": len(assets),
        "registered": report["registered"], "counts": counts, "inventory_issues": len(issues),
    }))
    if counts[Status.FAIL.value]:
        return 1
    if args.coordinate_capture is not None and any(
        row.scope == "runtime-probe" and row.status == Status.UNKNOWN for row in results
    ):
        return 1
    if args.require_complete:
        unfinished_scenarios = any(
            status != Status.PASS.value for data in report["scenario_coverage"].values() for status in data.values()
        )
        unfinished_faults = any(status != Status.PASS.value for status in report["production_mutations"].values())
        if counts[Status.UNKNOWN.value] or issues or not assets or unfinished_scenarios or unfinished_faults:
            return 1
    return 0


def source_results(root, revision, assets):
    # Source checks are layered onto the mandatory matrix as bounded evidence.
    from . import assembly_source, spatial_source

    identifiers = {asset.id for asset in assets}
    rows, issues = [], []
    for adapter in (assembly_source, spatial_source):
        try:
            for asset_id, rule, check, source in adapter.observations(root):
                if asset_id not in identifiers:
                    issues.append(f"{adapter.__name__}: unregistered {asset_id}")
                    continue
                measured = check.measured
                part = measured.get("part", "declared geometry") if isinstance(measured, dict) else "declared geometry"
                expected = asdict(check.expected) if is_dataclass(check.expected) else check.expected
                passed = check.passed
                rows.append(RuleResult(
                    asset_id, part, rule,
                    Status.UNKNOWN if passed is None else Status.PASS if passed else Status.FAIL,
                    measured, expected, revision, _source_digest(root, source),
                    "Source observation or reference is missing." if passed is None else "",
                    scope="declaration",
                ))
        except (OSError, ValueError) as error:
            issues.append(f"{adapter.__name__}: {error}")
    return rows, tuple(issues)


def coordinate_results(path, revision):
    from .coordinates import compare_coordinates

    raw = path.read_bytes()
    payload = json.loads(raw)
    if not isinstance(payload, dict):
        raise ValueError("Expected a coordinate capture object.")
    evidence = sha256(raw).hexdigest()
    for result in compare_coordinates(payload, expected_source_revision=revision):
        target = result.expected
        yield RuleResult(
            "system:projection", result.case, result.rule, Status(result.status),
            result.measured, {"value": target, "tolerance": result.tolerance}, revision,
            f"{path.name} (SHA-256 {evidence}) / {result.observation}",
            "Coordinate capture is missing, malformed, or stale." if result.status == "UNKNOWN" else "",
            scope="runtime-probe",
        )


if __name__ == "__main__":
    raise SystemExit(main())

"""Run offline Geometry QA against a Git checkout or a partial source snapshot."""
from __future__ import annotations

import argparse
from hashlib import sha1, sha256
import json
from dataclasses import asdict, is_dataclass
from pathlib import Path
import subprocess
import sys

from .coverage_policy import coverage_contract
from .registry import discover
from .report import RuleResult, Status, build_report
from .runtime_evidence import (
    anatomy_results, assembly_results, coordinate_results, fixture_mutations, oak_results,
    self_occlusion_results, spatial_results,
)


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
    parser.add_argument("--coordinate-mutations", type=Path)
    parser.add_argument("--assembly-mutations", type=Path)
    parser.add_argument("--spatial-mutations", type=Path)
    parser.add_argument("--drink-mutations", type=Path)
    for action in ("bend", "sweep"):
        parser.add_argument(f"--{action}-capture", type=Path)
        parser.add_argument(f"--{action}-mutations", type=Path)
    parser.add_argument("--oak-captures", type=Path, nargs=2, metavar=("ISOLATION", "VANILLA"))
    parser.add_argument("--oak-mutation-captures", type=Path, nargs=2, metavar=("ISOLATION", "VANILLA"))
    parser.add_argument("--assembly-capture", type=Path)
    parser.add_argument("--spatial-capture", type=Path)
    parser.add_argument("--furniture-regions", type=Path)
    parser.add_argument("--drink-capture", type=Path)
    parser.add_argument("--anatomy-capture", type=Path)
    parser.add_argument("--self-occlusion-captures", type=Path, nargs=2, metavar=("ISOLATION", "VANILLA"))
    parser.add_argument("--self-occlusion-mutation-captures", type=Path, nargs=2, metavar=("ISOLATION", "VANILLA"))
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
        scoped_faults = []
        runtime_requested = any((
            args.furniture_regions,
            args.bend_capture, args.sweep_capture, args.bend_mutations, args.sweep_mutations,
            args.coordinate_capture, args.coordinate_mutations, args.oak_captures, args.oak_mutation_captures,
            args.assembly_mutations, args.spatial_mutations, args.drink_mutations,
            args.assembly_capture, args.spatial_capture, args.drink_capture, args.anatomy_capture,
            args.self_occlusion_captures, args.self_occlusion_mutation_captures,
        ))
        if runtime_requested and args.source_snapshot is not None:
            raise ValueError("Runtime observations require a Git checkout.")
        if args.furniture_regions:
            from . import furniture_regions
            results.extend(furniture_regions.results(root, args.furniture_regions, revision, assets, scoped_faults))
        if args.coordinate_capture is not None:
            results.extend(coordinate_results(args.coordinate_capture, revision))
        for suite, evidence, control in (
            ("coordinate", args.coordinate_mutations, args.coordinate_capture),
            ("assembly", args.assembly_mutations, args.assembly_capture),
            ("spatial", args.spatial_mutations, args.spatial_capture),
            ("drinks", args.drink_mutations, args.drink_capture),
            ("bend", args.bend_mutations, args.bend_capture),
            ("sweep", args.sweep_mutations, args.sweep_capture),
        ):
            if suite in ("bend", "sweep") and control is not None:
                results.extend(spatial_results(control, revision, action=suite))
            if evidence is not None:
                if control is None:
                    raise ValueError(f"{suite}: mutation evidence requires a capture for the control.")
                scoped_faults.extend(fixture_mutations(root, revision, evidence, suite, control))
        if args.oak_mutation_captures is not None and args.oak_captures is None:
            raise ValueError("Oak mutation evidence needs the production control captures.")
        if args.oak_captures is not None:
            for row in oak_results(root, revision, args.oak_captures, args.oak_mutation_captures):
                if isinstance(row, RuleResult):
                    results.append(row)
                else:
                    scoped_faults.append(row)
        if args.assembly_capture is not None:
            results.extend(assembly_results(args.assembly_capture, revision, scoped_faults))
        if args.spatial_capture is not None:
            results.extend(spatial_results(args.spatial_capture, revision, faults=scoped_faults))
        if args.drink_capture is not None:
            results.extend(spatial_results(args.drink_capture, revision, drinks=True, faults=scoped_faults))
        if args.self_occlusion_mutation_captures is not None and args.self_occlusion_captures is None:
            raise ValueError("Self-occlusion mutation evidence needs the production control captures.")
        if args.self_occlusion_captures is not None:
            for row in self_occlusion_results(
                revision, args.self_occlusion_captures, args.self_occlusion_mutation_captures,
            ):
                if isinstance(row, RuleResult):
                    results.append(row)
                else:
                    scoped_faults.append(row)
        incomplete_probe = any(row.scope != "declaration" and row.status == Status.UNKNOWN for row in results)
        if args.anatomy_capture is not None:
            results.extend(anatomy_results(args.anatomy_capture, revision))
            from .anatomy_capture import compare_anatomy
            anatomy_payload = json.loads(args.anatomy_capture.read_text(encoding="utf-8"))
            anatomy_rows = compare_anatomy(anatomy_payload, expected_source_revision=revision)
            incomplete_probe |= any(row.probe and row.status == "UNKNOWN" for row in anatomy_rows)
        report = build_report(revision, assets, results, issues, contract=coverage_contract(assets))
        if args.assembly_capture:
            from .master import station_contract
            from .dining import dining_contract
            assembly = json.loads(args.assembly_capture.read_text(encoding="utf-8"))
            report["station_reference"] = station_contract(assembly)
            report["square_dining"] = dining_contract(assembly, [a.id for a in assets])
        if args.furniture_regions:
            from .offline import build
            report["offline_assets"] = build(assets, json.loads(args.furniture_regions.read_text(encoding="utf-8")))
            from .handoff import coverage
            report["asset_handoff"] = coverage(report)
        report["scoped_faults"] = scoped_faults
        output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    except (KeyError, OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"Geometry QA: {error}", file=sys.stderr)
        return 2

    counts = report["counts"]
    print(json.dumps({
        "revision": revision, "discovered": len(assets),
        "registered": report["registered"], "counts": counts, "inventory_issues": len(issues),
        "runtime_probes": {
            status.value: sum(row.scope != "declaration" and row.status == status for row in results)
            for status in Status
        },
        "scoped_faults": {item["id"]: item["status"] for item in scoped_faults},
        "qualified_rules": len(report["qualified_rule_ids"]),
    }))
    for row in [row for row in results if row.scope != "declaration" and row.status != Status.PASS][:12]:
        print(f"{row.rule} {row.case} {row.status.value}: {row.measured!r} / {row.expected!r}"[:700])
    for issue in issues:
        print(f"Geometry inventory: {issue}")
    if counts[Status.FAIL.value]:
        return 1
    if any(item["status"] == "FAIL" for item in scoped_faults):
        return 1
    if incomplete_probe:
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


if __name__ == "__main__":
    raise SystemExit(main())

"""Verify measured calibration receipts and produce the visual review."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path

from . import assembly_runtime, calibration_assembly, calibration_spatial
from .calibration_gallery import render
from .neutral_calibration import measure_neutral


def _extract_marker(path, marker):
    lines = path.read_text(encoding="utf-8").splitlines()
    receipts = [line.removeprefix(marker) for line in lines if line.startswith(marker)]
    if len(receipts) != 1 or any(line.lstrip().startswith(("SCRIPT ERROR:", "ERROR:")) for line in lines):
        raise ValueError(f"{path.name}: expected one successful native fixture receipt")
    return json.loads(receipts[0])


def _digest(path):
    return f"{path.name} · SHA-256 {sha256(path.read_bytes()).hexdigest()}"


def collect(out, revision):
    neutral_dir = out / "neutral"
    neutral_path = neutral_dir / "neutral.json"
    neutral = json.loads(neutral_path.read_text(encoding="utf-8"))
    neutral_report = measure_neutral(neutral, neutral_dir, expected_source_revision=revision)

    assembly_log = out / "assembly.log"
    assembly = _extract_marker(assembly_log, assembly_runtime.CAPTURE_MARKER)
    fit_path = out / "fit" / "fit.json"
    fit = json.loads(fit_path.read_text(encoding="utf-8"))
    furniture = calibration_assembly.build_report(
        assembly, revision,
        receipt_ids={"assembly": _digest(assembly_log), "neutral": _digest(neutral_path), "fit": _digest(fit_path)},
    )

    spatial_log = out / "spatial-calibration.log"
    spatial = _extract_marker(spatial_log, calibration_spatial.CAPTURE_MARKER)
    spatial_checks = calibration_spatial.compare_calibration_spatial(spatial, expected_source_revision=revision)
    assembly_checks = assembly_runtime.compare_assembly(assembly, revision)
    findings = [
        {
            "label": f"{row['asset_id']} · {row['case']} · {row['metric']}",
            "measured": {"value": row["value"], "unit": row["unit"]},
            "expected": row["method"],
            "status": "OBSERVED" if row["measurement"] == "observed" else "UNKNOWN",
            "evidence": row["evidence"],
        }
        for row in furniture["rows"]
    ]
    for frame in fit.get("frames", ()):
        aperture = frame.get("door")
        if aperture:
            for name, key, unit in (
                ("aperture width", "width_tiles", "world tiles"),
                ("lintel height", "lintel_height_authored_px", "art px"),
            ):
                value = aperture.get(key)
                findings.append({
                    "label": f"{frame['species']} · actual starter threshold · {name}",
                    "measured": {"value": value, "unit": unit},
                    "expected": "Model geometry in the paired native scene",
                    "status": "UNKNOWN" if value is None else "OBSERVED",
                    "evidence": _digest(fit_path),
                })
    for row in neutral_report["findings"]:
        findings.append({
            "label": f"{row['rule']} · {row['asset_id']} · {row['case']}",
            "measured": row["measured"], "expected": row["expected"], "status": row["status"],
            "evidence": f"{row['evidence']} · {_digest(neutral_path)}",
        })
    spatial_digest = _digest(spatial_log)
    for row in spatial_checks:
        findings.append({
            "label": f"{row.rule} · {row.asset_id} · {row.case}",
            "measured": row.measured, "expected": row.expected, "status": row.status,
            "evidence": f"{row.observation} · {spatial_digest}",
        })
    for row in assembly_checks:
        findings.append({
            "label": f"{row.rule} · {row.asset_id} · {row.case}",
            "measured": row.check.measured, "expected": row.check.expected,
            "status": "UNKNOWN" if row.check.passed is None else "PASS" if row.check.passed else "FAIL",
            "evidence": _digest(assembly_log),
        })
    return {
        "source_revision": revision,
        "scope": "Same-scale native visual review with scoped independent measurements",
        "neutral_probe_status": neutral_report["probe_status"],
        "silhouettes": neutral_report["silhouettes"],
        "findings": findings,
        "visual_approval": "pending",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--captures", type=Path, required=True)
    parser.add_argument("--revision", required=True)
    args = parser.parse_args()
    packet = collect(args.captures, args.revision)
    measurements = args.captures / "measurements.json"
    measurements.write_text(json.dumps(packet, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    html = render(Path.cwd(), args.captures, args.revision, (measurements,))
    (args.captures / "review.html").write_text(html, encoding="utf-8")
    from collections import Counter
    counts = Counter(row["status"] for row in packet["findings"])
    print("CALIBRATION_REVIEW", json.dumps({
        "source_revision": args.revision, "counts": counts,
        "neutral_probe_status": packet["neutral_probe_status"], "silhouettes": packet["silhouettes"],
        "failures": [row for row in packet["findings"] if row["status"] == "FAIL"][:24],
    }, allow_nan=False))
    actions = ("cooking", "cooking_fallback", "collecting_plate", "washing", "dropping_dishes")
    missing = [row["label"] for row in packet["findings"] if row["status"] == "UNKNOWN"
               and any(f"calibration/{action}/" in row["label"] for action in actions)]
    if missing:
        raise SystemExit(f"Incomplete joint or cooking pose capture: {missing}")
    if packet["neutral_probe_status"] != "PASS" or counts["FAIL"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

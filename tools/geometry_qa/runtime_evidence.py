"""Admit scoped engine and completed-frame evidence to the unified report."""
from __future__ import annotations

from dataclasses import replace
from hashlib import sha256
import json
import re
from math import isclose

from .report import RuleResult, Status


def _payload(path):
    raw = path.read_bytes()
    report = json.loads(raw)
    if not isinstance(report, dict):
        raise ValueError(f"{path.name}: expected a JSON object")
    return report, f"{path.name} (SHA-256 {sha256(raw).hexdigest()})"


def probe(asset_id, case, rule, status, measured, expected, revision, evidence, reason=""):
    status = Status(status)
    if status == Status.UNKNOWN and not reason:
        reason = "The observation or its independently reviewed constraint is incomplete."
    return RuleResult(
        asset_id, case, rule, status, measured, expected, revision, evidence, reason,
        scope="runtime-probe", case=case,
    )


def coordinate_results(path, revision):
    from .coordinates import compare_coordinates
    from .coverage_policy import PROJECTION_CASES, WORLD_UNITS

    payload, evidence = _payload(path)
    for row in compare_coordinates(payload, expected_source_revision=revision):
        finding = probe(
            "system:projection", row.case, row.rule, row.status, row.measured,
            {"value": row.expected, "tolerance": row.tolerance}, revision,
            f"{evidence} / {row.observation}",
        )
        if row.case in PROJECTION_CASES.get(row.rule, ()):
            yield replace(finding, scope="mandatory", qualification_ref=WORLD_UNITS)
        else:
            yield finding


def oak_results(root, revision, paths, mutation_paths=None):
    from .capture_oak import ARTIST, analyze
    from .production_inventory import NEIGHBORHOOD

    street = (root / NEIGHBORHOOD).read_text(encoding="utf-8")
    anchors = re.findall(r'"id":\s*"street_oak",\s*"ground":\s*Vector2\(([-.\d]+),\s*([-.\d]+)\)', street)
    if len(anchors) != 1:
        raise ValueError("Expected one authored street oak anchor")
    anchor = tuple(map(float, anchors[0]))

    def checked_capture(capture_pair):
        payload = analyze(*capture_pair)
        original = (root / "game" / ARTIST).read_bytes()
        if payload["source_revision"] != revision or payload["artist_sha256"] != sha256(original).hexdigest():
            raise ValueError("Oak capture was not made against this production source")
        if not all(isclose(measured, expected, rel_tol=0., abs_tol=2e-6)
                   for measured, expected in zip(payload["tree_world"], anchor, strict=True)):
            raise ValueError("Street oak capture does not match the authored fixture anchor")
        return payload

    control = checked_capture(paths)
    if control["mutation"] is not None:
        raise ValueError("Production oak comparison requires an unmodified capture pair")
    for row in control["results"]:
        yield probe(
            "tree:street_oak", row["sample"], "GEO31", row["status"],
            {"owner_pixels": row["stable_interior_pixels"], "counterexamples": row["counterexamples"]},
            {"expected_front": row["expected_front"]}, revision,
            "Completed-frame PNG SHA-256 " + ", ".join(row["pristine_capture_sha256"].values()),
        )
    if mutation_paths is not None:
        altered = checked_capture(mutation_paths)
        if altered["mutation"] != "reversed painter order":
            raise ValueError("The oak mutation pair does not identify a painter-order fault")
        baseline_passed = all(row["status"] == "PASS" for row in control["results"])
        affected = [row for row in altered["results"] if row["status"] == "FAIL" and row["expected_front"] == "oak"]
        unaffected = [row for row in altered["results"] if row["status"] == "PASS" and row["expected_front"] == "actor"]
        yield {
            "id": "reversed painter order",
            "status": "PASS" if baseline_passed and affected and unaffected else "FAIL",
            "scope": altered["scope"],
            "changed_cases": affected,
            "unaffected_cases": [row["sample"] for row in unaffected],
        }


def fixture_mutations(root, revision, path, suite, baseline_path):
    from .native import (
        mutation_suite, verify_action_fault, verify_dining_fault, verify_drink_fault, verify_opening_fault,
        verify_spatial_fault,
    )

    _, _, comparator, mutations = mutation_suite(suite)
    control_payload, control_evidence = _payload(baseline_path)
    controls = comparator(control_payload, expected_source_revision=revision)
    if not controls or any(row.status != "PASS" for row in controls):
        raise ValueError(f"{suite}: mutation evidence requires a complete passing control")

    payload, evidence = _payload(path)
    if payload.get("source_revision") != revision or payload.get("suite") != suite:
        raise ValueError(f"{suite}: mutation receipt revision or suite mismatch")
    findings = payload.get("findings")
    if not isinstance(findings, dict) or set(findings) != {item.id for item in mutations}:
        raise ValueError("Coordinate mutation receipt does not contain the expected set of faults")
    for mutation in mutations:
        finding = findings[mutation.id]
        original = (root / "game" / mutation.path).read_bytes()
        changed = mutation.inject(original)
        capture = finding.get("capture")
        if not isinstance(capture, dict):
            raise ValueError(f"{mutation.id}: raw mutant observation is required")
        cases = comparator(capture, expected_source_revision=revision)
        if suite in ("bend", "sweep"):
            verify_action_fault(suite, mutation, {(row.rule, row.case) for row in controls}, cases)
        if suite == "assembly" and mutation.rule == "GEO06":
            verify_opening_fault(mutation, controls, cases)
        if suite == "assembly" and mutation.rule == "GEO15":
            verify_dining_fault(mutation, {(row.rule, row.case) for row in controls}, cases)
        if suite == "drinks":
            verify_drink_fault(mutation, {(row.rule, row.case) for row in controls}, cases)
        if suite == "spatial":
            verify_spatial_fault(mutation, {(row.rule, row.case) for row in controls}, cases)
        observations = [row for row in cases if (row.rule, row.case) == (mutation.rule, mutation.case)]
        observation = observations[0] if len(observations) == 1 else None
        if (
            finding.get("original_sha256") != sha256(original).hexdigest()
            or finding.get("mutated_sha256") != sha256(changed).hexdigest()
            or finding.get("source") != mutation.path
        ):
            raise ValueError(f"{mutation.id}: staged source does not match the expected mutation")
        detected = (
            finding.get("control") == "PASS" and observation is not None
            and observation.status == "FAIL"
        )
        yield {
            "id": mutation.id, "status": "PASS" if detected else "FAIL",
            "scope": f"{suite}/{mutation.case}", "evidence": evidence, "control_evidence": control_evidence,
        }


def spatial_results(path, revision, *, drinks=False, action=None, faults=()):
    from .coverage_policy import CUP_CASES, CUP_REFERENCE, SPATIAL_CASES, SPATIAL_REFERENCE
    from .native import ASSEMBLY_MUTATIONS, DRINK_MUTATIONS, SPATIAL_MUTATIONS
    from .spatial_drinks import compare_drinks, first_pour
    from .spatial_runtime import compare_spatial

    comparator = compare_drinks if drinks else compare_spatial
    if action:
        from .native import mutation_suite
        _, _, comparator, _ = mutation_suite(action)
    payload, evidence = _payload(path)
    required = {m.id for m in DRINK_MUTATIONS}
    replayed = {f["id"]: f["evidence"] for f in faults if f["id"] in required and f["status"] == "PASS"}
    measurements = comparator(payload, expected_source_revision=revision)
    spatial_proofs = {}
    if drinks:
        measurements = (*measurements, *first_pour(payload, revision))
    elif not action:
        anchors = {m.case: m.id for m in SPATIAL_MUTATIONS}
        owned = {m.id for m in ASSEMBLY_MUTATIONS if m.rule == "GEO15"}
        relevant = set(anchors.values()) | owned
        passed = {f["id"]: f for f in faults if f["id"] in relevant and f["status"] == "PASS"}
        for key, (_, anchor, _) in SPATIAL_CASES.items():
            needed = {anchors[anchor]}
            if key[0] == "dining:table_set_legacy_bench":
                # No new bench purchases. Assembly replay requires the complete
                # migrated control, including relocation via both member IDs.
                if len(owned) != 2 or not all(passed.get(name, {}).get("control_evidence") for name in owned):
                    continue
                needed.update(owned)
            if needed <= passed.keys():
                proofs = {passed[name]["evidence"] for name in needed}
                proofs.update(passed[name]["control_evidence"] for name in needed & owned)
                spatial_proofs[key] = ", ".join(sorted(proofs))
    for row in measurements:
        finding = probe(
            row.asset_id, row.case, row.rule, row.status, row.measured,
            {"value": row.expected, "tolerance": row.tolerance}, revision,
            f"{evidence} / {row.observation}",
        )
        if drinks and row.case in CUP_CASES and len(required) == 2 and replayed.keys() == required:
            finding = replace(finding, scope="mandatory", qualification_ref=CUP_REFERENCE,
                              evidence=f"{finding.evidence} / {sorted(set(replayed.values()))}")
        key = (row.asset_id, row.rule)
        if key in spatial_proofs and row.case in SPATIAL_CASES[key][2]:
            finding = replace(finding, scope="mandatory", qualification_ref=SPATIAL_REFERENCE,
                              evidence=f"{finding.evidence} / {spatial_proofs[key]}")
        yield finding


def assembly_results(path, revision, faults=()):
    from .assembly_runtime import compare_assembly
    from .coverage_policy import DINING_CASES
    from .native import ASSEMBLY_MUTATIONS

    payload, evidence = _payload(path)
    required = {m.id for m in ASSEMBLY_MUTATIONS if m.rule == "GEO15"}
    replayed = {f["id"]: f["evidence"] for f in faults if f["id"] in required and f["status"] == "PASS"}
    qualified = len(required) == 2 and required == replayed.keys()
    for asset, rule, check, case in compare_assembly(payload, revision):
        status = Status.UNKNOWN if check.passed is None else Status.PASS if check.passed else Status.FAIL
        finding = probe(asset, case, rule, status, check.measured, check.expected, revision, evidence)
        reference = DINING_CASES.get(asset, {}).get(case)
        if qualified and reference and rule == "GEO15":
            finding = replace(finding, scope="mandatory", qualification_ref=reference,
                              evidence=evidence + " / " + ", ".join(sorted(set(replayed.values()))))
        yield finding


def anatomy_results(path, revision):
    from .anatomy_capture import compare_anatomy

    payload, evidence = _payload(path)
    for row in compare_anatomy(payload, expected_source_revision=revision):
        yield probe(
            row.asset_id, row.case, row.rule, row.status, row.measured, row.expected,
            revision, f"{evidence} / {row.evidence}", row.reason,
        )


def self_occlusion_results(revision, paths, mutation_paths=None):
    from .capture_self_occlusion import MUTATION, analyze

    control = analyze(*paths, revision)
    if control["mutation"] is not None:
        raise ValueError("Self-occlusion production checks require unmodified controls")
    for row in control["results"] + control.get("registration", []):
        yield probe(
            row["asset_id"], row["part"], row["rule"], row["status"],
            row["stable_overlap_pixels"] if row["rule"] == "GEO33" else row["measured_center_x"],
            {"front": row["expected_front"]} if row["rule"] == "GEO33" else {
                "x": row["expected_center_x"], "tolerance_px": row["tolerance_px"],
            }, revision,
            "Completed-frame PNG SHA-256 " + ", ".join(row["screenshots_sha256"].values()),
        )
    if mutation_paths is not None:
        altered = analyze(*mutation_paths, revision)
        if altered["mutation"] != MUTATION:
            raise ValueError("Self-occlusion mutation evidence has the wrong fault")
        passed = all(row["status"] == "PASS" for row in control["results"]) and all(
            row["status"] == ("FAIL" if row["part"].endswith("-far") else "PASS")
            for row in altered["results"]
        )
        yield {
            "id": "self-occlusion", "status": "PASS" if passed else "FAIL",
            "scope": altered["scope"], "results": altered["results"],
        }

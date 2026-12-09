"""Report the exact tag's delivery from authenticated Actions evidence.

The state model and exact-identity matching are adapted from draft PR #465.
"""

import argparse
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
from subprocess import TimeoutExpired
import tempfile
import time
from urllib.error import HTTPError

from .common_tag import consume
from .desktop_archive import DIGEST, MACOS_TARGET, TARGETS
from .firebase_release_event import artifact_for, download
from .firebase_release_gate import REPOSITORY, require
from .github_desktop_assets import (CHECKSUMS, MANIFEST, asset_name, canonical_plan, destination, inspect_delivery, locate,
                                    manifest_files, publication_scope, public_digest, public_mac_qualified)
from .release_authority import github_publication_review
from .unified_plan import REQUIRED, timestamp, validate_plan
from .verify_web_destination import FIREBASE, ITCH

QUALIFIER = "release-firebase.yml"


@dataclass(frozen=True)
class Provider:
    workflow: str
    job: str
    title: str
    url: str


@dataclass(frozen=True)
class WebPacket:
    path: Path
    manifest: dict
    origin: dict


PROVIDERS = {
    "web-itch": Provider("release-itch.yml", "publish", "Release itch for qualification", ITCH),
    "web-firebase": Provider("deploy-firebase.yml", "common-tag", "Deploy Firebase from upstream", FIREBASE),
}


def identity(common):
    plan = validate_plan(common["release_plan"])
    return {"tag": plan["release_tag"], "tag_object": plan["tag_object"],
            "source_commit": plan["source_commit"], "source_tree": plan["source_tree"],
            "common_run": common["common_run_id"]}


def matches(evidence, expected):
    return isinstance(evidence, dict) and all(key in evidence and evidence[key] == value and type(evidence[key]) is type(value)
                                              for key, value in expected.items())


def exact_run(api, workflow_file, key, cutoff, *, event="workflow_run", latest=False, exclude_run=None):
    workflow = api.read(f"actions/workflows/{workflow_file}")
    path = f".github/workflows/{workflow_file}"
    require(workflow.get("path") == path and workflow.get("state") == "active", "Inactive verification supplier")
    rows = api.pages(f"actions/workflows/{workflow_file}/runs?branch=main&event={event}&created=%3E%3D{cutoff}",
                     "workflow_runs")
    candidates = [row for row in rows if row.get("display_title") == key and row.get("id") != exclude_run]
    if latest and candidates:
        newest = max(timestamp(row["created_at"]) for row in candidates)
        candidates = [row for row in candidates if timestamp(row["created_at"]) == newest]
    require(len(candidates) <= 1, "Ambiguous verification supplier")
    if not candidates or (not latest and candidates[0].get("status") != "completed"):
        return None
    candidate = candidates[0]
    return authenticated_attempt(api, candidate["id"], workflow, key, event, completed=not latest)


def authenticated_attempt(api, run_id, workflow, title, event, *, completed=True):
    require(positive_id(run_id), "Expected an exact workflow run ID")
    run = api.read(f"actions/runs/{run_id}/attempts/1")
    require(matches(run, {"id": run_id, "run_attempt": 1,
                          "workflow_id": workflow["id"], "event": event, "path": workflow["path"],
                          "head_branch": "main", "display_title": title})
            and run.get("repository", {}).get("full_name") == REPOSITORY
            and run.get("head_repository", {}).get("full_name") == REPOSITORY
            and (not completed or run.get("status") == "completed"),
            "Untrusted original verification attempt")
    return run


def exact_job(api, run, name):
    attempts = api.pages(f"actions/runs/{run['id']}/attempts/1/jobs", "jobs")
    jobs = [job for job in attempts if job.get("name") == name]
    require(len(jobs) == 1 and matches(jobs[0], {"run_id": run["id"], "run_attempt": 1, "status": "completed"}),
            "Missing or ambiguous verification job")
    return jobs[0]["conclusion"]


def report_artifact(api, run, name, root):
    from .delivery_evidence_custody import RetainedDeliveryReports

    if isinstance(api, RetainedDeliveryReports):
        retained = api.retained_report(run, name, root)
        if retained is not None:
            return retained
    try:
        record = artifact_for(api, run, name)
    except ValueError as error:
        if str(error) != "Missing or ambiguous artifact: " + name:
            raise
        return None
    download(api, record, root)
    return root


def load_json(path):
    return json.loads(path.read_bytes()) if path.is_file() else None


def desktop_proof(api, run_id, attempt, common, root):
    run = api.read(f"actions/runs/{run_id}/attempts/{attempt}")
    workflow = api.read("actions/workflows/github-release.yml")
    require(matches(run, {"id": run_id, "run_attempt": attempt, "workflow_id": workflow["id"],
                          "path": ".github/workflows/github-release.yml", "head_branch": "main",
                          "event": "workflow_run"})
            and run.get("repository", {}).get("full_name") == REPOSITORY
            and run.get("head_repository", {}).get("full_name") == REPOSITORY,
            "Untrusted desktop delivery workflow")
    folder = report_artifact(api, run, f"little-leaf-desktop-delivery-{run_id}-{attempt}", root)
    report = load_json(folder / "result.json") if folder else None
    if report is None:
        return {}
    require(matches(report, dict(identity(common), publication_run=run_id, publication_attempt=attempt)),
            "Desktop delivery evidence belongs to a different release")
    return report["outcomes"]


def reconcile_desktop_attachment(api, common, target, item, binding, review, *, readback):
    """Read the exact public asset after a protected first attempt lost its outcome."""
    plan = validate_plan(common["release_plan"])
    require(isinstance(item, dict), "Missing protected attachment journal")
    state = item.get("status")
    accepted = item.get("accepted_asset_id")
    require((state == "uploaded-awaiting-verification" and positive_id(accepted)
             or state == "authorized-outcome-unconfirmed" and "accepted_asset_id" not in item)
            and matches(item, {"protected_review": review})
            and has_digest(item.get("publication_approval_sha256")), "Missing protected attachment journal")
    scope = item["scope"]
    record = scope["asset"]
    url = f"https://github.com/{REPOSITORY}/releases/download/{plan['release_tag']}/{asset_name(plan['release_tag'], target)}"
    require(historical_desktop(plan, target, dict(record, status="verified", url=url, asset_id=1,
                                                  release_id=scope["release_id"]), url)
            and canonical_plan(scope) == canonical_plan(publication_scope(plan, scope["release_id"], record,
                                                                          binding["common"])),
            "Attachment journal differs from the exact original desktop package")
    release_id = destination(api, plan)
    require(release_id == scope["release_id"], "GitHub Release changed after the authorized attachment")
    asset = locate(api, release_id, record, url)
    require(accepted is None or asset is None or asset == accepted,
            "The attachment ID differs from GitHub's original upload response")
    action = "absent-on-readback"
    if asset is not None:
        try:
            observed = readback(url, record["bytes"])
        except OSError:
            action = "public-readback-unavailable"
        else:
            require(observed == record["sha256"], "Public attachment bytes or selection changed during reconciliation")
            state = "verified"
            action = "uploaded" if accepted is not None else "observed-after-uncertain-upload"
    require(destination(api, plan) == release_id and locate(api, release_id, record, url) == asset,
            "Public attachment bytes or selection changed during reconciliation")
    return {**record, **binding, "status": state, "url": url, "release_id": release_id, "asset_id": asset,
            "accepted_asset_id": accepted, "action": action,
            "protected_review": review, "publication_approval_sha256": item["publication_approval_sha256"]}


def protected_desktop_receipts(api, selection, cutoff, scratch, *, names=None, readback=public_digest, attempts=None):
    """Find authenticated desktop receipts for this tag and original common attempt."""
    common = selection["common"]
    release = identity(common)
    origin = selection["common_origin"]
    archived = origin["artifact"]
    binding = {key: value for key, value in release.items() if key != "common_run"}
    binding["common"] = {"run": origin["run"]["id"], "attempt": origin["run"]["run_attempt"],
                         "artifact_id": archived["id"], "artifact_digest": archived["digest"]}
    path = "github-release.yml"
    workflow = api.read(f"actions/workflows/{path}")
    require(matches(workflow, {"path": ".github/workflows/" + path, "state": "active"}),
            "Expected the active protected GitHub Release workflow")
    operations = {}
    for operation in ("desktop-write", "custody-publish", "custody-restore"):
        title = f"Desktop {operation} {release['tag']} run {release['common_run']} target"
        for target in TARGETS:
            operations[f"{title} {target} file none"] = target, operation
        if operation == "desktop-write":
            for name in (MANIFEST, CHECKSUMS):
                operations[f"{title} manifest file {name}"] = name, operation
    rows = api.pages(f"actions/workflows/{path}/runs?branch=main&event=workflow_dispatch&created=%3E%3D{cutoff}",
                     "workflow_runs")
    groups = {}
    for candidate in rows:
        title = candidate.get("display_title")
        if title in operations:
            name, _ = operations[title]
            if names is None or name in names:
                groups.setdefault(name, []).append(candidate)
    evidence = {}
    for name, candidates in groups.items():
        try:
            newest = max(timestamp(row["created_at"]) for row in candidates)
            latest = [row for row in candidates if timestamp(row["created_at"]) == newest]
            require(len(latest) == 1, "Ambiguous protected desktop evidence")
            candidate = latest[0]
            completed = candidate.get("status") == "completed"
            if not completed and attempts is None:
                continue
            title = candidate["display_title"]
            _, operation = operations[title]
            run_id = candidate["id"]
            run = authenticated_attempt(api, run_id, workflow, title, "workflow_dispatch", completed=completed)
            if attempts is not None:
                attempts[name] = {"publication_run": run_id, "publication_attempt": 1,
                                  "workflow_operation": operation,
                                  "workflow_conclusion": None if completed else "in-progress"}
            if not completed:
                continue
            direct = operation == "desktop-write"
            job = "unified-github-publication" if direct else f"desktop-{operation}"
            result = exact_job(api, run, job)
            if attempts is not None:
                attempts[name]["workflow_conclusion"] = result
            if result not in ("success", "failure", "cancelled"):
                continue
            artifact = f"little-leaf-github-publication-{run_id}-1" if direct else f"little-leaf-desktop-{operation}-{run_id}-1"
            folder = report_artifact(api, run, artifact, scratch / str(run_id))
            item = load_json(folder / ("delivery.json" if direct else "capture.json")) if folder else None
            review = github_publication_review(api, run_id, run["head_sha"], workflow=run["path"])
            if result != "success":
                if operation == "custody-restore" or name not in TARGETS or folder is None:
                    continue
                journal = load_json(folder / "attachment-attempt.json")
                if journal is not None:
                    row = reconcile_desktop_attachment(api, common, name, journal, binding, review, readback=readback)
                    evidence[name] = dict(row, publication_run=run_id, publication_attempt=1)
                continue
            if item is None or item.get("status") != "verified":
                continue
            require(matches(item, binding) and matches(item.get("protected_review"), review),
                    "Desktop receipt has a different qualification or protected approval")
            if item.get("action") == "uploaded":
                require(operation != "custody-restore" and has_digest(item.get("publication_approval_sha256")),
                        "Desktop upload receipt lacks scoped approval")
            else:
                require(item.get("action") == "same-bytes", "Unrecognized desktop receipt outcome")
            expected_name = asset_name(release["tag"], name) if name in TARGETS else name
            require(matches(item, {"name": expected_name}), "Desktop receipt belongs to another target")
            evidence[name] = dict(item, publication_run=run_id, publication_attempt=1)
        except (KeyError, TypeError, OSError, ValueError, RuntimeError) as error:
            print(f"{name} protected desktop evidence unavailable: {type(error).__name__}: {error}", flush=True)
    return evidence


def qualification(api, common, cutoff, scratch):
    tag = common["release_tag"]
    run = exact_run(api, QUALIFIER, f"Firebase common tag {tag}", cutoff)
    if not run:
        return None
    require(run.get("conclusion") == "success" and exact_job(api, run, "common / released") == "success",
            "Web qualification failed")
    artifact = artifact_for(api, run, f"little-leaf-firebase-{common['source_commit']}-1")
    expected = {"qualification_run": run["id"], "qualification_attempt": 1,
                "qualification_artifact": artifact["id"], "qualification_digest": artifact["digest"]}
    folder = report_artifact(api, run, f"little-leaf-web-delivery-inputs-{run['id']}-1", scratch)
    binding = load_json(folder / "unified-web-inputs.json") if folder else None
    require(matches(binding, dict(identity(common), **expected))
            and re.fullmatch(DIGEST, binding.get("manifest_sha256", "")),
            "Web qualification is missing the original manifest and attempt binding")
    return dict(expected, manifest_sha256=binding["manifest_sha256"])


def require_itch_receipt(publication, common, qualified):
    fixed = publication.get("fixed_entry_observation")
    exact = dict(identity(common), variant_run=qualified["qualification_run"],
                 variant_attempt=qualified["qualification_attempt"], variant_artifact=qualified["qualification_artifact"],
                 variant_artifact_digest=qualified["qualification_digest"], variant_manifest_sha256=qualified["manifest_sha256"])
    require(has_digest(publication.get("publication_approval_sha256")) and matches(fixed, exact) and matches(publication, {
        "target": "siowyiyou/little-leaf:html5", "tag": common["release_tag"], "source_commit": common["source_commit"],
    }), "Protected itch receipt belongs to another qualification")


def require_firebase_receipt(publication, common, qualified):
    qualified = qualified_packet(qualified)
    require(qualified is not None, "Expected the exact original Firebase qualification")
    fields = ("qualification_run", "qualification_attempt", "qualification_artifact", "qualification_digest")
    binding = dict(identity(common), **{key: qualified[key] for key in fields},
                   variant_manifest_sha256=qualified["manifest_sha256"], hosting_url=FIREBASE)
    require(matches(publication, binding), "Protected Firebase receipt belongs to another qualification")


def reconciled_itch_evidence(api, common, qualified, original_run_id, receipt_path, publication, cutoff, scratch):
    title = f"Unified itch reconcile for qualification {qualified['qualification_run']} from publication {original_run_id}"
    run = exact_run(api, PROVIDERS["web-itch"].workflow, title, cutoff, event="workflow_dispatch", latest=True)
    if (run is None or run.get("status") != "completed"
            or exact_job(api, run, "unified-itch-publication") != "success"):
        return None
    run_id = run["id"]
    folder = report_artifact(api, run, f"little-leaf-itch-reconciliation-{run_id}-1", scratch)
    evidence = load_json(folder / "verification.json") if folder else None
    review = github_publication_review(api, run_id, run["head_sha"], workflow=run["path"])
    require(matches(evidence, dict(identity(common), **qualified, target="web-itch", publication_run=run_id,
                                  publication_attempt=1, original_publication_run=original_run_id,
                                  original_receipt_sha256=hashlib.sha256(receipt_path.read_bytes()).hexdigest(),
                                  reconciliation_review=review, mutation_performed=False)),
            "Reconciliation belongs to a different attempt or receipt")
    state = evidence.get("status")
    if state == "verified":
        revision = evidence.get("provider_revision")
        baseline = publication.get("expected_itch", {})
        require(matches(evidence, {"url": ITCH}) and positive_id(baseline.get("upload_id"))
                and matches(revision, {"version": common["release_tag"][1:], "upload_id": baseline["upload_id"]})
                and positive_id(revision.get("build_id")), "Expected the approved itch slot and exact current build")
        confirmed = evidence.get("original_build_id_confirmed")
        if confirmed is True:
            require(matches(revision, {"build_id": publication.get("itch_build_id")}),
                    "Expected the original confirmed itch build")
            return dict(evidence, publication_status="completed", current_readback_basis={})
        require(confirmed is False and "itch_build_id" not in publication
                and publication.get("state") == "upload-outcome-unconfirmed"
                and positive_id(baseline.get("head", {}).get("id"))
                and revision["build_id"] != baseline["head"]["id"]
                and web_readback_fingerprint(common, "web-itch", evidence),
                "Expected exact selected bytes after an unattributed itch upload")
        return dict(evidence, publication_status="reconciled-unattributed", current_readback_basis={})
    require(state in {"accepted-processing", "upload-slot-changed", "provider-failed-or-unknown-state",
                      "original-baseline-still-current", "channel-changed-or-conflicting",
                      "exact-bytes-observed-upload-unattributed"},
            "Unknown itch reconciliation result")
    return dict(evidence, publication_status="accepted-processing" if state == "accepted-processing" else "unconfirmed")


def reconciled_firebase_evidence(api, common, qualified, original_run_id, receipt_path, publication, cutoff, scratch):
    from .verify_web_destination import FIREBASE_BASELINE_STATES, firebase_prepared_version_status, firebase_reconciliation_status

    title = f"Firebase unified-firebase-reconcile from selection {qualified['qualification_run']} publication {original_run_id}"
    run = exact_run(api, PROVIDERS["web-firebase"].workflow, title, cutoff, event="workflow_dispatch", latest=True)
    if (run is None or run.get("status") != "completed"
            or exact_job(api, run, "unified-firebase-reconciliation") != "success"):
        return None
    run_id = run["id"]
    folder = report_artifact(api, run, f"little-leaf-firebase-reconciliation-{run_id}-1", scratch)
    evidence = load_json(folder / "verification.json") if folder else None
    review = github_publication_review(api, run_id, run["head_sha"], workflow=run["path"])
    require(matches(evidence, dict(identity(common), **qualified, target="web-firebase", publication_run=run_id,
                                  publication_attempt=1, original_publication_run=original_run_id,
                                  original_receipt_sha256=hashlib.sha256(receipt_path.read_bytes()).hexdigest(),
                                  reconciliation_review=review, mutation_performed=False)),
            "Firebase reconciliation belongs to a different attempt or receipt")
    if evidence["status"] == "verified":
        revision = evidence.get("provider_revision")
        require(isinstance(revision, dict) and set(revision) == {"release", "version"}
                and firebase_reconciliation_status(publication, revision) == "awaiting-public-bytes"
                and matches(evidence, {"url": FIREBASE, "original_release_id_confirmed":
                                       publication.get("hosting_release") == revision["release"]})
                and (has_digest(publication.get("publication_approval_sha256"))
                     or (publication.get("status") == "already-current" and publication.get("mutation_performed") is False)),
                "Expected the exact selected Firebase release from the original prepared version")
        keys = ("candidate_hosting_config_sha256", "candidate_files_sha256")
        return dict(evidence, publication_status="reconciled-current",
                    current_readback_basis={key: publication.get(key) for key in keys})
    if evidence["status"] in FIREBASE_BASELINE_STATES:
        baseline = evidence.get("baseline_provider_revision")
        require(isinstance(baseline, dict) and set(baseline) == {"release", "version"}
                and firebase_reconciliation_status(publication, baseline) == evidence["status"]
                and matches(evidence, {"baseline_marker_sha256": publication.get("previous_live_marker_sha256")}),
                "Firebase previous-version observation differs from the original receipt")
    if "prepared_hosting_version" in evidence or "prepared_hosting_status" in evidence:
        require(evidence["status"] == "original-hosting-baseline-current"
                and evidence.get("prepared_hosting_status") ==
                firebase_prepared_version_status(publication, evidence.get("prepared_hosting_version")),
                "Prepared version observation differs from the original Hosting attempt")
    require(evidence["status"] in {*FIREBASE_BASELINE_STATES, "hosting-head-unavailable", "hosting-restore-outcome-unconfirmed",
                                   "original-hosting-write-unconfirmed", "hosting-release-changed-or-conflicting"},
            "Unknown Firebase reconciliation result")
    return dict(evidence, publication_status="unconfirmed")


def latest_web_publication(api, target, qualified, cutoff):
    provider = PROVIDERS[target]
    number = qualified["qualification_run"]
    title = (f"Unified itch write for qualification {number}" if target == "web-itch"
             else f"Firebase unified-firebase-write from selection {number}")
    return exact_run(api, provider.workflow, title, cutoff, event="workflow_dispatch", latest=True)


def require_latest_web_publication(api, target, qualified, cutoff, original_run):
    latest = latest_web_publication(api, target, qualified, cutoff)
    require(positive_id(original_run) and matches(latest, {"id": original_run, "run_attempt": 1, "status": "completed"}),
            "The original protected publication is no longer the newest completed request")


def protected_web_evidence(api, target, common, qualified, cutoff, scratch):
    """Authenticate the latest completed protected request for this qualification."""
    provider = PROVIDERS[target]
    itch = target == "web-itch"
    run = latest_web_publication(api, target, qualified, cutoff)
    if run is None:
        return None
    run_id = run["id"]
    ref = {"publication_run": run_id, "publication_attempt": 1}
    if run.get("status") != "completed":
        return dict(ref, status="publication-in-progress", publication_status="unconfirmed",
                    workflow_conclusion="in-progress")
    conclusion = exact_job(api, run, "unified-itch-publication" if itch else "unified-firebase-publication")
    ref["workflow_conclusion"] = conclusion
    if conclusion == "skipped":
        return dict(ref, status="blocked", publication_status="unconfirmed")
    require(conclusion in ("success", "failure", "cancelled"), "Protected publisher did not finish")
    name = f"little-leaf-itch-unified-{run_id}-1" if itch else f"little-leaf-firebase-publication-{run_id}-1"
    folder = report_artifact(api, run, name, scratch)
    receipt_path = "receipt.json" if itch else "firebase-receipt/deployment.json"
    verification_path = "verification.json" if itch else "firebase-receipt/verification.json"
    publication = None if folder is None else load_json(folder / receipt_path)
    status = "failed-or-unconfirmed"
    if publication is None:
        return dict(ref, status=status, publication_status="unconfirmed")

    review = github_publication_review(api, run_id, run["head_sha"], workflow=run["path"])
    require(matches(publication.get("protected_review"), review), "Publication receipt lacks matching protected review")
    signed = has_digest(publication.get("publication_approval_sha256"))
    if itch:
        require_itch_receipt(publication, common, qualified)
        outcome = publication.get("state")
        if outcome in ("completed", "accepted-processing"):
            require(positive_id(publication.get("itch_build_id")), "Expected an exact itch build ID")
            status = outcome
    else:
        require_firebase_receipt(publication, common, qualified)
        outcome = publication.get("status")
        if outcome in ("published-pending-hosted-acceptance", "already-current"):
            require(re.fullmatch(r"sites/little-leaf-41e5d/releases/[A-Za-z0-9_-]+", publication.get("hosting_release", ""))
                    and re.fullmatch(r"sites/little-leaf-41e5d/versions/[A-Za-z0-9_-]+", publication.get("hosting_version", "")),
                    "Expected exact active Firebase release and version")
        if outcome == "published-pending-hosted-acceptance" and signed:
            status = "deployed"
        if outcome == "already-current" and publication.get("mutation_performed") is False:
            status = "already-current"

    verification = load_json(folder / verification_path)
    if verification is not None:
        require(matches(verification, dict(identity(common), **qualified, publication_run=run_id,
                                           publication_attempt=1, target=target)),
                "Protected public readback belongs to another qualification or request")
    revision = ({"build_id": publication.get("itch_build_id"), "version": common["release_tag"][1:],
                 "upload_id": publication.get("expected_itch", {}).get("upload_id")} if itch else
                {"release": publication.get("hosting_release"), "version": publication.get("hosting_version")})
    observed = (all(value for value in revision.values())
                and matches(verification, {"status": "verified", "url": provider.url, "provider_revision": revision}))
    if conclusion == "success" and observed and status in ("completed", "deployed", "already-current"):
        keys = () if itch else ("candidate_hosting_config_sha256", "candidate_files_sha256")
        return dict(verification, publication_status=status,
                    workflow_conclusion=conclusion, scoped_approval_verified=signed,
                    current_readback_basis={key: publication.get(key) for key in keys})
    if itch or signed or status == "already-current":
        reconcile = reconciled_itch_evidence if itch else reconciled_firebase_evidence
        recovered = reconcile(api, common, qualified, run_id, folder / receipt_path, publication,
                              cutoff, scratch / "reconciliation")
        if recovered is not None:
            return dict(recovered, workflow_conclusion=conclusion, scoped_approval_verified=signed)
    if status in ("completed", "deployed", "already-current"):
        return dict(ref, status="uploaded-awaiting-verification", publication_status=status,
                    scoped_approval_verified=signed)
    if status == "accepted-processing":
        return dict(ref, status=status, publication_status=status, scoped_approval_verified=signed)
    return dict(ref, status="authorized-outcome-unconfirmed" if signed else status, publication_status="unconfirmed",
                scoped_approval_verified=signed)


def provider_evidence(api, target, common, qualified, cutoff, scratch):
    protected = protected_web_evidence(api, target, common, qualified, cutoff, scratch / "protected")
    if protected is not None:
        return protected, protected["status"] != "publication-in-progress"
    provider = PROVIDERS[target]
    run = exact_run(api, provider.workflow, f"{provider.title} {qualified['qualification_run']}", cutoff)
    if not run:
        return {"status": "awaiting-publication"}, False
    conclusion = exact_job(api, run, provider.job)
    require(conclusion in ("success", "failure", "cancelled"), "Publisher did not run")
    run_id = run["id"]
    source = common["source_commit"]
    publication_status = "unconfirmed"
    if target == "web-itch":
        folder = report_artifact(api, run, f"little-leaf-itch-verification-{run_id}-1", scratch / "verification")
        receipts = report_artifact(api, run, f"little-leaf-itch-publication-{source}-1", scratch / "publication")
        publication = load_json(receipts / "receipt.json") if receipts else None
        if publication is not None:
            require(matches(publication, {"tag": common["release_tag"], "source_commit": source,
                                          "common_qualification": common, "target": "siowyiyou/little-leaf:html5",
                                          "workflow_run": str(run_id), "workflow_attempt": "1",
                                          "firebase_variant_manifest_sha256": qualified["manifest_sha256"]})
                    and matches(publication.get("same_page_staging_origin"), {
                        "run_id": qualified["qualification_run"], "attempt": 1,
                        "artifact_id": qualified["qualification_artifact"],
                        "artifact_digest": qualified["qualification_digest"],
                    }),
                    "Itch publication was not bound to this qualification")
            if publication.get("state") in ("completed", "accepted-processing"):
                publication_status = publication["state"]
    else:
        folder = report_artifact(api, run, f"little-leaf-firebase-publication-{run_id}-1", scratch / "verification")
        publication = load_json(folder / "firebase-receipt/deployment.json") if folder else None
        selection = load_json(folder / "common-firebase/status.json") if folder else None
        if publication is not None:
            require(matches(publication, {"source_commit": source, "source_tree": common["source_tree"],
                                          "variant_manifest_sha256": qualified["manifest_sha256"],
                                          "hosting_url": FIREBASE})
                    and matches(publication.get("live_marker"), {
                        "tag": common["release_tag"], "source_commit": source, "source_tree": common["source_tree"],
                    }), "Firebase deployment was not bound to this qualification")
            if (publication.get("status") == "published-pending-hosted-acceptance"
                    and isinstance(publication.get("hosting_release"), str)
                    and re.fullmatch(r"sites/little-leaf-41e5d/releases/[A-Za-z0-9_-]+", publication["hosting_release"])):
                publication_status = "deployed"
        elif matches(selection, {"status": "already-current", "source_commit": source,
                                 "variant_manifest_sha256": qualified["manifest_sha256"],
                                 "mutation_performed": False, "hosted_acceptance": False}):
            publication_status = "already-current"
    verification_path = "verification.json" if target == "web-itch" else "firebase-receipt/verification.json"
    verification = load_json(folder / verification_path) if folder else None
    if verification is not None:
        require(matches(verification, dict(identity(common), **qualified, target=target,
                                            publication_run=run_id, publication_attempt=1))
                and re.fullmatch(DIGEST, verification.get("manifest_sha256", "")),
                "Public readback belongs to a different attempt, artifact, or release")
    observed = bool(verification and verification.get("status") == "verified"
                    and verification.get("url") == provider.url)
    if observed and conclusion == "success" and publication_status in ("completed", "deployed", "already-current"):
        return dict(verification, publication_status=publication_status, workflow_conclusion=conclusion), True
    if observed:
        status = ("accepted-processing-public-readback-observed" if publication_status == "accepted-processing"
                  else "public-readback-observed-publication-unconfirmed")
    elif publication_status in ("completed", "deployed"):
        status = "uploaded-awaiting-verification"
    elif publication_status == "accepted-processing":
        status = "accepted-processing"
    else:
        status = "failed-or-unconfirmed"
    return {"status": status, "publication_status": publication_status, "workflow_conclusion": conclusion,
            "publication_run": run_id, "publication_attempt": 1}, True


def positive_id(value):
    return type(value) is int and value > 0


def has_digest(value):
    return isinstance(value, str) and re.fullmatch(DIGEST, value) is not None


def qualified_packet(qualified):
    """Return only a complete typed qualifier binding for the summary."""
    if not isinstance(qualified, dict):
        return None
    packet = {key: qualified.get(key) for key in (
        "qualification_run", "qualification_attempt", "qualification_artifact",
        "qualification_digest", "manifest_sha256")}
    if (not all(positive_id(packet[key]) for key in ("qualification_run", "qualification_artifact"))
            or not matches(packet, {"qualification_attempt": 1})
            or not isinstance(packet["qualification_digest"], str)
            or not re.fullmatch("sha256:" + DIGEST, packet["qualification_digest"])
            or not has_digest(packet["manifest_sha256"])):
        return None
    return packet


def historical_web(common, qualified, target, item):
    """Revalidate the sealed packet at the report boundary, not current state."""
    expected = qualified_packet(qualified)
    return (
        expected is not None
        and isinstance(item, dict)
        and positive_id(item.get("publication_run"))
        and matches(item, dict(identity(common), **expected, target=target, status="verified",
                               url=PROVIDERS[target].url, publication_attempt=1))
        and item.get("publication_status") in (
            ("completed", "reconciled-unattributed") if target == "web-itch"
            else ("deployed", "already-current", "reconciled-current"))
        and (item.get("publication_status") != "reconciled-unattributed"
             or matches(item, {"original_build_id_confirmed": False}))
    )


def web_readback_fingerprint(common, target, item):
    """Expose the inventory digest only when the authenticated receipt carries its exact entries."""
    from .common_firebase import embedded_path
    from .release_authority import canonical

    assets, digest = item.get("served_assets"), item.get("served_assets_sha256")
    selected = item.get("selected_entry", "")
    fixed = FIREBASE + embedded_path(common).lstrip("/")
    if (not isinstance(assets, dict) or not has_digest(digest) or item.get("fixed_entry") != fixed
            or not isinstance(selected, str) or selected not in assets or fixed not in assets):
        return None
    if target == "web-firebase" and selected != FIREBASE:
        return None
    if target == "web-itch" and not re.fullmatch(r"https://html-classic\.itch\.zone/html/[1-9][0-9]*/index\.html", selected):
        return None
    return digest if hashlib.sha256(canonical(assets)).hexdigest() == digest else None


def web_packet_identity(packet, common):
    run, artifact = packet.origin["run"], packet.origin["artifact"]
    require(packet.manifest["common_tag_reuse"]["common"] == common,
            "Current Web readback requires the original qualified common source")
    binding = qualified_packet({"qualification_run": run["id"], "qualification_attempt": run["run_attempt"],
                               "qualification_artifact": artifact["id"], "qualification_digest": artifact["digest"],
                               "manifest_sha256": hashlib.sha256((packet.path / "firebase-variant-manifest.json").read_bytes()).hexdigest()})
    require(binding is not None, "The original first-attempt Web packet identity is incomplete")
    return binding


def observe_current_web(api, common, qualified, web, root, *, hosting=None, itch_status=None, retained_packet=None):
    """Authenticate the original packet once, then independently read both live providers."""
    from datetime import datetime, timezone
    from .common_firebase import consume_qualified
    from .verify_web_destination import revisit_provider, revisit_public

    readers = {"web-firebase": hosting, "web-itch": itch_status}
    ready = {target: item for target, item in web.items() if readers.get(target) is not None
             and historical_web(common, qualified, target, item)
             and isinstance(item.get("current_readback_basis"), dict)
             and web_readback_fingerprint(common, target, item)}
    if not ready:
        return {}
    if retained_packet is None:
        variant = root / "packet"
        manifest, origin = consume_qualified(api, qualified["qualification_run"], variant)
        packet = WebPacket(variant, manifest, origin)
    else:
        packet = retained_packet
    require(matches(qualified, web_packet_identity(packet, common)),
            "Current Web readback requires the original qualified packet")
    live = {}
    for target, item in ready.items():
        try:
            public = revisit_public(target, item, packet.path, common, hosting=hosting, itch_status=itch_status)
            live[target] = dict(identity(common), **qualified, **public, target=target, status="current-verified",
                                url=item["url"], publication_run=item["publication_run"],
                                publication_attempt=item["publication_attempt"],
                                current_readback_basis=item["current_readback_basis"],
                                observed_at=datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"))
        except (KeyError, OSError, ValueError, RuntimeError, TimeoutExpired) as error:
            print(f"{target} current readback unavailable: {type(error).__name__}: {error}", flush=True)
    for target in tuple(live):
        try:
            require(revisit_provider(target, ready[target], hosting=hosting, itch_status=itch_status)
                    == live[target]["provider_revision"], "Current provider selection changed across readbacks")
        except (KeyError, OSError, ValueError, RuntimeError, TimeoutExpired) as error:
            del live[target]
            print(f"{target} current readback invalidated: {type(error).__name__}: {error}", flush=True)
    return live


def recheck_web_publications(api, qualified, web, current, cutoff):
    """Preserve historical evidence when a new request arrives during current readback."""
    verified = {}
    for target, observed in current.items():
        try:
            item = web[target]
            original_run = item.get("original_publication_run", item["publication_run"])
            require(positive_id(original_run) and matches(observed, {
                "publication_run": item["publication_run"], "publication_attempt": 1,
            }), "Public observation has no exact original publication request")
            require_latest_web_publication(api, target, qualified, cutoff, original_run)
            verified[target] = dict(observed, original_publication_run=original_run)
        except (KeyError, OSError, ValueError, RuntimeError) as error:
            print(f"{target} current readback invalidated: {type(error).__name__}: {error}", flush=True)
    return verified


def web_runtime_matches(common, target, live, safari):
    from .safari_acceptance import CHECKS, DEVICES

    for device in DEVICES:
        record = safari.get((target, device), {})
        scope = record.get("scope", {})
        expected = {key: live[key] for key in ("provider_revision", "selected_entry", "fixed_entry", "url",
                                               "served_assets_sha256", "publication_run", "publication_attempt")}
        row = scope.get("observation", {})
        if (not matches(scope, identity(common)) or not matches(scope.get("web"), expected)
                or not matches(row, {"target": target, "device": device})
                or not matches(row.get("checks"), dict.fromkeys(CHECKS, True))):
            return False
    return True


def historical_desktop(plan, target, item, url):
    return (
        (target != MACOS_TARGET or public_mac_qualified(item))
        and matches(item, {"target": target, "name": asset_name(plan["release_tag"], target),
                       "status": "verified", "url": url})
        and matches(item.get("qualification"), plan["desktop"]["archives"][target])
        and has_digest(item.get("sha256"))
        and all(positive_id(item.get(key)) for key in ("asset_id", "release_id", "bytes"))
    )


def current_github_release(api, tag):
    row = api.read("releases/latest")
    require(matches(row, {"tag_name": tag, "draft": False, "prerelease": False})
            and positive_id(row.get("id")), "Current stable GitHub Release is not the requested tag")
    return row["id"]


def recheck_current_assets(api, release_id, verified):
    current = {}
    for name, row in verified.items():
        try:
            if row["release_id"] == release_id and locate(api, release_id, row, row["url"]) == row["existing_asset_id"]:
                current[name] = row
        except (OSError, ValueError, RuntimeError):
            continue
    if not all(target in current for target in TARGETS):
        for name in (MANIFEST, CHECKSUMS):
            current.pop(name, None)
    return current


def observe_current_desktop(api, selection, root, *, reported=None, readback=public_digest, candidate=False):
    """Read exact public desktop files on Latest or on the explicit promotion candidate."""
    common = selection["common"]
    plan = validate_plan(common["release_plan"])
    tag = plan["release_tag"]
    def selected_release():
        return destination(api, plan) if candidate else current_github_release(api, tag)

    release_id = selected_release()
    reported = reported or {}
    verified = {}
    for target in TARGETS:
        try:
            if target in reported:
                row = reported[target]
                url = f"https://github.com/{REPOSITORY}/releases/download/{tag}/{asset_name(tag, target)}"
                require(historical_desktop(plan, target, row, url) and row["release_id"] == release_id
                        and destination(api, plan) == release_id and locate(api, release_id, row, url) == row["asset_id"]
                        and readback(url, row["bytes"]) == row["sha256"] and destination(api, plan) == release_id,
                        "Desktop receipt differs from the current public download")
                verified[target] = dict(row, existing_asset_id=row["asset_id"], action="verified-present")
                continue
            result = inspect_delivery(api, selection, "target-retry", (target,), tag, root / target)
            row = result["archives"][0]
            if (result["release_id"] == release_id and row["action"] == "verified-present"
                    and positive_id(row["existing_asset_id"])):
                verified[target] = dict(row, release_id=release_id)
        except (OSError, ValueError, RuntimeError) as error:
            print(f"{target} current desktop readback unavailable: {type(error).__name__}: {error}", flush=True)
    verified.update(observe_desktop_aggregates(api, plan, release_id, verified, readback=readback))
    current = recheck_current_assets(api, release_id, verified)
    require(selected_release() == release_id, "Selected Release changed during desktop readback")
    return current


def observe_desktop_aggregates(api, plan, release_id, verified, *, readback):
    if not all(target in verified for target in TARGETS):
        return {}
    expected = manifest_files(plan, {target: dict(verified[target], status="verified",
                                                  asset_id=verified[target]["existing_asset_id"])
                                     for target in TARGETS})
    result = {}
    for name, data in expected.items():
        url = f"https://github.com/{REPOSITORY}/releases/download/{plan['release_tag']}/{name}"
        record = {"name": name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
        try:
            asset_id = locate(api, release_id, record, url)
            require(positive_id(asset_id) and destination(api, plan) == release_id
                    and readback(url, record["bytes"]) == record["sha256"] and destination(api, plan) == release_id,
                    "Public aggregate differs from the exact current desktop packages")
            result[name] = dict(record, url=url, release_id=release_id, existing_asset_id=asset_id,
                                action="verified-present")
        except (OSError, ValueError, RuntimeError) as error:
            print(f"{name} current readback unavailable: {type(error).__name__}: {error}", flush=True)
    return result


def native_acceptance_matches(common, target, live, receipt):
    if (not isinstance(live, dict) or not has_digest(live.get("sha256"))
            or not all(positive_id(live.get(key)) for key in ("existing_asset_id", "release_id", "bytes"))):
        return False
    expected = dict(identity(common), schema="little-leaf-desktop-download-acceptance-v1",
                    status="runtime-accepted", startup="passed", profile="synthetic", cold_reopen=True,
                    runtime_attempt=1, downloaded_gatekeeper="passed" if target == MACOS_TARGET else "not-applicable")
    if not matches(receipt, expected) or not positive_id(receipt.get("runtime_run")):
        return False
    frames = receipt.get("rendered_frames")
    asset = receipt.get("asset")
    return (isinstance(frames, list) and len(frames) == 2 and all(positive_id(frame) for frame in frames)
            and matches(asset, {"target": target, "asset_id": live.get("existing_asset_id"),
                                "name": live.get("name"), "release_id": live.get("release_id"),
                                "url": live.get("url"), "bytes": live.get("bytes"), "sha256": live.get("sha256")})
            and matches(asset.get("qualification"), common["release_plan"]["desktop"]["archives"][target]))


def protected_native_acceptance(api, common, current, cutoff, scratch):
    result = {}
    for target, live in current.items():
        title = (f"Desktop desktop-download-accept {common['release_tag']} run "
                 f"{common['common_run_id']} target {target} file none")
        try:
            run = exact_run(api, "github-release.yml", title, cutoff, event="workflow_dispatch", latest=True)
            if (run is None or run.get("status") != "completed"
                    or exact_job(api, run, "desktop-download-prepare") != "success"
                    or exact_job(api, run, "desktop-download-acceptance") != "success"):
                continue
            run_id = run["id"]
            folder = report_artifact(api, run, f"little-leaf-public-desktop-acceptance-{run_id}-1", scratch / target)
            report = load_json(folder / "runtime-acceptance.json") if folder else None
            review = github_publication_review(api, run_id, run["head_sha"], workflow=run["path"])
            require(native_acceptance_matches(common, target, live, report)
                    and report["runtime_run"] == run_id and matches(report.get("protected_review"), review),
                    "Runtime evidence differs from the current public archive or protected attempt")
            result[target] = report
        except (OSError, ValueError, RuntimeError) as error:
            print(f"{target} runtime acceptance unavailable: {type(error).__name__}: {error}", flush=True)
    return result


def render(common, desktop, web, qualified, *, current_desktop=None, current_web=None,
           desktop_runtime=None, safari=None, pre_latest=False, desktop_attempts=None, target_report=None):
    from .safari_acceptance import device_table

    plan = validate_plan(common["release_plan"])
    tag, source = plan["release_tag"], plan["source_commit"]
    purpose = "Latest candidate verification" if pre_latest else "Delivery"
    lines = [f"## {purpose} for {tag}", "", f"Source commit `{source}`",
             f"Tag object `{plan['tag_object']}`", "",
             ("Historical receipt links, live downloads and runtime acceptance describe their individual observations."
              if current_desktop or current_web else
              "This report has no fresh, independently authenticated provider revision and cannot certify current delivery."),
             "", "| Target | Tagged | Qualified | Built | Historical publication | Historical readback | Current delivery |",
             "| --- | --- | --- | --- | --- | --- | --- |"]
    unresolved = []
    runtime_notes = []
    accepted = set()
    verified_aggregates = set()
    desktop_ids = set()
    desktop_count = 0
    qualified = qualified_packet(qualified)
    current_desktop = current_desktop or {}
    current_web = current_web or {}
    desktop_runtime = desktop_runtime or {}
    safari = safari or {}
    desktop_attempts = desktop_attempts or {}
    for target in REQUIRED:
        fingerprint = ""
        runtime_accepted = False
        runtime_link = ""
        if target in TARGETS:
            item = desktop.get(target, {})
            attempt = desktop_attempts.get(target, item)
            expected = f"https://github.com/{REPOSITORY}/releases/download/{tag}/{asset_name(tag, target)}"
            historical = historical_desktop(plan, target, item, expected)
            if historical:
                desktop_count += 1
                desktop_ids.add(item["release_id"])
            live = current_desktop.get(target)
            live_verified = matches(live, {"target": target, "url": expected, "action": "verified-present"})
            runtime = desktop_runtime.get(target)
            runtime_accepted = live_verified and native_acceptance_matches(common, target, live, runtime)
            if runtime_accepted:
                runtime_link = f" [Runtime evidence](https://github.com/{REPOSITORY}/actions/runs/{runtime['runtime_run']}/attempts/1)"
            if live_verified and has_digest(live.get("sha256")):
                fingerprint = f" Current SHA-256 `{live['sha256']}`."
            is_qualified = target != MACOS_TARGET or live_verified or historical
            is_built = True
            authorized = ((historical or item.get("status") in ("authorized-outcome-unconfirmed",
                                                               "uploaded-awaiting-verification"))
                          and has_digest(item.get("publication_approval_sha256")))
            uploaded = positive_id(item.get("accepted_asset_id")) or (historical and item.get("action") == "uploaded")
            processing = False
            packet = plan["desktop"]["archives"][target]
            retry = (f"Inspect this target only (tag `{tag}`, common run `{common['common_run_id']}`, "
                     f"supplier `{plan['desktop']['run_id']}:{plan['desktop']['attempt']}`, "
                     f"artifact `{packet['artifact_id']}`, digest `{packet['artifact_digest']}`). "
                     "Do not upload, rebuild or substitute another package from this report")
            if live_verified and not runtime_accepted:
                retry = "Run the downloaded package startup and save/reopen checks for this target"
            elif item.get("action") == "absent-on-readback":
                retry = "Recheck this asset before requesting separate scoped approval for the original archive"
            elif target == MACOS_TARGET and not is_qualified:
                retry = ("Native QA only. Qualify a final Developer ID-signed and notarized ZIP, "
                         "including a normal downloaded launch, before any public delivery")
        else:
            item = web.get(target, {})
            attempt = item
            expected = PROVIDERS[target].url
            historical = historical_web(common, qualified, target, item)
            live = current_web.get(target, {})
            live_verified = (historical and matches(live, dict(identity(common), **qualified, target=target,
                             status="current-verified", url=expected))
                             and live.get("provider_revision") == item.get("provider_revision")
                             and matches(live, {key: item.get(key) for key in ("selected_entry", "fixed_entry",
                                         "served_assets_sha256", "publication_run", "publication_attempt")})
                             and web_readback_fingerprint(common, target, live) is not None)
            runtime_accepted = live_verified and web_runtime_matches(common, target, live, safari)
            if runtime_accepted:
                runtime_link = " See both reviewed device observations below."
            digest = web_readback_fingerprint(common, target, live if live_verified else item) if historical else None
            if digest:
                point = "Current" if live_verified else "Historical"
                fingerprint = f" {point} served asset and header SHA-256 `{digest}`."
            is_qualified = qualified is not None
            is_built = is_qualified or matches(common.get("qualification"), {"packed_startup": "passed"})
            authorized = item.get("scoped_approval_verified") is True
            processing = item.get("publication_status") == "accepted-processing"
            uploaded = processing or item.get("publication_status") in ("completed", "deployed")
            if not qualified:
                retry = "Reconcile the exact tag's Web qualification before considering any retry"
            else:
                retry = (f"Inspect this target only (qualification `{qualified['qualification_run']}:"
                         f"{qualified['qualification_attempt']}`, artifact `{qualified['qualification_artifact']}`, "
                         f"digest `{qualified['qualification_digest']}`, manifest `{qualified['manifest_sha256']}`). ")
                if live_verified:
                    retry = "Record iPhone and iPad Safari results for this exact current provider revision"
                elif item.get("publication_status") == "accepted-processing":
                    retry += "Inspect the existing upload; do not upload again while provider completion is unconfirmed"
                else:
                    retry += "Recheck the current provider revision and exact readback; do not publish from this report"
        if live_verified:
            if target in TARGETS:
                status = "read back on candidate Release" if pre_latest else "read back on current Release"
            else:
                status = "read back on current provider revision"
        elif target == MACOS_TARGET and not is_qualified:
            status = "public qualification pending"
        elif historical and item.get("publication_status") == "already-current":
            status = "already current (no write) at observation"
        elif historical and item.get("publication_status") == "reconciled-current":
            status = "original prepared version observed"
        elif historical and item.get("publication_status") == "reconciled-unattributed":
            status = "exact itch delivery observed, upload unattributed"
        elif item.get("status") == "original-hosting-baseline-current":
            preparation = {
                "creation-unconfirmed": "candidate creation unconfirmed",
                "incomplete": "original candidate still staging",
                "unavailable": "original candidate unavailable",
                "finalized-exact": "exact candidate finalized and unselected",
                "finalized-conflict": "finalized candidate conflicts",
            }.get(item.get("prepared_hosting_status"))
            status = "original Hosting baseline still current"
            if preparation:
                status += f", {preparation}"
        elif item.get("status") == "original-hosting-baseline-restored":
            status = "original Hosting baseline restored"
        elif item.get("status") == "original-hosting-baseline-reselected":
            status = "original Hosting baseline observed after uncertain rollback"
        elif item.get("status") == "hosting-release-changed-or-conflicting":
            status = "current Hosting release conflicts"
        elif item.get("publication_status") == "accepted-processing":
            status = "accepted, processing"
        elif item.get("status") == "authorized-outcome-unconfirmed":
            status = "authorized, outcome unconfirmed"
        elif item.get("status") == "blocked":
            status = "blocked"
        elif item.get("status") == "publication-in-progress":
            status = "workflow in progress"
        elif item.get("status") == "exact-bytes-observed-upload-unattributed":
            status = "exact bytes observed, upload unattributed"
        elif historical or item.get("status") == "uploaded-awaiting-verification":
            status = "reported in the original attempt"
        else:
            status = "unconfirmed"
        conclusion = attempt.get("workflow_conclusion")
        publication_run = attempt.get("original_publication_run", attempt.get("publication_run"))
        workflow_url = (f"https://github.com/{REPOSITORY}/actions/runs/{publication_run}/attempts/1"
                        if positive_id(publication_run) else None)
        if target_report is not None:
            delivery_status = item.get("status", "missing-evidence")
            readback_scope = None
            if live_verified:
                delivery_status = "runtime-accepted" if runtime_accepted else "public-readback-verified"
                readback_scope = "candidate" if pre_latest and target in TARGETS else "current"
            target_report[target] = {
                "built": is_built, "qualified": is_qualified, "scoped_approval_verified": authorized,
                "upload_confirmed": uploaded, "processing": processing,
                "historical_readback_verified": historical, "public_readback_verified": live_verified,
                "public_readback_scope": readback_scope,
                "runtime_accepted": runtime_accepted,
                "workflow_conclusion": conclusion, "workflow_operation": attempt.get("workflow_operation"),
                "workflow_failed": conclusion in ("failure", "timed_out"),
                "workflow_blocked": conclusion == "skipped" or item.get("status") == "blocked",
                "workflow_url": workflow_url, "public_url": expected if live_verified else None,
                "delivery_status": delivery_status,
                "next_action": None if runtime_accepted else retry,
            }
            if "baseline_provider_revision" in item:
                target_report[target]["baseline_provider_revision"] = item["baseline_provider_revision"]
                target_report[target]["baseline_marker_sha256"] = item["baseline_marker_sha256"]
            if "prepared_hosting_version" in item:
                target_report[target]["prepared_hosting_version"] = item["prepared_hosting_version"]
                target_report[target]["prepared_hosting_status"] = item["prepared_hosting_status"]
            if type(item.get("original_build_id_confirmed")) is bool:
                target_report[target]["original_build_id_confirmed"] = item["original_build_id_confirmed"]
        ready = "yes" if is_qualified else "pending"
        link = f"[Historical endpoint]({expected})" if historical else "unavailable"
        built = "yes" if is_built else "pending"
        if live_verified:
            runtime_status = "runtime accepted" if runtime_accepted else "runtime pending"
            live_link = f"[Current bytes verified]({expected}); {runtime_status}"
        else:
            live_link = "unverified"
        lines.append(f"| {target} | yes | {ready} | {built} | {status} | {link} | {live_link} |")
        observed_run = item.get("publication_run")
        link = (f" [Workflow attempt](https://github.com/{REPOSITORY}/actions/runs/{observed_run}/attempts/1)"
                if positive_id(observed_run) else "")
        workflow_link = ""
        if conclusion in ("failure", "timed_out", "cancelled", "skipped") and workflow_url:
            workflow_link = f" [Latest workflow ended with `{conclusion}`]({workflow_url})"
        if runtime_accepted:
            accepted.add(target)
            subject = "download runtime" if target in TARGETS else "physical Safari runtime"
            attribution = (" The public bytes match the original archive after an uncertain upload."
                           if item.get("action") == "observed-after-uncertain-upload" else "")
            runtime_notes.append(f"- {target}, {subject} accepted.{fingerprint}{runtime_link}{attribution}{workflow_link}")
            continue
        observation = ("runtime acceptance pending" if live_verified else
                       "native QA is not public qualification" if target == MACOS_TARGET and not is_qualified else
                       "historical readback only" if historical else
                       "unverified-evidence" if item.get("status") == "verified" else item.get("status", "missing-evidence"))
        unresolved.append(f"- {target}, {observation}.{fingerprint} {retry}.{link}{workflow_link}")
    if len(desktop_ids) > 1:
        unresolved.append("- Desktop readbacks name conflicting GitHub Release IDs; reconcile before retrying any asset.")
    for name in (MANIFEST, CHECKSUMS):
        url = f"https://github.com/{REPOSITORY}/releases/download/{tag}/{name}"
        live = current_desktop.get(name)
        if (matches(live, {"action": "verified-present", "name": name, "url": url})
                and positive_id(live.get("existing_asset_id")) and has_digest(live.get("sha256"))
                and positive_id(live.get("release_id"))
                and all(current_desktop.get(target, {}).get("release_id") == live["release_id"] for target in TARGETS)):
            lines.extend(("", f"[Current {name} download verified]({url}) · SHA-256 `{live['sha256']}`"))
            verified_aggregates.add(name)
            continue
        item = desktop.get(name, {})
        if (desktop_count == len(TARGETS) and len(desktop_ids) == 1
                and matches(item, {"status": "verified", "url": url, "name": name,
                                   "release_id": next(iter(desktop_ids))})
                and has_digest(item.get("sha256")) and positive_id(item.get("asset_id"))
                and positive_id(item.get("bytes"))):
            lines.extend(("", f"[Historical {name} endpoint]({url})"))
            unresolved.append(f"- {name} has historical evidence. Current public attachment requires readback.")
        else:
            unresolved.append(f"- {name} unavailable. Reconcile exact desktop evidence before a separately authorized manifest retry.")
    if runtime_notes:
        lines.extend(("", *runtime_notes))
    complete = accepted == set(REQUIRED) and verified_aggregates == {MANIFEST, CHECKSUMS} and not unresolved
    complete_message = "All five candidate destinations verified for Latest review." if pre_latest else "All five destinations verified."
    lines.extend(("", "### iPhone and iPad Safari acceptance", "",
                  "Reviewed device observations refer to their exact Web publication attempt.", "",
                  *device_table(safari), "", complete_message if complete else "Delivery incomplete.",
                  "", *unresolved))
    return "\n".join(lines) + "\n", complete


def archived_selection(api, run, tag, *, desktop_target=None):
    from datetime import datetime, timezone
    from .cloud_storage_custody import (CloudStorageCustody, desktop_download_scope, desktop_report_scope,
                                        protected_custody_review)
    from .cloud_storage_recovery import bundle_approval, custody_inputs, observe_desktop_custody, read_common_selection
    from .release_authority import authorize

    review = protected_custody_review(api)
    bundle = custody_inputs()
    destination_id = os.environ["CUSTODY_DESTINATION"]
    pointer = bundle.get("common_receipt")
    if desktop_target is None:
        scope = desktop_report_scope(destination_id, tag, run, pointer,
                                     desktop_receipts=bundle.get("desktop_receipts"))
        operation = "summary"
    else:
        scope = desktop_download_scope(destination_id, tag, run, pointer, desktop_target)
        operation = "acceptance"
    authorize(*bundle_approval(bundle, operation), stage="publish", expected_scope=scope, now=datetime.now(timezone.utc))
    store = CloudStorageCustody(destination_id, os.environ["CUSTODY_ACCESS_TOKEN"])
    selection = read_common_selection(api, store, scope, bundle_approval(bundle, "common"))
    require(matches(selection["common"], {"release_tag": tag, "common_run_id": run}),
            "Archived common qualification differs from the approved report scope")
    if "desktop_receipts" in scope:
        selection["desktop_custody"] = observe_desktop_custody(api, store, selection, scope)
    print(f"Authenticated archived common qualification under protected run {review['run_id']}", flush=True)
    return selection


def archived_web_selection(api, bundle, common, output):
    from .cloud_storage_custody import CloudStorageCustody
    from .cloud_storage_recovery import bundle_approval
    from .web_custody import report_scope, restore

    destination_id = os.environ["CUSTODY_DESTINATION"]
    scope = report_scope(bundle, destination_id, common["release_tag"], common["common_run_id"])
    store = CloudStorageCustody(destination_id, os.environ["CUSTODY_ACCESS_TOKEN"])
    manifest, origin, evidence = restore(api, store, scope, bundle_approval(bundle, "web_summary"),
                                         bundle_approval(bundle, "common"), output)
    packet = WebPacket(output, manifest, origin)
    qualified = web_packet_identity(packet, common)
    require(matches(evidence, {"qualification_artifact": qualified["qualification_artifact"],
                              "qualification_attempt": qualified["qualification_attempt"],
                              "manifest_sha256": qualified["manifest_sha256"]}),
            "Archived Web evidence differs from the restored qualification")
    return packet, qualified, evidence


def archived_delivery_api(api, bundle, common):
    from .cloud_storage_custody import CloudStorageCustody
    from .cloud_storage_recovery import bundle_approval
    from .delivery_evidence_custody import open_catalog, summary_scope

    destination_id = os.environ["CUSTODY_DESTINATION"]
    scope = summary_scope(bundle, destination_id, identity(common))
    store = CloudStorageCustody(destination_id, os.environ["CUSTODY_ACCESS_TOKEN"])
    locators = scope["evidence_receipts"] if "evidence_receipts" in scope else scope["evidence_receipt"]
    return open_catalog(api, store, scope, bundle_approval(bundle, "evidence_summary")), locators


def verified_custody(selection, web_packet, desktop, web):
    common = selection["common"]
    snapshot = selection.get("snapshot_custody")
    desktop_custody = {}
    for target, retained in selection.get("desktop_custody", {}).items():
        current = desktop.get(target, {})
        if not current or matches(retained["archive"], {key: current.get(key) for key in ("name", "sha256", "bytes")}):
            desktop_custody[target] = retained
    web_custody = None
    if snapshot and matches(web_packet, {"status": "original-web-packet-restored"}):
        scope = web_packet.get("scope", {})
        packet = web_packet.get("packet", {})
        if (matches(scope, {"common_run_id": common["common_run_id"], "tag": common["release_tag"],
                            "custody_destination": snapshot["destination"], "common_receipt": snapshot["receipt"]})
                and matches(web_packet, {key: common["release_plan"][key]
                                         for key in ("source_commit", "source_tree", "tag_object")})
                and all(matches(row, {
                    "qualification_run": scope.get("qualification_run"),
                    "qualification_artifact": web_packet.get("qualification_artifact"),
                    "qualification_attempt": web_packet.get("qualification_attempt"),
                    "qualification_digest": packet.get("digest"),
                    "manifest_sha256": web_packet.get("manifest_sha256")}) for row in web.values())):
            web_custody = {"receipt": scope["web_receipt"], "packet": packet,
                           "qualification_run": scope["qualification_run"],
                           "qualification_artifact": web_packet["qualification_artifact"]}
    return {"common": snapshot, "desktop": desktop_custody, "web": web_custody}


def complete_custody(custody):
    if not isinstance(custody, dict):
        return False
    desktop = custody.get("desktop")
    return (isinstance(custody.get("common"), dict) and bool(custody["common"])
            and isinstance(custody.get("web"), dict) and bool(custody["web"])
            and isinstance(desktop, dict) and set(desktop) == set(TARGETS)
            and all(isinstance(row, dict) and bool(row) for row in desktop.values()))


def main():
    from qualification.reuse_main_ci import GitHub
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True, type=int)
    parser.add_argument("--refresh", action="store_true")
    parser.add_argument("--archived-tag")
    parser.add_argument("--current-evidence", type=Path)
    parser.add_argument("--latest-plan", type=Path)
    parser.add_argument("--expected-tag")
    args = parser.parse_args()
    require(args.archived_tag is None or args.refresh, "Archived common receipt is supported only by a protected report refresh")
    pre_latest = args.latest_plan is not None
    require(not pre_latest or (args.refresh and args.expected_tag), "Latest planning requires an exact tag and refresh")
    api = GitHub(os.environ["GH_TOKEN"])
    if not args.refresh and os.environ.get("COMMON_CONCLUSION") != "success":
        from .release_metadata import RELEASE
        from .common_tag import WORKFLOW
        from .unified_plan import tag_object

        run = api.read(f"actions/runs/{args.run}/attempts/1")
        tag, source = run.get("head_branch", ""), run.get("head_sha", "")
        require(matches(run, {"id": args.run, "run_attempt": 1, "path": WORKFLOW, "event": "push",
                              "status": "completed"})
                and run.get("repository", {}).get("full_name") == REPOSITORY
                and run.get("head_repository", {}).get("full_name") == REPOSITORY
                and re.fullmatch("v" + RELEASE, tag) and re.fullmatch("[0-9a-f]{40}", source),
                "Unable to bind a failed tag workflow")
        tag_object(api, tag, source)
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
            out.write(f"## Delivery for {tag}\n\nSource commit `{source}`\n\n"
                      "Tagged. Common qualification failed. The release plan is incomplete. "
                      "Review the original tag qualification and reconcile before any provider retry.\n")
        require(False, "Common release qualification failed")
    deadline = time.monotonic() + 16 * 60
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        selection = (archived_selection(api, args.run, args.archived_tag) if args.archived_tag is not None
                     else consume(api, args.run, root / "common"))
        common, common_run = selection["common"], selection["common_origin"]["run"]
        require(args.expected_tag is None or args.expected_tag == common["release_tag"],
                "Selected common run belongs to another tag")
        schema = common["schema_version"]
        if type(schema) is not int or schema != 3:
            if type(schema) is int and schema in (1, 2):
                # consume() authenticated the original Web-only receipt. A
                # unified summary must not turn that into a green report job.
                with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
                    out.write(f"## Delivery for {common['release_tag']}\n\n"
                              f"Source commit `{common['source_commit']}`\n\n"
                              "Tagged. The original receipt is legacy Web-only; no unified plan was qualified. "
                              "Release readiness and current delivery are unverified. Latest was not assessed.\n")
            require(False, "The required unified release plan is incomplete")
        cutoff = common_run["created_at"]
        desktop, web, qualified = {}, {}, None
        retained_packet, packet_evidence = None, None
        evidence_custody = None
        evidence_custody_blocked = False
        use_retained_web = False
        if args.archived_tag is not None:
            from .cloud_storage_recovery import custody_inputs

            bundle = custody_inputs()
            use_retained_web = "web_receipt" in bundle
            if use_retained_web:
                try:
                    retained_packet, qualified, packet_evidence = archived_web_selection(
                        api, bundle, common, root / "web-restored")
                except (KeyError, OSError, ValueError, RuntimeError) as error:
                    print(f"Retained Web qualification unavailable: {type(error).__name__}: {error}", flush=True)
            if "evidence_receipt" in bundle or "evidence_receipts" in bundle:
                try:
                    api, evidence_custody = archived_delivery_api(api, bundle, common)
                except (KeyError, OSError, ValueError, RuntimeError) as error:
                    evidence_custody_blocked = True
                    print(f"Retained delivery evidence unavailable: {type(error).__name__}: {error}", flush=True)
        desktop_attempts = {}
        if args.refresh:
            try:
                desktop = protected_desktop_receipts(api, selection, cutoff, root / "desktop-receipts",
                                                     attempts=desktop_attempts)
            except (OSError, ValueError, RuntimeError) as error:
                print(f"Protected desktop evidence unavailable: {type(error).__name__}: {error}", flush=True)
        else:
            try:
                desktop = desktop_proof(api, int(os.environ["GITHUB_RUN_ID"]), int(os.environ["GITHUB_RUN_ATTEMPT"]),
                                        common, root / "desktop")
            except (HTTPError, ValueError, RuntimeError) as error:
                print(f"Desktop readback evidence unavailable: {type(error).__name__}: {error}", flush=True)
        current_desktop = {}
        try:
            current_desktop = observe_current_desktop(api, selection, root / "desktop-current",
                                                     reported={key: row for key, row in desktop.items()
                                                               if row.get("status") == "verified"
                                                               and positive_id(row.get("publication_run"))},
                                                     candidate=pre_latest)
        except (OSError, ValueError, RuntimeError) as error:
            print(f"Current desktop evidence unavailable: {type(error).__name__}: {error}", flush=True)
        completed = set()
        while time.monotonic() < deadline:
            try:
                if not use_retained_web:
                    qualified = qualified or qualification(api, common, cutoff, root / "web-qualification")
            except (HTTPError, ValueError, RuntimeError) as error:
                print(f"Web qualification evidence unavailable: {type(error).__name__}: {error}", flush=True)
                break
            if qualified:
                for target in PROVIDERS.keys() - completed:
                    try:
                        web[target], done = provider_evidence(api, target, common, qualified, cutoff, root / target)
                        if done:
                            completed.add(target)
                    except (HTTPError, ValueError, RuntimeError) as error:
                        web[target] = {"status": "unverified-evidence"}
                        completed.add(target)
                        print(f"{target} evidence unavailable: {type(error).__name__}: {error}", flush=True)
            if len(completed) == len(PROVIDERS):
                break
            if args.refresh:
                break
            time.sleep(15)
        desktop_runtime = (protected_native_acceptance(api, common, current_desktop, cutoff, root / "runtime")
                           if args.refresh and current_desktop else {})
        safari = {}
        if args.refresh:
            from .safari_acceptance import summarize
            try:
                safari = summarize(api, common, qualified, web, cutoff, root / "safari")
            except (OSError, ValueError, RuntimeError) as error:
                print(f"Physical Safari evidence unavailable: {type(error).__name__}: {error}", flush=True)
        current_web = {}
        if args.refresh and qualified:
            from .deploy_firebase_hosting import Transport
            from .publish_itch import TARGET, butler

            token = os.environ.get("FIREBASE_HOSTING_READ_TOKEN")
            hosting = Transport(token, read_only=True) if token else None
            itch_status = (lambda: butler("status", TARGET)) if os.environ.get("BUTLER_API_KEY") else None
            try:
                current_web = observe_current_web(api, common, qualified, web, root / "web-current",
                                                  hosting=hosting, itch_status=itch_status, retained_packet=retained_packet)
            except (KeyError, OSError, ValueError, RuntimeError) as error:
                print(f"Current Web packet unavailable: {type(error).__name__}: {error}", flush=True)
        if current_web and current_desktop:
            plan = common["release_plan"]
            try:
                release_id = destination(api, plan)
                current_desktop = recheck_current_assets(api, release_id, current_desktop)
                require(pre_latest or current_github_release(api, plan["release_tag"]) == release_id,
                        "Current GitHub Release changed during Web verification")
            except (OSError, ValueError, RuntimeError) as error:
                current_desktop = {}
                print(f"Current desktop evidence invalidated: {type(error).__name__}: {error}", flush=True)
        current_web = recheck_web_publications(api, qualified, web, current_web, cutoff)
        targets = {}
        summary, delivered = render(common, desktop, web, qualified, current_desktop=current_desktop,
                                 desktop_runtime=desktop_runtime, safari=safari, current_web=current_web,
                                 pre_latest=pre_latest, desktop_attempts=desktop_attempts, target_report=targets)
        custody = verified_custody(selection, packet_evidence, current_desktop, current_web)
        recoverable = complete_custody(custody)
        for target in targets:
            targets[target]["original_custody_verified"] = (target in custody["desktop"] if target in TARGETS
                                                           else custody["web"] is not None)
        passed = delivered and recoverable and not evidence_custody_blocked
        if evidence_custody_blocked:
            summary += "\nThe selected delivery receipt catalogs could not be authenticated.\n"
        if not recoverable:
            missing = [target for target in TARGETS if target not in custody["desktop"]]
            missing.extend(name for name in ("common", "web") if custody[name] is None)
            summary += "\nOriginal package custody still requires readback for " + ", ".join(missing) + ".\n"
        if args.current_evidence:
            from .release_authority import canonical

            args.current_evidence.parent.mkdir(parents=True, exist_ok=True)
            args.current_evidence.write_bytes(canonical({
                **identity(common), "complete": passed and not pre_latest,
                "candidate_delivery_verified": delivered and pre_latest, "targets": targets,
                "original_package_custody": custody, "original_package_custody_verified": recoverable,
                "web": current_web, "desktop": current_desktop,
                "web_packet_custody": packet_evidence,
                "delivery_evidence_custody": evidence_custody,
                "delivery_evidence_custody_blocked": evidence_custody_blocked,
                "desktop_runtime_runs": {target: row["runtime_run"] for target, row in desktop_runtime.items()
                                         if target in current_desktop},
                "reviewed_safari_runs": {f"{target}/{device}": record["run"] for (target, device), record in safari.items()},
            }))
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
            out.write(summary)
        require(passed, "The required release plan is incomplete")
        if pre_latest:
            from .release_authority import canonical
            from .unified_latest import plan_promotion

            promotion = plan_promotion(api, common, current_desktop, current_web, desktop_runtime, safari, custody)
            args.latest_plan.parent.mkdir(parents=True, exist_ok=True)
            args.latest_plan.write_bytes(canonical(promotion))


if __name__ == "__main__":
    main()

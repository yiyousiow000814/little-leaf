"""Retain original delivery receipt ZIPs for the existing summary verifiers."""

import argparse
import base64
from datetime import datetime, timezone
import hashlib
import os
from pathlib import Path
import re

from qualification.reuse_main_ci import GitHub
from .cloud_storage_custody import (CloudStorageCustody, approval_bytes, destination_parts, protected_custody_review,
                                    retained_pointer)
from .cloud_storage_recovery import bundle_approval, custody_inputs
from .common_tag import WORKFLOW as COMMON_WORKFLOW, require_common_jobs
from .desktop_retention_evidence import MAX_RECEIPT, archive_custody_receipt, exact_equal, matches, positive, read_object
from .firebase_release_event import artifact_for, extract_tree
from .firebase_release_gate import REPOSITORY, require, trusted_run
from .release_authority import (FIREBASE_PUBLICATION_WORKFLOW, GITHUB_PUBLICATION_WORKFLOW, ITCH_PUBLICATION_WORKFLOW,
                                authorize, canonical, github_publication_review, signed_tag_scope)
from .release_metadata import NORMAL_RELEASE
from .unified_plan import tag_object, timestamp

SCHEMA = "little-leaf-delivery-evidence-custody-v1"
CAPTURE = "retain-original-delivery-evidence"
REPORT = "read-retained-delivery-evidence-for-summary"
ITCH_RECONCILE = "read-retained-itch-receipt-for-reconciliation"
FIREBASE_RECONCILE = "read-retained-firebase-receipt-for-reconciliation"
RECONCILIATION = {
    "web-itch": (ITCH_RECONCILE, ITCH_PUBLICATION_WORKFLOW, "itch", "itch-unified",
                 "Unified itch write for qualification {}"),
    "web-firebase": (FIREBASE_RECONCILE, FIREBASE_PUBLICATION_WORKFLOW, "firebase", "firebase-publication",
                     "Firebase unified-firebase-write from selection {}"),
}
MAX_ENTRIES = 24
MAX_ZIP = 8 * 1024 * 1024
RUN_FIELDS = ("id", "run_attempt", "path", "workflow_id", "head_sha", "event", "display_title", "created_at")
ARTIFACT_FIELDS = ("id", "name", "digest", "size_in_bytes", "created_at", "expires_at", "workflow_run")
NAMES_BY_WORKFLOW = {
    GITHUB_PUBLICATION_WORKFLOW: (
        "desktop-delivery", "github-publication", "desktop-custody-publish", "desktop-custody-restore",
        "public-desktop-acceptance", "safari-acceptance",
    ),
    FIREBASE_PUBLICATION_WORKFLOW: ("firebase-publication", "firebase-reconciliation"),
    ITCH_PUBLICATION_WORKFLOW: ("itch-unified", "itch-reconciliation", "itch-verification"),
    ".github/workflows/release-firebase.yml": ("web-delivery-inputs",),
}


def release_identity(api, tag, run_id):
    require(matches(tag, "v" + NORMAL_RELEASE) and positive(run_id), "Expected an exact stable tag and common run")
    run = api.read(f"actions/runs/{run_id}/attempts/1")
    trusted_run(run, COMMON_WORKFLOW)
    source = run["head_sha"]
    require(run["id"] == run_id and run["run_attempt"] == 1 and run.get("head_branch") == tag,
            "Delivery evidence belongs to another common qualification")
    require_common_jobs(api.pages(f"actions/runs/{run_id}/attempts/1/jobs", "jobs"), run_id, 1)
    annotated = tag_object(api, tag, source)
    tree = api.read(f"git/commits/{source}")["tree"]["sha"]
    scope, _ = signed_tag_scope(api, annotated, tag, source, run)
    require(scope.get("source_tree") == tree, "Tag approval belongs to another source tree")
    return {"tag": tag, "common_run": run_id, "tag_object": annotated,
            "source_commit": source, "source_tree": tree}, timestamp(run["created_at"])


def allowed_name(run, name):
    workflow = run.get("path")
    standard = {f"little-leaf-{prefix}-{run['id']}-1" for prefix in NAMES_BY_WORKFLOW.get(workflow, ())}
    legacy_itch = workflow == ITCH_PUBLICATION_WORKFLOW and re.fullmatch(
        r"little-leaf-itch-publication-[0-9a-f]{40}-1", name)
    return name in standard or bool(legacy_itch)


def evidence_attempt(api, item, cutoff):
    run_id, name = item.get("run_id"), item.get("name")
    require(set(item) == {"run_id", "name"} and positive(run_id)
            and matches(name, r"little-leaf-[a-z0-9-]{1,110}"), "Expected an exact workflow receipt name and run ID")
    run = api.read(f"actions/runs/{run_id}/attempts/1")
    require(run.get("id") == run_id and run.get("run_attempt") == 1 and allowed_name(run, name)
            and run.get("repository", {}).get("full_name") == REPOSITORY
            and run.get("head_repository", {}).get("full_name") == REPOSITORY
            and run.get("head_branch") == "main" and run.get("status") == "completed"
            and positive(run.get("workflow_id")) and matches(run.get("head_sha"), r"[0-9a-f]{40}")
            and run.get("event") in ("workflow_dispatch", "workflow_run") and timestamp(run["created_at"]) >= cutoff,
            "Untrusted delivery receipt run or archive name")
    workflow = api.read("actions/workflows/" + run["path"].rsplit("/", 1)[-1])
    require(workflow.get("path") == run["path"] and workflow.get("id") == run["workflow_id"],
            "Delivery receipt workflow identity differs")
    artifact = artifact_for(api, run, name)
    require(positive(artifact.get("id")) and positive(artifact.get("size_in_bytes"), MAX_ZIP),
            "Delivery receipt archive exceeds its finite budget")
    return {"run": {key: run[key] for key in RUN_FIELDS},
            "artifact": {key: artifact[key] for key in ARTIFACT_FIELDS}}


def capture_scope(api, bundle, destination, tag, run_id):
    destination_parts(destination)
    release, cutoff = release_identity(api, tag, run_id)
    requested = bundle.get("evidence")
    require(isinstance(requested, list) and 0 < len(requested) <= MAX_ENTRIES
            and all(isinstance(row, dict) for row in requested), "Expected a bounded delivery receipt selection")
    entries = [evidence_attempt(api, row, cutoff) for row in requested]
    require(len({row["artifact"]["id"] for row in entries}) == len(entries), "Duplicate delivery receipt selection")
    return {"schema": SCHEMA, "operation": CAPTURE, "custody_destination": destination, "release": release,
            "entries": sorted(entries, key=lambda row: (row["run"]["id"], row["artifact"]["name"]))}


def capture(api, store, scope, approval, review):
    now = datetime.now(timezone.utc)
    approval_sha = authorize(*approval, stage="publish", expected_scope=scope, now=now)
    release = scope["release"]
    require(tag_object(api, release["tag"], release["source_commit"]) == release["tag_object"],
            "Release tag changed before delivery evidence capture")
    retained = []
    for row in scope["entries"]:
        artifact = row["artifact"]
        digest, size = artifact["digest"], artifact["size_in_bytes"]
        require(datetime.now(timezone.utc) < timestamp(artifact["expires_at"]),
                "Delivery receipt expired before custody copy")
        payload = api.read(f"actions/artifacts/{artifact['id']}/zip", binary=True, artifact_bytes=size)
        require(len(payload) == size and digest == "sha256:" + hashlib.sha256(payload).hexdigest(),
                "Original Actions delivery receipt ZIP digest differs")
        writing_at = datetime.now(timezone.utc)
        require(writing_at < timestamp(artifact["expires_at"]), "Delivery receipt expired before custody copy")
        authorize(*approval, stage="publish", expected_scope=scope, now=writing_at)
        stored = store.store_original(scope["custody_destination"], digest, payload)
        require(timestamp(artifact["created_at"]) <= timestamp(stored["retained_at"]) < timestamp(artifact["expires_at"]),
                "Delivery evidence custody must precede Actions expiry")
        pointer = retained_pointer({"id": stored["id"], "digest": digest, "bytes": size}, limit=MAX_ZIP)
        require(store.read_escrow(pointer["id"], digest, size) == payload, "Delivery receipt failed custody readback")
        retained.append({"artifact_id": artifact["id"], "pointer": pointer, "retained_at": stored["retained_at"]})
    raw = canonical({"operation": scope, "retained": retained, "protected_review": review,
                     "approved_at": now.isoformat().replace("+00:00", "Z"), "approval_sha256": approval_sha,
                     "capture_grant": base64.b64encode(approval[0]).decode("ascii"),
                     "capture_signature": base64.b64encode(approval[1]).decode("ascii")})
    require(len(raw) <= MAX_RECEIPT, "Delivery custody catalog exceeds its finite budget")
    return read_object(archive_custody_receipt(raw, scope, approval, store.store_original, store.read_escrow))


def summary_scope(bundle, destination, release):
    destination_parts(destination)
    scope = {"operation": REPORT, "custody_destination": destination, "release": release}
    if "evidence_receipts" not in bundle:
        return {**scope, "evidence_receipt": retained_pointer(bundle.get("evidence_receipt"))}
    pointers = bundle["evidence_receipts"]
    require("evidence_receipt" not in bundle and isinstance(pointers, list) and 0 < len(pointers) <= MAX_ENTRIES,
            "Expected one bounded delivery catalog selection")
    ordered = sorted((retained_pointer(pointer) for pointer in pointers), key=lambda pointer: pointer["id"])
    require(len({pointer["id"] for pointer in ordered}) == len(ordered), "Duplicate delivery catalog pointer")
    return {**scope, "evidence_receipts": ordered}


def reconciliation_scope(bundle, destination, release, target, qualification_run, original_run):
    require(positive(qualification_run) and positive(original_run),
            "Expected the exact Web qualification and original provider write")
    require("evidence_receipts" not in bundle, "Provider reconciliation requires one exact delivery catalog")
    return {**summary_scope(bundle, destination, release), "operation": RECONCILIATION[target][0], "target": target,
            "qualification_run": qualification_run, "original_publication_run": original_run}


class RetainedDeliveryReports:
    """Keep run selection on GitHub and retrieve original ZIPs for accepted run identities."""

    def __init__(self, api, store, entries, approve_read):
        self.api = api
        self.store = store
        self.entries = entries
        self.approve_read = approve_read

    def read(self, *args, **kwargs):
        return self.api.read(*args, **kwargs)

    def pages(self, *args, **kwargs):
        return self.api.pages(*args, **kwargs)

    def retained_report(self, run, name, output):
        entry = self.entries.get((run["id"], run["run_attempt"], name))
        if entry is None:
            return None
        recorded, pointer = entry
        require(exact_equal({key: run.get(key) for key in RUN_FIELDS}, recorded["run"]) and allowed_name(run, name),
                "Retained receipt belongs to a different GitHub attempt")
        artifact = recorded["artifact"]
        rows = [row for row in self.pages(f"actions/runs/{run['id']}/artifacts", "artifacts") if row.get("name") == name]
        require(not rows or (len(rows) == 1 and exact_equal(
            {key: rows[0].get(key) for key in ARTIFACT_FIELDS}, artifact)),
            "GitHub reports a conflicting receipt archive for this attempt")
        self.approve_read()
        payload = self.store.read_escrow(pointer["id"], pointer["digest"], pointer["bytes"])
        require(len(payload) == pointer["bytes"], "Retained delivery evidence ZIP size differs")
        extract_tree(payload, pointer["digest"], output)
        return output


def catalog_entries(api, store, scope, pointer):
    from .delivery_summary import exact_job

    catalog = read_object(store.read_escrow(pointer["id"], pointer["digest"], pointer["bytes"]))
    operation = catalog["operation"]
    require(operation.get("schema") == SCHEMA and operation.get("operation") == CAPTURE
            and operation.get("custody_destination") == scope["custody_destination"]
            and exact_equal(operation.get("release"), scope["release"]),
            "Retained delivery evidence belongs to another approved release")
    review = catalog["protected_review"]
    require(isinstance(review, dict) and positive(review.get("run_id")), "Invalid delivery evidence capture run")
    run = api.read(f"actions/runs/{review['run_id']}/attempts/1")
    accepted = timestamp(catalog["approved_at"])
    require(run.get("conclusion") == "success" and exact_job(api, run, "evidence-custody-retain") == "success"
            and exact_equal(github_publication_review(api, review["run_id"], run["head_sha"]), review)
            and timestamp(run["created_at"]) <= accepted <= timestamp(run["updated_at"])
            and authorize(*bundle_approval(catalog, "capture"), stage="publish", expected_scope=operation,
                          now=accepted) == catalog["approval_sha256"],
            "Original delivery evidence capture lacks its exact protected approval")
    retained, entries = catalog["retained"], operation["entries"]
    require(type(entries) is list and type(retained) is list and 0 < len(entries) == len(retained) <= MAX_ENTRIES,
            "Incomplete retained receipt inventory")
    index = {}
    for recorded, stored in zip(entries, retained):
        row, artifact = recorded["run"], recorded["artifact"]
        key = (row["id"], row["run_attempt"], artifact["name"])
        saved = retained_pointer(stored["pointer"], limit=MAX_ZIP)
        require(key not in index and allowed_name(row, artifact["name"]) and row["run_attempt"] == 1
                and stored["artifact_id"] == artifact["id"] and saved["digest"] == artifact["digest"]
                and saved["bytes"] == artifact["size_in_bytes"]
                and timestamp(artifact["created_at"]) <= timestamp(stored["retained_at"]) < timestamp(artifact["expires_at"]),
                "Retained delivery receipt locator or original identity differs")
        index[key] = recorded, saved
    return index


def open_catalog(api, store, scope, approval):
    purpose = scope.get("operation")
    require(purpose in (REPORT, ITCH_RECONCILE, FIREBASE_RECONCILE), "Unexpected delivery evidence custody purpose")
    selection = summary_scope(scope, scope["custody_destination"], scope["release"])
    if "evidence_receipts" in selection:
        require(purpose == REPORT and exact_equal(scope["evidence_receipts"], selection["evidence_receipts"]),
                "Expected the exact ordered delivery catalogs for a summary")
        pointers = selection["evidence_receipts"]
    else:
        pointers = [selection["evidence_receipt"]]

    def approve_read():
        return authorize(*approval, stage="publish", expected_scope=scope, now=datetime.now(timezone.utc))

    index = {}
    for pointer in pointers:
        approve_read()
        for key, entry in catalog_entries(api, store, scope, pointer).items():
            require(key not in index or exact_equal(index[key], entry),
                    "Retained catalogs disagree on the same GitHub receipt")
            index[key] = entry
    if purpose != REPORT:
        target = scope.get("target")
        require(target in RECONCILIATION and RECONCILIATION[target][0] == purpose,
                "Retained evidence approval belongs to another provider")
        _, workflow, provider, prefix, title = RECONCILIATION[target]
        original = scope["original_publication_run"]
        key = (original, 1, f"little-leaf-{prefix}-{original}-1")
        require(key in index and index[key][0]["run"]["path"] == workflow
                and index[key][0]["run"]["display_title"] == title.format(scope["qualification_run"]),
                f"The retained catalog lacks the selected original {provider} publication receipt")
        index = {key: index[key]}
    return RetainedDeliveryReports(api, store, index, approve_read)


def archived_reconciliation_api(api, release, target, qualification_run, original_run):
    _, workflow, provider, _, _ = RECONCILIATION[target]
    require(os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
            and os.environ.get("GITHUB_RUN_ATTEMPT") == "1"
            and os.environ.get("GITHUB_WORKFLOW_REF") == f"{REPOSITORY}/{workflow}@refs/heads/main",
            "Retained receipts require the selected provider's protected reconciliation workflow on main")
    github_publication_review(api, int(os.environ["GITHUB_RUN_ID"]), os.environ["GITHUB_SHA"],
                              workflow=workflow)
    bundle = custody_inputs("EVIDENCE_CUSTODY_INPUTS")
    destination = os.environ["CUSTODY_DESTINATION"]
    scope = reconciliation_scope(bundle, destination, release, target, qualification_run, original_run)
    store = CloudStorageCustody(destination, os.environ["CUSTODY_ACCESS_TOKEN"])
    reader = open_catalog(api, store, scope, bundle_approval(bundle, provider + "_reconciliation"))
    return reader, scope["evidence_receipt"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("evidence-custody-plan", "evidence-custody-retain",
                                              "evidence-custody-summary-plan", "evidence-custody-itch-reconcile-plan",
                                              "evidence-custody-firebase-reconcile-plan"))
    parser.add_argument("--tag", required=True)
    parser.add_argument("--run", type=int, required=True)
    parser.add_argument("--destination", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    api = GitHub(os.environ["GH_TOKEN"])
    bundle = custody_inputs()
    if args.operation == "evidence-custody-summary-plan" or args.operation.endswith("-reconcile-plan"):
        release, _ = release_identity(api, args.tag, args.run)
        if args.operation == "evidence-custody-summary-plan":
            result = summary_scope(bundle, args.destination, release)
        else:
            target = "web-itch" if args.operation == "evidence-custody-itch-reconcile-plan" else "web-firebase"
            result = reconciliation_scope(bundle, args.destination, release, target, bundle.get("qualification_run"),
                                          bundle.get("original_publication_run"))
    else:
        scope = capture_scope(api, bundle, args.destination, args.tag, args.run)
        result = scope
        if args.operation == "evidence-custody-retain":
            review = protected_custody_review(api)
            store = CloudStorageCustody(args.destination, os.environ["CUSTODY_ACCESS_TOKEN"])
            result = capture(api, store, scope,
                             (approval_bytes("PUBLICATION_GRANT"), approval_bytes("PUBLICATION_SIGNATURE")), review)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(canonical(result))


if __name__ == "__main__":
    main()

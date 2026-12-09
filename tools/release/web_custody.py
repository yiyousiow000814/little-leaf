"""Retain and restore the original common Web qualification ZIP by immutable generation."""

import argparse
import base64
from datetime import datetime, timezone
import hashlib
import os
from pathlib import Path
import tempfile

from qualification.reuse_main_ci import GitHub, MAX_FIREBASE_ARTIFACT_BYTES
from .cloud_storage_custody import (CloudStorageCustody, approval_bytes, destination_parts, protected_custody_review,
                                    retained_pointer)
from .cloud_storage_recovery import bundle_approval, custody_inputs, read_common_selection
from .common_firebase import ROOT, authenticate_packet, consume_qualified
from .desktop_retention_evidence import MAX_RECEIPT, archive_custody_receipt, exact_equal, matches, positive, read_object
from .firebase_release_event import extract_tree
from .firebase_release_gate import REPOSITORY, require
from .release_authority import (FIREBASE_PUBLICATION_WORKFLOW, ITCH_PUBLICATION_WORKFLOW, authorize, canonical,
                                github_publication_review)
from .release_metadata import RELEASE
from .unified_plan import tag_object, timestamp

TARGETS = ("web-firebase", "web-itch")
CAPTURE = "retain-original-web-packet"
RECOVERY = "restore-original-web-packet"
REPORT = "read-original-web-packet-for-summary"
SCHEMA = "little-leaf-retained-web-qualification-v1"


def selection_scope(bundle, destination_id, tag, common_run):
    destination_parts(destination_id)
    qualification = bundle.get("qualification_run")
    require(matches(tag, "v" + RELEASE) and positive(common_run) and positive(qualification),
            "Expected an exact tag, common run and Web qualification run")
    return {"custody_destination": destination_id, "tag": tag, "common_run_id": common_run,
            "qualification_run": qualification}


def report_scope(bundle, destination_id, tag, common_run):
    return {**selection_scope(bundle, destination_id, tag, common_run), "operation": REPORT,
            "common_receipt": retained_pointer(bundle.get("common_receipt")),
            "web_receipt": retained_pointer(bundle.get("web_receipt"))}


def recovery_scope(bundle, destination_id, tag, common_run):
    target = bundle.get("target")
    require(target in TARGETS, "Expected one Web recovery target")
    return {**report_scope(bundle, destination_id, tag, common_run), "operation": RECOVERY, "target": target}


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha_file(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def require_original_artifact(artifact, operation):
    run = artifact.get("workflow_run", {})
    require(positive(artifact.get("id")) and positive(artifact.get("size_in_bytes"), MAX_FIREBASE_ARTIFACT_BYTES)
            and matches(artifact.get("digest"), r"sha256:[0-9a-f]{64}")
            and artifact.get("expired") is False and run.get("id") == operation["qualification_run"]
            and run.get("head_sha") == operation["coordinator_commit"]
            and artifact.get("name") == f"little-leaf-firebase-{operation['source_commit']}-1"
            and timestamp(artifact["created_at"]) < timestamp(artifact["expires_at"]),
            "Original first-attempt Web supplier identity differs")


def plan_capture(api, scope, folder):
    captured = []
    manifest, origin = consume_qualified(api, scope["qualification_run"], folder, original=captured.append)
    common = manifest["common_tag_reuse"]["common"]
    require(common["schema_version"] == 3 and common["release_tag"] == scope["tag"]
            and common["common_run_id"] == scope["common_run_id"]
            and origin["run"]["run_attempt"] == 1, "Web packet belongs to another common qualification")
    artifact = origin["artifact"]
    operation = dict(scope, operation=CAPTURE, schema=SCHEMA, artifact=artifact,
                     coordinator_commit=origin["run"]["head_sha"], tag_object=common["release_plan"]["tag_object"],
                     source_commit=common["source_commit"], source_tree=common["source_tree"],
                     manifest_sha256=sha_file(folder / "firebase-variant-manifest.json"))
    require_original_artifact(artifact, operation)
    payload, = captured
    require(type(payload) is bytes and len(payload) == artifact["size_in_bytes"]
            and artifact["digest"] == "sha256:" + sha_bytes(payload), "Original Web ZIP failed capture verification")
    return operation, payload


def capture(api, store, scope, folder, approval, review):
    operation, payload = plan_capture(api, scope, folder)
    now = datetime.now(timezone.utc)
    grant_sha = authorize(*approval, stage="publish", expected_scope=operation, now=now)
    artifact = operation["artifact"]
    require(tag_object(api, scope["tag"], operation["source_commit"]) == operation["tag_object"]
            and now < timestamp(artifact["expires_at"]), "Web supplier expired or tag changed before custody capture")
    stored = store.store_original(scope["custody_destination"], artifact["digest"], payload)
    pointer = retained_object(stored, artifact)
    require(store.read_escrow(pointer["id"], pointer["digest"], pointer["bytes"]) == payload,
            "Original Web ZIP failed immutable generation readback")
    receipt = canonical({"operation": operation, "packet": pointer, "retained_at": stored["retained_at"],
                         "approved_at": now.isoformat().replace("+00:00", "Z"), "approval_sha256": grant_sha,
                         "protected_review": review,
                         "capture_grant": base64.b64encode(approval[0]).decode("ascii"),
                         "capture_signature": base64.b64encode(approval[1]).decode("ascii")})
    require(len(receipt) <= MAX_RECEIPT, "Web custody receipt exceeds its finite budget")
    return read_object(archive_custody_receipt(receipt, operation, approval, store.store_original, store.read_escrow))


def retained_object(stored, artifact):
    require(timestamp(artifact["created_at"]) <= timestamp(stored["retained_at"]) < timestamp(artifact["expires_at"]),
            "Web packet custody must precede the original supplier expiry")
    pointer = {"id": stored["id"], "digest": artifact["digest"], "bytes": artifact["size_in_bytes"]}
    return retained_pointer(pointer, limit=MAX_FIREBASE_ARTIFACT_BYTES)


def restore(api, store, scope, approval, common_approval, folder, *, root=ROOT):
    from .delivery_summary import exact_job

    require((scope.get("operation") == RECOVERY and scope.get("target") in TARGETS)
            or (scope.get("operation") == REPORT and "target" not in scope), "Unexpected Web custody purpose")
    read_sha = authorize(*approval, stage="publish", expected_scope=scope, now=datetime.now(timezone.utc))
    retained = scope["web_receipt"]
    receipt = read_object(store.read_escrow(retained["id"], retained["digest"], retained["bytes"]))
    operation = receipt["operation"]
    expected = {key: scope[key] for key in ("custody_destination", "tag", "common_run_id", "qualification_run")}
    require(exact_equal({key: operation.get(key) for key in expected}, expected)
            and operation.get("operation") == CAPTURE and operation.get("schema") == SCHEMA,
            "Retained Web packet belongs to another recovery scope")
    artifact = operation["artifact"]
    require_original_artifact(artifact, operation)
    reviewed = receipt["protected_review"]
    capture_run = api.read(f"actions/runs/{reviewed['run_id']}/attempts/1")
    require(capture_run.get("status") == "completed" and capture_run.get("conclusion") == "success"
            and exact_job(api, capture_run, "web-custody-retain") == "success"
            and exact_equal(github_publication_review(api, reviewed["run_id"], capture_run["head_sha"]), reviewed),
            "Original Web custody capture has no matching protected review")
    approved_at = timestamp(receipt["approved_at"])
    require(timestamp(capture_run["created_at"]) <= approved_at <= timestamp(capture_run["updated_at"])
            and approved_at < timestamp(artifact["expires_at"])
            and authorize(*bundle_approval(receipt, "capture"), stage="publish", expected_scope=operation,
                          now=approved_at) == receipt["approval_sha256"],
            "Original Web custody capture lacks its exact signed approval")
    common = read_common_selection(api, store, scope, common_approval)
    source = common["common"]
    require(source["source_commit"] == operation["source_commit"] and source["source_tree"] == operation["source_tree"]
            and source["release_plan"]["tag_object"] == operation["tag_object"],
            "Retained Web archive differs from the authenticated common source")
    packet = retained_object({"id": receipt["packet"]["id"], "retained_at": receipt["retained_at"]}, artifact)
    require(exact_equal(packet, receipt["packet"]), "Retained Web archive generation differs")
    require(authorize(*approval, stage="publish", expected_scope=scope, now=datetime.now(timezone.utc)) == read_sha,
            "Web custody read approval changed during recovery")
    payload = store.read_escrow(packet["id"], packet["digest"], packet["bytes"])
    require(len(payload) == packet["bytes"], "Retained Web archive size differs")
    extract_tree(payload, packet["digest"], folder, firebase_packet=True)
    manifest_path = folder / "firebase-variant-manifest.json"
    require(sha_file(manifest_path) == operation["manifest_sha256"], "Retained Web manifest differs")
    manifest = read_object(manifest_path.read_bytes())
    run = api.read(f"actions/runs/{scope['qualification_run']}/attempts/1")
    origin = authenticate_packet(api, folder, manifest, {"run": run, "artifact": artifact}, root, retained_common=common)
    evidence = {"status": "original-web-packet-restored", "scope": scope, "packet": packet,
                "tag_object": operation["tag_object"], "source_commit": operation["source_commit"],
                "source_tree": operation["source_tree"], "manifest_sha256": operation["manifest_sha256"],
                "qualification_artifact": artifact["id"], "qualification_attempt": run["run_attempt"],
                "read_approval_sha256": read_sha}
    return manifest, origin, evidence


def restore_for_provider(api, target, qualification_run, folder):
    workflows = {"web-firebase": FIREBASE_PUBLICATION_WORKFLOW, "web-itch": ITCH_PUBLICATION_WORKFLOW}
    expected_workflow = workflows[target]
    require(os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
            and os.environ.get("GITHUB_RUN_ATTEMPT") == "1"
            and os.environ.get("GITHUB_WORKFLOW_REF") == f"{REPOSITORY}/{expected_workflow}@refs/heads/main",
            "Web custody recovery requires the selected provider's protected main workflow")
    review = github_publication_review(api, int(os.environ["GITHUB_RUN_ID"]), os.environ["GITHUB_SHA"],
                                       workflow=expected_workflow)
    bundle = custody_inputs("WEB_CUSTODY_INPUTS")
    destination = os.environ["CUSTODY_DESTINATION"]
    scope = recovery_scope(bundle, destination, bundle.get("tag"), bundle.get("common_run_id"))
    require(scope["target"] == target and scope["qualification_run"] == qualification_run,
            "Web custody recovery approval belongs to another provider or qualification")
    store = CloudStorageCustody(destination, os.environ["CUSTODY_ACCESS_TOKEN"])
    manifest, origin, evidence = restore(api, store, scope, bundle_approval(bundle, "read"),
                                         bundle_approval(bundle, "common"), folder)
    proof = dict(evidence, protected_review=review)
    return manifest, dict(origin, retained_web_recovery=proof), proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("web-custody-plan", "web-custody-retain",
                                              "web-custody-restore-plan", "web-custody-restore",
                                              "web-custody-summary-plan"))
    parser.add_argument("--tag", required=True)
    parser.add_argument("--run", type=int, required=True)
    parser.add_argument("--destination", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    bundle = custody_inputs()
    recovering = args.operation.startswith("web-custody-restore")
    if args.operation == "web-custody-summary-plan":
        result = report_scope(bundle, args.destination, args.tag, args.run)
    elif args.operation == "web-custody-restore-plan":
        result = recovery_scope(bundle, args.destination, args.tag, args.run)
    else:
        scope = (recovery_scope if recovering else selection_scope)(bundle, args.destination, args.tag, args.run)
        api = GitHub(os.environ["GH_TOKEN"])
        with tempfile.TemporaryDirectory(prefix="little-leaf-web-custody-") as scratch:
            folder = Path(scratch) / "qualified"
            if args.operation == "web-custody-plan":
                result, _ = plan_capture(api, scope, folder)
            else:
                review = protected_custody_review(api)
                store = CloudStorageCustody(args.destination, os.environ["CUSTODY_ACCESS_TOKEN"])
                if recovering:
                    _, _, result = restore(api, store, scope, bundle_approval(bundle, "read"),
                                           bundle_approval(bundle, "common"), folder)
                else:
                    result = capture(api, store, scope, folder,
                                     (approval_bytes("PUBLICATION_GRANT"), approval_bytes("PUBLICATION_SIGNATURE")), review)
                result = {**result, "protected_review": review}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(canonical(result))


if __name__ == "__main__":
    main()

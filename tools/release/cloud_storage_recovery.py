"""Recover one original desktop archive from approved Cloud Storage generations."""

import argparse
import base64
from datetime import datetime, timezone
import hashlib
import os
from pathlib import Path
import tempfile

from .cloud_storage_custody import (CloudStorageCustody, approval_bytes, desktop_report_scope, destination_parts,
                                    protected_custody_review, retained_pointer)
from .common_tag import consume_desktop_custody_common, desktop_custody_common_scope
from .desktop_retention_evidence import (APPROVAL, evidence_for, exact_equal, matches, positive, read_object,
                                         restore_original, scope_for, verify_custody_capture)
from .firebase_release_gate import REPOSITORY, require
from .github_desktop_assets import (TARGETS, attach, destination, locate, publication_scope, upload_asset,
                                    write_attachment_journal)
from .release_authority import authorize, canonical
from .release_metadata import RELEASE
from .unified_plan import timestamp, validate_plan
from qualification.reuse_main_ci import GitHub


def read_scope(bundle, destination_id, tag, run, target):
    destination_parts(destination_id)
    require(matches(tag, "v" + RELEASE) and positive(run) and target in TARGETS
            and positive(bundle.get("release_id")), "Expected one exact desktop recovery target and Release")
    return {"operation": "restore-desktop-custody", "custody_destination": destination_id, "tag": tag,
            "common_run_id": run, "target": target, "release_id": bundle["release_id"],
            "common_receipt": retained_pointer(bundle.get("common_receipt")),
            "desktop_receipt": retained_pointer(bundle.get("desktop_receipt"))}


def bundle_approval(bundle, scope):
    grant, signature = (bundle.get(f"{scope}_{kind}") for kind in ("grant", "signature"))
    require(all(isinstance(value, str) and 0 < len(value) <= 65536 for value in (grant, signature)),
            "Expected the distinct signed custody read and common snapshot grants")
    return base64.b64decode(grant, validate=True), base64.b64decode(signature, validate=True)


def custody_inputs(name="CUSTODY_RECOVERY_INPUTS"):
    encoded = os.environ.get(name, "")
    require(0 < len(encoded) <= 65536, "Expected bounded custody recovery inputs")
    return read_object(base64.b64decode(encoded, validate=True))


def read_common_selection(api, store, scope, common_approval):
    pointer = scope["common_receipt"]
    snapshot_receipt = read_object(store.read_escrow(pointer["id"], pointer["digest"], pointer["bytes"]))
    snapshot_scope = snapshot_receipt["operation"]
    require(snapshot_scope.get("operation") == "retain-desktop-custody-common"
            and snapshot_scope.get("retain_receipt") is True
            and snapshot_scope.get("custody_destination") == scope["custody_destination"]
            and snapshot_scope.get("release_tag") == scope["tag"]
            and snapshot_scope.get("common_run_id") == scope["common_run_id"],
            "Common custody receipt differs from the reviewed recovery selection")
    expires_at = snapshot_scope.get("supplier_expires_at", "")
    verify_custody_capture(api, snapshot_receipt, snapshot_scope, "desktop-custody-retain", expires_at)
    snapshot = store.read_escrow(snapshot_receipt["escrow"]["id"], "sha256:" + snapshot_scope["snapshot_sha256"],
                                 snapshot_receipt["snapshot_bytes"])
    selection = consume_desktop_custody_common(api, snapshot, common_approval)
    artifact = selection["common_origin"]["artifact"]
    original = desktop_custody_common_scope(snapshot, selection["common"], artifact)
    require(exact_equal(snapshot_scope, {**original, "operation": "retain-desktop-custody-common",
                                         "custody_destination": scope["custody_destination"], "retain_receipt": True,
                                         "supplier_expires_at": artifact.get("expires_at")})
            and timestamp(artifact["created_at"]) <= timestamp(snapshot_receipt["escrow"]["retained_at"])
            < timestamp(expires_at), "Common snapshot was not retained within its original supplier window")
    selection["snapshot_custody"] = {"destination": scope["custody_destination"], "receipt": pointer,
                                     "capture_run": snapshot_receipt["protected_review"]["run_id"],
                                     "snapshot": {"id": snapshot_receipt["escrow"]["id"],
                                                  "digest": "sha256:" + snapshot_scope["snapshot_sha256"],
                                                  "bytes": snapshot_receipt["snapshot_bytes"]}}
    return selection


def read_desktop_capture(api, store, destination_id, pointer):
    receipt = read_object(store.read_escrow(pointer["id"], pointer["digest"], pointer["bytes"]))
    operation, packet = receipt.get("operation"), receipt.get("packet")
    require(isinstance(packet, dict) and isinstance(packet.get("supplier"), dict)
            and exact_equal(operation, {"operation": "retain-original-desktop-packet",
                                        "custody_destination": destination_id, "retain_receipt": True,
                                        "packet": {**packet, "escrow": None}}),
            "Expected the exact signed capture scope for the original desktop packet")
    verify_custody_capture(api, receipt, operation, "desktop-custody-retain", packet["supplier"]["packet_expires_at"])
    return packet, receipt["protected_review"]["run_id"]


def observe_desktop_custody(api, store, selection, scope):
    retained = {}
    for target, pointer in scope.get("desktop_receipts", {}).items():
        try:
            packet, capture_run = read_desktop_capture(api, store, scope["custody_destination"], pointer)
            plan, expected = scope_for(selection, target, None)
            raw = canonical(packet)
            proof, _ = evidence_for(raw, expected, {"evidence_sha256": hashlib.sha256(raw).hexdigest()})
            job = proof["supplier"]["job_id"]
            require(plan["desktop"]["archives"][target].get("qualification_job_id", job) == job,
                    "Custody receipt identifies a different supplier job")
            escrow = proof["escrow"]
            inspected = store.inspect_escrow(escrow["id"], expected["supplier_artifact_digest"],
                                             proof["supplier"]["packet_bytes"])
            require(timestamp(inspected["retained_at"]) == timestamp(escrow["retained_at"]),
                    "Original desktop storage generation time changed")
            retained[target] = {"receipt": pointer, "capture_run": capture_run, "packet": inspected,
                                "archive": proof["archive"], "supplier_artifact_id": expected["supplier_artifact_id"]}
        except (KeyError, TypeError, OSError, ValueError, RuntimeError) as error:
            print(f"{target} custody readback unavailable: {type(error).__name__}: {error}", flush=True)
    return retained


def recover(api, store, scope, read_approval, common_approval, folder, *, token=None, publication_approval=None,
            journal=None):
    def approve_read():
        return authorize(*read_approval, stage="publish", expected_scope=scope, now=datetime.now(timezone.utc))

    approved = approve_read()
    selection = read_common_selection(api, store, scope, common_approval)
    common, origin = selection["common"], selection["common_origin"]
    plan = validate_plan(common["release_plan"])
    release_id = scope["release_id"]
    require(plan["release_tag"] == scope["tag"] and common["common_run_id"] == scope["common_run_id"]
            and destination(api, plan) == release_id, "Current GitHub Release does not match custody approval")
    desktop = scope["desktop_receipt"]
    packet, _ = read_desktop_capture(api, store, scope["custody_destination"], desktop)
    raw_packet = canonical(packet)
    packet_digest = hashlib.sha256(raw_packet).hexdigest()

    def read_grant(exact_scope):
        require(approve_read() == approved, "Custody read grant changed during recovery")
        return {"schema": APPROVAL, "scope": exact_scope, "evidence_id": desktop["id"],
                "evidence_sha256": packet_digest, "read_escrow": True, "read_public": False}

    def read_evidence(locator, limit):
        require(locator == desktop["id"] and len(raw_packet) <= limit, "Custody receipt selection changed")
        return raw_packet

    archive, record = restore_original(api, selection, scope["target"], release_id, folder, authorize=read_grant,
                                       read_evidence=read_evidence, read_escrow=store.read_escrow, allow_existing=True)
    common_identity = {"run": origin["run"]["id"], "attempt": origin["run"]["run_attempt"],
                       "artifact_id": origin["artifact"]["id"], "artifact_digest": origin["artifact"]["digest"]}
    url = f"https://github.com/{REPOSITORY}/releases/download/{scope['tag']}/{record['name']}"
    require(destination(api, plan) == release_id, "Current GitHub Release changed after recovery")
    if publication_approval is not None or locate(api, release_id, record, url) is not None:
        result = attach(api, token, plan, archive, record,
                        upload=upload_asset if publication_approval is not None else None,
                        approval=publication_approval, common_identity=common_identity, expected_release_id=release_id,
                        journal=journal)
    else:
        result = {"status": "original-restored-awaiting-publication", "asset": record,
                  "publication_scope": publication_scope(plan, release_id, record, common_identity)}
    return {**result, "tag": plan["release_tag"], "tag_object": plan["tag_object"], "common": common_identity,
            "source_commit": plan["source_commit"], "source_tree": plan["source_tree"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True, type=int)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--target", required=True, choices=("none", *TARGETS))
    parser.add_argument("--destination", required=True)
    parser.add_argument("--output", required=True, type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--summary-plan", action="store_true")
    mode.add_argument("--restore", action="store_true")
    mode.add_argument("--publish", action="store_true")
    args = parser.parse_args()
    bundle = custody_inputs()
    if args.summary_plan:
        require(args.target == "none", "Select all desktop targets for the custody summary scope")
        scope = desktop_report_scope(args.destination, args.tag, args.run, bundle.get("common_receipt"),
                                     desktop_receipts=bundle.get("desktop_receipts"))
        require("desktop_receipts" in scope, "Supply the exact three desktop custody receipts")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(canonical(scope))
        return
    scope = read_scope(bundle, args.destination, args.tag, args.run, args.target)
    evidence = scope
    if args.restore or args.publish:
        token = os.environ["GH_TOKEN"]
        api = GitHub(token)
        review = protected_custody_review(api)
        store = CloudStorageCustody(args.destination, os.environ["CUSTODY_ACCESS_TOKEN"])
        publication = (approval_bytes("PUBLICATION_GRANT"), approval_bytes("PUBLICATION_SIGNATURE")) if args.publish else None
        args.output.parent.mkdir(parents=True, exist_ok=True)
        journal = args.output.with_name("attachment-attempt.json")
        with tempfile.TemporaryDirectory(prefix="little-leaf-custody-restore-") as scratch:
            result = recover(api, store, scope, bundle_approval(bundle, "read"), bundle_approval(bundle, "common"),
                             Path(scratch) / "supplier", token=token, publication_approval=publication,
                             journal=lambda row: write_attachment_journal(journal, {**row, "protected_review": review}))
        evidence = {**result, "protected_review": review, "recovery_scope": scope}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(canonical(evidence))


if __name__ == "__main__":
    main()

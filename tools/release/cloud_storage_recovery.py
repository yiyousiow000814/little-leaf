"""Recover one original desktop archive from approved Cloud Storage generations."""

import argparse
import base64
from datetime import datetime, timezone
import os
from pathlib import Path
import tempfile

from .cloud_storage_custody import CloudStorageCustody, DIGEST, GENERATION, approval_bytes, destination_parts
from .common_tag import consume_desktop_custody_common
from .desktop_retention_evidence import APPROVAL, MAX_RECEIPT, matches, positive, read_object, restore_original
from .firebase_release_gate import REPOSITORY, require
from .github_desktop_assets import TARGETS, attach, destination, locate, publication_scope, upload_asset
from .release_authority import GITHUB_PUBLICATION_WORKFLOW, authorize, canonical, github_publication_review
from .release_metadata import RELEASE
from .unified_plan import validate_plan
from qualification.reuse_main_ci import GitHub


def read_scope(bundle, destination_id, tag, run, target):
    destination_parts(destination_id)
    require(matches(tag, "v" + RELEASE) and positive(run) and target in TARGETS
            and positive(bundle.get("release_id")), "Expected one exact desktop recovery target and Release")
    pointers = {}
    for field in ("common_receipt", "desktop_receipt"):
        pointer = bundle.get(field)
        require(isinstance(pointer, dict) and set(pointer) == {"id", "digest", "bytes"}
                and matches(pointer["digest"], DIGEST)
                and matches(pointer["id"], r"gcs\." + pointer["digest"][7:] + r"\." + GENERATION)
                and positive(pointer["bytes"], MAX_RECEIPT), "Expected an exact retained receipt generation")
        pointers[field] = pointer
    return {"operation": "restore-desktop-custody", "custody_destination": destination_id, "tag": tag,
            "common_run_id": run, "target": target, "release_id": bundle["release_id"], **pointers}


def bundle_approval(bundle, scope):
    grant, signature = (bundle.get(f"{scope}_{kind}") for kind in ("grant", "signature"))
    require(all(isinstance(value, str) and 0 < len(value) <= 65536 for value in (grant, signature)),
            "Expected the distinct signed custody read and common snapshot grants")
    return base64.b64decode(grant, validate=True), base64.b64decode(signature, validate=True)


def recover(api, store, scope, read_approval, common_approval, folder, *, token=None, publication_approval=None):
    def approve_read():
        return authorize(*read_approval, stage="publish", expected_scope=scope, now=datetime.now(timezone.utc))

    approved = approve_read()
    pointer = scope["common_receipt"]
    snapshot_receipt = read_object(store.read_escrow(pointer["id"], pointer["digest"], pointer["bytes"]))
    snapshot_scope = snapshot_receipt["operation"]
    require(snapshot_scope.get("operation") == "retain-desktop-custody-common"
            and snapshot_scope.get("custody_destination") == scope["custody_destination"]
            and snapshot_scope.get("release_tag") == scope["tag"]
            and snapshot_scope.get("common_run_id") == scope["common_run_id"],
            "Common custody receipt differs from the reviewed recovery selection")
    snapshot = store.read_escrow(snapshot_receipt["escrow"]["id"], "sha256:" + snapshot_scope["snapshot_sha256"],
                                 snapshot_receipt["snapshot_bytes"])
    selection = consume_desktop_custody_common(api, snapshot, common_approval)
    common, origin = selection["common"], selection["common_origin"]
    plan = validate_plan(common["release_plan"])
    release_id = scope["release_id"]
    require(plan["release_tag"] == scope["tag"] and common["common_run_id"] == scope["common_run_id"]
            and destination(api, plan) == release_id, "Current GitHub Release does not match custody approval")
    desktop = scope["desktop_receipt"]

    def read_grant(exact_scope):
        require(approve_read() == approved, "Custody read grant changed during recovery")
        return {"schema": APPROVAL, "scope": exact_scope, "evidence_id": desktop["id"],
                "evidence_sha256": desktop["digest"][7:], "read_escrow": True, "read_public": False}

    def read_evidence(locator, limit):
        require(locator == desktop["id"] and desktop["bytes"] <= limit, "Custody receipt selection changed")
        return store.read_escrow(locator, desktop["digest"], desktop["bytes"])

    archive, record = restore_original(api, selection, scope["target"], release_id, folder, authorize=read_grant,
                                       read_evidence=read_evidence, read_escrow=store.read_escrow, allow_existing=True)
    common_identity = {"run": origin["run"]["id"], "attempt": origin["run"]["run_attempt"],
                       "artifact_id": origin["artifact"]["id"], "artifact_digest": origin["artifact"]["digest"]}
    url = f"https://github.com/{REPOSITORY}/releases/download/{scope['tag']}/{record['name']}"
    require(destination(api, plan) == release_id, "Current GitHub Release changed after recovery")
    if publication_approval is not None or locate(api, release_id, record, url) is not None:
        result = attach(api, token, plan, archive, record,
                        upload=upload_asset if publication_approval is not None else None,
                        approval=publication_approval, common_identity=common_identity, expected_release_id=release_id)
    else:
        result = {"status": "original-restored-awaiting-publication", "asset": record,
                  "publication_scope": publication_scope(plan, release_id, record, common_identity)}
    return {**result, "tag": plan["release_tag"], "tag_object": plan["tag_object"], "common": common_identity,
            "source_commit": plan["source_commit"], "source_tree": plan["source_tree"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True, type=int)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--target", required=True, choices=TARGETS)
    parser.add_argument("--destination", required=True)
    parser.add_argument("--output", required=True, type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--restore", action="store_true")
    mode.add_argument("--publish", action="store_true")
    args = parser.parse_args()
    encoded = os.environ.get("CUSTODY_RECOVERY_INPUTS", "")
    require(0 < len(encoded) <= 65536, "Expected bounded custody recovery inputs")
    bundle = read_object(base64.b64decode(encoded, validate=True))
    scope = read_scope(bundle, args.destination, args.tag, args.run, args.target)
    evidence = scope
    if args.restore or args.publish:
        require(os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
                and os.environ.get("GITHUB_RUN_ATTEMPT") == "1"
                and os.environ.get("GITHUB_WORKFLOW_REF") ==
                f"{REPOSITORY}/{GITHUB_PUBLICATION_WORKFLOW}@refs/heads/main",
                "Custody recovery requires a protected exact-main workflow attempt")
        token = os.environ["GH_TOKEN"]
        api = GitHub(token)
        review = github_publication_review(api, int(os.environ["GITHUB_RUN_ID"]), os.environ["GITHUB_SHA"])
        store = CloudStorageCustody(args.destination, os.environ["CUSTODY_ACCESS_TOKEN"])
        publication = (approval_bytes("PUBLICATION_GRANT"), approval_bytes("PUBLICATION_SIGNATURE")) if args.publish else None
        with tempfile.TemporaryDirectory(prefix="little-leaf-custody-restore-") as scratch:
            result = recover(api, store, scope, bundle_approval(bundle, "read"), bundle_approval(bundle, "common"),
                             Path(scratch) / "supplier", token=token, publication_approval=publication)
        evidence = {**result, "protected_review": review, "recovery_scope": scope}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(canonical(evidence))


if __name__ == "__main__":
    main()

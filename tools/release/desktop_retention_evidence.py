"""Capture and recover exact desktop packages through an approved custody store.

Callers supply an independently authenticated common selection and protected
storage adapters. Capture requires its own signed scope. Restoring an archive
does not authorize publication.
"""

import base64
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import re
import tempfile

from .common_tag import WORKFLOW as COMMON_WORKFLOW, consume_desktop_custody_common, prepare_desktop_custody_common
from .desktop_archive import DIGEST, MACOS_TARGET, SHA, TARGETS, verify_receipt
from .firebase_release_event import extract_tree
from .firebase_release_gate import REPOSITORY, require, trusted_run
from .github_desktop_assets import ARCHIVE, RECEIPT, archive_record, asset_name, attach, destination, locate, qualified_archive
from .release_authority import MAX_BYTES, authorize as authorize_signature, canonical, github_publication_review
from .release_metadata import RELEASE
from .unified_plan import tag_object, timestamp, validate_plan

APPROVAL = "little-leaf-desktop-retention-read-only-v1"
EVIDENCE = "little-leaf-desktop-retention-evidence-v1"
MAX_PACKET = 200 * 1024 * 1024
MAX_PUBLIC_ARCHIVE = 1024 ** 3
MAX_RECEIPT = 64 * 1024
LOCATOR = r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}"


def matches(value, regex):
    return isinstance(value, str) and re.fullmatch(regex, value) is not None


def positive(value, limit=None):
    return type(value) is int and value > 0 and (limit is None or value <= limit)


def exact_equal(left, right):
    # JSON distinguishes bool from int; normal Python equality does not.
    return json.dumps(left, sort_keys=True, separators=(",", ":"), allow_nan=False) == json.dumps(
        right, sort_keys=True, separators=(",", ":"), allow_nan=False)


def read_object(raw):
    def unique(items):
        result = {}
        for key, val in items:
            require(key not in result, "Duplicate key in protected retention receipt")
            result[key] = val
        return result

    def invalid(_):
        raise ValueError("Non-finite value in protected retention receipt")

    value = json.loads(raw, object_pairs_hook=unique, parse_constant=invalid)
    require(isinstance(value, dict), "Expected one protected retention receipt object")
    return value


def scope_for(selection, target, release_id):
    require((release_id is None or positive(release_id)) and target in TARGETS,
            "One exact desktop target and optional bound Release ID required")
    common, origin = selection["common"], selection["common_origin"]
    run, artifact = origin["run"], origin["artifact"]
    require(type(common.get("schema_version")) is int and common["schema_version"] == 3,
            "Authenticated unified common selection required")
    plan = validate_plan(common["release_plan"])
    tag = plan["release_tag"]
    require(matches(tag, "v" + RELEASE) and common.get("release_tag") == tag
            and matches(plan.get("source_commit"), SHA) and matches(plan.get("source_tree"), SHA)
            and positive(run.get("id")) and positive(run.get("run_attempt"))
            and positive(artifact.get("id")) and matches(artifact.get("digest"), "sha256:" + DIGEST),
            "Common selection identities are incomplete")
    trusted_run(run, COMMON_WORKFLOW, ("push",))
    require(run.get("head_branch") == tag and run["head_sha"] == plan["source_commit"]
            and run["run_attempt"] == 1 and type(common.get("common_run_id")) is int
            and common["common_run_id"] == run["id"]
            and common.get("source_commit") == plan["source_commit"]
            and common.get("source_tree") == plan["source_tree"]
            and artifact.get("name") == "little-leaf-common-release-" + plan["source_commit"] + "-1"
            and artifact.get("workflow_run", {}).get("id") == run["id"]
            and artifact.get("workflow_run", {}).get("head_sha") == plan["source_commit"],
            "Ordinary PR package or different common tag cannot supply retention evidence")
    timestamp(run["created_at"])
    supplier = plan["desktop"]
    item = supplier["archives"][target]
    scope = {
        "repository": REPOSITORY, "target": target, "release_id": release_id,
        "release_tag": tag, "tag_object": plan["tag_object"], "source_commit": plan["source_commit"],
        "source_tree": plan["source_tree"], "toolchain_sha256": plan["toolchain_sha256"],
        "common_run": run["id"], "common_attempt": run["run_attempt"], "common_created_at": run["created_at"],
        "common_artifact_id": artifact["id"], "common_artifact_digest": artifact["digest"],
        "supplier_run": supplier["run_id"], "supplier_attempt": supplier["attempt"],
        "supplier_artifact_id": item["artifact_id"], "supplier_artifact_digest": item["artifact_digest"],
    }
    return plan, scope


def approve(scope, authorize):
    granted = authorize(dict(scope))
    require(isinstance(granted, dict)
            and set(granted) == {"schema", "scope", "evidence_id", "evidence_sha256", "read_public", "read_escrow"}
            and granted["schema"] == APPROVAL and exact_equal(granted["scope"], scope)
            and matches(granted["evidence_id"], LOCATOR) and matches(granted["evidence_sha256"], DIGEST)
            and type(granted["read_public"]) is bool and type(granted["read_escrow"]) is bool,
            "Authenticated, target-bound read-only retention approval required")
    # Copy the normalized fields, not mutable aliases returned by the authority.
    return {**granted, "scope": dict(scope)}


def evidence_for(raw, scope, grant):
    require(type(raw) is bytes and 0 < len(raw) <= MAX_RECEIPT
            and hashlib.sha256(raw).hexdigest() == grant["evidence_sha256"],
            "Protected retention receipt bytes differ from the approved pin")
    proof = read_object(raw)
    capture_scope = {**scope, "release_id": None}
    private_capture = proof.get("public_asset") is None and exact_equal(proof.get("scope"), capture_scope)
    require(set(proof) == {"schema", "scope", "supplier", "archive", "public_asset", "escrow"}
            and proof["schema"] == EVIDENCE and (exact_equal(proof["scope"], scope) or private_capture),
            "Retention receipt belongs to another common run, supplier, or release target")
    cutoff = timestamp(scope["common_created_at"])
    producer = proof["supplier"]
    require(isinstance(producer, dict) and set(producer) == {
        "job_id", "job_completed_at", "packet_created_at", "packet_expires_at", "packet_bytes"
    } and positive(producer["job_id"]) and positive(producer["packet_bytes"], MAX_PACKET),
            "Exact original desktop qualification job and packet required")
    expires = timestamp(producer["packet_expires_at"])
    created = timestamp(producer["packet_created_at"])
    require(timestamp(producer["job_completed_at"]) <= cutoff and created <= cutoff < expires,
            "Original desktop qualification was not authentic before the tag cutoff")
    archive = proof["archive"]
    require(isinstance(archive, dict) and set(archive) == {"name", "sha256", "bytes", "receipt_sha256"}
            and archive["name"] == asset_name(scope["release_tag"], scope["target"])
            and matches(archive["sha256"], DIGEST) and positive(archive["bytes"], MAX_PUBLIC_ARCHIVE)
            and matches(archive["receipt_sha256"], DIGEST),
            "Unqualified original playable archive or smoke receipt")
    url = f"https://github.com/{REPOSITORY}/releases/download/{scope['release_tag']}/{archive['name']}"
    public = proof["public_asset"]
    require(public is None or (isinstance(public, dict) and set(public) == {"id", "url"}
            and positive(public["id"]) and public["url"] == url),
            "Review evidence lacks the exact public asset ID and URL")
    escrow = proof["escrow"]
    require(escrow is None or (isinstance(escrow, dict) and set(escrow) == {"id", "retained_at"}
            and matches(escrow["id"], LOCATOR) and created <= timestamp(escrow["retained_at"]) < expires),
            "Approval does not bind preserved original bytes before expiry")
    return proof, url


def archive_custody_receipt(receipt, operation, approval, store_original, read_escrow):
    """Preserve the validated receipt alongside the original using the approved scope."""
    authorize_signature(*approval, stage="publish", expected_scope=operation, now=datetime.now(timezone.utc))
    require(0 < len(receipt) <= MAX_RECEIPT, "Custody receipt exceeds its finite budget")
    digest = "sha256:" + hashlib.sha256(receipt).hexdigest()
    stored = store_original(operation["custody_destination"], digest, receipt)
    require(isinstance(stored, dict) and set(stored) == {"id", "retained_at"} and matches(stored["id"], LOCATOR),
            "Custody provider did not confirm the retained evidence")
    require(read_escrow(stored["id"], digest, len(receipt)) == receipt, "Custody receipt failed provider readback")
    return canonical({"receipt": read_object(receipt), "receipt_escrow": stored,
                      "receipt_digest": digest, "receipt_bytes": len(receipt)})


def custody_attestation(approval, review, approved_at, grant_sha):
    return {"approved_at": approved_at.isoformat().replace("+00:00", "Z"), "approval_sha256": grant_sha,
            "protected_review": review, "capture_grant": base64.b64encode(approval[0]).decode("ascii"),
            "capture_signature": base64.b64encode(approval[1]).decode("ascii")}


def verify_custody_capture(api, receipt, operation, job, expires_at):
    from .delivery_summary import exact_job

    reviewed = receipt.get("protected_review")
    require(isinstance(reviewed, dict) and positive(reviewed.get("run_id"))
            and reviewed.get("run_attempt") == 1, "Original custody capture lacks protected review")
    capture_run = api.read(f"actions/runs/{reviewed['run_id']}/attempts/1")
    require(capture_run.get("status") == "completed" and capture_run.get("conclusion") == "success"
            and exact_job(api, capture_run, job) == "success"
            and exact_equal(github_publication_review(api, reviewed["run_id"], capture_run["head_sha"]), reviewed),
            "Original custody capture has no matching protected review")
    approval = [receipt.get(name) for name in ("capture_grant", "capture_signature")]
    require(all(isinstance(value, str) and 0 < len(value) <= 2 * MAX_BYTES for value in approval)
            and matches(receipt.get("approval_sha256"), DIGEST)
            and isinstance(receipt.get("approved_at"), str), "Original custody capture lacks signed approval")
    approved_at = timestamp(receipt["approved_at"])
    require(timestamp(capture_run["created_at"]) <= approved_at <= timestamp(capture_run["updated_at"])
            and approved_at < timestamp(expires_at)
            and authorize_signature(*(base64.b64decode(value, validate=True) for value in approval),
                                    stage="publish", expected_scope=operation, now=approved_at)
            == receipt["approval_sha256"], "Original custody capture lacks its exact signed approval")


def capture_original(api, selection, target, release_id, folder, *, destination_id,
                     approval=None, store_original=None, read_escrow=None, retain_receipt=False, review=None):
    """Copy the already-qualified outer ZIP to an approved immutable store.

    Without approval, return the exact operation for owner review without writing.
    For capture, the caller provides a protected store identity and create-only writer.
    The writer returns the immutable object ID and its provider creation time.
    The returned receipt is usable only after the exact stored bytes read back.
    """
    require(matches(destination_id, LOCATOR), "Expected one reviewed custody destination")
    plan, scope = scope_for(selection, target, release_id)

    def verify_capture_source():
        if release_id is None:
            require(tag_object(api, plan["release_tag"], plan["source_commit"]) == plan["tag_object"],
                    "Approved custody tag object changed")
        else:
            require(destination(api, plan) == release_id, "Approved Release or tag identity changed")

    verify_capture_source()
    captured = {}

    def original(artifact, payload, receipt_path):
        captured.update(artifact=artifact, payload=payload, receipt_sha256=hashlib.sha256(receipt_path.read_bytes()).hexdigest())

    _, record = qualified_archive(api, selection["common"], scope["common_created_at"], target, folder,
                                  original=original)
    artifact = captured["artifact"]
    proof = {
        "schema": EVIDENCE, "scope": scope,
        "supplier": {"job_id": artifact["qualification_job_id"],
                     "job_completed_at": artifact["qualification_completed_at"],
                     "packet_created_at": artifact["created_at"], "packet_expires_at": artifact["expires_at"],
                     "packet_bytes": artifact["size_in_bytes"]},
        "archive": {**{key: record[key] for key in ("name", "sha256", "bytes")},
                    "receipt_sha256": captured["receipt_sha256"]},
        "public_asset": None, "escrow": None,
    }
    def validate(candidate):
        raw = canonical(candidate)
        evidence_for(raw, scope, {"evidence_sha256": hashlib.sha256(raw).hexdigest()})
        return raw

    validate(proof)
    operation = {"operation": "retain-original-desktop-packet", "custody_destination": destination_id,
                 "packet": proof}
    if retain_receipt:
        operation["retain_receipt"] = True
    if approval is None:
        return canonical(operation)
    require(callable(store_original) and callable(read_escrow), "Approved custody writer and reader required")
    require(not retain_receipt or isinstance(review, dict), "Protected review required for durable custody receipt")
    now = datetime.now(timezone.utc)
    require(now < timestamp(artifact["expires_at"]), "Original supplier expired before custody copy")
    grant_sha = authorize_signature(*approval, stage="publish", expected_scope=operation, now=now)
    verify_capture_source()
    stored = store_original(destination_id, scope["supplier_artifact_digest"], captured["payload"])
    proof = {**proof, "escrow": stored}
    validate(proof)
    require(stored is not None, "Custody provider did not confirm an immutable stored object")
    restored = read_escrow(stored["id"], scope["supplier_artifact_digest"], artifact["size_in_bytes"])
    require(type(restored) is bytes and restored == captured["payload"], "Original custody bytes failed provider readback")
    receipt = validate(proof)
    if retain_receipt:
        receipt = canonical({"operation": operation, "packet": proof,
                             **custody_attestation(approval, review, now, grant_sha)})
        return archive_custody_receipt(receipt, operation, approval, store_original, read_escrow)
    return receipt


def capture_common_snapshot(api, run_id, folder, *, destination_id, approval=None,
                            store_original=None, read_escrow=None, retain_receipt=False, expected_tag=None, review=None):
    """Plan or retain the exact, desktop-only snapshot before common expiry."""
    require(matches(destination_id, LOCATOR), "Expected one reviewed custody destination")
    snapshot, scope = prepare_desktop_custody_common(api, run_id, folder)
    require(expected_tag is None or scope["release_tag"] == expected_tag, "Custody snapshot belongs to another tag")
    artifact = read_object(snapshot)["artifact"]
    operation = {**scope, "operation": "retain-desktop-custody-common", "custody_destination": destination_id}
    if retain_receipt:
        operation["retain_receipt"] = True
        operation["supplier_expires_at"] = artifact["expires_at"]
    if approval is None:
        return canonical(operation)
    require(callable(store_original) and callable(read_escrow), "Approved custody writer and reader required")
    require(not retain_receipt or isinstance(review, dict), "Protected review required for durable custody receipt")
    now = datetime.now(timezone.utc)
    expiry = timestamp(artifact["expires_at"])
    require(now < expiry, "Common Actions package expired before snapshot custody")
    grant_sha = authorize_signature(*approval, stage="publish", expected_scope=operation, now=now)
    packet_digest = "sha256:" + scope["snapshot_sha256"]
    stored = store_original(destination_id, packet_digest, snapshot)
    require(isinstance(stored, dict) and set(stored) == {"id", "retained_at"}
            and matches(stored["id"], LOCATOR)
            and timestamp(artifact["created_at"]) <= timestamp(stored["retained_at"]) < expiry,
            "Common snapshot custody record is missing or outside its original retention window")
    require(read_escrow(stored["id"], packet_digest, len(snapshot)) == snapshot,
            "Common snapshot failed provider readback")
    proof = {"operation": operation, "escrow": stored, "snapshot_bytes": len(snapshot)}
    if retain_receipt:
        proof.update(custody_attestation(approval, review, now, grant_sha))
        return archive_custody_receipt(canonical(proof), operation, approval, store_original, read_escrow)
    return canonical(proof)


def extract_packet(payload, proof, scope, result):
    nbytes = proof["supplier"]["packet_bytes"]
    require(type(payload) is bytes and len(payload) == nbytes, "Preserved original packet size differs")
    extract_tree(payload, scope["supplier_artifact_digest"], result)
    require({file.name for file in result.iterdir()} == {ARCHIVE, RECEIPT},
            "Preserved packet inventory differs")
    receipt_path = result / RECEIPT
    require(0 < receipt_path.stat().st_size <= MAX_RECEIPT, "Preserved smoke receipt exceeds its budget")
    raw = receipt_path.read_bytes()
    inner = proof["archive"]
    require(hashlib.sha256(raw).hexdigest() == inner["receipt_sha256"], "Original smoke receipt bytes differ")
    report = read_object(raw)
    archive = result / ARCHIVE
    require(archive.stat().st_size == inner["bytes"] and
            verify_receipt(archive, report, scope["target"], scope["source_commit"], scope["source_tree"],
                           scope["supplier_run"], scope["supplier_attempt"], scope["toolchain_sha256"])
            == inner["sha256"], "Preserved playable archive differs")
    return archive, report


def check_packet(payload, proof, scope, scratch):
    with tempfile.TemporaryDirectory(prefix="desktop-retention-", dir=scratch) as temp:
        extract_packet(payload, proof, scope, Path(temp) / "packet")


def restore_original(api, selection, target, release_id, folder, *, authorize, read_evidence, read_escrow,
                     allow_existing=False):
    """Recover one original archive for the existing signed attachment command."""
    plan, scope = scope_for(selection, target, release_id)
    grant = approve(scope, authorize)
    proof, url = evidence_for(read_evidence(grant["evidence_id"], MAX_RECEIPT), scope, grant)
    escrow = proof["escrow"]
    require(grant["read_escrow"] and escrow is not None, "Original custody recovery is not approved")
    qualification = plan["desktop"]["archives"][target]
    job_id = proof["supplier"]["job_id"]
    require(qualification.get("qualification_job_id", job_id) == job_id,
            "Custody receipt identifies a different supplier job")

    require(destination(api, plan) == release_id, "Approved Release changed before recovery")
    initial_asset_id = locate(api, release_id, proof["archive"], url)
    require(initial_asset_id is None or allow_existing, "Recovery cannot replace an existing asset")

    payload = read_escrow(escrow["id"], scope["supplier_artifact_digest"], proof["supplier"]["packet_bytes"])
    archive, report = extract_packet(payload, proof, scope, folder)
    require(destination(api, plan) == release_id and locate(api, release_id, proof["archive"], url) == initial_asset_id,
            "Approved asset or Release changed during recovery")
    require(exact_equal(approve(scope, authorize), grant), "Custody approval changed during recovery")
    return archive, archive_record(plan["release_tag"], target, archive, report, proof["archive"]["sha256"],
                                   {**qualification, "qualification_job_id": job_id})


def publish_restored(api, selection, target, release_id, folder, *, authorize, read_evidence, read_escrow,
                     token, upload, publication_approval, readback):
    """Run one independently approved upload using bytes from durable custody."""
    archive, record = restore_original(api, selection, target, release_id, folder, authorize=authorize,
                                       read_evidence=read_evidence, read_escrow=read_escrow)
    origin = selection["common_origin"]
    common_identity = {"run": origin["run"]["id"], "attempt": origin["run"]["run_attempt"],
                       "artifact_id": origin["artifact"]["id"], "artifact_digest": origin["artifact"]["digest"]}
    return attach(api, token, selection["common"]["release_plan"], archive, record, upload=upload,
                  approval=publication_approval, common_identity=common_identity, readback=readback)


def publish_from_desktop_custody(api, common_snapshot, common_approval, target, release_id, folder, *,
                                 authorize, read_evidence, read_escrow, token, upload,
                                 publication_approval, readback):
    selection = consume_desktop_custody_common(api, common_snapshot, common_approval)
    return publish_restored(api, selection, target, release_id, folder, authorize=authorize,
                            read_evidence=read_evidence, read_escrow=read_escrow, token=token,
                            upload=upload, publication_approval=publication_approval, readback=readback)


def reconcile_desktop(api, selection, target, release_id, scratch, *,
                      authorize, read_evidence, read_public=None, read_escrow=None):
    """Reconcile only observations, never return upload bytes or authorize repair.

    authorize must fetch current protected authorization for this scope.
    read_evidence and read_escrow are protected storage adapters; read_escrow
    must enforce the size budget before download. read_public is the existing
    exact-size streamed checksum reader (or a separately approved equivalent).
    The common selection is never derived from the release under inspection.
    """
    plan, scope = scope_for(selection, target, release_id)
    grant = approve(scope, authorize)
    proof, url = evidence_for(read_evidence(grant["evidence_id"], MAX_RECEIPT), scope, grant)
    archive = proof["archive"]
    require(destination(api, plan) == release_id, "Approved Release or tag identity changed")
    present = locate(api, release_id, archive, url)
    if present is not None:
        require(grant["read_public"] and callable(read_public) and proof["public_asset"] is not None
                and present == proof["public_asset"]["id"],
                "Existing asset lacks exact approved public readback evidence")
        require(read_public(url, archive["bytes"]) == archive["sha256"],
                "Existing public bytes differ from the original smoke-qualified archive")
        status = ("bytes-match-public-macos-unqualified" if target == MACOS_TARGET
                  else "verified-present-read-only")
    else:
        status = "blocked-original-unavailable"
        if proof["escrow"] is not None and grant["read_escrow"] and callable(read_escrow):
            payload = read_escrow(proof["escrow"]["id"], scope["supplier_artifact_digest"],
                                  proof["supplier"]["packet_bytes"])
            if payload is not None:
                check_packet(payload, proof, scope, scratch)
                status = ("retained-native-macos-qa-only" if target == MACOS_TARGET
                          else "retained-verified-not-uploaded")
    require(destination(api, plan) == release_id and locate(api, release_id, archive, url) == present
            and destination(api, plan) == release_id,
            "Approved Release or asset changed during read-only reconciliation")
    require(exact_equal(approve(scope, authorize), grant), "Read-only retention approval changed during reconciliation")
    return {"status": status, "target": target, "release_id": release_id,
            "verified_asset_id": present if status == "verified-present-read-only" else None,
            "download_url": url if status == "verified-present-read-only" else None,
            "archive_sha256": archive["sha256"], "archive_bytes": archive["bytes"],
            "publication_authorized": False, "supplier_substituted": False}

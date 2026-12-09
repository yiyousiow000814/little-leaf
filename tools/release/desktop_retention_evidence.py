"""Read-only reconciliation for one exact desktop download after retention expires.

No automatic caller, writer, credentials, or authorization issuer. The caller
must supply an independently authenticated common selection (existing consume
or a separately approved archival verifier), plus protected approval and
durable-evidence readers. Arbitrary JSON and its matching digest are not an
approval; this leaf intentionally owns no CLI or production trust adapter.
"""

import hashlib
import json
from pathlib import Path
import re
import tempfile

from .common_tag import WORKFLOW as COMMON_WORKFLOW
from .desktop_archive import DIGEST, MACOS_TARGET, SHA, TARGETS, verify_receipt
from .firebase_release_event import extract_tree
from .firebase_release_gate import REPOSITORY, require, trusted_run
from .github_desktop_assets import ARCHIVE, RECEIPT, asset_name, destination, locate
from .release_metadata import RELEASE
from .unified_plan import timestamp, validate_plan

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
    require(positive(release_id) and target in TARGETS, "One exact desktop target and Release ID required")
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
    require(set(proof) == {"schema", "scope", "supplier", "archive", "public_asset", "escrow"}
            and proof["schema"] == EVIDENCE and exact_equal(proof["scope"], scope),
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


def check_packet(payload, proof, scope, scratch):
    nbytes = proof["supplier"]["packet_bytes"]
    require(type(payload) is bytes and len(payload) == nbytes, "Preserved original packet size differs")
    with tempfile.TemporaryDirectory(prefix="desktop-retention-", dir=scratch) as temp:
        result = Path(temp) / "packet"
        extract_tree(payload, scope["supplier_artifact_digest"], result)
        require({file.name for file in result.iterdir()} == {ARCHIVE, RECEIPT},
                "Preserved packet inventory differs")
        receipt_path = result / RECEIPT
        require(0 < receipt_path.stat().st_size <= MAX_RECEIPT, "Preserved smoke receipt exceeds its budget")
        raw = receipt_path.read_bytes()
        inner = proof["archive"]
        require(0 < len(raw) <= MAX_RECEIPT and hashlib.sha256(raw).hexdigest() == inner["receipt_sha256"],
                "Original smoke receipt bytes differ")
        report = read_object(raw)
        archive = result / ARCHIVE
        require(archive.stat().st_size == inner["bytes"] and
                verify_receipt(archive, report, scope["target"], scope["source_commit"], scope["source_tree"],
                               scope["supplier_run"], scope["supplier_attempt"], scope["toolchain_sha256"])
                == inner["sha256"], "Preserved playable archive differs")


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

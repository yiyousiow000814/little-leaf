"""Verify owner signatures over exact release scopes using reviewed main policy.

Callers must independently derive the expected scope from provider readback
and qualification evidence. Only the authorization envelope is untrusted
input. The allowed-signers policy belongs to the trusted workflow checkout.
"""

import base64
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

from .firebase_release_gate import REPOSITORY, require
from .unified_plan import timestamp

SCHEMA = "little-leaf-release-authorization-v1"
STAGES = {"pre-tag", "publish"}
MAX_BYTES = 64 * 1024
MAX_VALID_SECONDS = 24 * 60 * 60


def tag_scope(receipt):
    plan = receipt["release_plan"]
    qualification = receipt["qualification"]
    return {
        "operation": "create-unified-tag",
        "version": receipt["version"],
        "tag": receipt["release_tag"],
        "source_commit": receipt["source_commit"],
        "source_tree": receipt["source_tree"],
        "channel": plan["channel"],
        "destinations": {
            "web-itch": "siowyiyou/little-leaf:html5",
            "web-firebase": "https://little-leaf-41e5d.firebaseapp.com/",
            **{target: f"github:{REPOSITORY}" for target in plan["desktop"]["archives"]},
        },
        "toolchain_sha256": plan["toolchain_sha256"],
        "desktop": plan["desktop"],
        "web": {key: qualification[key] for key in (
            "qualification_run_id", "qualification_attempt", "artifact_id",
            "artifact_digest", "qualified_manifest_sha256",
        )},
    }


def tag_annotation(raw, signature):
    return SCHEMA + "\n" + "\n".join(base64.b64encode(blob).decode("ascii") for blob in (raw, signature)) + "\n"


def authorize_tag(api, receipt, run):
    """Authenticate the pre-tag grant carried by the immutable annotated tag."""
    plan = receipt["release_plan"]
    tag = api.read("git/tags/" + plan["tag_object"])
    require(tag.get("sha") == plan["tag_object"] and tag.get("tag") == receipt["release_tag"]
            and tag.get("object", {}).get("type") == "commit"
            and tag["object"].get("sha") == receipt["source_commit"],
            "Expected the exact annotated approved release tag")
    message = tag.get("message")
    require(isinstance(message, str) and len(message) <= 4 * MAX_BYTES,
            "Invalid annotated tag approval carrier")
    lines = message.splitlines()
    require(len(lines) == 3 and lines[0] == SCHEMA, "Annotated tag has no pre-tag grant")
    try:
        raw, signature = (base64.b64decode(line, validate=True) for line in lines[1:])
    except ValueError as error:
        raise ValueError("Invalid tag approval encoding") from error
    return authorize(raw, signature, stage="pre-tag", expected_scope=tag_scope(receipt),
                     now=timestamp(run["created_at"]))


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                       allow_nan=False) + "\n").encode("ascii")


def authorize(raw, signature, *, stage, expected_scope, now):
    require(stage in STAGES, "Unknown release authorization stage")
    require(type(raw) is bytes and 0 < len(raw) <= MAX_BYTES
            and type(signature) is bytes and 0 < len(signature) <= MAX_BYTES,
            "Missing or oversized signed release approval")
    envelope = json.loads(raw)
    require(isinstance(envelope, dict) and canonical(envelope) == raw,
            "Approval must be canonical JSON without duplicate fields")
    require(set(envelope) == {"schema", "repository", "stage", "scope", "issued_at", "expires_at"}
            and envelope["schema"] == SCHEMA and envelope["repository"] == REPOSITORY
            and envelope["stage"] == stage and isinstance(expected_scope, dict) and expected_scope
            and canonical(envelope["scope"]) == canonical(expected_scope),
            "Approval differs from the independently observed release scope")
    issued = timestamp(envelope["issued_at"])
    expires = timestamp(envelope["expires_at"])
    require(issued <= now < expires and 0 < (expires - issued).total_seconds() <= MAX_VALID_SECONDS,
            "Release approval is stale, future-dated, or valid for too long")

    # Separate pins let a reviewer authorize tagging without granting writes.
    # Never accept this path, the signer identity or the namespace as inputs.
    policy = Path(__file__).resolve().with_name(f"allowed-signers-{stage}")
    require(policy.is_file() and not policy.is_symlink(),
            "Reviewed release signer policy is unavailable")
    with tempfile.TemporaryDirectory(prefix="little-leaf-approval-") as scratch:
        detached = Path(scratch) / "approval.sig"
        detached.write_bytes(signature)
        result = subprocess.run(
            ["ssh-keygen", "-Y", "verify", "-f", str(policy), "-I", "little-leaf-release",
             "-n", f"little-leaf-{stage}-v1", "-s", str(detached)],
            input=raw, capture_output=True, timeout=10, check=False,
        )
    require(result.returncode == 0, "Release approval signature is invalid or untrusted")
    return hashlib.sha256(raw).hexdigest()

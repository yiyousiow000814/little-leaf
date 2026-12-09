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
GITHUB_PUBLICATION_ENVIRONMENT = "little-leaf-release-publication"
GITHUB_PUBLICATION_WORKFLOW = ".github/workflows/github-release.yml"
FIREBASE_PUBLICATION_WORKFLOW = ".github/workflows/deploy-firebase.yml"
ITCH_PUBLICATION_WORKFLOW = ".github/workflows/release-itch.yml"
MACOS_SIGNING_WORKFLOW = ".github/workflows/qualify-desktop.yml"
MACOS_SIGNING_ENVIRONMENT = "little-leaf-macos-signing"


class MissingEnvironmentApproval(ValueError):
    """Verified workflow and Environment have no matching review history."""


def github_publication_review(api, run_id, head_sha, *, workflow=GITHUB_PUBLICATION_WORKFLOW):
    """Verify an independent Environment approval for this exact first attempt."""
    require(workflow in {GITHUB_PUBLICATION_WORKFLOW, FIREBASE_PUBLICATION_WORKFLOW, ITCH_PUBLICATION_WORKFLOW},
            "Unknown protected publication workflow")
    return _github_environment_review(api, run_id, head_sha, workflow=workflow,
                                      event="workflow_dispatch", environment_name=GITHUB_PUBLICATION_ENVIRONMENT)


def github_macos_signing_review(api, run_id, head_sha):
    """Authenticate the exact first main push under the signing Environment."""
    return _github_environment_review(api, run_id, head_sha, workflow=MACOS_SIGNING_WORKFLOW,
                                      event="push", environment_name=MACOS_SIGNING_ENVIRONMENT)


def configured_reviewers(api, environment_name):
    environment = api.read(f"environments/{environment_name}")
    env_id = environment.get("id")
    require(type(env_id) is int and env_id > 0 and environment.get("name") == environment_name,
            "Reviewed GitHub Environment is unavailable")
    rules = [row for row in environment.get("protection_rules", []) if row.get("type") == "required_reviewers"]
    require(len(rules) == 1 and rules[0].get("prevent_self_review") is True and rules[0].get("reviewers"),
            "GitHub Environment must require an independent review")
    configured = [row.get("reviewer", {}).get("id") for row in rules[0]["reviewers"] if row.get("type") == "User"]
    require(configured and all(type(value) is int and value > 0 for value in configured),
            "The protected Environment must name its authorized individual reviewers")
    return env_id, configured


def _github_environment_review(api, run_id, head_sha, *, workflow, event, environment_name):
    require(type(run_id) is int and run_id > 0, "Expected exact GitHub write run")
    path = f"actions/runs/{run_id}"
    run = api.read(path + "/attempts/1")
    require(run.get("id") == run_id and type(run.get("id")) is int
            and run.get("run_attempt") == 1 and type(run.get("run_attempt")) is int
            and run.get("event") == event and run.get("head_branch") == "main"
            and run.get("path") == workflow and run.get("head_sha") == head_sha
            and run.get("repository", {}).get("full_name") == REPOSITORY
            and run.get("head_repository", {}).get("full_name") == REPOSITORY,
            "GitHub approval belongs to another workflow or source")
    env_id, configured = configured_reviewers(api, environment_name)
    actors = (run.get("actor", {}).get("id"), run.get("triggering_actor", {}).get("id"))
    require(all(type(value) is int and value > 0 for value in actors), "Expected authenticated workflow requesters")
    history = api.read(path + "/approvals")
    relevant = [review for review in history if any(
        env.get("id") == env_id and env.get("name") == environment_name
        for env in review.get("environments", []))]
    if not relevant:
        raise MissingEnvironmentApproval("No protected GitHub approval for the expected Environment")
    require(all(review.get("state") == "approved" for review in relevant),
            "Expected unconflicted protected GitHub approval")
    reviewers = [review.get("user", {}).get("id") for review in relevant]
    require(all(type(value) is int and value in configured and value not in actors for value in reviewers),
            "GitHub operation must be approved by a configured reviewer independent of the requesters")
    return {"run_id": run_id, "run_attempt": 1, "environment_id": env_id,
            "reviewer_ids": sorted(set(reviewers))}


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
    scope, digest = signed_tag_scope(api, receipt["release_plan"]["tag_object"],
                                     receipt["release_tag"], receipt["source_commit"], run)
    require(canonical(scope) == canonical(tag_scope(receipt)),
            "Tag approval differs from the independently observed release scope")
    return digest


def signed_tag_scope(api, object_id, release_tag, source, run):
    """Authenticate the grant before using its supplier identifiers as selectors."""
    tag = api.read("git/tags/" + object_id)
    require(tag.get("sha") == object_id and tag.get("tag") == release_tag
            and tag.get("object", {}).get("type") == "commit"
            and tag["object"].get("sha") == source,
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
    envelope = json.loads(raw)
    scope = envelope.get("scope") if isinstance(envelope, dict) else None
    digest = authorize(raw, signature, stage="pre-tag", expected_scope=scope, now=timestamp(run["created_at"]))
    require(scope.get("operation") == "create-unified-tag" and scope.get("channel") == "stable"
            and scope.get("tag") == release_tag and scope.get("source_commit") == source,
            "Signed grant belongs to another tag, source or operation")
    return scope, digest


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

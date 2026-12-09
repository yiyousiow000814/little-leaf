"""Verify GitHub owner approvals over exact release scopes.

Callers must independently derive the expected scope from provider readback
and qualification evidence. The trusted approval is an immutable GitHub Actions
run record, authenticated separately from the supplied scope and run ID.
"""

import base64
import hashlib
import json
import os
import re

from .firebase_release_gate import REPOSITORY, require
from .unified_plan import timestamp

SCHEMA = "little-leaf-release-authorization-v1"
STAGES = {"pre-tag", "publish"}
MAX_BYTES = 64 * 1024
MAX_VALID_SECONDS = 24 * 60 * 60
GITHUB_PUBLICATION_WORKFLOW = ".github/workflows/github-release.yml"
OWNER_APPROVAL_WORKFLOW = ".github/workflows/release-owner-approval.yml"
APPROVAL_TITLE = "Little Leaf owner approval "
APPROVAL_JOB = "Record owner approval digest"
FIREBASE_PUBLICATION_WORKFLOW = ".github/workflows/deploy-firebase.yml"
ITCH_PUBLICATION_WORKFLOW = ".github/workflows/release-itch.yml"
MACOS_SIGNING_WORKFLOW = ".github/workflows/qualify-desktop.yml"
MACOS_SIGNING_ENVIRONMENT = "little-leaf-macos-signing"


class MissingEnvironmentApproval(ValueError):
    """Verified workflow and Environment have no matching review history."""


def github_publication_review(api, run_id, head_sha, *, workflow=GITHUB_PUBLICATION_WORKFLOW):
    """Authenticate the owner who requested this operation. A grant is also required."""
    require(workflow in {GITHUB_PUBLICATION_WORKFLOW, FIREBASE_PUBLICATION_WORKFLOW, ITCH_PUBLICATION_WORKFLOW},
            "Unknown protected publication workflow")
    run, owner_id = _github_run(api, run_id, workflow=workflow, event="workflow_dispatch", head_sha=head_sha)
    _require_owner_request(run, owner_id)
    return {"run_id": run_id, "run_attempt": 1, "reviewer_ids": [owner_id]}


def github_macos_signing_review(api, run_id, head_sha):
    """Authenticate the exact first main push under the signing Environment."""
    return _github_environment_review(api, run_id, head_sha, workflow=MACOS_SIGNING_WORKFLOW,
                                      event="push", environment_name=MACOS_SIGNING_ENVIRONMENT)


def owner_environment(api, environment_name, owner_id):
    environment = api.read(f"environments/{environment_name}")
    env_id = environment.get("id")
    require(type(env_id) is int and env_id > 0 and environment.get("name") == environment_name,
            "Reviewed GitHub Environment is unavailable")
    rules = [row for row in environment.get("protection_rules", []) if row.get("type") == "required_reviewers"]
    require(len(rules) == 1 and rules[0].get("prevent_self_review") is False,
            "GitHub Environment must require explicit review and let the sole owner review a run they opened")
    reviewers = rules[0].get("reviewers", [])
    require(len(reviewers) == 1 and reviewers[0].get("type") == "User"
            and reviewers[0].get("reviewer", {}).get("id") == owner_id,
            "The protected Environment must name only the repository owner as required reviewer")
    return env_id


def _github_run(api, run_id, *, workflow, event, head_sha=None):
    require(type(run_id) is int and run_id > 0, "Expected exact GitHub write run")
    path = f"actions/runs/{run_id}"
    run = api.read(path + "/attempts/1")
    require(run.get("id") == run_id and type(run.get("id")) is int
            and run.get("run_attempt") == 1 and type(run.get("run_attempt")) is int
            and run.get("event") == event and run.get("head_branch") == "main"
            and run.get("path") == workflow and re.fullmatch(r"[0-9a-f]{40}", run.get("head_sha", ""))
            and (head_sha is None or run["head_sha"] == head_sha)
            and run.get("repository", {}).get("full_name") == REPOSITORY
            and run.get("head_repository", {}).get("full_name") == REPOSITORY,
            "GitHub approval belongs to another workflow or source")
    return run, _owner_id(run)


def _owner_id(run):
    owner = run["repository"].get("owner", {})
    owner_id = owner.get("id")
    require(type(owner_id) is int and owner_id > 0 and owner.get("type") == "User"
            and owner.get("login") == REPOSITORY.split("/")[0], "Expected the authenticated repository owner")
    return owner_id


def _require_owner_request(run, owner_id):
    for field in ("actor", "triggering_actor"):
        actor = run.get(field, {})
        require(actor.get("id") == owner_id and actor.get("type") == "User",
                "GitHub operation requires an authenticated repository owner request")


def _github_environment_review(api, run_id, head_sha, *, workflow, event, environment_name):
    _, owner_id = _github_run(api, run_id, workflow=workflow, event=event, head_sha=head_sha)
    env_id = owner_environment(api, environment_name, owner_id)
    history = api.read(f"actions/runs/{run_id}/approvals")
    relevant = [review for review in history if any(
        env.get("id") == env_id and env.get("name") == environment_name
        for env in review.get("environments", []))]
    if not relevant:
        raise MissingEnvironmentApproval("No protected GitHub approval for the expected Environment")
    require(all(review.get("state") == "approved" for review in relevant),
            "Expected unconflicted protected GitHub approval")
    reviewers = [review.get("user", {}).get("id") for review in relevant]
    require(all(type(value) is int and value == owner_id for value in reviewers),
            "GitHub operation must be explicitly approved by the repository owner")
    return {"run_id": run_id, "run_attempt": 1, "environment_id": env_id, "reviewer_ids": [owner_id]}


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
    _require_owner_request(run, _owner_id(run))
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
    digest = authorize(raw, signature, stage="pre-tag", expected_scope=scope, now=timestamp(run["created_at"]), api=api)
    require(scope.get("operation") == "create-unified-tag" and scope.get("channel") == "stable"
            and scope.get("tag") == release_tag and scope.get("source_commit") == source,
            "Signed grant belongs to another tag, source or operation")
    return scope, digest


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                       allow_nan=False) + "\n").encode("ascii")


def authorize(raw, reference, *, stage, expected_scope, now, api=None):
    require(stage in STAGES, "Unknown release authorization stage")
    require(type(raw) is bytes and 0 < len(raw) <= MAX_BYTES
            and type(reference) is bytes and re.fullmatch(rb"[1-9][0-9]{0,17}", reference),
            "Missing or invalid GitHub approval run reference")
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

    if api is None:
        from qualification.reuse_main_ci import GitHub
        api = GitHub(os.environ.get("GH_TOKEN", ""))
    digest = hashlib.sha256(raw).hexdigest()
    run_id = int(reference)
    run, owner_id = _github_run(api, run_id, workflow=OWNER_APPROVAL_WORKFLOW, event="workflow_dispatch")
    _require_owner_request(run, owner_id)
    require(run.get("display_title") == APPROVAL_TITLE + digest
            and run.get("status") == "completed" and run.get("conclusion") == "success",
            "GitHub approval record is untrusted or conflicts with the requested scope")
    records = api.read(f"actions/runs/{run_id}/attempts/1/jobs")
    jobs = records.get("jobs", [])
    require(records.get("total_count") == 1 and len(jobs) == 1 and jobs[0].get("name") == APPROVAL_JOB
            and jobs[0].get("run_attempt") == 1 and jobs[0].get("run_id") == run_id
            and jobs[0].get("conclusion") == "success",
            "GitHub approval record did not complete its read-only job")
    require(issued <= timestamp(run["created_at"]) <= timestamp(jobs[0]["completed_at"]) <= now,
            "GitHub approval record did not complete within the approved time window")
    return digest

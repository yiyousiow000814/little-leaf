"""Exercise the real release authority from a read-only GitHub job."""

import argparse
import base64
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re

from .desktop_archive import SHA
from .firebase_release_gate import REPOSITORY, require
from .release_authority import (GITHUB_PUBLICATION_WORKFLOW, MAX_BYTES, STAGES,
                                authorize, canonical, github_publication_review)
from .unified_plan import timestamp


def probe_scope(api, source, stage):
    require(stage in STAGES and re.fullmatch(SHA, source), "Expected one authority stage and exact main source")
    commit = api.read(f"git/commits/{source}")
    tree = commit.get("tree", {}).get("sha", "")
    require(commit.get("sha") == source and re.fullmatch(SHA, tree), "Main source or tree differs")
    return {"operation": "verify-release-authority", "stage": stage, "repository": REPOSITORY,
            "source_commit": source, "source_tree": tree}


def reject(api, raw, reference, stage, scope, now, reason):
    try:
        authorize(raw, reference, stage=stage, expected_scope=scope, now=now, api=api)
    except ValueError as error:
        require(reason in str(error), "Authority probe rejected the input for an unexpected reason")
        return
    raise ValueError("Release authority unexpectedly accepted a rejection case")


def probe_unreviewed(api, run, source):
    """The real owner dispatch itself cannot substitute for a separate approval."""
    github_publication_review(api, run, source)
    now = datetime.now(timezone.utc)
    for stage in STAGES:
        reject(api, b"{}", b"", stage, {}, now, "Missing or invalid GitHub approval run reference")
    return {"status": "rejected-without-owner-approval-record", "run_id": run,
            "run_attempt": 1, "source_commit": source}


def probe(api, run, source, stage, raw, reference, *, now):
    review = github_publication_review(api, run, source)
    scope = probe_scope(api, source, stage)
    digest = authorize(raw, reference, stage=stage, expected_scope=scope, now=now, api=api)
    envelope = json.loads(raw)
    other = "publish" if stage == "pre-tag" else "pre-tag"
    wrong_scope = dict(scope, operation="different-release-operation")
    other_source = "b" if source[0] == "a" else "a"
    wrong_source = dict(scope, source_commit=other_source + source[1:])
    changed_payload = canonical(dict(envelope, scope=wrong_scope))
    applicability = "differs from the independently observed release scope"
    cases = {
        "missing-approval": (raw, b"", stage, scope, now, "Missing or invalid"),
        "dispatch-is-not-approval": (raw, str(run).encode("ascii"), stage, scope, now, "another workflow"),
        "wrong-source": (raw, reference, stage, wrong_source, now, applicability),
        "wrong-scope": (raw, reference, stage, wrong_scope, now, applicability),
        "wrong-stage": (raw, reference, other, scope, now, applicability),
        "conflicting-digest": (changed_payload, reference, stage, wrong_scope, now, "conflicts"),
        "at-expiry": (raw, reference, stage, scope, timestamp(envelope["expires_at"]), "stale"),
    }
    for args in cases.values():
        reject(api, *args)
    return {"status": "verified-authority-probe", "scope": scope, "protected_review": review,
            "positive_grant_sha256": digest, "approval_run_id": int(reference), "rejected_cases": list(cases),
            "verified_at": now.isoformat(timespec="seconds").replace("+00:00", "Z")}


def approval_bytes(name):
    value = os.environ.get(name, "")
    require(0 < len(value) <= 2 * MAX_BYTES, "Expected a bounded authority probe input")
    return base64.b64decode(value, validate=True)


def main():
    from qualification.reuse_main_ci import GitHub

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("plan", *sorted(STAGES)))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    require(os.environ.get("GITHUB_REPOSITORY") == REPOSITORY
            and os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
            and os.environ.get("GITHUB_RUN_ATTEMPT") == "1"
            and os.environ.get("GITHUB_WORKFLOW_REF") == f"{REPOSITORY}/{GITHUB_PUBLICATION_WORKFLOW}@refs/heads/main",
            "Authority probe requires the original main dispatch")
    api = GitHub(os.environ["GH_TOKEN"])
    source = os.environ["GITHUB_SHA"]
    run = int(os.environ["GITHUB_RUN_ID"])
    if args.operation == "plan":
        pre_review = probe_unreviewed(api, run, source)
        result = {stage: probe_scope(api, source, stage) for stage in sorted(STAGES)}
        result["pre_review_check"] = pre_review
    else:
        result = probe(api, run, source, args.operation,
                       approval_bytes("PUBLICATION_GRANT"), approval_bytes("PUBLICATION_SIGNATURE"),
                       now=datetime.now(timezone.utc))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(canonical(result))


if __name__ == "__main__":
    main()

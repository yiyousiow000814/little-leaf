"""Plan or create the exact approved annotated tag without replacing any refs."""

import argparse
import base64
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time
from urllib.error import HTTPError

from qualification.reuse_main_ci import GitHub
from .common_tag import git, pre_tag_scope, require_unused_tag
from .desktop_archive import SHA
from .firebase_release_gate import REPOSITORY, require
from .release_authority import (GITHUB_PUBLICATION_WORKFLOW, MAX_BYTES, authorize, canonical,
                                github_publication_review, tag_annotation)
from .release_metadata import NORMAL_RELEASE
from .unified_plan import timestamp

REMOTE = f"https://github.com/{REPOSITORY}.git"


def approved_review(api):
    require(os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
            and os.environ.get("GITHUB_RUN_ATTEMPT") == "1"
            and os.environ.get("GITHUB_WORKFLOW_REF") == f"{REPOSITORY}/{GITHUB_PUBLICATION_WORKFLOW}@refs/heads/main",
            "Tag creation requires an independently reviewed first-attempt main workflow")
    return github_publication_review(api, int(os.environ["GITHUB_RUN_ID"]), os.environ["GITHUB_SHA"])


def read_grant():
    result = []
    for name in ("PRE_TAG_GRANT", "PRE_TAG_SIGNATURE"):
        encoded = os.environ.get(name, "")
        require(0 < len(encoded) <= 2 * MAX_BYTES, "Expected both bounded pre-tag approval files")
        result.append(base64.b64decode(encoded, validate=True))
    return tuple(result)


def planned_scope(api, root, source, tag):
    with tempfile.TemporaryDirectory(prefix="little-leaf-tag-plan-") as temp:
        worktree = Path(temp) / "source"
        git(root, "worktree", "add", "--detach", str(worktree), source)
        try:
            git(worktree, "fetch", "--no-tags", "origin", "main")
            scope = pre_tag_scope(api, worktree, tag)
            require(scope["source_commit"] == source, "The approved source checkout differs")
            return scope
        finally:
            git(root, "worktree", "remove", str(worktree))


def recheck_scope(api, root, scope):
    source, tag = scope["source_commit"], scope["tag"]
    git(root, "fetch", "--no-tags", "origin", "main")
    require(source in git(root, "rev-list", "--first-parent", "FETCH_HEAD").splitlines()
            and api.read(f"git/commits/{source}")["tree"]["sha"] == scope["source_tree"],
            "Approved source is no longer eligible main history")
    desktop, web = scope["desktop"], scope["web"]
    origins = [(web["artifact_id"], web["artifact_digest"], web["qualification_run_id"])]
    origins.extend((item["artifact_id"], item["artifact_digest"], desktop["run_id"])
                   for item in desktop["archives"].values())
    for artifact_id, digest, run_id in origins:
        row = api.read(f"actions/artifacts/{artifact_id}")
        now = datetime.now(timezone.utc)
        require(row.get("id") == artifact_id and row.get("digest") == digest and row.get("expired") is False
                and row.get("workflow_run", {}).get("id") == run_id
                and row["workflow_run"].get("head_sha") == source
                and timestamp(row.get("created_at")) <= now < timestamp(row.get("expires_at")),
                "An approved supplier has expired or its artifact identity changed")
    require_unused_tag(api, tag)


def local_tag_object(root, scope, annotation, now):
    header = (f"object {scope['source_commit']}\ntype commit\ntag {scope['tag']}\n"
              f"tagger Little Leaf Release <release@users.noreply.github.com> {int(now.timestamp())} +0000\n\n")
    result = subprocess.run(["git", "-C", str(root), "mktag"], input=(header + annotation).encode("ascii"),
                            capture_output=True, check=True, timeout=30)
    object_id = result.stdout.decode("ascii").strip()
    require(re.fullmatch(SHA, object_id), "Git did not create the exact annotation object")
    return object_id


def push_ref(root, ref, object_id, app_token):
    require(app_token and re.fullmatch(SHA, object_id)
            and re.fullmatch("refs/tags/v" + NORMAL_RELEASE, ref), "Expected the exact approved tag and App credential")
    auth = base64.b64encode(f"x-access-token:{app_token}".encode()).decode("ascii")
    environment = {key: value for key, value in os.environ.items()
                   if not key.startswith(("GIT_CONFIG_", "GIT_TRACE", "GIT_CURL_VERBOSE"))}
    environment.update(GIT_CONFIG_COUNT="2", GIT_CONFIG_KEY_0=f"http.{REMOTE}.extraheader",
                       GIT_CONFIG_VALUE_0="AUTHORIZATION: basic " + auth, GIT_CONFIG_KEY_1="http.followRedirects",
                       GIT_CONFIG_VALUE_1="false", GIT_TERMINAL_PROMPT="0", LC_ALL="C")
    try:
        result = subprocess.run(["git", "-C", str(root), "push", "--porcelain", "--no-follow-tags",
                                 REMOTE, f"{object_id}:{ref}"], env=environment,
                                capture_output=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired):
        raise RuntimeError("Tag push outcome is uncertain. Inspect the exact remote ref before retrying") from None
    require(result.returncode == 0 and any(line.startswith(b"*\t") and line.endswith(b"\t[new tag]")
                                           for line in result.stdout.splitlines()),
            "GitHub did not confirm a new tag. Inspect the exact remote ref before retrying")


def read_tag(api, tag, object_id):
    for attempt in range(4):
        try:
            return api.read("git/ref/tags/" + tag), api.read("git/tags/" + object_id)
        except HTTPError as error:
            if error.code != 404 or attempt == 3:
                raise
            error.close()
            time.sleep(2 ** attempt)


def create_tag(api, root, scope, grant, review, evidence_path, app_token, *, push=push_ref):
    now = datetime.now(timezone.utc)
    approval_digest = authorize(*grant, stage="pre-tag", expected_scope=scope, now=now)
    annotation = tag_annotation(*grant)
    object_id = local_tag_object(root, scope, annotation, now)
    recheck_scope(api, root, scope)
    require(authorize(*grant, stage="pre-tag", expected_scope=scope, now=datetime.now(timezone.utc)) == approval_digest,
            "Pre-tag grant changed during verification")
    ref = "refs/tags/" + scope["tag"]
    receipt = {"status": "tag-push-outcome-unconfirmed", "tag": scope["tag"], "tag_object": object_id,
               "source_commit": scope["source_commit"], "source_tree": scope["source_tree"],
               "approval_sha256": approval_digest, "scope_sha256": hashlib.sha256(canonical(scope)).hexdigest(),
               "protected_review": review}
    evidence_path.write_bytes(canonical(receipt))
    push(root, ref, object_id, app_token)
    observed, annotated = read_tag(api, scope["tag"], object_id)
    require(observed.get("ref") == ref and observed.get("object", {}).get("sha") == object_id
            and observed["object"].get("type") == "tag" and annotated.get("sha") == object_id
            and annotated.get("tag") == scope["tag"] and annotated.get("message", "").splitlines() == annotation.splitlines()
            and annotated.get("object", {}).get("type") == "commit"
            and annotated["object"].get("sha") == scope["source_commit"],
            "Published tag does not match its approved annotation and source")
    evidence_path.write_bytes(canonical({**receipt, "status": "tag-created-and-read-back"}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("plan", "validate", "create"))
    parser.add_argument("--tag", required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    require(re.fullmatch("v" + NORMAL_RELEASE, args.tag) and re.fullmatch(SHA, args.source),
            "Expected an explicitly proposed stable tag and full source SHA")
    root = Path(__file__).resolve().parents[2]
    api = GitHub(os.environ["GH_TOKEN"])
    if args.operation == "create":
        review = approved_review(api)
        scope = json.loads((args.output / "scope.json").read_bytes())
        require(scope.get("tag") == args.tag and scope.get("source_commit") == args.source,
                "Prepared tag scope belongs to another source or request")
        app_token = os.environ.get("TAG_APP_TOKEN", "")
        require(app_token and app_token != os.environ["GH_TOKEN"], "Expected the separate tag GitHub App credential")
        create_tag(api, root, scope, read_grant(), review, args.output / "tag.json", app_token)
    else:
        if args.operation == "validate":
            approved_review(api)
        scope = planned_scope(api, root, args.source, args.tag)
        if args.operation == "validate":
            authorize(*read_grant(), stage="pre-tag", expected_scope=scope, now=datetime.now(timezone.utc))
        args.output.mkdir(parents=True)
        (args.output / "scope.json").write_bytes(canonical(scope))


if __name__ == "__main__":
    main()

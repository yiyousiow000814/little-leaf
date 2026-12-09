"""Plan or create the source Release for one qualified unified tag."""

import argparse
import base64
from datetime import datetime, timezone
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
from urllib.error import HTTPError

from .common_tag import consume
from .firebase_release_gate import REPOSITORY, require
from .github_desktop_assets import TARGETS, qualified_archive, require_public_target
from .publication_journal import write_receipt
from .release_authority import MAX_BYTES, authorize, canonical, github_publication_review, tag_scope
from .unified_plan import tag_object, validate_plan


def prepare_source_release(api, selection, notes, *, create=None, approval=None, journal=None):
    common = selection["common"]
    require(common.get("schema_version") == 3, "Unified source Release requires the authenticated common plan")
    plan = validate_plan(common["release_plan"])
    tag, source = plan["release_tag"], plan["source_commit"]
    origin = selection["common_origin"]
    require(type(notes) is bytes and 0 < len(notes) <= 256 * 1024, "Expected bounded rendered release notes")
    title = f"Little Leaf {tag}"
    notes_text = notes.decode("utf-8")

    def existing():
        try:
            row = api.read(f"releases/tags/{tag}")
        except HTTPError as error:
            if error.code == 404:
                error.close()
                return None
            raise
        require(type(row.get("id")) is int and row["id"] > 0
                and row.get("tag_name") == tag and row.get("draft") is False and row.get("prerelease") is False
                and row.get("name") == title and isinstance(row.get("body"), str)
                and row["body"].rstrip("\n") == notes_text.rstrip("\n"),
                "Existing source Release differs; preserve it and inspect before retrying")
        return row["id"]

    def baseline():
        require(tag_object(api, tag, source) == plan["tag_object"], "Approved source tag changed")
        latest = api.read("releases/latest")
        require(type(latest.get("id")) is int and latest["id"] > 0 and isinstance(latest.get("tag_name"), str)
                and latest.get("draft") is False and latest.get("prerelease") is False,
                "Expected an independently established stable Latest")
        return {"id": latest["id"], "tag": latest["tag_name"]}

    latest = baseline()
    release_id = existing()
    if release_id is not None:
        require(baseline() == latest and existing() == release_id, "Existing source Release changed during readback")
        return {"status": "verified-existing", "tag": tag, "release_id": release_id, "expected_latest": latest}

    scope = {"operation": "create-unified-github-source-release", "tag": tag,
             "tag_object": plan["tag_object"], "source_commit": source, "source_tree": plan["source_tree"],
             "channel": plan["channel"], "common_run": origin["run"]["id"],
             "common_artifact_id": origin["artifact"]["id"], "common_artifact_digest": origin["artifact"]["digest"],
             "title": title, "notes_sha256": hashlib.sha256(notes).hexdigest(),
             "expected_release_id": None, "expected_latest": latest, "make_latest": False}
    if create is None:
        return {"status": "inspected-no-publication-approval", "publication_scope": scope}

    require(approval is not None, "Signed source Release approval required")
    approval_digest = authorize(*approval, stage="publish", expected_scope=scope, now=datetime.now(timezone.utc))
    require(journal is not None, "Source Release creation requires an operation receipt")
    require(baseline() == latest and existing() is None, "Approved GitHub Release baseline changed before creation")
    receipt = {"status": "source-create-outcome-unconfirmed", "tag": tag,
               "publication_scope": scope, "publication_approval_sha256": approval_digest}
    journal(receipt)
    confirmed = True
    try:
        create(tag, source, title, notes)
    except (subprocess.SubprocessError, OSError):
        confirmed = False
    release_id = existing()
    require(release_id is not None and baseline() == latest and existing() == release_id,
            "Source Release outcome is uncertain; inspect before retrying")
    return {**receipt, "status": "verified-created" if confirmed else "verified-after-uncertain-create",
            "release_id": release_id, "original_create_confirmed": confirmed}


def review_packages(api, selection, folder):
    """Read the original packages for the existing source publication review."""
    common = selection["common"]
    plan = validate_plan(common["release_plan"])
    approval = tag_scope(common)
    origin = selection["common_origin"]
    cutoff = origin["run"]["created_at"]
    packages = {}
    for target in TARGETS:
        _, record = qualified_archive(api, common, cutoff, target, folder / target)
        require_public_target(target, record)
        packages[target] = record
    require(tag_object(api, plan["release_tag"], plan["source_commit"]) == plan["tag_object"],
            "Approved tag changed during package review")
    return {
        "tag": plan["release_tag"], "tag_object": plan["tag_object"], "source_commit": plan["source_commit"],
        "source_tree": plan["source_tree"], "channel": plan["channel"], "destinations": approval["destinations"],
        "desktop": packages, "desktop_supplier": plan["desktop"],
        "web": {"supplier": approval["web"], "common_manifest_sha256": common["web_manifest_sha256"],
                "common_run": origin["run"]["id"], "common_attempt": origin["run"]["run_attempt"],
                "common_artifact_id": origin["artifact"]["id"], "common_artifact_digest": origin["artifact"]["digest"],
                "destination_revision": "requires-separate-firebase-and-itch-provider-plans"},
    }


def main():
    from qualification.reuse_main_ci import GitHub

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=int, required=True)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--tag-object", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    require(os.environ.get("GITHUB_WORKFLOW_REF")
            == f"{REPOSITORY}/.github/workflows/github-release.yml@refs/heads/main"
            and os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
            and os.environ.get("GITHUB_RUN_ATTEMPT") == "1",
            "Unified source Release requires the reviewed main workflow")

    def create_core(tag, source, title, notes):
        with tempfile.TemporaryDirectory(prefix="little-leaf-source-notes-") as directory:
            file = Path(directory) / "notes.md"
            file.write_bytes(notes)
            subprocess.run(["gh", "release", "create", tag, "--repo", REPOSITORY, "--verify-tag",
                            "--target", source, "--latest=false", "--title", title, "--notes-file", str(file)],
                           check=True, timeout=120)

    def approval_bytes(name):
        encoded = os.environ.get(name, "")
        require(0 < len(encoded) <= 2 * MAX_BYTES, "Missing or oversized source Release grant")
        return base64.b64decode(encoded, validate=True)

    api = GitHub(os.environ["GH_TOKEN"])
    review = github_publication_review(api, int(os.environ["GITHUB_RUN_ID"]), os.environ["GITHUB_SHA"]) if args.write else None

    def save(result):
        if review is not None:
            result = {**result, "protected_review": review}
        write_receipt(args.output, canonical(result))

    with tempfile.TemporaryDirectory(prefix="little-leaf-source-") as directory:
        root = Path(directory)
        selection = consume(api, args.run, root / "common")
        common = selection["common"]
        require(common["release_tag"] == args.tag and common["source_commit"] == args.source
                and common["release_plan"].get("tag_object") == args.tag_object,
                "Rendered notes identify another common qualification")
        packages = None if args.write else review_packages(api, selection, root / "desktop")
        result = prepare_source_release(
            api, selection, base64.b64decode(os.environ["NOTES_BASE64"], validate=True),
            create=create_core if args.write else None,
            approval=(approval_bytes("PUBLICATION_GRANT"), approval_bytes("PUBLICATION_SIGNATURE"))
            if args.write else None, journal=save if args.write else None)
        if packages is not None:
            result["qualified_packages"] = packages
    save(result)


if __name__ == "__main__":
    main()

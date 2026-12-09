"""Prepare or approve GitHub Latest for one fully verified stable release."""

import argparse
import base64
from datetime import datetime, timezone
import hashlib
import os
from pathlib import Path
import re
import subprocess

from qualification.reuse_main_ci import GitHub
from .desktop_archive import SHA, TARGETS
from .desktop_retention_evidence import MAX_RECEIPT, read_object
from .firebase_release_gate import REPOSITORY, require
from .firebase_release_event import peel
from .github_desktop_assets import CHECKSUMS, MANIFEST
from .publication_journal import write_receipt
from .release_authority import (GITHUB_PUBLICATION_WORKFLOW, MAX_BYTES, authorize, canonical,
                                github_publication_review)
from .release_metadata import NORMAL_RELEASE, release_key

OPERATION = "promote-verified-unified-github-latest"
WEB_TARGETS = {"web-firebase", "web-itch"}
DOWNLOADS = {*TARGETS, MANIFEST, CHECKSUMS}


def latest_baseline(api):
    row = api.read("releases/latest")
    version = row.get("tag_name")
    require(type(row.get("id")) is int and row["id"] > 0 and isinstance(version, str)
            and re.fullmatch("v" + NORMAL_RELEASE, version)
            and row.get("draft") is False and row.get("prerelease") is False,
            "Expected an exact current stable GitHub Latest")
    object_id = api.read("git/ref/tags/" + version)["object"]["sha"]
    source = peel(api, version)
    require(re.fullmatch(SHA, object_id) and re.fullmatch(SHA, source)
            and api.read("git/ref/tags/" + version)["object"]["sha"] == object_id,
            "Current Latest tag identity is unavailable")
    return {"id": row["id"], "tag": version, "tag_object": object_id, "source_commit": source}


def candidate_release(api, plan):
    from .github_desktop_assets import destination

    release_id = destination(api, plan)
    row = api.read(f"releases/{release_id}")
    require(row.get("id") == release_id and row.get("tag_name") == plan["release_tag"]
            and row.get("draft") is False and row.get("prerelease") is False
            and isinstance(row.get("body"), str) and isinstance(row.get("name"), str),
            "Expected the exact existing public stable release metadata")
    return {"id": release_id, "title": row["name"], "notes_sha256": hashlib.sha256(row["body"].encode()).hexdigest()}


def plan_promotion(api, common, desktop, web, desktop_runtime, safari, custody):
    """Bind the five fresh delivery observations to an exact Latest operation."""
    from .delivery_summary import complete_custody, identity, matches, native_acceptance_matches, positive_id, web_runtime_matches
    from .safari_acceptance import DEVICES

    plan = common["release_plan"]
    release = candidate_release(api, plan)
    latest = latest_baseline(api)
    tag = plan["release_tag"]
    require(latest["id"] == release["id"] or release_key(tag[1:]) > release_key(latest["tag"][1:]),
            "The candidate release does not advance the current Latest")
    require(api.read(f"compare/{latest['source_commit']}...{plan['source_commit']}").get("status") in ("ahead", "identical"),
            "The candidate source precedes or conflicts with the current Latest")
    require(set(desktop) == DOWNLOADS
            and all(matches(row, {"release_id": release["id"], "action": "verified-present"}) for row in desktop.values()),
            "Verified desktop downloads differ from the selected release")
    require(set(web) == WEB_TARGETS
            and all(matches(row, dict(identity(common), target=target, status="current-verified"))
                    and positive_id(row.get("original_publication_run")) for target, row in web.items()),
            "Expected verified observations for both current Web destinations")
    require(all(native_acceptance_matches(common, target, desktop[target], desktop_runtime.get(target))
                for target in TARGETS)
            and all(web_runtime_matches(common, target, web[target], safari) for target in WEB_TARGETS),
            "Current runtime acceptance is required for all five destinations")
    require(complete_custody(custody),
            "Original custody evidence is required for Web and all three desktop packages")
    assets = {name: {key: desktop[name][key] for key in ("name", "url", "existing_asset_id", "sha256", "bytes")}
              for name in (*TARGETS, MANIFEST, CHECKSUMS)}
    hosted = {target: {key: row[key] for key in ("url", "selected_entry", "fixed_entry", "provider_revision",
                                                "served_assets_sha256", "qualification_run", "qualification_attempt",
                                                "qualification_artifact", "qualification_digest", "manifest_sha256",
                                                "publication_run", "publication_attempt", "original_publication_run",
                                                "current_readback_basis")}
              for target, row in web.items()}
    for target, row in hosted.items():
        row["entry_observations"] = {row[key]: web[target]["served_assets"][row[key]]
                                     for key in ("selected_entry", "fixed_entry")}
    devices = {f"{target}/{device}": safari[(target, device)]["run"] for target in hosted for device in DEVICES}
    return dict(identity(common), operation=OPERATION, channel=plan["channel"], repository=REPOSITORY,
                release=release, expected_latest=latest, desktop=assets, web=hosted,
                native_acceptance={target: desktop_runtime[target]["runtime_run"] for target in TARGETS},
                safari_acceptance=devices, custody=custody)


def recheck_candidate(api, scope):
    from .github_desktop_assets import locate

    plan = {"release_tag": scope["tag"], "source_commit": scope["source_commit"], "tag_object": scope["tag_object"]}
    release = scope["release"]
    require(candidate_release(api, plan) == release
            and all(locate(api, release["id"], row, row["url"]) == row["existing_asset_id"]
                    for row in scope["desktop"].values()),
            "Release identity, notes or desktop assets changed during promotion")


def recheck_web_publications(api, scope):
    from .delivery_summary import matches, positive_id, require_latest_web_publication
    from .unified_plan import timestamp

    run_id = scope["common_run"]
    require(positive_id(run_id), "Expected the exact original common run")
    run = api.read(f"actions/runs/{run_id}/attempts/1")
    require(matches(run, {"id": run_id, "run_attempt": 1, "head_sha": scope["source_commit"]}),
            "Latest scope belongs to another common run")
    cutoff = run["created_at"]
    timestamp(cutoff)
    for target, row in sorted(scope["web"].items()):
        require_latest_web_publication(api, target, row, cutoff, row["original_publication_run"])


def recheck_web_delivery(scope, *, hosting, itch_status):
    from .fixed_entry_evidence import MAX_FILE, _public_open, _verify_payload
    from .release_metadata import fixed_itch_path
    from .verify_web_destination import FIREBASE, revisit_provider, selected_itch_entry

    require(hosting is not None and itch_status is not None, "Latest requires both current Web provider readers")
    fixed = FIREBASE.rstrip("/") + fixed_itch_path(scope["tag"], scope["source_commit"])
    selected_itch = selected_itch_entry()
    for target, selected in (("web-firebase", FIREBASE), ("web-itch", selected_itch)):
        row = scope["web"][target]
        require(row.get("fixed_entry") == fixed and row.get("selected_entry") == selected,
                f"Current public entry changed for {target}")
        entries = row["entry_observations"]
        require(set(entries) == {selected, fixed}, f"Expected exact approved public entries for {target}")
        for url, record in entries.items():
            require(type(record.get("size")) is int and 0 < record["size"] <= MAX_FILE
                    and isinstance(record.get("sha256"), str) and re.fullmatch(r"[0-9a-f]{64}", record["sha256"])
                    and isinstance(record.get("headers"), dict), "Expected the approved entry fingerprint and headers")
            _verify_payload(_public_open, url, record)
    for target, row in sorted(scope["web"].items()):
        require(revisit_provider(target, row, hosting=hosting, itch_status=itch_status) == row["provider_revision"],
                f"Current provider revision changed for {target}")
    require(selected_itch_entry() == selected_itch, "Current public itch entry changed during final readback")


def promote(api, scope, approval, review, evidence, *, update, hosting=None, itch_status=None):
    from .delivery_summary import complete_custody
    from .safari_acceptance import DEVICES

    require(scope.get("operation") == OPERATION and scope.get("repository") == REPOSITORY
            and scope.get("channel") == "stable" and set(scope.get("desktop", {})) == DOWNLOADS
            and set(scope.get("web", {})) == WEB_TARGETS and set(scope.get("native_acceptance", {})) == set(TARGETS)
            and set(scope.get("safari_acceptance", {})) == {f"{target}/{device}" for target in WEB_TARGETS
                                                          for device in DEVICES},
            "Expected the verified stable Latest scope for all five destinations")
    require(complete_custody(scope.get("custody", {})),
            "Expected the reviewed custody evidence before Latest promotion")
    recheck_candidate(api, scope)
    latest = latest_baseline(api)
    expected = scope["expected_latest"]
    require(latest == expected, "GitHub Latest changed since the approved observation")
    new_latest = {"id": scope["release"]["id"], "tag": scope["tag"], "tag_object": scope["tag_object"],
                  "source_commit": scope["source_commit"]}
    if latest == new_latest:
        result = {"status": "already-latest", "scope": scope, "protected_review": review}
        write_receipt(evidence, canonical(result))
        return result
    require(release_key(scope["tag"][1:]) > release_key(latest["tag"][1:]),
            "Latest cannot move to an earlier stable release")
    approved = authorize(*approval, stage="publish", expected_scope=scope, now=datetime.now(timezone.utc))
    recheck_web_delivery(scope, hosting=hosting, itch_status=itch_status)
    recheck_web_publications(api, scope)
    require(latest_baseline(api) == expected, "GitHub Latest changed before the update")
    require(authorize(*approval, stage="publish", expected_scope=scope, now=datetime.now(timezone.utc)) == approved,
            "Latest approval changed during final readback")
    receipt = {"status": "latest-update-outcome-unconfirmed", "scope": scope, "protected_review": review,
               "approval_sha256": approved}
    write_receipt(evidence, canonical(receipt))
    update(new_latest["id"])
    require(latest_baseline(api) == new_latest, "GitHub Latest update did not read back as the approved release")
    recheck_candidate(api, scope)
    receipt["status"] = "latest-updated-and-verified"
    write_receipt(evidence, canonical(receipt))
    return receipt


def update_release(release_id):
    require(type(release_id) is int and release_id > 0, "Expected an exact GitHub release ID")
    subprocess.run(["gh", "api", "--method", "PATCH", f"repos/{REPOSITORY}/releases/{release_id}",
                    "--raw-field", "make_latest=true", "--silent"], timeout=60, check=True)


def main():
    from .deploy_firebase_hosting import Transport
    from .publish_itch import TARGET, butler

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scope", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    require(os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch" and os.environ.get("GITHUB_RUN_ATTEMPT") == "1"
            and os.environ.get("GITHUB_WORKFLOW_REF") == f"{REPOSITORY}/{GITHUB_PUBLICATION_WORKFLOW}@refs/heads/main",
            "Latest promotion requires the protected first attempt on main")
    api = GitHub(os.environ["GH_TOKEN"])
    review = github_publication_review(api, int(os.environ["GITHUB_RUN_ID"]), os.environ["GITHUB_SHA"])
    require(0 < args.scope.stat().st_size <= MAX_RECEIPT, "Expected the freshly verified Latest scope")
    scope = read_object(args.scope.read_bytes())
    approval = []
    for name in ("PUBLICATION_GRANT", "PUBLICATION_SIGNATURE"):
        encoded = os.environ.get(name, "")
        require(0 < len(encoded) <= 2 * MAX_BYTES, "Expected both signed Latest approval files")
        approval.append(base64.b64decode(encoded, validate=True))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    token = os.environ.get("FIREBASE_HOSTING_READ_TOKEN")
    hosting = Transport(token, read_only=True) if token else None
    itch_status = (lambda: butler("status", TARGET)) if os.environ.get("BUTLER_API_KEY") else None
    promote(api, scope, approval, review, args.output, update=update_release,
            hosting=hosting, itch_status=itch_status)


if __name__ == "__main__":
    main()

"""Deliver the original owner-tag Web packet through Hosting, then itch."""

import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
from subprocess import SubprocessError
import tempfile
import time
from urllib.parse import urlencode

from qualification.artifacts import sha256
from qualification.reuse_main_ci import GitHub, download_release_artifact
from .common_firebase import consume_qualified, current_marker, embedded_path, forward
from .deploy_firebase_hosting import HostingHTTPError, Transport, active_files, deploy, release_head
from .firebase_release_event import artifact_for, extract_tree
from .firebase_release_gate import REPOSITORY, require
from .publication_journal import UnknownDelivery, write_receipt
from .publish_itch import TARGET, butler, channel, check_common_previous, upload_build, verify_qualified_wrapper
from .unified_plan import tag_object

WORKFLOW = ".github/workflows/deploy-firebase.yml"
TARGETS = ("web-firebase", "web-itch")
JOURNALS = {"web-firebase": "deployment.json", "web-itch": "itch.json"}


def record(path, value):
    write_receipt(path, (json.dumps(value, indent=2, sort_keys=True) + "\n").encode())


def verify_tag(api, common):
    require(tag_object(api, common["release_tag"], common["source_commit"]) == common["release_plan"]["tag_object"],
            "Original release tag object changed")


def prior_journal(api, origin, target, run_id):
    """Select the previous request for this immutable packet, even if it failed."""
    supplier = origin["run"]
    query = urlencode({"branch": "main", "created": ">=" + supplier["created_at"]})
    prefix = f"Little Leaf Web {supplier['id']} "
    runs = api.pages(f"actions/workflows/deploy-firebase.yml/runs?{query}", "workflow_runs")
    candidates = [r for r in runs if r["id"] < run_id and r.get("path") == WORKFLOW
                  and r.get("display_title") in {prefix + "all", prefix + target}
                  and r.get("event") in {"workflow_run", "workflow_dispatch"}
                  and r.get("head_repository", {}).get("full_name") == REPOSITORY]
    for prior in sorted(candidates, key=lambda row: row["id"], reverse=True):
        try:
            require(prior.get("status") == "completed" and prior.get("run_attempt") == 1,
                    "Previous Web request is still pending or was rerun")
            artifact = artifact_for(api, prior, f"little-leaf-web-delivery-{prior['id']}")
            with tempfile.TemporaryDirectory(prefix="little-leaf-web-history-") as scratch:
                folder = Path(scratch) / "receipt"
                extract_tree(download_release_artifact(api, artifact), artifact["digest"], folder)
                journal = folder / JOURNALS[target]
                if journal.is_file():
                    receipt = json.loads(journal.read_bytes())
                    if receipt.get("status") != "validated":
                        return receipt
        except (OSError, ValueError) as error:
            raise UnknownDelivery("Previous delivery receipt is unavailable; inspect the provider before retrying") from error
    return None


def firebase(api, folder, manifest, origin, common, hosting, output, run_id):
    marker = json.loads((folder / "public/hosting-release.json").read_bytes())
    baseline = current_marker()
    forward(baseline, marker, api)
    finalized = None
    if marker != baseline:
        prior = prior_journal(api, origin, "web-firebase", run_id)
        if prior and prior.get("status") == "finalized-not-released":
            finalized = prior
        elif prior and prior.get("rollback_status") != "previous-version-restored":
            raise UnknownDelivery("Previous Hosting write may have landed; inspect its version before retrying")
    path = output / JOURNALS["web-firebase"]
    try:
        receipt = deploy(folder, manifest["source_commit"], sha256(folder / "firebase-variant-manifest.json"),
                         path, hosting, staging_origin=dict(origin, live_baseline=baseline),
                         tag_delivery=True, finalized=finalized, verify_tag=lambda: verify_tag(api, common))
    except (OSError, ValueError, RuntimeError) as error:
        uncertain = path.is_file() and json.loads(path.read_bytes()).get("status") == "release-outcome-pending"
        rejected = isinstance(error, HostingHTTPError) and 400 <= error.status < 500
        if uncertain and not rejected:
            raise UnknownDelivery("Hosting deployment lacks a confirmed result; inspect before retrying") from error
        raise
    return {"status": "accepted", "hosting_release": receipt["hosting_release"],
            "hosting_version": receipt["hosting_version"], "url": receipt["hosting_url"]}


def hosting_dependency(folder, manifest, common, hosting, firebase_result):
    """Confirm itch has a deployed, version-bound entry using the Hosting API."""
    head = release_head(hosting)
    if not head:
        return None
    if firebase_result.get("status") == "accepted" and head == {
            "release": firebase_result["hosting_release"], "version": firebase_result["hosting_version"]}:
        return head
    prefix = embedded_path(common)
    members = manifest["common_tag_reuse"]["same_page"]["embedded_sha256"]
    expected = {prefix + name: hashlib.sha256(gzip.compress(
        (folder / "public" / prefix.strip("/") / name).read_bytes(), mtime=0)).hexdigest() for name in members}
    active = active_files(hosting, head["version"])
    if {path: digest for path, digest in active.items() if path.startswith(prefix)} != expected:
        return None
    return head


def itch(api, folder, manifest, origin, common, hosting, output, run_id, firebase_result):
    if not os.environ.get("BUTLER_API_KEY"):
        return {"status": "skipped", "reason": "The existing Butler credential is unavailable"}
    web = folder / "itch-wrapper"
    verify_qualified_wrapper(web, folder, origin, common["release_tag"], common["source_commit"])
    version = common["version"]
    prior = prior_journal(api, origin, "web-itch", run_id)
    if prior:
        if (prior.get("state") == "accepted" and prior.get("tag") == common["release_tag"]
                and prior.get("source_commit") == common["source_commit"]):
            return {"status": "accepted", "build_id": prior["itch_build_id"]}
        raise UnknownDelivery("Previous itch upload may have landed; inspect its channel before retrying")
    fixed = hosting_dependency(folder, manifest, common, hosting, firebase_result)
    if fixed is None:
        return {"status": "skipped", "reason": "The required version-bound Hosting entry is unavailable"}
    status = butler("status", TARGET)
    existing = channel(status)
    head = existing.get("head") or {}
    pending = existing.get("pending") or {}
    receipt = {"tag": common["release_tag"], "source_commit": manifest["source_commit"],
               "expected_itch": {"upload_id": existing["uploadId"]}, "version": version,
               "hosting_revision": fixed}
    path = output / JOURNALS["web-itch"]
    if any(str(build.get("userVersion") or "").removeprefix("v") == version for build in (head, pending)):
        raise UnknownDelivery("The current itch version lacks a receipt for this qualified packet")
    if pending:
        return {"status": "skipped", "reason": "The itch channel has an existing pending build"}
    check_common_previous(status, version, common["source_commit"])
    verify_tag(api, common)
    require(release_head(hosting) == fixed and channel(butler("status", TARGET)) == existing,
            "The Hosting revision or itch channel changed before upload")
    record(path, dict(receipt, state="upload-outcome-unconfirmed"))
    try:
        build_id = upload_build(web, version)
    except (OSError, ValueError, RuntimeError, SubprocessError) as error:
        raise UnknownDelivery("Butler did not confirm the upload; inspect its channel before retrying") from error
    receipt.update(state="accepted", itch_build_id=build_id)
    record(path, receipt)
    return {"status": "accepted", "build_id": receipt["itch_build_id"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=int, required=True)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--target", choices=("all", *TARGETS), default="all")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    event = os.environ.get("GITHUB_EVENT_NAME")
    require(os.environ.get("GITHUB_WORKFLOW_REF") == f"{REPOSITORY}/{WORKFLOW}@refs/heads/main"
            and os.environ.get("GITHUB_RUN_ATTEMPT") == "1"
            and (event == "workflow_run" and args.target == "all" or event == "workflow_dispatch"
                 and args.target in TARGETS and os.environ.get("GITHUB_ACTOR") == REPOSITORY.split("/")[0]),
            "Expected the original tag chain or one owner-requested retry")
    if event == "workflow_run":
        trigger = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_bytes())["workflow_run"]
        require(trigger["id"] == args.run, "The event must select the original qualification run")
    api = GitHub(os.environ["GH_TOKEN"])
    token = os.environ.get("FIREBASE_HOSTING_ACCESS_TOKEN")
    hosting = Transport(token, deadline=time.monotonic() + 840) if token else None
    args.output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="little-leaf-web-release-") as root:
        folder = Path(root) / "variant"
        manifest, origin = consume_qualified(api, args.run, folder)
        common = manifest["common_tag_reuse"]["common"]
        require(common["schema_version"] == 3 and common["release_tag"] == args.tag
                and origin["run"]["run_attempt"] == 1, "Expected the original owner-tag packet and exact version")
        run_id = int(os.environ["GITHUB_RUN_ID"])
        outcomes = {}
        evidence = {"tag": args.tag, "source_commit": common["source_commit"],
                    "tag_object": common["release_plan"]["tag_object"], "common_run": common["common_run_id"],
                    "channel": common["release_plan"]["channel"],
                    "common_created_at": manifest["common_tag_reuse"]["common_origin"]["run"]["created_at"],
                    "qualification_run": args.run, "targets": outcomes}
        for target in TARGETS:
            if args.target not in {"all", target}:
                continue
            if hosting is None:
                outcomes[target] = {"status": "skipped", "reason": "The existing Hosting credential is unavailable"}
            else:
                try:
                    inputs = (api, folder, manifest, origin, common, hosting, args.output, run_id)
                    if target == "web-firebase":
                        outcomes[target] = firebase(*inputs)
                    else:
                        outcomes[target] = itch(*inputs, outcomes.get("web-firebase", {}))
                except UnknownDelivery as error:
                    outcomes[target] = {"status": "unknown", "reason": str(error)}
                except SubprocessError:
                    outcomes[target] = {"status": "failed", "reason": "A local delivery command failed"}
                except (OSError, ValueError, RuntimeError) as error:
                    outcomes[target] = {"status": "failed", "reason": str(error)}
            record(args.output / "web.json", evidence)


if __name__ == "__main__":
    main()

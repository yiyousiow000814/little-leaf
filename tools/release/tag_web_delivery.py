"""Deliver the original owner-tag Web packet through Hosting, then itch."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time
from urllib.parse import urlencode

from qualification.artifacts import sha256
from qualification.reuse_main_ci import GitHub, download_release_artifact
from .common_firebase import consume_qualified, current_marker, forward
from .deploy_firebase_hosting import Transport, deploy, live_smoke, release_head
from .firebase_release_event import artifact_for, extract_tree
from .firebase_release_gate import REPOSITORY, require
from .fixed_entry_evidence import prepare_qualified_fixed_entry
from .publication_journal import write_receipt
from .publish_itch import TARGET, accepted_processing, butler, channel, check_common_previous, push_build, verify_qualified_wrapper
from .unified_plan import tag_object
from .verify_web_destination import observe_public_entries, provider_revision, selected_itch_entry

WORKFLOW = ".github/workflows/deploy-firebase.yml"
TARGETS = ("web-firebase", "web-itch")
JOURNALS = {"web-firebase": "deployment.json", "web-itch": "itch.json"}


def record(path, value):
    write_receipt(path, (json.dumps(value, indent=2, sort_keys=True) + "\n").encode())


def verify_tag(api, common):
    require(tag_object(api, common["release_tag"], common["source_commit"]) == common["release_plan"]["tag_object"],
            "Original release tag object changed")


def readback(target, receipt, folder, common, hosting):
    options = {"hosting": hosting, "itch_status": lambda: butler("status", TARGET)}
    revision = provider_revision(target, receipt, **options)
    observed = observe_public_entries(target, folder, common)
    require(provider_revision(target, receipt, **options) == revision,
            "Provider selection changed during public readback")
    runtime = {"status": "unverified"}
    if os.environ.get("PLAYWRIGHT_MODULE"):
        try:
            test = subprocess.run(["node", "tools/qualification/web_release_runtime.cjs"],
                                  input=json.dumps({"target": target, "entry": observed["selected_entry"]}),
                                  capture_output=True, text=True, timeout=360, check=True)
            runtime = json.loads(test.stdout)
        except (OSError, ValueError, subprocess.SubprocessError):
            runtime = {"status": "failed"}
    require(provider_revision(target, receipt, **options) == revision,
            "The provider selection changed during hosted acceptance")
    complete = runtime.get("cold_reopen") == "passed" and runtime.get("synthetic_local_save") == "passed"
    return {"status": "runtime-accepted" if complete else "publicly-verified", "provider_revision": revision, **observed,
            "runtime": runtime, "qualification_runtime": "passed",
            "physical_safari": {"iphone": "unverified", "ipad": "unverified"}}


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
            raise ValueError("Previous delivery receipt is unavailable. Current provider bytes can be verified, but retrying a write is unsafe") from error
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
        require(not prior or finalized is not None or prior.get("rollback_status") == "previous-version-restored",
                "Previous Hosting write may have landed. Inspect its version and receipt before another write")
    path = output / JOURNALS["web-firebase"]
    receipt = deploy(folder, manifest["source_commit"], sha256(folder / "firebase-variant-manifest.json"),
                     path, hosting, lambda candidate: live_smoke(candidate, deadline=hosting.deadline),
                     staging_origin=dict(origin, live_baseline=baseline), tag_delivery=True, finalized=finalized,
                     verify_tag=lambda: verify_tag(api, common))
    return readback("web-firebase", receipt, folder, common, hosting)


def itch(api, folder, manifest, origin, common, hosting, output, run_id):
    require(os.environ.get("BUTLER_API_KEY"), "The existing Butler credential is unavailable")
    web = folder / "itch-wrapper"
    verify_qualified_wrapper(web, folder, origin, common["release_tag"], common["source_commit"])
    _, fixed = prepare_qualified_fixed_entry(api, origin["run"]["id"], folder, hosting, selected_origin=origin)
    version = common["version"]
    status = butler("status", TARGET)
    existing = channel(status)
    head = existing.get("head") or {}
    pending = existing.get("pending") or {}
    receipt = {"tag": common["release_tag"], "source_commit": manifest["source_commit"],
               "expected_itch": {"upload_id": existing["uploadId"]}, "version": version,
               "fixed_entry": fixed["entry"], "hosting_revision": fixed["expected_hosting"]}
    path = output / JOURNALS["web-itch"]
    processing = next((accepted for build in (pending, head)
                       if (accepted := accepted_processing(status, build.get("id"), version))), None)
    if processing:
        receipt.update(state="accepted-processing", itch_build_id=processing["build_id"])
    elif head.get("userVersion") == version and head.get("state") == "completed" and not pending:
        receipt.update(state="completed", itch_build_id=head["id"])
    else:
        check_common_previous(status, version, common["source_commit"])
        prior = prior_journal(api, origin, "web-itch", run_id)
        require(not prior, "Previous itch upload may have landed. Inspect its channel and receipt before another upload")
        before = selected_itch_entry()
        verify_tag(api, common)
        require(release_head(hosting) == fixed["expected_hosting"]
                and channel(butler("status", TARGET)) == existing and selected_itch_entry() == before,
                "The tag, Hosting fixed entry, or itch selection changed before upload")
        record(path, dict(receipt, state="upload-outcome-unconfirmed"))
        receipt.update(push_build(web, version, on_accepted=lambda build_id: record(
            path, dict(receipt, state="upload-outcome-unconfirmed", itch_build_id=build_id))))
    record(path, receipt)
    if receipt["state"] == "accepted-processing":
        return {"status": "processing", "build_id": receipt["itch_build_id"]}
    return readback("web-itch", receipt, folder, common, hosting)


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
    hosting = Transport(os.environ["FIREBASE_HOSTING_ACCESS_TOKEN"], deadline=time.monotonic() + 840)
    args.output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="little-leaf-web-release-") as root:
        folder = Path(root) / "variant"
        manifest, origin = consume_qualified(api, args.run, folder)
        common = manifest["common_tag_reuse"]["common"]
        require(common["schema_version"] == 3 and common["release_tag"] == args.tag
                and origin["run"]["run_attempt"] == 1, "Expected the original owner-tag packet and exact version")
        run_id = int(os.environ["GITHUB_RUN_ID"])
        outcomes = {}
        for target, publish in zip(TARGETS, (firebase, itch), strict=True):
            if args.target not in {"all", target}:
                continue
            try:
                outcomes[target] = publish(api, folder, manifest, origin, common, hosting, args.output, run_id)
                verify_tag(api, common)
            except (OSError, ValueError, RuntimeError) as error:
                outcomes[target] = {"status": "failed", "reason": str(error)}
        record(args.output / "web.json", {"tag": args.tag, "source_commit": common["source_commit"],
               "tag_object": common["release_plan"]["tag_object"], "common_run": common["common_run_id"],
               "qualification_run": args.run, "targets": outcomes})


if __name__ == "__main__":
    main()

"""Inspect retained desktop bytes or execute one signed attachment operation."""

import argparse
from contextlib import nullcontext
import base64
from datetime import datetime, timezone
import hashlib
import http.client
import json
import os
from pathlib import Path
import tempfile
import time
from urllib.parse import urlencode
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from .common_tag import consume
from .desktop_archive import MACOS_DEVELOPER_ID, MACOS_TARGET, TARGETS, TOOLCHAIN_FILES, digest, toolchain_digest, verify_receipt
from .firebase_release_event import extract_tree
from .firebase_release_gate import REPOSITORY, require
from .release_authority import MAX_BYTES, authorize, github_publication_review
from .unified_plan import desktop_artifact, desktop_run, tag_object, validate_plan

ARCHIVE = "desktop.zip"
RECEIPT = "receipt.json"
MANIFEST = "little-leaf-downloads.json"
CHECKSUMS = "SHA256SUMS.txt"
ARCHIVE_EVIDENCE = ("target", "name", "sha256", "bytes", "qualification", "runtime", "inventory")
SIGNING_EVIDENCE = ("signing", "notarization", "local_gatekeeper", "developer_team_id", "notary_submission_id",
                    "notary_submission_sha256", "notary_log_sha256", "protected_signing_review")
DOWNLOAD_EVIDENCE = (*ARCHIVE_EVIDENCE, *SIGNING_EVIDENCE, "status", "asset_id", "release_id", "url")


def asset_name(tag, target):
    return f"little-leaf-{tag}-{target}.zip"


def qualified_archive(api, common, cutoff, target, folder, *, original=None):
    plan = validate_plan(common["release_plan"])
    source, tree = plan["source_commit"], plan["source_tree"]
    records = plan["desktop"]
    run_id, attempt = records["run_id"], records["attempt"]
    path, run = desktop_run(api, run_id, attempt, source)
    selected = records["archives"][target]
    artifact = desktop_artifact(api, path, run, target, cutoff)
    current = api.read(f"actions/artifacts/{artifact['id']}")
    require(artifact["id"] == selected["artifact_id"] and artifact["digest"] == selected["artifact_digest"]
            and selected.get("qualification_job_id", artifact["qualification_job_id"]) == artifact["qualification_job_id"]
            and all(current.get(key) == artifact.get(key) for key in (
                "id", "name", "digest", "expired", "created_at", "expires_at", "size_in_bytes", "workflow_run")),
            "Original desktop artifact ID or digest changed")
    size = artifact["size_in_bytes"]
    require(type(size) is int and 0 < size <= 200 * 1024 * 1024, "Desktop packet exceeds its finite budget")
    payload = api.read(f"actions/artifacts/{artifact['id']}/zip", binary=True, artifact_bytes=size)
    require(len(payload) == size, "Desktop packet size differs")
    extract_tree(payload, artifact["digest"], folder)
    require({path.name for path in folder.iterdir()} == {ARCHIVE, RECEIPT}, "Unexpected desktop packet inventory")
    archive = folder / ARCHIVE
    receipt = json.loads((folder / RECEIPT).read_bytes())
    if artifact.get("macos_signing_review") is not None or receipt.get("signing") == MACOS_DEVELOPER_ID:
        require(artifact.get("macos_signing_review") is not None and receipt.get("signing") == MACOS_DEVELOPER_ID
                and receipt.get("protected_signing_review") == artifact["macos_signing_review"],
                "macOS archive does not carry the protected Developer ID signing review")
    locks = [api.read(f"contents/{path}?ref={source}") for path in TOOLCHAIN_FILES]
    require(all(lock.get("encoding") == "base64" for lock in locks)
            and toolchain_digest(*(base64.b64decode(lock["content"]) for lock in locks)) == plan["toolchain_sha256"],
            "Desktop toolchain differs from tagged source")
    archive_sha = verify_receipt(archive, receipt, target, source, tree, run_id, attempt, plan["toolchain_sha256"])
    if original is not None:
        original(artifact, payload, folder / RECEIPT)
    return archive, archive_record(plan["release_tag"], target, archive, receipt, archive_sha,
                                   {**selected, "qualification_job_id": artifact["qualification_job_id"]})


def archive_record(tag, target, archive, receipt, archive_sha, qualification):
    return {"target": target, "name": asset_name(tag, target),
                     "sha256": archive_sha, "bytes": archive.stat().st_size,
                     "qualification": qualification,
                     "runtime": {key: receipt[key] for key in (
                         "profile", "startup", "cold_reopen", "rendered_frames", "notice_count")},
                     "inventory": receipt["inventory"],
                     **{key: receipt[key] for key in SIGNING_EVIDENCE if key in receipt}}


def public_digest(url, size, *, output=None):
    request = Request(url, headers={"Cache-Control": "no-cache"})
    with urlopen(request, timeout=60) as stream, (output.open("xb") if output else nullcontext()) as archive:
        checksum = hashlib.sha256()
        left = size
        while left:
            block = stream.read(min(left, 1048576))
            require(block, "Public asset ended early")
            checksum.update(block)
            if archive is not None:
                archive.write(block)
            left -= len(block)
        require(not stream.read(1), "Public asset exceeds the qualified size")
    return checksum.hexdigest()


def upload_asset(token, release_id, name, file):
    # GitHub rejects duplicate asset names. Use one POST with no redirect or retry.
    connection = http.client.HTTPSConnection("uploads.github.com", timeout=120)
    try:
        path = f"/repos/{REPOSITORY}/releases/{release_id}/assets?" + urlencode({"name": name})
        with file.open("rb") as stream:
            connection.request("POST", path, body=stream, headers={
                "Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
                "Content-Type": "application/octet-stream", "Content-Length": str(file.stat().st_size),
                "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "LittleLeaf-Release",
            })
            response = connection.getresponse()
            require(response.status == 201, f"Asset upload returned HTTP {response.status}; inspect the Release")
            return json.loads(response.read(1024 * 1024))
    finally:
        connection.close()


def destination(api, plan):
    tag = plan["release_tag"]
    require(tag_object(api, tag, plan["source_commit"]) == plan["tag_object"], "Approved tag object differs")
    release = api.read(f"releases/tags/{tag}")
    require(type(release.get("id")) is int and release["id"] > 0 and release.get("tag_name") == tag
            and release.get("draft") is False and release.get("prerelease") is False,
            "Expected an existing stable GitHub Release for the immutable tag")
    return release["id"]


def matching_asset(asset, record, url):
    return (type(asset.get("id")) is int and asset["id"] > 0 and asset.get("state") == "uploaded"
            and asset.get("name") == record["name"] and asset.get("size") == record["bytes"]
            and asset.get("digest") == "sha256:" + record["sha256"] and asset.get("browser_download_url") == url)


def locate(api, release_id, record, url):
    assets = []
    for page in range(1, 11):
        rows = api.read(f"releases/{release_id}/assets?per_page=100&page={page}")
        assets.extend(asset for asset in rows if asset.get("name") == record["name"])
        if len(rows) < 100:
            break
    else:
        raise ValueError("Release asset inventory exceeds its pagination budget")
    if not assets:
        return None
    require(len(assets) == 1 and matching_asset(assets[0], record, url),
            "Existing asset has conflicting or unverifiable bytes; inspect the Release")
    return assets[0]["id"]


def public_mac_qualified(record):
    return (record.get("target") == MACOS_TARGET and record.get("signing") == MACOS_DEVELOPER_ID
            and record.get("notarization") == "accepted and stapled" and record.get("local_gatekeeper") == "passed"
            and all(record.get(key) for key in ("developer_team_id", "notary_submission_id",
                                               "notary_submission_sha256", "notary_log_sha256")))


def require_public_target(target, record=None):
    require(target != MACOS_TARGET or public_mac_qualified(record or {}),
            "Public macOS qualification requires the final signed and notarized archive")


def require_public_aggregate(verified):
    require_public_target(MACOS_TARGET, verified.get(MACOS_TARGET))
    require(all(verified.get(target, {}).get("status") == "verified"
                and verified[target].get("target") == target for target in TARGETS),
            "Manifest requires independent readback of all three exact downloads")


def publication_scope(plan, release_id, record, common_identity):
    return {
        "operation": "attach-github-release-asset",
        "channel": plan["channel"],
        "release_id": release_id,
        "tag": plan["release_tag"],
        "tag_object": plan["tag_object"],
        "source_commit": plan["source_commit"],
        "source_tree": plan["source_tree"],
        "toolchain_sha256": plan["toolchain_sha256"],
        "common": common_identity,
        "desktop": plan["desktop"],
        "asset": record,
        "expected_asset_id": None,
    }


def attach(api, token, plan, file, record, *, upload=None, approval=None, common_identity=None, verified_downloads=None,
           readback=public_digest, expected_release_id=None, journal=None):
    name = record["name"]
    require_public_target(record.get("target"), record)
    if name == asset_name(plan["release_tag"], MACOS_TARGET):
        require_public_target(MACOS_TARGET, record)
    if name in (MANIFEST, CHECKSUMS):
        expected = manifest_files(plan, verified_downloads or {})[name]
        require(len(expected) == record["bytes"] and hashlib.sha256(expected).hexdigest() == record["sha256"],
                "Aggregate bytes must describe exactly the independently verified downloads")
    release_id = destination(api, plan)
    require(expected_release_id is None or release_id == expected_release_id, "Approved GitHub Release changed before attachment")
    url = f"https://github.com/{REPOSITORY}/releases/download/{plan['release_tag']}/{record['name']}"
    original = locate(api, release_id, record, url)
    if original is None:
        require(upload is not None and token and destination(api, plan) == release_id,
                "Explicit approved writer or Release identity missing")
        require(digest(file) == record["sha256"] and file.stat().st_size == record["bytes"],
                "Retained bytes changed before upload")
        require(approval is not None, "Signed asset publication approval required")
        scope = publication_scope(plan, release_id, record, common_identity)
        approval_sha = authorize(*approval, stage="publish", expected_scope=scope,
                                 now=datetime.now(timezone.utc))
        if name in (MANIFEST, CHECKSUMS):
            prefix = f"https://github.com/{REPOSITORY}/releases/download/{plan['release_tag']}/"
            require(all(item["release_id"] == release_id and item["url"] == prefix + item["name"]
                        and locate(api, release_id, item, item["url"]) == item["asset_id"]
                        for item in (verified_downloads[target] for target in TARGETS)),
                    "Verified desktop assets changed before manifest upload")
        require(destination(api, plan) == release_id and locate(api, release_id, record, url) is None,
                "Approved destination changed before upload; inspect the Release")
        if journal is not None:
            journal({"status": "authorized-outcome-unconfirmed", "scope": scope,
                     "publication_approval_sha256": approval_sha})
        response = upload(token, release_id, record["name"], file)
        require(matching_asset(response, record, url), "Upload outcome uncertain; inspect existing asset")
        asset_id = response["id"]
        if journal is not None:
            journal({"status": "uploaded-awaiting-verification", "scope": scope,
                     "publication_approval_sha256": approval_sha, "accepted_asset_id": asset_id})
    else:
        asset_id = original
        approval_sha = None
    require(destination(api, plan) == release_id and locate(api, release_id, record, url) == asset_id
            and readback(url, record["bytes"]) == record["sha256"]
            and destination(api, plan) == release_id and locate(api, release_id, record, url) == asset_id,
            "The published download failed exact readback; inspect existing asset")
    evidence = dict(record, status="verified", asset_id=asset_id, release_id=release_id, url=url,
                    action="same-bytes" if original is not None else "uploaded")
    if approval_sha is not None:
        evidence["publication_approval_sha256"] = approval_sha
    return evidence


def manifest_files(plan, verified):
    require_public_aggregate(verified)
    downloads = [{key: verified[target][key] for key in DOWNLOAD_EVIDENCE if key in verified[target]}
                 for target in TARGETS]
    payload = {
        "schema": "little-leaf-download-manifest-v1", "release_tag": plan["release_tag"],
        "tag_object": plan["tag_object"], "source_commit": plan["source_commit"], "source_tree": plan["source_tree"],
        "supplier_run": plan["desktop"]["run_id"], "supplier_attempt": plan["desktop"]["attempt"],
        "downloads": downloads,
    }
    return {
        MANIFEST: (json.dumps(payload, indent=2, sort_keys=True) + "\n").encode("utf-8"),
        CHECKSUMS: "".join(f"{row['sha256']}  {row['name']}\n" for row in downloads).encode("utf-8"),
    }


def delivery(api, common, cutoff, targets, folder, token, *, publish_manifest=False, manifest_only=False):
    plan = validate_plan(common["release_plan"])
    outcomes = {}
    for target in targets:
        try:
            archive, record = qualified_archive(api, common, cutoff, target, folder / target)
            outcomes[target] = attach(api, None if manifest_only else token, plan, archive, record)
        except (OSError, ValueError, RuntimeError, http.client.HTTPException) as error:
            outcomes[target] = {"status": "failed", "error_type": type(error).__name__}
            print(f"{target}: {type(error).__name__}: {error}", flush=True)
    if publish_manifest and all(outcomes.get(target, {}).get("status") == "verified" for target in TARGETS):
        for name, data in manifest_files(plan, outcomes).items():
            try:
                file = folder / name
                file.write_bytes(data)
                outcomes[name] = attach(api, token, plan, file, {
                    "name": name, "sha256": digest(file), "bytes": file.stat().st_size,
                }, verified_downloads=outcomes)
            except (OSError, ValueError, RuntimeError, http.client.HTTPException) as error:
                outcomes[name] = {"status": "failed", "error_type": type(error).__name__}
                print(f"{name}: {type(error).__name__}: {error}", flush=True)
    return outcomes


def scope(event_name, github_ref, attempt, event, run_id, target, expected_tag):
    require(github_ref == "refs/heads/main" and attempt == "1",
            "Desktop inspection requires the exact reviewed main workflow, attempt 1")
    if event_name == "workflow_run":
        entry = event.get("workflow_run") or {}
        require(entry.get("event") == "push" and entry.get("conclusion") == "success"
                and entry.get("id") == run_id and entry.get("head_branch") == expected_tag
                and target == "all", "Automatic inspection must use the original successful tag run")
        return "stable-tag-inspection", TARGETS
    require(event_name == "workflow_dispatch" and target in (*TARGETS, "manifest"),
            "Desktop recovery requires exactly one reviewed target")
    entry = event.get("inputs") or {}
    require(entry.get("tag") == expected_tag and entry.get("desktop_run_id") == str(run_id)
            and entry.get("desktop_target") == target, "Retry inputs differ from the requested selection")
    return ("manifest-retry", TARGETS) if target == "manifest" else ("target-retry", (target,))


def canonical_plan(plan):
    return (json.dumps(plan, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                       allow_nan=False) + "\n").encode("utf-8")


def write_attachment_journal(path, row):
    pending = path.with_suffix(".tmp")
    try:
        pending.write_bytes(canonical_plan(row))
        pending.replace(path)
    finally:
        pending.unlink(missing_ok=True)


def inspect_delivery(api, selection, scope_name, targets, expected_tag, folder, *, readback=public_digest,
                     write_inputs=None):
    common = selection["common"]
    origin = selection["common_origin"]
    run, common_artifact = origin["run"], origin["artifact"]
    require(common["schema_version"] == 3, "Desktop inspection requires the unified tag plan")
    plan = validate_plan(common["release_plan"])
    require(common["release_tag"] == expected_tag == plan["release_tag"],
            "Requested tag differs from the authenticated common tag")
    targets = tuple(targets)
    require((scope_name in ("stable-tag-inspection", "manifest-retry") and targets == tuple(TARGETS))
            or (scope_name == "target-retry" and len(targets) == 1 and targets[0] in TARGETS),
            "Unknown desktop inspection scope")
    release_id = destination(api, plan)
    prefix = f"https://github.com/{REPOSITORY}/releases/download/{expected_tag}/"
    archives, verified, retained = [], {}, []
    common_identity = {"run": run["id"], "attempt": run["run_attempt"],
                       "artifact_id": common_artifact["id"], "artifact_digest": common_artifact["digest"]}

    def observe(record):
        url = prefix + record["name"]
        asset_id = locate(api, release_id, record, url)
        if asset_id is not None:
            require(readback(url, record["bytes"]) == record["sha256"],
                    "Existing public asset does not match qualified bytes")
        retained.append((record, url, asset_id))
        return url, asset_id

    for target in targets:
        archive, record = qualified_archive(api, common, run["created_at"], target, folder / target)
        url, asset_id = observe(record)
        if target == MACOS_TARGET and not public_mac_qualified(record):
            require(scope_name != "manifest-retry",
                    "Manifest retry requires public macOS qualification, not native QA")
            archives.append(dict(record, url=None, existing_asset_id=asset_id,
                                 action="blocked-public-macos-qualification"))
            continue
        require(scope_name != "manifest-retry" or asset_id is not None,
                "Manifest retry requires every exact public desktop archive")
        archives.append(dict(record, url=url, existing_asset_id=asset_id,
                             action="verified-present" if asset_id is not None else "proposed-attach"))
        if write_inputs is not None:
            write_inputs[target] = (archive, record)
        if asset_id is None:
            archives[-1]["publication_scope"] = publication_scope(plan, release_id, record, common_identity)
        if asset_id is not None:
            verified[target] = dict(record, status="verified", url=url,
                                    release_id=release_id, asset_id=asset_id)

    manifest = {"status": "not-in-scope", "files": []}
    if scope_name != "target-retry":
        if len(verified) != len(TARGETS):
            manifest["status"] = "pending-verified-desktop-ids"
        else:
            manifest["status"] = "inspected"
            for name, data in manifest_files(plan, verified).items():
                record = {"name": name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
                url, asset_id = observe(record)
                manifest["files"].append(dict(record, url=url, existing_asset_id=asset_id,
                                              action="verified-present" if asset_id is not None else "proposed-attach"))
                if write_inputs is not None and scope_name == "manifest-retry":
                    path = folder / name
                    path.write_bytes(data)
                    write_inputs[name] = (path, record)
                if asset_id is None:
                    manifest["files"][-1]["publication_scope"] = publication_scope(plan, release_id, record, common_identity)
            if write_inputs is not None and scope_name == "manifest-retry":
                write_inputs["verified_downloads"] = verified
    require(destination(api, plan) == release_id and
            all(locate(api, release_id, record, url) == asset_id for record, url, asset_id in retained)
            and destination(api, plan) == release_id, "Release selection changed during inspection")
    return {
        "schema": "little-leaf-desktop-inspection-v1",
        "status": "inspected-no-publication-approval",
        "repository": REPOSITORY, "scope": scope_name, "targets": list(targets),
        "release_id": release_id, "release_tag": expected_tag, "tag_object": plan["tag_object"],
        "source_commit": plan["source_commit"], "source_tree": plan["source_tree"],
        "toolchain_sha256": plan["toolchain_sha256"],
        "common_run": run["id"], "common_attempt": run["run_attempt"],
        "common_artifact_id": common_artifact["id"], "common_artifact_digest": common_artifact["digest"],
        "supplier_run": plan["desktop"]["run_id"], "supplier_attempt": plan["desktop"]["attempt"],
        "archives": archives, "manifest": manifest,
    }


def main():
    from qualification.reuse_main_ci import GitHub

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=int, required=True)
    parser.add_argument("--target", choices=(*TARGETS, "all", "manifest"), required=True)
    parser.add_argument("--expected-tag", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--approval", type=Path)
    parser.add_argument("--signature", type=Path)
    parser.add_argument("--manifest-file", choices=(MANIFEST, CHECKSUMS))
    args = parser.parse_args()
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_bytes())
    scope_name, targets = scope(os.environ["GITHUB_EVENT_NAME"], os.environ["GITHUB_REF"],
                               os.environ["GITHUB_RUN_ATTEMPT"], event, args.run,
                               args.target, args.expected_tag)
    writing = args.approval is not None or args.signature is not None
    if writing:
        require(args.approval and args.signature
                and ((scope_name == "target-retry" and args.manifest_file is None)
                     or (scope_name == "manifest-retry" and args.manifest_file is not None))
                and os.environ.get("GITHUB_WORKFLOW_REF")
                == f"{REPOSITORY}/.github/workflows/github-release.yml@refs/heads/main",
                "One exact write requires the reviewed main Release workflow and both signed approval files")
    else:
        require(args.manifest_file is None, "Manifest file selection is only for a signed operation")
    api = GitHub(os.environ["GH_TOKEN"])
    with tempfile.TemporaryDirectory() as scratch:
        folder = Path(scratch)
        selection = consume(api, args.run, folder / "common")
        if scope_name == "stable-tag-inspection":
            # The source Release runs independently. Retry only exact absence.
            for attempt in range(13):
                try:
                    destination(api, selection["common"]["release_plan"])
                    break
                except HTTPError as error:
                    if error.code != 404 or attempt == 12:
                        raise
                    time.sleep(5)
        retained = {} if writing else None
        plan = inspect_delivery(api, selection, scope_name, targets, args.expected_tag, folder, write_inputs=retained)
        raw = canonical_plan(plan)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(raw)
        print("Desktop bytes inspected; publication is not authorized. Plan SHA-256: "
              + hashlib.sha256(raw).hexdigest())
        if writing:
            review = github_publication_review(api, int(os.environ["GITHUB_RUN_ID"]), os.environ["GITHUB_SHA"])
            require(args.approval.stat().st_size <= MAX_BYTES and args.signature.stat().st_size <= MAX_BYTES,
                    "Oversized detached publication approval")
            common_identity = {"run": plan["common_run"], "attempt": plan["common_attempt"],
                               "artifact_id": plan["common_artifact_id"],
                               "artifact_digest": plan["common_artifact_digest"]}
            archive, record = retained[args.manifest_file or args.target]
            journal = args.output.with_name("attachment-attempt.json")
            evidence = attach(api, os.environ["GH_TOKEN"], selection["common"]["release_plan"], archive, record,
                              upload=upload_asset, approval=(args.approval.read_bytes(), args.signature.read_bytes()),
                              common_identity=common_identity, verified_downloads=retained.get("verified_downloads"),
                              journal=lambda row: write_attachment_journal(journal, {**row, "protected_review": review}))
            evidence["protected_review"] = review
            evidence.update(tag=plan["release_tag"], tag_object=plan["tag_object"], source_commit=plan["source_commit"],
                            source_tree=plan["source_tree"], common=common_identity)
            args.output.with_name("delivery.json").write_bytes(canonical_plan(evidence))


if __name__ == "__main__":
    main()

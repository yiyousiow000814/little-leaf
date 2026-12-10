"""Attach and verify exact qualified desktop packages for an owner-pushed tag."""

import argparse
import base64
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
from .desktop_archive import MACOS_AD_HOC, MACOS_DEVELOPER_ID, MACOS_TARGET, TARGETS, TOOLCHAIN_FILES, digest, toolchain_digest, verify_receipt
from .firebase_release_event import extract_tree
from .firebase_release_gate import REPOSITORY, require
from .publication_journal import write_receipt
from .unified_plan import desktop_artifact, desktop_run, tag_object, validate_plan

ARCHIVE = "desktop.zip"
RECEIPT = "receipt.json"
MANIFEST = "little-leaf-downloads.json"
CHECKSUMS = "SHA256SUMS.txt"
ARCHIVE_EVIDENCE = ("target", "name", "sha256", "bytes", "qualification", "runtime", "inventory")
APPLE_EVIDENCE = ("local_gatekeeper", "developer_team_id", "notary_submission_id", "notary_submission_sha256", "notary_log_sha256")
SIGNING_EVIDENCE = ("distribution_label", "signing", "notarization", *APPLE_EVIDENCE)
DOWNLOAD_EVIDENCE = (*ARCHIVE_EVIDENCE, *SIGNING_EVIDENCE, "status", "asset_id", "release_id", "url")


def asset_name(tag, target, *, experimental=False):
    suffix = "-experimental-unnotarized" if experimental else ""
    return f"little-leaf-{tag}-{target}{suffix}.zip"


def qualified_archive(api, common, cutoff, target, folder, *, original=None):
    plan = validate_plan(common["release_plan"])
    source, tree = plan["source_commit"], plan["source_tree"]
    records = plan["desktop"]
    require(target in records["archives"], records.get("blocked", "No original qualified package for " + target))
    run_id, attempt = records["run_id"], records["attempt"]
    path, run = desktop_run(api, run_id, attempt, source)
    selected = records["archives"][target]
    artifact = desktop_artifact(api, path, run, target, records.get("observed_at", cutoff))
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
    if target == MACOS_TARGET:
        require(artifact.get("macos_distribution") == (receipt.get("signing") == MACOS_DEVELOPER_ID),
                "macOS archive signing mode differs from its exact supplier job")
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
    label = {}
    if target == MACOS_TARGET:
        label["distribution_label"] = macos_release_label(receipt)
    experimental = target == MACOS_TARGET and receipt.get("signing") == MACOS_AD_HOC
    return {"target": target, "name": asset_name(tag, target, experimental=experimental),
                     "sha256": archive_sha, "bytes": archive.stat().st_size,
                     "qualification": qualification,
                     "runtime": {key: receipt[key] for key in (
                         "profile", "startup", "cold_reopen", "rendered_frames", "notice_count")},
                     "inventory": receipt["inventory"],
                     **{key: receipt[key] for key in SIGNING_EVIDENCE if key in receipt}, **label}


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
            and release.get("draft") is False and release.get("prerelease") is (plan["channel"] == "preview"),
            "Expected an existing GitHub Release for the immutable tag and channel")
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


def macos_release_label(record):
    if record.get("signing") == MACOS_AD_HOC and record.get("notarization") == "not requested":
        require(not any(key in record for key in APPLE_EVIDENCE),
                "An ad hoc package cannot carry formal Apple distribution evidence")
        return "Experimental, unnotarized (ad hoc signed)"
    require(record.get("signing") == MACOS_DEVELOPER_ID
            and record.get("notarization") == "accepted and stapled" and record.get("local_gatekeeper") == "passed"
            and all(record.get(key) for key in APPLE_EVIDENCE),
            "Expected a qualified macOS signing mode")
    return "Developer ID signed and notarized"


def require_macos_label(tag, record):
    require(record.get("target") == MACOS_TARGET
            and record.get("distribution_label") == macos_release_label(record)
            and record.get("name") == asset_name(tag, MACOS_TARGET, experimental=record.get("signing") == MACOS_AD_HOC),
            "macOS download filename and label must match its qualification")


def require_public_aggregate(tag, verified):
    require(all(verified.get(target, {}).get("status") == "verified"
                and verified[target].get("target") == target for target in TARGETS),
            "Manifest requires independent readback of all three exact downloads")
    require_macos_label(tag, verified[MACOS_TARGET])


def attach(api, token, plan, file, record, *, upload=None, verified_downloads=None,
           readback=public_digest, expected_release_id=None, journal=None):
    name = record["name"]
    tag = plan["release_tag"]
    if record.get("target") == MACOS_TARGET or name in (asset_name(tag, MACOS_TARGET),
                                                         asset_name(tag, MACOS_TARGET, experimental=True)):
        require_macos_label(tag, record)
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
        if name in (MANIFEST, CHECKSUMS):
            prefix = f"https://github.com/{REPOSITORY}/releases/download/{plan['release_tag']}/"
            require(all(item["release_id"] == release_id and item["url"] == prefix + item["name"]
                        and locate(api, release_id, item, item["url"]) == item["asset_id"]
                        for item in (verified_downloads[target] for target in TARGETS)),
                    "Verified desktop assets changed before manifest upload")
        require(destination(api, plan) == release_id and locate(api, release_id, record, url) is None,
                "Approved destination changed before upload; inspect the Release")
        if journal is not None:
            journal({"status": "upload-outcome-unconfirmed", "asset": record, "release_id": release_id})
        response = upload(token, release_id, record["name"], file)
        require(matching_asset(response, record, url), "Upload outcome uncertain; inspect existing asset")
        asset_id = response["id"]
        if journal is not None:
            journal({"status": "uploaded-awaiting-verification", "asset": record, "release_id": release_id, "accepted_asset_id": asset_id})
    else:
        asset_id = original
    require(destination(api, plan) == release_id and locate(api, release_id, record, url) == asset_id
            and readback(url, record["bytes"]) == record["sha256"]
            and destination(api, plan) == release_id and locate(api, release_id, record, url) == asset_id,
            "The published download failed exact readback; inspect existing asset")
    evidence = dict(record, status="verified", asset_id=asset_id, release_id=release_id, url=url,
                    action="same-bytes" if original is not None else "uploaded")
    return evidence


def manifest_files(plan, verified):
    require_public_aggregate(plan["release_tag"], verified)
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
    folder.mkdir(parents=True, exist_ok=True)
    outcomes = {}
    for target in targets:
        if target not in plan["desktop"]["archives"]:
            outcomes[target] = {"status": "blocked", "reason": plan["desktop"].get(
                "blocked", "No original qualified archive was retained for this target")}
            continue
        try:
            archive, record = qualified_archive(api, common, cutoff, target, folder / target)
            outcomes[target] = attach(
                api, None if manifest_only else token, plan, archive, record,
                upload=None if manifest_only else upload_asset,
                journal=lambda row: write_receipt(folder / target / "publication.json", canonical_plan(row)),
            )
        except (OSError, ValueError, RuntimeError, http.client.HTTPException) as error:
            outcomes[target] = {"status": "failed", "reason": str(error)}
            print(f"{target}: {type(error).__name__}: {error}", flush=True)
    if publish_manifest and all(outcomes.get(target, {}).get("status") == "verified" for target in TARGETS):
        for name, data in manifest_files(plan, outcomes).items():
            try:
                file = folder / name
                file.write_bytes(data)
                outcomes[name] = attach(api, token, plan, file, {
                    "name": name, "sha256": digest(file), "bytes": file.stat().st_size,
                }, upload=upload_asset, verified_downloads=outcomes)
            except (OSError, ValueError, RuntimeError, http.client.HTTPException) as error:
                outcomes[name] = {"status": "failed", "error_type": type(error).__name__}
                print(f"{name}: {type(error).__name__}: {error}", flush=True)
    return outcomes


def canonical_plan(plan):
    return (json.dumps(plan, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                       allow_nan=False) + "\n").encode("utf-8")


def main():
    from qualification.reuse_main_ci import GitHub

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True, type=int)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--target", choices=("all", *TARGETS), default="all")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    require(os.environ.get("GITHUB_REPOSITORY") == REPOSITORY
            and os.environ.get("GITHUB_REF") == "refs/heads/main"
            and os.environ.get("GITHUB_RUN_ATTEMPT") == "1"
            and os.environ.get("GITHUB_EVENT_NAME") in {"workflow_run", "workflow_dispatch"},
            "Desktop delivery requires the authenticated main release workflow")
    token = os.environ["GH_TOKEN"]
    api = GitHub(token)
    with tempfile.TemporaryDirectory(prefix="little-leaf-release-") as temp:
        work = Path(temp)
        selection = consume(api, args.run, work / "common")
        common = selection["common"]
        require(common["schema_version"] == 3 and common["release_tag"] == args.tag,
                "Desktop delivery requires the original common run for this exact tag")
        cutoff = selection["common_origin"]["run"]["created_at"]
        targets = TARGETS if args.target == "all" else (args.target,)
        outcomes = delivery(api, common, cutoff, targets, work / "desktop", token,
                            publish_manifest=args.target == "all")
        if args.target != "all" and outcomes[args.target]["status"] == "verified":
            aggregate = delivery(api, common, cutoff, TARGETS, work / "readback", token,
                                 publish_manifest=True, manifest_only=True)
            outcomes.update({name: aggregate[name] for name in (MANIFEST, CHECKSUMS) if name in aggregate})
        args.output.mkdir(parents=True, exist_ok=True)
        for journal in (work / "desktop").glob("*/publication.json"):
            (args.output / (journal.parent.name + "-publication.json")).write_bytes(journal.read_bytes())
        (args.output / "desktop.json").write_bytes(canonical_plan({
            "tag": args.tag, "tag_object": common["release_plan"]["tag_object"],
            "common_run": args.run, "source_commit": common["source_commit"], "targets": outcomes,
        }))


if __name__ == "__main__":
    main()

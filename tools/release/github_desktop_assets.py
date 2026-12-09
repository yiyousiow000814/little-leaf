"""Attach verified desktop ZIPs and verify their public download bytes.

The immutable attachment rules build on the Windows-only draft PR #459.
"""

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
from .desktop_archive import TARGETS, TOOLCHAIN_FILES, digest, toolchain_digest, verify_receipt
from .firebase_release_event import extract_tree
from .firebase_release_gate import REPOSITORY, require
from .unified_plan import desktop_artifact, desktop_run, tag_object, validate_plan

ARCHIVE = "desktop.zip"
RECEIPT = "receipt.json"
MANIFEST = "little-leaf-downloads.json"
CHECKSUMS = "SHA256SUMS.txt"


def asset_name(tag, target):
    return f"little-leaf-{tag}-{target}.zip"


def qualified_archive(api, common, cutoff, target, folder):
    plan = validate_plan(common["release_plan"])
    source, tree = plan["source_commit"], plan["source_tree"]
    records = plan["desktop"]
    run_id, attempt = records["run_id"], records["attempt"]
    path, run = desktop_run(api, run_id, attempt, source)
    selected = records["archives"][target]
    artifact = desktop_artifact(api, path, run, target, cutoff)
    current = api.read(f"actions/artifacts/{artifact['id']}")
    require(artifact["id"] == selected["artifact_id"] and artifact["digest"] == selected["artifact_digest"]
            and all(current.get(key) == artifact.get(key) for key in (
                "id", "name", "digest", "expired", "expires_at", "size_in_bytes", "workflow_run")),
            "Original desktop artifact ID or digest changed")
    size = artifact["size_in_bytes"]
    require(type(size) is int and 0 < size <= 200 * 1024 * 1024, "Desktop packet exceeds its finite budget")
    payload = api.read(f"actions/artifacts/{artifact['id']}/zip", binary=True, artifact_bytes=size)
    require(len(payload) == size, "Desktop packet size differs")
    extract_tree(payload, artifact["digest"], folder)
    require({path.name for path in folder.iterdir()} == {ARCHIVE, RECEIPT}, "Unexpected desktop packet inventory")
    archive = folder / ARCHIVE
    receipt = json.loads((folder / RECEIPT).read_bytes())
    locks = [api.read(f"contents/{path}?ref={source}") for path in TOOLCHAIN_FILES]
    require(all(lock.get("encoding") == "base64" for lock in locks)
            and toolchain_digest(*(base64.b64decode(lock["content"]) for lock in locks)) == plan["toolchain_sha256"],
            "Desktop toolchain differs from tagged source")
    archive_sha = verify_receipt(archive, receipt, target, source, tree, run_id, attempt, plan["toolchain_sha256"])
    return archive, {"target": target, "name": asset_name(plan["release_tag"], target),
                     "sha256": archive_sha, "bytes": archive.stat().st_size,
                     "qualification": selected,
                     **{key: receipt[key] for key in ("signing", "notarization") if key in receipt}}


def public_digest(url, size):
    request = Request(url, headers={"Cache-Control": "no-cache"})
    with urlopen(request, timeout=60) as stream:
        checksum = hashlib.sha256()
        left = size
        while left:
            block = stream.read(min(left, 1048576))
            require(block, "Public asset ended early")
            checksum.update(block)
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


def attach(api, token, plan, file, record, *, upload=upload_asset, readback=public_digest):
    release_id = destination(api, plan)
    url = f"https://github.com/{REPOSITORY}/releases/download/{plan['release_tag']}/{record['name']}"
    original = locate(api, release_id, record, url)
    if original is None:
        require(token and destination(api, plan) == release_id, "Write approval or Release identity missing")
        require(digest(file) == record["sha256"] and file.stat().st_size == record["bytes"],
                "Retained bytes changed before upload")
        response = upload(token, release_id, record["name"], file)
        require(matching_asset(response, record, url), "Upload outcome uncertain; inspect existing asset")
        asset_id = response["id"]
    else:
        asset_id = original
    require(destination(api, plan) == release_id and locate(api, release_id, record, url) == asset_id
            and readback(url, record["bytes"]) == record["sha256"]
            and destination(api, plan) == release_id and locate(api, release_id, record, url) == asset_id,
            "The published download failed exact readback; inspect existing asset")
    return dict(record, status="verified", asset_id=asset_id, release_id=release_id, url=url,
                action="same-bytes" if original is not None else "uploaded")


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
        downloads = [{key: value for key, value in outcomes[target].items() if key != "action"} for target in TARGETS]
        payload = {
            "schema": "little-leaf-download-manifest-v1", "release_tag": plan["release_tag"],
            "tag_object": plan["tag_object"], "source_commit": plan["source_commit"], "source_tree": plan["source_tree"],
            "supplier_run": plan["desktop"]["run_id"], "supplier_attempt": plan["desktop"]["attempt"],
            "downloads": downloads,
        }
        files = {
            MANIFEST: json.dumps(payload, indent=2, sort_keys=True) + "\n",
            CHECKSUMS: "".join(f"{row['sha256']}  {row['name']}\n" for row in downloads),
        }
        for name, data in files.items():
            try:
                file = folder / name
                file.write_bytes(data.encode("utf-8"))
                outcomes[name] = attach(api, token, plan, file, {
                    "name": name, "sha256": digest(file), "bytes": file.stat().st_size,
                })
            except (OSError, ValueError, RuntimeError, http.client.HTTPException) as error:
                outcomes[name] = {"status": "failed", "error_type": type(error).__name__}
                print(f"{name}: {type(error).__name__}: {error}", flush=True)
    return outcomes


def main():
    from qualification.reuse_main_ci import GitHub

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=int, required=True)
    parser.add_argument("--target", choices=(*TARGETS, "all", "manifest"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--inspect", action="store_true")
    args = parser.parse_args()
    api = GitHub(os.environ["GH_TOKEN"])
    with tempfile.TemporaryDirectory() as scratch:
        folder = Path(scratch)
        selection = consume(api, args.run, folder / "common")
        receipt, run = selection["common"], selection["common_origin"]["run"]
        require(receipt["schema_version"] == 3, "Desktop delivery requires the unified tag plan")
        event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_bytes())
        if os.environ["GITHUB_EVENT_NAME"] == "workflow_run":
            require(event["workflow_run"]["id"] == args.run and args.target == "all",
                    "Automatic desktop delivery must use the original tag run")
        else:
            require(os.environ["GITHUB_EVENT_NAME"] == "workflow_dispatch" and args.target != "all"
                    and os.environ["GITHUB_REF"] == "refs/heads/main" and os.environ["GITHUB_RUN_ATTEMPT"] == "1",
                    "Desktop recovery requires the exact reviewed main workflow and a scoped target")
        targets = TARGETS if args.target in ("all", "manifest") else (args.target,)
        token = os.environ["GH_TOKEN"] if not args.inspect else None
        if args.inspect:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(receipt["release_tag"] + "\n")
            return
        if args.target == "all":
            # The existing source-Release job runs independently. Wait only for
            # explicit absence, and never create a second Release here.
            for attempt in range(13):
                try:
                    destination(api, receipt["release_plan"])
                    break
                except HTTPError as error:
                    if error.code != 404 or attempt == 12:
                        raise
                    time.sleep(5)
        outcomes = delivery(api, receipt, run["created_at"], targets, folder, token,
                            publish_manifest=args.target in ("all", "manifest"),
                            manifest_only=args.target == "manifest")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        result = {"tag": receipt["release_tag"], "tag_object": receipt["release_plan"]["tag_object"],
                  "source_commit": receipt["source_commit"], "source_tree": receipt["source_tree"],
                  "common_run": args.run, "publication_run": int(os.environ["GITHUB_RUN_ID"]),
                  "publication_attempt": int(os.environ["GITHUB_RUN_ATTEMPT"]), "outcomes": outcomes}
        args.output.write_text(json.dumps(result, indent=2) + "\n")
        required = set(targets)
        if args.target in ("all", "manifest"):
            required.update((MANIFEST, CHECKSUMS))
        require(all(outcomes.get(target, {}).get("status") == "verified" for target in required),
                "Desktop delivery is incomplete; inspect the retained outcomes")


if __name__ == "__main__":
    main()

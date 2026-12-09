"""Run native acceptance against the exact bytes downloaded from GitHub Releases."""

import argparse
import json
import os
from pathlib import Path
import platform
import plistlib
import re
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from qualification.desktop_smoke import exercise_x64
from qualification.macos_arm64_smoke import BUNDLE_ID, bundle_identity, command, exercise, isolated, verify_distribution
from qualification.reuse_main_ci import GitHub
from release.cloud_storage_custody import protected_custody_review
from release.common_tag import consume
from release.delivery_summary import archived_selection, historical_desktop, identity, protected_desktop_receipts
from release.desktop_archive import MACOS_TARGET, MAX_ARCHIVE, TARGETS, digest, inventory
from release.firebase_release_gate import REPOSITORY, require
from release.github_desktop_assets import asset_name, destination, locate, public_digest
from release.release_authority import canonical
from release.unified_plan import validate_plan


def prepare(api, selection, target, scratch, output, *, download=public_digest):
    common = selection["common"]
    plan = validate_plan(common["release_plan"])
    cutoff = selection["common_origin"]["run"]["created_at"]
    receipts = protected_desktop_receipts(api, selection, cutoff, scratch, names={target})
    record = receipts.get(target, {})
    url = f"https://github.com/{REPOSITORY}/releases/download/{plan['release_tag']}/{asset_name(plan['release_tag'], target)}"
    require(historical_desktop(plan, target, record, url) and record["bytes"] <= MAX_ARCHIVE,
            "Expected an authenticated, qualified publication receipt for the exact target")
    release_id, asset_id = record["release_id"], record["asset_id"]
    require(destination(api, plan) == release_id and locate(api, release_id, record, url) == asset_id,
            "Approved public asset ID or Release changed before download")
    output.mkdir(parents=True)
    require(download(url, record["bytes"], output=output / "download.zip") == record["sha256"]
            and destination(api, plan) == release_id and locate(api, release_id, record, url) == asset_id,
            "Public download or provider revision differs from the qualified archive")
    return {**identity(common), "asset": record}


def exercise_macos(extracted, work, record, tag):
    require(platform.system() == "Darwin" and platform.machine() == "arm64"
            and os.getenv("RUNNER_ENVIRONMENT") == "github-hosted", "Hosted macOS ARM64 runner required")
    apps = list(extracted.glob("*.app"))
    require(len(apps) == 1, "Expected one downloaded macOS app")
    app = apps[0]
    info = plistlib.loads((app / "Contents/Info.plist").read_bytes())
    version = re.match(r"v([0-9]+\.[0-9]+\.[0-9]+)", tag)
    require(version is not None and info.get("CFBundleIdentifier") == BUNDLE_ID
            and info.get("CFBundleVersion") == info.get("CFBundleShortVersionString") == version[1],
            "Downloaded macOS bundle identity differs")
    executable_name = info.get("CFBundleExecutable", "")
    require(isinstance(executable_name, str) and re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9._-]*", executable_name),
            "Downloaded macOS executable name is invalid")
    executable = app / "Contents/MacOS" / executable_name
    require(executable.is_file(), "Downloaded macOS executable is missing")
    require(command("/usr/bin/lipo", "-archs", executable) == "arm64", "Downloaded macOS executable must be ARM64")
    verify_distribution(app, record["developer_team_id"])
    before = bundle_identity(app)
    neutral = work / "neutral"
    neutral.mkdir()
    frames = exercise(executable, isolated(work / "runtime"), neutral)
    require(bundle_identity(app) == before, "Downloaded macOS application changed during runtime acceptance")
    return frames


def check_download(evidence, package, work):
    record = evidence["asset"]
    target = record["target"]
    require(package.stat().st_size == record["bytes"] and digest(package) == record["sha256"],
            "Runtime input differs from the authenticated public download")
    extracted = work / "extracted"
    files = inventory(package, target, extract=None if target == MACOS_TARGET else extracted)
    require(files == record["inventory"], "Public ZIP inventory differs from the original qualification")
    if target == MACOS_TARGET:
        command("/usr/bin/ditto", "-x", "-k", package, extracted)
        frames = exercise_macos(extracted, work, record, evidence["tag"])
    else:
        frames = exercise_x64(extracted, target, work, restricted=True)
        require({path.relative_to(extracted).as_posix(): digest(path) for path in extracted.rglob("*") if path.is_file()}
                == {name: file["sha256"] for name, file in files.items()}, "Downloaded runtime files changed")
    require(digest(package) == record["sha256"], "Public ZIP changed during runtime acceptance")
    return {**evidence, "schema": "little-leaf-desktop-download-acceptance-v1", "status": "runtime-accepted",
            "profile": "synthetic", "startup": "passed", "cold_reopen": True, "rendered_frames": frames,
            "downloaded_gatekeeper": "passed" if target == MACOS_TARGET else "not-applicable"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", choices=TARGETS, required=True)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--prepare-run", type=int)
    parser.add_argument("--tag")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="little-leaf-public-download-") as directory:
        work = Path(directory)
        if args.prepare_run is not None:
            api = GitHub(os.environ["GH_TOKEN"])
            review = protected_custody_review(api)
            selected = (archived_selection(api, args.prepare_run, args.tag, desktop_target=args.target)
                        if os.environ.get("CUSTODY_RECOVERY_INPUTS") else consume(api, args.prepare_run, work / "common"))
            require(selected["common"]["release_tag"] == args.tag, "Public download acceptance belongs to another tag")
            record = prepare(api, selected, args.target, work / "receipts", args.evidence)
            result = {**record, "protected_review": review}
        else:
            prepared = json.loads((args.evidence / "download.json").read_bytes())
            require(prepared["asset"]["target"] == args.target, "Prepared package belongs to another target")
            result = check_download(prepared, args.evidence / "download.zip", work)
            result.update(runtime_run=int(os.environ["GITHUB_RUN_ID"]), runtime_attempt=int(os.environ["GITHUB_RUN_ATTEMPT"]))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(canonical(result))


if __name__ == "__main__":
    main()

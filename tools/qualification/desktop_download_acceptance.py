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
from qualification.macos_arm64_smoke import BUNDLE_ID, bundle_identity, command, exercise, isolated, verify_ad_hoc, verify_distribution
from qualification.reuse_main_ci import GitHub
from release.common_tag import consume
from release.desktop_archive import MACOS_AD_HOC, MACOS_TARGET, MAX_ARCHIVE, TARGETS, digest, inventory
from release.firebase_release_gate import REPOSITORY, require
from release.github_desktop_assets import canonical_plan, destination, locate, public_digest, qualified_archive, require_macos_label
from release.unified_plan import validate_plan


def prepare(api, selection, target, scratch, output, *, download=public_digest):
    common = selection["common"]
    plan = validate_plan(common["release_plan"])
    cutoff = selection["common_origin"]["run"]["created_at"]
    _, record = qualified_archive(api, common, cutoff, target, scratch)
    if target == MACOS_TARGET:
        require_macos_label(plan["release_tag"], record)
    require(record["bytes"] <= MAX_ARCHIVE, "Public download exceeds qualified archive budget")
    release_id = destination(api, plan)
    url = f"https://github.com/{REPOSITORY}/releases/download/{plan['release_tag']}/{record['name']}"
    asset_id = locate(api, release_id, record, url)
    require(asset_id is not None, "Original qualified public attachment is unavailable")
    record.update(release_id=release_id, asset_id=asset_id, url=url, status="verified")
    output.mkdir(parents=True)
    require(download(url, record["bytes"], output=output / "download.zip") == record["sha256"]
            and destination(api, plan) == release_id and locate(api, release_id, record, url) == asset_id,
            "Public download or provider revision differs from the qualified archive")
    return {"tag": plan["release_tag"], "tag_object": plan["tag_object"], "common_run": common["common_run_id"],
            "source_commit": common["source_commit"], "asset": record}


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
    if record["signing"] == MACOS_AD_HOC:
        verify_ad_hoc(app)
    else:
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
    gatekeeper = "not-applicable"
    if target == MACOS_TARGET:
        require_macos_label(evidence["tag"], record)
        command("/usr/bin/ditto", "-x", "-k", package, extracted)
        frames = exercise_macos(extracted, work, record, evidence["tag"])
        gatekeeper = "not-tested-unnotarized" if record["signing"] == MACOS_AD_HOC else "passed"
    else:
        frames = exercise_x64(extracted, target, work, restricted=True)
        require({path.relative_to(extracted).as_posix(): digest(path) for path in extracted.rglob("*") if path.is_file()}
                == {name: file["sha256"] for name, file in files.items()}, "Downloaded runtime files changed")
    require(digest(package) == record["sha256"], "Public ZIP changed during runtime acceptance")
    return {**evidence, "schema": "little-leaf-desktop-download-acceptance-v1", "status": "runtime-accepted",
            "profile": "synthetic", "startup": "passed", "cold_reopen": True, "rendered_frames": frames,
            "downloaded_gatekeeper": gatekeeper}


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
            selected = consume(api, args.prepare_run, work / "common")
            require(selected["common"]["release_tag"] == args.tag, "Public download acceptance belongs to another tag")
            result = prepare(api, selected, args.target, work / "supplier", args.evidence)
        else:
            prepared = json.loads((args.evidence / "download.json").read_bytes())
            require(prepared["asset"]["target"] == args.target, "Prepared package belongs to another target")
            result = check_download(prepared, args.evidence / "download.zip", work)
            result.update(runtime_run=int(os.environ["GITHUB_RUN_ID"]), runtime_attempt=int(os.environ["GITHUB_RUN_ATTEMPT"]))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(canonical_plan(result))


if __name__ == "__main__":
    main()

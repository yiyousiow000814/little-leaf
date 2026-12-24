#!/usr/bin/env python3
"""Build and smoke-test one Mac candidate on a disposable hosted ARM64 runner."""

import argparse
import hashlib
import json
import mmap
import os
import plistlib
import re
import shutil
import struct
import subprocess
import tempfile
import urllib.request
import zipfile
from pathlib import Path

PRESET = "macOS ARM64"
BUNDLE_ID = "studio.littleleaf.cafe"
ENGINE = "4.6.3.stable.official.7d41c59c4"
# Cold texture imports can exceed five minutes on hosted ARM64. Keep export
# and offline launches on their own tighter limits.
COLD_IMPORT_SECONDS = 600
IMPORT_SETTING = "textures/vram_compression/import_etc2_astc"
GODOT_NOTICE = "GODOT-AA-LICENSE.txt"
SAVE = "little_leaf_cafe_layout_motion_v15.json"
NATIVE_LOOPS = (
    "Cloverlight_R3_NativeLoop", "Fiesta_R4_NativeLoop",
    "Petal_R3_NativeLoop", "Sunshine_Skip_NativeLoop",
)


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def command(*args, timeout=60, **kwargs):
    return subprocess.check_output(args, text=True, stderr=subprocess.STDOUT, timeout=timeout, **kwargs).strip()


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def download(url, expected, path):
    with urllib.request.urlopen(url, timeout=120) as source, path.open("xb") as dest:
        shutil.copyfileobj(source, dest)
    require(digest(path) == expected, f"Checksum mismatch for {path.name}")


def stage_project_settings(settings):
    require(settings.splitlines().count("[rendering]") == 1, "Expected one rendering section")
    require(not re.search(rf"(?m)^\s*{re.escape(IMPORT_SETTING)}\s*=", settings),
            "ETC2/ASTC already configured; review the Mac-only staging step")
    return settings.replace("[rendering]\n", f"[rendering]\n\n{IMPORT_SETTING}=true\n", 1)


def isolated(root):
    temporary = root / "tmp"
    temporary.mkdir(parents=True)
    return {"HOME": str(root), "TMPDIR": str(temporary), "PATH": "/usr/bin:/bin",
            "LANG": "en_US.UTF-8"}


def install_tools(lock, work, builder):
    require(lock["godot"]["version"] == "4.6.3", "Review the macOS editor pin for the new toolchain")
    templates = lock["templates"]
    editor_pin = lock["native_editors"]["macos-arm64"]
    editor_zip = work / "editor.zip"
    download(editor_pin["url"], editor_pin["sha256"], editor_zip)
    command("/usr/bin/ditto", "-x", "-k", editor_zip, work / "editor")
    editor = work / "editor/Godot.app/Contents/MacOS/Godot"
    require(command("/usr/bin/arch", "-arm64", editor, "--version", env=builder) == ENGINE,
            "Unexpected editor version")
    archive = work / "templates.tpz"
    download(templates["url"], templates["sha256"], archive)
    directory = Path(builder["HOME"]) / "Library/Application Support/Godot/export_templates/4.6.3.stable"
    directory.mkdir(parents=True)
    mac_template = directory / "macos.zip"
    with zipfile.ZipFile(archive) as bundle, bundle.open("templates/macos.zip") as source:
        with mac_template.open("xb") as dest:
            shutil.copyfileobj(source, dest)

    # The official 4.6.3 bundle ships a universal binary. The ARM64 preset
    # looks for a separately named member, so derive it from the verified ZIP.
    prefix = "macos_template.app/Contents/MacOS/godot_macos_release"
    universal = work / "godot_macos_release.universal"
    arm64 = work / "godot_macos_release.arm64"
    with zipfile.ZipFile(mac_template, "a", compression=zipfile.ZIP_DEFLATED) as template:
        with template.open(prefix + ".universal") as source, universal.open("xb") as dest:
            shutil.copyfileobj(source, dest)
        command("/usr/bin/lipo", universal, "-thin", "arm64", "-output", arm64)
        require(command("/usr/bin/lipo", "-archs", arm64) == "arm64", "Template slice is not ARM64-only")
        require(prefix + ".arm64" not in template.namelist(), "ARM64 template member already present")
        template.write(arm64, prefix + ".arm64")
    return editor, digest(arm64)


def run_godot(executable, args, environment, cwd, timeout):
    # No outbound requests from the game or its import/audio verification process.
    process = subprocess.run(
        ["/usr/bin/sandbox-exec", "-p", "(version 1)(allow default)(deny network-outbound)",
         "/usr/bin/arch", "-arm64", executable, *args],
        cwd=cwd, env=environment, text=True, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, timeout=timeout,
    )
    if process.returncode or re.search(r"(?m)^(?:ERROR|SCRIPT ERROR|FATAL):", process.stdout):
        raise RuntimeError(process.stdout[-6000:])
    return process.stdout


def pack_members(payload):
    # Godot 4.6 standalone unencrypted PCK v3 directory.
    magic, fmt, major, minor, patch, flags, base, directory = struct.unpack_from("<4s5IQQ", payload)
    require((magic, fmt, major, minor, patch) == (b"GDPC", 3, 4, 6, 3) and not flags & ~2,
            "Unexpected standalone PCK header")
    count, = struct.unpack_from("<I", payload, directory)
    require(0 < count < 10000, "Unexpected PCK member count")
    cursor = directory + 4
    members = {}
    for _ in range(count):
        length, = struct.unpack_from("<I", payload, cursor)
        require(0 < length <= 4096, "Invalid PCK resource path length")
        cursor += 4
        name = payload[cursor:cursor + length].rstrip(b"\0").decode().removeprefix("res://")
        cursor += length
        offset, size, _, entry_flags = struct.unpack_from("<QQ16sI", payload, cursor)
        cursor += 36
        start = base + offset
        require(name not in members and not entry_flags and start + size <= len(payload),
                f"Invalid PCK entry {name}")
        members[name] = (start, start + size)
    return members


def check_pack(pack, game):
    notices = [
        game / GODOT_NOTICE,
        *sorted((game / "assets/fonts").glob("*.txt")),
        game / "assets/ui/wood_hud/icons/LICENSE",
        *(game / "assets/audio" / name for name in (
            "NEW_RELEASE_MUSIC_NOTICE.txt", "TIMGM6MB_PACKAGE_NOTICE.txt",
            "GeneralUser-GS-LICENSE.txt", "MUSIC_PROVENANCE_ADDENDUM.json",
        )),
    ]
    with pack.open("rb") as stream, mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as payload:
        members = pack_members(payload)
        for notice in notices:
            name = notice.relative_to(game).as_posix()
            require(name in members and payload[slice(*members[name])] == notice.read_bytes(),
                    f"Packaged notice differs or is missing: {name}")
        for loop in NATIVE_LOOPS:
            remap = f"fallback/native-audio/{loop}.ogg.import"
            require(remap in members, f"Missing native Ogg remap: {remap}")
            content = payload[slice(*members[remap])].decode()
            match = re.search(r'(?m)^path="res://(\.godot/imported/[^"]+\.oggvorbisstr)"$', content)
            require('type="AudioStreamOggVorbis"' in content and match and match[1] in members,
                    f"Missing native Vorbis resource: {loop}")
            start, end = members[match[1]]
            imported = (game / match[1]).read_bytes()
            require(imported[:4] in (b"RSRC", b"RSCC") and payload[start:end] == imported,
                    f"Packaged Vorbis stream differs from the import: {loop}")
    return len(notices)


def bundle_identity(app):
    return {path.relative_to(app).as_posix(): digest(path)
            for path in sorted(app.rglob("*")) if path.is_file()}


def exercise(executable, environment, neutral, *, data=None, launch=run_godot):
    if data is None:
        data = Path(environment["HOME"]) / "Library/Application Support/Godot/app_userdata/Little Leaf Cafe"
    save = data / SAVE
    receipt = data / "diagnostics/runtime_diagnostics.json"
    require(not data.exists(), "Runtime profile already exists")

    def start():
        receipt.unlink(missing_ok=True)
        output = launch(executable, ["--resolution", "1024x720", "--audio-driver", "Dummy",
                           "--max-fps", "60", "--quit-after", "240", "--",
                           "--capture-diagnostics", "--skip-tutorial"], environment, neutral, 95)
        require("NATIVE_READY" in output, "Packaged app startup marker missing")
        require(receipt.is_file() and save.is_file(), "Runtime receipt or synthetic save missing")
        report = json.loads(receipt.read_bytes())
        require(report.get("engine") == "4.6.3-stable (official)" and report.get("rendered_frames", 0) > 0,
                "Packaged app did not report rendered frames on the pinned engine")
        return report

    fresh = start()
    state = json.loads(save.read_bytes())
    marker = 135791
    require(state.get("schema") == "little_leaf_reconstructed_cafe"
            and state.get("coins") == fresh.get("coins") and state["coins"] != marker,
            "App did not generate a valid synthetic save")
    state["coins"] = marker
    save.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
    reopened = start()
    require(reopened.get("coins") == marker and json.loads(save.read_bytes()).get("coins") == marker,
            "Cold reopen did not load and keep the saved marker")
    return [fresh["rendered_frames"], reopened["rendered_frames"]]


def verify_developer_id(app, team):
    command("/usr/bin/codesign", "--verify", "--deep", "--strict", app)
    details = command("/usr/bin/codesign", "-d", "--verbose=4", app)
    require(re.search(r"(?m)^Authority=Developer ID Application: .+$", details)
            and re.search(r"(?m)^TeamIdentifier=" + re.escape(team) + "$", details)
            and re.search(r"(?m)^CodeDirectory .*\(runtime\)", details)
            and re.search(r"(?m)^Timestamp=.+$", details),
            "Expected timestamped hardened Developer ID signature from the approved team")


def notarize_archive(app, work, certificate, team, profile, *, keychain=None):
    # Keychain provisioning is owned by a separately approved signing job.
    # This command accepts an installed identity and profile name, never secrets.
    keychain_args = ["--keychain", keychain] if keychain else []
    command("/usr/bin/codesign", "--force", "--options", "runtime", "--timestamp",
            "--sign", certificate, *keychain_args, app)
    verify_developer_id(app, team)
    submission = work / "notary-submission.zip"
    command("/usr/bin/ditto", "-c", "-k", "--keepParent", "--sequesterRsrc", app, submission)
    submission_sha = digest(submission)
    client = ["/usr/bin/xcrun", "notarytool"]
    auth = ["--keychain-profile", profile, *keychain_args]
    submitted = json.loads(command(*client, "submit", submission, *auth, "--output-format", "json", timeout=300))
    submission_id = submitted.get("id", "")
    require(re.fullmatch(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", submission_id),
            "Notary submission outcome is uncertain; inspect before submitting again")
    print(f"Apple notary submission {submission_id}, submission ZIP SHA-256 {submission_sha}", flush=True)
    result = json.loads(command(*client, "wait", submission_id, *auth, "--output-format", "json", timeout=900))
    require(result.get("id") == submission_id and result.get("status") == "Accepted",
            "Notary submission was not accepted; inspect the known submission before retrying")
    log = command(*client, "log", submission_id, *auth)
    proof = json.loads(log)
    require(proof.get("jobId") == submission_id and proof.get("status") == "Accepted"
            and proof.get("sha256") == submission_sha and proof.get("issues") in (None, []),
            "Apple notary log disagrees with the submitted ZIP or contains issues")
    command("/usr/bin/xcrun", "stapler", "staple", app)
    final = work / "LittleLeafCafe-distribution.zip"
    command("/usr/bin/ditto", "-c", "-k", "--keepParent", "--sequesterRsrc", app, final)
    return final, {"notary_submission_id": submission_id, "notary_submission_sha256": submission_sha,
                   "notary_log_sha256": hashlib.sha256(log.encode()).hexdigest(), "developer_team_id": team}


def verify_distribution(app, team):
    verify_developer_id(app, team)
    command("/usr/bin/xcrun", "stapler", "validate", app)
    command("/usr/bin/xattr", "-w", "com.apple.quarantine", "0081;00000000;LittleLeafCI;", app)
    command("/usr/bin/syspolicy_check", "distribution", app)


def verify_ad_hoc(app):
    command("/usr/bin/codesign", "--verify", "--strict", app)
    signature = command("/usr/bin/codesign", "-dv", app)
    require(re.search(r"(?m)^Signature=adhoc$", signature), "Expected verified ad hoc signature")


def verify_app(app, stage, work, neutral, expected_version, *, distribution=None):
    contents = app / "Contents"
    info = plistlib.loads((contents / "Info.plist").read_bytes())
    require(info.get("CFBundleIdentifier") == BUNDLE_ID, "Unexpected bundle ID")
    require(info.get("CFBundleVersion") == info.get("CFBundleShortVersionString") == expected_version,
            "Unexpected numeric bundle versions")
    executable = contents / "MacOS" / info["CFBundleExecutable"]
    require(command("/usr/bin/lipo", "-archs", executable) == "arm64", "Main executable is not ARM64-only")
    packs = list((contents / "Resources").glob("*.pck"))
    require(len(packs) == 1 and not list(contents.rglob("override.cfg")), "Unexpected project pack or override")
    if distribution:
        verify_distribution(app, distribution["developer_team_id"])
    before = bundle_identity(app)
    notice_count = check_pack(packs[0], stage)
    shutil.rmtree(stage)
    frames = exercise(executable, isolated(work / "runtime-home"), neutral)
    require(before == bundle_identity(app), "Package changed between validation stages")
    if distribution:
        command("/usr/bin/codesign", "--verify", "--strict", app)
    else:
        verify_ad_hoc(app)
    return {"architecture": "arm64", "bundle_id": BUNDLE_ID, "bundle_version": expected_version,
            "files": before, "notices": notice_count, "native_ogg_loops": len(NATIVE_LOOPS),
            "rendered_frames_fresh_and_reopen": frames, "synthetic_save_reopen": True,
            **({"signing": "Developer ID Application", "notarization": "accepted and stapled",
                "local_gatekeeper": "passed", **distribution} if distribution else
               {"signing": "ad hoc verified", "notarization": "not requested"})}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retain", type=Path)
    parser.add_argument("--developer-id-sha1")
    parser.add_argument("--developer-team")
    parser.add_argument("--notary-profile")
    parser.add_argument("--signing-keychain", type=Path)
    args = parser.parse_args()
    distribution_requested = any((args.developer_id_sha1, args.developer_team, args.notary_profile, args.signing_keychain))
    if distribution_requested:
        require(args.retain and re.fullmatch(r"[0-9A-Fa-f]{40}", args.developer_id_sha1 or "")
                and re.fullmatch(r"[A-Z0-9]{10}", args.developer_team or "")
                and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", args.notary_profile or ""),
                "Distribution requires an installed Developer ID, approved team, notary profile and retained archive output")
    require(os.uname().sysname == "Darwin" and os.uname().machine == "arm64"
            and os.getenv("RUNNER_ENVIRONMENT") == "github-hosted",
            "Use the hosted macOS ARM64 runner")
    source = Path(__file__).resolve().parents[2]
    sha = command("git", "rev-parse", "HEAD", cwd=source)
    require(sha == os.environ["EXPECTED_SHA"] and not command("git", "status", "--porcelain", cwd=source),
            "Expected clean checkout of the selected PR commit")
    tree = command("git", "rev-parse", "HEAD^{tree}", cwd=source)
    lock = json.loads((source / "tools/ci/toolchain.json").read_bytes())
    lock["native_editors"] = json.loads((source / "tools/ci/desktop-toolchain.json").read_bytes())
    with tempfile.TemporaryDirectory(prefix="little-leaf-macos-", dir=os.environ["RUNNER_TEMP"]) as scratch:
        work = Path(scratch)
        archive = work / "source.tar"
        subprocess.run(["git", "archive", "--output", archive, sha, "game"], cwd=source, check=True, timeout=60)
        command("/usr/bin/tar", "-xf", archive, "-C", work)
        game = work / "game"
        project = game / "project.godot"
        project.write_text(stage_project_settings(project.read_text(encoding="utf-8")), encoding="utf-8")
        staged_project_sha = digest(project)
        versions = re.findall(r'^config/version="([0-9]+\.[0-9]+\.[0-9]+)(?:[a-z]|-pre(?:\.[0-9a-f]{8})?)?"$',
                              project.read_text(encoding="utf-8"), re.M)
        require(len(versions) == 1, "Expected one source release version for macOS bundle metadata")
        preset = game / "export_presets.cfg"
        before, options = preset.read_text(encoding="utf-8").split("[preset.5.options]", 1)
        options, count = re.subn(r'(?m)^(application/(?:short_version|version))="[^"]+"$',
                                 lambda field: f'{field[1]}="{versions[0]}"', options)
        require(count == 2, "Expected both macOS bundle version fields")
        preset.write_text(before + "[preset.5.options]" + options, encoding="utf-8")
        shutil.copyfile(source / "docs/art-audio/third-party" / GODOT_NOTICE, game / GODOT_NOTICE)

        builder = isolated(work / "builder-home")
        editor, template_slice_sha = install_tools(lock, work, builder)
        neutral = work / "neutral"
        neutral.mkdir()
        common = ["--headless", "--path", game]
        run_godot(editor, [*common, "--editor", "--import"], builder, neutral, COLD_IMPORT_SECONDS)
        package = work / "LittleLeafCafe.zip"
        run_godot(editor, [*common, "--export-release", PRESET, package], builder, neutral, 300)
        command("/usr/bin/ditto", "-x", "-k", package, work / "package")
        apps = list((work / "package").glob("*.app"))
        require(len(apps) == 1, "Expected exactly one packaged app")
        distribution = None
        if distribution_requested:
            package, distribution = notarize_archive(apps[0], work, args.developer_id_sha1,
                                                      args.developer_team, args.notary_profile,
                                                      keychain=args.signing_keychain)
            final = work / "final-package"
            command("/usr/bin/ditto", "-x", "-k", package, final)
            apps = list(final.glob("*.app"))
            require(len(apps) == 1, "Expected one app from the final stapled distribution ZIP")
        package_sha = digest(package)
        print(f"MACOS_ARM64_ARCHIVE_CREATED {package_sha}", flush=True)
        result = verify_app(apps[0], game, work, neutral, versions[0], distribution=distribution)
        require(digest(package) == package_sha, "Final ZIP changed during runtime acceptance")
        result.update(source=sha, tree=tree, engine=ENGINE, staged_project_sha256=staged_project_sha,
                      archive_sha256=package_sha, template_arm64_sha256=template_slice_sha,
                      editor_archive_sha256=lock["native_editors"]["macos-arm64"]["sha256"],
                      templates_archive_sha256=lock["templates"]["sha256"])
        if args.retain:
            from desktop_smoke import retain
            retain(args.retain, package, "macos-arm64", source, sha, tree,
                   result["rendered_frames_fresh_and_reopen"], result["notices"],
                   signing=result["signing"], notarization=result["notarization"],
                   **(dict(distribution, local_gatekeeper=result["local_gatekeeper"]) if distribution else {}))
        print("MACOS_ARM64_SMOKE_PASS " + json.dumps(result, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()

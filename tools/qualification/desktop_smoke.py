"""Export Windows or Linux once and test the extracted player ZIP."""

import argparse
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from qualification.macos_arm64_smoke import ENGINE, check_pack, download, exercise, require
from release.desktop_archive import (
    ENGINE_COPYRIGHT, ENGINE_COPYRIGHT_SHA256, ENGINE_COPYRIGHT_URL,
    NOTICE, TARGETS, digest, inventory, source_toolchain,
)


def retain(folder, package, target, source, sha, tree, frames, notices, **extra):
    folder.mkdir(parents=True)
    archive = folder / "desktop.zip"
    before = digest(package)
    shutil.copyfile(package, archive)
    require(digest(archive) == before, "Retained package bytes changed")
    data = {
        "schema": "little-leaf-desktop-qualification-v1", "target": target,
        "source_commit": sha, "source_tree": tree,
        "run_id": int(os.environ.get("GITHUB_RUN_ID", "0")),
        "run_attempt": int(os.environ.get("GITHUB_RUN_ATTEMPT", "0")),
        "toolchain_sha256": source_toolchain(source),
        "archive_sha256": before, "inventory": inventory(archive, target),
        "profile": "synthetic", "startup": "passed", "cold_reopen": True,
        "rendered_frames": frames, "notice_count": notices, **extra,
    }
    (folder / "receipt.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def run(arguments, cwd, env, timeout):
    process = subprocess.run(arguments, cwd=cwd, env=env, text=True, encoding="utf-8",
                             errors="replace", stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, timeout=timeout)
    require(process.returncode == 0 and not any(line.startswith(("ERROR:", "SCRIPT ERROR:", "FATAL:"))
            for line in process.stdout.splitlines()), process.stdout[-6000:])
    return process.stdout


def copy_member(archive, name, output):
    with archive.open(name) as stream, output.open("xb") as dest:
        shutil.copyfileobj(stream, dest)


def pin_tools(lock, target, temporary, data_dir):
    pin = lock["native_editors"]["windows-x64"] if target == "windows-x64" else lock["godot"]
    editor_zip = temporary / "editor.zip"
    download(pin["url"], pin["sha256"], editor_zip)
    with zipfile.ZipFile(editor_zip) as archive:
        editor = temporary / pin["member"]
        copy_member(archive, pin["member"], editor)
        if target == "windows-x64":
            gui = pin["member"].replace("_console.exe", ".exe")
            copy_member(archive, gui, temporary / gui)
    editor.chmod(0o755)
    templates_pin = lock["templates"]
    templates_zip = temporary / "templates.tpz"
    download(templates_pin["url"], templates_pin["sha256"], templates_zip)
    templates = data_dir / "export_templates" / (lock["godot"]["version"] + ".stable")
    templates.mkdir(parents=True)
    template = {"windows-x64": "windows_release_x86_64.exe", "linux-x64": "linux_release.x86_64"}[target]
    with zipfile.ZipFile(templates_zip) as archive:
        copy_member(archive, "templates/" + template, templates / template)
    return editor


def profile(home, target, *, restricted=False):
    local = home / "local"
    data = home / "data"
    config = home / "config"
    for directory in (local, data, config):
        directory.mkdir(parents=True)
    env = os.environ.copy()
    if restricted:
        env = {key: value for key, value in env.items()
               if key.upper() in {"PATH", "SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "COMSPEC", "LANG", "LC_ALL"}}
        env.update(TEMP=str(local), TMP=str(local), TMPDIR=str(local))
    # Gameplay cannot inherit release or repository credentials.
    for key in tuple(env):
        if any(word in key.upper() for word in ("TOKEN", "SECRET", "API_KEY", "PASSWORD", "CREDENTIAL")):
            env.pop(key)
    env.update(HOME=str(home), USERPROFILE=str(home), APPDATA=str(config), LOCALAPPDATA=str(local),
               XDG_DATA_HOME=str(data), XDG_CONFIG_HOME=str(config), XDG_CACHE_HOME=str(local))
    godot_dir = (config / "Godot") if target == "windows-x64" else (data / "godot")
    return env, godot_dir


def require_native(target):
    require(platform.system() == ("Windows" if target == "windows-x64" else "Linux")
            and platform.machine().lower() in ("amd64", "x86_64"), "Native x64 runner required")


def exercise_x64(extracted, target, work, *, restricted=False):
    require_native(target)
    runtime, _ = profile(work / "runtime", target, restricted=restricted)
    if target == "windows-x64":
        runtime_data = Path(runtime["APPDATA"]) / "Godot/app_userdata/Little Leaf Cafe"
    else:
        runtime_data = Path(runtime["XDG_DATA_HOME"]) / "godot/app_userdata/Little Leaf Cafe"
    neutral = work / "neutral"
    neutral.mkdir()

    def launch(binary, arguments, environment, cwd, timeout):
        prefix = [] if target == "windows-x64" else ["xvfb-run", "-a"]
        log = neutral / "startup.log"
        log.unlink(missing_ok=True)
        output = run([*prefix, binary, "--log-file", log, *arguments], cwd, environment, timeout)
        if log.is_file():
            output += log.read_text(encoding="utf-8", errors="replace")
        require(not any(line.startswith(("ERROR:", "SCRIPT ERROR:", "FATAL:"))
                        for line in output.splitlines()), output[-6000:])
        return output

    return exercise(extracted / TARGETS[target][2], runtime, neutral, data=runtime_data, launch=launch)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", choices=("windows-x64", "linux-x64"), required=True)
    parser.add_argument("--retain", required=True, type=Path)
    args = parser.parse_args()
    target = args.target
    require_native(target)
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    tree = subprocess.check_output(["git", "rev-parse", "HEAD^{tree}"], cwd=ROOT, text=True).strip()
    require(sha == os.environ["EXPECTED_SHA"] and not subprocess.check_output(
        ["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT), "Expected clean, exact source")
    lock = json.loads((ROOT / "tools/ci/toolchain.json").read_bytes())
    lock["native_editors"] = json.loads((ROOT / "tools/ci/desktop-toolchain.json").read_bytes())
    with tempfile.TemporaryDirectory(prefix="little-leaf-native-") as scratch:
        work = Path(scratch)
        with (work / "source.zip").open("xb") as archive:
            subprocess.run(["git", "archive", "--format=zip", sha, "game"], cwd=ROOT,
                           stdout=archive, check=True, timeout=120)
        with zipfile.ZipFile(work / "source.zip") as archive:
            archive.extractall(work)
        game = work / "game"
        notice = ROOT / "docs/art-audio/third-party" / NOTICE
        shutil.copyfile(notice, game / NOTICE)
        env, data = profile(work / "builder", target)
        editor = pin_tools(lock, target, work, data)
        require(run([editor, "--version"], work, env, 45).strip() == ENGINE, "Unrecognized editor")
        staged = work / "staged"
        staged.mkdir()
        _, preset, executable = TARGETS[target]
        common = [editor, "--headless", "--path", game]
        run([*common, "--editor", "--import"], work, env, 420)
        run([*common, "--export-release", preset, staged / executable], work, env, 420)
        (staged / executable).chmod(0o755)
        shutil.copyfile(notice, staged / NOTICE)
        download(ENGINE_COPYRIGHT_URL, ENGINE_COPYRIGHT_SHA256, staged / ENGINE_COPYRIGHT)
        package = work / "download.zip"
        with zipfile.ZipFile(package, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=1) as archive:
            for name in sorted((executable, "LittleLeafCafe.pck", NOTICE, ENGINE_COPYRIGHT)):
                archive.write(staged / name, name)
        original = digest(package)
        extracted = work / "extracted"
        before = inventory(package, target, extract=extracted)
        require((extracted / NOTICE).read_bytes() == notice.read_bytes(), "Packaged notice differs")
        notices = check_pack(extracted / "LittleLeafCafe.pck", game)
        shutil.rmtree(game)
        frames = exercise_x64(extracted, target, work)
        require(digest(package) == original
                and {p.relative_to(extracted).as_posix(): digest(p) for p in extracted.rglob("*") if p.is_file()}
                == {name: member["sha256"] for name, member in before.items()}, "Tested package changed")
        retain(args.retain, package, target, ROOT, sha, tree, frames, notices)
        print(f"Desktop smoke passed for {target} with rendered frames {frames} and archive {original}")


if __name__ == "__main__":
    main()

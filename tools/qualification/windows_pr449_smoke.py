"""Exact public source, runner-local outputs only. Do not add an artifact step."""
import argparse
import contextlib
import uuid
import hashlib
import json
import mmap
import os
from pathlib import Path
import platform
import re
import shutil
import struct
import subprocess
import tempfile
import urllib.request
import zipfile

SOURCE = "f85d0ec93c87e5d4eb6fac029f027238e68a0c4b"
TREE = "84836dd6ad66d58ab8ee0c4cd2e4866399a1c764"
PRESET = "0014d3e1fa685153de25e1690fb1a03d1bb7be2b"
SCRATCH_REF = "refs/heads/scratch/windows-pr449-f85d0ec9-no-upload"
REPO = "yiyousiow000814/little-leaf"
OVERLAY = {
    ".github/workflows/windows-pr449-private-smoke.yml",
    "tools/qualification/windows_pr449_smoke.py",
    "tools/qualification/windows_pr449_audio_probe.gd",
}
ENGINE = "4.6.3.stable.official.7d41c59c4"
BASE = "https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/"
ED = ("Godot_v4.6.3-stable_win64.exe.zip", "e39986a178d585ce7ac198fb8de6ea436366dc0cc00e594810c2e3e104c04b90")
TPZ = ("Godot_v4.6.3-stable_export_templates.tpz", "3fbe2c0e2dec9d537ab9ec97bcf8da91dcf23357fc51f67092dd068d839290a8")
SAVE = "little_leaf_cafe_layout_motion_v15.json"
ERROR = re.compile(r"(?mi)^(?:SCRIPT ERROR|ERROR|FATAL):")


def ensure(ok, why):
    if not ok:
        raise RuntimeError(why)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def git(source, *args):
    return subprocess.check_output(["git", "-C", str(source), *args], timeout=30).decode().strip()


def extract_member(archive, member, destination):
    with zipfile.ZipFile(archive) as z:
        matched = [info for info in z.infolist() if info.filename == member]
        ensure(len(matched) == 1 and not matched[0].is_dir(), "Invalid archive member")
        with z.open(matched[0]) as source, destination.open("xb") as target:
            shutil.copyfileobj(source, target)


def install(root, asset, members):
    archive = root / asset[0]
    with urllib.request.urlopen(BASE + asset[0], timeout=120) as src, archive.open("xb") as dst:
        shutil.copyfileobj(src, dst)
    ensure(digest(archive) == asset[1], "Official archive hash mismatch")
    for member, dest in members:
        extract_member(archive, member, dest)
    archive.unlink()


def isolated(root):
    env = dict(os.environ)
    for key in ("APPDATA", "LOCALAPPDATA", "USERPROFILE", "TEMP", "TMP"):
        value = root / key
        value.mkdir(parents=True, exist_ok=True)
        env[key] = str(value)
    env["HOME"] = env["USERPROFILE"]
    env.pop("GITHUB_TOKEN", None)
    env.pop("GH_TOKEN", None)
    return env


def godot_command(exe, args, log):
    # Godot stops parsing engine options at the first user-argument separator.
    return [str(exe), "--log-file", str(log), *map(str, args)]


def invoke(exe, args, env, cwd, log, timeout=120):
    command = godot_command(exe, args, log)
    with log.with_suffix(".process.txt").open("xb") as out:
        proc = subprocess.run(command, cwd=cwd, env=env, stdout=out, stderr=subprocess.STDOUT, timeout=timeout)
    ensure(log.is_file(), "Godot did not produce a startup/export log")
    output = log.read_text(encoding="utf-8", errors="replace")
    ensure(proc.returncode == 0 and not ERROR.search(output), "Godot command failed; no private bytes uploaded")
    return output


def read_pe(path):
    with path.open("rb") as fd:
        ensure(fd.read(2) == b"MZ", "missing DOS header")
        fd.seek(0x3C)
        offset, = struct.unpack("<I", fd.read(4))
        ensure(64 <= offset <= 1 << 20, "bad PE header offset")
        fd.seek(offset)
        ensure(fd.read(6) == b"PE\x00\x00\x64\x86", "not x86-64 PE")


NATIVE_REMAPS = {
    "fallback/native-audio/" + stem + ".ogg.import" for stem in (
        "Cloverlight_R3_NativeLoop", "Fiesta_R4_NativeLoop",
        "Petal_R3_NativeLoop", "Sunshine_Skip_NativeLoop")
}


def pack_inventory(path):
    with path.open("rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as payload:
        magic, fmt, major, minor, patch, flags, base = struct.unpack_from("<4s5IQ", payload)
        ensure(magic == b"GDPC" and fmt in (2, 3) and (major, minor, patch) == (4, 6, 3) and not (flags & ~2), "unsupported pack header")
        directory = struct.unpack_from("<Q", payload, 32)[0] if fmt == 3 else 96
        count, = struct.unpack_from("<I", payload, directory)
        ensure(0 < count < 10000, "implausible pack count")
        cursor = directory + 4
        names = set()
        for _ in range(count):
            length, = struct.unpack_from("<I", payload, cursor)
            cursor += 4
            ensure(0 < length <= 4096, "invalid pack path length")
            name = payload[cursor:cursor+length].rstrip(b"\0").decode().removeprefix("res://")
            cursor += length
            offset, size, md5, entry_flags = struct.unpack_from("<QQ16sI", payload, cursor)
            cursor += 36
            start = base + offset
            ensure(not entry_flags and 0 <= start <= start + size <= len(payload), "invalid pack member range or flags")
            ensure(name not in names and all(part not in ("", ".", "..") for part in name.split("/")) and not set(name) & set(":\\"),
                   "duplicate or unsafe resource path")
            ensure(name.split("/")[0] not in {"qa", "qa-evidence", "evidence", "tests", "wip", "export_templates", "diagnostics"},
                   "unexpected non-game content")
            if name.startswith("fallback/"):
                ensure(name in NATIVE_REMAPS, "unexpected fallback payload")
            ensure(hashlib.md5(payload[start:start+size], usedforsecurity=False).digest() == md5, "pack resource checksum mismatch")
            names.add(name)
        ensure("project.binary" in names and "data/release_notes.json" in names and any(n.endswith("-main.scn") for n in names),
               "essential runtime files are missing")
        ensure(NATIVE_REMAPS <= names, "required native audio remaps are missing")
        return {"count": count, "paths_sha256": hashlib.sha256(json.dumps(sorted(names), ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()}


def exercise(exe, neutral, root):
    env = isolated(root / "fresh-and-reopen")
    arguments = ["--audio-driver", "Dummy"]
    fresh = invoke(exe, [*arguments, "--headless", "--quit-after", 60], env, neutral, root / "startup.log", timeout=45)
    ensure("NATIVE_READY" in fresh, "ordinary packaging startup marker missing")
    app = Path(env["APPDATA"]) / "Godot" / "app_userdata" / "Little Leaf Cafe"
    diagnostics = app / "diagnostics" / "runtime_diagnostics.json"
    save = app / SAVE

    def capture(logfile):
        diagnostics.unlink(missing_ok=True)
        # Use the shipped opt-in capture path; it saves to the isolated profile.
        text = invoke(exe, [*arguments, "--quit-after", 660, "--", "--capture-diagnostics"], env, neutral, root / logfile, timeout=70)
        ensure("NATIVE_READY" in text and "Diagnostic screenshot saved" in text and diagnostics.is_file(), "rendered save marker missing (hosted display/GL may be unavailable)")
        ensure(save.is_file() and save.stat().st_size <= 1048576, "synthetic first save missing or oversized")
        report = json.loads(diagnostics.read_text(encoding="utf-8"))
        ensure(report["rendered_frames"] > 0, "renderer didn't present frames")
        return report

    capture("synthetic-save.log")
    state = json.loads(save.read_text(encoding="utf-8"))
    ensure(state.get("schema") == "little_leaf_reconstructed_cafe" and type(state.get("coins")) in (int, float), "invalid synthetic progress")
    marker = 79317
    ensure(state["coins"] != marker, "marker collides with new game")
    state["coins"] = marker
    # Only this local disposable synthetic save is modified.
    save.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
    reloaded = capture("synthetic-reopen.log")
    ensure(reloaded["coins"] == marker, "cold reopen did not read exact synthetic marker")
    ensure(json.loads(save.read_text(encoding="utf-8"))["coins"] == marker, "native write after reopen lost marker")


def verify_scratch_harness(source):
    env = os.environ
    ensure(env.get("GITHUB_ACTIONS") == "true" and env.get("GITHUB_EVENT_NAME") == "push"
           and env.get("GITHUB_REPOSITORY") == REPO and env.get("GITHUB_REF") == SCRATCH_REF
           and env.get("GITHUB_RUN_ATTEMPT") == "1", "wrong hosted event scope")
    event = json.loads(Path(env["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    sha = env.get("GITHUB_SHA")
    ensure(event.get("ref") == SCRATCH_REF and event.get("before") == "0" * 40 and event.get("after") == sha
           and event.get("created") is True and event.get("deleted") is False and event.get("forced") is False,
           "only a normal first push creating the exact scratch branch is allowed")
    ensure(git(source, "rev-list", "--parents", "-n", "1", "HEAD").split() == [sha, SOURCE]
           and git(source, "rev-parse", "HEAD^{commit}") == sha and git(source, "rev-parse", SOURCE + "^{tree}") == TREE,
           "scratch commit must have the exact qualified source as its only parent")
    rows = git(source, "diff", "--name-status", "--no-renames", SOURCE, "HEAD").splitlines()
    ensure(len(rows) == len(OVERLAY) and set(rows) == {"A\t" + name for name in OVERLAY},
           "scratch commit is not the exact three-file, additions-only harness")
    ensure(not git(source, "status", "--porcelain"), "scratch checkout is not clean")
    ensure(git(source, "rev-parse", SOURCE + ":game/export_presets.cfg") == PRESET, "wrong preset blob")
    return sha


HEAD = "f85d0ec93c87e5d4eb6fac029f027238e68a0c4b"
EXPECTED = {
    "cloverlight-phrasefix-r3": "res://fallback/native-audio/Cloverlight_R3_NativeLoop.ogg",
    "petal-promenade-clarinet-main-r3": "res://fallback/native-audio/Petal_R3_NativeLoop.ogg",
    "fiesta-en-flor-trumpet-throughout-r4": "res://fallback/native-audio/Fiesta_R4_NativeLoop.ogg",
    "sunshine-skip-176-new-theme": "res://fallback/native-audio/Sunshine_Skip_NativeLoop.ogg",
}
ENTER = "WINDOWS_PACK_DRIVER_ENTERED"
PASS = "WINDOWS_PACK_AUDIO_PASS "


def verify(log, *, code, actual, package):
    expected = dict(sha=HEAD, tree=TREE, preset_blob=PRESET, engine=ENGINE)
    if actual != expected:
        raise ValueError("wrong source, preset or engine identity")
    if type(code) is not int or code != 0:
        raise ValueError("driver failed")
    before, after = package
    required = {"zip", "exe", "pck"}
    if (set(before) != required or before != after or
            any(not isinstance(h, str) or re.fullmatch(r"[0-9a-f]{64}", h) is None for h in before.values())):
        raise ValueError("package bytes or identities changed")
    lines = log.splitlines()
    if lines.count(ENTER) != 1 or any(re.match(r"^(?:SCRIPT ERROR|ERROR|FATAL|WINDOWS_PACK_DRIVER_FAILURE):", l) for l in lines):
        raise ValueError("driver not uniquely entered or recorded an error")
    reports = [l[len(PASS):] for l in lines if l.startswith(PASS)]
    if len(reports) != 1:
        raise ValueError("missing/duplicate report")
    report = json.loads(reports[0], object_pairs_hook=unique_object)
    want = {i: dict(path=p, **{"class": "AudioStreamOggVorbis"}, loop=True, offset=0.0) for i, p in EXPECTED.items()}
    if report != want or any(x.get("loop") is not True or type(x["offset"]) not in (int, float) for x in report.values()):
        raise ValueError("missing catalog row, MP3 fallback, wrong resource identity or loop state")
    return 4


def unique_object(pairs):
    result = dict(pairs)
    if len(pairs) != len(result):
        raise ValueError("duplicate report field")
    return result


@contextlib.contextmanager
def blocked_game_egress(programs):
    group = "LittleLeafSmoke-" + uuid.uuid4().hex
    env = dict(os.environ, LL_FIREWALL_GROUP=group, LL_BLOCK_PROGRAMS=json.dumps([str(p) for p in programs]))
    install_rules = r"""
$ErrorActionPreference = 'Stop'
$profiles = @(Get-NetFirewallProfile -PolicyStore ActiveStore)
if ($profiles.Count -lt 3 -or @($profiles | Where-Object { $_.Enabled -ne 'True' }).Count -ne 0) { throw 'Firewall profiles inactive' }
$programs = @(ConvertFrom-Json $env:LL_BLOCK_PROGRAMS)
foreach ($program in $programs) {
    New-NetFirewallRule -Name "$($env:LL_FIREWALL_GROUP)-$([IO.Path]::GetFileName($program))" -DisplayName $env:LL_FIREWALL_GROUP -Group $env:LL_FIREWALL_GROUP -Enabled True -Profile Any -Direction Outbound -Action Block -Program $program | Out-Null
}
$rules = @(Get-NetFirewallRule -PolicyStore ActiveStore -Group $env:LL_FIREWALL_GROUP)
if ($rules.Count -ne $programs.Count -or @($rules | Where-Object { $_.Enabled -ne 'True' -or $_.Direction -ne 'Outbound' -or $_.Action -ne 'Block' }).Count -ne 0) { throw 'Required outbound block inactive' }
$actual = @($rules | Get-NetFirewallApplicationFilter | ForEach-Object { $_.Program })
foreach ($program in $programs) { if ($actual -notcontains $program) { throw 'Wrong application filter' } }
"""
    remove_rules = r"""
$ErrorActionPreference = 'Stop'
Get-NetFirewallRule -Group $env:LL_FIREWALL_GROUP -ErrorAction SilentlyContinue | Remove-NetFirewallRule
"""
    try:
        subprocess.run(["pwsh", "-NoProfile", "-NonInteractive", "-Command", install_rules], env=env, check=True, timeout=45)
        yield
    finally:
        subprocess.run(["pwsh", "-NoProfile", "-NonInteractive", "-Command", remove_rules], env=env, check=True, timeout=30)


def run_audio_probe(editor, driver, pack, neutral, root, actual, archive, exe, expected):
    isolated_env = isolated(root / "audio-probe-profile")
    args = ["--headless", "--audio-driver", "Dummy", "--main-pack", pack, "--script", driver]
    log = root / "audio-probe.log"
    with (root / "audio-probe.stdout").open("xb") as out:
        process = subprocess.run(godot_command(editor, args, log), cwd=neutral, env=isolated_env,
                                 stdout=out, stderr=subprocess.STDOUT, timeout=45)
    stdout = (root / "audio-probe.stdout").read_text(encoding="utf-8", errors="replace")
    engine_log = log.read_text(encoding="utf-8", errors="replace")
    ensure(not ERROR.search(engine_log), "Godot audio probe recorded an engine error")
    return verify(stdout, code=process.returncode, actual=actual,
                  package=(expected, {"zip": digest(archive), "exe": digest(exe), "pck": digest(pack)}))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--scratch", type=Path, required=True)
    args = parser.parse_args()
    source, scratch = args.source.resolve(), args.scratch.resolve()
    ensure(os.name == "nt" and platform.machine().lower() in ("amd64", "x86_64"), "Windows x64 runner required")
    harness_sha = verify_scratch_harness(source)
    ensure(shutil.disk_usage(scratch).free >= 3 * 1024**3, "Need 3 GiB available before official template download")
    with tempfile.TemporaryDirectory(dir=scratch, prefix="ll-windows-pr449-") as directory:
        root = Path(directory)
        staged = root / "staged"
        staged.mkdir()
        snapshot = root / "exact-source.zip"
        subprocess.run(["git", "-C", str(source), "archive", "--format=zip", "-o", str(snapshot), SOURCE, "game"], timeout=120, check=True)
        with zipfile.ZipFile(snapshot) as z:
            names = z.namelist()
            ensure(len(names) == len(set(n.casefold() for n in names)), "source archive contains case-insensitive collision")
            ensure(0 < sum(not n.endswith("/") for n in names) < 10000, "invalid source file count")
            for n in names:
                ensure(n.startswith("game/") and not set(n) & set(":\\") and ".." not in n.split("/"), "unexpected source archive path")
            z.extractall(staged)  # archive of verified local git tree, not remote ZIP
        game = staged / "game"
        ensure(git(source, "hash-object", str(game / "export_presets.cfg")) == PRESET, "staged preset is not the exact checked-in blob")
        neutral = root / "neutral"
        neutral.mkdir()
        env = isolated(root / "editor-profile")
        template_dir = Path(env["APPDATA"]) / "Godot" / "export_templates" / "4.6.3.stable"
        template_dir.mkdir(parents=True)
        editor_filename = "Godot_v4.6.3-stable_win64_console.exe"
        gui_filename = "Godot_v4.6.3-stable_win64.exe"
        editor = root / editor_filename
        install(root, ED, [(editor_filename, editor), (gui_filename, root / gui_filename)])
        version = subprocess.check_output([str(editor), "--version"], cwd=neutral, env=env, text=True, timeout=30).strip()
        ensure(version == ENGINE, "editor version mismatch")
        install(root, TPZ, [("templates/windows_release_x86_64.exe", template_dir / "windows_release_x86_64.exe")])
        build = root / "build"
        build.mkdir()
        exe, pack = (build / "LittleLeafCafe.exe", build / "LittleLeafCafe.pck")
        unpack = root / "unpack"
        unpack.mkdir()
        unpack_exe = unpack / exe.name
        unpack_pack = unpack / pack.name
        driver = root / "probe.gd"
        shutil.copyfile(Path(__file__).with_name("windows_pr449_audio_probe.gd"), driver)
        # Block network for the editor and its GUI child before importing/exercising.
        with blocked_game_egress([editor, root / gui_filename]):
            invoke(editor, ["--headless", "--path", game, "--editor", "--import"], env, neutral, root / "import.log", timeout=300)
            invoke(editor, ["--headless", "--path", game, "--export-release", "Windows Desktop x86_64", exe], env, neutral, root / "export.log", timeout=300)
        read_pe(exe)
        inventory = pack_inventory(pack)
        ensure(set(p.name for p in build.iterdir()) == {exe.name, pack.name}, "unexpected export outputs")
        archive = root / "Little-Leaf-Cafe-pr449-windows-x86_64-private.zip"
        member_names = {exe.name, pack.name, "manifest.json"}
        manifest = {"class": "PR 449 Windows exact private smoke, no upload", "sha": SOURCE, "tree": TREE, "preset_blob": PRESET, "scratch_harness_sha": harness_sha, "godot": ENGINE, "pack_inventory": inventory, "members": {p.name: digest(p) for p in (exe, pack)}}
        with zipfile.ZipFile(archive, "x", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            for p in (exe, pack):
                z.write(p, p.name)
            z.writestr("manifest.json", json.dumps(manifest, sort_keys=True))
        with zipfile.ZipFile(archive) as z:
            ensure(len(z.namelist()) == 3 and set(z.namelist()) == member_names and z.testzip() is None, "unexpected ZIP members or data")
            z.extractall(unpack)
        sealed = digest(archive)
        for name, checksum in manifest["members"].items():
            ensure(digest(unpack / name) == checksum, "bad extracted member hash")
        immutable = {"zip": sealed, "exe": digest(unpack_exe), "pck": digest(unpack_pack)}
        shutil.rmtree(staged)
        snapshot.unlink()
        shutil.rmtree(source / "game")
        shutil.rmtree(build)
        ensure(not any(p.exists() for p in (staged, snapshot, source / "game", build)), "project sources still accessible")
        for folder in {neutral, unpack, driver.parent, *neutral.parents, *unpack.parents}:
            ensure(not any((folder / n).exists() for n in ("project.godot", "project.binary", "override.cfg")), "unexpected project or override near runtime")
            ensure(all(p.resolve() == unpack_pack.resolve() for p in folder.glob("*.pck")), "alternate pack near runtime")
        actual = dict(sha=SOURCE, tree=TREE, preset_blob=PRESET, engine=version)
        with blocked_game_egress([editor, root / gui_filename, unpack_exe]):
            # Report startup/save separately even if the external PCK driver is not available.
            exercise(unpack_exe, neutral, root)
            ensure({"zip": digest(archive), "exe": digest(unpack_exe), "pck": digest(unpack_pack)} == immutable, "package changed after startup/save/reopen")
            print("WINDOWS_PR449_STARTUP_PASS", json.dumps({**actual, **immutable, "ordinary_startup": True, "synthetic_save_reopen": True}, sort_keys=True), flush=True)
            selected = run_audio_probe(editor, driver, unpack_pack, neutral, root, actual, archive, unpack_exe, immutable)
        ensure({"zip": digest(archive), "exe": digest(unpack_exe), "pck": digest(unpack_pack)} == immutable, "package changed after both smoke paths")
        print("WINDOWS_PR449_PRIVATE_PASS", json.dumps({**manifest, "archive_bytes": archive.stat().st_size,
              "archive_sha256": sealed, "ordinary_startup": True, "synthetic_save_reopen": True,
              "packaged_desktop_ogg_loops": selected}, sort_keys=True))


if __name__ == "__main__":
    main()

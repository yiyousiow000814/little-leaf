"""One exact-source REL04 smoke. All product bytes stay in runner-local scratch."""
import hashlib
import json
import mmap
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import zipfile

SOURCE = "068c2da00cd622d926573469fd3b79b2e5ea0378"
PRESET = "d7b706a7e5c3b82af2e4a7f02fd918d31fec8103"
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


NATIVE_REMAPS = {
    "fallback/native-audio/" + stem + ".ogg.import" for stem in (
        "Cloverlight_R3_NativeLoop", "Fiesta_R4_NativeLoop",
        "Petal_R3_NativeLoop", "Sunshine_Skip_NativeLoop")
}


def pack_inventory(path, game):
    with path.open("rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as payload:
        magic, fmt, major, minor, patch, flags, base = struct.unpack_from("<4s5IQ", payload)
        ensure(magic == b"GDPC" and fmt in (2, 3) and (major, minor, patch) == (4, 6, 3) and not (flags & ~2), "unsupported pack header")
        directory = struct.unpack_from("<Q", payload, 32)[0] if fmt == 3 else 96
        count, = struct.unpack_from("<I", payload, directory)
        ensure(0 < count < 10000, "implausible pack count")
        required = {
            "data/music_catalog.json",
            "assets/fonts/NOTICE.txt",
            "assets/fonts/Nunito-OFL.txt",
            "assets/ui/wood_hud/icons/LICENSE",
            "assets/audio/NEW_RELEASE_MUSIC_NOTICE.txt",
            "assets/audio/TIMGM6MB_PACKAGE_NOTICE.txt",
            "assets/audio/GeneralUser-GS-LICENSE.txt",
            "assets/audio/MUSIC_PROVENANCE_ADDENDUM.json",
        }
        cursor = directory + 4
        names = set()
        loop_payloads = set()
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
            if name in NATIVE_REMAPS:
                remap = payload[start:start+size].decode()
                target = re.search(r'^path="res://([^"]+\.oggvorbisstr)"$', remap, re.MULTILINE)
                ensure(target is not None, "native loop remap has no imported audio target: " + name)
                loop_payloads.add(target.group(1))
            if name in required:
                ensure(payload[start:start+size] == (game / name).read_bytes(), "packed notice/catalog changed: " + name)
            names.add(name)
        ensure("project.binary" in names and "data/release_notes.json" in names and any(n.endswith("-main.scn") for n in names),
               "essential runtime files are missing")
        ensure(NATIVE_REMAPS | required <= names, "missing desktop loop remap, catalog or notice")
        return {"count": count, "paths_sha256": hashlib.sha256(json.dumps(sorted(names), ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()}



def run(*args, **kwargs):
    return subprocess.run(args, check=True, timeout=300, **kwargs)


def using_offline_profile(profile, *command):
    profile.mkdir(exist_ok=True)
    env = {
        "PATH": "/usr/local/bin:/usr/bin:/bin",
        "LANG": "C.UTF-8",
        "HOME": str(profile),
        "XDG_DATA_HOME": str(profile / "data"),
        "XDG_CONFIG_HOME": str(profile / "config"),
        "XDG_CACHE_HOME": str(profile / "cache"),
        "LIBGL_ALWAYS_SOFTWARE": "1",
    }
    # A new network namespace has no interfaces except loopback, which is down.
    # Run Godot as the unprivileged runner user after the namespace is created.
    sandbox = ["sudo", "-n", "unshare", "--net", "--", "setpriv",
               "--reuid", str(os.getuid()), "--regid", str(os.getgid()), "--init-groups",
               "env", "-i", *(f"{key}={value}" for key, value in env.items())]
    return run(*sandbox, *command, cwd=profile.parent, stdout=subprocess.PIPE,
               stderr=subprocess.STDOUT, text=True)


def godot(exe, profile, *args, rendered=False):
    prefix = ["xvfb-run", "-a", "-s", "-screen 0 1440x1000x24"] if rendered else []
    log = profile.parent / (profile.name + ".log")
    command = [*prefix, exe, "--log-file", log, *args]
    try:
        result = using_offline_profile(profile, *command)
    except subprocess.CalledProcessError as exc:
        print(exc.stdout[-4500:], flush=True)
        raise
    output = log.read_text(encoding="utf-8", errors="replace")
    if ERROR.search(output):
        print(output[-4500:], flush=True)
        raise RuntimeError("Godot emitted an error")
    return output + "\n" + result.stdout


def download(spec, path):
    with urllib.request.urlopen(spec["url"], timeout=120) as response, path.open("xb") as out:
        shutil.copyfileobj(response, out)
    ensure(digest(path) == spec["sha256"], "pinned archive hash mismatch")


def license_file(name, blob, destination):
    url = "https://raw.githubusercontent.com/godotengine/godot/4.6.3-stable/" + name
    with urllib.request.urlopen(url, timeout=30) as response:
        data = response.read()
    oid = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    ensure(oid == blob, "Godot license source blob changed")
    destination.write_bytes(data)


def packaged_startup(root, exe):
    log = godot(exe, root / "headless", "--headless", "--audio-driver", "Dummy", "--quit-after", "60")
    ensure("NATIVE_READY" in log, "missing headless startup marker")
    profile = root / "rendered"
    app = profile / "data/godot/app_userdata/Little Leaf Cafe"
    report = app / "diagnostics/runtime_diagnostics.json"
    save = app / SAVE

    def capture():
        report.unlink(missing_ok=True)
        log = godot(exe, profile, "--resolution", "1360x880", "--audio-driver", "Dummy",
                    "--quit-after", "660", "--", "--capture-diagnostics", rendered=True)
        ensure("NATIVE_READY" in log and "Diagnostic screenshot saved" in log,
               "rendered capture did not reach runtime")
        ensure(0 < save.stat().st_size < 1048576, "synthetic save missing or oversized")
        data = json.loads(report.read_text())
        ensure(data["rendered_frames"] > 0, "renderer produced no frames")
        return data

    ensure(not save.exists(), "rendered profile was not fresh")
    fresh = capture()
    state = json.loads(save.read_text())
    marker = 79317
    ensure(state.get("schema") == "little_leaf_reconstructed_cafe"
           and type(state.get("coins")) in (int, float) and state["coins"] != marker,
           "wrong synthetic save schema or marker collision")
    state["coins"] = marker
    save.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
    reopened = capture()
    ensure(reopened["coins"] == marker and json.loads(save.read_text())["coins"] == marker,
           "cold reopen did not load and retain synthetic marker")
    return {"fresh_rendered_frames": fresh["rendered_frames"], "cold_reopen_rendered_frames": reopened["rendered_frames"]}


def main():
    harness = Path(sys.argv[1]).resolve()
    ensure(os.uname().machine == "x86_64", "x86_64 runner required")
    ensure(git(harness, "rev-parse", "HEAD^") == SOURCE, "unexpected source parent")
    ensure(git(harness, "rev-parse", SOURCE + ":game/export_presets.cfg") == PRESET, "preset mismatch")
    lock = json.loads(git(harness, "show", SOURCE + ":tools/ci/toolchain.json"))
    with tempfile.TemporaryDirectory(prefix="ll-rel04-", dir=os.environ["RUNNER_TEMP"]) as scratch:
        root = Path(scratch)
        snapshot = root / "source.tar"
        aa = "docs/art-audio/third-party/GODOT-AA-LICENSE.txt"
        run("git", "-C", harness, "archive", "--format=tar", "-o", snapshot, SOURCE, "game", aa)
        with tarfile.open(snapshot) as tar:
            tar.extractall(root, filter="data")
        game = root / "game"
        ensure(git(harness, "hash-object", str(game / "export_presets.cfg")) == PRESET, "staged preset mismatch")
        editor_zip, templates_zip = root / "editor.zip", root / "templates.tpz"
        download(lock["godot"], editor_zip)
        download(lock["templates"], templates_zip)
        editor = root / "godot"
        extract_member(editor_zip, lock["godot"]["member"], editor)
        editor.chmod(0o755)
        editor_profile = root / "editor-profile"
        version = using_offline_profile(editor_profile, editor, "--version").stdout.strip()
        ensure(version.startswith(lock["godot"]["runtime_prefix"]), "editor version mismatch")
        template_dir = editor_profile / "data/godot/export_templates" / (lock["godot"]["version"] + ".stable")
        template_dir.mkdir(parents=True)
        template = "linux_release.x86_64"
        extract_member(templates_zip, f"templates/{template}", template_dir / template)
        archive_members = ["LittleLeafCafe.x86_64", "LittleLeafCafe.pck", "GODOT-AA-LICENSE.txt",
                           "GODOT-LICENSE.txt", "GODOT-COPYRIGHT.txt"]
        with zipfile.ZipFile(templates_zip) as templates:
            accesskit = "libaccesskit.x86_64.so"
            if f"templates/{accesskit}" in templates.namelist():
                extract_member(templates_zip, f"templates/{accesskit}", template_dir / accesskit)
                archive_members.append(accesskit)

        build = root / "build"
        build.mkdir()
        exe, pack = (build / name for name in archive_members[:2])
        godot(editor, editor_profile, "--headless", "--path", game, "--editor", "--import")
        godot(editor, editor_profile, "--headless", "--path", game, "--export-release", "Linux Desktop x86_64", exe)
        shutil.copyfile(root / aa, build / "GODOT-AA-LICENSE.txt")
        license_file("LICENSE.txt", "0e3ba08d6b2e8cf435241829c96f10b74e4356fe", build / "GODOT-LICENSE.txt")
        license_file("COPYRIGHT.txt", "b07aaa42be2ad34862c8196f642381845f8d58ec", build / "GODOT-COPYRIGHT.txt")
        ensure(set(p.name for p in build.iterdir()) == set(archive_members), "unexpected export output")
        hashes = {name: digest(build / name) for name in archive_members}

        archive = root / "Little-Leaf-Cafe-Linux-x86_64.tar.gz"
        with tarfile.open(archive, "x:gz", compresslevel=3) as tar:
            for name in archive_members:
                tar.add(build / name, arcname=name)
        extracted = root / "extracted"
        archive_hash = digest(archive)
        with tarfile.open(archive) as tar:
            ensure([member.name for member in tar] == archive_members
                   and all(member.isfile() for member in tar.getmembers()), "unexpected tar members")
            tar.extractall(extracted, filter="data")
        extracted_exe = extracted / exe.name
        with extracted_exe.open("rb") as binary:
            header = binary.read(64)
        ensure(header[:7] == b"\x7fELF\x02\x01\x01" and struct.unpack_from("<H", header, 18)[0] == 62,
               "extracted executable is not little-endian ELF64 x86-64")
        ensure(extracted_exe.stat().st_mode & 0o111 == 0o111 and os.access(extracted_exe, os.X_OK),
               "archive lost executable mode")
        ensure(hashes == {name: digest(extracted / name) for name in archive_members}, "extracted bytes changed")
        inventory = pack_inventory(extracted / pack.name, game)
        metadata = {
            "source": SOURCE, "tree": git(harness, "rev-parse", SOURCE + "^{tree}"),
            "preset_blob": PRESET, "editor_version": version,
            "editor_archive_sha256": lock["godot"]["sha256"],
            "templates_archive_sha256": lock["templates"]["sha256"],
            "linux_template_sha256": digest(template_dir / template),
            "archive_sha256": archive_hash, "members_sha256": hashes,
            "executable_mode": oct(extracted_exe.stat().st_mode & 0o777),
            "architecture": "ELF64 x86-64", "pck_inventory": inventory,
            "packed_desktop_ogg_remaps": len(NATIVE_REMAPS),
        }
        print("REL04_PACKAGE " + json.dumps(metadata, sort_keys=True), flush=True)
        result = packaged_startup(root, extracted_exe)
        ensure(archive_hash == digest(archive) and hashes == {name: digest(extracted / name) for name in archive_members},
               "archive or extracted bytes changed during test")
        print("REL04_RUNTIME_PASS " + json.dumps(result | {
            "archive_sha256": archive_hash, "headless_fresh_start": True,
            "rendered_driver": "Xvfb / Mesa software GL", "synthetic_save_and_cold_reopen": True,
            "audio_driver": "Dummy", "network": "isolated",
        }, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()

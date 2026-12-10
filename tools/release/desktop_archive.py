"""Verify the original desktop downloads and their bound smoke receipts."""

import hashlib
import re
import stat
import struct
import zipfile
from pathlib import PurePosixPath

from .firebase_release_gate import require

MACOS_TARGET = "macos-arm64"
MACOS_DEVELOPER_ID = "Developer ID Application"
MACOS_AD_HOC = "ad hoc verified"

TARGETS = {
    "windows-x64": ("windows-2025", "Windows Desktop x86_64", "LittleLeafCafe.exe"),
    MACOS_TARGET: ("macos-15", "macOS ARM64", None),
    "linux-x64": ("ubuntu-24.04", "Linux Desktop x86_64", "LittleLeafCafe.x86_64"),
}
NOTICE = "GODOT-AA-LICENSE.txt"
# The AA attribution already embeds the official MIT license verbatim.
# The separate upstream register covers engine and bundled third-party attributions.
ENGINE_COPYRIGHT = "GODOT-COPYRIGHT.txt"
ENGINE_COPYRIGHT_URL = (
    "https://raw.githubusercontent.com/godotengine/godot/"
    "35e80b3a8822a9df9be390814b62f44c0a9c69e8/COPYRIGHT.txt"
)
ENGINE_COPYRIGHT_SHA256 = "b3330849267d56ddd3d62a513817506606c2195034411fe05859f0140bff9d8a"
DIGEST = r"[0-9a-f]{64}"
SHA = r"[0-9a-f]{40}"
MAX_ARCHIVE = 1024 ** 3
TOOLCHAIN_FILES = ("tools/ci/toolchain.json", "tools/ci/desktop-toolchain.json")


def toolchain_digest(core, desktop):
    hashes = (hashlib.sha256(data).digest() for data in (core, desktop))
    return hashlib.sha256(b"".join(hashes)).hexdigest()


def source_toolchain(root):
    return toolchain_digest(*(root.joinpath(path).read_bytes() for path in TOOLCHAIN_FILES))



def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def architecture(stream, target):
    start = stream.read(64)
    if target == "windows-x64":
        require(start[:2] == b"MZ" and len(start) == 64, "Missing Windows executable header")
        offset, = struct.unpack_from("<I", start, 60)
        require(64 <= offset <= 4096, "Invalid PE header offset")
        stream.read(offset - 64)
        header = stream.read(26)
        return header[:6] == b"PE\0\0\x64\x86" and header[24:] == b"\x0b\x02"
    if target == "linux-x64":
        return (start[:7] == b"\x7fELF\x02\x01\x01" and start[16:18] in (b"\x02\0", b"\x03\0")
                and start[18:20] == b"\x3e\0")
    return start[:8] == b"\xcf\xfa\xed\xfe\x0c\0\0\x01"


def inventory(path, target, *, extract=None):
    """Hash every regular member and validate the player entry before extracting."""
    require(target in TARGETS and path.stat().st_size <= MAX_ARCHIVE, "Unsupported desktop archive")
    with zipfile.ZipFile(path) as archive:
        members = {}
        seen = set()
        total = 0
        for entry in archive.infolist():
            name = entry.filename.removesuffix("/")
            member = PurePosixPath(name)
            mode = entry.external_attr >> 16
            kind = stat.S_IFMT(mode)
            require(name and member.as_posix() == name and not member.is_absolute()
                    and not set(member.parts) & {"..", "."} and not re.search(r'[\\:\x00-\x1f]', name)
                    and name.casefold() not in seen and not entry.flag_bits & 1
                    and kind in (0, stat.S_IFDIR if entry.is_dir() else stat.S_IFREG),
                    "Invalid or duplicate desktop ZIP member")
            seen.add(name.casefold())
            if not entry.is_dir():
                total += entry.file_size
                require(total <= MAX_ARCHIVE, "Desktop archive expanded beyond its bound")
                members[name] = entry

        executable = TARGETS[target][2]
        if target == "macos-arm64":
            candidates = [name for name in members if re.fullmatch(r"[^/]+\.app/Contents/MacOS/[^/]+", name)]
            require(len(candidates) == 1, "Expected one macOS executable")
            executable = candidates[0]
            contents = executable.rsplit("/", 2)[0]
            packs = [name for name in members if re.fullmatch(re.escape(contents) + r"/Resources/[^/]+\.pck", name)]
            require(len(packs) == 1 and contents + "/Info.plist" in members
                    and contents + "/_CodeSignature/CodeResources" in members,
                    "Missing macOS pack, bundle information or ad hoc signature files")
        else:
            require(set(members) == {executable, "LittleLeafCafe.pck", NOTICE, ENGINE_COPYRIGHT},
                    "Desktop ZIP must contain the executable, matching PCK, and both notices")
        require(executable in members, "Desktop executable is absent")
        if target == "linux-x64":
            member = members[executable]
            require(member.create_system == 3 and stat.S_IMODE(member.external_attr >> 16) == 0o755,
                    "Linux ZIP must preserve the executable's Unix 0755 mode")
        elif target == "macos-arm64":
            require(members[executable].external_attr >> 16 & stat.S_IXUSR, "Executable permission missing")
        with archive.open(members[executable]) as stream:
            require(architecture(stream, target), "Desktop executable has the wrong architecture")
        result = {}
        for name, entry in members.items():
            with archive.open(entry) as stream:
                result[name] = {"bytes": entry.file_size, "sha256": hashlib.file_digest(stream, "sha256").hexdigest()}
            if name == ENGINE_COPYRIGHT and target != "macos-arm64":
                require(result[name]["sha256"] == ENGINE_COPYRIGHT_SHA256, "Wrong engine copyright inventory")
            if extract is not None:
                output = extract.joinpath(*PurePosixPath(name).parts)
                output.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(entry) as stream, output.open("xb") as out:
                    while block := stream.read(1048576):
                        out.write(block)
                output.chmod(0o755 if entry.external_attr >> 16 & stat.S_IXUSR else 0o644)
        return result


def verify_receipt(archive, receipt, target, source, tree, run, attempt, toolchain):
    expected = {
        "schema": "little-leaf-desktop-qualification-v1", "target": target,
        "source_commit": source, "source_tree": tree, "run_id": run,
        "run_attempt": attempt, "toolchain_sha256": toolchain,
        "archive_sha256": digest(archive),
    }
    require(all(receipt.get(key) == value and type(receipt.get(key)) is type(value)
                for key, value in expected.items()), "Desktop smoke source, attempt or original archive differs")
    require(receipt.get("inventory") == inventory(archive, target), "Desktop archive inventory differs")
    frames = receipt.get("rendered_frames")
    require(isinstance(frames, list) and len(frames) == 2
            and all(type(count) is int and count > 0 for count in frames)
            and receipt.get("profile") == "synthetic" and receipt.get("startup") == "passed"
            and receipt.get("cold_reopen") is True and type(receipt.get("notice_count")) is int
            and receipt["notice_count"] > 0, "Desktop runtime or notices are unqualified")
    if target == MACOS_TARGET:
        if receipt.get("signing") == MACOS_DEVELOPER_ID:
            apple_fields = {
                "developer_team_id": r"[A-Z0-9]{10}",
                "notary_submission_id": r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}",
                "notary_submission_sha256": DIGEST,
                "notary_log_sha256": DIGEST,
            }
            require(receipt.get("notarization") == "accepted and stapled" and receipt.get("local_gatekeeper") == "passed"
                    and all(isinstance(receipt.get(key), str) and re.fullmatch(pattern, receipt[key])
                            for key, pattern in apple_fields.items())
                    and receipt["notary_submission_sha256"] != expected["archive_sha256"],
                    "Complete Apple receipt and final ZIP local Gatekeeper check required")
        else:
            require(receipt.get("signing") == MACOS_AD_HOC and receipt.get("notarization") == "not requested",
                    "macOS signing status is ambiguous")
    return expected["archive_sha256"]

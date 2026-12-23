"""Ordinary Play evidence only: inventory a standalone unencrypted Godot 4.6.3 PCK.

The exporter already hashed this file and the existing artifact download verifies its
transport. Only its fixed header and directory are read here; member checksums are
directory metadata, NOT independent content validation or permission to remove a file.
"""
from collections import Counter, defaultdict
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import struct
import sys

MIB = 1 << 20
HEADER = struct.Struct("<4s5I2Q64s")
ENTRY = struct.Struct("<QQ16sI")
GODOT = "4.6.3.stable.official.7d41c59c4"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def take(stream, count):
    value = stream.read(count)
    require(len(value) == count, "Truncated pack structure")
    return value


def number(stream):
    return int.from_bytes(take(stream, 4), "little")


def group(path, imports):
    if path.endswith(".import"):
        return "import metadata"
    if path.startswith(".godot/imported/"):
        match = re.search(r"-([a-f0-9]{32})\.[^/.]+$", path)
        path = imports.get(match[1]) if match else None
        if path is None:
            return "imported; source unmapped"
    if path.startswith("assets/exterior/blossom/"):
        if path.endswith("ExitTurn.png"):
            return "exterior: parking departure"
        if path.endswith("Turn.png"):
            return "exterior: parking arrival"
    parts = path.split("/")
    return "/".join(parts[:2]) if path.startswith("assets/") else parts[0] if len(parts) > 1 else "root"


def inventory(stream, length):
    require(108 <= length <= 4 << 30, "Pack length outside normal evidence envelope")
    stream.seek(0)
    magic, version, major, minor, patch, flags, base, directory, reserved = HEADER.unpack(take(stream, HEADER.size))
    require((magic, version, major, minor, patch, flags, reserved) ==
            (b"GDPC", 3, 4, 6, 3, 2, bytes(64)), "Unsupported standalone normal pack")
    require(HEADER.size <= base <= directory and base % 16 == directory % 16 == 0
            and 4 <= length - directory <= 2 * MIB, "Invalid pack index boundaries")
    stream.seek(directory)
    index = io.BytesIO(take(stream, length - directory))
    count = number(index)
    require(0 < count <= 8192 and count * 44 + 4 <= length - directory, "Invalid member count")
    rows, paths, spans = [], set(), []
    for _ in range(count):
        size = number(index)
        require(0 < size <= 1024 and size % 4 == 0, "Invalid padded path length")
        padded = take(index, size)
        raw = padded.rstrip(b"\0")
        path = raw.decode("utf-8", errors="strict")
        require(0 <= size - len(raw) < 4 and path.isprintable() and ":" not in path and "\\" not in path
                and all(part not in ("", ".", "..") for part in path.split("/"))
                and path not in paths, "Invalid or duplicate project resource path")
        paths.add(path)
        offset, stored, md5, file_flags = ENTRY.unpack(take(index, ENTRY.size))
        offset += base
        require(file_flags == 0 and offset % 16 == 0 and base <= offset <= directory
                and stored <= directory - offset, "Unsupported flags or invalid member extent")
        if stored:
            spans.append((offset, offset + stored))
        rows.append([path, offset, stored, md5.hex() if md5 != bytes(16) else None])
    require(index.tell() == length - directory, "Unexpected pack directory suffix")
    end = base
    for lo, hi in sorted(spans):
        require(lo >= end, "Overlapping pack extents")
        end = hi

    # Godot uses this hash of the SOURCE PATH in imported filenames. It is not a content digest.
    imports = {}
    for path in paths:
        if path.endswith(".import"):
            src = path[:-7]
            key = hashlib.md5(("res://" + src).encode(), usedforsecurity=False).hexdigest()
            require(key not in imports, "Ambiguous source path for import classification")
            imports[key] = src
    totals, hints = defaultdict(lambda: [0, 0]), Counter()
    for path, _, stored, declared in rows:
        acc = totals[group(path, imports)]
        acc[0] += 1
        acc[1] += stored
        if stored and declared:
            hints[(stored, declared)] += 1
    content = sum(row[2] for row in rows)
    return {"schema": 1, "file": "index.pck", "pck_bytes": length, "file_base": base,
            "directory_offset": directory, "directory_bytes": length - directory,
            "pck_bytes_read": HEADER.size + length - directory, "member_count": count,
            "member_stored_bytes": content, "header_alignment_and_directory_bytes": length - content,
            "group_columns": ["group", "members", "stored_bytes"],
            "groups": [[k, *v] for k, v in sorted(totals.items(), key=lambda x: (-x[1][1], x[0]))],
            "duplicate_hint_columns": ["stored_bytes", "directory_md5", "members"],
            "duplicate_metadata_hints": sorted([n, d, k] for (n, d), k in hints.items() if k > 1),
            "member_columns": ["path", "absolute_offset", "stored_bytes", "directory_md5_or_null"],
            "members": sorted(rows)}


def fixed(root, relative):
    path = root
    require(path.is_absolute() and not path.is_symlink(), "Invalid runner root")
    for part in relative.split("/"):
        path = path / part
        require(not path.is_symlink(), "Unexpected link in evidence path")
    return path


def write_report(root, commit, run_id, attempt):
    require(re.fullmatch("[0-9a-f]{40}", commit) and all(re.fullmatch("[1-9][0-9]*", v)
            for v in (run_id, attempt)), "Invalid current build identity")
    path = fixed(root, "web-build/web/release-manifest.json")
    require(path.is_file() and 0 < path.stat().st_size <= 2 * MIB, "Invalid normal release manifest")
    with path.open("rb") as f:
        raw_manifest = f.read(2 * MIB + 1)
    require(len(raw_manifest) <= 2 * MIB, "Release manifest grew")
    manifest = json.loads(raw_manifest)
    require((manifest["source_commit"], manifest["workflow_run"], manifest["workflow_attempt"],
             manifest["godot"], manifest["packed_smoke"]) == (commit, run_id, attempt, GODOT, "passed"),
            "Wrong normal Web source, attempt or export")
    entry = manifest["files"]["index.pck"]
    require(type(entry["bytes"]) is int and re.fullmatch("[a-f0-9]{64}", entry["sha256"]),
            "Invalid PCK release manifest entry")
    pck = fixed(root, "web-build/web/index.pck")
    require(pck.is_file(), "Expected regular normal Web PCK")
    with pck.open("rb") as f:
        before = os.fstat(f.fileno())
        require(stat.S_ISREG(before.st_mode) and before.st_size == entry["bytes"], "PCK size mismatch")
        result = inventory(f, before.st_size)
        after = os.fstat(f.fileno())
        require((before.st_size, before.st_mtime_ns, before.st_ctime_ns) ==
                (after.st_size, after.st_mtime_ns, after.st_ctime_ns), "PCK changed during inventory")
    result.update(source_commit=commit, workflow_run=run_id, workflow_attempt=attempt,
                  manifest_pck_sha256=entry["sha256"])
    output = json.dumps(result, separators=(",", ":"), ensure_ascii=False).encode() + b"\n"
    require(len(output) <= MIB, "Inventory report exceeds bounded evidence size")
    target = fixed(root, "browser-evidence/normal-pack-directory/members.json")
    target.parent.mkdir(exist_ok=False, parents=True)
    with target.open("xb") as f:
        f.write(output)


if __name__ == "__main__":
    write_report(Path(sys.argv[1]), os.environ["GITHUB_SHA"], os.environ["GITHUB_RUN_ID"],
                 os.environ["GITHUB_RUN_ATTEMPT"])

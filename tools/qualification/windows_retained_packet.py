"""Offline producer-side seal for an already validated Windows package.

No export, workflow calls, artifact transport, or authority. Call only from
the reviewed supplier, after its canonical inventory and runtime checks.
"""
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
import json
import re
import zipfile


@dataclass(frozen=True)
class PackageBytes:
    archive: bytes
    executable: bytes
    pack: bytes

    def fingerprints(self):
        parts = (self.archive, self.executable, self.pack)
        if not all(type(part) is bytes and part for part in parts):
            raise ValueError("Archive, executable, and pack bytes required")
        return tuple("sha256:" + sha256(part).hexdigest() for part in parts)


@dataclass(frozen=True)
class SmokeSeal:
    """The reviewed harness takes each sample after that phase's real checks."""
    packaged: tuple
    startup: tuple
    cold_reopen: tuple


def _bind_existing_zip(package, inventory):
    """Confirm which extracted pair and manifest the supplier actually tested."""
    files = inventory.get("files")
    if not isinstance(files, dict):
        raise ValueError("Missing canonical embedded inventory")
    executables = [name for name in files if isinstance(name, str) and name.lower().endswith(".exe")]
    if len(executables) != 1:
        raise ValueError("Expected exactly one executable in the inventory")
    exe = executables[0]
    pck = exe[:-4] + ".pck"
    with zipfile.ZipFile(BytesIO(package.archive)) as archive:
        members = archive.infolist()
        by_name = {member.filename: member for member in members}
        if len(members) != len(by_name) or not all(name in by_name for name in
                (exe, pck, "release-manifest.json")):
            raise ValueError("Missing or duplicate bound ZIP members")
        manifest = by_name["release-manifest.json"]
        if manifest.file_size > 1024 * 1024 or json.loads(archive.read(manifest)) != inventory:
            raise ValueError("Inventory does not match the exact retained ZIP")
        for name, observed in ((exe, package.executable), (pck, package.pack)):
            if by_name[name].file_size != len(observed) or archive.read(by_name[name]) != observed:
                raise ValueError("Extracted bytes do not match the exact retained ZIP")


def prepare_retained_packet(package, observations, *, tag, commit, tree,
                            run_id, attempt, inventory, tag_pattern):
    """Return the exact existing inner ZIP, plus a #459 v1 receipt. Never rezip."""
    if not isinstance(tag, str) or not re.fullmatch(tag_pattern, tag):
        raise ValueError("Exact release tag required")
    if not all(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{40}", value)
               for value in (commit, tree)):
        raise ValueError("Exact source commit and tree required")
    if "-pre." in tag and not tag.endswith("." + commit[:8]):
        raise ValueError("Tag source differs")
    if not all(type(value) is int and value > 0 for value in (run_id, attempt)):
        raise ValueError("Positive run and attempt IDs required")
    if not isinstance(inventory, dict) or any(inventory.get(key) != value for key, value in {
        "platform": "windows-x86_64", "tag": tag, "source_commit": commit, "source_tree": tree,
    }.items()):
        raise ValueError("Validated embedded inventory does not bind exact source")
    expected = package.fingerprints()
    _bind_existing_zip(package, inventory)
    if type(observations) is not SmokeSeal or (
            observations.packaged != expected or observations.startup != expected
            or observations.cold_reopen != expected):
        raise ValueError("Package or extracted executable/PCK changed across native checks")
    digest = expected[0]
    receipt = {
        "schema": "little-leaf-windows-qualification-v1", "platform": "windows-x86_64",
        "tag": tag, "source_commit": commit, "run_id": run_id, "run_attempt": attempt,
        "zip_digest": digest,
        "startup": {"status": "passed", "zip_digest": digest},
        "synthetic_save_reopen": {"status": "passed", "zip_digest": digest,
                                  "profile": "synthetic", "cold_reopen": True},
    }
    return package.archive, json.dumps(receipt, sort_keys=True).encode("utf-8")

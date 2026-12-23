"""Retain one verified official Web template as ordinary PR evidence, not a build input."""
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
import zipfile


VERSION = "4.6.3.stable.official.7d41c59c4"
OUTER_URL = "https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_export_templates.tpz"
OUTER_SHA = "3fbe2c0e2dec9d537ab9ec97bcf8da91dcf23357fc51f67092dd068d839290a8"
OUTER_BYTES = 1255918323
NORMAL_MEMBER = "templates/web_nothreads_release.zip"
NORMAL_SHA = "1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9"
THREADED_MEMBER = "templates/web_release.zip"
THREADED_BYTES = 9567847
THREADED_SHA = "1541239534dea19428f7c65bf94e89b2c95e45bdcde92989fd36f46ba85d3bcd"
WASM_BYTES = 37024354
WASM_SHA = "e1196d01376a0bf8cff0fe96c9304c19ecdfd98269dae06c99f5d043914e4a07"
INPUT_DIR = "verified-threaded-template"
PLAY_DIR = "official-threaded-template"
ZIP_NAME = "web_release.zip"
RECEIPT_NAME = "identity.json"
MAX_RECEIPT = 16384
MAX_MANIFEST = 2 << 20


def require(ok, message):
    if not ok:
        raise ValueError(message)


def ordinary_identity(env):
    values = {key: env.get(key, "") for key in ("GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT")}
    require(env.get("GITHUB_EVENT_NAME") == "pull_request"
            and env.get("RETAIN_THREADED_TEMPLATE") == "true"
            and re.fullmatch(r"[0-9a-f]{40}", values["GITHUB_SHA"])
            and re.fullmatch(r"[1-9][0-9]*", values["GITHUB_RUN_ID"])
            and re.fullmatch(r"[1-9][0-9]*", values["GITHUB_RUN_ATTEMPT"]),
            "Exact ordinary pull-request build required")
    return {"source_commit": values["GITHUB_SHA"], "workflow_run": values["GITHUB_RUN_ID"],
            "workflow_attempt": values["GITHUB_RUN_ATTEMPT"], "event": "pull_request"}


def safe_root(root):
    root = Path(root)
    require(root.is_absolute() and root.is_dir() and not root.is_symlink()
            and root.resolve(strict=True) == root, "Unexpected runner evidence root")
    return root


def capture_context(folder, env):
    identity = ordinary_identity(env)
    root = safe_root(env.get("RUNNER_TEMP", ""))
    require(Path(folder) == root / "godot-tools" and not Path(folder).is_symlink(),
            "Retention is restricted to the ordinary Godot tools folder")
    require(not os.path.lexists(root / INPUT_DIR), "Threaded template destination already exists")
    return root, identity


def checked_file(root, relative, cap, exact=None):
    parts = relative.split("/")
    require(all(part not in ("", ".", "..") for part in parts), "Invalid fixed evidence path")
    # Walk directory descriptors without following links, including the
    # manifest parents. O_NONBLOCK and fstat also reject substituted pipes.
    directory = None
    try:
        directory = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        for part in parts[:-1]:
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory)
            os.close(directory)
            directory = child
        fd = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
    except OSError as error:
        raise ValueError("Evidence input path is unavailable or unsafe") from error
    finally:
        if directory is not None:
            os.close(directory)
    with os.fdopen(fd, "rb") as stream:
        st = os.fstat(stream.fileno())
        require(stat.S_ISREG(st.st_mode) and 0 < st.st_size <= cap
                and (exact is None or st.st_size == exact), "Evidence input size/type mismatch")
        data = stream.read(cap + 1)
    require(len(data) == st.st_size and len(data) <= cap, "Evidence input changed while reading")
    return data


def member_info(source, name, cap, exact=None, packed_cap=None):
    rows = [row for row in source.infolist() if row.filename == name]
    require(len(rows) == 1, "Missing or duplicate official archive member")
    row = rows[0]
    mode = stat.S_IFMT(row.external_attr >> 16)
    require(not row.is_dir() and mode in (0, stat.S_IFREG)
            and row.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
            and not row.flag_bits & 1 and 0 < row.file_size <= cap
            and (exact is None or row.file_size == exact)
            and 0 < row.compress_size <= (packed_cap if packed_cap is not None else THREADED_BYTES),
            "Official archive member identity/type/size mismatch")
    return row


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verify_template(raw):
    require(len(raw) == THREADED_BYTES and sha(raw) == THREADED_SHA,
            "Threaded template is not the exact independently pinned official member")
    # The inner ZIP is never extracted or executed. Verify its known runtime
    # member and bounded companion metadata as an independent identity witness.
    with zipfile.ZipFile(io.BytesIO(raw)) as source:
        rows = {name: member_info(source, name, cap, exact) for name, cap, exact in (
            ("godot.wasm", WASM_BYTES, WASM_BYTES),
            ("godot.js", 8 << 20, None),
            ("godot.audio.worklet.js", 8 << 20, None),
            ("godot.audio.position.worklet.js", 8 << 20, None),
        )}
        with source.open(rows["godot.wasm"]) as stream:
            digest = hashlib.sha256()
            size = 0
            while True:
                chunk = stream.read(65536)
                if not chunk:
                    break
                size += len(chunk)
                require(size <= WASM_BYTES, "Threaded Wasm exceeds its pin")
                digest.update(chunk)
        require(size == WASM_BYTES and digest.hexdigest() == WASM_SHA,
                "Threaded Wasm identity mismatch")
    return {"name": "godot.wasm", "bytes": size, "sha256": digest.hexdigest()}


def expected_receipt(identity, wasm):
    return {"schema": "little-leaf.ordinary-threaded-template.v1",
            "identity": identity,
            "outer": {"url": OUTER_URL, "bytes": OUTER_BYTES, "sha256": OUTER_SHA},
            "normal": {"member": NORMAL_MEMBER, "sha256": NORMAL_SHA},
            "threaded": {"member": THREADED_MEMBER, "bytes": THREADED_BYTES, "sha256": THREADED_SHA,
                         "wasm": wasm},
            "scope": "official template evidence only; no threaded export or browser execution"}


def publish_pair(parent, name, raw, receipt, staging_root):
    staging_root = safe_root(staging_root)
    require(parent in (staging_root, staging_root / "browser-evidence")
            and parent.is_dir() and not parent.is_symlink(), "Unexpected evidence parent")
    target = parent / name
    require(not os.path.lexists(target), "Evidence destination already exists")
    # Never expose partial data to an always-run artifact upload. A staged
    # sibling is not included in either workflow's explicit evidence path.
    with tempfile.TemporaryDirectory(prefix=".threaded-template-", dir=staging_root) as folder:
        staging = Path(folder)
        with (staging / ZIP_NAME).open("xb") as out:
            out.write(raw)
        with (staging / RECEIPT_NAME).open("x", encoding="ascii") as out:
            json.dump(receipt, out, indent=2, sort_keys=True, ensure_ascii=True)
            out.write("\n")
        require(not os.path.lexists(target), "Evidence destination appeared unexpectedly")
        os.rename(staging, target)


def capture(source, archive_digest, archive_bytes, normal_digest, root, identity):
    """Called only while the normal install holds its already checksum-verified TPZ."""
    require(archive_digest == OUTER_SHA and archive_bytes == OUTER_BYTES
            and normal_digest == NORMAL_SHA, "Verified installer archive or normal member changed")
    root = safe_root(root)
    row = member_info(source, THREADED_MEMBER, THREADED_BYTES, THREADED_BYTES, 10 << 20)
    with source.open(row) as stream:
        raw = stream.read(THREADED_BYTES + 1)
    wasm = verify_template(raw)
    publish_pair(root, INPUT_DIR, raw, expected_receipt(identity, wasm), root)


def retain_for_play(root, env):
    root = safe_root(root)
    require(root == safe_root(env.get("RUNNER_TEMP", "")), "Unexpected Play runner root")
    identity = ordinary_identity(env)
    artifact_id, artifact_digest = env.get("CI_INPUTS_ID", ""), env.get("CI_INPUTS_DIGEST", "")
    require(re.fullmatch(r"[1-9][0-9]*", artifact_id)
            and re.fullmatch(r"[0-9a-f]{64}", artifact_digest), "Missing exact ordinary input archive binding")
    source = root / INPUT_DIR
    require(source.is_dir() and not source.is_symlink()
            and {item.name for item in source.iterdir()} == {ZIP_NAME, RECEIPT_NAME},
            "Unexpected retained toolchain input contents")
    raw = checked_file(root, INPUT_DIR + "/" + ZIP_NAME, THREADED_BYTES, THREADED_BYTES)
    wasm = verify_template(raw)
    receipt = json.loads(checked_file(root, INPUT_DIR + "/" + RECEIPT_NAME, MAX_RECEIPT))
    require(receipt == expected_receipt(identity, wasm), "Template receipt belongs to another source or toolchain")
    manifest_raw = checked_file(root, "web-build/web/release-manifest.json", MAX_MANIFEST)
    manifest = json.loads(manifest_raw)
    require(all(manifest.get(key) == identity[key] for key in ("source_commit", "workflow_run", "workflow_attempt"))
            and manifest.get("tag") == "" and manifest.get("godot") == VERSION
            and manifest.get("toolchain_verification") == "checksum-pinned-official-archives"
            and manifest.get("packed_smoke") == "passed"
            and manifest.get("web_template_sha256") == NORMAL_SHA
            and manifest.get("toolchain_receipt", {}).get("templates") == {
                "url": OUTER_URL, "archive_sha256": OUTER_SHA, "member": NORMAL_MEMBER,
                "member_sha256": NORMAL_SHA,
            }, "Normal build is not the exact ordinary checksum-pinned export")
    # The existing normal Play action downloads the same immutable full inputs
    # artifact by numeric ID with digest-mismatch=error. No new network action.
    joined = {"schema": "little-leaf.ordinary-play-threaded-template.v1",
              "producer": receipt, "ci_inputs_artifact_id": artifact_id,
              "ci_inputs_artifact_digest": artifact_digest,
              "normal_release_manifest_sha256": sha(manifest_raw)}
    evidence = root / "browser-evidence"
    require(not evidence.is_symlink(), "Unexpected Play evidence directory link")
    evidence.mkdir(exist_ok=True)
    publish_pair(evidence, PLAY_DIR, raw, joined, root)


if __name__ == "__main__":
    require(len(sys.argv) == 2, "Pass only RUNNER_TEMP")
    retain_for_play(Path(sys.argv[1]), os.environ)

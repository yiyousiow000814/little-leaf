"""Prepare and independently verify read-only evidence for a fixed itch entry."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
from datetime import datetime, timezone
from urllib.request import Request, build_opener

from .common_firebase import consume_qualified, embedded_path
from .deploy_firebase_hosting import FRAME_POLICY, ORIGIN, Transport, active_files, release_head
from .release_authority import authorize
from .release_metadata import RELEASE, fixed_itch_path
from .verify_web_destination import NoRedirect
from qualification.reuse_main_ci import GitHub


SCOPE = "trusted-itch-frame"
TARGET = "web-itch-fixed"
HEADERS = (
    "cache-control", "content-security-policy", "content-security-policy-report-only",
    "content-type", "cross-origin-embedder-policy", "cross-origin-opener-policy",
    "cross-origin-resource-policy", "permissions-policy", "x-content-type-options",
    "x-frame-options",
)
REQUIRED_ASSETS = frozenset(("index.html", "index.js", "index.pck", "index.wasm", "hosting-release.json"))
FILE = re.compile(r"[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)+")
IDENTITY = frozenset((
    "target", "scope", "origin", "path", "tag", "tag_object", "version", "source_commit",
    "source_tree", "common_run", "common_attempt", "common_artifact_digest",
    "source_web_manifest_sha256", "variant_run", "variant_attempt", "variant_artifact",
    "variant_artifact_digest", "variant_manifest_sha256",
))
MAX_FILE = 256 * 1024 * 1024
MAX_TOTAL_BYTES = 512 * 1024 * 1024
MAX_FILES = 256
MAX_MANIFEST = 512 * 1024
MAX_MARKER = 64 * 1024


def require(condition, message):
    if not condition:
        raise ValueError(message)


def canonical(data):
    return json.dumps(data, ensure_ascii=True, sort_keys=True, separators=(",", ":"),
                      allow_nan=False).encode("ascii") + b"\n"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def hex_exact(value, length):
    return isinstance(value, str) and re.fullmatch("[0-9a-f]{" + str(length) + "}", value)


def artifact_digest(value):
    return isinstance(value, str) and value.startswith("sha256:") and hex_exact(value[7:], 64)


def positive(value):
    return type(value) is int and value > 0


def _bind_packet(approval, raw):
    require(isinstance(approval, dict) and isinstance(raw, bytes) and 0 < len(raw) <= MAX_MANIFEST
            and digest(raw) == approval.get("fixed_manifest_sha256"),
            "Exact qualified fixed manifest required")
    manifest = json.loads(raw)
    require(isinstance(manifest, dict) and raw == canonical(manifest)
            and set(manifest) == {"schema_version", "identity", "files", "alias"}
            and type(manifest["schema_version"]) is int and manifest["schema_version"] == 1,
            "Invalid canonical fixed manifest")
    identity = manifest["identity"]
    require(isinstance(identity, dict) and set(identity) == IDENTITY and IDENTITY <= set(approval)
            and all(identity[k] == approval[k] and type(identity[k]) is type(approval[k]) for k in IDENTITY),
            "Scoped approval and fixed manifest differ")
    tag, source = identity["tag"], identity["source_commit"]
    require(isinstance(tag, str) and re.fullmatch("v" + RELEASE, tag)
            and tag[1:] == identity["version"] and hex_exact(source, 40)
            and ("-pre." not in tag or tag.rsplit(".", 1)[1] == source[:8])
            and all(hex_exact(identity[k], 40) for k in ("tag_object", "source_tree"))
            and all(hex_exact(identity[k], 64) for k in ("source_web_manifest_sha256", "variant_manifest_sha256"))
            and all(artifact_digest(identity[k]) for k in ("common_artifact_digest", "variant_artifact_digest"))
            and all(positive(identity[k]) for k in ("common_run", "common_attempt", "variant_run", "variant_attempt", "variant_artifact"))
            and identity["common_attempt"] == 1 and identity["target"] == TARGET
            and identity["scope"] == SCOPE and identity["origin"] == ORIGIN.rstrip("/")
            and identity["path"] == fixed_itch_path(tag, source),
            "Exact origin, tag, source, scope, path and attempt required")
    path = identity["path"]
    files, alias = manifest["files"], manifest["alias"]
    require(isinstance(files, dict) and len(files) <= MAX_FILES and REQUIRED_ASSETS <= set(files)
            and all(FILE.fullmatch(name) for name in files), "Invalid or incomplete fixed file inventory")
    for name, record in files.items():
        _check_record(record, provider_file=True)
        if name == "index.html":
            _check_entry_headers(record["headers"])
        if name.endswith(".wasm"):
            require(record["headers"]["content-type"] == ["application/wasm"],
                    "WASM media type differs")
        if name == "hosting-release.json":
            require(record["size"] <= MAX_MARKER and record["headers"]["cache-control"] == ["no-store"],
                    "Release marker must be bounded and use no-store")
    _check_record(alias, provider_file=False)
    _check_entry_headers(alias["headers"])
    require(sum(rec["size"] for rec in files.values()) + alias["size"] <= MAX_TOTAL_BYTES,
            "Fixed entry exceeds the aggregate decoded size limit")
    require(all(alias[k] == files["index.html"][k] for k in ("sha256", "size")),
            "Fixed directory alias must serve the exact index bytes")
    return identity, {path + name: rec for name, rec in files.items()}, alias


def _check_record(record, *, provider_file):
    keys = {"sha256", "size", "headers"} | ({"gzip_sha256"} if provider_file else set())
    require(isinstance(record, dict) and set(record) == keys and positive(record["size"])
            and record["size"] <= MAX_FILE and hex_exact(record["sha256"], 64)
            and (not provider_file or hex_exact(record["gzip_sha256"], 64)),
            "Invalid exact file receipt")
    headers = record["headers"]
    require(isinstance(headers, dict) and set(headers) == set(HEADERS)
            and all(isinstance(values, list) and len(values) <= 1
                    and all(isinstance(value, str) and 0 < len(value) <= 8192
                            and "\r" not in value and "\n" not in value for value in values)
                    for values in headers.values()),
            "Expected complete selected effective header policy")


def _check_entry_headers(headers):
    require(headers["content-security-policy"] == [FRAME_POLICY]
            and not headers["content-security-policy-report-only"]
            and not headers["x-frame-options"]
            and headers["cache-control"] == ["no-cache"],
            "Reviewed itch frame entry header policy differs")


def _public_open(url):
    return build_opener(NoRedirect()).open(Request(url, headers={
        "Cache-Control": "no-cache", "Accept-Encoding": "identity",
    }), timeout=20)


def _verify_payload(open_response, url, record, *, marker_identity=None):
    with open_response(url) as response:
        require(response.status == 200 and response.geturl() == url
                and response.headers.get_all("content-encoding", []) in ([], ["identity"]),
                "Expected direct exact public identity response")
        actual_headers = {name: response.headers.get_all(name, []) for name in HEADERS}
        if "headers" in record:
            require(actual_headers == record["headers"], "Public effective headers differ")
        count, hasher, marker_bytes = 0, hashlib.sha256(), bytearray()
        while block := response.read(min(1024 * 1024, record["size"] - count + 1)):
            count += len(block)
            require(count <= record["size"], "Public payload exceeds qualified size")
            hasher.update(block)
            if marker_identity is not None:
                marker_bytes.extend(block)
        require(count == record["size"] and hasher.hexdigest() == record["sha256"],
                "Public payload bytes differ")
        if marker_identity is not None:
            marker = json.loads(marker_bytes)
            expect = {k: marker_identity[k] for k in ("tag", "version", "source_commit", "source_tree")}
            expect.update(runtime_origin=marker_identity["origin"], runtime_path=marker_identity["path"])
            require(isinstance(marker, dict) and all(marker.get(k) == v for k, v in expect.items()),
                    "Public release marker identity differs")
        return actual_headers


def collect_fixed_entry_evidence(*, read_approved_packet=None, hosting_api=None, open_response=_public_open,
                                 expected_head=None):
    """Observe an approved fixed entry only; caller's authenticated reader owns provenance.

    Reader returns (scoped_approval, exact_canonical_fixed_manifest_bytes) from
    the isolated release coordinator, after revalidating immutable common and
    variant provenance and explicit target approval.
    A caller must never deserialize its authority from public input.
    """
    if read_approved_packet is None or hosting_api is None:
        return {"status": "unavailable", "reason": "fixed-entry authority is not wired"}
    selected = read_approved_packet(TARGET)
    if selected is None:
        return {"status": "unavailable", "reason": "no approved fixed-entry packet"}
    approval, raw = selected
    identity, files, alias = _bind_packet(approval, raw)
    before = release_head(hosting_api)
    require(before is not None, "No active Hosting release")
    require(expected_head is None or before == expected_head, "Approved Hosting release changed before verification")
    inventory = active_files(hosting_api, before["version"])
    path = identity["path"]
    require({k: v for k, v in inventory.items() if k.startswith(path)}
            == {k: v["gzip_sha256"] for k, v in files.items()}, "Active fixed Hosting inventory differs")
    for relative, record in (*files.items(), (path, alias)):
        _verify_payload(open_response, ORIGIN + relative.lstrip("/"), record,
                        marker_identity=identity if relative == path + "hosting-release.json" else None)
    after = release_head(hosting_api)
    require(before == after, "Active Hosting release changed during verification")
    return {"status": "observed-fixed-entry", **identity, "hosting_release": before["release"],
            "hosting_version": before["version"], "fixed_manifest_sha256": digest(raw),
            "asset_inventory_sha256": digest(canonical({"files": files, "alias": alias})),
            "authorization_issued": False, "browser_verified": False}


def _qualified_entry(github_api, qualification_run, variant, *, retained_origin=None):
    manifest_path = variant / "firebase-variant-manifest.json"
    require(type(qualification_run) is int and qualification_run > 0, "Expected one Firebase supplier run")
    if retained_origin is None:
        require(not variant.exists(), "Expected a fresh download directory")
        variant_manifest, origin = consume_qualified(github_api, qualification_run, variant)
    else:
        from .common_firebase import require_origin

        variant_manifest, origin = json.loads(manifest_path.read_bytes()), retained_origin
        require_origin(variant, variant_manifest, origin)
        recovery = origin.get("retained_web_recovery", {})
        require(recovery.get("status") == "original-web-packet-restored"
                and recovery.get("scope", {}).get("target") == "web-itch"
                and recovery.get("manifest_sha256") == digest(manifest_path.read_bytes())
                and origin["run"]["id"] == qualification_run, "Expected the protected exact itch recovery selection")
    raw_variant = manifest_path.read_bytes()
    proof = variant_manifest["common_tag_reuse"]
    common = proof["common"]
    require(common.get("schema_version") == 3 and not variant_manifest.get("delivery_projection"),
            "Expected original unified fixed-entry packet")
    run, artifact = origin["run"], origin["artifact"]
    require(run["run_attempt"] == 1, "Expected the first qualified Firebase supplier attempt")
    runtime_path = embedded_path(common)
    identity = {
        "target": TARGET, "scope": SCOPE, "origin": ORIGIN.rstrip("/"), "path": runtime_path,
        "tag": common["release_tag"], "tag_object": common["release_plan"]["tag_object"],
        "version": common["version"], "source_commit": common["source_commit"], "source_tree": common["source_tree"],
        "common_run": common["common_run_id"], "common_attempt": common["common_attempt"],
        "common_artifact_digest": proof["common_origin"]["artifact"]["digest"],
        "source_web_manifest_sha256": common["web_manifest_sha256"],
        "variant_run": run["id"], "variant_attempt": run["run_attempt"],
        "variant_artifact": artifact["id"], "variant_artifact_digest": artifact["digest"],
        "variant_manifest_sha256": digest(raw_variant),
    }
    return identity, proof["same_page"]["embedded_sha256"]


def _readback_scope(identity, raw, head):
    require(head is not None, "No active Hosting release")
    return {"operation": "verify-itch-prepared-entry",
            "entry": {**identity, "fixed_manifest_sha256": digest(raw)},
            "expected_hosting": head}


def prepare_qualified_fixed_entry(github_api, qualification_run, variant, hosting_api, *, open_response=_public_open,
                                  retained_origin=None):
    """Produce the canonical manifest and a scope for independent review."""
    identity, staged = _qualified_entry(github_api, qualification_run, variant, retained_origin=retained_origin)
    path = identity["path"]
    require(REQUIRED_ASSETS <= staged.keys() and len(staged) <= MAX_FILES
            and all(FILE.fullmatch(name) for name in staged), "Invalid or incomplete fixed file inventory")
    root = variant / "public" / path.strip("/")
    files = {name: {"sha256": sha, "size": (root / name).stat().st_size} for name, sha in sorted(staged.items())}
    alias = dict(files["index.html"])
    require(all(0 < record["size"] <= MAX_FILE for record in files.values())
            and files["hosting-release.json"]["size"] <= MAX_MARKER
            and sum(record["size"] for record in files.values()) + alias["size"] <= MAX_TOTAL_BYTES,
            "Fixed entry exceeds qualified observation size limits")
    before = release_head(hosting_api)
    require(before is not None, "No active Hosting release")
    inventory = active_files(hosting_api, before["version"])
    require({key for key in inventory if key.startswith(path)} == {path + name for name in files},
            "Active fixed Hosting inventory differs")
    for name, record in files.items():
        record["gzip_sha256"] = inventory[path + name]
        record["headers"] = _verify_payload(open_response, ORIGIN.rstrip("/") + path + name, record,
                                            marker_identity=identity if name == "hosting-release.json" else None)
    alias["headers"] = _verify_payload(open_response, ORIGIN.rstrip("/") + path, alias)
    require(release_head(hosting_api) == before, "Active Hosting release changed during observation")
    raw = canonical({"schema_version": 1, "identity": identity, "files": files, "alias": alias})
    scope = _readback_scope(identity, raw, before)
    _bind_packet(scope["entry"], raw)
    return raw, scope


def verify_qualified_fixed_entry(github_api, qualification_run, variant, raw, approval, signature, hosting_api,
                                 *, open_response=_public_open, retained_origin=None):
    """Bind a signed fixed-entry check to the original packet and active revision."""
    identity, staged = _qualified_entry(github_api, qualification_run, variant, retained_origin=retained_origin)
    pin = {**identity, "fixed_manifest_sha256": digest(raw)}
    _, files, _ = _bind_packet(pin, raw)
    require({path.removeprefix(identity["path"]): record["sha256"] for path, record in files.items()} == staged,
            "Signed fixed manifest differs from the exact qualified embedded files")
    head = release_head(hosting_api)
    scope = _readback_scope(identity, raw, head)
    acceptance = authorize(approval, signature, stage="publish", expected_scope=scope,
                           now=datetime.now(timezone.utc))
    observation = collect_fixed_entry_evidence(
        read_approved_packet=lambda target: (pin, raw) if target == TARGET else None,
        hosting_api=hosting_api, open_response=open_response, expected_head=head,
    )
    return {**observation, "readback_approval_sha256": acceptance}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--retained-packet", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="little-leaf-fixed-entry-") as scratch:
        variant, origin = Path(scratch) / "variant", None
        if args.retained_packet:
            variant = args.retained_packet / "variant"
            origin = json.loads((args.retained_packet / "origin.json").read_bytes())
        raw, scope = prepare_qualified_fixed_entry(
            GitHub(os.environ["GH_TOKEN"]), args.run, variant,
            Transport(os.environ["FIREBASE_HOSTING_READ_TOKEN"], read_only=True), retained_origin=origin)
    args.output.mkdir(parents=True)
    (args.output / "fixed-manifest.json").write_bytes(raw)
    (args.output / "readback-scope.json").write_bytes(canonical(scope))


if __name__ == "__main__":
    main()

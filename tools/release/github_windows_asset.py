"""Verify a retained Windows qualification and plan a GitHub Release attachment."""
import argparse
from dataclasses import dataclass
import hashlib
import http.client
import io
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from urllib.parse import urlencode
import zipfile

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from qualification.artifacts import validate_export_inventory
from qualification.reuse_main_ci import GitHub, download_release_artifact
from release.firebase_release_event import extract_tree, peel
from release.firebase_release_gate import REPOSITORY, TAG, hash_value, positive, require, trusted_run

PLATFORM = "windows-x86_64"
PAYLOAD = "windows.zip"
RECEIPT = "windows-receipt.json"


@dataclass(frozen=True)
class Selection:
    tag: str
    commit: str
    tag_object: str
    run_id: int
    attempt: int
    artifact_id: int
    artifact_digest: str

    @property
    def asset_name(self):
        return f"little-leaf-{self.tag}-windows-x86_64.zip"


@dataclass(frozen=True)
class Supplier:
    """Reviewed workflow path and job name, configured by the release coordinator."""
    workflow: str
    job: str


@dataclass(frozen=True)
class ApprovedRelease:
    """Handoff from the existing explicit approval gate, never a CLI input."""
    selection: Selection
    supplier: Supplier
    release_id: int
    asset_digest: str


def _verify_tag(api, selection):
    path = f"git/ref/tags/{selection.tag}"
    require(api.read(path)["object"]["sha"] == selection.tag_object
            and peel(api, selection.tag) == selection.commit
            and api.read(path)["object"]["sha"] == selection.tag_object,
            "Release tag object or commit differs from the approved source")


def _source_tree(api, selection):
    commit = api.read(f"git/commits/{selection.commit}")
    require(isinstance(commit, dict), "Could not bind the exact tagged Git source tree")
    tree = commit.get("tree")
    require(commit.get("sha") == selection.commit and isinstance(tree, dict)
            and hash_value(tree.get("sha"), 40),
            "Could not bind the exact tagged Git source tree")
    return tree["sha"]


def _retained_artifact(api, selection, supplier):
    workflow = api.read("actions/workflows/" + supplier.workflow.rsplit("/", 1)[1])
    require(workflow.get("path") == supplier.workflow and positive(workflow.get("id")),
            "Reviewed Windows qualification workflow differs")
    run_path = f"actions/runs/{selection.run_id}"
    attempt_path = f"{run_path}/attempts/{selection.attempt}"
    run = api.read(attempt_path)
    trusted_run(run, supplier.workflow)
    require(run["id"] == selection.run_id and run["run_attempt"] == selection.attempt
            and run.get("workflow_id") == workflow["id"] and run["head_sha"] == selection.commit
            and run.get("head_branch") == selection.tag,
            "Windows qualification run, attempt, tag or source differs")
    jobs = [job for job in api.pages(attempt_path + "/jobs", "jobs")
            if job.get("name") == supplier.job]
    require(len(jobs) == 1 and jobs[0].get("status") == "completed"
            and jobs[0].get("conclusion") == "success",
            "Reviewed Windows qualification job did not succeed")

    artifact = api.read(f"actions/artifacts/{selection.artifact_id}")
    origin = artifact.get("workflow_run", {})
    require(positive(artifact.get("id")) and artifact["id"] == selection.artifact_id
            and artifact.get("expired") is False
            and artifact.get("digest") == selection.artifact_digest
            and origin.get("id") == selection.run_id and origin.get("head_sha") == selection.commit,
            "Retained Windows artifact identity or digest differs")
    source_tree = _source_tree(api, selection)
    return download_release_artifact(api, artifact), source_tree


def _members(data):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        return archive.namelist()


def _verify_windows_files(root, selection, source_tree):
    manifest = validate_export_inventory(root)
    require(manifest.get("platform") == PLATFORM and manifest.get("source_commit") == selection.commit
            and manifest.get("tag") == selection.tag and manifest.get("source_tree") == source_tree,
            "Windows ZIP inventory identity differs")
    files = manifest["files"]
    executables = [name for name in files if name.lower().endswith(".exe")]
    require(len(executables) == 1, "Expected one Windows executable")
    exe = root / executables[0]
    pack = exe.with_suffix(".pck")
    require(pack.name in files, "Expected the executable's separate Godot pack")
    with exe.open("rb") as binary:
        header = binary.read(64)
        require(len(header) == 64 and header.startswith(b"MZ"), "Expected a Windows PE executable")
        offset = int.from_bytes(header[60:64], "little")
        binary.seek(offset)
        require(offset >= 64 and binary.read(6) == b"PE\0\0\x64\x86",
                "Expected a Windows x86-64 PE executable")
    with pack.open("rb") as binary:
        require(binary.read(4) == b"GDPC", "Expected a Godot PCK member")


def _qualified_zip(api, selection, supplier):
    require(re.fullmatch(TAG, selection.tag)
            and hash_value(selection.commit, 40) and hash_value(selection.tag_object, 40)
            and ("-pre." not in selection.tag or selection.tag.endswith("." + selection.commit[:8]))
            and all(positive(value) for value in (selection.run_id, selection.attempt, selection.artifact_id))
            and re.fullmatch(r"sha256:[0-9a-f]{64}", selection.artifact_digest),
            "Exact tag, commit, run, attempt, artifact ID and digest are required")
    require(re.fullmatch(r"\.github/workflows/[a-zA-Z0-9_.-]+\.ya?ml", supplier.workflow)
            and supplier.job, "Reviewed Windows supplier workflow and job are required")
    _verify_tag(api, selection)
    packet, source_tree = _retained_artifact(api, selection, supplier)
    require(sorted(_members(packet)) == sorted((PAYLOAD, RECEIPT)),
            "Expected only the retained Windows ZIP and its qualification receipt")
    with tempfile.TemporaryDirectory(prefix="little-leaf-windows-") as temporary:
        outer = Path(temporary) / "artifact"
        extract_tree(packet, selection.artifact_digest, outer)
        data = (outer / PAYLOAD).read_bytes()
        digest = "sha256:" + hashlib.sha256(data).hexdigest()
        receipt = json.loads((outer / RECEIPT).read_bytes())
        expected = {
            "schema": "little-leaf-windows-qualification-v1",
            "platform": PLATFORM,
            "tag": selection.tag,
            "source_commit": selection.commit,
            "run_id": selection.run_id,
            "run_attempt": selection.attempt,
            "zip_digest": digest,
            "startup": {"status": "passed", "zip_digest": digest},
            "synthetic_save_reopen": {
                "status": "passed", "zip_digest": digest, "profile": "synthetic", "cold_reopen": True,
            },
        }
        # Compare serialized JSON so true/false cannot stand in for numeric IDs.
        require(json.dumps(receipt, sort_keys=True) == json.dumps(expected, sort_keys=True),
                "Windows receipt, startup or synthetic cold-reopen evidence differs")
        require(all(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*", name)
                    and not name.endswith(".")
                    and not re.fullmatch(r"(?:CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9])",
                                         name.split(".", 1)[0], re.IGNORECASE)
                    for name in _members(data)), "Unsafe Windows ZIP member name")
        inner = Path(temporary) / "windows"
        extract_tree(data, digest, inner)
        _verify_windows_files(inner, selection, source_tree)
    return data, digest


def _destination(api, selection, digest, size):
    _verify_tag(api, selection)
    release = api.read(f"releases/tags/{selection.tag}")
    release_id = release.get("id")
    require(positive(release_id) and release.get("tag_name") == selection.tag
            and release.get("draft") is False, "Expected an existing published Release for the exact tag")
    assets = api.pages(f"releases/{release_id}/assets", None)
    matches = [asset for asset in assets if asset.get("name") == selection.asset_name]
    if not matches:
        return release_id, None
    require(len(matches) == 1 and _matches(matches[0], selection.asset_name, digest, size),
            "Existing asset has conflicting or unverifiable bytes; stop without changing the Release")
    return release_id, matches[0]["id"]


def _matches(asset, name, digest, size):
    return (positive(asset.get("id")) and asset.get("state") == "uploaded" and asset.get("name") == name
            and asset.get("size") == size and asset.get("digest") == digest)


def _upload_asset(token, release_id, name, data):
    # GitHub rejects duplicate asset names. Use POST only, with no redirect or retry.
    connection = http.client.HTTPSConnection("uploads.github.com", timeout=120)
    try:
        path = f"/repos/{REPOSITORY}/releases/{release_id}/assets?" + urlencode({"name": name})
        connection.request("POST", path, body=data, headers={
            "Authorization": "Bearer " + token,
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/octet-stream",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "LittleLeaf-Release",
        })
        response = connection.getresponse()
        require(response.status == 201, f"Asset upload returned HTTP {response.status}; inspect the Release")
        return json.loads(response.read(1024 * 1024))
    finally:
        connection.close()


def attach_windows(api, selection, supplier, *, approval=None, write_token=None):
    """Dry-run by default. A future approved release job must supply the handoff and token."""
    if approval is not None or write_token is not None:
        require(isinstance(approval, ApprovedRelease) and approval.selection == selection
                and approval.supplier == supplier and write_token, "Windows attachment requires the existing explicit release approval")
    data, digest = _qualified_zip(api, selection, supplier)
    release_id, existing = _destination(api, selection, digest, len(data))
    result = {"tag": selection.tag, "release_id": release_id, "name": selection.asset_name,
              "digest": digest, "bytes": len(data), "action": "would-upload"}
    if approval is not None:
        require(approval.release_id == release_id and approval.asset_digest == digest,
                "Approval must bind the exact GitHub Release and Windows ZIP")
    if existing is not None:
        return dict(result, action="no-op", asset_id=existing)
    if approval is None:
        return result

    _verify_tag(api, selection)
    asset = _upload_asset(write_token, release_id, selection.asset_name, data)
    require(_matches(asset, selection.asset_name, digest, len(data)),
            "Upload identity or digest could not be confirmed; inspect the Release")
    confirmed = _destination(api, selection, digest, len(data))
    require(confirmed == (release_id, asset["id"]),
            "Uploaded asset or Release changed during verification; inspect the Release")
    return dict(result, action="uploaded", asset_id=asset["id"])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", required=True, help="Use only read-only API requests")
    for field in ("tag", "commit", "tag-object", "artifact-digest", "workflow", "job"):
        parser.add_argument("--" + field, required=True)
    for field in ("run-id", "attempt", "artifact-id"):
        parser.add_argument("--" + field, type=int, required=True)
    args = parser.parse_args(argv)
    selection = Selection(args.tag, args.commit, args.tag_object, args.run_id, args.attempt,
                          args.artifact_id, args.artifact_digest)
    result = attach_windows(GitHub(os.environ.get("GH_TOKEN")), selection, Supplier(args.workflow, args.job))
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()

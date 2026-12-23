"""Retain only the public normal-Web launcher in ordinary Play evidence."""
import hashlib
import json
import os
from pathlib import Path
import re
import sys

from tools.build.owned_web_pack import OUTPUT, PATCH_ID


def require(value, message):
    if not value:
        raise ValueError(message)


def file_bytes(root, relative, cap):
    path = root
    for part in relative.split("/"):
        path = path / part
        require(not path.is_symlink(), "Unexpected link in normal Web evidence")
    require(path.is_file() and 0 < path.stat().st_size <= cap, "Missing or oversized evidence input")
    with path.open("rb") as handle:
        data = handle.read(cap + 1)
    require(0 < len(data) <= cap, "Input exceeds the evidence limit")
    return data


def retain(root, commit, run_id, attempt):
    require(re.fullmatch(r"[0-9a-f]{40}", commit)
            and re.fullmatch(r"[1-9][0-9]*", run_id)
            and re.fullmatch(r"[1-9][0-9]*", attempt), "Invalid current build identity")
    manifest = json.loads(file_bytes(root, "web-build/web/release-manifest.json", 2 << 20))
    require((manifest["source_commit"], manifest["workflow_run"], manifest["workflow_attempt"])
            == (commit, run_id, attempt), "Launcher manifest is not from this build")
    pack = manifest["owned_boot_pack"]
    entry = manifest["files"]["index.js"]
    require((pack["id"], pack["file"], pack["output_sha256"], entry["sha256"])
            == (PATCH_ID, "index.js", OUTPUT, OUTPUT), "Unexpected normal launcher identity")
    receipt = json.loads(file_bytes(root, "web-build/evidence/pack-handoff-protocol.json", 16384))
    require((receipt["status"], receipt["export_js_sha256"]) == ("passed", OUTPUT),
            "Missing exact launcher protocol receipt")
    payload = file_bytes(root, "web-build/web/index.js", 512 << 10)
    require(entry["bytes"] == len(payload) and hashlib.sha256(payload).hexdigest() == OUTPUT,
            "Normal launcher bytes differ from verified export")
    target = root / "browser-evidence" / "normal-public-launcher"
    require(not target.parent.is_symlink() and not target.is_symlink(), "Invalid evidence destination")
    target.mkdir(parents=True, exist_ok=True)
    require(not list(target.iterdir()), "Evidence destination is not empty")
    with (target / "index.js").open("xb") as handle:
        handle.write(payload)


if __name__ == "__main__":
    retain(Path(sys.argv[1]), os.environ["GITHUB_SHA"], os.environ["GITHUB_RUN_ID"],
           os.environ["GITHUB_RUN_ATTEMPT"])

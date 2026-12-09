"""Read the exact qualified public entry points without publishing or signing in."""

import argparse
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import time
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from .firebase_release_gate import require

FIREBASE = "https://little-leaf-41e5d.firebaseapp.com/"
ITCH = "https://siowyiyou.itch.io/little-leaf"
HEADER = {"Cache-Control": "no-cache"}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise ValueError("Unexpected public entry redirect")


def read(url, limit):
    with build_opener(NoRedirect()).open(Request(url, headers=HEADER), timeout=20) as response:
        data = response.read(limit + 1)
    require(len(data) <= limit, "Public response exceeds its bound")
    return data


class SelectedGame(HTMLParser):
    def __init__(self):
        super().__init__()
        self.sources = set()

    def handle_starttag(self, tag, attrs):
        for attribute, value in attrs:
            if not value or attribute not in ("src", "data-src", "data-iframe"):
                continue
            if attribute != "data-iframe" and tag != "iframe":
                continue
            if value.lstrip().startswith("<iframe"):
                nested = SelectedGame()
                nested.feed(value)
                self.sources.update(nested.sources)
                continue
            url = urlsplit(value)
            if (url.scheme == "https" and url.netloc == "html-classic.itch.zone"
                    and re.fullmatch(r"/html/[1-9][0-9]*/index\.html", url.path)
                    and not url.query and not url.fragment):
                self.sources.add(value)


def verified_entries(target, variant, *, common=None, fetch=read):
    from .common_firebase import embedded_path

    common = common or {}
    subpath = embedded_path(common).lstrip("/")
    unified = common.get("schema_version") == 3
    def same(relative, url):
        path = variant / relative
        size = path.stat().st_size
        require(0 < size <= 256 * 1024 * 1024, "Qualified response exceeds its size limit")
        with path.open("rb") as stream:
            expected = hashlib.file_digest(stream, "sha256").digest()
        received = fetch(url, size)
        require(len(received) == size and hashlib.sha256(received).digest() == expected,
                "Public version or entry bytes differ")

    runtime_files = ("index.js", "index.wasm", "index.pck") if unified else ()
    files = ("hosting-release.json", "index.html", *runtime_files)
    if target == "web-firebase":
        for prefix in ("", subpath):
            for file in files:
                same("public/" + prefix + file, FIREBASE + prefix + file)
        return FIREBASE
    require(target == "web-itch", "Unknown Web destination")
    parser = SelectedGame()
    parser.feed(fetch(ITCH, 2 * 1024 * 1024).decode())
    require(len(parser.sources) == 1, "The public itch page has no unambiguous selected game iframe")
    selected = parser.sources.pop().removesuffix("index.html")
    for name in ("index.html", *runtime_files):
        same("itch-wrapper/" + name, selected + name)
    for file in files:
        same("public/" + subpath + file, FIREBASE + subpath + file)
    return ITCH


def provider_revision(target, receipt, *, hosting=None, itch_status=None):
    """Bind public bytes to the exact provider revision before and after readback."""
    if target == "web-firebase":
        from .deploy_firebase_hosting import active_files, record_digest, release_head
        head = release_head(hosting)
        require(head == {"release": receipt.get("hosting_release"), "version": receipt.get("hosting_version")},
                "Current Firebase release differs from this attempt")
        version = hosting.request("GET", head["version"])
        require(version.get("name") == head["version"] and version.get("status") == "FINALIZED"
                and isinstance(version.get("config"), dict)
                and record_digest(version.get("config")) == receipt.get("candidate_hosting_config_sha256")
                and record_digest(active_files(hosting, head["version"])) == receipt.get("candidate_files_sha256"),
                "Current Firebase version inventory or configuration differs")
        return head

    from .publish_itch import channel, completed
    require(target == "web-itch" and receipt.get("state") in ("completed", "accepted-processing")
            and type(receipt.get("itch_build_id")) is int and receipt["itch_build_id"] > 0,
            "Expected a confirmed itch upload identity")
    status = itch_status()
    current = channel(status)
    require(type(current["uploadId"]) is int and current["uploadId"] > 0
            and current["uploadId"] == receipt.get("expected_itch", {}).get("upload_id")
            and not current.get("pending") and completed(status, receipt["itch_build_id"], receipt["version"]),
            "Expected itch build is not the completed current selection")
    return {"build_id": receipt["itch_build_id"], "upload_id": current["uploadId"], "version": receipt["version"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", choices=("web-itch", "web-firebase"), required=True)
    parser.add_argument("--packet", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--publication-receipt", type=Path)
    args = parser.parse_args()
    origin = json.loads((args.packet / "origin.json").read_bytes())
    variant = args.packet / "variant"
    proof = json.loads((variant / "evidence/common-tag-reuse.json").read_bytes())
    common = proof["common"]
    require(origin.get("common_authenticated") is True and common.get("schema_version") == 3,
            "Unified public readback requires the authenticated unchanged packet")
    from .unified_plan import validate_plan
    plan = validate_plan(common["release_plan"])
    target = args.target
    run, artifact = origin["run"], origin["artifact"]
    report = {
        "target": target, "tag": plan["release_tag"], "tag_object": plan["tag_object"],
        "source_commit": plan["source_commit"], "source_tree": plan["source_tree"],
        "common_run": common["common_run_id"], "status": "awaiting-live-check",
        "manifest_sha256": hashlib.sha256((variant / "firebase-variant-manifest.json").read_bytes()).hexdigest(),
        "qualification_run": run["id"], "qualification_attempt": run["run_attempt"],
        "qualification_artifact": artifact["id"], "qualification_digest": artifact["digest"],
        "publication_run": int(os.environ["GITHUB_RUN_ID"]),
        "publication_attempt": int(os.environ["GITHUB_RUN_ATTEMPT"]),
    }
    receipt = json.loads(args.publication_receipt.read_bytes()) if args.publication_receipt else None
    observe_provider = None
    if receipt is not None and target == "web-firebase":
        from .deploy_firebase_hosting import Transport
        hosting = Transport(os.environ["FIREBASE_HOSTING_ACCESS_TOKEN"], read_only=True)
        observe_provider = lambda: provider_revision(target, receipt, hosting=hosting)
    elif receipt is not None:
        from .publish_itch import TARGET, butler
        observe_provider = lambda: provider_revision(target, receipt, itch_status=lambda: butler("status", TARGET))
    try:
        deadline = time.monotonic() + 90
        while True:
            try:
                before = observe_provider() if observe_provider else None
                url = verified_entries(target, variant, common=common)
                if observe_provider:
                    require(observe_provider() == before, "Provider revision changed during public readback")
                    report["provider_revision"] = before
                report.update(url=url, status="verified")
                break
            except (URLError, OSError, ValueError):
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise
                time.sleep(min(10, remaining))
    finally:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()

"""Read the exact qualified public entry points without publishing or signing in."""

import hashlib
from html.parser import HTMLParser
import json
import re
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


def selected_itch_entry(*, fetch=read):
    parser = SelectedGame()
    parser.feed(fetch(ITCH, 2 * 1024 * 1024).decode())
    require(len(parser.sources) == 1, "The public itch page has no unambiguous selected game iframe")
    return parser.sources.pop()


def observe_public_entries(target, variant, common, *, fetch=read, open_response=None):
    """Hash every served member and record the effective public response headers."""
    from .common_firebase import embedded_path
    from .fixed_entry_evidence import (_check_entry_headers, _public_open, _verify_payload, MAX_FILE,
                                       REQUIRED_ASSETS)
    from .fixed_entry_evidence import canonical

    manifest = json.loads((variant / "firebase-variant-manifest.json").read_bytes())
    inventory = manifest["files"]
    require(common.get("schema_version") == 3, "Public observation requires the exact fixed-entry qualification")
    subpath = embedded_path(common).lstrip("/")
    observed = {}
    total_bytes = 0
    reader = open_response or _public_open

    def surface(prefix, origin, required, *, alias=False, exclude=None):
        files = {path.removeprefix(prefix): sha for path, sha in inventory.items()
                 if path.startswith(prefix) and (exclude is None or not path.startswith(exclude))}
        require(required <= files.keys() and len(files) <= 256, "Incomplete qualified public surface")
        for name, sha in sorted(files.items()):
            item(prefix, name, origin + name, sha)
        if alias:
            item(prefix, "index.html", origin, files["index.html"])

    def item(prefix, name, url, sha):
        nonlocal total_bytes
        require(re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*(?:/[A-Za-z0-9_-][A-Za-z0-9_.-]*)*", name)
                and re.fullmatch(r"[0-9a-f]{64}", sha), "Invalid public member path or digest")
        local = variant / (prefix + name)
        require(local.is_file() and not local.is_symlink(), "Missing qualified public member")
        record = {"sha256": sha, "size": local.stat().st_size}
        total_bytes += record["size"]
        require(0 < record["size"] <= MAX_FILE and total_bytes <= 1024 * 1024 * 1024,
                "Public observation exceeds the qualified size limit")
        headers = _verify_payload(reader, url, record)
        if url.startswith(FIREBASE):
            if name.endswith(".wasm"):
                require(headers["content-type"] == ["application/wasm"], "Public WASM media type differs")
            if prefix == "public/":
                # Hosting treats "/" as a separate alias. The explicit HTML rule
                # applies to the named file, and the marker must never be cached.
                if name == "index.html" and url != FIREBASE:
                    require(headers["cache-control"] == ["no-cache"], "Firebase index.html must use no-cache")
                if name == "hosting-release.json":
                    require(headers["cache-control"] == ["no-store"], "Firebase release marker must use no-store")
        if prefix == "public/" + subpath:
            if name == "index.html":
                _check_entry_headers(headers)
            if name == "hosting-release.json":
                require(headers["cache-control"] == ["no-store"], "Fixed release marker must use no-store")
        observed[url] = {**record, "headers": headers}

    if target == "web-firebase":
        entry = FIREBASE
        surface("public/", FIREBASE, REQUIRED_ASSETS, alias=True, exclude="public/" + subpath)
    else:
        require(target == "web-itch", "Unknown Web destination")
        entry = selected_itch_entry(fetch=fetch)
        surface("itch-wrapper/", entry.removesuffix("index.html"), REQUIRED_ASSETS - {"hosting-release.json"})
    fixed = FIREBASE + subpath
    surface("public/" + subpath, fixed, REQUIRED_ASSETS, alias=True)
    if target == "web-itch":
        require(selected_itch_entry(fetch=fetch) == entry, "Itch selected iframe changed during public readback")
    return {"selected_entry": entry, "fixed_entry": fixed, "served_assets": observed,
            "served_assets_sha256": hashlib.sha256(canonical(observed)).hexdigest()}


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


def revisit_provider(target, previous, *, hosting=None, itch_status=None):
    """Reobserve the exact provider identity from an authenticated publication."""
    basis = previous["current_readback_basis"]
    revision = previous["provider_revision"]
    if target == "web-firebase":
        require(hosting is not None and all(isinstance(basis.get(key), str)
                                          and re.fullmatch(r"[0-9a-f]{64}", basis[key]) for key in
                                          ("candidate_hosting_config_sha256", "candidate_files_sha256")),
                "Current Hosting observation requires the authenticated publication inventory and configuration")
        receipt = dict(basis, hosting_release=revision["release"], hosting_version=revision["version"])
    else:
        require(target == "web-itch" and itch_status is not None, "No authenticated itch status reader")
        receipt = {"state": "completed", "itch_build_id": revision["build_id"], "version": revision["version"],
                   "expected_itch": {"upload_id": revision["upload_id"]}}
    return provider_revision(target, receipt, hosting=hosting, itch_status=itch_status)


def revisit_public(target, previous, variant, common, *, hosting=None, itch_status=None,
                   entries=observe_public_entries):
    revision = revisit_provider(target, previous, hosting=hosting, itch_status=itch_status)
    public = entries(target, variant, common)
    require(all(public[key] == previous.get(key) for key in ("selected_entry", "fixed_entry", "served_assets_sha256")),
            "The live entry, bytes or effective headers differ from the authenticated observation")
    require(revisit_provider(target, previous, hosting=hosting, itch_status=itch_status) == revision,
            "Provider revision changed during public readback")
    return dict(public, provider_revision=revision)

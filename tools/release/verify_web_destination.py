"""Read the exact qualified public entry points without publishing or signing in."""

import argparse
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import tempfile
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
    from .release_authority import canonical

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


def itch_reconciliation(status, receipt, version):
    from .publish_itch import channel

    current = channel(status)
    baseline = receipt["expected_itch"]
    known_id = receipt.get("itch_build_id")
    upload_id = current["uploadId"]
    require(type(baseline.get("upload_id")) is int and type(upload_id) is int and upload_id > 0
            and type(baseline["head"].get("id")) is int,
            "Expected the approved original itch upload slot and baseline")
    if upload_id != baseline["upload_id"]:
        return {"status": "upload-slot-changed"}
    head = current.get("head") or {}
    pending = current.get("pending")
    selected = pending or head
    build_id = selected.get("id")
    if (type(build_id) is int and build_id > 0 and build_id != baseline["head"]["id"]
            and (known_id is None or known_id == build_id) and selected.get("userVersion") == version):
        result = {"provider_revision": {"build_id": build_id, "upload_id": upload_id, "version": version},
                  "original_build_id_confirmed": known_id == build_id}
        if selected.get("state") in ("queued", "processing"):
            return dict(result, status="accepted-processing")
        if not pending and selected.get("state") == "completed":
            return dict(result, status="awaiting-public-bytes")
        return dict(result, status="provider-failed-or-unknown-state")
    if not pending and all(head.get(key) == value for key, value in baseline["head"].items()):
        return {"status": "original-baseline-still-current"}
    return {"status": "channel-changed-or-conflicting"}


def original_publication_receipt(api, target, original_run_id, report, *, following_run=None):
    from .delivery_evidence_custody import RECONCILIATION
    from .delivery_summary import authenticated_attempt, exact_job, exact_run, matches, report_artifact
    from .release_authority import github_publication_review

    _, workflow_path, provider, prefix, title_format = RECONCILIATION[target]
    workflow_file = workflow_path.rsplit("/", 1)[-1]
    receipt_name = "receipt.json" if target == "web-itch" else "firebase-receipt/deployment.json"
    number = report["qualification_run"]
    workflow = api.read("actions/workflows/" + workflow_file)
    require(workflow.get("path") == workflow_path, f"Unexpected {provider} evidence workflow")
    title = title_format.format(number)
    run = authenticated_attempt(api, original_run_id, workflow, title, "workflow_dispatch")
    require(exact_job(api, run, f"unified-{provider}-publication") in ("success", "failure", "cancelled"),
            f"No original protected {provider} publication attempt")

    def require_latest():
        if following_run is not None:
            successor = exact_run(api, workflow_file, title, run["created_at"], event="workflow_dispatch", latest=True)
            require(successor is not None and successor["id"] == following_run
                    and successor["status"] == "in_progress",
                    "The protected recovery dispatch is no longer the newest active publication")
        latest = exact_run(api, workflow_file, title, run["created_at"], event="workflow_dispatch",
                           latest=True, exclude_run=following_run)
        require(latest is not None and latest["id"] == original_run_id,
                f"A newer {provider} publication attempt superseded this receipt")

    require_latest()
    with tempfile.TemporaryDirectory(prefix="little-leaf-publication-receipt-") as scratch:
        folder = report_artifact(api, run, f"little-leaf-{prefix}-{original_run_id}-1", Path(scratch))
        require(folder is not None, f"Original {provider} publication receipt has expired or is missing")
        raw = (folder / receipt_name).read_bytes()
    receipt = json.loads(raw)
    review = github_publication_review(api, original_run_id, run["head_sha"], workflow=run["path"])
    require(matches(receipt.get("protected_review"), review), f"Original {provider} publication review does not match")
    report.update(original_publication_run=original_run_id, original_receipt_sha256=hashlib.sha256(raw).hexdigest(),
                  mutation_performed=False)
    return receipt, require_latest


def reconcile_itch(api, original_run_id, report, common, variant, *, itch_status, fetch=read,
                   observe_public=observe_public_entries):
    from .delivery_summary import require_itch_receipt

    receipt, require_latest = original_publication_receipt(api, "web-itch", original_run_id, report)
    require_itch_receipt(receipt, common, report)
    observed = itch_reconciliation(itch_status(), receipt, common["version"])
    if observed["status"] != "awaiting-public-bytes":
        require_latest()
        report.update(observed)
        return
    public = observe_public("web-itch", variant, common, fetch=fetch)
    require(itch_reconciliation(itch_status(), receipt, common["version"]) == observed,
            "Itch selection changed during reconciliation")
    require_latest()
    report.update(observed, **public, url=ITCH, status="verified")


FIREBASE_CANDIDATE_STATES = ("release-outcome-pending", "published-pending-smoke",
                             "published-pending-hosted-acceptance", "smoke-failed-inspection-required", "already-current")
FIREBASE_BASELINE_STATES = ("original-hosting-baseline-current", "original-hosting-baseline-restored",
                           "original-hosting-baseline-reselected")
FIREBASE_ROLLBACK_ATTEMPTS = ("restore-outcome-pending", "restore-response-unconfirmed", "previous-version-restored")


def firebase_prepared_version_status(receipt, observation):
    """Classify a staged version using only the original signed write's identities."""
    from .deploy_firebase_hosting import VERSION_RE

    version = receipt.get("hosting_version")
    if observation == {} and version is None and receipt.get("status") == "version-create-outcome-pending":
        return "creation-unconfirmed"
    require(isinstance(version, str) and VERSION_RE.fullmatch(version)
            and version != receipt.get("previous_hosting_version")
            and isinstance(observation, dict) and observation.get("version") == version,
            "Prepared Hosting observation belongs to another version")
    state = observation.get("provider_status")
    if state != "FINALIZED":
        require(set(observation) == {"version", "provider_status"}
                and state in ("CREATED", "ABANDONED", "DELETED", "EXPIRED", "NOT_FOUND"),
                "Unknown prepared Hosting version state")
        return "incomplete" if state == "CREATED" else "unavailable"
    require(set(observation) == {"version", "provider_status", "config_sha256", "files_sha256"}
            and all(isinstance(observation[key], str) and re.fullmatch(r"[0-9a-f]{64}", observation[key])
                    for key in ("config_sha256", "files_sha256")),
            "Finalized Hosting candidate lacks exact configuration and file hashes")
    if (observation["config_sha256"] == receipt.get("candidate_hosting_config_sha256")
            and observation["files_sha256"] == receipt.get("candidate_files_sha256")):
        return "finalized-exact"
    return "finalized-conflict"


def observe_prepared_hosting_version(hosting, receipt):
    from .deploy_firebase_hosting import HostingHTTPError, VERSION_RE, active_files, record_digest

    version = receipt.get("hosting_version")
    if version is None:
        return {}
    require(isinstance(version, str) and VERSION_RE.fullmatch(version)
            and version != receipt.get("previous_hosting_version"), "Invalid prepared Hosting version identity")
    try:
        record = hosting.request("GET", version)
    except HostingHTTPError as error:
        if error.status != 404:
            raise
        return {"version": version, "provider_status": "NOT_FOUND"}
    require(record.get("name") == version, "Provider returned another prepared Hosting version")
    observation = {"version": version, "provider_status": record.get("status")}
    if observation["provider_status"] == "FINALIZED":
        require(isinstance(record.get("config"), dict), "Missing finalized Hosting configuration")
        observation.update(config_sha256=record_digest(record["config"]),
                           files_sha256=record_digest(active_files(hosting, version)))
    return observation


def firebase_reconciliation_status(receipt, head):
    """Classify the live selection without attributing an unconfirmed write."""
    from .deploy_firebase_hosting import RELEASE_RE, VERSION_RE

    if head is None:
        return "hosting-head-unavailable"
    require(RELEASE_RE.fullmatch(head["release"]) and VERSION_RE.fullmatch(head["version"]),
            "Expected the exact live Hosting release and version")
    previous = {"release": receipt.get("previous_hosting_release"), "version": receipt.get("previous_hosting_version")}
    state = receipt.get("status")
    rollback = receipt.get("rollback_status")
    if head == previous and state != "already-current":
        return "original-hosting-baseline-current"
    if rollback in FIREBASE_ROLLBACK_ATTEMPTS and head["version"] == previous["version"]:
        if head["release"] == receipt.get("rollback_release"):
            return "original-hosting-baseline-restored"
        return "original-hosting-baseline-reselected"
    if rollback is not None:
        return "hosting-restore-outcome-unconfirmed"
    if state not in FIREBASE_CANDIDATE_STATES:
        return "original-hosting-write-unconfirmed"
    release = receipt.get("hosting_release")
    if (head["version"] != receipt.get("hosting_version") or (release is not None and head["release"] != release)
            or (release is None and state != "release-outcome-pending")):
        return "hosting-release-changed-or-conflicting"
    return "awaiting-public-bytes"


def reconcile_firebase(api, original_run_id, report, common, variant, *, hosting, observe_public=observe_public_entries):
    from .common_firebase import current_marker
    from .delivery_summary import has_digest, require_firebase_receipt
    from .deploy_firebase_hosting import record_digest, release_head

    receipt, require_latest = original_publication_receipt(api, "web-firebase", original_run_id, report)
    require_firebase_receipt(receipt, common, report)
    require(has_digest(receipt.get("publication_approval_sha256"))
            or (receipt.get("status") == "already-current" and receipt.get("mutation_performed") is False),
            "Original Firebase write lacks its exact publication approval")
    head = release_head(hosting)
    state = firebase_reconciliation_status(receipt, head)
    preparation = {}
    if state in FIREBASE_BASELINE_STATES:
        baseline = {"hosting_release": head["release"], "hosting_version": head["version"],
                    "candidate_hosting_config_sha256": receipt.get("preserved_hosting_config_sha256"),
                    "candidate_files_sha256": receipt.get("previous_files_sha256")}
        provider_revision("web-firebase", baseline, hosting=hosting)
        marker_sha = receipt.get("previous_live_marker_sha256")
        if marker_sha is not None or state == "original-hosting-baseline-reselected":
            require(has_digest(marker_sha) and record_digest(current_marker()) == marker_sha,
                    "Public Firebase baseline marker differs from the original verified version")
        if state == "original-hosting-baseline-current" and (receipt.get("hosting_version") is not None
                or receipt.get("status") == "version-create-outcome-pending"):
            observed = observe_prepared_hosting_version(hosting, receipt)
            preparation = {"prepared_hosting_version": observed,
                           "prepared_hosting_status": firebase_prepared_version_status(receipt, observed)}
        require(release_head(hosting) == head, "Firebase baseline changed during reconciliation")
    if state != "awaiting-public-bytes":
        require_latest()
        if state in FIREBASE_BASELINE_STATES:
            report.update(baseline_provider_revision=head, baseline_marker_sha256=marker_sha, **preparation)
        report.update(status=state)
        return
    expected = dict(receipt, hosting_release=head["release"])
    revision = provider_revision("web-firebase", expected, hosting=hosting)
    public = observe_public("web-firebase", variant, common)
    require(provider_revision("web-firebase", expected, hosting=hosting) == revision,
            "Firebase selection changed during reconciliation")
    require_latest()
    report.update(public, url=FIREBASE, status="verified", provider_revision=revision,
                  original_release_id_confirmed=receipt.get("hosting_release") == revision["release"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", choices=("web-itch", "web-firebase"), required=True)
    parser.add_argument("--packet", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--publication-receipt", type=Path)
    mode.add_argument("--reconcile-itch-run", type=int)
    mode.add_argument("--reconcile-firebase-run", type=int)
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
        if args.reconcile_itch_run is not None or args.reconcile_firebase_run is not None:
            from qualification.reuse_main_ci import GitHub
            from .delivery_summary import identity
            from .release_authority import FIREBASE_PUBLICATION_WORKFLOW, ITCH_PUBLICATION_WORKFLOW, github_publication_review

            itch = args.reconcile_itch_run is not None
            original = args.reconcile_itch_run if itch else args.reconcile_firebase_run
            require(target == ("web-itch" if itch else "web-firebase"),
                    "Select only the original target attempt for read-only reconciliation")
            api = GitHub(os.environ["GH_TOKEN"])
            report["reconciliation_review"] = github_publication_review(
                api, report["publication_run"], os.environ["GITHUB_SHA"],
                workflow=ITCH_PUBLICATION_WORKFLOW if itch else FIREBASE_PUBLICATION_WORKFLOW)
            if os.environ.get("EVIDENCE_CUSTODY_INPUTS"):
                from .delivery_evidence_custody import archived_reconciliation_api

                api, pointer = archived_reconciliation_api(api, identity(common), target, report["qualification_run"],
                                                            original)
                report["archived_original_receipt_catalog"] = pointer
            if itch:
                from .publish_itch import TARGET, butler

                reconcile_itch(api, original, report, common, variant, itch_status=lambda: butler("status", TARGET))
            else:
                from .deploy_firebase_hosting import Transport
                reconcile_firebase(api, original, report, common, variant,
                                   hosting=Transport(os.environ["FIREBASE_HOSTING_READ_TOKEN"], read_only=True))
            return
        deadline = time.monotonic() + 90
        while True:
            try:
                before = observe_provider() if observe_provider else None
                public = observe_public_entries(target, variant, common)
                if observe_provider:
                    require(observe_provider() == before, "Provider revision changed during public readback")
                    report["provider_revision"] = before
                report.update(public, url=FIREBASE if target == "web-firebase" else ITCH, status="verified")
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

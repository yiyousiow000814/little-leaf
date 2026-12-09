"""Report the exact tag's delivery from authenticated Actions evidence.

The state model and exact-identity matching are adapted from draft PR #465.
"""

import argparse
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import tempfile
import time
from urllib.error import HTTPError

from .common_tag import consume
from .desktop_archive import TARGETS, DIGEST
from .firebase_release_event import artifact_for, download
from .firebase_release_gate import REPOSITORY, require
from .github_desktop_assets import CHECKSUMS, MANIFEST, asset_name
from .unified_plan import REQUIRED, validate_plan
from .verify_web_destination import FIREBASE, ITCH

QUALIFIER = "release-firebase.yml"


@dataclass(frozen=True)
class Provider:
    workflow: str
    job: str
    title: str
    url: str


PROVIDERS = {
    "web-itch": Provider("release-itch.yml", "publish", "Release itch for qualification", ITCH),
    "web-firebase": Provider("deploy-firebase.yml", "common-tag", "Deploy Firebase from upstream", FIREBASE),
}


def identity(common):
    plan = validate_plan(common["release_plan"])
    return {"tag": plan["release_tag"], "tag_object": plan["tag_object"],
            "source_commit": plan["source_commit"], "source_tree": plan["source_tree"],
            "common_run": common["common_run_id"]}


def matches(evidence, expected):
    return isinstance(evidence, dict) and all(evidence.get(key) == value and type(evidence[key]) is type(value)
                                              for key, value in expected.items())


def exact_run(api, workflow_file, key, cutoff):
    workflow = api.read(f"actions/workflows/{workflow_file}")
    path = f".github/workflows/{workflow_file}"
    require(workflow.get("path") == path and workflow.get("state") == "active", "Inactive verification supplier")
    rows = api.pages(f"actions/workflows/{workflow_file}/runs?branch=main&event=workflow_run&created=%3E%3D{cutoff}",
                     "workflow_runs")
    candidates = [row for row in rows if row.get("display_title") == key]
    require(len(candidates) <= 1, "Ambiguous verification supplier")
    if not candidates or candidates[0].get("status") != "completed":
        return None
    candidate = candidates[0]
    run = api.read(f"actions/runs/{candidate['id']}/attempts/1")
    require(matches(run, {"id": candidate["id"], "run_attempt": 1, "status": "completed",
                          "workflow_id": workflow["id"], "event": "workflow_run", "path": path,
                          "head_branch": "main", "display_title": key})
            and run.get("repository", {}).get("full_name") == REPOSITORY
            and run.get("head_repository", {}).get("full_name") == REPOSITORY,
            "Untrusted original verification attempt")
    return run


def exact_job(api, run, name):
    attempts = api.pages(f"actions/runs/{run['id']}/attempts/1/jobs", "jobs")
    jobs = [job for job in attempts if job.get("name") == name]
    require(len(jobs) == 1 and matches(jobs[0], {"run_id": run["id"], "run_attempt": 1, "status": "completed"}),
            "Missing or ambiguous verification job")
    return jobs[0]["conclusion"]


def report_artifact(api, run, name, root):
    try:
        record = artifact_for(api, run, name)
    except ValueError as error:
        if str(error) != "Missing or ambiguous artifact: " + name:
            raise
        return None
    download(api, record, root)
    return root


def load_json(path):
    return json.loads(path.read_bytes()) if path.is_file() else None


def desktop_proof(api, run_id, attempt, common, root):
    run = api.read(f"actions/runs/{run_id}/attempts/{attempt}")
    workflow = api.read("actions/workflows/github-release.yml")
    require(matches(run, {"id": run_id, "run_attempt": attempt, "workflow_id": workflow["id"],
                          "path": ".github/workflows/github-release.yml", "head_branch": "main",
                          "event": "workflow_run"})
            and run.get("repository", {}).get("full_name") == REPOSITORY
            and run.get("head_repository", {}).get("full_name") == REPOSITORY,
            "Untrusted desktop delivery workflow")
    folder = report_artifact(api, run, f"little-leaf-desktop-delivery-{run_id}-{attempt}", root)
    report = load_json(folder / "result.json") if folder else None
    if report is None:
        return {}
    require(matches(report, dict(identity(common), publication_run=run_id, publication_attempt=attempt)),
            "Desktop delivery evidence belongs to a different release")
    return report["outcomes"]


def qualification(api, common, cutoff, scratch):
    tag = common["release_tag"]
    run = exact_run(api, QUALIFIER, f"Firebase common tag {tag}", cutoff)
    if not run:
        return None
    require(run.get("conclusion") == "success" and exact_job(api, run, "common / released") == "success",
            "Web qualification failed")
    artifact = artifact_for(api, run, f"little-leaf-firebase-{common['source_commit']}-1")
    expected = {"qualification_run": run["id"], "qualification_attempt": 1,
                "qualification_artifact": artifact["id"], "qualification_digest": artifact["digest"]}
    folder = report_artifact(api, run, f"little-leaf-web-delivery-inputs-{run['id']}-1", scratch)
    binding = load_json(folder / "unified-web-inputs.json") if folder else None
    require(matches(binding, dict(identity(common), **expected))
            and re.fullmatch(DIGEST, binding.get("manifest_sha256", "")),
            "Web qualification is missing the original manifest and attempt binding")
    return dict(expected, manifest_sha256=binding["manifest_sha256"])


def provider_evidence(api, target, common, qualified, cutoff, scratch):
    provider = PROVIDERS[target]
    run = exact_run(api, provider.workflow, f"{provider.title} {qualified['qualification_run']}", cutoff)
    if not run:
        return {"status": "awaiting-publication"}, False
    conclusion = exact_job(api, run, provider.job)
    require(conclusion in ("success", "failure", "cancelled"), "Publisher did not run")
    run_id = run["id"]
    source = common["source_commit"]
    publication_status = "unconfirmed"
    if target == "web-itch":
        folder = report_artifact(api, run, f"little-leaf-itch-verification-{run_id}-1", scratch / "verification")
        receipts = report_artifact(api, run, f"little-leaf-itch-publication-{source}-1", scratch / "publication")
        publication = load_json(receipts / "receipt.json") if receipts else None
        if publication is not None:
            require(matches(publication, {"tag": common["release_tag"], "source_commit": source,
                                          "common_qualification": common, "target": "siowyiyou/little-leaf:html5",
                                          "workflow_run": str(run_id), "workflow_attempt": "1",
                                          "firebase_variant_manifest_sha256": qualified["manifest_sha256"]})
                    and matches(publication.get("same_page_staging_origin"), {
                        "run_id": qualified["qualification_run"], "attempt": 1,
                        "artifact_id": qualified["qualification_artifact"],
                        "artifact_digest": qualified["qualification_digest"],
                    }),
                    "Itch publication was not bound to this qualification")
            if publication.get("state") in ("completed", "accepted-processing"):
                publication_status = publication["state"]
    else:
        folder = report_artifact(api, run, f"little-leaf-firebase-publication-{run_id}-1", scratch / "verification")
        publication = load_json(folder / "firebase-receipt/deployment.json") if folder else None
        selection = load_json(folder / "common-firebase/status.json") if folder else None
        if publication is not None:
            require(matches(publication, {"source_commit": source, "source_tree": common["source_tree"],
                                          "variant_manifest_sha256": qualified["manifest_sha256"],
                                          "hosting_url": FIREBASE})
                    and matches(publication.get("live_marker"), {
                        "tag": common["release_tag"], "source_commit": source, "source_tree": common["source_tree"],
                    }), "Firebase deployment was not bound to this qualification")
            if (publication.get("status") == "published-pending-hosted-acceptance"
                    and isinstance(publication.get("hosting_release"), str)
                    and re.fullmatch(r"sites/little-leaf-41e5d/releases/[A-Za-z0-9_-]+", publication["hosting_release"])):
                publication_status = "deployed"
        elif matches(selection, {"status": "already-current", "source_commit": source,
                                 "variant_manifest_sha256": qualified["manifest_sha256"],
                                 "mutation_performed": False, "hosted_acceptance": False}):
            publication_status = "already-current"
    verification_path = "verification.json" if target == "web-itch" else "firebase-receipt/verification.json"
    verification = load_json(folder / verification_path) if folder else None
    if verification is not None:
        require(matches(verification, dict(identity(common), **qualified, target=target,
                                            publication_run=run_id, publication_attempt=1))
                and re.fullmatch(DIGEST, verification.get("manifest_sha256", "")),
                "Public readback belongs to a different attempt, artifact, or release")
    observed = bool(verification and verification.get("status") == "verified"
                    and verification.get("url") == provider.url)
    if observed and conclusion == "success" and publication_status in ("completed", "deployed", "already-current"):
        return dict(verification, publication_status=publication_status), True
    if observed:
        status = ("accepted-processing-public-readback-observed" if publication_status == "accepted-processing"
                  else "public-readback-observed-publication-unconfirmed")
    elif publication_status in ("completed", "deployed"):
        status = "uploaded-awaiting-verification"
    elif publication_status == "accepted-processing":
        status = "accepted-processing"
    else:
        status = "failed-or-unconfirmed"
    return {"status": status, "publication_status": publication_status}, True


def render(common, desktop, web, qualified):
    plan = validate_plan(common["release_plan"])
    tag, source = plan["release_tag"], plan["source_commit"]
    lines = [f"## Delivery for {tag}", "", f"Source commit `{source}`",
             f"Tag object `{plan['tag_object']}`", "", "| Target | Tagged | Qualified | Built | Uploaded or deployed | Verified |",
             "| --- | --- | --- | --- | --- | --- |"]
    unresolved = []
    manifest_digests = {record["manifest_sha256"] for record in web.values() if record.get("status") == "verified"}
    for target in REQUIRED:
        if target in TARGETS:
            item = desktop.get(target, {})
            expected = f"https://github.com/{REPOSITORY}/releases/download/{tag}/{asset_name(tag, target)}"
            verified = (item.get("status") == "verified" and item.get("url") == expected
                        and item.get("qualification") == plan["desktop"]["archives"][target]
                        and re.fullmatch(DIGEST, item.get("sha256", "")))
            is_qualified = True
            retry = f"Create GitHub Release with `tag={tag}`, `desktop_run_id={common['common_run_id']}`, and `desktop_target={target}`"
        else:
            item = web.get(target, {})
            expected = PROVIDERS[target].url
            verified = item.get("status") == "verified" and item.get("url") == expected and len(manifest_digests) == 1
            is_qualified = qualified is not None
            queue = qualified["qualification_run"] if qualified else None
            if not queue:
                retry = "Review the exact tag's Web qualification before any provider retry"
            elif target == "web-itch" and item.get("publication_status") == "accepted-processing":
                retry = f"Inspect the existing upload for qualification `{queue}`; do not upload again while provider completion is unconfirmed"
            elif target == "web-itch":
                retry = f"Release Web to itch.io with `qualified_run_id={queue}` and `verify_only=true` to inspect; use the same ID with `verify_only=false` only after confirming no prior upload"
            else:
                retry = (f"Deploy reviewed Firebase test build in `qualified-firebase-live` mode with "
                         f"`source_sha={source}`, `variant_run_id={queue}`, "
                         f"`variant_artifact_id={qualified['qualification_artifact']}`, "
                         f"`variant_manifest_sha256={qualified.get('manifest_sha256', 'see the bound Web inputs')}`, "
                         "and the reviewed previous release, version and configuration digest")
        if verified and item.get("publication_status") == "already-current":
            status = "already current (no write)"
        elif item.get("publication_status") == "accepted-processing":
            status = "accepted, processing"
        else:
            status = "yes" if verified or item.get("status") == "uploaded-awaiting-verification" else "unconfirmed"
        ready = "yes" if is_qualified else "pending"
        link = f"[Verified]({expected})" if verified else "pending"
        lines.append(f"| {target} | yes | {ready} | {ready} | {status} | {link} |")
        if not verified:
            unresolved.append(f"- {target}, {item.get('status', 'missing-evidence')}. {retry}.")
    for name in (MANIFEST, CHECKSUMS):
        url = f"https://github.com/{REPOSITORY}/releases/download/{tag}/{name}"
        if matches(desktop.get(name), {"status": "verified", "url": url}):
            lines.extend(("", f"[{name}]({url})"))
        else:
            unresolved.append(f"- {name} pending. Use Create GitHub Release with `tag={tag}`, "
                              f"`desktop_run_id={common['common_run_id']}`, and `desktop_target=manifest` "
                              "after all desktop downloads verify.")
    lines.extend(("", "Delivery incomplete. iPhone and iPad Safari acceptance requires separate device evidence."
                  if unresolved else "All required destinations verified. iPhone and iPad Safari acceptance is tracked separately."))
    if unresolved:
        lines.extend(("", *unresolved))
    return "\n".join(lines) + "\n", not unresolved


def main():
    from qualification.reuse_main_ci import GitHub
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True, type=int)
    args = parser.parse_args()
    api = GitHub(os.environ["GH_TOKEN"])
    if os.environ.get("COMMON_CONCLUSION") != "success":
        from .release_metadata import RELEASE
        from .common_tag import WORKFLOW
        from .unified_plan import tag_object

        run = api.read(f"actions/runs/{args.run}/attempts/1")
        tag, source = run.get("head_branch", ""), run.get("head_sha", "")
        require(matches(run, {"id": args.run, "run_attempt": 1, "path": WORKFLOW, "event": "push",
                              "status": "completed"})
                and run.get("repository", {}).get("full_name") == REPOSITORY
                and run.get("head_repository", {}).get("full_name") == REPOSITORY
                and re.fullmatch("v" + RELEASE, tag) and re.fullmatch("[0-9a-f]{40}", source),
                "Unable to bind a failed tag workflow")
        tag_object(api, tag, source)
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
            out.write(f"## Delivery for {tag}\n\nSource commit `{source}`\n\n"
                      "Tagged. Common qualification failed. The release plan is incomplete. "
                      "Review the original tag qualification and reconcile before any provider retry.\n")
        require(False, "Common release qualification failed")
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        selection = consume(api, args.run, root / "common")
        common, common_run = selection["common"], selection["common_origin"]["run"]
        if common["schema_version"] != 3:
            return
        cutoff = common_run["created_at"]
        desktop, web, qualified = {}, {}, None
        try:
            desktop = desktop_proof(api, int(os.environ["GITHUB_RUN_ID"]), int(os.environ["GITHUB_RUN_ATTEMPT"]),
                                    common, root / "desktop")
        except (HTTPError, ValueError, RuntimeError) as error:
            print(f"Desktop readback evidence unavailable: {type(error).__name__}: {error}", flush=True)
        deadline = time.monotonic() + 16 * 60
        completed = set()
        while time.monotonic() < deadline:
            try:
                qualified = qualified or qualification(api, common, cutoff, root / "web-qualification")
            except (HTTPError, ValueError, RuntimeError) as error:
                print(f"Web qualification evidence unavailable: {type(error).__name__}: {error}", flush=True)
                break
            if qualified:
                for target in PROVIDERS.keys() - completed:
                    try:
                        web[target], done = provider_evidence(api, target, common, qualified, cutoff, root / target)
                        if done:
                            completed.add(target)
                    except (HTTPError, ValueError, RuntimeError) as error:
                        web[target] = {"status": "unverified-evidence"}
                        completed.add(target)
                        print(f"{target} evidence unavailable: {type(error).__name__}: {error}", flush=True)
            if len(completed) == len(PROVIDERS):
                break
            time.sleep(15)
        summary, passed = render(common, desktop, web, qualified)
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
            out.write(summary)
        require(passed, "The required release plan is incomplete")


if __name__ == "__main__":
    main()

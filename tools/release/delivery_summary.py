"""Report five surfaces from the original tag and current GitHub delivery receipts."""

import argparse
import json
import os
from pathlib import Path
import re
import tempfile

from qualification.reuse_main_ci import GitHub, download_release_artifact
from .desktop_archive import TARGETS
from .firebase_release_event import artifact_for, extract_tree
from .firebase_release_gate import REPOSITORY, require
from .github_desktop_assets import CHECKSUMS, MANIFEST
from .unified_plan import REQUIRED

DESKTOP_WORKFLOW = ".github/workflows/github-release.yml"
WEB_WORKFLOW = ".github/workflows/deploy-firebase.yml"


def read_artifact(api, run, name, member):
    artifact = artifact_for(api, run, name)
    with tempfile.TemporaryDirectory(prefix="little-leaf-delivery-receipt-") as scratch:
        output = Path(scratch) / "evidence"
        extract_tree(download_release_artifact(api, artifact), artifact["digest"], output)
        return json.loads((output / member).read_bytes())


def trusted_runs(api, workflow, after):
    runs = api.pages(f"actions/workflows/{workflow.rsplit('/', 1)[-1]}/runs?branch=main&created=%3E%3D{after}",
                    "workflow_runs")
    return sorted((run for run in runs if run.get("path") == workflow and run.get("run_attempt") == 1
                   and run.get("event") in {"workflow_run", "workflow_dispatch"}
                   and run.get("head_repository", {}).get("full_name") == REPOSITORY), key=lambda run: run["id"])


def matches(receipt, identity):
    return all(receipt.get(key) == identity[key] for key in ("common_run", "tag", "tag_object", "source_commit"))


def collect(api, identity):
    after = identity["common_created_at"]
    prefix = f"Little Leaf downloads {identity['common_run']} "
    targets = {target: {"status": "unknown"} for target in REQUIRED}
    aggregate = {}
    def update(target, row, run):
        if targets[target]["status"] != "accepted" or row["status"] == "accepted":
            targets[target] = dict(row, run_id=run["id"])

    for run in trusted_runs(api, DESKTOP_WORKFLOW, after):
        label = run.get("display_title", "")
        if not label.startswith(prefix):
            continue
        selection = label.removeprefix(prefix)
        selected = TARGETS if selection == "all" else (selection,) if selection in TARGETS else ()
        for target in selected:
            update(target, {"status": "unknown"}, run)
        try:
            receipt = read_artifact(api, run, f"little-leaf-desktop-delivery-{identity['common_run']}-{run['id']}", "desktop.json")
            require(matches(receipt, identity), "Desktop result belongs to another tag")
            for name in (MANIFEST, CHECKSUMS):
                if receipt["targets"].get(name, {}).get("status") == "accepted":
                    aggregate[name] = receipt["targets"][name]
            for target in selected:
                row = receipt["targets"].get(target)
                if row is None:
                    continue
                update(target, row, run)
        except (OSError, ValueError):
            continue

    seen_stages = set()
    for run in trusted_runs(api, WEB_WORKFLOW, after):
        label = re.fullmatch(r"Little Leaf Web ([1-9][0-9]*) (all|web-firebase|web-itch)", run.get("display_title", ""))
        if not label:
            continue
        staging_run = int(label[1])
        selected = ("web-firebase", "web-itch") if label[2] == "all" else (label[2],)
        if staging_run in seen_stages:
            for target in selected:
                update(target, {"status": "unknown"}, run)
        try:
            receipt = read_artifact(api, run, f"little-leaf-web-delivery-{run['id']}", "web.json")
            if matches(receipt, identity) and receipt.get("qualification_run") == staging_run:
                seen_stages.add(staging_run)
                for target in selected:
                    row = receipt["targets"].get(target)
                    if row is not None:
                        update(target, row, run)
        except (OSError, ValueError):
            continue

    complete = all(row["status"] == "accepted" for row in targets.values())
    return {**identity, "complete": complete, "targets": targets, "download_manifest": aggregate}


def markdown(report):
    lines = [f"# Little Leaf {report['tag']}", "", f"Source `{report['source_commit']}`",
             "", "| Target | Status | Evidence |", "| --- | --- | --- |"]
    for target, row in report["targets"].items():
        url = row.get("url") or row.get("selected_entry")
        link = f"[Provider link]({url})" if url else ""
        if row.get("run_id"):
            link += f" [Workflow run](https://github.com/{REPOSITORY}/actions/runs/{row['run_id']})"
        status = row["status"]
        if row.get("distribution_label"):
            status += f" · {row['distribution_label']}"
        lines.append(f"| {target} | {status} | {link.strip()} |")
    lines.extend(["", "Five-target delivery: " + ("accepted" if report["complete"] else "incomplete")])
    for name, row in report["download_manifest"].items():
        lines.append(f"- [{name}]({row['url']})")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    receipt = json.loads(args.evidence.read_bytes())
    keys = ("tag", "tag_object", "common_run", "source_commit", "channel", "common_created_at")
    identity = {key: receipt[key] for key in keys}
    api = GitHub(os.environ["GH_TOKEN"])
    report = collect(api, identity)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "delivery-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as stream:
        stream.write(markdown(report))


if __name__ == "__main__":
    main()

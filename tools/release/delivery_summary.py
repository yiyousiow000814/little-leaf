"""Report five surfaces from the original tag and current GitHub delivery receipts."""

import argparse
import json
import os
from pathlib import Path
import re
import tempfile

from qualification.reuse_main_ci import GitHub, download_release_artifact
from .common_tag import consume
from .common_firebase import current_marker
from .desktop_archive import TARGETS
from .firebase_release_event import artifact_for, extract_tree
from .firebase_release_gate import REPOSITORY, require
from .github_desktop_assets import CHECKSUMS, MANIFEST, destination, locate
from .unified_plan import REQUIRED
from .verify_web_destination import selected_itch_entry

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


def matches(receipt, common):
    return (receipt.get("common_run") == common["common_run_id"]
            and receipt.get("tag") == common["release_tag"]
            and receipt.get("tag_object") == common["release_plan"]["tag_object"]
            and receipt.get("source_commit") == common["source_commit"])


def collect(api, common, after):
    tag = common["release_tag"]
    prefix = f"Little Leaf downloads {common['common_run_id']} "
    targets = {target: {"status": "unverified"} for target in REQUIRED}
    aggregate = {}
    for run in trusted_runs(api, DESKTOP_WORKFLOW, after):
        label = run.get("display_title", "")
        if not label.startswith(prefix):
            continue
        selection = label.removeprefix(prefix)
        selected = TARGETS if selection == "all" else (selection,) if selection in TARGETS else ()
        for target in selected:
            targets[target] = {"status": "processing" if run["status"] != "completed" else "unverified",
                               "run_id": run["id"]}
        try:
            receipt = read_artifact(api, run, f"little-leaf-desktop-delivery-{common['common_run_id']}-{run['id']}", "desktop.json")
            require(matches(receipt, common), "Desktop result belongs to another tag")
            for name in (MANIFEST, CHECKSUMS):
                if receipt["targets"].get(name, {}).get("status") == "verified":
                    aggregate[name] = receipt["targets"][name]
            for target in selected:
                row = receipt["targets"].get(target)
                if row is None:
                    continue
                targets[target] = dict(row, run_id=run["id"])
                if row["status"] != "verified":
                    continue
                try:
                    accepted = read_artifact(api, run, f"little-leaf-download-runtime-{target}-{run['id']}", "acceptance.json")
                    require(matches(accepted, common) and accepted.get("status") == "runtime-accepted"
                            and accepted.get("runtime_run") == run["id"]
                            and accepted["asset"]["asset_id"] == row["asset_id"]
                            and accepted["asset"]["sha256"] == row["sha256"]
                            and accepted.get("cold_reopen") is True,
                            "Public runtime receipt does not match the current asset")
                    targets[target].update(status="runtime-accepted", runtime=accepted)
                except (OSError, ValueError):
                    targets[target]["status"] = "publicly-verified"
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
                targets[target] = {"status": "processing" if run["status"] != "completed" else "unverified",
                                   "run_id": run["id"]}
        try:
            receipt = read_artifact(api, run, f"little-leaf-web-delivery-{run['id']}", "web.json")
            if matches(receipt, common) and receipt.get("qualification_run") == staging_run:
                seen_stages.add(staging_run)
                for target in selected:
                    row = receipt["targets"].get(target)
                    if row is not None:
                        targets[target] = dict(row, run_id=run["id"])
        except (OSError, ValueError):
            continue

    for target in ("web-firebase", "web-itch"):
        row = targets[target]
        if row["status"] not in {"publicly-verified", "runtime-accepted"}:
            continue
        try:
            if target == "web-firebase":
                marker = current_marker()
                require(marker.get("tag") == tag and marker.get("source_commit") == common["source_commit"],
                        "Firebase serves a different release")
            else:
                require(selected_itch_entry() == row["selected_entry"], "Itch selected a different wrapper")
        except (OSError, ValueError, KeyError) as error:
            targets[target] = {**row, "status": "unverified", "reason": str(error)}

    try:
        plan = common["release_plan"]
        release_id = destination(api, plan)
        for target in TARGETS:
            row = targets[target]
            if row["status"] in {"publicly-verified", "runtime-accepted"}:
                if locate(api, release_id, row, row["url"]) != row["asset_id"]:
                    targets[target] = {"status": "unverified", "reason": "Public GitHub asset changed"}
        aggregate = {name: row for name, row in aggregate.items()
                     if locate(api, release_id, row, row["url"]) == row["asset_id"]}
    except (OSError, ValueError):
        for target in TARGETS:
            if targets[target]["status"] in {"publicly-verified", "runtime-accepted"}:
                targets[target] = {"status": "unverified", "reason": "Public GitHub destination could not be rechecked"}
        aggregate = {}
    complete = all(row["status"] == "runtime-accepted" for row in targets.values()) and len(aggregate) == 2
    return {"tag": tag, "tag_object": common["release_plan"]["tag_object"], "common_run": common["common_run_id"],
            "source_commit": common["source_commit"], "channel": common["release_plan"]["channel"],
            "complete": complete, "targets": targets, "download_manifest": aggregate,
            "physical_safari": {"iphone": "unverified", "ipad": "unverified"}}


def markdown(report):
    lines = [f"# Little Leaf {report['tag']}", "", f"Source `{report['source_commit']}`",
             "", "| Target | Status | Evidence |", "| --- | --- | --- |"]
    for target, row in report["targets"].items():
        url = row.get("url") or row.get("selected_entry")
        link = f"[Public entry]({url})" if url else ""
        if row.get("run_id"):
            link += f" [Workflow run](https://github.com/{REPOSITORY}/actions/runs/{row['run_id']})"
        status = row["status"]
        if row.get("distribution_label"):
            status += f" · {row['distribution_label']}"
        lines.append(f"| {target} | {status} | {link.strip()} |")
    lines.extend(["", "Five-target runtime delivery: " + ("verified" if report["complete"] else "incomplete"),
                  "", f"Physical Safari: iPhone {report['physical_safari']['iphone']}; "
                  f"iPad {report['physical_safari']['ipad']}"])
    for name, row in report["download_manifest"].items():
        lines.append(f"- [{name}]({row['url']})")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    initiating = parser.add_mutually_exclusive_group(required=True)
    initiating.add_argument("--common-run", type=int)
    initiating.add_argument("--web-evidence", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    selected = args.common_run
    if args.web_evidence is not None:
        selected = json.loads(args.web_evidence.read_bytes())["common_run"]
    api = GitHub(os.environ["GH_TOKEN"])
    with tempfile.TemporaryDirectory(prefix="little-leaf-release-summary-") as scratch:
        selection = consume(api, selected, Path(scratch) / "common")
    common, run = selection["common"], selection["common_origin"]["run"]
    require(common["schema_version"] == 3, "Expected the original owner-tag release")
    report = collect(api, common, run["created_at"])
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "delivery-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as stream:
        stream.write(markdown(report))


if __name__ == "__main__":
    main()

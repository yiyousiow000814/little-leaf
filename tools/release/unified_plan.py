"""Bind the existing Web plan to one immutable tag and exact-main desktop qualification."""

from datetime import datetime, timezone
import re
import time

from .desktop_archive import DIGEST, MACOS_TARGET, SHA, TARGETS
from .firebase_release_event import artifact_for, peel
from .firebase_release_gate import REPOSITORY, require

WORKFLOW = ".github/workflows/qualify-desktop.yml"
REQUIRED = ("web-itch", "web-firebase", *TARGETS)


def tag_object(api, tag, source):
    original = api.read("git/ref/tags/" + tag)["object"]["sha"]
    require(re.fullmatch(SHA, original) and peel(api, tag) == source
            and api.read("git/ref/tags/" + tag)["object"]["sha"] == original,
            "Tag object or peeled source changed")
    return original


def desktop_run(api, run_id, attempt, source):
    workflow = api.read("actions/workflows/qualify-desktop.yml")
    path = f"actions/runs/{run_id}/attempts/{attempt}"
    run = api.read(path)
    require(workflow.get("path") == WORKFLOW and workflow.get("state") == "active"
            and run.get("workflow_id") == workflow.get("id")
            and run.get("path") == WORKFLOW and run.get("event") == "push" and run.get("status") in {"completed", "in_progress"}
            and (run.get("status") != "completed" or run.get("conclusion") in {"success", "failure"})
            and run.get("repository", {}).get("full_name") == REPOSITORY
            and run.get("head_repository", {}).get("full_name") == REPOSITORY
            and run.get("id") == run_id and run.get("run_attempt") == attempt
            and run.get("head_branch") == "main" and run["head_sha"] == source,
            "Expected the reviewed exact-main desktop supplier attempt")
    return path, run


def desktop_artifact(api, path, run, target, cutoff):
    jobs = api.pages(path + "/jobs", "jobs")
    ordinary_name = f"desktop ({target}) / package"
    distribution_name = f"desktop ({target}) / package-macos-distribution"
    names = (ordinary_name, distribution_name) if target == MACOS_TARGET else (ordinary_name,)
    targets = [job for job in jobs if job.get("name") in names and job.get("conclusion") != "skipped"]
    require(len(targets) == 1, "Missing or ambiguous job for " + target)
    job = targets[0]
    require(type(job.get("id")) is int and job["id"] > 0
            and job.get("status") == "completed" and job.get("conclusion") == "success"
            and job.get("run_id") == run["id"] and job.get("run_attempt") == run["run_attempt"]
            and timestamp(job.get("completed_at")) <= timestamp(cutoff),
            "Desktop job did not qualify before the tag run: " + target)
    distribution = target == MACOS_TARGET and job["name"] == distribution_name
    if distribution:
        require(run["run_attempt"] == 1, "The signed macOS supplier must be the original exact-main attempt")
    artifact = artifact_for(api, run, f"little-leaf-desktop-{target}-{run['head_sha']}-{run['run_attempt']}")
    require(timestamp(artifact.get("created_at")) <= timestamp(cutoff)
            < timestamp(artifact.get("expires_at"))
            and datetime.now(timezone.utc) < timestamp(artifact.get("expires_at"))
            and type(artifact.get("id")) is int and artifact["id"] > 0,
            "Desktop archive was created late or is expired: " + target)
    return {**artifact, "qualification_job_id": job["id"], "qualification_completed_at": job["completed_at"],
            "macos_distribution": distribution}


def timestamp(value):
    require(isinstance(value, str) and value.endswith("Z"), "Expected a trusted UTC timestamp")
    return datetime.fromisoformat(value[:-1] + "+00:00")


def select_desktop(api, source, *, wait_seconds=900):
    request = f"actions/workflows/qualify-desktop.yml/runs?branch=main&event=push&head_sha={source}"
    deadline = time.monotonic() + wait_seconds
    while True:
        runs = api.pages(request, "workflow_runs")
        if len(runs) != 1:
            return {"archives": {}, "blocked": "No unambiguous exact-main desktop qualification run"}
        selected = runs[0]
        if selected["status"] == "completed" or time.monotonic() >= deadline:
            cutoff = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            if selected["status"] in {"completed", "in_progress"}:
                return qualified_desktop(api, source, cutoff, selected["id"], selected["run_attempt"])
            return {"archives": {}, "blocked": "Exact-main desktop qualification did not start"}
        time.sleep(10)


def qualified_desktop(api, source, cutoff, run_id, attempt):
    require(all(type(value) is int and value > 0 for value in (run_id, attempt)),
            "Expected positive desktop qualification run and attempt IDs")
    path, run = desktop_run(api, run_id, attempt, source)
    archives = {}
    for target in TARGETS:
        try:
            artifact = desktop_artifact(api, path, run, target, cutoff)
        except ValueError as error:
            print(f"{target}: {error}", flush=True)
            continue
        archives[target] = {"artifact_id": artifact["id"], "artifact_digest": artifact["digest"],
                            "qualification_job_id": artifact["qualification_job_id"]}
    return {"run_id": run["id"], "attempt": run["run_attempt"], "archives": archives, "observed_at": cutoff}


def validate_plan(plan):
    require(isinstance(plan, dict) and plan.get("required_targets") == list(REQUIRED)
            and plan.get("channel") in {"stable", "preview"}
            and isinstance(plan.get("release_tag"), str)
            and ("-pre." not in plan["release_tag"] or plan["channel"] == "preview")
            and re.fullmatch(SHA, plan.get("tag_object", ""))
            and re.fullmatch(DIGEST, plan.get("toolchain_sha256", "")),
            "Missing required targets, unsupported channel, or invalid tag/toolchain identity")
    desktop = plan.get("desktop")
    require(isinstance(desktop, dict) and isinstance(desktop.get("archives"), dict)
            and set(desktop["archives"]).issubset(TARGETS), "Invalid exact desktop qualification")
    require(not desktop["archives"] or all(type(desktop.get(key)) is int and desktop[key] > 0
            for key in ("run_id", "attempt")), "Missing exact desktop supplier attempt")
    for target, entry in desktop["archives"].items():
        require(isinstance(entry, dict) and type(entry.get("artifact_id")) is int and entry["artifact_id"] > 0
                and re.fullmatch("sha256:" + DIGEST, entry.get("artifact_digest", "")),
                "Invalid retained qualification identity for " + target)
    require(len({item["artifact_id"] for item in desktop["archives"].values()}) == len(desktop["archives"]),
            "Desktop targets cannot share an archive identity")
    return plan

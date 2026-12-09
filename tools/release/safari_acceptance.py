"""Bind reviewed physical Safari observations to an exact public Web revision."""

import argparse
import base64
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

from qualification.reuse_main_ci import GitHub
from .common_tag import consume
from .firebase_release_gate import REPOSITORY, require
from .release_authority import (GITHUB_PUBLICATION_WORKFLOW, MAX_BYTES, authorize, canonical,
                                github_publication_review)
from .unified_plan import timestamp

DEVICES = ("iPhone", "iPad")
CHECKS = ("startup", "synthetic_save", "cold_reopen")
TITLE = "Safari device evidence for {} common run {}"
SCHEMA = "little-leaf-safari-device-acceptance-v1"
ARTIFACT_URL = rf"https://github\.com/{re.escape(REPOSITORY)}/actions/runs/([1-9][0-9]*)/artifacts/([1-9][0-9]*)"
ATTACHMENT_URL = r"https://github\.com/user-attachments/assets/[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}"


def observation(row, now):
    fields = {"target", "device", "device_model", "os_version", "safari_version", "method", "profile",
              "observed_at", "checks", "evidence_url", "evidence_sha256", "launch_url", "runtime_entry",
              "loaded_tag", "loaded_source_commit"}
    require(isinstance(row, dict) and set(row) == fields
            and row["target"] in ("web-firebase", "web-itch") and row["device"] in DEVICES
            and row["method"] == "manual-physical-safari" and row["profile"] == "synthetic-test",
            "Expected a manual physical iPhone or iPad Safari observation using a synthetic profile")
    require(isinstance(row["device_model"], str)
            and re.fullmatch(row["device"] + r" [A-Za-z0-9][A-Za-z0-9 .()/-]{0,45}", row["device_model"])
            and not re.search(r"simulator|emulator|webkit", row["device_model"], re.IGNORECASE)
            and all(isinstance(row[key], str) and re.fullmatch(r"[0-9]{1,3}(?:\.[0-9]{1,4}){0,3}", row[key])
                    for key in ("os_version", "safari_version")),
            "Expected the physical hardware model, OS and Safari versions")
    require(timestamp(row["observed_at"]) <= now, "Device observation is future-dated")
    require(isinstance(row["evidence_sha256"], str) and re.fullmatch(r"[0-9a-f]{64}", row["evidence_sha256"])
            and isinstance(row["evidence_url"], str)
            and re.fullmatch(f"{ATTACHMENT_URL}|{ARTIFACT_URL}", row["evidence_url"]),
            "Expected the exact recording or evidence archive URL and SHA-256")
    checks = row["checks"]
    require(isinstance(checks, dict) and set(checks) == set(CHECKS)
            and all(type(passed) is bool for passed in checks.values())
            and (not checks["synthetic_save"] or checks["startup"])
            and (not checks["cold_reopen"] or checks["synthetic_save"]),
            "Expected ordered startup, synthetic save and cold reopen results")
    return row


def verify_recording_reference(api, row):
    """Authenticate repository artifact identities while leaving attachment review to the approver."""
    pointer = re.fullmatch(ARTIFACT_URL, row["evidence_url"])
    if pointer is None:
        return
    run_id, artifact_id = map(int, pointer.groups())
    artifact = api.read(f"actions/artifacts/{artifact_id}")
    require(artifact.get("id") == artifact_id and artifact.get("workflow_run", {}).get("id") == run_id
            and artifact.get("digest") == "sha256:" + row["evidence_sha256"] and artifact.get("expired") is False,
            "Recording reference differs from the authenticated repository artifact")


def expected_scope(common, qualified, web, row):
    from .delivery_summary import historical_web, identity, web_readback_fingerprint

    target = row["target"]
    fingerprint = web_readback_fingerprint(common, target, web)
    revision = web.get("provider_revision")
    require(historical_web(common, qualified, target, web) and fingerprint
            and isinstance(revision, dict) and revision,
            "Device observation requires authenticated exact Web revision and public inventory evidence")
    runtime_entry = web["fixed_entry"] if target == "web-itch" else web["selected_entry"]
    require(row["launch_url"] == web["url"] and row["runtime_entry"] == runtime_entry
            and row["loaded_tag"] == common["release_tag"] and row["loaded_source_commit"] == common["source_commit"],
            "Physical observation does not identify the exact public launch and loaded release marker")
    return dict(identity(common), operation="attest-physical-safari", observation=row,
                web={**qualified, "publication_run": web["publication_run"],
                     "publication_attempt": web["publication_attempt"], "provider_revision": revision,
                     "url": web["url"], "selected_entry": web["selected_entry"], "fixed_entry": web["fixed_entry"],
                     "served_assets_sha256": fingerprint})


def summarize(api, common, qualified, web, cutoff, root):
    """Load reviewed device receipts for the same authenticated publication identity."""
    from .delivery_summary import (authenticated_attempt, exact_job, load_json, matches, report_artifact)

    if not qualified or not any(row.get("status") == "verified" for row in web.values()):
        return {}
    workflow = api.read("actions/workflows/github-release.yml")
    require(matches(workflow, {"path": GITHUB_PUBLICATION_WORKFLOW, "state": "active"}),
            "The reviewed Safari evidence workflow is unavailable")
    title = TITLE.format(common["release_tag"], common["common_run_id"])
    attempts = api.pages("actions/workflows/github-release.yml/runs?branch=main&event=workflow_dispatch"
                         f"&created=%3E%3D{cutoff}", "workflow_runs")
    runs = [run for run in attempts if run.get("display_title") == title and run.get("status") == "completed"]
    result = {}
    for candidate in runs:
        run_id = candidate["id"]
        try:
            run = authenticated_attempt(api, run_id, workflow, title, "workflow_dispatch")
            if exact_job(api, run, "safari-accept") != "success":
                continue
            folder = report_artifact(api, run, f"little-leaf-safari-acceptance-{run_id}-1", root / str(run_id))
            record = load_json(folder / "safari-acceptance.json") if folder else None
            require(isinstance(record, dict) and record.get("schema") == SCHEMA and record.get("run") == run_id
                    and isinstance(record.get("scope"), dict),
                    "The authenticated device evidence archive is absent or mismatched")
            finished = timestamp(run["updated_at"])
            review = github_publication_review(api, run_id, run["head_sha"])
            row = observation(record["scope"]["observation"], finished)
            if row["target"] not in web or web[row["target"]].get("status") != "verified":
                continue
            scope = expected_scope(common, qualified, web[row["target"]], row)
            accepted = timestamp(record["accepted_at"])
            require(matches(record, {"scope": scope, "protected_review": review})
                    and timestamp(run["created_at"]) <= accepted <= finished
                    and timestamp(row["observed_at"]) <= accepted
                    and hashlib.sha256(canonical(scope)).hexdigest() == record.get("scope_sha256")
                    and authorize((folder / "approval.json").read_bytes(), (folder / "approval.sig").read_bytes(),
                                  stage="publish", expected_scope=scope, now=accepted) == record.get("approval_sha256"),
                    "Device evidence names a different provider revision or protected review")
            key = (row["target"], row["device"])
            result.setdefault(key, []).append(record)
        except (KeyError, OSError, ValueError, RuntimeError) as error:
            print(f"Safari device evidence from {run_id} unavailable: {type(error).__name__}", flush=True)
    latest = {}
    for key, records in result.items():
        def observed(record):
            return timestamp(record["scope"]["observation"]["observed_at"])

        newest = max(map(observed, records))
        concurrent = [record for record in records if observed(record) == newest]
        if all(record["scope"] == concurrent[0]["scope"] for record in concurrent):
            latest[key] = max(concurrent, key=lambda record: record["run"])
    return latest


def device_table(receipts):
    lines = ["| Web destination | Physical Safari device | Startup | Synthetic save | Cold reopen | Reviewed evidence |",
             "| --- | --- | --- | --- | --- | --- |"]
    for target in ("web-firebase", "web-itch"):
        for device in DEVICES:
            record = receipts.get((target, device))
            if record is None:
                lines.append(f"| {target} | {device} | pending | pending | pending | unavailable |")
                continue
            row = record["scope"]["observation"]
            results = []
            ready = True
            for check in CHECKS:
                passed = row["checks"][check]
                results.append("passed" if passed else "failed" if ready else "blocked")
                ready = ready and passed
            link = f"https://github.com/{REPOSITORY}/actions/runs/{record['run']}/attempts/1"
            hardware = f"{row['device_model']} · OS {row['os_version']} · Safari {row['safari_version']}"
            lines.append(f"| {target} | {hardware} | {' | '.join(results)} | "
                         f"[Reviewed attempt]({link}) · [Device recording]({row['evidence_url']}) |")
    return lines


def input_bytes(name):
    value = os.environ.get(name, "")
    require(0 < len(value) <= 2 * MAX_BYTES, "Expected bounded Safari observation and approval inputs")
    return base64.b64decode(value, validate=True)


def main():
    from .delivery_summary import protected_web_evidence, qualification

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("plan", "accept"))
    parser.add_argument("--tag", required=True)
    parser.add_argument("--run", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    api = GitHub(os.environ["GH_TOKEN"])
    now = datetime.now(timezone.utc)
    row = observation(json.loads(input_bytes("SAFARI_OBSERVATION")), now)
    review = None
    if args.operation == "accept":
        require(os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
                and os.environ.get("GITHUB_RUN_ATTEMPT") == "1"
                and os.environ.get("GITHUB_WORKFLOW_REF") == f"{REPOSITORY}/{GITHUB_PUBLICATION_WORKFLOW}@refs/heads/main",
                "Safari acceptance requires the protected first-attempt main workflow")
        review = github_publication_review(api, int(os.environ["GITHUB_RUN_ID"]), os.environ["GITHUB_SHA"])
    verify_recording_reference(api, row)
    with tempfile.TemporaryDirectory(prefix="little-leaf-safari-evidence-") as scratch:
        root = Path(scratch)
        selected = consume(api, args.run, root / "common")
        common = selected["common"]
        require(common["schema_version"] == 3 and common["release_tag"] == args.tag,
                "Safari observation belongs to a different release")
        cutoff = selected["common_origin"]["run"]["created_at"]
        qualified = qualification(api, common, cutoff, root / "qualification")
        require(qualified is not None, "Web qualification is unavailable")
        web = protected_web_evidence(api, row["target"], common, qualified, cutoff, root / "web")
        require(isinstance(web, dict), "No authenticated Web publication for this observation")
        scope = expected_scope(common, qualified, web, row)
        provider = api.read(f"actions/runs/{web['publication_run']}/attempts/{web['publication_attempt']}")
        require(provider.get("status") == "completed" and timestamp(provider["updated_at"]) <= timestamp(row["observed_at"]),
                "Physical observation must follow the completed provider verification")
    args.output.mkdir(parents=True)
    (args.output / "scope.json").write_bytes(canonical(scope))
    if review is not None:
        grant, signature = input_bytes("SAFARI_GRANT"), input_bytes("SAFARI_SIGNATURE")
        accepted = datetime.now(timezone.utc)
        approval = authorize(grant, signature, stage="publish", expected_scope=scope, now=accepted)
        report = {"schema": SCHEMA, "scope": scope, "protected_review": review,
                  "run": review["run_id"], "approval_sha256": approval,
                  "scope_sha256": hashlib.sha256(canonical(scope)).hexdigest(),
                  "accepted_at": accepted.isoformat(timespec="seconds").replace("+00:00", "Z")}
        (args.output / "approval.json").write_bytes(grant)
        (args.output / "approval.sig").write_bytes(signature)
        (args.output / "safari-acceptance.json").write_bytes(canonical(report))


if __name__ == "__main__":
    main()

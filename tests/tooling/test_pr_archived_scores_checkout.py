"""Protect the ordinary-PR checkout boundary without relaxing source receipts."""
from pathlib import Path
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[2]
PIN = "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1"
PATTERNS = "/*\n!/docs/art-audio/scores/\n"
CAPABILITY_ROUTE = ("github.event_name == 'pull_request' && github.event.action == 'opened'"
                    " && github.head_ref == 'moon/web-capability-once-754-netlog-receipt' && github.run_attempt == 1")
LAUNCH_ROUTE = ("github.event_name == 'pull_request' && github.event.action == 'opened' && github.head_ref == 'moon/web-launch-once-757-short-scratch' && github.run_attempt == 1")
LAUNCH_STEP = "One reviewed private Chrome launch-only preflight (normally inert)"
CAPABILITY_STEP = "One reviewed private Web capability fixture (normally inert)"


class PrArchivedScoresCheckoutTests(unittest.TestCase):
    def test_checkout_has_mutually_exclusive_routes_and_one_archive_exclusion(self):
        jobs = yaml.safe_load((ROOT / ".github/workflows/build-web.yml").read_text())["jobs"]
        by_job = {"build": "needs.guard.outputs.parallel_ci", "play": "env.PLAY_LOCKED_PROVISION"}
        for name, selector in by_job.items():
            with self.subTest(job=name):
                job = jobs[name]
                self.assertEqual(job["env"]["ARCHIVE_FREE_CHECKOUT"], PATTERNS)
                checkouts = [step for step in job["steps"] if str(step.get("uses", "")).startswith("actions/checkout@")]
                self.assertEqual(len(checkouts), 1)
                checkout = checkouts[0]
                self.assertEqual(checkout["uses"], PIN)
                self.assertNotIn("if", checkout)
                self.assertEqual(checkout["with"], {
                    "fetch-depth": ("${{ (" + CAPABILITY_ROUTE + " || " + LAUNCH_ROUTE + ") && '2' || '1' }}"
                                    if name == "play" else 1),
                    "persist-credentials": False,
                    "sparse-checkout-cone-mode": False,
                    "sparse-checkout": "${{ " + selector + " == 'true' && env.ARCHIVE_FREE_CHECKOUT || '' }}",
                })
        for name, job in jobs.items():
            if name not in by_job:
                self.assertNotIn("ARCHIVE_FREE_CHECKOUT", job.get("env", {}))

    def test_only_the_one_shot_play_route_has_the_capability_step(self):
        jobs = yaml.safe_load((ROOT / ".github/workflows/build-web.yml").read_text())["jobs"]
        matches = [(name, index, step)
                   for name, job in jobs.items()
                   for index, step in enumerate(job["steps"])
                   if (step.get("name") == CAPABILITY_STEP
                       or "--stage-approved-hosted" in str(step.get("run", ""))
                       or "--run-approved-hosted" in str(step.get("run", "")))]
        self.assertEqual(len(matches), 1)
        name, index, step = matches[0]
        self.assertEqual(name, "play")
        self.assertEqual(step["name"], CAPABILITY_STEP)
        self.assertEqual([job_name for job_name, job in jobs.items() for item in job["steps"]
                          if "moon/web-capability-once-754-netlog-receipt" in str(item.get("with", {}).get("fetch-depth"))],
                         ["play"])
        self.assertEqual(step["if"], "env.PLAY_LOCKED_PROVISION == 'true' && " + CAPABILITY_ROUTE)
        self.assertEqual(step["timeout-minutes"], 4)
        self.assertEqual(step["env"], {
            "CI_INPUTS_ID": "${{ needs.build.outputs.inputs_id }}",
            "CI_INPUTS_DIGEST": "${{ needs.build.outputs.inputs_digest }}",
            "PLAYWRIGHT_MODULE": "${{ runner.temp }}/inbox-browser-tools/node_modules/playwright",
        })
        self.assertIn("python3 -B tools/qualification/web-capability-once-744/stage.py --stage-approved-hosted",
                      step["run"])
        self.assertIn("timeout --kill-after=10s 180s xvfb-run -a node", step["run"])
        self.assertIn("--run-approved-hosted", step["run"])
        steps = jobs[name]["steps"]
        self.assertEqual(steps[index - 1]["name"], "Record normal PCK directory sizes in Play evidence")
        self.assertEqual(steps[index + 2]["uses"], "actions/upload-artifact@043fb46d1a93c77aae656e7c1c64a875d1fc6a0a")
        self.assertEqual(steps[index + 2]["if"], "always()")
        self.assertEqual(steps[index + 2]["with"]["path"], "${{ runner.temp }}/browser-evidence/")

    def test_only_the_new_launch_route_runs_the_launch_only_step(self):
        jobs = yaml.safe_load((ROOT / ".github/workflows/build-web.yml").read_text())["jobs"]
        matches = [(name, index, step) for name, job in jobs.items()
                   for index, step in enumerate(job["steps"])
                   if step.get("name") == LAUNCH_STEP or "--stage-launch-approved-hosted" in str(step.get("run", "")) or "--run-launch-approved-hosted" in str(step.get("run", ""))]
        self.assertEqual(len(matches), 1)
        name, index, step = matches[0]
        self.assertEqual(name, "play")
        self.assertEqual(step["name"], LAUNCH_STEP)
        self.assertEqual(step["if"], "env.PLAY_LOCKED_PROVISION == 'true' && " + LAUNCH_ROUTE)
        self.assertEqual(step["timeout-minutes"], 2)
        self.assertEqual(step["env"], {"PLAYWRIGHT_MODULE": "${{ runner.temp }}/inbox-browser-tools/node_modules/playwright"})
        self.assertIn("timeout --kill-after=5s 40s xvfb-run -a node", step["run"])
        self.assertIn("--stage-launch-approved-hosted", step["run"])
        self.assertIn("--run-launch-approved-hosted", step["run"])
        self.assertNotIn("--stage-approved-hosted", step["run"])
        self.assertEqual(jobs[name]["steps"][index-1]["name"], CAPABILITY_STEP)
        self.assertEqual(jobs[name]["steps"][index+1]["uses"], "actions/upload-artifact@043fb46d1a93c77aae656e7c1c64a875d1fc6a0a")

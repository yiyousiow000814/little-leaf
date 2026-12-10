"""Offline checks for the selected CI plan shown in the guard summary."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tools.ci.pr_ci_scope import plan_summary

ROOT = Path(__file__).resolve().parents[2]


def plan(scope="full", ordinary="true", count=3):
    return {
        "CI_SCOPE": scope,
        "PARALLEL_CI": ordinary,
        "ENGINE_COUNT": str(count),
        "ENGINE_MATRIX": json.dumps(list(range(count))),
    }


class PlanSummaryTests(unittest.TestCase):
    def test_lightweight_pr_skips_native_shards_and_uses_guard(self):
        summary = plan_summary(plan(scope="lightweight"))
        self.assertIn("CI route: Lightweight PR", summary)
        self.assertIn("Native engine shards: 0 (skipped)", summary)
        self.assertIn("Required preflight: Guard job", summary)

    def test_full_parallel_ci_uses_separate_preflight_and_reads_shard_count(self):
        for count in (3, 7):
            with self.subTest(count=count):
                summary = plan_summary(plan(count=count))
                self.assertIn("CI route: Full CI (ordinary parallel route)", summary)
                self.assertIn(f"Native engine shards: {count}\n", summary)
                self.assertIn("Required preflight: Separate preflight job", summary)

    def test_full_main_uses_guard(self):
        summary = plan_summary(plan(ordinary="false", count=2))
        self.assertIn("CI route: Full CI (non-ordinary route)", summary)
        self.assertIn("Native engine shards: 2\n", summary)
        self.assertIn("Required preflight: Guard job", summary)

    def test_missing_or_invalid_outputs_do_not_report_a_route(self):
        valid = plan()
        missing = [{key: value for key, value in valid.items() if key != missing_key}
                   for missing_key in valid]
        invalid = [
            {"CI_SCOPE": "passed"},
            {"PARALLEL_CI": "unknown"},
            {"CI_SCOPE": "lightweight", "PARALLEL_CI": "false"},
            {"ENGINE_COUNT": "0"},
            {"ENGINE_COUNT": "03"},
            {"ENGINE_COUNT": "4"},
            {"ENGINE_MATRIX": "["},
            {"ENGINE_MATRIX": "null"},
            {"ENGINE_MATRIX": "[]", "ENGINE_COUNT": "0"},
            {"ENGINE_MATRIX": "[0,1,1]"},
            {"ENGINE_MATRIX": "[false,1,2]"},
        ]
        for inputs in missing + [valid | overrides for overrides in invalid]:
            with self.subTest(inputs=inputs):
                summary = plan_summary(inputs)
                self.assertIn("Plan unavailable", summary)
                self.assertNotIn("CI route:", summary)
                self.assertNotIn("passed", summary.lower())

    def test_cli_appends_plan_only_to_step_summary(self):
        with tempfile.TemporaryDirectory() as directory:
            summary = Path(directory) / "summary.md"
            summary.write_text("Existing summary\n", encoding="utf-8")
            env = os.environ | plan() | {"GITHUB_STEP_SUMMARY": str(summary)}
            subprocess.run(
                [sys.executable, "tools/ci/pr_ci_scope.py", "--summarize-plan"],
                cwd=ROOT, env=env, check=True,
            )
            self.assertEqual(
                summary.read_text(encoding="utf-8"), "Existing summary\n" + plan_summary(env)
            )
            self.assertIn("See the final gate for the result", plan_summary(env))
            self.assertNotIn("passed", plan_summary(env).lower())
            result = subprocess.run(
                [sys.executable, "tools/ci/pr_ci_scope.py", "--summarize-plan"],
                cwd=ROOT, env=env | {"GITHUB_STEP_SUMMARY": directory},
                check=True, capture_output=True, text=True,
            )
            self.assertIn("Unable to write the selected CI plan summary", result.stderr)

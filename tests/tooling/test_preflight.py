"""The local preflight reuses ordinary guard contracts without extra jobs."""
import contextlib
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from ci import preflight


class PreflightTests(unittest.TestCase):
    def test_complete_guard_keeps_one_discovery_and_all_node_fixtures(self):
        commands = [command for _, command in preflight.commands(tag="v0.1.11")]
        self.assertEqual(commands[0][-2:], ["--tag", "v0.1.11"])
        self.assertEqual(commands[1][-1], "tools/qualification/verify_prebaked_atlases.py")
        self.assertEqual(commands[2][1:], ["-m", "unittest", "discover", "-s", "tests/tooling", "-t", ".", "-p", "test_*.py", "-v"])
        self.assertEqual(len(commands), 29)
        self.assertIn(["node", "tests/persistence/google_binding.js"], commands[3:])
        self.assertIn(["node", "--check", "tests/diagnostics/google_binding_native_web.js"], commands[3:])
        self.assertEqual(len({tuple(command) for command in commands}), len(commands))
        self.assertEqual(commands[3:], [["node", *check.split()] for check in preflight.NODE_CHECKS])
        self.assertIn(["node", "tests/persistence/layout_hold_codec.js"], commands[3:])

    def test_release_mode_runs_existing_contracts_once_without_full_discovery(self):
        commands = [command for _, command in preflight.commands(release=True)]
        self.assertEqual(len(commands), 3)
        self.assertNotIn("discover", commands[-1])
        self.assertEqual(len(set(preflight.RELEASE_TESTS)), len(preflight.RELEASE_TESTS))
        suite = unittest.defaultTestLoader.loadTestsFromNames(commands[-1][3:-1])
        def ids(group):
            for test in group:
                yield from ids(test) if isinstance(test, unittest.TestSuite) else [test.id()]
        selected = list(ids(suite))
        self.assertEqual(len(selected), len(set(selected)))
        self.assertIn("tests.tooling.test_common_tag.CommonTagTests.test_explicit_main_fetch_binds_checkout_fetch_head_without_weakening_chronology", selected)
        self.assertIn("tests.tooling.test_common_tag.PlatformTests.test_canonical_attempt_drift_is_refused_before_artifact_access", selected)
        self.assertIn("tests.tooling.test_common_tag.PlatformTests.test_workflow_cli_authenticates_attempt_and_real_fetched_history_together", selected)
        self.assertFalse(any("_FailedTest" in name for name in selected))

    def test_snapshot_and_missing_tracked_file_fail_at_the_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            script = root / "tools/ci/preflight.py"
            script.parent.mkdir(parents=True)
            shutil.copyfile(preflight.__file__, script)
            # Do not inherit a caller's index, configuration, templates or hooks.
            env = {name: value for name, value in os.environ.items()
                   if not name.startswith("GIT_")}
            env.update(
                GIT_CEILING_DIRECTORIES=str(root.parent), GIT_CONFIG_NOSYSTEM="1",
                GIT_CONFIG_GLOBAL=os.devnull, GIT_ATTR_NOSYSTEM="1",
                HOME=str(root), XDG_CONFIG_HOME=str(root), USERPROFILE=str(root),
            )

            def git(*args):
                subprocess.run(
                    ["git", "-c", f"core.attributesFile={os.devnull}",
                     "-c", f"core.hooksPath={root / 'no-hooks'}", *args],
                    cwd=root, env=env, check=True,
                )

            def run_preflight():
                return subprocess.run(
                    [sys.executable, str(script)], cwd=root, env=env,
                    capture_output=True, text=True,
                )

            snapshot = run_preflight()
            self.assertEqual(snapshot.returncode, 1)
            self.assertIn("use a full Little Leaf Git checkout", snapshot.stderr)
            self.assertNotIn("Preflight passed", snapshot.stdout)

            input_file = root / "fixture"
            input_file.touch()
            git("init", "--quiet", "--template=")
            git("add", "--", "fixture")
            input_file.unlink()
            missing = run_preflight()
            self.assertEqual(missing.returncode, 1)
            self.assertIn("tracked path 'fixture' is missing", missing.stderr)
            self.assertNotIn("Preflight passed", missing.stdout)

    def test_checkout_index_read_disables_fsmonitor_for_this_command(self):
        root = Path(__file__).resolve().parent
        with (
            patch.object(preflight, "ROOT", root),
            patch.object(preflight.subprocess, "check_output",
                         side_effect=[os.fsencode(root) + b"\n",
                                      os.fsencode(Path(__file__).name) + b"\0"]) as git,
        ):
            preflight.require_checkout()
        git.assert_called_with(
            ["git", "-c", "core.fsmonitor=", "ls-files", "--cached", "-z"], cwd=root
        )

    def test_missing_tool_blocks_ordinary_preflight_before_checks(self):
        with (
            patch.object(preflight, "require_checkout"),
            patch.object(preflight.shutil, "which", side_effect=["/bin/bash", None]),
            patch.object(preflight.subprocess, "run") as run,
        ):
            with self.assertRaisesRegex(SystemExit, "node must be on PATH"):
                preflight.main([])
        run.assert_not_called()

    def test_failed_guard_stops_before_other_checks(self):
        with patch.object(preflight.subprocess, "run", side_effect=[SimpleNamespace(returncode=0), SimpleNamespace(returncode=7)]) as run, contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(SystemExit, "atlas provenance.*exit 7"):
                preflight.main(["--release"])
        self.assertEqual(run.call_count, 2)
        self.assertTrue(all(call.kwargs == {"cwd": preflight.ROOT} for call in run.call_args_list))


if __name__ == "__main__":
    unittest.main()

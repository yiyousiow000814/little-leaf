from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
# These two root paths are reserved for real profile data, not test fixtures.
PROFILE_ROOTS = ("user-data", "player-data")


def tracked_profile_count():
    result = subprocess.run(
        ["git", "ls-files", "--cached", "-z", "--",
         *(f":(top,literal){path}" for path in PROFILE_ROOTS)],
        cwd=ROOT,
        check=True,
        stdout=subprocess.PIPE,
    )
    return sum(bool(path) for path in result.stdout.split(b"\0"))


class TrackedPlayerProfilePolicyTests(unittest.TestCase):
    def test_real_profile_roots_are_not_tracked(self):
        self.assertEqual(
            tracked_profile_count(),
            0,
            "Git tracks entries under reserved user-data or player-data roots. "
            "Keep these local and use tests/fixtures for synthetic data.",
        )

    def test_counts_nul_delimited_paths_without_printing_names(self):
        with patch(__name__ + ".subprocess.run") as run:
            run.return_value.stdout = b"user-data/folder with spaces/save\0player-data\0"
            self.assertEqual(tracked_profile_count(), 2)
            args, kwargs = run.call_args
            self.assertIn(":(top,literal)user-data", args[0])
            self.assertIn(":(top,literal)player-data", args[0])
            self.assertTrue(kwargs["check"])

    def test_tracked_profiles_fail_without_identifying_the_file(self):
        with patch(__name__ + ".subprocess.run") as run:
            run.return_value.stdout = b"player-data/synthetic-canary-name.json\0"
            with self.assertRaisesRegex(AssertionError, "reserved user-data or player-data") as err:
                self.test_real_profile_roots_are_not_tracked()
            self.assertNotIn("synthetic-canary-name", str(err.exception))

    def test_missing_git_index_is_not_treated_as_clean(self):
        with patch(__name__ + ".subprocess.run") as run:
            run.side_effect = subprocess.CalledProcessError(128, ["git", "ls-files"])
            with self.assertRaises(subprocess.CalledProcessError):
                tracked_profile_count()

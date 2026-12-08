import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
# These two root paths are reserved for real profile data, not test fixtures.
PROFILE_ROOTS = ("user-data", "player-data")
GODOT_PROJECT_CACHE_ROOTS = ("game/.godot",)


def tracked_path_count(roots, cwd=ROOT, env=None):
    # Empty disables both older pathname-based Git and newer Boolean Git.
    result = subprocess.run(
        ["git", "-c", "core.fsmonitor=", "ls-files", "--cached", "-z", "--",
         *(f":(top,literal){path}" for path in roots)],
        cwd=cwd,
        env=env,
        check=True,
        stdout=subprocess.PIPE,
    )
    return sum(bool(path) for path in result.stdout.split(b"\0"))


def tracked_profile_count():
    return tracked_path_count(PROFILE_ROOTS)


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
            self.assertEqual(args[0][:3], ["git", "-c", "core.fsmonitor="])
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


class TrackedGodotProjectCachePolicyTests(unittest.TestCase):
    def test_game_editor_cache_is_not_tracked(self):
        self.assertEqual(
            tracked_path_count(GODOT_PROJECT_CACHE_ROOTS),
            0,
            "Git tracks generated entries under game/.godot. "
            "Keep Godot editor and import caches local.",
        )

    def test_exact_cache_pathspec_excludes_source_inputs(self):
        with TemporaryDirectory(prefix="little-leaf-index-") as scratch:
            root = Path(scratch)
            # Never use a caller's Git index, config, attributes, filters or hooks.
            git_env = {name: value for name, value in os.environ.items()
                       if not name.startswith("GIT_")}
            git_env.update(
                GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_ATTR_NOSYSTEM="1",
                HOME=str(root), XDG_CONFIG_HOME=str(root), USERPROFILE=str(root),
            )

            def git(*args):
                subprocess.run(
                    ["git", "-c", f"core.attributesFile={os.devnull}",
                     "-c", f"core.hooksPath={root / 'no-hooks'}", *args],
                    cwd=root,
                    env=git_env,
                    check=True,
                )

            git("init", "--quiet", "--template=")
            (root / ".gitignore").write_text(".godot/\n", encoding="utf-8")

            def stage(relative_path):
                path = root / relative_path
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"synthetic index fixture\n")
                git("add", "--force", "--", relative_path)

            stage("game/project.godot")
            stage("game/assets/cache/furniture-atlas.png")
            stage("game/assets/cache/furniture-atlas.png.import")
            stage("game/scripts/gameplay/cafe_work_claims.gd.uid")
            self.assertEqual(tracked_path_count(GODOT_PROJECT_CACHE_ROOTS, root, git_env), 0)
            stage("game/.godot/editor/project_metadata.cfg")
            self.assertEqual(tracked_path_count(GODOT_PROJECT_CACHE_ROOTS, root, git_env), 1)
            stage("game/.godot/imported/example.ctex")
            self.assertEqual(tracked_path_count(GODOT_PROJECT_CACHE_ROOTS, root, git_env), 2)

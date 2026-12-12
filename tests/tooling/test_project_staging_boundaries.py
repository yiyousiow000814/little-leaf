"""Stage real filesystem fixtures through the production source layout API."""

from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from tools.build.project_layout import stage_project


class ProjectStagingBoundaryTests(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.repo = self.root / "repository"
        self.destination = self.root / "staged"
        self.sources = {
            "game/project.godot": '[application]\nconfig/name="Fixture"\n',
            "game/scripts/core/model.gd": "extends Node\n",
            "game/assets/notice.txt": "Shipped asset attribution\n",
            "platform/web/index.html": "<!doctype html>\n",
            "platform/firebase/firebase.json": "{}\n",
            "tools/release/publish.py": "# Host-only operations\n",
            "tests/tooling/test_staging.py": "# Test fixture\n",
            "docs/testing/criteria.md": "# Test criteria\n",
            "docs/release/approval.md": "# Release approval\n",
            ".github/workflows/ci.yml": "name: CI\n",
        }
        for path, content in self.sources.items():
            self.write_source(path, content)

    def write_source(self, name, content):
        destination = self.repo / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(content, encoding="utf-8")

    def staged(self):
        return {p.relative_to(self.destination).as_posix(): p.read_text(encoding="utf-8")
                for p in self.destination.rglob("*") if p.is_file()}

    def test_default_staging_contains_game_and_web_layers_only(self):
        stage_project(self.repo, self.destination)
        expected = {
            "project.godot": self.sources["game/project.godot"],
            "scripts/core/model.gd": self.sources["game/scripts/core/model.gd"],
            "assets/notice.txt": self.sources["game/assets/notice.txt"],
            "web/index.html": self.sources["platform/web/index.html"],
        }
        self.assertEqual(self.staged(), expected)

    def test_test_mode_adds_explicit_test_overlays_and_preserves_fixture_aliases(self):
        self.write_source("tests/queue_backward_fixture.gd", 'const M = preload("res://scripts/model.gd")\n')
        stage_project(self.repo, self.destination, tests=True)
        self.assertEqual(set(self.staged()), {
            "project.godot", "scripts/core/model.gd", "assets/notice.txt", "web/index.html",
            "tests/tooling/test_staging.py", "tests/queue_backward_fixture.gd", "docs/testing/criteria.md",
        })
        self.assertEqual(self.staged()["tests/queue_backward_fixture.gd"],
                         'const M = preload("res://scripts/core/model.gd")\n')

    def test_canonical_game_cannot_stage_test_or_publication_layers(self):
        for name in (".github", "docs", "platform", "tests", "tools", "web"):
            with self.subTest(name=name):
                invalid = self.repo / "game" / name
                invalid.mkdir()
                for testing in (False, True):
                    with self.assertRaisesRegex(ValueError, f"game/{name}"):
                        stage_project(self.repo, self.destination, tests=testing)
                    self.assertFalse(self.destination.exists())
                invalid.rmdir()

    def test_canonical_layer_collision_rejects_files_and_broken_links(self):
        self.write_source("game/tests", "plain file")
        try:
            (self.repo / "game/web").symlink_to(self.root / "missing-web", target_is_directory=True)
        except OSError as exc:
            if getattr(exc, "winerror", None) != 1314:
                raise
            # A Windows desktop without symlink privileges can still create a
            # real dangling directory junction. Keep both collision checks.
            subprocess.run(["cmd.exe", "/d", "/c", "mklink", "/J", "web", "missing-web"],
                           cwd=self.repo / "game", check=True, capture_output=True)
        self.assertFalse((self.repo / "game/web").exists())
        with self.assertRaisesRegex(ValueError, "game/tests, game/web"):
            stage_project(self.repo, self.destination)
        self.assertFalse(self.destination.exists())

    def test_case_alias_rejected_even_on_case_sensitive_hosts(self):
        self.write_source("game/Tests/probe.gd", "extends Node\n")
        with self.assertRaisesRegex(ValueError, "game/Tests"):
            stage_project(self.repo, self.destination)
        self.assertFalse(self.destination.exists())

    def test_historical_flat_project_still_stages_without_canonical_overlays(self):
        root = self.root / "historical"
        (root / "tests").mkdir(parents=True)
        (root / "project.godot").write_text("# Historical project\n", encoding="utf-8")
        (root / "tests/control.txt").write_text("historical input\n", encoding="utf-8")
        stage_project(root, self.destination)
        self.assertEqual(self.staged(), {
            "project.godot": "# Historical project\n", "tests/control.txt": "historical input\n",
        })

"""Stage real filesystem fixtures through the production source layout API."""

from pathlib import Path, PurePosixPath
import re
import subprocess
from tempfile import TemporaryDirectory
import unittest

from tools.build.project_layout import stage_project


def check_resource_metadata(root, paths):
    """Check tracked Godot sidecars before any editor import can rewrite them."""
    owners = {}
    for name in sorted(paths):
        path = PurePosixPath(name)
        if requires_raw_input(path) and name + ".import" not in paths:
            raise ValueError(f"{name}: missing raw HUD import")
        if path.suffix not in (".uid", ".import"):
            continue
        source = path.with_suffix("").as_posix()
        if source not in paths:
            raise ValueError(f"{name}: missing tracked source")
        text = (root / name).read_text(encoding="utf-8")
        if path.suffix == ".import":
            if re.findall(r'^source_file="([^"]+)"$', text, re.M) != ["res://" + source]:
                raise ValueError(f"{name}: incorrect source_file")
            importers = re.findall(r'^importer="([^"]+)"$', text, re.M)
            if len(importers) != 1:
                raise ValueError(f"{name}: expected one importer")
            if importers == ["keep"]:
                continue
            if requires_raw_input(path.with_suffix("")):
                raise ValueError(f"{name}: raw HUD input requires importer=keep")
            ids = re.findall(r'^uid="([^"]+)"$', text, re.M)
        else:
            ids = [text.strip()]
        if len(ids) != 1 or not re.fullmatch(r"uid://[a-z0-9]+", ids[0]):
            raise ValueError(f"{name}: invalid UID")
        if ids[0] in owners:
            raise ValueError(f"{name}: duplicate UID with {owners[ids[0]]}")
        owners[ids[0]] = name


def requires_raw_input(path):
    # CafeHud reads these as bytes or loads the actual font file.
    if path.suffix in (".png", ".svg"):
        return path.as_posix().startswith(("assets/ui/wood_hud/", "assets/ui/fidelity_hud/"))
    return path.as_posix() in ("assets/fonts/Nunito-Variable.ttf", "assets/fonts/Nunito-ExtraBold.ttf")


class ProjectResourceTests(unittest.TestCase):
    def test_tracked_game_resources(self):
        game = Path(__file__).resolve().parents[2] / "game"
        files = subprocess.check_output(["git", "ls-files", "-z"], cwd=game)
        paths = set(files.decode("utf-8").split("\0")) - {""}
        self.assertIn("project.godot", paths)
        check_resource_metadata(game, paths)

    def test_editor_repair_cannot_hide_broken_inputs(self):
        with TemporaryDirectory() as scratch:
            root = Path(scratch)
            image = "assets/ui/fidelity_hud/face.png"
            sidecar = root / (image + ".import")
            sidecar.parent.mkdir(parents=True)
            original = f'[remap]\nimporter="keep"\n[deps]\nsource_file="res://{image}"\n'
            sidecar.write_text(original, encoding="utf-8")
            script = root / "actor.gd.uid"
            script.write_text("uid://abc\n", encoding="utf-8")
            paths = {image, image + ".import", "actor.gd", "actor.gd.uid"}
            check_resource_metadata(root, paths)
            for removed, error in (("actor.gd", "missing tracked source"),
                                   (image + ".import", "missing raw HUD import")):
                with self.assertRaisesRegex(ValueError, error):
                    check_resource_metadata(root, paths - {removed})
            for changed, error in (("keep", "importer=keep"), (image, "incorrect source_file")):
                sidecar.write_text(original.replace(changed, "wrong"), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, error):
                    check_resource_metadata(root, paths)
            sidecar.write_text(original, encoding="utf-8")
            imported = 'importer="texture"\nuid="uid://abc"\nsource_file="res://tile.png"\n'
            (root / "tile.png.import").write_text(imported, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate UID"):
                check_resource_metadata(root, paths | {"tile.png", "tile.png.import"})
            script.write_text("bad-uid\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid UID"):
                check_resource_metadata(root, paths)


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

    def test_staging_embeds_one_copy_of_each_module_and_keeps_the_templates(self):
        root = Path(__file__).resolve().parents[2]
        for name in ('little_leaf_shell.html', 'little_leaf_crazygames_shell.html',
                     'little_leaf_inbox.js', 'little_leaf_save_log.js', 'little_leaf_vault.js',
                     'little_leaf_preferences.js', 'little_leaf_crazygames.js'):
            self.write_source('platform/web/' + name, (root / 'platform/web' / name).read_text(encoding='utf-8'))
        stage_project(self.repo, self.destination)
        for shell in ('little_leaf_shell.html', 'little_leaf_crazygames_shell.html'):
            source = (self.repo / 'platform/web' / shell).read_bytes()
            emitted = (self.destination / 'web' / shell).read_bytes()
            self.assertEqual(source.count(b'/* @inline '), 4)
            self.assertNotIn(b'/* @inline ', emitted)
            for name in ('inbox', 'save_log', 'vault', 'preferences', 'crazygames'):
                module = self.destination / 'web' / ('little_leaf_' + name + '.js')
                expected = name in ('inbox', 'save_log', 'vault') or (name == 'crazygames') == ('crazygames' in shell)
                self.assertEqual(emitted.count(module.read_bytes().strip()), int(expected), (shell, name))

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

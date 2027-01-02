"""Check the required café inputs before exporting any platform."""
import hashlib
from pathlib import Path
import re
import unittest

from build.build_web import PRODUCTION_FILES, resource_name, source_path


GAME = Path(__file__).resolve().parents[2] / "game"


class LiveRendererResources(unittest.TestCase):
    def test_all_exports_ship_the_runtime_inputs(self):
        presets = (GAME / "export_presets.cfg").read_text()
        filters = re.findall(r'^include_filter="([^"]*)"', presets, re.MULTILINE)
        self.assertGreater(len(filters), 0)
        self.assertEqual(len(filters), len(re.findall(r'^\[preset\.\d+\]$', presets, re.MULTILINE)))
        inputs = {"cafe_planes.bin", "steam.bin", "traffic.bin", "terrain.bin"}
        inputs.add("quality/levels.json")
        for dependency in ("quality/quality.gd", "quality/menu.gd", "quality/page.gd"):
            self.assertIn(dependency, PRODUCTION_FILES)
            self.assertEqual(source_path(GAME.parent, dependency), GAME / dependency)
            self.assertTrue((GAME / dependency).is_file())
        for name in inputs:
            with self.subTest(resource=name):
                label = resource_name("game/" + name)
                self.assertIn(label, PRODUCTION_FILES)
                self.assertEqual(source_path(GAME.parent, label), GAME / name)
        for index, entries in enumerate(filters):
            with self.subTest(preset=index):
                self.assertFalse(inputs.difference(entries.split(",")))

    def test_atlas_inputs_match_the_release_settings(self):
        settings = (GAME / "project.godot").read_text().splitlines()
        self.assertFalse(any(line.startswith("render/atlas_layers=") for line in settings))
        for layer in ("traffic", "terrain"):
            digest = hashlib.sha256((GAME / (layer + ".bin")).read_bytes()).hexdigest()
            self.assertIn(f'render/{layer}_sha256="{digest}"', settings)
        planes = (GAME / "cafe_planes.bin").read_bytes()
        steam = hashlib.sha256((GAME / "steam.bin").read_bytes()).hexdigest()
        self.assertIn(steam.encode(), planes)
        main = (GAME / "scripts/main.gd").read_text()
        self.assertIn(hashlib.sha256(planes).hexdigest(), main)

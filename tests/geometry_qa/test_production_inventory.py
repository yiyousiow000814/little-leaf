"""Controls for procedural producer identity extraction and omission alerts."""

import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.geometry_qa import production_inventory as inventory


def _copy_sources(source, destination, paths):
    for path in paths:
        target = destination / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((source / path).read_bytes())


class ProductionInventoryTests(unittest.TestCase):
    def setUp(self):
        override = os.environ.get("LITTLE_LEAF_GEOMETRY_INVENTORY_SOURCE")
        self.root = Path(override) if override else Path(__file__).resolve().parents[2]
        if not (self.root / inventory.SHELTER).is_file():
            if override:
                self.fail(f"Missing inventory source in {self.root}")
            self.skipTest("Use a full Git checkout or LITTLE_LEAF_GEOMETRY_INVENTORY_SOURCE.")

    def test_reviewed_checkout_contains_the_active_procedural_families(self):
        rows, issues = inventory.discover(self.root)
        keys = {(category, identity) for category, identity, _, _ in rows}
        self.assertTrue({
            ("food", "plated_meal"), ("drink", "juice"), ("utensil", "dining_spoon"),
            ("container", "stove_pan_lid"), ("building", "starter_cafe_shell"),
            ("building", "bus_stop_shelter"), ("apparel", "chef_toque"),
            ("vehicle", "road_car"), ("vehicle", "street_bus"), ("effect", "sink_water_stream"),
            ("debris", "crumbs"), ("scenery", "planting_fern"), ("surface", "parking_driveway_crossing"),
        } <= keys)
        self.assertTrue({("food", "stove_pan_food"), ("utensil", "cooking_spatula")}.isdisjoint(keys))
        self.assertTrue(all((self.root / path).is_file() and properties["producer"] for _, _, path, properties in rows))
        self.assertTrue(all("dimensions" not in properties for _, _, _, properties in rows))
        if (self.root / ".manifest.json").is_file():
            paths = json.loads((self.root / ".manifest.json").read_text(encoding="utf-8"))["paths"]
            self.assertEqual(inventory.discover(self.root, paths)[1], ())
            altered_paths = paths + ["game/scripts/rendering/new_world_asset.gd"]
            self.assertTrue(any("paths changed" in issue for issue in inventory.discover(self.root, altered_paths)[1]))
        elif issues:
            self.assertTrue(all("inventory review" in issue for issue in issues), issues)

    def test_detects_additional_generated_variants_and_signals_review(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            _copy_sources(self.root, root, (inventory.NEIGHBORHOOD, inventory.GREENERY))
            producer = root / inventory.GREENERY
            content = producer.read_bytes()
            self.assertEqual(content.count(b"pockets.append(fern)"), 1)
            endline = b"\r\n" if b"\r\n" in content else b"\n"
            producer.write_bytes(content.replace(
                b"pockets.append(fern)", b"pockets.append(fern)" + endline + b"\tpockets.append(clover)",
            ))
            caller = root / inventory.NEIGHBORHOOD
            caller.write_bytes(caller.read_bytes().replace(b"draw_pocket(a,POCKETS[i],i%3)", b"draw_pocket(a,POCKETS[i],i%4)"))
            records, issues = inventory.discover(root)
            self.assertIn(("scenery", "planting_clover"), {row[:2] for row in records})
            self.assertTrue(any(inventory.GREENERY in issue and "inventory review" in issue for issue in issues))

    def test_no_present_identity_claim_when_painter_removes_binding(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            _copy_sources(self.root, root, (inventory.VIEW,))
            painter = root / inventory.VIEW
            before = painter.read_bytes()
            self.assertEqual(before.count(b"elif action==\"mopping\""), 0)
            self.assertGreaterEqual(before.count(b"ellipse(brush"), 1)
            painter.write_bytes(before.replace(b"ellipse(brush", b"ellipse(new_brush"))
            records, issues = inventory.discover(root)
            self.assertNotIn(("tool", "mop"), {row[:2] for row in records})
            self.assertTrue(any("procedure for tool:mop" in issue for issue in issues))

import unittest
from hashlib import sha256
from pathlib import Path

from tools.geometry_qa import handoff


class AssetHandoff(unittest.TestCase):
    def test_new_product_preserves_interleaved_slots_and_turn_aliases(self):
        def asset(category, name):
            return dict(category=category, id=f"{category}:{name}", geometry={},
                        registered=True, source="fixture")

        part = dict(anchor=[0, 0], bounds=[0, 0, 1, 1], art="test",
                    sequence=["heat", "new", "payload"])
        turns = [[dict(part, turn=i)] for i in range(4)]
        layer = dict(asset="atlas-part:new", requests=[f"new/{i}" for i in range(4)])
        reference = Path(handoff.__file__).with_name("master_geometry.json")
        manifest = dict(products={"furniture:new": turns}, layers={"new/0": layer},
                        reference_sha256=sha256(reference.read_bytes()).hexdigest(), source_revision="test")
        report = dict(revision="test", inventory_issues=[], offline_assets=manifest,
                      inventory=[asset("furniture", "new"), asset("atlas-part", "new"), asset("tree", "oak")])
        result = handoff.coverage(report)
        self.assertEqual(result["assets"]["furniture:new"]["part_commands"][3][0],
                         [{"slot": "heat"}, {"crop": "new/0"}, {"slot": "payload"}])
        self.assertEqual(result["assets"]["tree:oak"]["resource"], "UNKNOWN")
        self.assertFalse(result["ready"])
        part["sequence"].insert(0, "missing")
        with self.assertRaisesRegex(ValueError, "Unresolved"):
            handoff.coverage(report)
        part["sequence"].pop(0)
        layer["requests"].pop()
        with self.assertRaisesRegex(ValueError, "directional"):
            handoff.coverage(report)

    def test_transparent_white_is_not_a_premultiplied_gutter(self):
        pixels = bytes([0, 0, 0, 0, 41, 20, 15, 41])
        handoff.check_premultiplied(pixels)
        for bad in (bytes([255, 255, 255, 0]), bytes([0, 0, 42, 41])):
            with self.assertRaisesRegex(ValueError, "texel 2"):
                handoff.check_premultiplied(pixels+bad)

    def test_source_alpha_does_not_grant_displayed_ownership(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Packed page inspection requires Pillow")
        page = Image.new("RGBA", (10, 5))
        page.putpixel((2, 2), (0, 0, 0, 17))
        page.putpixel((7, 2), (0, 0, 0, 128))
        actor = dict(mask=[1, 1, 1], pivot=[-1, 8], xy=[7, 2])
        layer = dict(mask=[0, 1, 1], depth=1, tie="a", screen=[3, 4])
        cells = {"shirt": [0, [7, 2, 1, 1], [-1, 8]]}
        layers = [[1, "a", [3, 4], [0, [2, 2, 1, 1]]]]
        meta = dict(actors={"shirt": actor}, layers=[layer], items=[])

        def inspect():
            return handoff.check_packed(meta, bytes([17, 128]), [page], cells, [page], layers, [], {}, premultiplied=True)

        self.assertEqual(inspect()["displayed_owner"], "UNKNOWN")
        for target, key, fault in ((layer, "tie", "b"), (actor, "pivot", [8, -1]),
                                   (actor, "mask", [0, 1, 1])):
            original = target[key]
            target[key] = fault
            with self.assertRaises(ValueError):
                inspect()
            target[key] = original
        page.putpixel((5, 2), (0, 0, 0, 1))
        with self.assertRaisesRegex(ValueError, "gutter"):
            inspect()

    def test_rendered_coverage_respects_quantization_and_strict_threshold(self):
        coverage = handoff.displayed_coverage
        self.assertEqual(coverage([5, 9, 40], [205, 209, 240], .2), "HIT")
        self.assertEqual(coverage([5, 9, 40], [210, 214, 245], .2), "CLEAR")
        self.assertEqual(coverage([5, 9, 40], [209, 213, 244], .2), "UNKNOWN")
        with self.assertRaisesRegex(ValueError, "Incompatible"):
            coverage([0, 0, 0], [255, 222, 255], .2)
        with self.assertRaises(ValueError):
            coverage([0, -1, 0], [255, 255, 255], .2)

    def test_sparse_terrain_compares_rgba_in_world_coordinates(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Terrain page inspection requires Pillow")
        page = Image.new("RGBA", (16, 8), (20, 50, 80, 100))
        tiles = [[[-4, 3], [0, [2, 2, 4, 4]]], [[0, 3], [0, [10, 2, 4, 4]]]]
        self.assertEqual(handoff.terrain_joins([page], tiles[:1])["source_joins"], "UNKNOWN")
        self.assertEqual(handoff.terrain_joins([page], tiles)["texels"], 32)
        page.putpixel((6, 2), (20, 51, 80, 100))
        with self.assertRaisesRegex(ValueError, r"at \(0, 3\) channel 1"):
            handoff.terrain_joins([page], tiles)
        tiles[1][0][0] -= 1
        with self.assertRaisesRegex(ValueError, "interiors"):
            handoff.terrain_joins([page], tiles)

    def test_joint_witness_requires_opaque_bilinear_neighborhood(self):
        class Mask:
            mode = "L"
            size = (9, 9)

            def tobytes(self):
                return bytes([255]*42+[254]+[255]*38)

        self.assertAlmostEqual(handoff.opaque_radius(Mask(), [4.5, 4.5], 2), (2-2**.5)/2)
        self.assertEqual(handoff.opaque_radius(Mask(), [5.5, 4.5], 2), 0)
        self.assertEqual(handoff.opaque_radius(Mask(), [-5, 4.5], 2), 0)

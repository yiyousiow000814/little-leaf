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

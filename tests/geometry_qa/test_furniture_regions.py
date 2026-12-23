import unittest

from tools.geometry_qa import furniture_regions as regions
from tools.geometry_qa.registry import Asset, FURNITURE_ATLAS


class FurnitureRegions(unittest.TestCase):
    def test_removed_rug_slots_must_stay_empty(self):
        for turn in range(4):
            key = f"reserved_floor/{turn}"
            self.assertTrue(regions.guarded(key, [0, 0, 240, 136], [0, 0, 0, 0]))
            self.assertFalse(regions.guarded(key, [0, 0, 240, 136], [1, 1, 1, 1]))

    def test_future_turns_require_real_producer(self):
        props = dict(parent="atlas:furniture", coordinate_space="furniture-art-local",
                     visual_bounds=dict(representation="declared atlas crop", rect=[0, 0, 3, 2]),
                     transforms=dict(baked_quarter_turns=[0, 1, 2, 3]))
        args = ("atlas-part:future", "atlas-part", FURNITURE_ATLAS, props)
        self.assertEqual(regions.cases(Asset(*args)), tuple(f"future/{i}" for i in range(4)))
        self.assertFalse(regions.cases(Asset(*args, registered=False)))
        self.assertFalse(regions.cases(Asset(args[0], args[1], "other", props)))

    def test_shared_edges_and_one_pixel_intrusion(self):
        cells = {"a": [[0, 0, 4, 4], [1, 1, 2, 2]], "b": [[4, 0, 4, 4], [1, 1, 2, 2]]}
        expected = dict.fromkeys(cells, [4, 4])
        self.assertEqual(regions.check_cells(cells, expected, [8, 4]), {"a": [], "b": []})
        cells["b"][0][0] = 3
        self.assertEqual(regions.check_cells(cells, expected, [8, 4]), {"a": ["b"], "b": ["a"]})
        for x in (3.5, 5, -1, True):
            cells["b"][0][0] = x
            with self.assertRaises(ValueError):
                regions.check_cells(cells, expected, [8, 4])
        del cells["b"]
        with self.assertRaises(ValueError):
            regions.check_cells(cells, expected, [8, 4])

    def test_equal_size_turns_cannot_trade_sources(self):
        cells = {f"part/{i}": [[4*i, 0, 4, 4], [1, 1, 2, 2]] for i in reversed(range(4))}
        expected = dict.fromkeys(cells, [4, 4])
        regions.check_source_order(cells, expected, 16)
        # Same dimensions, guards and non-overlap even if both blits follow the wrong cells.
        cells["part/1"], cells["part/2"] = cells["part/2"], cells["part/1"]
        self.assertFalse(any(regions.check_cells(cells, expected, [16, 4]).values()))
        with self.assertRaisesRegex(ValueError, "part/1"):
            regions.check_source_order(cells, expected, 16)

    def test_least_waste_then_earliest_shelf(self):
        sizes = {"d": [12, 20], "c": [36, 24], "b": [36, 28], "a": [28, 32]}
        origins = {"a": [0, 0], "b": [0, 32], "c": [0, 60], "d": [36, 32]}
        cells = {k: [[*p, *sizes[k]], [1, 1, 2, 2]] for k, p in origins.items()}
        regions.check_source_order(cells, sizes, 48)
        for wrong in ([28, 0], [36, 60]):  # First fit; later equal-waste shelf.
            cells["d"][0][:2] = wrong
            with self.assertRaisesRegex(ValueError, "source for d"):
                regions.check_source_order(cells, sizes, 48)

    def test_single_image_still_requires_four_requested_turns(self):
        from copy import deepcopy
        asset = Asset("atlas-part:future", "atlas-part", FURNITURE_ATLAS, dict(
            parent="atlas:furniture", coordinate_space="furniture-art-local",
            visual_bounds=dict(representation="declared atlas crop", rect=[-2, -3, 5, 7]),
            transforms=dict(baked_quarter_turns=[0])))
        owners = {"future/0": asset}
        source = [20, 0, 20, 28]
        receipts = {}
        for name, dx, dh in (("control", 0, 0), ("pivot", 1, 0), ("dimensions", 0, 1)):
            draws = {f"future/{i}": [
                [[-2+dx, -3, 5, 7+dh], source, False, True],
                [[-19.25+dx, 38.5, 5, 7+dh], source, False, True],
            ] for i in range(4)}
            receipts[name] = dict(cells={"future/0": [source, [1, 1, 18, 26]]}, draws=draws)
        for actual, expected in regions.compare_draws(receipts, owners).values():
            self.assertEqual(actual, expected)
        for fault in ("missing", "wrong-source", "unmutated", "collateral"):
            damaged = deepcopy(receipts)
            if fault == "missing":
                del damaged["control"]["draws"]["future/2"]
            elif fault == "wrong-source":
                damaged["control"]["draws"]["future/3"][0][1] = [0, 0, 20, 28]
            elif fault == "unmutated":
                damaged["pivot"] = damaged["control"]
            else:
                damaged["dimensions"]["draws"]["future/1"][1][0][0] += 1
            with self.assertRaises(ValueError):
                regions.compare_draws(damaged, owners)

    def test_alpha_envelope(self):
        crop = [0, 0, 4, 4]
        blank = [0, 0, 0, 0]
        self.assertTrue(regions.guarded("bench_back/0", crop, [1, 1, 2, 2]))
        for ink in (blank, [0, 1, 2, 2], [1, 0, 2, 2], [1, 1, 3, 2], [1, 1, 2, 3]):
            self.assertFalse(regions.guarded("bench_back/0", crop, ink))
        for i in range(4):
            self.assertEqual(regions.guarded(f"stove_controls/{i}", crop, blank), i in (1, 2))

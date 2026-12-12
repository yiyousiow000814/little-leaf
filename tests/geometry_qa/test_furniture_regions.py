import unittest

from tools.geometry_qa import furniture_regions as regions
from tools.geometry_qa.registry import Asset, FURNITURE_ATLAS


class FurnitureRegions(unittest.TestCase):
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

    def test_alpha_envelope(self):
        crop = [0, 0, 4, 4]
        blank = [0, 0, 0, 0]
        self.assertTrue(regions.guarded("counter/0", crop, [1, 1, 2, 2]))
        for ink in (blank, [0, 1, 2, 2], [1, 0, 2, 2], [1, 1, 3, 2], [1, 1, 2, 3]):
            self.assertFalse(regions.guarded("counter/0", crop, ink))
        for i in range(4):
            self.assertEqual(regions.guarded(f"stove_controls/{i}", crop, blank), i in (1, 2))

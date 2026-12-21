"""Qualification of coordinate receipt intake with analytically known samples."""

from copy import deepcopy
import math
import unittest

from tools.geometry_qa.coordinates import CAPTURE_KIND, compare_coordinates

_SOURCE = "b59f17463f25b40f72ff5a2dac5d2195589a220c"


class CoordinateEvidenceTests(unittest.TestCase):
    def setUp(self):
        # Known quarter turn maps (x,z) to (-z,x). Compute the resulting
        # hard-coded example in canvas coordinates with origin (-8,33).
        self.report = {
            "capture_kind": CAPTURE_KIND,
            "source_revision": _SOURCE,
            "godot": "synthetic-format-control",
            "furniture": [{
                "turn": 1,
                "mode": "plain",
                "points": [[-8, 33], [-42, 50], [-42, 16], [-11.06, 26.01], [-11.06, -20.05]],
            }],
        }

    def results(self):
        return {row.case: row for row in compare_coordinates(self.report, expected_source_revision=_SOURCE)}

    def test_literal_furniture_quarter_turn_and_pivot(self):
        result = self.results()
        self.assertEqual(result["furniture/plain/1"].status, "PASS")
        self.assertEqual(result["furniture/plain/1/pivot"].status, "PASS")
        self.assertEqual(result["furniture/plain/0"].status, "UNKNOWN")
        self.assertEqual(len(result), 79)

    def test_wrong_axis_or_pivot_fails(self):
        points = self.report["furniture"][0]["points"]
        points[1][1] += 1
        points[0][0] += 3
        result = self.results()
        self.assertEqual(result["furniture/plain/1"].status, "FAIL")
        self.assertEqual(result["furniture/plain/1/pivot"].status, "FAIL")

    def test_missing_duplicate_wrong_revision_and_nonfinite_are_unknown(self):
        row = self.report["furniture"][0]
        points = row["points"]
        points[1][1] = math.nan
        self.assertEqual(self.results()["furniture/plain/1"].status, "UNKNOWN")
        self.report["furniture"].append(deepcopy(row))
        self.assertEqual(self.results()["furniture/plain/1/pivot"].status, "UNKNOWN")
        self.report["furniture"] = [row]
        self.report["source_revision"] = "0" * 40
        self.assertTrue(all(r.status == "UNKNOWN" for r in self.results().values()))

    def test_incorrect_finite_zoom_fails(self):
        self.report["cameras"] = [{"case": "portrait", "zoom": 1.2}]
        self.assertEqual(self.results()["camera/portrait/zoom"].status, "FAIL")
        self.assertEqual(self.results()["camera/portrait/origin"].status, "UNKNOWN")

    def test_camera_model_bounds_do_not_redefine_the_oracle(self):
        camera = {"case": "landscape", "map_size": [15, 12], "origin": [646.95187166, 258.56684492]}
        self.report["cameras"] = [camera]
        self.assertEqual(self.results()["camera/landscape/origin"].status, "PASS")
        camera["map_size"] = [14, 12]
        result = self.results()
        self.assertEqual(result["camera/landscape/map_size"].status, "FAIL")
        self.assertEqual(result["camera/landscape/origin"].status, "PASS")

    def test_resize_model_detects_anchor_loss_with_stable_zoom(self):
        resize_world = (8.32300570, 7.22257835)
        self.report["transition"] = {"resize_anchors": [resize_world] * 4, "resize_zooms": [.8] * 4}
        self.assertEqual(self.results()["transition/resize_anchors"].status, "PASS")
        self.report["transition"]["resize_anchors"][2] = (8.32300570, 7.0)
        result = self.results()
        self.assertEqual(result["transition/resize_anchors"].status, "FAIL")
        self.assertEqual(result["transition/resize_zooms"].status, "PASS")

    def test_picking_rejects_truncation_and_wrong_logical_member(self):
        picking = {
            "ground_cells": [[1, 3], [2, 3], [3, 3], [-1, 0], [0, 0], [2, 2], [2, 3], [0, 2], [2, 3], [0, 0]],
            "logical_items": [-1, -1, -1, -1, -1, -1, -1, 11, 11, -1],
            "view_membership": [True, True, False, False, False],
            "play_pick": -1,
        }
        self.report["picking"] = picking
        self.assertTrue(all(row.status == "PASS" for key, row in self.results().items() if key.startswith("picking/")))
        picking["logical_items"][1] = 11
        self.assertEqual(self.results()["picking/logical_items"].status, "FAIL")
        picking["logical_items"][1] = -1
        picking["ground_cells"][3][0] = 0
        picking["logical_items"][8] = 12
        picking.pop("play_pick")
        result = self.results()
        self.assertEqual(result["picking/ground_cells"].status, "FAIL")
        self.assertEqual(result["picking/logical_items"].status, "FAIL")
        self.assertEqual(result["picking/play_pick"].status, "UNKNOWN")

    def test_seated_visual_offset_must_not_leak_into_model(self):
        self.report["seating"] = {
            "visual_anchors": [(2.66, 3.5)] * 4 + [(2.51, 3.5), (2.445, 3.5), (2.445, 3.5)],
            "logical_positions": [(2.5, 3.5)] * 7,
        }
        self.assertEqual(self.results()["seating/visual_anchors"].status, "PASS")
        self.report["seating"]["logical_positions"][3] = (2.99, 3.5)
        result = self.results()
        self.assertEqual(result["seating/logical_positions"].status, "FAIL")
        self.assertEqual(result["seating/visual_anchors"].status, "PASS")


if __name__ == "__main__":
    unittest.main()

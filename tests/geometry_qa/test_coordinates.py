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
        self.assertEqual(len(result), 59)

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


if __name__ == "__main__":
    unittest.main()

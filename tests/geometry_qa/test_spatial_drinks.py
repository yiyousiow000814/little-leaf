"""Offline controls for the GEO19 drink geometry detector."""
from copy import deepcopy
import unittest

from tools.geometry_qa.spatial_drinks import CAPTURE_KIND, PHASES, compare_drinks


REVISION = "a" * 40


def drink_receipt():
    cases = {}
    for turn in range(4):
        for phase in PHASES:
            row = {"round": [], "ellipse": [], "mouth": [], "line": []}
            if phase != "stale":
                row["round"].append([[[-4, -9], [4, -9], [3, 0], [-3, 0]], 1])
                row["ellipse"].append([[0, 0], [3, 1]])
                row["mouth"].append([[0, -9], [4, 1]])
                row["line"].append([[-2, -8], [-1, -2], .8])
            if phase not in ("dry", "stale"):
                row["round"].append([[[-3, -6], [3, -6], [2, -1], [-2, -1]], .7])
                row["ellipse"].append([[0, -6], [3, 1]])
            if turn in (0, 3) and phase in ("quarter", "half", "three_quarters"):
                row["line"].append([[0, -10], [0, -8], .75])
            cases[f"{turn}/{phase}"] = row
    return {"capture_kind": CAPTURE_KIND, "source_revision": REVISION,
            "godot": "4.6.3.stable.official", "cases": cases}


def observations(receipt):
    return {row.case: row for row in compare_drinks(receipt, expected_source_revision=REVISION)}


class DrinkRuntimeTests(unittest.TestCase):
    def test_projected_liquid_and_centered_pour_pass(self):
        observed = observations(drink_receipt())
        self.assertEqual(len(observed), 76)
        self.assertEqual({row.status for row in observed.values()}, {"PASS"})
        self.assertGreater(observed["drinks/0/half/rim_entry"].measured["crossing_clearance_px"], 0)

    def test_vertex_and_ellipse_escape_detected_and_winding_invariant(self):
        receipt = drink_receipt()
        receipt["cases"]["0/ready"]["round"][0][0].reverse()
        receipt["cases"]["1/half"]["ellipse"][1][1] = [4, 1]
        receipt["cases"]["2/half"]["round"][1][0][2][0] = 7
        observed = observations(receipt)
        self.assertEqual(observed["drinks/0/ready/liquid_envelope"].status, "PASS")
        self.assertEqual(observed["drinks/1/half/liquid_envelope"].status, "FAIL")
        self.assertEqual(observed["drinks/2/half/liquid_envelope"].status, "FAIL")

    def test_stream_miss_hidden_rotation_and_stale_reservation(self):
        receipt = drink_receipt()
        missed = [[6, -10], [6, -8], .75]
        receipt["cases"]["0/half"]["line"][-1] = missed
        receipt["cases"]["1/half"]["line"].append([[0, -10], [0, -8], .75])
        receipt["cases"]["3/stale"] = deepcopy(receipt["cases"]["3/dry"])
        observed = observations(receipt)
        self.assertLess(observed["drinks/0/half/rim_entry"].measured["crossing_clearance_px"], 0)
        for key in ("0/half/rim_entry", "1/half/rim_entry", "3/stale/occupancy"):
            with self.subTest(key=key):
                self.assertEqual(observed[f"drinks/{key}"].status, "FAIL")

    def test_oblique_stroke_width_is_measured_across_the_chord(self):
        receipt = drink_receipt()
        # Crosses the chord at x=3.3. A .75px stroke at slope 1/4 can
        # occupy more than its radius along the horizontal chord.
        receipt["cases"]["0/half"]["line"][-1] = [[-0.7, -10], [7.3, -8], .75]
        self.assertEqual(observations(receipt)["drinks/0/half/rim_entry"].status, "FAIL")

    def test_early_stopping_stream_and_missing_or_stale_capture(self):
        receipt = drink_receipt()
        # Stops above the authored rim despite perfect lateral alignment.
        receipt["cases"]["0/half"]["line"][-1] = [[0, -10], [0, -9.3], .75]
        del receipt["cases"]["3/ready"]["mouth"]
        self.assertEqual(observations(receipt)["drinks/0/half/rim_entry"].status, "FAIL")
        self.assertEqual(observations(receipt)["drinks/3/ready/occupancy"].status, "UNKNOWN")
        receipt["source_revision"] = "b" * 40
        self.assertEqual({row.status for row in observations(receipt).values()}, {"UNKNOWN"})


if __name__ == "__main__":
    unittest.main()

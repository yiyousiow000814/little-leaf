"""Synthetic detector controls for independent functional calibration checks."""
import unittest

from tools.geometry_qa.calibration_spatial import (
    CAPTURE_KIND, FACINGS, FRONT_OFFSETS, JAMB_TESTS, STATIONS, compare_calibration_spatial,
)

REVISION = "3" * 40


def _control():
    work = {}
    for kind, reverse in STATIONS.items():
        for turn in range(4):
            dx, dz = FRONT_OFFSETS[(turn + 2 * reverse) % 4]
            work[f"{kind}/{turn}"] = {
                "cell": [4 + dx, 4 + dz], "center": [4.5 + dx, 4.5 + dz], "target": [4.5, 4.5],
                "offset": [-dx * .375, -dz * .375],
                "accessible": True, "accessible_when_blocked": False,
            }
    # Known right-angle arm fixture. Place each tip in the station's unmirrored plane.
    for turn, (x, y) in enumerate(((24.375, -12.1875), (24.375, 12.1875),
                                    (-24.375, 12.1875), (-24.375, -12.1875))):
        work[f"stove/{turn}"]["grips"] = [
            {"species": species, "seconds": seconds, "side": "near" if turn in (0, 3) else "far",
             "shoulder": [0, 0], "elbow": [5.5 * (60.5 / 72.5 - 1), 6.5 * 60.5 / 72.5], "hand": [5.5, 6.5], "solver_hand": [5.5, 6.5],
             "tip": [(5.5 if x > 0 else -5.5) - x, 6.5 - y],
             "near_hip": [2, -10], "near_foot": [2, -.5], "far_hip": [-2, -11], "far_foot": [-2, -1.5]}
            for species in range(3) for seconds in (0, .65, 1.3, 1.95, 2.6)
        ]
        for action in ("washing", "dropping_dishes", "collecting_plate"):
            station = "stove" if action == "collecting_plate" else "sink"
            slots = ("selected",) if station == "stove" else ("near", "far")
            work[f"{station}/{turn}"][action] = {
                f"{species}/{index}/{slot}": {
                    "mirror": 1 if x > 0 else -1, "back": y < 0,
                    "side": ("near" if y < 0 else "far") if slot == "selected" else slot,
                    "shoulder": [0, 0], "elbow": [2, -1 if slot == "far" else 1], "hand": [4, 0],
                }
                for species in range(3) for index in range(21) for slot in slots
            }
    heads = {}
    for species in range(3):
        for facing, (rear, mirror) in FACINGS.items():
            for role in ("neutral", "chef"):
                heads[f"{species}/{facing}/{role}"] = {
                    "rear": rear, "mirrored": mirror,
                    "ink": [["contour", [[-4, -72 + species], [4, -72 + species], [0, -26]]],
                            ["ellipse", [0, -34], [12, 10]], ["stroke", [-6, -35], [6, -35], .8]],
                }
    return {
        "capture_kind": CAPTURE_KIND, "source_revision": REVISION, "godot": "4.6.3.stable.official",
        "door": {"a": [0, 5], "b": [0, 6], "top": 97, "bottom": 0, "door_count": 1,
                 "clearance": JAMB_TESTS.copy()},
        "heads": heads, "work": work,
    }


def _compare(receipt):
    return {row.case: row for row in compare_calibration_spatial(receipt, expected_source_revision=REVISION)}


class CalibrationSpatialTest(unittest.TestCase):
    def test_passes_scoped_head_and_workface_control_with_distances(self):
        rows = _compare(_control())
        self.assertEqual(len(rows), 70 + 3 * 4 * 5 * (5 + 21))
        self.assertAlmostEqual(rows["calibration/cooking/2/turn-3/1.95s/links"].measured["observed_elbow_deg"], 90)
        self.assertEqual({row.status for row in rows.values()}, {"PASS"})
        self.assertEqual(rows["calibration/docking/stove/0"].measured["distance_center_to_target_tiles"], .625)
        self.assertEqual(rows["calibration/lintel/0/south/neutral"].measured["projected_lintel_clearance_px"], 23)

    def test_grip_boundary_and_independent_anchor_faults(self):
        for shift, expected in ((.499, "PASS"), (.5, "FAIL")):
            receipt = _control()
            sample = receipt["work"]["stove/2"]["grips"][6]
            sample["tip"][0] += shift
            key = "calibration/cooking/1/turn-2/0.65s/"
            self.assertEqual(_compare(receipt)[key + "handle"].status, expected)
        sample["tip"][0] += 20
        sample["far_foot"][1] += .2
        sample["elbow"][0] -= 1
        rows = _compare(receipt)
        for rule in ("links", "planted", "reach", "handle"):
            self.assertEqual(rows[key + rule].status, "FAIL")
        self.assertEqual(rows["calibration/cooking/2/turn-2/0.65s/handle"].status, "PASS")

    def test_reflection_preserves_lengths_and_grip_but_reverses_branch(self):
        data = _control()
        for turn in range(4):
            for row in data["work"][f"stove/{turn}"]["grips"]:
                row["elbow"] = [5.5, 0]
        results = _compare(data)
        failed = [key for key, value in results.items() if value.status != "PASS"]
        self.assertEqual(len(failed), 60)
        self.assertTrue(all(key.endswith("/bend") and results[key].rule == "GEO23" for key in failed))

    def test_other_actions_reject_reflected_missing_and_stale_limbs(self):
        data = _control()
        work = data["work"]
        work["sink/1"]["washing"]["0/2/far"]["elbow"][1] = 1
        del work["sink/2"]["dropping_dishes"]["1/3/near"]
        work["stove/3"]["collecting_plate"]["2/4/selected"]["mirror"] = 1
        rows = _compare(data)
        self.assertEqual(rows["calibration/washing/turn-1/0/2/far/bend"].status, "FAIL")
        self.assertEqual(rows["calibration/dropping_dishes/turn-2/1/3/near/bend"].status, "UNKNOWN")
        self.assertEqual(rows["calibration/collecting_plate/turn-3/2/4/selected/bend"].status, "FAIL")

    def test_wrong_arm_and_missing_species_cannot_pass(self):
        receipt = _control()
        grips = receipt["work"]["stove/0"]["grips"]
        grips[14]["side"] = "far"
        self.assertEqual(_compare(receipt)["calibration/cooking/2/turn-0/2.6s/handle"].status, "FAIL")
        grips[14] = grips[9]
        self.assertEqual(_compare(receipt)["calibration/cooking/2/turn-0/2.6s"].status, "UNKNOWN")

    def test_oversized_head_detected_without_species_ratio_assumption(self):
        receipt = _control()
        receipt["heads"]["0/south/neutral"]["ink"].append(["ellipse", [0, -94], [5, 6.8]])
        rows = _compare(receipt)
        result = rows["calibration/lintel/0/south/neutral"]
        self.assertEqual(result.status, "FAIL")
        self.assertAlmostEqual(result.measured["authored_top_y_px"], -100.8)
        self.assertEqual(rows["calibration/lintel/1/south/neutral"].status, "PASS")

    def test_near_lintel_checks_actual_slope_and_mirror(self):
        receipt = _control()
        for name in ("0/south/neutral", "0/east/neutral"):
            receipt["heads"][name]["ink"].append(["contour", [[8, -95], [9, -94], [9, -91]]])
        rows = _compare(receipt)
        self.assertEqual(rows["calibration/lintel/0/south/neutral"].status, "FAIL")
        self.assertEqual(rows["calibration/lintel/0/east/neutral"].status, "PASS")

    def test_blocked_access_and_lateral_or_outside_docking_fail(self):
        receipt = _control()
        receipt["work"]["stove/0"]["accessible_when_blocked"] = True
        receipt["work"]["stove/0"]["offset"] = [-.01, -.38]
        receipt["work"]["sink/0"]["offset"] = [0, -.51]
        rows = _compare(receipt)
        for case in ("workface/stove/0", "docking/stove/0", "docking/sink/0"):
            self.assertEqual(rows[f"calibration/{case}"].status, "FAIL")

    def test_invalid_aperture_crossings_fail_and_missing_evidence_remains_unknown(self):
        receipt = _control()
        receipt["door"]["clearance"]["high_touch"] = True
        receipt["door"]["b"] = [0, 5.75]
        receipt["heads"]["2/west/chef"]["ink"] = [["contour", [[True, 1]]]]
        del receipt["work"]["stove/0"]["offset"]
        rows = _compare(receipt)
        self.assertEqual(rows["calibration/door/aperture"].status, "FAIL")
        self.assertEqual(rows["calibration/door/high_touch"].status, "FAIL")
        self.assertEqual(rows["calibration/lintel/2/west/chef"].status, "UNKNOWN")
        self.assertEqual(rows["calibration/docking/stove/0"].status, "UNKNOWN")
        receipt["source_revision"] = "9" * 40
        self.assertEqual({row.status for row in _compare(receipt).values()}, {"UNKNOWN"})


if __name__ == "__main__":
    unittest.main()

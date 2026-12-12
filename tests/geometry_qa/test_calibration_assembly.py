import unittest

from tools.geometry_qa import assembly_runtime, calibration_assembly


class AssemblyCalibrationTests(unittest.TestCase):
    REVISION = "a" * 40

    def example(self):
        return {
            "capture_kind": assembly_runtime.CAPTURE_KIND, "godot": "4.6.3.stable",
            "source_revision": self.REVISION,
            "stove": [{"turn": 0, "base_faces": [
                [[0, -41.5], [39, -22], [0, -2.5], [-39, -22]],
            ]}],
            "dining": [{"kind": "table_set", "turn": 0, "parts": [{"x": 6, "z": 4}, {"x": 6, "z": 5}]}],
            "dining_planes": [{
                "kind": "table_set", "turn": 0, "service_plane_origin": [0, -27],
                "seat_top_polygon": [[0, -26.75], [17.5, -18], [0, -9.25], [-17.5, -18]],
                "cup": [0, -29], "plate": [3, -27], "dock_target_tiles": [0, -.37],
            }],
        }

    def test_native_sizes_and_seat_gap_keep_world_and_presentation_units(self):
        report = calibration_assembly.build_report(self.example(), self.REVISION, receipt_ids={"assembly": "artifact"})
        rows = {(row["case"], row["metric"]): row for row in report["rows"]}
        stove = rows["station/stove_base/0", "worktop dimensions"]
        self.assertEqual(stove["value"], [1, 1])
        self.assertEqual(stove["unit"], "world tiles (x, z)")
        self.assertEqual(stove["evidence"], "artifact")
        self.assertEqual(rows["station/stove_base/0", "worktop height"]["value"], 22)
        self.assertEqual(rows["dining/table_set/0", "service plane to seat top"]["value"], 9)
        self.assertEqual(rows["dining/table_set/0", "cup anchor"]["value"], [0, -29])
        self.assertAlmostEqual(rows["dining/table_set/0", "table-to-docked-seat target spacing"]["value"], .63)
        absent = rows["dining/table_set/1", "seat top"]
        self.assertEqual(absent["measurement"], "unknown")
        self.assertIsNone(absent["value"])
        self.assertTrue(all(row["approval"] == "unreviewed" for row in report["rows"]))

    def test_neutral_review_uses_actual_installed_door_not_regular_hosted_fixture(self):
        neutral = {
            "schema_version": 2, "source_revision": self.REVISION,
            "door_aperture": {"a_tiles": [0, 5], "b_tiles": [0, 6], "bottom": 0, "top": 97},
        }
        report = calibration_assembly.build_report(self.example(), self.REVISION, neutral=neutral)
        rows = [row for row in report["rows"] if row["case"] == "neutral-review/installed-door"]
        self.assertEqual([row["value"] for row in rows], [1, 97])

    def test_stale_receipt_revision_is_rejected(self):
        neutral = {"schema_version": 2, "source_revision": "c" * 40}
        with self.assertRaises(ValueError):
            calibration_assembly.build_report(self.example(), self.REVISION, neutral=neutral)
        with self.assertRaises(ValueError):
            calibration_assembly.build_report(self.example(), "d" * 40)

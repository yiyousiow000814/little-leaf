import json
import unittest

from tools.geometry_qa.anatomy_capture import (
    CAPTURE_MARKER, compare_anatomy, elbow_bend, load_capture, probe_status,
)


REVISION = "f" * 40


def receipt():
    neutral = {
        "role": "chef", "species_index": 0, "action": "standby", "reach_overlay": False,
        "anchors": {
            "near_shoulder": [4, 4], "near_hand": [4, 14.5],
            "far_shoulder": [-4, 4], "far_hand": [-4, 14.5],
            "near_hip": [3, 8], "near_foot": [3, 13],
            "far_hip": [-3, 8], "far_foot": [-3, 13],
        },
    }
    samples = [{"phase": "neutral", "completed_draw_frame": 3, "actors": [neutral]}]
    for index in range(13):
        clock = 0.6 + index * 0.025
        actor = {
            "role": "chef", "species_index": 0, "action": "cooking", "reach_overlay": False,
            "cooking_seconds": clock, "mirror": -1,
            "position": [10, -10],
            "anchors": {
                "near_shoulder": [13, -25], "near_hand": [18.5, -18.5],
                "near_shoe": [8, -11], "far_shoe": [11, -8],
            },
            "grip_origin": [13, -25], "grip_target_input": [18.5, -18.5], "grip_side": "near",
            "grip": {"shoulder": [0, 0], "elbow": [5.5 * (60.5 / 72.5 - 1), 6.5 * 60.5 / 72.5], "hand": [5.5, 6.5], "grip_target": [5.5, 6.5]},
            "support": {
                "left": {"ground": [2, -1], "planted": True, "plant": 1},
                "right": {"ground": [-1, 2], "planted": True, "plant": 1},
            },
            "shoe_slots": {"near": "left", "far": "right"},
        }
        samples.append({
            "phase": "cooking", "sample": index, "completed_draw_frame": index + 4,
            "job_elapsed_seconds": clock, "actors": [actor],
        })
    return {
        "schema_version": 2, "fixture": "generated-cafe-cooking", "source_revision": REVISION,
        "display_server": "X11", "engine_version": "4.6.3.stable.official",
        "observation": "production_directional_character_draw_return",
        "actor_anchors_space": "artist-local projected pixels before draw transform",
        "grip_anchors_space": "body-local projected pixels before draw transform",
        "support_anchors_space": "actor-relative unmirrored projected pixels",
        "viewport_pixels": [1360, 880], "sample_step_seconds": 0.025,
        "player_save_used": False, "save_requests": 0, "samples": samples, "errors": [],
    }


def findings(data):
    return {row.case: row for row in compare_anatomy(data, expected_source_revision=REVISION)}


class NativeAnatomyCaptureTests(unittest.TestCase):
    def test_scoped_probe_passes_without_granting_full_qualification(self):
        rows = findings(receipt())
        self.assertEqual(probe_status(rows.values()), "PASS")
        self.assertEqual({row.rule for row in rows.values() if not row.probe}, {
            f"GEO{number}" for number in range(21, 31)
        })
        self.assertEqual(rows["species-proportions"].status, "UNKNOWN")
        self.assertEqual(rows["cooking/0/near-planted-anchor"].measured, 0)

    def test_mid_motion_reflection_preserves_contact_and_lengths(self):
        data = receipt()
        data["samples"][7]["actors"][0]["grip"]["elbow"] = [5.5, 0]
        rows = findings(data)
        self.assertEqual([name for name, row in rows.items() if row.status == "FAIL"], ["cooking/6/bend"])
        self.assertEqual(probe_status(rows.values()), "FAIL")

    def test_projected_crossings_and_ambiguous_branches(self):
        for mirror in (-1, 1):
            for dx in (-2, 2):
                points = {"shoulder": (0, 0), "hand": (dx, 0), "elbow": (dx / 2, 1)}
                for limb in ("near", "far"):
                    self.assertTrue(elbow_bend(points, "collecting_plate", limb, mirror)[0])
                    self.assertTrue(elbow_bend(points, "cooking", limb, mirror)[0])
                points["elbow"] = (dx / 2, 0)
                self.assertIsNone(elbow_bend(points, "cooking", "near", mirror)[0])
            vertical = {"shoulder": (0, 0), "hand": (0, 2), "elbow": (-1, 1)}
            self.assertIsNone(elbow_bend(vertical, "cooking", "near", mirror)[0])
            self.assertTrue(elbow_bend(vertical, "washing", "near", mirror)[0])
            self.assertFalse(elbow_bend(vertical, "washing", "far", mirror)[0])

    def test_fixed_length_mutation_with_unchanged_target_fails(self):
        data = receipt()
        data["samples"][1]["actors"][0]["grip"]["elbow"] = [5.5, -2]
        rows = findings(data)
        self.assertEqual(rows["cooking/0/upper-arm"].status, "FAIL")
        self.assertEqual(rows["cooking/0/forearm"].status, "FAIL")
        self.assertEqual(rows["cooking/0/handle-anchor"].status, "PASS")
        self.assertEqual(probe_status(rows.values()), "FAIL")

    def test_target_outside_joint_radius_even_when_internal_painter_target_agrees(self):
        data = receipt()
        actor = data["samples"][1]["actors"][0]
        actor["grip_target_input"] = [40, -25]
        actor["grip"]["grip_target"] = [27, 0]
        rows = findings(data)
        self.assertEqual(rows["cooking/0/radial-reach"].status, "FAIL")
        self.assertEqual(rows["cooking/0/handle-anchor"].status, "FAIL")
        self.assertEqual(rows["cooking/0/handle-anchor"].measured["painter_target_to_requested_handle"], 0)

    def test_mirror_and_artist_space_translation_preserve_contacts(self):
        data = receipt()
        actor = data["samples"][1]["actors"][0]
        actor["mirror"] = 1
        actor["anchors"]["near_shoe"] = [12, -11]
        actor["anchors"]["far_shoe"] = [9, -8]
        for value in list(actor["anchors"].values()) + [actor[key] for key in (
            "position", "grip_origin", "grip_target_input",
        )]:
            value[0] += 31
            value[1] -= 16
        rows = findings(data)
        self.assertEqual(probe_status(rows.values()), "PASS")

    def test_planted_foot_with_stale_mirror_and_discontinuous_clock_fail(self):
        data = receipt()
        actor = data["samples"][2]["actors"][0]
        actor["mirror"] = 1
        actor["cooking_seconds"] += 0.2
        rows = findings(data)
        self.assertEqual(rows["cooking/1/near-planted-anchor"].status, "FAIL")
        self.assertEqual(rows["cooking/1/fixed-step-clock"].status, "FAIL")
        self.assertEqual(rows["cooking/2/fixed-step-clock"].status, "FAIL")

    def test_missing_contact_data_is_unknown_and_never_passes_probe(self):
        data = receipt()
        del data["samples"][1]["actors"][0]["grip"]["hand"]
        rows = findings(data)
        self.assertEqual(rows["cooking/0/handle-anchor"].status, "UNKNOWN")
        self.assertEqual(probe_status(rows.values()), "UNKNOWN")

    def test_swung_support_is_not_a_false_failure_but_requires_planted_evidence(self):
        data = receipt()
        data["samples"][1]["actors"][0]["support"]["left"]["planted"] = False
        rows = findings(data)
        self.assertEqual(rows["cooking/0/near-planted-anchor"].status, "UNKNOWN")
        self.assertFalse(rows["cooking/0/near-planted-anchor"].probe)
        self.assertEqual(probe_status(rows.values()), "PASS")
        for sample in data["samples"][1:]:
            sample["actors"][0]["support"]["left"]["planted"] = False
        self.assertEqual(probe_status(findings(data).values()), "UNKNOWN")

    def test_overlay_copy_cannot_replace_base_paint(self):
        data = receipt()
        sample = data["samples"][1]
        sample["actors"].append(dict(sample["actors"][0], reach_overlay=True))
        self.assertEqual(probe_status(findings(data).values()), "PASS")
        sample["actors"].pop(0)
        with self.assertRaisesRegex(ValueError, "one base chef"):
            findings(data)

    def test_rejects_stale_save_backed_or_duplicate_frame_receipts(self):
        for key, value in (
            ("source_revision", "a" * 40), ("player_save_used", True), ("display_server", "headless"),
        ):
            with self.subTest(key=key), self.assertRaises(ValueError):
                findings(dict(receipt(), **{key: value}))
        duplicate = receipt()
        duplicate["samples"][2]["completed_draw_frame"] = 4
        with self.assertRaisesRegex(ValueError, "completed-frame ordering"):
            findings(duplicate)

    def test_native_marker_is_unique_and_newline_independent(self):
        marker = CAPTURE_MARKER + json.dumps(receipt())
        self.assertEqual(load_capture(f"Godot log\n{marker}\n"), receipt())
        with self.assertRaisesRegex(ValueError, "one native"):
            load_capture(f"{marker}\n{marker}\n")


if __name__ == "__main__":
    unittest.main()

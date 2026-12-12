import json
import struct
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path
from zlib import compress, crc32

from tools.geometry_qa.neutral_calibration import measure_neutral


REVISION = "f" * 40
SPECIES = ("bunny", "fox", "bear")
FACINGS = {"south": (False, -1), "east": (False, 1), "north": (True, 1), "west": (True, -1)}


def _chunk(kind, payload):
    return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", crc32(kind + payload))


def _rgb_image(changed):
    header = struct.pack(">IIBBBBB", 8, 8, 8, 2, 0, 0, 0)
    pixels = b"".join(b"\0" + b"".join(
        b"\xff\x60\x40" if (x, y) in changed else b"\x10\x20\x30" for x in range(8)
    ) for y in range(8))
    return b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", header) + _chunk(b"IDAT", compress(pixels)) + _chunk(b"IEND", b"")


def _asset(directory, name, changed=frozenset()):
    image = _rgb_image(changed)
    (directory / name).write_bytes(image)
    return {"file": name, "sha256": sha256(image).hexdigest()}


def _region(directory, name, draw_count, changed=frozenset()):
    return {
        **_asset(directory, name, changed), "origin_px": [35, 66], "size_px": [8, 8],
        "anchor_pixels": [39, 72], "art_to_screen": 2, "completed_draw_frame": draw_count,
    }


def _actor(species, facing, position):
    back, mirror = FACINGS[facing]
    return {
        "species": species, "anchor_tiles": [position, 4 - position],
        "anchor_pixels": [39, 72],
        "geometry": {
            "walking": False, "action": "idle", "seat_mix": 0, "mirror": mirror, "facing_back": back,
            "near_far_anchors": {
                "near_shoulder": [6, -20], "near_hand": [6, -9.5],
                "far_shoulder": [-6, -20], "far_hand": [-6, -9.5],
                "near_hip": [3, -11], "near_foot": [3, -1.5],
                "far_hip": [-3, -11], "far_foot": [-3, -1.5],
            },
        },
    }


def _packet(directory):
    report = {
        "schema_version": 2, "source_revision": REVISION, "fixture_sha256": "a" * 64,
        "engine": "Godot", "display": "X11", "adapter": "llvmpipe",
        "viewport": [1360, 880], "wall_detail": False, "generated_idle": True,
        "player_save_used": False, "save_requests": 0,
        "measurement_scope": "visible native composite delta, including any cast shadow",
        "review_controls": [_region(directory, f"review-empty-{index}.png", index + 1) for index in range(2)],
        "frames": [],
    }
    for level in ("play", "review"):
        for facing in FACINGS:
            for label in (("lineup",) if level == "play" else ("lineup", *SPECIES)):
                stem = f"{level}-{facing}-{label}"
                frame = {
                    **_asset(directory, stem + ".png"), "zoom_review_level": level, "facing": facing,
                    "zoom": 2 if level == "review" else 1, "ui_scale": 1,
                    "actors": [_actor(species, facing, index) for index, species in
                               enumerate(SPECIES if label == "lineup" else [label])],
                }
                if label != "lineup":
                    attributed = {(x, y) for x in range(3, 5) for y in range(2, 6)}
                    frame["measurement"] = _region(directory, stem + "-measurement.png", 3, attributed)
                    frame["measurement_repeat"] = _region(directory, stem + "-repeat.png", 4, attributed)
                report["frames"].append(frame)
    return report


def _solo(report):
    return next(frame for frame in report["frames"] if frame["file"] == "review-south-bunny.png")


class NeutralCalibrationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.packet = _packet(self.directory)

    def measure(self):
        return measure_neutral(self.packet, self.directory, expected_source_revision=REVISION)

    def test_stable_dual_capture_measures_all_species_and_leaves_approval_open(self):
        result = self.measure()
        self.assertEqual(result["probe_status"], "PASS")
        self.assertEqual(len(result["silhouettes"]), 12)
        self.assertEqual(result["silhouettes"][0]["above_anchor_interval_art"], [1.5, 2])
        self.assertEqual(result["silhouettes"][0]["pixel_bounds_xyxy"], [38, 68, 40, 72])
        anatomy = [row for row in result["findings"] if row["rule"] in ("GEO22", "GEO23")]
        self.assertTrue(all(row["status"] == "UNKNOWN" for row in anatomy))
        self.assertTrue(all(row["measured"] for row in anatomy))
        json.dumps(result, allow_nan=False)

    def test_rejects_changed_empty_control_or_changed_repeat(self):
        self.packet["review_controls"][1].update(_asset(self.directory, "review-empty-1.png", {(3, 3)}))
        self.assertEqual(self.measure()["silhouettes"], [])
        self.assertEqual(self.measure()["probe_status"], "UNKNOWN")
        self.packet["review_controls"][1].update(_asset(self.directory, "review-empty-1.png"))
        _solo(self.packet)["measurement_repeat"].update(
            _asset(self.directory, "review-south-bunny-repeat.png", {(3, 3)}),
        )
        result = self.measure()
        self.assertEqual(result["probe_status"], "UNKNOWN")
        self.assertEqual(len(result["silhouettes"]), 11)

    def test_crop_edge_change_is_unresolved(self):
        row = _solo(self.packet)
        for key in ("measurement", "measurement_repeat"):
            row[key].update(_asset(self.directory, row[key]["file"], {(0, 3), (1, 3)}))
        result = self.measure()
        self.assertEqual(result["probe_status"], "UNKNOWN")
        self.assertTrue(any("crop edge" in finding["reason"] for finding in result["findings"]))

    def test_arm_length_mutation_fails_without_setting_new_art_acceptance(self):
        _solo(self.packet)["actors"][0]["geometry"]["near_far_anchors"]["near_hand"] = [6, -7.5]
        result = self.measure()
        self.assertEqual(result["probe_status"], "FAIL")
        failed = [row for row in result["findings"] if row["status"] == "FAIL"]
        self.assertEqual([row["case"] for row in failed], ["neutral/south/near/arm/projected-length"])
        self.assertEqual(failed[0]["measured"], 12.5)

    def test_subject_anchor_mutation_and_artifact_tamper_reject_packet(self):
        actor = _solo(self.packet)["actors"][0]
        actor["anchor_pixels"] = [40, 72]
        with self.assertRaisesRegex(ValueError, "share a screen anchor"):
            self.measure()
        actor["anchor_pixels"] = [39, 72]
        (self.directory / _solo(self.packet)["measurement"]["file"]).write_bytes(b"broken")
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            self.measure()


if __name__ == "__main__":
    unittest.main()

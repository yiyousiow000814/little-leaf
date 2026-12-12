import json
from hashlib import sha256
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory
import unittest
from zlib import compress, crc32

from tools.geometry_qa.capture_oak import analyze, hide_gate_source
from tools.geometry_qa import capture_self_occlusion as self_capture
from tools.geometry_qa.fit_calibration import CASES, SPECIES, VIEWPORT, render_gallery, verify_fit_gallery
from tools.geometry_qa.visibility import (
    BACKGROUND,
    AuthoredLayer,
    Box,
    CompletedFrame,
    FrameStamp,
    IdentityPalette,
    OccludingPart,
    ReferenceCamera,
    Sphere,
    VisibilityReference,
    check_camera,
    check_equivalence,
    check_picking,
    check_registration,
    check_shadow,
    check_visibility,
    check_visibility_trace,
    isolated_pixel_owner,
    sample_captured_png,
)


RED = (240, 12, 18, 255)
GREEN = (10, 230, 30, 255)
BLUE = (12, 20, 250, 255)
BLACK = (0, 0, 0, 255)
BLEND = (127, 121, 24, 255)
ANCHOR = (100, 100)
PALETTE = IdentityPalette({RED: "actor:torso", GREEN: "tree:trunk", BLUE: "tree:canopy", BLACK: BACKGROUND},
                          "Synthetic independent RGB primaries")
FRAME = FrameStamp("base", "tree crossing", 0, "fixture", (200, 200))
CAMERA = ReferenceCamera((100.5, 100.5), 1, FRAME.viewport)


def frame(samples, stamp=FRAME):
    return CompletedFrame(stamp, samples, "a" * 64)


def png_chunk(kind, data):
    return pack(">I", len(data)) + kind + data + pack(">I", crc32(kind + data))


def capture_png(raw, width, height, color_type):
    header = pack(">IIBBBBB", width, height, 8, color_type, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", header)
        + png_chunk(b"IDAT", compress(raw)) + png_chunk(b"IEND", b"")
    )


class VisibilityTests(unittest.TestCase):
    def test_turnout_rejects_occluded_controls_and_distinguishes_a_pale_join(self):
        from tools.geometry_qa.turnout import sample_join
        receipt = {"source_revision": "test", "adapter": "fixture", "viewport": [16, 16]}
        sample = {"frame": 1, "steps": 0, "file": "turnout-0.png", "join": [[12, 6], [4, 10]]}
        with TemporaryDirectory() as folder:
            target = Path(folder) / sample["file"]
            asphalt = bytes((139, 155, 144))
            blank = bytearray((b"\0" + asphalt * 16) * 16)
            target.write_bytes(capture_png(blank, 16, 16, 2))
            self.assertEqual(sample_join(target.parent, receipt, sample)["pale_columns"], [])
            at = 7 * 49 + 1 + 8 * 3
            blank[at:at + 3] = bytes((215, 220, 194))
            target.write_bytes(capture_png(blank, 16, 16, 2))
            self.assertEqual(sample_join(target.parent, receipt, sample)["pale_columns"], [8])
            target.write_bytes(capture_png(bytes(len(blank)), 16, 16, 2))
            with self.assertRaisesRegex(ValueError, "unoccluded"):
                sample_join(target.parent, receipt, sample)

    def test_overlapping_world_parts_have_independent_depth(self):
        # Box centers are collinear along the view ray through pixel (100,100).
        # The tree's near edge comes after the rear person's near edge on that ray.
        actor = OccludingPart("actor:torso", Box((1, 1, 39), (0.4, 0.4, 8)), 0.05)
        trunk = OccludingPart("tree:trunk", Box((2, 2, 78), (0.4, 0.4, 8)), 0.05)
        reference = VisibilityReference(CAMERA, (actor, trunk), True)
        self.assertEqual(reference.owner_at(ANCHOR), "tree:trunk")
        self.assertEqual(check_visibility(reference, FRAME, frame({ANCHOR: GREEN}), PALETTE, ANCHOR).status, "PASS")
        mutation = check_visibility(reference, FRAME, frame({ANCHOR: RED}), PALETTE, ANCHOR)
        self.assertEqual(mutation.status, "FAIL")
        self.assertEqual(mutation.evidence["completed_capture_sha256"], "a" * 64)

    def test_same_art_moves_in_front_and_behind_a_distinct_canopy(self):
        # Raising the center by 39 pixels per x/z ray unit keeps the projected pixel.
        canopy = OccludingPart("tree:canopy", Sphere((1, 1, 39), 0.25), 0.04)
        torso_back = OccludingPart("actor:torso", Box((0, 0, 0), (0.7, 0.7, 20)), 0.04)
        torso_front = OccludingPart("actor:torso", Box((2, 2, 78), (0.7, 0.7, 20)), 0.04)
        rear = VisibilityReference(CAMERA, (canopy, torso_back), True)
        front = VisibilityReference(CAMERA, (canopy, torso_front), True)
        self.assertEqual(rear.owner_at(ANCHOR), "tree:canopy")
        self.assertEqual(front.owner_at(ANCHOR), "actor:torso")
        self.assertEqual(rear.owner_at((120, 100)), "actor:torso")

    def test_transparent_boundary_missing_capture_and_source_mismatch_are_unknown(self):
        opaque = OccludingPart("actor:torso", Sphere((1, 1, 39), 0.3), 0.02)
        transparent = OccludingPart("tree:canopy", Sphere((2, 2, 78), 0.3), 0.02, opaque=False)
        unresolved = VisibilityReference(CAMERA, (opaque, transparent), True)
        established = VisibilityReference(CAMERA, (opaque,), True)
        incomplete = VisibilityReference(CAMERA, (opaque,), False)
        for reference, sample, stamp in (
            (unresolved, frame({ANCHOR: RED}), FRAME),
            (incomplete, frame({ANCHOR: RED}), FRAME),
            (established, frame({ANCHOR: BLEND}), FRAME),
            (established, None, FRAME),
            (established, frame({ANCHOR: RED}), FrameStamp("other", FRAME.scenario, 0, FRAME.adapter, FRAME.viewport)),
        ):
            self.assertEqual(check_visibility(reference, stamp, sample, PALETTE, ANCHOR).status, "UNKNOWN")

    def test_touching_depth_can_use_an_independently_reviewed_artistic_rule(self):
        actor = OccludingPart("actor:torso", Sphere((1, 1, 39), 0.3), 0.02)
        trunk = OccludingPart("tree:trunk", Sphere((1, 1, 39), 0.3), 0.02)
        tie = VisibilityReference(CAMERA, (actor, trunk), True)
        self.assertIsNone(tie.owner_at(ANCHOR))
        rule = AuthoredLayer(FRAME, ANCHOR, frozenset(("actor:torso", "tree:trunk")), "Synthetic reviewed tie")
        self.assertEqual(check_visibility(tie, FRAME, frame({ANCHOR: RED}), PALETTE, ANCHOR, rule).status, "PASS")
        self.assertEqual(check_visibility(tie, FRAME, frame({ANCHOR: BLUE}), PALETTE, ANCHOR, rule).status, "FAIL")

    def test_projection_is_invariant_along_reference_ray_and_affine_under_camera(self):
        control = (2, 1, 30)
        image = CAMERA.project(control)
        self.assertEqual(image, (139.5, 129.0))
        self.assertEqual(CAMERA.project((3, 2, 69)), image)
        zoom_camera = ReferenceCamera((52.25, 80), 2.5, (280, 250))
        self.assertEqual(check_camera(zoom_camera, control, (149.75, 151.25), 0.001).status, "PASS")
        self.assertEqual(check_camera(zoom_camera, control, image, 0.001).status, "FAIL")

    def test_mutations_for_clipping_lifecycle_picking_shadow_and_landmarks(self):
        actor = OccludingPart("actor:torso", Sphere((1, 1, 39), 0.3), 0.02)
        reference = VisibilityReference(CAMERA, (actor,), True)
        self.assertEqual(check_visibility(reference, FRAME, frame({ANCHOR: BLACK}), PALETTE, ANCHOR).status, "FAIL")
        next_frame = FrameStamp(FRAME.source_revision, FRAME.scenario, 1, FRAME.adapter, FRAME.viewport)
        trace = [(FRAME, ANCHOR, "actor:torso"), (next_frame, ANCHOR, BACKGROUND)]
        captures = {FRAME: frame({ANCHOR: RED}), next_frame: frame({ANCHOR: BLACK}, next_frame)}
        self.assertEqual(check_visibility_trace(trace, captures, PALETTE).status, "PASS")
        captures[next_frame] = frame({ANCHOR: RED}, next_frame)
        self.assertEqual(check_visibility_trace(trace, captures, PALETTE).status, "FAIL")
        del captures[next_frame]
        self.assertEqual(check_visibility_trace(trace, captures, PALETTE).status, "UNKNOWN")
        self.assertEqual(check_picking(BACKGROUND, "actor:torso").status, "FAIL")
        self.assertEqual(check_picking(BACKGROUND, BACKGROUND).status, "PASS")
        self.assertEqual(check_picking(BACKGROUND, None).status, "UNKNOWN")
        self.assertEqual(check_shadow((5, 8), (2, 0), (5, 8), 0.25).status, "FAIL")
        self.assertEqual(check_shadow((5, 8), (2, 0), (7, 8), 0.25).status, "PASS")
        self.assertEqual(check_registration((32, 16), (16, 32), 1).status, "FAIL")
        self.assertEqual(check_registration((32, 16), (32.5, 16), 1).status, "PASS")

    def test_equivalence_requires_a_qualified_baseline_and_complete_matching_scope(self):
        baseline = frame({ANCHOR: GREEN})
        stamp = FrameStamp("candidate", FRAME.scenario, FRAME.frame, "web", FRAME.viewport)
        candidate = frame({ANCHOR: GREEN}, stamp)
        self.assertEqual(check_equivalence(baseline, candidate, [ANCHOR], baseline_reference_passed=False).status, "UNKNOWN")
        self.assertEqual(check_equivalence(baseline, candidate, [ANCHOR], baseline_reference_passed=True).status, "PASS")
        different = frame({ANCHOR: RED}, stamp)
        self.assertEqual(check_equivalence(baseline, different, [ANCHOR], baseline_reference_passed=True).measured, (ANCHOR,))
        self.assertEqual(check_equivalence(baseline, different, [(0, 0)], baseline_reference_passed=True).status, "UNKNOWN")

    def test_png_crops_feed_completed_observation_comparison(self):
        good = capture_png(bytes((0, *GREEN, *BLACK)), 2, 1, 6)
        reversed_order = capture_png(bytes((0, *RED, *BLACK)), 2, 1, 6)
        actor = OccludingPart("actor:torso", Box((0, 0, 0), (0.4, 0.4, 8)), 0.05)
        trunk = OccludingPart("tree:trunk", Box((1, 1, 39), (0.4, 0.4, 8)), 0.05)
        reference = VisibilityReference(CAMERA, (actor, trunk), True)
        with TemporaryDirectory() as tmp:
            capture = Path(tmp) / "frame-0000.png"
            for data, expected in ((good, "PASS"), (reversed_order, "FAIL")):
                capture.write_bytes(data)
                observed = sample_captured_png(capture, FRAME, [ANCHOR, (101, 100), (0, 0)], ANCHOR)
                self.assertEqual(check_visibility(reference, FRAME, observed, PALETTE, ANCHOR).status, expected)
                self.assertNotIn((0, 0), observed.rgba)
                self.assertEqual(observed.rgba[(101, 100)], BLACK)
            capture.write_bytes(good[:-5])
            with self.assertRaises(ValueError):
                sample_captured_png(capture, FRAME, [ANCHOR], ANCHOR)

    def test_png_filters_recover_literal_landmarks(self):
        # RGB rows for the same two pixels. Subsequent rows exercise Up,
        # Average, Paeth. The first row is Sub. RGB must decode opaque.
        first, second = [10, 20, 30], [110, 120, 130]
        sub = [1, *first, 100, 100, 100]
        up = [2, 0, 0, 0, 0, 0, 0]
        average = [3, 5, 10, 15, 50, 50, 50]
        paeth = [4, 0, 0, 0, 0, 0, 0]
        with TemporaryDirectory() as tmp:
            capture = Path(tmp) / "color.png"
            capture.write_bytes(capture_png(bytes(sub + up + average + paeth), 2, 4, 2))
            probes = [(x, y) for y in range(4) for x in range(2)]
            captured = sample_captured_png(capture, FRAME, probes)
        for x, y in probes:
            self.assertEqual(captured.rgba[(x, y)], (*(first if x == 0 else second), 255))


class OakCaptureTests(unittest.TestCase):
    def test_hide_gates_leave_the_draw_source_byte_exact_when_removed(self):
        source = (
            'func _draw_street_people():\r\n\tfor entry in entries:\r\n'
            '\t\tvar key="guest_%s"%actor.id if is_guest else str(actor.key)\r\n'
            '\t\tpaint_person()\r\n'
            'func _draw_depth_tree(entry:Dictionary):\r\n\tvar ground:Vector2=entry.position\r\n'
            '\tpaint_tree(ground)\r\n'
        ).encode()
        instrumented = hide_gate_source(source)
        self.assertEqual(b"".join(line for line in instrumented.splitlines(keepends=True) if b"geo_qa_hide" not in line), source)
        with self.assertRaises(ValueError):
            hide_gate_source(source + source)

    def test_isolation_requires_repeat_and_distinguishable_surfaces(self):
        frames = [frame({ANCHOR: color}) for color in (BLACK, RED, GREEN, RED, RED)]
        self.assertEqual(isolated_pixel_owner(ANCHOR, *frames, ("actor", "oak")), "actor")
        frames[-1] = frame({ANCHOR: GREEN})
        self.assertIsNone(isolated_pixel_owner(ANCHOR, *frames, ("actor", "oak")))
        frames[3] = frame({ANCHOR: GREEN})
        frames[2] = frame({ANCHOR: RED})
        self.assertIsNone(isolated_pixel_owner(ANCHOR, *frames, ("actor", "oak")))

    def test_capture_audit_detects_reverse_order_and_requires_pristine_parity(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            vanilla, isolated = root / "vanilla", root / "isolated"
            vanilla.mkdir()
            isolated.mkdir()
            for swapped, parity, expected in ((False, True, "PASS"), (True, True, "FAIL"), (True, False, "UNKNOWN")):
                for target in (isolated, vanilla):
                    mode = "vanilla" if target == vanilla else "isolation"
                    cases = []
                    rows = []
                    for index, offset in enumerate((-.6, -.36, -.18, 0, .18, .36, .6)):
                        name = f"oak-{index:02d}"
                        cases.append({"sample": name, "actor_world": [offset, offset]})
                        actor_front = offset >= 0
                        front = RED if actor_front else GREEN
                        if swapped and (target == isolated or parity):
                            front = GREEN if actor_front else RED
                        passes = {"both": front, "both-repeat": front}
                        if target == isolated:
                            passes.update({"actor": RED, "oak": GREEN, "background": BLACK})
                        for variant, color in passes.items():
                            filename = f"{name}-{variant}.png"
                            raw = bytes([0, *(color * 3)] * 3)
                            (target / filename).write_bytes(capture_png(raw, 3, 3, 6))
                            rows.append({
                                "sample": name, "pass": variant, "file": filename, "crop_origin": [0, 0],
                                "crop_size": [3, 3], "viewport": [3, 3],
                            })
                    receipt = {
                        "source": {
                            "source_revision": "rev", "source_tree": "tree",
                            "artist_sha256": "source", "fixture_sha256": "fixture", "capture_mode": mode,
                            "staged_artist_sha256": "source" if target == vanilla else "instrumented",
                        },
                        "engine": "fixture", "adapter": "fixture", "tree_world": [0, 0],
                        "cases": cases, "frames": rows, "failures": [],
                    }
                    (target / "oak_capture.json").write_text(json.dumps(receipt))
                result = analyze(isolated, vanilla)
                self.assertEqual({row["status"] for row in result["results"]}, {expected})



class SelfOcclusionCaptureTests(unittest.TestCase):
    def test_injection_moves_only_relaxed_paint_and_keeps_source_newlines(self):
        rear = b"  else:paw(far_shoulder,far_tip,shadow,4.4)"
        torso = b'  if not retain_body_part("torso",species,cloth,staff):draw_torso(species,cloth)'
        source = b"\r\n".join((b'  if not overlay:', rear, torso, b'  shoe(near_foot,true)', b''))
        damaged = self_capture.inject_layer_fault(source)
        self.assertIn(b"  elif not relaxed:paw(far_shoulder,far_tip,shadow,4.4)\r\n", damaged)
        self.assertIn(torso + b"\r\n  if relaxed:paw(far_shoulder,far_tip,shadow,4.4)\r\n", damaged)
        self.assertEqual(damaged.rsplit(b"\r\n", 2)[1], b"  shoe(near_foot,true)")
        with self.assertRaises(ValueError):
            self_capture.inject_layer_fault(source + source)

    def _captures(self, root, reverse_layer=False, pristine_changed=False):
        width, height = self_capture.CROP[2:]
        colors = {c: capture_png(bytes((0, *(c * width))) * height, width, height, 6)
                  for c in (BLACK, RED, GREEN)}
        for mode in ("isolation", "vanilla"):
            target = root / mode
            target.mkdir()
            rows = []
            for part in self_capture.PARTS:
                paw_first = part.endswith("-far") and not reverse_layer
                visible = GREEN if paw_first else RED
                if mode == "vanilla" and pristine_changed:
                    visible = BLACK
                passes = {"both": visible, "both-repeat": visible}
                if mode == "isolation":
                    passes.update({"background": BLACK, "paw": RED, "torso": GREEN})
                for name, color in passes.items():
                    filename = f"{part}-{name}.png"
                    (target / filename).write_bytes(colors[color])
                    sequence = len(rows) + 1
                    rows.append({"part": part, "pass": name, "file": filename, "draw_frame": sequence,
                                 "requested_pass": sequence, "submitted_pass": sequence})
            receipt = {
                "source": {
                    "source_revision": "a" * 40, "source_tree": "b" * 40, "artist_sha256": "a" * 64,
                    "fixture_sha256": "c" * 64, "capture_mode": mode,
                    "observed_artist_sha256": ("d" if reverse_layer else "a") * 64,
                    "mutation": self_capture.MUTATION if reverse_layer else None,
                },
                "engine": "native", "adapter": "fixture", "viewport": self_capture.VIEWPORT,
                "origin": self_capture.ORIGIN, "scale": self_capture.SCALE, "crop": self_capture.CROP,
                "frames": rows, "failures": [],
            }
            (target / self_capture.RECEIPT).write_text(json.dumps(receipt), encoding="utf-8")
        return root / "isolation", root / "vanilla"

    def test_png_order_is_measured_per_paw_and_view(self):
        for reverse_layer, expected in ((False, ("PASS",) * 4), (True, ("FAIL", "PASS", "FAIL", "PASS"))):
            with self.subTest(reverse_layer=reverse_layer), TemporaryDirectory() as tmp:
                paths = self._captures(Path(tmp), reverse_layer=reverse_layer)
                result = self_capture.analyze(*paths, "a" * 40)
                self.assertEqual(tuple(row["status"] for row in result["results"]), expected)
                self.assertEqual(tuple(row["part"] for row in result["results"]), self_capture.PARTS)

    def test_registration_rejects_a_displaced_paw_under_matching_controls(self):
        left, top, width, height = self_capture.CROP
        stamp = FrameStamp("native", "self occlusion", 1, "fixture", self_capture.VIEWPORT)
        all_pixels = {(x, y): BLACK for x in range(left, left + width) for y in range(top, top + height)}
        origin_x = 260 + 6 * 4
        baseline = frame(all_pixels, stamp)
        for shift, expected in ((0, "PASS"), (3, "FAIL")):
            isolated = {**all_pixels, **{
                (x, y): RED
                for x in range(origin_x - 5 + shift, origin_x + 5 + shift)
                for y in range(top, top + height)
            }}
            result = self_capture._registration("front-far", baseline, frame(isolated, stamp), True)
            self.assertEqual(result["status"], expected)
            self.assertEqual(result["measured_center_x"], origin_x + shift)
        self.assertEqual(self_capture._registration("front-far", baseline, baseline, True)["status"], "UNKNOWN")

    def test_stale_painter_submission_is_rejected_despite_distinct_engine_draws(self):
        with TemporaryDirectory() as tmp:
            isolated, pristine = self._captures(Path(tmp))
            path = isolated / self_capture.RECEIPT
            receipt = json.loads(path.read_text(encoding="utf-8"))
            receipt["frames"][4]["submitted_pass"] = 4
            path.write_text(json.dumps(receipt), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "requested painter pass"):
                self_capture.analyze(isolated, pristine)

    def test_diagnostic_disagreement_is_unknown_and_stale_revision_rejected(self):
        with TemporaryDirectory() as tmp:
            paths = self._captures(Path(tmp), pristine_changed=True)
            self.assertEqual({row["status"] for row in self_capture.analyze(*paths)["results"]}, {"UNKNOWN"})
            with self.assertRaises(ValueError):
                self_capture.analyze(*paths, "c" * 40)



class FitGalleryTests(unittest.TestCase):
    def test_gallery_preserves_actual_panel_links_and_rejects_changed_png(self):
        with TemporaryDirectory() as temp:
            path = Path(temp)
            width, height = VIEWPORT
            png = capture_png(b"\0" * ((width * 3 + 1) * height), width, height, 2)
            checksum = sha256(png).hexdigest()
            frames = []
            for case in CASES:
                for index, species in enumerate(SPECIES):
                    filename = f"{case}-{species}.png"
                    (path / filename).write_bytes(png)
                    frames.append({
                        "case": case, "species": species, "file": filename, "sha256": checksum,
                        "completed_draw_frame": len(frames) + 1, "zoom": 2.2, "ui_scale": 0.5,
                        "actor_paint": {"species_index": index, "seat_mix": int(case == CASES[0])},
                    })
            receipt = {
                "schema_version": 1, "source_revision": "c" * 40, "fixture_sha256": "d" * 64,
                "unit_scale": 1.1, "viewport": VIEWPORT, "wall_detail": False,
                "player_save_used": False, "save_requests": 0, "adapter": "native", "display": "x11",
                "frames": frames,
            }
            (path / "fit.json").write_text(json.dumps(receipt), encoding="utf-8")
            gallery = render_gallery(verify_fit_gallery(path, "c" * 40))
            self.assertEqual(gallery.count("<img "), 9)
            self.assertIn("href='door-threshold-fox.png'", gallery)
            (path / "station-workface-bear.png").write_bytes(png + b"stale")
            with self.assertRaisesRegex(ValueError, "altered"):
                verify_fit_gallery(path, "c" * 40)


if __name__ == "__main__":
    unittest.main()

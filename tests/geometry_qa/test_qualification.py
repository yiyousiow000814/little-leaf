"""Independent analytical and adversarial checks for Geometry QA.

The captures in these tests are synthetic sample receipts. They qualify
reference arithmetic and evidence rejection, and carry no production claim.
"""

from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
from hashlib import sha1
from io import StringIO
import itertools
import json
from math import pi, sqrt
import os
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
import unittest

from tools.geometry_qa.__main__ import main
from tools.geometry_qa.anatomy import Band, JointLimit, solve_reach_2d
from tools.geometry_qa.assembly import topology
from tools.geometry_qa.assembly_source import GAMEPLAY, RENDERING, observations as assembly_observations
from tools.geometry_qa.kernel import FURNITURE, WORLD, furniture_to_world
from tools.geometry_qa.registry import Asset, discover
from tools.geometry_qa.report import CaseRequirement, CoverageContract, Exemption, RuleResult, Status, build_report
from tools.geometry_qa.spatial import Rect, aperture_clearance, footprint, swept_disk_clearance
from tools.geometry_qa.spatial_source import observations as spatial_observations
from tools.geometry_qa.visibility import (
    BACKGROUND, Box, CompletedFrame, FrameStamp, IdentityPalette, OccludingPart,
    ReferenceCamera, VisibilityReference, check_equivalence, check_visibility,
    check_visibility_trace,
)


class IndependentGeometryTests(unittest.TestCase):
    def test_literal_world_diamond_and_height(self):
        points = ((0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0))
        diamond = ((0, 0), (39, 19.5), (0, 39), (-39, 19.5))
        self.assertEqual(tuple(map(WORLD.project, points)), diamond)
        self.assertEqual(WORLD.project((1, 1, 39)), (0, 0))

    def test_asymmetric_footprint_and_art_registration_across_turns(self):
        cells = ((0, 0), (1, 0), (1, 1))
        anchor = (2, -3)
        expected_cells = (
            {(2, -3), (3, -3), (3, -2)}, {(2, -3), (2, -2), (1, -2)},
            {(2, -3), (1, -3), (1, -4)}, {(2, -3), (2, -4), (3, -4)},
        )
        expected_offsets = ((0, 34), (-68, 0), (0, -34), (68, 0))
        anchor_pixel = (195, -19.5)
        for turn, expected in enumerate(expected_cells):
            with self.subTest(turn=turn):
                self.assertEqual(footprint(cells, anchor, turn), expected)
                x, z = furniture_to_world((1, 1), anchor, turn)
                px, py = WORLD.project((x, z, 0))
                dx, dy = expected_offsets[turn]
                self.assertAlmostEqual(px, anchor_pixel[0] + dx)
                self.assertAlmostEqual(py, anchor_pixel[1] + dy)
        self.assertEqual(FURNITURE.project((1, 1, 0)), expected_offsets[0])

    def test_asymmetry_and_winding_controls_versus_bow_tie(self):
        asymmetric = ((0, 0), (5, 0), (3, 4), (0, 2))
        bow_tie = (asymmetric[0], asymmetric[2], asymmetric[1], asymmetric[3])
        self.assertTrue(topology(asymmetric).passed)
        self.assertTrue(topology(asymmetric[::-1]).passed)
        self.assertFalse(topology(bow_tie).passed)

    def test_sweep_detects_tunneling_between_clear_endpoints(self):
        obstacle = Rect((0, 0), (1, 1))
        start, finish = (-2, .5), (3, .5)
        for endpoint in (start, finish):
            self.assertEqual(swept_disk_clearance(endpoint, endpoint, .25, obstacle), 1.75)
        self.assertEqual(swept_disk_clearance(start, finish, .25, obstacle), -.25)
        for y, clearance in ((1.25, 0), (1.5, .25)):
            for a, b in (((-2, y), (3, y)), ((3, y), (-2, y))):
                self.assertAlmostEqual(swept_disk_clearance(a, b, .25, obstacle), clearance)

    def test_door_jamb_clearance_and_rendered_headroom_are_independent(self):
        # The model admits a 1-tile hosted opening with radius .23. The current
        # projected door top is 97 art pixels. Use the historical rabbit bounds
        # and exploratory scale only as independent test inputs.
        for visual_top, expected_headroom in ((72.0, 25.0), (72.0 * 1.4, -3.8), (73.0 * 1.4, -5.2)):
            with self.subTest(visual_top=visual_top):
                lateral, envelope = aperture_clearance(0.0, 1.0, 0.0, 97.0, .5, .23, 0.0, visual_top)
                self.assertAlmostEqual(lateral, .27)
                self.assertAlmostEqual(97.0 - visual_top, expected_headroom)
                self.assertAlmostEqual(envelope, min(0.0, expected_headroom))

        off_center, visual_fit = aperture_clearance(0.0, 1.0, 0.0, 97.0, .2, .23, 0.0, 72.0)
        self.assertAlmostEqual(off_center, -.03)
        self.assertEqual(visual_fit, 0.0)

    def test_cooking_radius_cannot_decide_joint_side_or_external_clearance(self):
        # Orthogonal reference bones of lengths 5.5 and 6.5 give a right-angle
        # reach of sqrt(72.5); the two elbow branches share that same radius.
        root = (0.0, 0.0)
        target = (5.5, 6.5)
        joint = JointLimit("shoulder", "elbow", "hand", Band(pi / 2, pi / 2), -1)
        clear = solve_reach_2d(root, target, 5.5, 6.5, 1e-8, joint=joint, angle_tolerance=1e-8,
                               admissible=lambda elbow: abs(elbow[1]) < 1e-8)
        obstructed = solve_reach_2d(root, target, 5.5, 6.5, 1e-8, joint=joint, angle_tolerance=1e-8,
                                    admissible=lambda elbow: abs(elbow[1]) > .5)
        missing = solve_reach_2d(root, target, 5.5, 6.5, 1e-8, joint=None, angle_tolerance=1e-8,
                                 admissible=None)
        for observation, expected in ((clear, True), (obstructed, False), (missing, None)):
            self.assertAlmostEqual(observation.measured["reach_distance"], sqrt(72.5))
            self.assertIs(observation.passed, expected)


class IndependentVisibilityTests(unittest.TestCase):
    VIEWPORT = (180, 180)
    REVISION = "a" * 40
    FRONT = (255, 0, 0, 255)
    REAR = (0, 0, 255, 255)
    CLEAR = (0, 0, 0, 255)

    def setUp(self):
        self.camera = ReferenceCamera((80.5, 80.5), 1, self.VIEWPORT)
        # (0,0,0), (.25,.25,9.75) and (.75,.75,29.25) share the central ray.
        # At +20px the ray has x-z=20/39, beyond the front box's maximum .30
        # and inside the rear box's maximum 1.10.
        self.reference = VisibilityReference(self.camera, (
            OccludingPart("body", Box((.25, .25, 9.75), (.55, .55, 5)), .002),
            OccludingPart("tool", Box((.75, .75, 29.25), (.15, .15, 4)), .002),
        ), True)
        self.stamp = FrameStamp(self.REVISION, "synthetic occlusion", 3, "unit fixture", self.VIEWPORT)
        self.palette = IdentityPalette({self.CLEAR: BACKGROUND, self.FRONT: "tool", self.REAR: "body"},
                                       "synthetic qualification palette")
        self.samples = {(80, 80): self.FRONT, (100, 80): self.REAR, (140, 80): self.CLEAR}

    def frame(self, stamp, samples):
        return CompletedFrame(stamp, samples, "0" * 64)

    def test_reference_invariant_under_part_permutation_and_camera_pan(self):
        expected = {(80, 80): "tool", (100, 80): "body", (140, 80): BACKGROUND}
        for ordered in itertools.permutations(self.reference.parts):
            for dx, dy in ((0, 0), (13, 11), (-23, -21)):
                camera = replace(self.camera, origin=(80.5 + dx, 80.5 + dy))
                reference = replace(self.reference, camera=camera, parts=ordered)
                for (x, y), owner in expected.items():
                    self.assertEqual(reference.owner_at((x + dx, y + dy)), owner)

    def test_reversed_order_is_detected_by_pixel_owner_comparison(self):
        correct = self.frame(self.stamp, self.samples)
        for pixel in self.samples:
            self.assertEqual(check_visibility(self.reference, self.stamp, correct, self.palette, pixel).status, "PASS")
        reversed_samples = dict(self.samples)
        reversed_samples[(80, 80)] = self.REAR
        reversed_order = self.frame(self.stamp, reversed_samples)
        finding = check_visibility(self.reference, self.stamp, reversed_order, self.palette, (80, 80))
        self.assertEqual((finding.status, finding.measured, finding.expected), ("FAIL", "body", ("tool",)))

    def test_stale_missing_and_ambiguous_inputs_stay_unknown(self):
        incomplete = replace(self.reference, complete=False)
        correct = self.frame(self.stamp, self.samples)
        result = check_visibility(incomplete, self.stamp, correct, self.palette, (80, 80))
        self.assertEqual(result.status, "UNKNOWN")
        stale = self.frame(replace(self.stamp, source_revision="b" * 40), self.samples)
        blended = self.frame(self.stamp, {(80, 80): (128, 0, 128, 255)})
        unsampled = self.frame(self.stamp, {})
        for frame in (None, stale, blended, unsampled):
            result = check_visibility(self.reference, self.stamp, frame, self.palette, (80, 80))
            self.assertEqual(result.status, "UNKNOWN")

    def test_missing_transition_frame_does_not_erase_observed_failure(self):
        next_frame = replace(self.stamp, frame=4)
        reference = ((self.stamp, (80, 80), "tool"), (next_frame, (80, 80), "body"))
        correct = self.frame(self.stamp, self.samples)
        invalid = self.frame(self.stamp, {(80, 80): self.REAR})
        self.assertEqual(check_visibility_trace(reference, {self.stamp: correct}, self.palette).status, "UNKNOWN")
        self.assertEqual(check_visibility_trace(reference, {self.stamp: invalid}, self.palette).status, "FAIL")

    def test_matching_unqualified_pixels_cannot_establish_equivalence(self):
        frame = self.frame(self.stamp, self.samples)
        finding = check_equivalence(frame, frame, [(80, 80)], baseline_reference_passed=False)
        self.assertEqual(finding.status, "UNKNOWN")


class IndependentReportTests(unittest.TestCase):
    REVISION = "d" * 40
    ASSET = Asset("test:chair", "test", "fixture-chair")
    KEY = (ASSET.id, "GEO13")
    CASES = (
        CaseRequirement("left-turn-loaded", "independent:seat-left"),
        CaseRequirement("right-turn-loaded", "independent:seat-right"),
    )

    def evidence(self, status, **changes):
        result = RuleResult(self.ASSET.id, "seat", "GEO13", status, 2, 2,
                            self.REVISION, "fixture observation", "test condition")
        return replace(result, **changes)

    def report(self, results, assets=None, contract=None):
        return build_report(self.REVISION, [self.ASSET] if assets is None else assets, results, contract=contract)

    def seat_status(self, rows, contract=None):
        report = self.report(rows, contract=contract)
        return next(row["status"] for row in report["matrix"] if row["rule"] == self.KEY[1])

    def test_missing_measurements_and_declaration_only_do_not_pass(self):
        report = self.report([self.evidence(Status.PASS, scope="declaration")])
        self.assertEqual(report["denominator"], 40)
        self.assertEqual(report["counts"]["UNKNOWN"], 40)
        seat = next(row for row in report["matrix"] if row["rule"] == "GEO13")
        self.assertEqual([row["status"] for row in seat["evidence"]], [Status.PASS, Status.UNKNOWN])

    def test_contradictory_or_unresolved_observation_cannot_be_overwritten_by_pass(self):
        passed = self.evidence(Status.PASS)
        for blocker, expected in ((self.evidence(Status.FAIL, measured=3), "FAIL"),
                                  (self.evidence(Status.UNKNOWN, measured=None), "UNKNOWN")):
            for order in ((blocker, passed), (passed, blocker)):
                report = self.report(order)
                seat = next(row for row in report["matrix"] if row["rule"] == "GEO13")
                self.assertEqual(seat["status"], expected)
                self.assertEqual(report["counts"]["PASS"], 0)

    def test_mandatory_label_cannot_resolve_a_rule_without_a_contract(self):
        requirement = self.CASES[0]
        asserted = self.evidence(Status.PASS, case=requirement.id, qualification_ref=requirement.acceptance_ref)
        self.assertEqual(self.seat_status([asserted]), "UNKNOWN")

    def test_scope_case_and_approval_must_match_each_declared_rotation(self):
        contract = CoverageContract(required_cases={self.KEY: self.CASES}, exemptions={})
        left, right = (
            self.evidence(Status.PASS, case=case.id, qualification_ref=case.acceptance_ref)
            for case in self.CASES
        )
        self.assertEqual(self.seat_status([left, right], contract), "PASS")
        self.assertEqual(self.seat_status([left, left], contract), "UNKNOWN")
        for changes in (
            {"scope": "declaration"},
            {"scope": "runtime-probe"},
            {"case": "right-turn-unloaded"},
            {"qualification_ref": left.qualification_ref},
            {"qualification_ref": ""},
        ):
            with self.subTest(changes=changes):
                self.assertEqual(self.seat_status([left, replace(right, **changes)], contract), "UNKNOWN")
        fail = replace(right, status=Status.FAIL, measured=3)
        self.assertEqual(self.seat_status([right, left, fail], contract), "FAIL")
        unresolved = replace(right, status=Status.UNKNOWN, measured=None)
        self.assertEqual(self.seat_status([right, left, unresolved], contract), "UNKNOWN")

    def test_contract_cannot_promote_an_unregistered_candidate(self):
        contract = CoverageContract(required_cases={self.KEY: self.CASES}, exemptions={})
        covered = [
            self.evidence(Status.PASS, case=case.id, qualification_ref=case.acceptance_ref)
            for case in self.CASES
        ]
        candidate = replace(self.ASSET, registered=False)
        report = self.report(covered, assets=[candidate], contract=contract)
        self.assertEqual(report["counts"]["PASS"], 0)
        self.assertEqual(report["counts"]["UNKNOWN"], 40)

    def test_unreviewed_not_applicable_does_not_erase_required_coverage(self):
        claim = self.evidence(Status.NOT_APPLICABLE, reason="Pure decoration")
        self.assertEqual(self.seat_status([claim]), "UNKNOWN")
        required = CoverageContract(required_cases={self.KEY: self.CASES}, exemptions={})
        self.assertEqual(self.seat_status([claim], required), "UNKNOWN")

        reviewed = CoverageContract(required_cases={}, exemptions={
            self.KEY: Exemption("Pure decoration", "review:decoration-has-no-load"),
        })
        self.assertEqual(self.seat_status([], reviewed), "NOT APPLICABLE")
        contradictory = self.evidence(Status.FAIL, measured=3, scope="runtime-probe")
        self.assertEqual(self.seat_status([contradictory], reviewed), "FAIL")

    def test_contract_rejects_conflicting_and_vacuous_obligations(self):
        left, _ = self.CASES
        contracts = (
            ({self.KEY: ()}, {}),
            ({self.KEY: (left, left)}, {}),
            ({self.KEY: self.CASES}, {self.KEY: Exemption("Decoration", "review:opaque")}),
            ({("test:missing", "GEO13"): self.CASES}, {}),
            ({(self.ASSET.id, "GEO41"): self.CASES}, {}),
        )
        for required, exemptions in contracts:
            with self.subTest(required=required, exemptions=exemptions), self.assertRaises(ValueError):
                self.seat_status([], CoverageContract(required_cases=required, exemptions=exemptions))

    def test_invalid_evidence_scope_revision_identity_and_exemptions_are_rejected(self):
        invalid = (
            self.evidence(Status.PASS, evidence=" "),
            self.evidence(Status.PASS, measured=None),
            self.evidence(Status.PASS, expected=None),
            self.evidence(Status.PASS, asset_id="test:unknown"),
            self.evidence(Status.PASS, rule="GEO41"),
            self.evidence(Status.PASS, revision="e" * 40),
            self.evidence(Status.PASS, scope="floating"),
            self.evidence(Status.NOT_APPLICABLE, reason=" "),
            self.evidence(Status.UNKNOWN, reason=" "),
        )
        for row in invalid:
            with self.subTest(row=row), self.assertRaises(ValueError):
                self.report([row])

    def test_new_tracked_geometry_enters_denominator_as_unqualified(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            path = "game/assets/exterior/new_tree.svg"
            source = root / path
            source.parent.mkdir(parents=True)
            source.write_text('<svg xmlns="http://www.w3.org/2000/svg"/>', encoding="utf-8")
            assets, issues = discover(root, [path])
            self.assertTrue(issues, "missing production registries must be reported")
            report = build_report(self.REVISION, assets, [], issues)
        self.assertEqual([asset["id"] for asset in report["inventory"]], ["resource:exterior/new_tree.svg"])
        self.assertEqual(report["denominator"], 40)
        self.assertEqual(report["counts"]["UNKNOWN"], 40)
        self.assertEqual(report["inventory_issues"], list(issues))


class ProductionExtractionMutationTests(unittest.TestCase):
    SOURCE_FILES = (
        GAMEPLAY + "cafe_walls.gd",
        GAMEPLAY + "dining_placement.gd",
        RENDERING + "dining_style_art.gd",
        RENDERING + "illustrated_cafe.gd",
        RENDERING + "illustrated_furniture.gd",
        RENDERING + "illustrated_walls.gd",
        RENDERING + "kitchen_worktop_geometry.gd",
        "game/scripts/core/cafe_model.gd",
        GAMEPLAY + "cafe_footprint.gd",
        GAMEPLAY + "cafe_starter_preset.gd",
        GAMEPLAY + "cafe_wall_openings.gd",
        "game/scripts/world/cafe_parking.gd",
        "game/scripts/rendering/cafe_car_geometry.gd",
        "game/assets/exterior/blossom/PROVENANCE.json",
        "game/scripts/world/exterior_environment.gd",
    )

    @classmethod
    def setUpClass(cls):
        override = os.environ.get("LITTLE_LEAF_GEOMETRY_SOURCE")
        cls.source = Path(override) if override else Path(__file__).resolve().parents[2]
        if not override and not (cls.source / "game/project.godot").is_file():
            raise unittest.SkipTest("Use a production checkout or LITTLE_LEAF_GEOMETRY_SOURCE for source mutations.")
        missing = [path for path in cls.SOURCE_FILES if not (cls.source / path).is_file()]
        if missing:
            raise AssertionError(f"Production source inputs are missing: {missing}")

    @staticmethod
    def measured(root):
        rows = itertools.chain(assembly_observations(root), spatial_observations(root))
        return {(asset, rule): checked for asset, rule, checked, _path in rows}

    def test_control_and_faults_through_production_source_extractor(self):
        # Inject the fault relative to the actual full wall, even after a doorway resize.
        openings = GAMEPLAY + "cafe_wall_openings.gd"
        source = (self.source / openings).read_bytes()
        door = next(line for line in source.splitlines() if line.startswith(b"const DOOR_TOP="))
        wall = next(line for line in source.splitlines() if line.startswith(b"const WALL_HEIGHT="))
        protruding = b"const DOOR_TOP=" + str(float(wall.split(b"=")[1]) + 1).encode()
        cases = (
            ("crossed tabletop contour", "dining:table_set_cottage", "GEO08",
             GAMEPLAY + "dining_placement.gd",
             b"Vector2(SQUARE_HALF,-SQUARE_HALF),Vector2(SQUARE_HALF,SQUARE_HALF)",
             b"Vector2(SQUARE_HALF,SQUARE_HALF),Vector2(SQUARE_HALF,-SQUARE_HALF)"),
            ("incorrect shared wall width", "wall-height:full", "GEO09",
             GAMEPLAY + "cafe_footprint.gd", b"WALL_WIDTH := 0.26", b"WALL_WIDTH := 0.30"),
            ("inconsistent wall thickness", "wall-height:full", "GEO09",
             GAMEPLAY + "cafe_walls.gd", b'"physical_front":.08', b'"physical_front":.10'),
            ("sink opening breaks rim", "furniture:sink", "GEO09",
             RENDERING + "kitchen_worktop_geometry.gd",
             b"SINK_BASIN_INNER := Vector2(.325,.295)", b"SINK_BASIN_INNER := Vector2(.40,.295)"),
            ("cup off tray", "furniture:beverage", "GEO13",
             RENDERING + "illustrated_cafe.gd",
             b"surface(Vector2(.17,.24),30,rotation)", b"surface(Vector2(.40,.24),30,rotation)"),
            ("floating cup", "furniture:beverage", "GEO13",
             RENDERING + "illustrated_cafe.gd",
             b"surface(Vector2(.17,.24),30,rotation)", b"surface(Vector2(.17,.24),30.25,rotation)"),
            ("cup penetrates tray", "furniture:beverage", "GEO13",
             RENDERING + "illustrated_cafe.gd",
             b"surface(Vector2(.17,.24),30,rotation)", b"surface(Vector2(.17,.24),29.75,rotation)"),
            ("outlet below cup mouth", "furniture:beverage", "GEO14",
             RENDERING + "illustrated_furniture.gd",
             b"surface(Vector2(.17,.24),39.5,rotation)", b"surface(Vector2(.17,.24),38.0,rotation)"),
            ("starter footprint adds a row", "floor:warm_oak", "GEO16",
             GAMEPLAY + "cafe_footprint.gd", b"const DEPTH := 9", b"const DEPTH := 10"),
            ("door protrudes above host wall", "opening:door", "GEO17",
             openings, door, protruding),
            ("parked bodies overlap", "generator:world/cafe_parking.gd", "GEO18",
             "game/assets/exterior/blossom/PROVENANCE.json",
             b'"01 | Honey": [\n      0.650049', b'"01 | Honey": [\n      1.50'),
            ("stream starts below cup rim", "furniture:beverage", "GEO19",
             RENDERING + "illustrated_cafe.gd",
             b"line(rim-Vector2(0,.5),rim+Vector2(0,1.3)", b"line(rim-Vector2(0,-.5),rim+Vector2(0,1.3)"),
            ("starter doorway outside the floor extent", "opening:door", "GEO20",
             GAMEPLAY + "cafe_footprint.gd", b"ENTRANCE := Vector2i(0, 5)", b"ENTRANCE := Vector2i(0, 10)"),
        )
        control = self.measured(self.source)
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for relative in self.SOURCE_FILES:
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                copyfile(self.source / relative, path)
            for fault, asset, rule, relative, original, mutation in cases:
                with self.subTest(fault=fault):
                    key = asset, rule
                    self.assertTrue(control[key].passed)
                    path = root / relative
                    data = path.read_bytes()
                    self.assertEqual(data.count(original), 1, "Mutation site requires review.")
                    try:
                        path.write_bytes(data.replace(original, mutation, 1))
                        self.assertFalse(self.measured(root)[key].passed)
                    finally:
                        path.write_bytes(data)

    def test_unsupported_draw_anchor_withholds_source_evidence(self):
        relative = RENDERING + "illustrated_cafe.gd"
        key = "furniture:beverage", "GEO13"
        original = b"surface(Vector2(.17,.24),30,rotation)"
        unsupported = b"surface(Vector2(.17,.24),30+0,rotation)"
        self.assertTrue(self.measured(self.source)[key].passed)

        with TemporaryDirectory() as directory:
            root = Path(directory)
            for source in self.SOURCE_FILES:
                path = root / source
                path.parent.mkdir(parents=True, exist_ok=True)
                copyfile(self.source / source, path)
            path = root / relative
            data = path.read_bytes()
            self.assertEqual(data.count(original), 1, "Mutation site requires review.")
            path.write_bytes(data.replace(original, unsupported, 1))
            self.assertNotIn(key, self.measured(root))


class SnapshotAdmissionTests(unittest.TestCase):
    def test_partial_fails_completion_and_source_mutation_invalidates_provenance(self):
        with TemporaryDirectory() as directory:
            scratch = Path(directory)
            root = scratch / "snapshot"
            source = "game/assets/exterior/test_tree.svg"
            bound = root / source
            bound.parent.mkdir(parents=True)
            control = b'<svg xmlns="http://www.w3.org/2000/svg"/>'
            blob = sha1(b"blob " + str(len(control)).encode() + b"\0" + control).hexdigest()
            bound.write_bytes(control)
            manifest = scratch / "snapshot.json"
            manifest.write_text(json.dumps({
                "revision": "d" * 40,
                "paths": [source],
                "blobs": {source: blob},
            }), encoding="utf-8")
            output = scratch / "report.json"
            arguments = ["--root", str(root), "--source-snapshot", str(manifest), "--output", str(output)]
            stdout, stderr = StringIO(), StringIO()
            with redirect_stdout(stdout), redirect_stderr(stderr):
                self.assertEqual(main(arguments + ["--require-complete"]), 1)
            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(report["counts"]["UNKNOWN"], 40)
            self.assertTrue(report["inventory_issues"])

            with redirect_stderr(stderr):
                out_to_source = arguments[:-1] + [str(bound)]
                self.assertEqual(main(out_to_source), 2)
            self.assertEqual(bound.read_bytes(), control)
            self.assertIn("outside production and snapshot inputs", stderr.getvalue())

            bound.write_bytes(control + b"\n")
            output.unlink()
            with redirect_stderr(stderr):
                self.assertEqual(main(arguments), 2)
            self.assertFalse(output.exists())
            self.assertIn("Snapshot blob mismatch", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()

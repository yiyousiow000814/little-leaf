from copy import deepcopy
from pathlib import Path
import os
from tempfile import TemporaryDirectory
import unittest

from tools.geometry_qa import assembly
from tools.geometry_qa import assembly_source
from tools.geometry_qa import assembly_runtime


class ShapePredicateTests(unittest.TestCase):
    def test_dimensions_allow_closed_boundary_and_explicit_precision(self):
        permitted = assembly.Interval(2.0, 4.0)
        self.assertTrue(assembly.dimension(4.0, permitted).passed)
        self.assertFalse(assembly.dimension(4.001, permitted).passed)
        self.assertTrue(assembly.dimension(4.001, permitted, tolerance=0.002).passed)

    def test_part_and_neighbor_ratios_require_calibrated_reference(self):
        permitted = assembly.Interval(0.25, 0.5)
        self.assertTrue(assembly.proportion(2.0, 6.0, permitted).passed)
        self.assertTrue(assembly.relative_scale(20.0, 60.0, permitted).passed)
        self.assertFalse(assembly.relative_scale(31.0, 60.0, permitted).passed)
        with self.assertRaises(ValueError):
            assembly.proportion(1.0, 0.0, permitted)

    def test_asymmetric_concave_polygon_survives_winding_and_translation(self):
        outline = [(0, 0), (4, 0), (4, 3), (2, 1.5), (0, 2)]
        expected_area = 8.0
        base = assembly.topology(outline)
        self.assertTrue(base.passed)
        self.assertEqual(base.measured["area"], expected_area)
        translated = [(x + 1e9, y - 1e9) for x, y in reversed(outline)]
        self.assertEqual(assembly.topology(translated), base)

    def test_detects_crossings_even_when_polygon_has_nonzero_signed_area(self):
        bad = assembly.topology([(0, 0), (5, 4), (0, 5), (4, 0)])
        self.assertFalse(bad.passed)
        self.assertEqual(bad.measured["nonadjacent_edge_intersections"], [(0, 2)])
        self.assertGreater(bad.measured["area"], 0)

    def test_detects_a_fold_and_degenerate_edges(self):
        folded = assembly.topology([(0, 0), (4, 0), (2, 0), (2, 3), (0, 3)])
        self.assertFalse(folded.passed)
        self.assertIn(0, folded.measured["folded_edges"])
        repeated = assembly.topology([(0, 0), (4, 0), (4, 0), (0, 4)])
        self.assertFalse(repeated.passed)
        self.assertEqual(repeated.measured["zero_length_edges"], [1])
        self.assertFalse(assembly.topology([]).passed)

    def test_connected_assembly_requires_a_chain_of_named_contacts(self):
        parts = ["body", "connector", "handle"]
        self.assertTrue(assembly.joined_parts(parts, [
            ("connector", "body"), ("handle", "connector"),
        ]).passed)
        self.assertEqual(assembly.joined_parts(parts, [
            ("connector", "body"),
        ]).measured["disconnected_parts"], ["handle"])

    def test_thickness_checks_independent_normal_axis(self):
        correct = assembly.thickness(2.0, 1.5, minimum=0.25, centered=True)
        self.assertTrue(correct.passed)
        self.assertEqual(correct.measured, 0.25)
        self.assertFalse(assembly.thickness(2.0, 2.01, minimum=0).passed)
        self.assertFalse(assembly.thickness(2.0, 2.0, minimum=0).passed)

    def test_alignment_accepts_diagonal_features_with_declared_relationship(self):
        rising = ((0, 0), (2, 2))
        perpendicular = ((1, 1), (2, 0))
        self.assertTrue(assembly.alignment(
            rising, perpendicular, perpendicular=True, max_angle_error_degrees=0,
        ).passed)
        self.assertFalse(assembly.alignment(
            rising, perpendicular, perpendicular=False, max_angle_error_degrees=1,
        ).passed)
        bilateral_axis = ((2, 0), (2, 9))
        self.assertTrue(assembly.symmetry(
            bilateral_axis, [((0, 2), (4, 2))], tolerance=0,
        ).passed)
        self.assertFalse(assembly.symmetry(
            bilateral_axis, [((0, 2), (4, 2.1))], tolerance=0.01,
        ).passed)


class AssemblyPredicateTests(unittest.TestCase):
    def test_attachment_measures_separate_ground_and_height_units(self):
        first, second = (0.0, 0.0), (0.01, 0.0)
        self.assertTrue(assembly.attachment(first, second,
            anchor_height=12.0, attached_height=12.2,
            ground_tolerance=0.015, height_tolerance=0.3).passed)
        self.assertFalse(assembly.attachment(first, second,
            anchor_height=12.0, attached_height=12.2,
            ground_tolerance=0.015, height_tolerance=0.15).passed)

    def test_support_accepts_touching_and_detects_floating_sinking_and_overhang(self):
        surface = [(0, 0), (4, 0), (4, 4), (0, 4)]
        def supported(points, contact_height):
            return assembly.support(surface, points,
                surface_height=2.0, contact_height=contact_height, height_tolerance=0.01)

        self.assertTrue(supported([(0, 2), (4, 2)], 2.0).passed)
        self.assertFalse(supported([(0, 2)], 2.1).passed)
        self.assertFalse(supported([(0, 2)], 1.9).passed)
        self.assertFalse(supported([(4.1, 2)], 2.0).passed)

    def test_support_rejects_a_self_intersecting_support_surface(self):
        bow_tie = [(0, 0), (3, 3), (0, 3), (3, 0)]
        result = assembly.support(bow_tie, [(2, 1)],
            surface_height=3.0, contact_height=3.0, height_tolerance=0.01)
        self.assertFalse(result.passed)
        self.assertFalse(result.measured["valid_surface"])

    def test_clearance_reports_controlling_margin_on_each_axis(self):
        space = [assembly.Interval(-2.0, 2.0), assembly.Interval(1.0, 3.0)]
        object_bounds = [assembly.Interval(-0.5, 1.5), assembly.Interval(1.0, 2.0)]
        result = assembly.clearance(space, object_bounds, margins=[0.5, 0.0])
        self.assertTrue(result.passed)
        self.assertEqual(result.measured, [0.5, 0.0])
        self.assertFalse(assembly.clearance(space, object_bounds, margins=[0.5, 0.1]).passed)

    def test_wall_seam_can_be_straight_or_corner_but_cannot_gap_or_fold(self):
        segment = ((0, 0), (1, 0))
        self.assertTrue(assembly.modular_connection(segment, ((1, 0), (2, 0)),
            endpoint_tolerance=0, require_parallel=True).passed)
        self.assertTrue(assembly.modular_connection(segment, ((1, 0), (1, 1)),
            endpoint_tolerance=0, require_parallel=False).passed)
        self.assertFalse(assembly.modular_connection(segment, ((1.1, 0), (2, 0)),
            endpoint_tolerance=0.01, require_parallel=True).passed)
        self.assertFalse(assembly.modular_connection(segment, ((1, 0), (0, 0)),
            endpoint_tolerance=0, require_parallel=True).passed)


class SourceObservationTests(unittest.TestCase):
    def test_centered_wall_contract_detects_shift_at_same_thickness(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            wall_path = root / assembly_source.GAMEPLAY / "cafe_walls.gd"
            painter_path = root / assembly_source.RENDERING / "illustrated_walls.gd"
            wall_path.parent.mkdir(parents=True)
            painter_path.parent.mkdir(parents=True)
            wall = (
                "const THICKNESS := 0.16\n"
                'const PLACEMENT := {"physical_back":-.08,"physical_front":.08,'
                '"visual_back":-.13,"visual_front":.13}\n'
            )
            painter_path.write_text("const THICKNESS:=.26\n", encoding="utf-8")
            wall_path.write_text(wall, encoding="utf-8")
            valid = list(assembly_source.observations(root))
            self.assertEqual(len(valid), 2)
            self.assertTrue(all(check.passed for _, _, check, _ in valid))
            wall_path.write_text(wall.replace("-.13", "-.12").replace(".13", ".14"), encoding="utf-8")
            shifted = list(assembly_source.observations(root))
            self.assertEqual(len(shifted), 2)
            self.assertTrue(all(not check.passed for _, _, check, _ in shifted))

    def test_missing_inputs_supply_no_declaration_pass(self):
        with TemporaryDirectory() as directory:
            self.assertEqual(list(assembly_source.observations(Path(directory))), [])


class ProductionAssemblyExtractionTests(unittest.TestCase):
    def test_authored_table_support_and_clearance_detect_production_source_mutations(self):
        checkout = Path(os.environ.get("LITTLE_LEAF_GEOMETRY_SOURCE", Path(__file__).resolve().parents[2]))
        declarations = assembly_source.GAMEPLAY + "dining_placement.gd"
        painter = assembly_source.RENDERING + "dining_style_art.gd"
        if not (checkout / declarations).is_file():
            self.skipTest("Use a production checkout or LITTLE_LEAF_GEOMETRY_SOURCE for mutations.")
        assets = ("dining:table_set_cottage", "dining:table_set_refined")
        source = {path: (checkout / path).read_bytes() for path in (declarations, painter)}
        mutations = (
            (
                declarations, b"COTTAGE_LEGS=[Vector2(-.32,-.32)", b"COTTAGE_LEGS=[Vector2(-.52,-.32)",
                assets[0], "GEO13",
            ),
            (
                painter, b'point(q.x,q.y,29),"b8baa0"', b'point(q.x,q.y,20),"b8baa0"',
                assets[0], "GEO13",
            ),
            (
                painter, b'var top=point(q.x,q.y,29)', b'var top=point(q.x,q.y,20)',
                assets[1], "GEO13",
            ),
            (painter, b"seat_point(q.x,q.y,18)", b"seat_point(q.x,q.y,29)", assets[0], "GEO11"),
        )
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for path, data in source.items():
                (root / path).parent.mkdir(parents=True, exist_ok=True)
                (root / path).write_bytes(data)

            def state(asset, rule):
                verdicts = {
                    (name, measured_rule): checked.passed
                    for name, measured_rule, checked, _ in assembly_source.observations(root)
                }
                return verdicts.get((asset, rule))

            for path, anchor, fault, asset, rule in mutations:
                with self.subTest(asset=asset, rule=rule, fault=fault):
                    self.assertEqual(source[path].count(anchor), 1)
                    self.assertIs(state(asset, rule), True)
                    try:
                        (root / path).write_bytes(source[path].replace(anchor, fault, 1))
                        self.assertIs(state(asset, rule), False)
                    finally:
                        (root / path).write_bytes(source[path])

    def test_sink_outlet_detects_missed_mouth_or_reversed_clearance(self):
        checkout = Path(os.environ.get("LITTLE_LEAF_GEOMETRY_SOURCE", Path(__file__).resolve().parents[2]))
        geometry = assembly_source.RENDERING + "kitchen_worktop_geometry.gd"
        painter = assembly_source.RENDERING + "illustrated_furniture.gd"
        if not (checkout / geometry).is_file():
            self.skipTest("Use a production checkout or LITTLE_LEAF_GEOMETRY_SOURCE for mutations.")
        source = (checkout / geometry).read_bytes()
        faults = (
            (b"SINK_TAP_OUTLET_Z := .10", b"SINK_TAP_OUTLET_Z := .40"),
            (b"SINK_TAP_OUTLET_HEIGHT := 53.5", b"SINK_TAP_OUTLET_HEIGHT := 29.0"),
        )
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / geometry).parent.mkdir(parents=True)
            (root / painter).write_bytes((checkout / painter).read_bytes())

            def outlet():
                return next(
                    checked for asset, rule, checked, _ in assembly_source.observations(root)
                    if (asset, rule) == ("furniture:sink", "GEO14")
                )

            (root / geometry).write_bytes(source)
            self.assertIs(outlet().passed, True)
            for before, after in faults:
                self.assertEqual(source.count(before), 1)
                (root / geometry).write_bytes(source.replace(before, after, 1))
                self.assertIs(outlet().passed, False)


class RuntimeAssemblyComparisonTests(unittest.TestCase):
    REVISION = "b" * 40

    def setUp(self):
        door = {
            "axis": "x",
            "case": "door",
            "has_host": True,
            "support_accepted": True,
            "members": [{"a": [2, 3], "b": [3, 3]}, {"a": [3, 3], "b": [4, 3]}],
            "corner": {"a": [2, 3], "b": [2, 4]},
            "opening": {
                "a": [2.5, 3], "b": [3.5, 3], "bottom": 0, "top": 120,
                "host_a": [2, 3], "host_b": [4, 3], "wall_ids": ["first", "second"],
            },
            "panels": [
                {"from": 0, "to": .5, "bottom": 0, "top": 128},
                {"from": .5, "to": 1.5, "bottom": 120, "top": 128},
                {"from": 1.5, "to": 2, "bottom": 0, "top": 128},
            ],
        }
        self.payload = {
            "capture_kind": assembly_runtime.CAPTURE_KIND,
            "source_revision": self.REVISION,
            "godot": "4.6.3.stable",
            "hosted": [
                door,
                {"axis": "x", "case": "gap", "has_host": False, "support_accepted": False},
            ],
            "dining": [
                {
                    "kind": "table_set_legacy_bench", "turn": 1, "accepted": True,
                    "parts": [
                        {"kind": "table", "x": 6, "z": 4, "rot": 1, "dining_variant": "legacy_bench"},
                        {"kind": "bench", "x": 5, "z": 4, "rot": 1, "dining_variant": "legacy_bench"},
                    ],
                },
            ],
            "stove": [
                {
                    "turn": 0,
                    "base_faces": [[[0, -41.5], [39, -22], [0, -2.5], [-39, -22]]],
                    "base_lines": [
                        [[-8.398, -26.699], [-8.398, -29.199]],
                        [[8.398, -18.301], [8.398, -20.801]],
                        [[-8.398, -18.301], [-8.398, -20.801]],
                    ],
                    "vessel_polygons": [
                        [[-16, -32], [-6, -36], [6, -36], [16, -32], [13, -25], [8, -23], [-8, -23], [-13, -25]],
                    ],
                    "vessel_rims": [
                        {"center": [0, -32], "radii": [16, 6.8]},
                        {"center": [0, -32.6], "radii": [15.9, 6.7]},
                    ],
                    "food_anchor": [0, -32],
                },
            ],
        }

    def statuses(self, payload):
        return {row.case: row.check.passed for row in assembly_runtime.compare_assembly(payload, self.REVISION)}

    def test_expected_case_denominator_and_valid_controls(self):
        cases = self.statuses(self.payload)
        self.assertEqual(len(cases), 107)
        self.assertEqual(sum(status is True for status in cases.values()), 12)
        self.assertEqual(sum(status is None for status in cases.values()), 95)

    def test_missing_duplicate_and_stale_evidence_is_unknown(self):
        stale = {**self.payload, "source_revision": "c" * 40}
        self.assertTrue(all(status is None for status in self.statuses(stale).values()))
        duplicate = deepcopy(self.payload)
        duplicate["hosted"].append(deepcopy(duplicate["hosted"][0]))
        self.assertIsNone(self.statuses(duplicate)["hosted/x/door/aperture"])
        self.assertIsNone(self.statuses(self.payload)["hosted/z/door/aperture"])

    def test_wrong_aperture_support_and_clearance_trigger_preferred_rules(self):
        faults = (
            ("opening", lambda row: row["opening"].update({"b": [3.75, 3]}), "hosted/x/door/aperture"),
            ("blocked cut", lambda row: row["panels"][1].update({"bottom": 0}), "hosted/x/door/panels"),
            ("unsupported", lambda row: row.update({"support_accepted": False}), "hosted/x/door/support"),
            ("parallel corner", lambda row: row["corner"].update({"b": [3, 3]}), "hosted/x/right-angle-wall"),
        )
        for fault, alter, case in faults:
            with self.subTest(fault=fault):
                payload = deepcopy(self.payload)
                alter(payload["hosted"][0])
                self.assertIs(self.statuses(payload)[case], False)

    def test_shortened_aperture_requires_each_cut_and_its_panels(self):
        from tools.geometry_qa.native import mutation_suite, verify_opening_fault

        _, _, compare, mutations = mutation_suite("assembly")
        fault = next(m for m in mutations if m.rule == "GEO06")

        def captures(door_end, window_end):
            hosted = []
            for axis in ("x", "z"):
                def point(distance):
                    return [2 + distance, 3] if axis == "x" else [2, 3 + distance]

                for kind, start, end, sill, top in (("door", .5, door_end, 0, 120),
                                                     ("window", .65, window_end, 43, 91)):
                    row = deepcopy(self.payload["hosted"][0])
                    row.update(axis=axis, case=kind)
                    row["opening"].update(a=point(start), b=point(end), host_b=point(2), bottom=sill, top=top)
                    sides = [(0, start, 0, 128), (start, end, top, 128), (end, 2, 0, 128)]
                    if sill:
                        sides.insert(1, (start, end, 0, sill))
                    row["panels"] = [dict(zip(("from", "to", "bottom", "top"), p)) for p in sides]
                    hosted.append(row)
            return hosted

        def checks(hosted):
            rows = compare(dict(self.payload, hosted=hosted), expected_source_revision=self.REVISION)
            return [r for r in rows if r.case.endswith(("/aperture", "/panels"))
                    or r.case == "hosted/x/door/support"]

        baseline = captures(1.5, 1.35)
        control = checks(baseline)
        self.assertTrue(all(r.status == "PASS" for r in control))
        faulted = captures(1.48, 1.336)
        self.assertEqual(verify_opening_fault(fault, control, checks(faulted)), 8)
        for partial in (faulted[:2] + baseline[2:], baseline[:2] + faulted[2:]):
            with self.assertRaises(ValueError):
                verify_opening_fault(fault, control, checks(partial))
        for case, change in (
            ("missing end", lambda h: h[2]["opening"].pop("b")),
            ("height instead of end", lambda h: h[2]["opening"].update(b=[2, 4.5], top=119)),
            ("offset", lambda h: h[3]["opening"].update(b=[2, 4.33])),
            ("sill", lambda h: h[3]["panels"][1].update(to=1.33)),
            ("unrelated", lambda h: h[0].update(support_accepted=False)),
        ):
            bad = deepcopy(faulted)
            change(bad)
            with self.subTest(case=case), self.assertRaises(ValueError):
                verify_opening_fault(fault, control, checks(bad))

    def test_broken_dining_assembly_and_floating_pan_are_detected(self):
        payload = deepcopy(self.payload)
        payload["dining"][0]["parts"][1]["x"] = 7
        payload["stove"][0]["vessel_polygons"][0][4][1] -= 1
        payload["stove"][0]["vessel_rims"][1]["radii"][0] = 17
        status = self.statuses(payload)
        self.assertIs(status["dining/table_set_legacy_bench/1/members"], False)
        self.assertIs(status["stove/0/grate-support"], False)
        self.assertIs(status["stove/0/lid-radii"], False)

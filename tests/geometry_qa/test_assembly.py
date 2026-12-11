from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.geometry_qa import assembly
from tools.geometry_qa import assembly_source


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

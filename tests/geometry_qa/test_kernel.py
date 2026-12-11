"""Analytical controls for the QA reference kernel, separate from game captures."""

from fractions import Fraction
import math
from random import Random
import unittest

from tools.geometry_qa.kernel import (
    Affine2,
    FURNITURE,
    WORLD,
    PresentationCamera,
    checkout_height,
    checkout_source_height,
    distance_to_segment,
    furniture_to_world,
    ground_quarter_turn,
    kitchen_height,
    kitchen_source_height,
    orient_sign,
    point_in_polygon,
    segments_intersect,
    signed_polygon_area,
)


class KernelTests(unittest.TestCase):
    def assert_vector(self, actual, expected):
        self.assertEqual(len(actual), len(expected))
        for value, reference in zip(actual, expected):
            self.assertAlmostEqual(value, reference, places=9)

    def test_calibrated_independent_landmarks(self):
        for point, expected in [
            ((0, 0, 0), (0, 0)),
            ((1, 0, 0), (39, 19.5)),
            ((0, 1, 0), (-39, 19.5)),
            ((1, 1, 0), (0, 39)),
            ((0, 0, 29), (0, -29)),
        ]:
            self.assertEqual(WORLD.project(point), expected)
        self.assertEqual(WORLD.unproject_at_elevation((78, 0), elevation=39), (2, 0, 39))
        self.assertEqual(FURNITURE.project((1, 0, 0)), (34, 17))
        self.assertEqual(FURNITURE.project((0, 1, 0)), (-34, 17))
        self.assertEqual(furniture_to_world((1.0, 0.0), (5.0, 2.0), 1), (5.0, 2 + 34 / 39))

    def test_projection_matches_exact_matrix(self):
        rng = Random(45)
        matrix = ((Fraction(39), Fraction(-39), 0), (Fraction(39, 2), Fraction(39, 2), -1))
        for _ in range(500):
            point = tuple(Fraction(rng.randint(-500, 500), 16) for _ in range(3))
            exact = tuple(sum(coef * value for coef, value in zip(row, point)) for row in matrix)
            actual = WORLD.project(tuple(map(float, point)))
            self.assertEqual(actual, exact)
            self.assert_vector(WORLD.unproject_at_elevation(actual, elevation=float(point[2])), point)
            ground, direction = WORLD.view_line(actual)
            other = tuple(x + 50 * delta for x, delta in zip(ground, direction))
            self.assert_vector(WORLD.project(other), actual)

    def test_turns_and_pivot(self):
        expected = ((2, 3), (-3, 2), (-2, -3), (3, -2))
        for turn in range(-9, 9):
            self.assertEqual(ground_quarter_turn((2, 3), turn), expected[turn % 4])
        transform = Affine2.pose((4, -5), math.pi / 2, (2, 3), pivot=(10, 13))
        self.assert_vector(transform.point((10, 13)), (14, 8))
        self.assert_vector(transform.point((11, 13)), (14, 10))
        self.assert_vector(transform.point((10, 14)), (11, 8))

    def test_affine_composition_and_inverse(self):
        rng = Random(104)
        for _ in range(400):
            x, y = rng.uniform(-5, 5), rng.uniform(-5, 5)
            outer = Affine2.pose((x, y), x / 3, (0.25 + abs(y), -2), (x, x))
            inner = Affine2.pose((-x, -y), y / 3, (2, 1), (y, x))
            composed = outer.compose(inner)
            self.assert_vector(composed.point((x, y)), outer.point(inner.point((x, y))))
            self.assert_vector(composed.inverse().point(composed.point((x, y))), (x, y))
        for singular in (Affine2((0, 0)), Affine2((2, 2), (1, 1))):
            with self.assertRaises(ValueError):
                singular.inverse()
        inverse = Affine2((1e-200, 0), (0, 1e200)).inverse()
        self.assertEqual(inverse.vector((1e-200, 1e200)), (1, 1))

    def test_camera_scale_and_character_mirror(self):
        cam = PresentationCamera((200, 300), 0.5, 2, True)
        self.assert_vector(cam.project((1, 0, 12)), (260.45, 311.625))
        self.assert_vector(cam.unproject_at_elevation((260.45, 311.625), elevation=12), (1, 0, 12))
        self.assert_vector(cam.character_to_canvas((1, 0), mirrored=True).point((8, -10)), (248.05, 314.725))
        self.assert_vector(cam.character_to_canvas((1, 0), mirrored=False).point((8, -10)), (272.85, 314.725))
        with self.assertRaises(ValueError):
            PresentationCamera((0, 0), -1, -1)

    def test_height_modes_are_continuous_and_invertible(self):
        for forward, inverse, landmarks in (
            (kitchen_height, kitchen_source_height, [(-4, -4), (0, 0), (1, 1), (15, 10.5), (29, 20), (43, 34)]),
            (checkout_height, checkout_source_height, [(-29, -26), (0, 0), (14.5, 13), (29, 26), (43, 40)]),
        ):
            for raw, display in landmarks:
                self.assertAlmostEqual(forward(raw), display)
                self.assertAlmostEqual(inverse(display), raw)
            previous = -math.inf
            for i in range(-16, 257):
                raw = i / 4
                display = forward(raw)
                self.assertGreater(display, previous)
                self.assertAlmostEqual(inverse(display), raw)
                previous = display

    def test_robust_predicates_at_boundaries(self):
        # The true determinant is positive in both cases, including when a
        # direct float product would underflow or cancel to zero.
        for p, q in [((1e-200, 0), (0, 1e-200)), ((1e8, 1e8 - 1), (1e8 + 1, 1e8))]:
            self.assertEqual(orient_sign((0, 0), p, q), 1)
            self.assertEqual(orient_sign((0, 0), q, p), -1)
        self.assertEqual(orient_sign((0, 0), (3, 3), (1, 1)), 0)
        self.assertTrue(segments_intersect((0, 0), (2, 2), (2, 0), (0, 2), include_touch=False))
        self.assertTrue(segments_intersect((0, 0), (2, 0), (2, 0), (3, 0)))
        self.assertFalse(segments_intersect((0, 0), (2, 0), (2, 0), (3, 0), include_touch=False))
        self.assertFalse(segments_intersect((0, 0), (1, 0), (2, 0), (3, 0)))

    def test_concave_polygon_and_signed_area(self):
        ring = [(0, 0), (3, 0), (3, 1), (1, 1), (1, 3), (0, 3)]
        self.assertEqual(signed_polygon_area(ring), 5.0)
        self.assertEqual(signed_polygon_area(list(reversed(ring))), -5.0)
        self.assertTrue(point_in_polygon((0.5, 2.75), ring))
        self.assertFalse(point_in_polygon((2.5, 2.75), ring))
        self.assertTrue(point_in_polygon((1, 1), ring))
        self.assertFalse(point_in_polygon((1, 1), ring, include_boundary=False))

    def test_segment_distance_clamps_in_two_and_three_dimensions(self):
        self.assertEqual(distance_to_segment((1, 3), (0, 0), (2, 0)), 3)
        self.assertEqual(distance_to_segment((5, 0), (0, 0), (2, 0)), 3)
        self.assertEqual(distance_to_segment((0, 4, 3), (0, 0, 0), (1, 0, 0)), 5)
        self.assertEqual(distance_to_segment((3, 4, 0), (0, 0, 0), (0, 0, 0)), 5)


if __name__ == "__main__":
    unittest.main()

"""Independent analytical controls for the offline spatial predicates."""

import math
import os
from pathlib import Path
import random
from shutil import copyfile
from tempfile import TemporaryDirectory
import unittest

from tools.geometry_qa.spatial import (
    Prism,
    Rect,
    aperture_clearance,
    circular_opening_entry,
    footprint,
    footprint_difference,
    prism_containment,
    prism_overlap,
    reachable_paths,
    segment_distance,
    moving_disk_clearance,
    swept_disk_clearance,
)
from tools.geometry_qa import spatial_source


class SynchronousMotion(unittest.TestCase):
    def test_crossing_between_disjoint_samples_and_offset_arrivals(self):
        crossing = moving_disk_clearance((-1, 0), (1, 0), .25, (0, -1), (0, 1), .25)
        self.assertAlmostEqual(crossing.fraction, .5)
        self.assertAlmostEqual(crossing.clearance, -.5)
        self.assertAlmostEqual(crossing.overlap[0], .5-.25/math.sqrt(2))
        self.assertAlmostEqual(crossing.overlap[1], .5+.25/math.sqrt(2))
        later = moving_disk_clearance((-1, 0), (1, 0), .25, (0, -2), (0, 0), .25)
        self.assertGreater(later.clearance, 0)
        self.assertIsNone(later.overlap)

    def test_relative_rest_grazing_and_clipped_arrival(self):
        together = moving_disk_clearance((0, 0), (1, 0), .2, (.25, 0), (1.25, 0), .2)
        self.assertEqual(together.overlap, (0, 1))
        tangent = moving_disk_clearance((-1, .5), (1, .5), .25, (0, 0), (0, 0), .25)
        self.assertEqual(tangent.clearance, 0)
        self.assertIsNone(tangent.overlap)
        arrival = moving_disk_clearance((0, 0), (1, 0), .25, (1, 0), (1, 0), .25)
        self.assertEqual(arrival.overlap, (.5, 1))
        with self.assertRaises(ValueError):
            moving_disk_clearance((0, 0), (1, 0), 0, (1, 0), (1, 0), .25)


class FootprintTests(unittest.TestCase):
    def test_asymmetric_l_rotates_around_authored_anchor(self):
        local = {(0, 0), (1, 0), (1, 1)}
        expected = (
            {(10, -3), (11, -3), (11, -2)},
            {(10, -3), (10, -2), (9, -2)},
            {(10, -3), (9, -3), (9, -4)},
            {(10, -3), (10, -4), (11, -4)},
        )
        for turns, cells in enumerate(expected):
            with self.subTest(turns=turns):
                self.assertEqual(footprint(local, (10, -3), turns), cells)
                self.assertEqual(footprint(local, (10, -3), turns - 4), cells)

    def test_expected_cells_and_available_floor_are_separate(self):
        expected = {(0, 0), (1, 0), (2, 0)}
        actual = {(0, 0), (1, 1), (2, 0)}
        owned = {(0, 0), (0, 1), (1, 0), (2, 0)}
        difference = footprint_difference(expected, actual, owned)
        self.assertEqual(difference.missing, {(1, 0)})
        self.assertEqual(difference.unexpected, {(1, 1)})
        self.assertEqual(difference.outside_ownership, {(1, 1)})
        valid = footprint_difference(expected, expected, owned)
        self.assertEqual((valid.missing, valid.unexpected, valid.outside_ownership), (set(),) * 3)


class VolumeTests(unittest.TestCase):
    def test_boundaries_and_overhangs(self):
        trunk = Prism(Rect((0.25, 0.25), (0.75, 0.75)), 0.0, 3.0)
        canopy = Prism(Rect((-1.0, -1.0), (2.0, 2.0)), 3.0, 5.0)
        walker = Prism(Rect((-0.25, 0.25), (0.25, 0.75)), 0.0, 2.0)
        self.assertEqual(trunk.dimensions, (0.5, 0.5, 3.0))
        self.assertEqual(canopy.volume, 18.0)
        self.assertEqual(prism_overlap(trunk, canopy), (0.5, 0.5, 0.0))
        self.assertEqual(prism_overlap(walker, canopy), (0.5, 0.5, -1.0))
        self.assertEqual(prism_overlap(walker, trunk), (0.0, 0.5, 2.0))
        moved = Prism(Rect((-0.2, 0.25), (0.3, 0.75)), 0.0, 2.0)
        self.assertTrue(all(extent > 0 for extent in prism_overlap(moved, trunk)))

    def test_measured_containment_fails_at_one_escaping_face(self):
        outer = Prism(Rect((0.0, 0.0), (2.0, 3.0)), -2.0, 4.0)
        touching = Prism(Rect((1.0, 0.5), (2.0, 1.5)), -1.0, 2.0)
        escape = Prism(Rect((1.0, 0.5), (2.25, 1.5)), -1.0, 2.0)
        self.assertEqual(prism_containment(touching, outer), (0.0, 0.5, 1.0))
        self.assertEqual(prism_containment(escape, outer), (-0.25, 0.5, 1.0))


class SweepTests(unittest.TestCase):
    def test_tunneling_fault_detected_with_clear_endpoints(self):
        obstacle = Rect((0.0, 0.0), (1.0, 1.0))
        first, last = (-2.0, 0.5), (3.0, 0.5)
        self.assertEqual(swept_disk_clearance(first, first, 0.25, obstacle), 1.75)
        self.assertEqual(swept_disk_clearance(last, last, 0.25, obstacle), 1.75)
        self.assertEqual(swept_disk_clearance(first, last, 0.25, obstacle), -0.25)
        self.assertEqual(swept_disk_clearance((-2.0, -0.25), (3.0, -0.25), 0.25, obstacle), 0.0)

    def test_rounded_corner_uses_distance_to_corner(self):
        obstacle = Rect((0.0, 0.0), (1.0, 1.0))
        case = ((-0.2, -0.2), (-0.4, -0.4))
        self.assertAlmostEqual(swept_disk_clearance(*case, 0.25, obstacle), math.sqrt(0.08) - 0.25)
        self.assertAlmostEqual(segment_distance((0, 0), (4, 0), (3, 2), (9, 2)), 2.0)
        self.assertEqual(segment_distance((1, 2), (1, 2), (1, 3), (1, 3)), 1.0)

    def test_analytic_parallel_sweep_is_translation_and_reversal_invariant(self):
        randomizer = random.Random(164)
        for _ in range(50):
            x, z = (randomizer.randint(-100, 100) for _ in range(2))
            distance = randomizer.randint(0, 16) / 8.0
            obstacle = Rect((x, z), (x + 1, z + 2))
            start, finish = (x - 1, z - distance), (x + 2, z - distance)
            radius = 0.375
            self.assertEqual(swept_disk_clearance(start, finish, radius, obstacle), distance - radius)
            self.assertEqual(swept_disk_clearance(finish, start, radius, obstacle), distance - radius)


class ApertureTests(unittest.TestCase):
    def test_stream_entry_and_nearby_miss(self):
        # The mouth is crossed halfway in X, Z, and height.
        start = (-2.0, 2.0, 6.0)
        finish = (2.0, -2.0, 2.0)
        inside = circular_opening_entry(start, finish, (0, 0), 4.0, 1.0, 0.125)
        self.assertIsNotNone(inside)
        self.assertEqual((inside.fraction, inside.point, inside.radial_clearance), (0.5, (0, 0), 0.875))
        missed = circular_opening_entry(start, finish, (1.0, 0), 4.0, 1.0, 0.125)
        self.assertEqual(missed.radial_clearance, -0.125)
        self.assertIsNone(circular_opening_entry(finish, start, (0, 0), 4.0, 1.0))
        self.assertIsNone(circular_opening_entry(start, finish, (0, 0), 1.0, 1.0))

    def test_door_floor_contact_and_jamb_clearance(self):
        lateral, vertical = aperture_clearance(5.0, 6.0, 0.0, 97.0, 5.5, 0.23, 0.0, 59.0)
        self.assertAlmostEqual(lateral, 0.27)
        self.assertEqual(vertical, 0.0)
        lateral, vertical = aperture_clearance(5.0, 6.0, 0.0, 97.0, 5.1, 0.23, 0.0, 110.0)
        self.assertAlmostEqual(lateral, -0.13)
        self.assertEqual(vertical, -13.0)


class ReachabilityTests(unittest.TestCase):
    def test_path_avoids_obstacle_and_respects_bidirectional_barrier(self):
        walkable = {(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (4, 4)}
        walls = [((1, 0), (0, 0)), ((1, 1), (2, 1))]
        route = reachable_paths(walkable, walls, (0, 0))
        self.assertEqual(
            route,
            {(0, 0): None, (0, 1): (0, 0), (1, 1): (0, 1), (1, 0): (1, 1), (2, 0): (1, 0), (2, 1): (2, 0)},
        )
        self.assertEqual(reachable_paths(walkable, walls, (3, 3)), {})
        self.assertNotIn((4, 4), route)
        self.assertNotIn((1, 0), reachable_paths({(0, 0), (1, 0)}, walls, (0, 0)))
        self.assertNotIn((0, 0), reachable_paths({(0, 0), (1, 0)}, walls, (1, 0)))

    def test_reject_malformed_reference_geometry(self):
        with self.assertRaises(ValueError):
            Rect((0.0, float("nan")), (1.0, 1.0))
        with self.assertRaises(ValueError):
            footprint([(0.0, 1)], (0, 0), 1)
        with self.assertRaises(ValueError):
            reachable_paths({(0, 0), (1, 1)}, [((0, 0), (1, 1))], (0, 0))


class SourceExtractionTests(unittest.TestCase):
    def test_exact_source_controls_and_geometric_faults(self):
        source = Path(os.environ.get("LITTLE_LEAF_GEOMETRY_SOURCE", Path(__file__).resolve().parents[2]))
        files = (
            spatial_source.MODEL, spatial_source.FOOTPRINT, spatial_source.PRESET,
            spatial_source.OPENINGS, spatial_source.PARKING, spatial_source.EXTERIOR, spatial_source.CAFE,
            spatial_source.FLEET, spatial_source.CAR_GEOMETRY,
        )

        def statuses(root):
            return {(asset, rule): check.passed for asset, rule, check, _ in spatial_source.observations(root)}

        controls = statuses(source)
        cases = (
            (spatial_source.FOOTPRINT, b"const WIDTH := 12", b"const WIDTH := 11",
             (("floor:warm_oak", "GEO16"),)),
            (spatial_source.OPENINGS, b"const WINDOW_TOP=91.0", b"const WINDOW_TOP=200.0",
             (("opening:window", "GEO17"),)),
            (spatial_source.CAR_GEOMETRY, b"const BODY_SCALE=2.14", b"const BODY_SCALE=3.2",
             (("generator:world/cafe_parking.gd", "GEO19"),)),
            (spatial_source.FLEET, b'"01 | Honey": [\n      0.650049', b'"01 | Honey": [\n      1.50',
             (("generator:world/cafe_parking.gd", "GEO18"), ("generator:world/cafe_parking.gd", "GEO19"))),
            (spatial_source.PARKING, b"const BAY_X=[2.2,6.6,11.,15.4]", b"const BAY_X=[6.4,6.6,11.,15.4]",
             (("generator:world/cafe_parking.gd", "GEO18"), ("generator:world/cafe_parking.gd", "GEO19"))),
            (spatial_source.CAFE, b"line(rim-Vector2(0,.5),rim+Vector2(0,1.3)",
             b"line(rim-Vector2(-4,.5),rim+Vector2(4,1.3)", (("furniture:beverage", "GEO19"),)),
            (spatial_source.FOOTPRINT, b"const DOOR_END := DOOR_START + 1.0",
             b"const DOOR_END := DOOR_START + .25", (("opening:door", "GEO20"),)),
        )
        for path, old, fault, keys in cases:
            with self.subTest(path=path, fault=fault):
                for key in keys:
                    self.assertIs(controls.get(key), True, key)
                with TemporaryDirectory() as directory:
                    candidate_root = Path(directory)
                    for name in files:
                        candidate = candidate_root / name
                        candidate.parent.mkdir(parents=True, exist_ok=True)
                        copyfile(source / name, candidate)
                    changed = candidate_root / path
                    original = changed.read_bytes()
                    self.assertEqual(original.count(old), 1)
                    changed.write_bytes(original.replace(old, fault, 1))
                    verdicts = statuses(candidate_root)
                    for key in keys:
                        self.assertIs(verdicts.get(key), False, key)


if __name__ == "__main__":
    unittest.main()

from math import pi, sqrt
import random
import unittest

from tools.geometry_qa.anatomy import (
    Band, BodyMeasure, Capsule, JointLimit, LinearPath, body_envelope, contacts,
    grounding, joint_limit, limb_consistency, motion_continuity, proportions, skeleton,
    solve_reach_2d, swept_clearance,
)


POSITION_TOLERANCE = 1e-8
ANGLE_TOLERANCE = 1e-8


class AnatomyTests(unittest.TestCase):
    def setUp(self):
        self.pose = {
            "shoulder": (0.0, 0.0), "elbow": (3.0, 0.0), "hand": (3.0, 4.0),
            "hip": (0.0, 5.0), "ankle": (0.0, 10.0),
        }
        self.parents = {"hip": None, "shoulder": "hip", "elbow": "shoulder",
                        "hand": "elbow", "ankle": "hip"}
        self.joint = JointLimit("shoulder", "elbow", "hand", Band(pi / 3, 2 * pi / 3), -1)

    def test_skeleton_distinguishes_missing_joints_and_structural_failures(self):
        self.assertIs(skeleton(self.pose, self.parents, POSITION_TOLERANCE).passed, True)
        missing = dict(self.pose)
        missing.pop("elbow")
        self.assertIsNone(skeleton(missing, self.parents, POSITION_TOLERANCE).passed)
        self.assertIs(skeleton(self.pose, {**self.parents, "elbow": "hand"}, POSITION_TOLERANCE).passed, False)
        self.assertIs(skeleton(
            {**self.pose, "elbow": self.pose["shoulder"]}, self.parents, POSITION_TOLERANCE,
        ).passed, False)

    def test_absolute_scale_detects_uniform_oversizing_even_when_body_ratios_match(self):
        limits = {
            "overall": BodyMeasure(("shoulder", "ankle"), Band(9, 11)),
            "forearm_to_leg": BodyMeasure(("elbow", "hand"), Band(.75, .85), ("hip", "ankle")),
        }
        oversized = {name: (2 * x, 2 * y) for name, (x, y) in self.pose.items()}
        for pose, expected in ((self.pose, True), (oversized, False)):
            results = proportions(pose, limits, length_tolerance=POSITION_TOLERANCE,
                                  ratio_tolerance=POSITION_TOLERANCE)
            self.assertIs(results["overall"].passed, expected)
            self.assertIs(results["forearm_to_leg"].passed, True)
        missing_scale = proportions(self.pose, {"relative": limits["forearm_to_leg"]},
                                    length_tolerance=POSITION_TOLERANCE, ratio_tolerance=POSITION_TOLERANCE)
        self.assertIsNone(missing_scale["absolute_scale"].passed)

    def test_independent_bands_detect_arm_and_leg_length_mutations(self):
        limits = {
            "forearm": BodyMeasure(("elbow", "hand"), Band(3.8, 4.2)),
            "leg": BodyMeasure(("hip", "ankle"), Band(4.8, 5.2)),
        }
        faults = {**self.pose, "ankle": (0.0, 13.0), "hand": (3.0, 7.0)}
        results = proportions(faults, limits, length_tolerance=POSITION_TOLERANCE,
                              ratio_tolerance=POSITION_TOLERANCE)
        self.assertEqual([result.passed for result in results.values()], [False, False])

    def test_joint_flexion_and_orientation_are_separate_constraints(self):
        for hand, expected in (((3, 4), True), ((3, -4), False), ((5, 0), False)):
            with self.subTest(hand=hand):
                result = joint_limit({**self.pose, "hand": hand}, self.joint, length_tolerance=POSITION_TOLERANCE,
                                     angle_tolerance=ANGLE_TOLERANCE)
                self.assertIs(result.passed, expected)
        mirror = {name: (-x, y) for name, (x, y) in self.pose.items()}
        reflected_limit = JointLimit("shoulder", "elbow", "hand", self.joint.angle, 1)
        self.assertIs(joint_limit(mirror, reflected_limit, length_tolerance=POSITION_TOLERANCE,
                                  angle_tolerance=ANGLE_TOLERANCE).passed, True)

    def test_fixed_limb_lengths_require_qualified_neutral(self):
        shifted = {name: (x + 13.0, y - 2.0) for name, (x, y) in self.pose.items()}
        segments = {"forearm": ("elbow", "hand")}
        for qualification in (True, False, None):
            self.assertIs(limb_consistency(
                self.pose, shifted, segments, POSITION_TOLERANCE, neutral_qualified=qualification,
            )["forearm"].passed, qualification)
        shifted["hand"] = (16.0, 9.0)
        self.assertIs(limb_consistency(
            self.pose, shifted, segments, POSITION_TOLERANCE, neutral_qualified=True,
        )["forearm"].passed, False)

    def test_capsule_envelope_detects_interior_and_permits_declared_overlap(self):
        parts = {
            "arm": Capsule((-2, 0, 0), (2, 0, 0), .5),
            "coat": Capsule((0, -2, .4), (0, 2, .4), .25),
        }
        pair = ("arm", "coat")
        self.assertAlmostEqual(body_envelope(parts, {pair: 0.0}, POSITION_TOLERANCE)[pair].measured, -.35)
        for threshold, passed in ((0, False), (-.4, True), (-.35, True)):
            self.assertIs(body_envelope(parts, {pair: threshold}, POSITION_TOLERANCE)[pair].passed, passed)
        self.assertIsNone(body_envelope({}, {pair: 0.0}, POSITION_TOLERANCE)[pair].passed)

    def test_fixed_length_reach_requires_one_branch_to_satisfy_all_constraints(self):
        kwargs = dict(joint=self.joint, angle_tolerance=ANGLE_TOLERANCE)
        for target, admissible, status in (
            ((3, 4), lambda elbow: elbow[0] > 2.5, True),
            ((3, 4), lambda elbow: elbow[0] < 2.5, False),
            ((8, 0), lambda elbow: True, False),
            ((3, 4), lambda elbow: None, None),
        ):
            with self.subTest(target=target, status=status):
                result = solve_reach_2d((0, 0), target, 3, 4, POSITION_TOLERANCE,
                                        admissible=admissible, **kwargs)
                self.assertIs(result.passed, status)

    def test_reach_is_invariant_under_proper_rigid_transforms(self):
        randomizer = random.Random(715)
        for _ in range(25):
            x, y = (randomizer.uniform(-100, 100) for _ in range(2))
            result = solve_reach_2d((x, y), (x - 4, y + 3), 3, 4, POSITION_TOLERANCE,
                                    joint=self.joint, angle_tolerance=ANGLE_TOLERANCE,
                                    admissible=lambda elbow: abs(elbow[0] - x) < POSITION_TOLERANCE)
            self.assertIs(result.passed, True)

    def test_contacts_do_not_compensate_for_a_missing_or_unreachable_second_contact(self):
        required = {"grip": ("hand", "handle", .01), "food": ("tip", "food", .01)}
        geometry = {"hand": (0.0, 0.0), "handle": (0.0, 0.0), "tip": (1.0, 0.0)}
        self.assertIsNone(contacts(geometry, required).passed)
        self.assertIs(contacts({**geometry, "food": (1.0, .5)}, required).passed, False)
        self.assertIs(contacts({**geometry, "food": (1.0, .01)}, required).passed, True)

    def test_motion_detects_instant_jumps_within_a_speed_budget(self):
        first = LinearPath((0, 0), (1, 0), 0, 1)
        second = LinearPath((1, 0), (0, 0), 1, 2)
        jump = LinearPath((1, .2), (1, .2), 1, 2)
        snap_at_wrap = LinearPath((1, 0), (.2, 0), 1, 2)
        for next_path, status in ((second, True), (jump, False), (snap_at_wrap, False)):
            result = motion_continuity((first, next_path), 1, position_tolerance=POSITION_TOLERANCE,
                                       time_tolerance=POSITION_TOLERANCE, periodic=True)
            self.assertIs(result.passed, status)
        self.assertIsNone(motion_continuity(None, 1, position_tolerance=POSITION_TOLERANCE,
                                            time_tolerance=POSITION_TOLERANCE).passed)

    def test_continuous_sweep_catches_crossing_and_accepts_tangent(self):
        def disk(x, y):
            return Capsule((x, y), (x, y), .5)

        obstacles = {"post": disk(0, 0)}
        for y, expected in ((0.0, False), (1.0, True), (1.2, True)):
            result = swept_clearance(disk(-3, y), disk(3, y), obstacles,
                                     minimum=0, tolerance=POSITION_TOLERANCE)
            self.assertIs(result.passed, expected)

        obstacle = Capsule((0, -1, 0), (0, 1, 0), 0.1)
        left = Capsule((-2, 0, -1), (-2, 0, 1), 0.1)
        right = Capsule((2, 0, -1), (2, 0, 1), 0.1)
        crossing = swept_clearance(left, right, {"upright": obstacle}, minimum=0, tolerance=POSITION_TOLERANCE)
        self.assertIs(crossing.passed, False)
        self.assertEqual(crossing.measured["time"], .5)
        self.assertAlmostEqual(crossing.measured["clearance"], -.2)

    def test_bounded_sweep_retains_unknown_when_no_exclusion_certificate_exists(self):
        first = Capsule((-1, -1), (-1, 1), .1)
        last = Capsule((3, -1), (3, 1), .1)
        obstacles = {"small_post": Capsule((0, 0), (0, 0), .1)}
        for depth, passed in ((0, None), (2, False)):
            result = swept_clearance(first, last, obstacles, minimum=0, tolerance=POSITION_TOLERANCE,
                                     max_subdivisions=depth)
            self.assertIs(result.passed, passed)

    def test_capsule_distance_matches_analytic_skew_reference_under_translation(self):
        for displacement in (0.0, 12.0, -6.5):
            parts = {
                "long": Capsule((0, displacement, 0), (4, displacement, 0), 0),
                "skew": Capsule((2, displacement + 3, 4), (2, displacement + 4, 3), 0),
            }
            pair = ("long", "skew")
            result = body_envelope(parts, {pair: 0}, POSITION_TOLERANCE)[pair]
            self.assertAlmostEqual(result.measured, sqrt(24.5))

    def test_grounding_checks_ground_height_planted_slip_and_support_hull(self):
        supports = ((0, 0), (2, 0), (2, 2), (0, 2))
        for end, center, status in (
            ((0, 0, 0), (1, 1), True), ((0, 0, .1), (1, 1), False),
            ((.1, 0, 0), (1, 1), False), ((0, 0, 0), (3, 1), False),
        ):
            path = LinearPath((0, 0, 0), end, 0, 1)
            self.assertIs(grounding({"left": path}, 0.0, supports, center, POSITION_TOLERANCE).passed, status)
        foot = LinearPath((0, 0, 0), (0, 0, 0), 0, 1)
        self.assertIs(grounding({"left": foot}, 0.0, ((0, 0), (1, 0), (2, 0)),
                                (3, 0), POSITION_TOLERANCE).passed, False)
        self.assertIsNone(grounding({"left": foot}, 0.0, None, None, POSITION_TOLERANCE).passed)


if __name__ == "__main__":
    unittest.main()

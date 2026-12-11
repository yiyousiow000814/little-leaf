import unittest

from tools.geometry_qa.solver import Constraint, evaluate


class JointConstraints(unittest.TestCase):
    def test_contact_does_not_override_penetration_or_missing_calibration(self):
        constraints = (
            Constraint("contact", lambda point: point[0] == 2),
            Constraint("clearance", lambda point: point[1] >= 1),
            Constraint("anatomy", lambda point: point[2]),
        )
        invalid, unknown, valid = evaluate([(2, 0, True), (2, 1, None), (2, 1, True)], constraints)
        self.assertEqual(invalid.failed, ("clearance",))
        self.assertEqual(unknown.unknown, ("anatomy",))
        self.assertFalse(invalid.feasible)
        self.assertFalse(unknown.feasible)
        self.assertTrue(valid.feasible)

    def test_rejects_vacuous_constraints(self):
        with self.assertRaises(ValueError):
            list(evaluate([0], []))


if __name__ == "__main__":
    unittest.main()

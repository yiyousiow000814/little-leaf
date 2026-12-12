"""Drink mutations require negative clearance and every unaffected control."""
from dataclasses import replace
import unittest

from tools.geometry_qa.native import DRINK_MUTATIONS, verify_drink_fault
from tools.geometry_qa.spatial_drinks import compare_drinks


class DrinkFaultTests(unittest.TestCase):
    def test_mutations_must_break_all_and_only_the_intended_cases(self):
        cases = compare_drinks({}, expected_source_revision="a" * 40)
        control = {(r.rule, r.case) for r in cases}
        for mutation in DRINK_MUTATIONS:
            liquid = mutation.case.endswith("/liquid_envelope")
            key = "clearance_px" if liquid else "crossing_clearance_px"
            rows = []
            for row in cases:
                affected = row.case.endswith("/liquid_envelope") if liquid else (
                    row.case.startswith(("drinks/0/", "drinks/3/")) and row.case.endswith("/rim_entry")
                    and row.case.split("/")[2] in ("shallow", "quarter", "half", "three_quarters")
                )
                rows.append(replace(row, status="FAIL" if affected else "PASS",
                                    measured={key: -1.0 if affected else 1.0}))
            with self.subTest(mutation=mutation.id):
                self.assertEqual(verify_drink_fault(mutation, control, rows), 24 if liquid else 8)
                index = next(i for i, r in enumerate(rows) if r.status == "FAIL" and r.case != mutation.case)
                for defect in (replace(rows[index], status="PASS"), replace(rows[index], measured={key: None}),
                               replace(rows[index], measured={key: 1.0}), rows[0]):
                    with self.assertRaises(ValueError):
                        verify_drink_fault(mutation, control, rows[:index] + [defect] + rows[index + 1:])
                for defect in (rows[1:], rows + rows[:1], [replace(rows[0], status="UNKNOWN")] + rows[1:]):
                    with self.assertRaises(ValueError):
                        verify_drink_fault(mutation, control, defect)

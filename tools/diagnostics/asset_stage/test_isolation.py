import unittest

from geometry_budget import metrics
from isolation_report import validate_bypass


class IsolationTest(unittest.TestCase):
    def setUp(self):
        self.row = dict(isolation=["sprites", 150, 0, 150, 0, 15600, 0, 16600,
                                   16600, 15496, 1887, 0, 10515, 1000],
                        sheets=dict(poses=0, pose_layers=0, rings=0), exclusive_names=[])

    def test_bypass(self):
        validate_bypass(self.row, "sprites", 104)
        for i in (1, 2, 3, 4, 5, 7, 8, 13):
            changed = list(self.row["isolation"])
            changed[i] += 1
            with self.subTest(counter=i), self.assertRaises(ValueError):
                validate_bypass(dict(self.row, isolation=changed), "sprites", 104)
        for k in self.row["sheets"]:
            with self.subTest(counter=k), self.assertRaises(ValueError):
                validate_bypass(dict(self.row, sheets={**self.row["sheets"], k: 1}), "sprites", 104)

    def test_hidden_work(self):
        self.row.update(exclusive_names=["main._animate_staff", "main._tick_live_service",
                                        "illustrated_cafe.update_motion", "asset_cafe._present_people",
                                        "asset_cafe.character", "asset_cafe._paint_native_character"],
                        exclusive_us=[[0]*6])
        validate_bypass(self.row, "sprites", 104)
        for i in range(6):
            self.row["exclusive_us"][0][i] = 1
            with self.subTest(scope=i), self.assertRaises(ValueError):
                validate_bypass(self.row, "sprites", 104)
            self.row["exclusive_us"][0][i] = 0

    def test_no_isolation_acceptance(self):
        for row in (self.row, {"supervision": {"source": "x/isolate-plain-a"}}):
            with self.assertRaisesRegex(ValueError, "Isolation"):
                metrics(row)

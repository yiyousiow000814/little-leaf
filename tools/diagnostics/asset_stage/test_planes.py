"""Run alongside the renderer fault controls. No reference approval implied."""
import unittest

from verify_frames import check_planes, WALL_PACK, CLOTHING_PACK, RIBBONS


class PlaneReceipts(unittest.TestCase):
    def test_require_live_families(self):
        calls = {"ring": 4, "apron-1-front": 7, "shirt-0-front-739c7f": 2, "register-1-idle": 1,
                 "case-front-stowed": 3, "strap-front": 3}
        assets = {"cafe_planes.bin": CLOTHING_PACK, "steam.bin": RIBBONS}
        row = {"sprites": [75, 6, 6, calls], "supervision": {"assets": assets}}
        check_planes(row)
        for missing in calls:
            partial = {k: v for k, v in calls.items() if k != missing}
            with self.assertRaises(ValueError):
                check_planes(dict(row, sprites=[75, 5, 5, partial]))
        for bad in ([0, 0, 0, {}], [67, 6, 6, calls], [75, 6, 8568, calls]):
            with self.assertRaises(ValueError):
                check_planes(dict(row, sprites=bad))
        assets["cafe_planes.bin"] = WALL_PACK
        with self.assertRaises(ValueError):
            check_planes(row)
        row["sprites"] = [0, 0, 0, {}]
        check_planes(row)
        for name in assets:
            with self.subTest(name=name), self.assertRaises(ValueError):
                check_planes(dict(row, supervision={"assets": dict(assets, **{name: "0"*64})}))


if __name__ == "__main__":
    unittest.main()

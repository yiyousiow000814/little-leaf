"""Run alongside the renderer fault controls. No reference approval implied."""
import unittest

from verify_frames import check_planes, WALL_PACK, CLOTHING_PACK, RIBBONS


class PlaneReceipts(unittest.TestCase):
    def test_require_live_families(self):
        calls = {"ring": 4, "apron-1-front": 7, "shirt-0-front-739c7f": 2, "register-1-idle": 1}
        assets = {"cafe_planes.bin": CLOTHING_PACK, "steam.bin": RIBBONS}
        row = {"sprites": [67, 4, 4, calls], "supervision": {"assets": assets}}
        check_planes(row)
        for missing in calls:
            partial = {k: v for k, v in calls.items() if k != missing}
            with self.assertRaises(ValueError):
                check_planes(dict(row, sprites=[67, 3, 3, partial]))
        for bad in ([0, 0, 0, {}], [66, 4, 4, calls], [67, 4, 8568, calls]):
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

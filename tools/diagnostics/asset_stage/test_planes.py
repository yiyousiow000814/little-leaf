"""Run alongside the renderer fault controls. No reference approval implied."""
import unittest

from verify_frames import check_persistent, check_cast, check_planes, WALL_PACK, CLOTHING_PACK, RIBBONS


class PlaneReceipts(unittest.TestCase):
    def test_persistent_witness(self):
        stats = [True, 28, 211, 440, 8179, 297912, 85428, 1398, 0]
        row = {"switches": ["persistent", "cast", "planes"], "persistent": stats}
        check_persistent(row)
        for index, value in enumerate([False, 0, -1, 0, 0, 1, 0, -1, -1]):
            invalid = stats.copy()
            invalid[index] = value
            with self.assertRaises(ValueError):
                check_persistent(dict(row, persistent=invalid))
        for bad in (["persistent"], ["cast", "planes"]):
            with self.assertRaises(ValueError):
                check_persistent(dict(row, switches=bad))

    def test_cast_and_layer_witnesses(self):
        stats = [240, 3, 2, 10, {"paying": 3}, 1000, 18, 150]
        samples = {str(i): [[200, 1, False, [0, 1, 1, 0, 0, 0], [543]]]
                   for i in (0, 74, 149)}
        row = {"switches": ["watch", "cast", "planes"], "cast": stats,
               "layer_samples": samples}
        check_cast(row)
        for key, bad in ((0, 0), (1, 2), (3, 0), (4, {"paying": -1}), (5, 0), (7, 149)):
            values = stats.copy()
            values[key] = bad
            with self.assertRaises(ValueError):
                check_cast(dict(row, cast=values))
        for bad in ({}, dict(samples, **{"74": []}), dict(samples, **{"0": [[2, 1, True, [], []]]})):
            with self.assertRaises(ValueError):
                check_cast(dict(row, layer_samples=bad))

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

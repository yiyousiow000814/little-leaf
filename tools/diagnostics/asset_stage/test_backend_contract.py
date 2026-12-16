"""Negative controls for the three live WM/WLM configurations."""
import copy
import unittest

from backend_contract import GAME, MODES, RIBBONS, SLOTS, WALL_PACK, bind, coverage


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.mode = "watch_" + MODES[2] + "WM"
        spec = SLOTS["WM"]
        self.source = GAME + "/" + "a" * 64
        self.pins = dict(source=self.source, runs={"control": "b" * 32})
        self.row = dict(
            engine=dict(hash="7d41c59c457bd5a245092b4e7eb2d833e3b3f8c3"),
            adapter=spec["adapter"], actors=spec["actors"], camera_digest=spec["camera"],
            renderer="gl_compatibility", driver="opengl3", display="Windows",
            supervision=dict(source=self.source, run_id="b"*32, scenario=self.mode,
                             assets={"cafe_planes.bin": WALL_PACK, "steam.bin": RIBBONS}),
            switches=self.mode.split("_")[:-1], backend=[True]*3, live_frames=150,
            bundled=[True, 1, 1, 1, 0, 1, 0, 1, 1, 1, 1],
            packets=[True, 1, 1, 1, 0, 0, 1, 1],
            compiled=[True, 1, 1, 1, 100, 1, 30], persistent=[True, 1, 0, 1, 1, 1, 1, 0, 0],
            sprites=[0, 0, 0, {}], decoded_bytes=0, cast=[150, 0, 0, 1, {}, 1, 1, 150],
            planes=[84, 0, 1, True, 150],
            layer_samples={k: [[*identity, [1, 0]*3, [1]] for identity in ids]
                           for k, ids in spec["slots"].items()})

    def test_positive(self):
        self.assertEqual(bind(self.row, self.mode, self.pins, "control")["known"], 1098)

    def test_substitution(self):
        for key, value in [
            ("bundled", [True, 0, 1, 1, 0, 1, 0, 1, 1, 1, 1]),
            ("bundled", [False] + [1]*10), ("bundled", [True] + [1]*9),
            ("bundled", [True] + [1]*9 + [0]), ("bundled", [True] + [1]*9 + [True]),
            ("bundled", [True] + [1]*6 + [0, 1, 1, 1]),
            ("packets", [True, 1, 1, 1, 0, 0, 0, 1]), ("packets", [True, 1, 0, 0, 0, 0, 0, 0]), ("packets", [True, 1, 1, 1, 4, 2, 1, 1]),
            ("driver", "dummy"), ("renderer", "other"), ("backend", [True, True, False]),
            ("live_frames", 149), ("actors", 26), ("camera_digest", []),
            ("switches", ["watch", "planes"]), ("sprites", [75, 1, 1, {"apron": 1}]),
            ("cast", [150, 1, 0, 1, {"other": 1}, 1, 1, 150]),
            ("cast", [150, 0, 0, 1, {}, 1, 1, 149]), ("decoded_bytes", 1),
            ("compiled", [True, 0, 0, 0, 0, 0, 0]), ("planes", [84, 1, 1, True, 150]),
            ("supervision.source", GAME + "/" + "f"*64), ("supervision.run_id", "c"*32),
            ("supervision.assets", {}), ("supervision.scenario", "watch_planes_WM")
        ]:
            row = copy.deepcopy(self.row)
            path = key.split(".")
            (row[path[0]] if len(path) > 1 else row)[path[-1]] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                bind(row, self.mode, self.pins, "control")

    def test_unknown_missing_extra(self):
        first = self.row["layer_samples"]["0"]
        first[0][3][0] = 2
        first.pop()
        first.append([9999, 999, True, [1]*6, [1]])
        self.assertEqual(coverage(self.row, SLOTS["WM"]["slots"]),
                         dict(known=1091, unknown=1, missing=6, unexpected_slots=1))
        with self.assertRaises(ValueError):
            bind(self.row, self.mode, self.pins, "control")


if __name__ == "__main__":
    unittest.main()

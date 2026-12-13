"""Mutation checks. Synthetic limits never admit a real game capture."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest

from geometry_budget import enforce, metrics


class Budget(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "budget.json"
        fixture = {"scenario": "sheets_native_planes_WM", "assets": {"traffic.bin": "sample"}}
        self.row = {"supervision": fixture, "camera_digest": [396, "trace"], "adapter": "gpu",
                    "live_frames": 150, "frame_dispatch_us": 120000,
                    "data": [[8000, 0, 0, 0, 0, 425, 5000] for _ in range(150)],
                    "sheets": {"stations": {"stove": 450, "sink": 150, "beverage": 150}, "poses": 0, "pose_layers": 0, "binds": 200, "builds": 160, "sorts": 1,
                               "actors": 7800, "traffic": 9600, "items": 9000, "rings": 3300,
                               "legacy": {"item/table/item": 50}, "fallbacks": {"item/table/item": 50},
                               "world_shape_builds": 2}}
        raw = json.dumps(dict(fixture, review="accepted", camera=self.row["camera_digest"],
                              adapter="gpu", reference="witness", limits=metrics(self.row))).encode()
        self.path.write_bytes(raw)
        self.digest = sha256(raw).hexdigest()

    def check(self, row):
        enforce(row, self.path, self.digest, "witness")

    def test_migrated_effect_cannot_be_whitelisted(self):
        for table in ("legacy", "fallbacks"):
            for key in ("stove/unknown-steam", "item/beverage/item", "item/sink/item", "rig/impatient", "rig/dry/paper/1",
                        "head/view/0/blocked/true", "head/view/3/blocked/true", 'rig/["head", 1]'):
                row = deepcopy(self.row)
                row["sheets"]["stations"] = {}
                row["sheets"][table][key] = 1
                with self.subTest(table=table, key=key), self.assertRaises(ValueError):
                    metrics(row)

    def test_mutations(self):
        self.check(self.row)
        for key, value in (("actors", 7799), ("items", 8999), ("traffic", 0), ("rings", True),
                           ("legacy", {"item/chair/item": 1}), ("fallbacks", {"item/table/item": 51}),
                           ("stations", {}), ("stations", {"stove": 449}), ("legacy", {"item/stove/item": 1}), ("world_shape_builds", 3)):
            row = deepcopy(self.row)
            row["sheets"][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.check(row)
        for index, value in ((5, 426), (6, 5001), (6, float("nan")), (0, 15000)):
            row = deepcopy(self.row)
            for frame in row["data"][-2:]:
                frame[index] = value
            with self.assertRaises(ValueError):
                self.check(row)
        for key, value in (("frame_dispatch_us", 120001), ("live_frames", 149), ("camera_digest", [])):
            with self.assertRaises(ValueError):
                self.check(dict(self.row, **{key: value}))
        self.path.write_bytes(self.path.read_bytes() + b" ")
        with self.assertRaises(ValueError):
            self.check(self.row)


if __name__ == "__main__":
    unittest.main()

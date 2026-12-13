import unittest

from tools.geometry_qa.master import station_contract
from tools.geometry_qa.offline import validate_turns


class ProductionReferences(unittest.TestCase):
    def test_register_does_not_inherit_previous_kitchen_height(self):
        box = dict(center_local=[0, 0], size_local=[39/34]*2, presentation_height=[0, 20])
        row = dict(kind="register", turn=0, boxes=[box])
        with self.assertRaisesRegex(ValueError, "GEO06 register"):
            station_contract({"station_boxes": [row]})
        box.update(presentation_height=[0, 26], top_corners=[[0, -45.5], [39, -26], [0, -6.5], [-38, -26]])
        with self.assertRaisesRegex(ValueError, "GEO02 register"):
            station_contract({"station_boxes": [row]})
        box["top_corners"][-1][0] = -39
        with self.assertRaisesRegex(ValueError, "Missing station"):
            station_contract({"station_boxes": [row]})

    def test_rotation_preserves_anchor_and_part_ownership(self):
        rects = [[0, -1, 1, 2], [0, 0, 2, 1], [0, 0, 1, 2], [-1, 0, 2, 1]]
        turns = [[dict(bounds=r, turn=i, art="module", anchor=[0, 0])] for i, r in enumerate(rects)]
        validate_turns(turns)
        turns[2][0]["bounds"] = rects[0]
        with self.assertRaisesRegex(ValueError, "rotate"):
            validate_turns(turns)
        turns[2].append(turns[2][0])
        with self.assertRaisesRegex(ValueError, "Overlapping"):
            validate_turns(turns)

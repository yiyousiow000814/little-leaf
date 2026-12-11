"""Independent controls for the scoped live-model spatial evidence adapter."""
import unittest

from tools.geometry_qa.spatial_runtime import (
    CAPTURE_KIND,
    CLEARANCE_CONSTRAINTS,
    DINING,
    DIRECTION_CONSTRAINTS,
    SEAT_CELLS,
    compare_spatial,
)


REVISION = "a" * 40
NORTH_DETOUR = [[2, 2], [2, 1], [3, 1], [4, 1], [5, 1], [6, 1], [7, 1], [7, 2]]
SOUTH_DOOR = [[2, 2], [2, 3], [3, 3], [4, 3], [5, 3], [6, 3], [7, 3], [7, 2]]


def control_receipt():
    starter = [[x, z] for x in range(12) for z in range(9)]
    finishes = [f"{x},{z}" for x, z in starter]
    front = [[x, z] for x in range(3) for z in range(9, 12)]
    dining = {}
    for kind, seat in DINING.items():
        for number, (x, z) in enumerate(SEAT_CELLS):
            parts = [["table", 4, 4, number], [seat, x, z, number]]
            row = {"preview": parts, "owned_clear": True}
            if kind != "table_set_legacy_bench":
                row.update(placed=True, installed=parts)
            dining[f"{kind}/{number}"] = row
    return {
        "capture_kind": CAPTURE_KIND,
        "source_revision": REVISION,
        "godot": "4.6.3.stable.official",
        "floor": {
            "initial_owned": starter,
            "expanded_owned": starter + front,
            "initial_finishes": finishes,
            "expanded_finishes": finishes.copy(),
            "buy_front": True,
        },
        "dining": dining,
        "clearance": {name: expected for name, (_, _, expected) in CLEARANCE_CONSTRAINTS.items()},
        "door": {
            "apertures": [["door", 0, 5, 0, 6, 0, 97, 1.0]],
            "entrances": [[0, 5, -1, 5]],
            **{name: expected for name, (_, expected) in DIRECTION_CONSTRAINTS.items()},
        },
        "routes": {
            "detour": NORTH_DETOUR.copy(),
            "blocked_target": [],
            "rug_target": NORTH_DETOUR[:6] + [[6, 2]],
            "outside_target": [],
            "closed_partition": [],
            "open_partition": SOUTH_DOOR.copy(),
        },
    }


def compare(receipt):
    return {row.case: row for row in compare_spatial(receipt, expected_source_revision=REVISION)}


class SpatialRuntimeTests(unittest.TestCase):
    def test_complete_control_passes_and_records_scope(self):
        observed = compare(control_receipt())
        self.assertEqual(len(observed), 101)
        self.assertEqual({row.status for row in observed.values()}, {"PASS"})
        self.assertEqual(observed["door/apertures"].asset_id, "opening:door")
        self.assertEqual(observed["routes/open_partition"].expected["shortest_steps"], 7)

    def test_valid_equal_length_route_is_accepted_independently_of_tie_order(self):
        receipt = control_receipt()
        receipt["routes"]["detour"] = SOUTH_DOOR
        self.assertEqual(compare(receipt)["routes/detour"].status, "PASS")

    def test_detects_wrong_footprint_and_duplicate_cell(self):
        receipt = control_receipt()
        actual = receipt["floor"]["initial_owned"]
        actual[0] = actual[1]
        receipt["dining"]["table_set/0"]["preview"] = [["table", 4, 4, 0], ["chair", 4, 3, 0]]
        observed = compare(receipt)
        self.assertEqual(observed["floor/initial_owned"].status, "FAIL")
        self.assertEqual(observed["dining/table_set/0/preview"].status, "FAIL")
        self.assertEqual(observed["floor/expanded_owned"].status, "PASS")

    def test_detects_sweep_tunneling_and_padding_that_rejects_clearance(self):
        receipt = control_receipt()
        receipt["door"]["wall_cross"] = False
        receipt["clearance"]["plant_body_clear"] = False
        receipt["door"]["apertures"][0][-1] = .75
        observed = compare(receipt)
        for case in ("door/wall_cross", "clearance/plant_body_clear", "door/apertures"):
            self.assertEqual(observed[case].status, "FAIL")
        self.assertEqual(observed["door/door_cross"].status, "PASS")

    def test_detects_noncardinal_or_illegal_route_with_correct_endpoints(self):
        receipt = control_receipt()
        receipt["routes"]["open_partition"] = NORTH_DETOUR
        receipt["routes"]["detour"] = [[2, 2], [7, 2]]
        receipt["routes"]["closed_partition"] = SOUTH_DOOR
        observed = compare(receipt)
        for case in ("routes/open_partition", "routes/detour", "routes/closed_partition"):
            self.assertEqual(observed[case].status, "FAIL")

    def test_missing_malformed_and_mismatched_evidence_stay_unknown(self):
        receipt = control_receipt()
        receipt["routes"]["detour"] = [[True, 2]]
        del receipt["dining"]["table_set/0"]["preview"]
        self.assertEqual(compare(receipt)["routes/detour"].status, "UNKNOWN")
        self.assertEqual(compare(receipt)["dining/table_set/0/preview"].status, "UNKNOWN")
        receipt["source_revision"] = "b" * 40
        self.assertEqual({row.status for row in compare(receipt).values()}, {"UNKNOWN"})


if __name__ == "__main__":
    unittest.main()

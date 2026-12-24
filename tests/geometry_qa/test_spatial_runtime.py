"""Independent controls for the scoped live-model spatial evidence adapter."""
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.geometry_qa.coverage_policy import coverage_contract
from tools.geometry_qa.native import ASSEMBLY_MUTATIONS, SPATIAL_MUTATIONS, verify_spatial_fault
from tools.geometry_qa.registry import Asset, DINING as DINING_SOURCE, MODEL, OPENINGS
from tools.geometry_qa.report import build_report
from tools.geometry_qa.runtime_evidence import spatial_results

from tools.geometry_qa.spatial_runtime import (
    CAPTURE_KIND,
    CLEARANCE_CONSTRAINTS,
    DINING,
    DIRECTION_CONSTRAINTS,
    SEAT_CELLS,
    SINGLE_TILES,
    tile_reference,
    compare_spatial,
)


REVISION = "a" * 40
NORTH_DETOUR = [[2, 2], [2, 1], [3, 1], [4, 1], [5, 1], [6, 1], [7, 2]]
SOUTH_DOOR = [[2, 2], [2, 3], [3, 3], [4, 3], [5, 3], [6, 3], [7, 2]]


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
        "singles": {f"{kind}/{turn}": tile_reference(kind, turn)
                    for kind in SINGLE_TILES for turn in range(4)},
        "clearance": {
            **{name: expected for name, (_, _, expected) in CLEARANCE_CONSTRAINTS.items()},
            "dining_occupied_seat": False, "dining_free_seat": True,
        },
        "door": {
            "apertures": [["door", 0, 5, 0, 6, 0, 120, 1.0]],
            "entrances": [[0, 5, -1, 5]],
            **{name: expected for name, (_, expected) in DIRECTION_CONSTRAINTS.items()},
        },
        "routes": {
            "surface": "warm_oak",
            "detour": NORTH_DETOUR.copy(),
            "blocked_target": [],
            "floor_target": NORTH_DETOUR[:5] + [[6, 2]],
            "outside_target": [],
            "closed_partition": [],
            "open_partition": SOUTH_DOOR.copy(),
        },
    }


def compare(receipt):
    return {row.case: row for row in compare_spatial(receipt, expected_source_revision=REVISION)}


class SpatialRuntimeTests(unittest.TestCase):
    def test_only_spatial_cases_with_corresponding_mutation_evidence_qualify(self):
        assets = [Asset(f"dining:{kind}", "dining", DINING_SOURCE) for kind in DINING]
        assets.extend([Asset("furniture:plant", "furniture", MODEL), Asset("opening:door", "opening", OPENINGS),
                       Asset("dining:future", "dining", DINING_SOURCE)])
        receipt = control_receipt()
        spatial = [{"id": m.id, "evidence": "spatial", "status": "PASS"} for m in SPATIAL_MUTATIONS]
        owned = [{"id": m.id, "evidence": "owned", "status": "PASS", "control_evidence": "assembly"}
                 for m in ASSEMBLY_MUTATIONS if m.rule == "GEO15"]

        def statuses(faults):
            with TemporaryDirectory() as folder:
                path = Path(folder) / "spatial.json"
                path.write_text(json.dumps(receipt))
                rows = [row for row in spatial_results(path, REVISION, faults=faults)
                        if row.asset_id in {asset.id for asset in assets}]
            report = build_report(REVISION, assets, rows, contract=coverage_contract(assets))
            return {(r["asset_id"], r["rule"]): r["status"] for r in report["matrix"]}

        def passing(faults):
            return {key for key, status in statuses(faults).items() if status == "PASS"}

        footprints = {(f"dining:{kind}", "GEO16") for kind in DINING}
        collisions = {("furniture:plant", "GEO18"), ("opening:door", "GEO18")}
        footprints.add(("furniture:plant", "GEO16"))
        seat = ("dining:table_set", "GEO18")
        footprints.add(seat)  # Bound to the dining rotation, not the plant or wall fault.
        self.assertEqual(passing([]), set())
        self.assertEqual(passing(spatial + owned), footprints | collisions)
        oak = {"id": "reversed painter order", "status": "PASS"}
        self.assertEqual(passing(spatial + owned + [oak]), footprints | collisions)
        self.assertEqual(passing(spatial[1:3]), collisions)
        self.assertEqual(statuses(spatial[1:])[seat], "UNKNOWN")
        for name, expected in (("dining_occupied_seat", False), ("dining_free_seat", True)):
            with self.subTest(name=name):
                del receipt["clearance"][name]
                self.assertEqual(statuses(spatial)[seat], "UNKNOWN")
                receipt["clearance"][name] = int(expected)
                self.assertEqual(statuses(spatial)[seat], "UNKNOWN")
                receipt["clearance"][name] = not expected
                self.assertEqual(statuses(spatial)[seat], "FAIL")
                receipt["clearance"][name] = expected
        self.assertEqual(passing(spatial[:1] + spatial[3:] + owned[:1]), footprints - {("dining:table_set_legacy_bench", "GEO16")})
        unbound = [dict(fault, control_evidence="") for fault in owned]
        self.assertEqual(passing(spatial[:1] + spatial[3:] + unbound), footprints - {("dining:table_set_legacy_bench", "GEO16")})
        del receipt["dining"]["table_set_retro/1"]["installed"]
        del receipt["clearance"]["plant_body_corner_clear"]
        receipt["door"]["door_cross"] = True
        self.assertEqual(passing(spatial + owned), footprints - {("dining:table_set_retro", "GEO16")})
        receipt["source_revision"] = "b" * 40
        self.assertEqual(passing(spatial + owned), set())
        receipt = control_receipt()
        assets[:] = [Asset("dining:table_set", "dining", "other.gd")]
        self.assertEqual(statuses(spatial)[seat], "UNKNOWN")
        assets[:] = [Asset("floor:warm_oak", "floor", MODEL)]
        self.assertEqual(passing(spatial[:-1]), set())
        self.assertEqual(passing(spatial[-1:]), {("floor:warm_oak", "GEO20")})
        del receipt["routes"]["surface"]
        self.assertEqual(passing(spatial), set())
        spatial = spatial[:-1]
        assets[:] = [Asset("furniture:lamp", "furniture", MODEL)]
        self.assertEqual(passing(spatial[:-1]), {("furniture:lamp", "GEO16")})
        self.assertEqual(passing(spatial[-1:]), {("furniture:lamp", "GEO18")})
        del receipt["singles"]["lamp/3"]["guest"]
        self.assertEqual(passing(spatial[-1:]), set())

    def test_exact_mutant_effects_with_unchanged_controls(self):
        original = control_receipt()
        baseline = compare(original)
        control = {(r.rule, r.case) for r in baseline.values()}
        rotation, wall, body, shift, lamp, route = SPATIAL_MUTATIONS
        illegal = deepcopy(original)
        illegal["routes"].update(closed_partition=NORTH_DETOUR, open_partition=NORTH_DETOUR)
        rotated = deepcopy(original)
        for key, row in rotated["dining"].items():
            turn = int(key[-1])
            x, z = [(3, 4), (4, 3), (5, 4), (4, 5)][turn]
            for field in ("preview", "installed"):
                if field in row:
                    row[field][1][1:3] = [x, z]
        rotated["clearance"].update(dining_unowned_seat=True, dining_occupied_seat=True)
        tunnel = deepcopy(original)
        tunnel["door"].update(wall_cross=False, wall_cross_reverse=False, door_diagonal_into_jamb=False)
        inflated = deepcopy(original)
        inflated["clearance"].update(plant_body_clear=False, plant_body_corner_clear=False)
        blocked = deepcopy(original)
        blocked["clearance"]["lamp_body_overlap"] = True
        for turn in range(4):
            for actor in ("staff", "guest"):
                blocked["singles"][f"lamp/{turn}"][actor] = [True] * 7
        shifted = deepcopy(original)
        for key, row in inflated["singles"].items():
            shifted["singles"][key]["preview"][0][1] += 1
            row.update(staff=[False] * 7, guest=[False] * 7)
        for mutation, data, count in ((rotation, rotated, 38), (wall, tunnel, 3),
                                      (body, inflated, 66), (shift, shifted, 32), (lamp, blocked, 9),
                                      (route, illegal, 2)):
            rows = tuple(compare(data).values())
            self.assertEqual(verify_spatial_fault(mutation, control, rows), count)
            for broken in (rows[1:], rows + rows[:1], tuple(
                    baseline[r.case] if r.case != mutation.case else r for r in rows)):
                with self.assertRaisesRegex(ValueError, "across spatial cases"):
                    verify_spatial_fault(mutation, control, broken)
        for name in ("dining_occupied_seat", "dining_free_seat"):
            broken = deepcopy(rotated)
            broken["clearance"][name] = False
            with self.assertRaisesRegex(ValueError, "across spatial cases"):
                verify_spatial_fault(rotation, control, tuple(compare(broken).values()))
        rotated["dining"]["table_set/0"]["preview"][1][1] = 42
        with self.assertRaisesRegex(ValueError, "expected a quarter turn"):
            verify_spatial_fault(rotation, control, tuple(compare(rotated).values()))

    def test_single_tile_controls_do_not_promote_malformed_or_future_assets(self):
        receipt = control_receipt()
        row = receipt["singles"]["lamp/2"]
        row["staff"][0] = True
        row["guest"][0] = 1
        row["free"][4] = True
        del row["preview"]
        observed = compare(receipt)
        for field, status in (("staff", "FAIL"), ("guest", "UNKNOWN"), ("free", "FAIL"),
                              ("preview", "UNKNOWN"), ("lookup", "PASS")):
            self.assertEqual(observed[f"tile/lamp/2/{field}"].status, status)
        for asset in (Asset("furniture:future", "furniture", MODEL),
                      Asset("furniture:lamp", "furniture", "other.gd"),
                      Asset("furniture:lamp", "furniture", MODEL, registered=False)):
            self.assertFalse(coverage_contract([asset]).required_cases)

    def test_stove_and_sink_reserve_rotated_posts_without_a_second_body(self):
        receipt = control_receipt()
        for kind in ("stove", "sink"):
            for turn, index in enumerate((7, 3, 1, 5)):
                with self.subTest(kind=kind, turn=turn):
                    name = f"{kind}/{turn}"
                    row = receipt["singles"][name]
                    self.assertEqual({i for i, free in enumerate(row["free"]) if not free}, {4, index})
                    self.assertEqual(row["lookup"][index], "")
                    self.assertEqual(row["edge"], turn != 0)
                    self.assertEqual(row["staff"], receipt["singles"][f"beverage/{turn}"]["staff"])
                    self.assertEqual(row["guest"], receipt["singles"][f"beverage/{turn}"]["guest"])
                    dropped = deepcopy(receipt)
                    dropped["singles"][name]["free"][index] = True
                    self.assertEqual(compare(dropped)[f"tile/{name}/free"].status, "FAIL")
            outside = deepcopy(receipt)
            outside["singles"][f"{kind}/0"]["edge"] = True
            self.assertEqual(compare(outside)[f"tile/{kind}/0/edge"].status, "FAIL")

    def test_complete_control_passes_and_records_scope(self):
        observed = compare(control_receipt())
        self.assertEqual(len(observed), 390)
        self.assertEqual({row.status for row in observed.values()}, {"PASS"})
        self.assertEqual(observed["door/apertures"].asset_id, "opening:door")
        self.assertEqual(observed["routes/open_partition"].expected["shortest_cost"], 64)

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

    def test_detects_illegal_route_with_correct_endpoints(self):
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

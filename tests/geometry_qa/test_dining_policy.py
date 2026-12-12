"""Dining module qualification needs complete, fault-sensitive production captures."""
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.geometry_qa.assembly_runtime import CAPTURE_KIND, DINING_SOURCE
from tools.geometry_qa.coverage_policy import coverage_contract
from tools.geometry_qa.native import ASSEMBLY_MUTATIONS, MutationCheck, verify_dining_fault
from tools.geometry_qa.registry import Asset
from tools.geometry_qa.report import build_report
from tools.geometry_qa.runtime_evidence import assembly_results


REVISION = "b" * 40
PRODUCTS = {"table_set": "oak_single", "table_set_cottage": "cottage_single",
            "table_set_retro": "retro_single", "table_set_refined": "refined_single",
            "table_set_legacy_bench": "legacy_bench"}
ASSETS = [Asset("dining:" + kind, "dining", DINING_SOURCE) for kind in PRODUCTS]
FAULTS = [{"id": fault.id, "status": "PASS", "evidence": "replayed fault"}
          for fault in ASSEMBLY_MUTATIONS if fault.rule == "GEO15"]


def witness(kind, turn):
    variant = PRODUCTS[kind]
    seat = "bench" if variant == "legacy_bench" else "chair"
    x, z = [(6, 5), (5, 4), (6, 3), (7, 4)][turn]
    mx, mz = [(2, 6), (3, 5), (4, 6), (3, 7)][turn]
    end = (turn + 1) % 4
    def part(label, x, z, rot, identity):
        return dict(kind=label, x=x, z=z, rot=rot, dining_variant=variant, id=identity)
    moved = [part("table", 3, 6, end, 43), part(seat, mx, mz, end, 17)]
    outside = ["offset_0_2", "offset_-2_0", "offset_0_-2", "offset_2_0"][turn]
    return {
        "kind": kind, "turn": turn, "accepted": True,
        "parts": [part("table", 6, 4, turn, -100), part(seat, x, z, turn, -101)],
        "connection": {
            "moved": [moved, deepcopy(moved)],
            "links": [dict(id=43, table_id=43, seat_id=17, rot=turn, variant=variant)],
            "checks": {"connected": True, "stale_turn": False, "wrong_kind": False, "missing": False,
                       "wrong_guest": False, "offset_0_0": False, "offset_1_1": False, outside: False},
        },
    }


class DiningPolicyTests(unittest.TestCase):
    def setUp(self):
        self.capture = {"capture_kind": CAPTURE_KIND, "source_revision": REVISION,
                        "godot": "synthetic", "dining": [witness(k, t) for k in PRODUCTS for t in range(4)]}

    def results(self, faults=FAULTS):
        with TemporaryDirectory() as scratch:
            path = Path(scratch) / "assembly.json"
            path.write_text(json.dumps(self.capture))
            rows = [row for row in assembly_results(path, REVISION, faults) if row.rule == "GEO15" and row.asset_id.startswith("dining:")]
        assets = ASSETS + [Asset("dining:future", "dining", DINING_SOURCE)]
        report = build_report(REVISION, assets, rows, contract=coverage_contract(assets))
        return report["rule_coverage"]["GEO15"]

    def test_only_reviewed_products_with_both_faults_close(self):
        self.assertEqual(self.results(), {"PASS": 5, "UNKNOWN": 1, "NOT APPLICABLE": 0, "FAIL": 0})
        self.assertEqual(self.results(FAULTS[1:])["UNKNOWN"], 6)
        self.assertEqual(self.results(FAULTS[:1])["UNKNOWN"], 6)
        self.capture["source_revision"] = "a" * 40
        self.assertEqual(self.results()["UNKNOWN"], 6)

    def test_missing_duplicate_or_broken_bindings(self):
        rows = self.capture["dining"]
        rows[0]["connection"]["checks"]["stale_turn"] = True
        rows[4]["connection"]["moved"][1][1]["id"] = 43
        rows[9]["connection"]["links"][0]["rot"] = 0
        rows[14]["connection"]["checks"].pop("wrong_guest")
        rows.append(deepcopy(rows[-1]))
        self.assertEqual(self.results(), {"PASS": 0, "UNKNOWN": 3, "NOT APPLICABLE": 0, "FAIL": 3})

    def test_mutant_cannot_pass_by_breaking_only_the_first_witness(self):
        control = {("GEO15", f"dining/{kind}/{turn}/{part}") for kind in PRODUCTS
                   for turn in range(4) for part in ("members", "reconnect", "binding")}
        for mutation in ASSEMBLY_MUTATIONS:
            if mutation.rule == "GEO15":
                observed = [MutationCheck(rule, case, case != mutation.case, {}, {}) for rule, case in control]
                with self.assertRaisesRegex(ValueError, "across dining variants"):
                    verify_dining_fault(mutation, control, observed)

"""Fast independent oracles for the offline economy review."""
from copy import deepcopy
from fractions import Fraction
import json
import unittest

from tools.qualification.economy import (
    POLICIES, audit, audit_sales, prices, quote, references, replay,
)
from tools.qualification.economy_progression import Goal, Progress, validate
from tools.qualification.economy_report import returns


def fixture():
    return dict(start=0, capital=0, layout="debt",
                duty=dict(chef=1, waiter=1, cleaner=1, cashier=1),
                orders={"7": 10}, payments=[[1606, 7, 200]],
                samples=[[0, 0, 0, 50, 0, 7, 0], [0, 0, 0, 100, 0, 7, 0],
                         [1, 200, 150, 0, 50, 7, 1]])


class Economy(unittest.TestCase):
    def test_investment_boundary_survives_interrupted_write(self):
        from hashlib import sha256
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from tools.qualification.economy_replay import latest_boundary
        with TemporaryDirectory() as temp:
            root = Path(temp)
            for seq, tick in [(10, 600), (11, 601)]:
                body = json.dumps(dict(seed=540, sequence=seq, tick=tick)).encode()
                data = sha256(body).hexdigest().encode()+b" "+body+b"\r\n"
                slot = root/f"investment-{seq%2}.slot"
                slot.write_bytes(data+b"stale tail")
            self.assertEqual(latest_boundary(root, 540)["tick"], 601)
            self.assertIsNone(latest_boundary(root, 123))
            slot.write_bytes(data[:-8])
            self.assertEqual(latest_boundary(root, 540)["tick"], 600)

    def test_route_replay_rejects_false_success(self):
        from tools.qualification.economy_replay import compare, result
        done = 'INVEST {"ms":1}\n'
        failure = ("ERROR: FATAL: Index p_index = 1 is out of bounds (count = 1).\n"
                   "at: operator[] (./core/templates/local_vector.h:206)\n"
                   "[0] _work_route_length (res://scripts/main.gd:1130)")
        with self.assertRaisesRegex(ValueError, "LocalVector"):
            result(done+failure, 0)
        for log, code in (("",0), (done,1), (done*2,0), (done+"SCRIPT ERROR:",0)):
            with self.assertRaises(ValueError):
                result(log, code)
        trace = [{"tick":0}, {"tick":600,"route":5}]
        with self.assertRaisesRegex(ValueError, "tick 600"):
            compare(trace, [trace[0], dict(trace[1], route=6)])
        with self.assertRaises(ValueError):
            compare(trace, trace[:1])

    def test_basic_catalog_and_investment_faults(self):
        from pathlib import Path
        from tools.qualification.economy_basic import validate_catalog, verify_path
        folder = Path(__file__).parents[1]/"fixtures"
        config = json.loads((folder/"economy-basic.json").read_text())
        live = dict.fromkeys(config["catalog"], 1)
        validate_catalog(config,600,live)
        for k,v in (("sink",350),("stove",149),("table_set",0),("beverage",200)):
            damaged = deepcopy(config)
            damaged["catalog"][k] = v
            with self.assertRaises(ValueError):
                validate_catalog(damaged,600,live)
        row = dict(plan="plant,resell", seat=300, buffer=500, payments=[[1,200]],
                   events=[[0,"plant",300,900],[0,"resell",-150,1050]],
                   samples=[[0,0,0,0,0,1050,0],[1,1,200,50,0,1200,5]])
        self.assertEqual(verify_path(row,config)["net"],150)
        self.assertEqual(verify_path(dict(row,timeline=[[600,1,200]]),config)["xp"],5)
        for timeline in ([], [[601,1,200]], [[1,2,200]], [[1,True,200]], [[0,1,200]]):
            with self.assertRaises(ValueError):
                verify_path(dict(row,timeline=timeline),config)
        with self.assertRaises(ValueError):
            verify_path(dict(row,events=[[False,"plant",300,900],row["events"][1]]),config)
        for change in (dict(payments=[[1,200]]*2),dict(buffer=901),dict(plan="plant,resell,resell",
                       events=row["events"]+[[1,"resell",-150,1350]])):
            with self.assertRaises(ValueError):
                verify_path(dict(row,**change),config)
        for index in range(7):
            fault = deepcopy(row)
            fault["samples"][1][index] += 1
            with self.assertRaises(ValueError):
                verify_path(fault,config)

    def test_candidate_receipts(self):
        from tools.qualification.economy_retail import verify_pair
        row = dict(fixture(), seed=0, revision="test", catalog=[], parcels=[], xp=5)
        plan = dict(fees=0, capex=0, horizons={3: dict(cash=50, debt=0, xp=5)})
        verify_pair(row, row, plan, [])
        for change in (dict(xp=10), dict(seed=1), dict(catalog=[1]),
                       dict(payments=[[1607, 7, 200]]), dict(revision="other")):
            with self.assertRaises(ValueError):
                verify_pair(row, dict(row, **change), plan, [])
        with self.assertRaises(ValueError):
            verify_pair(row, row, dict(plan, fees=1), [])

    def test_merchandise_grid(self):
        from tools.qualification.economy_rounding import neighbors, retail, Window
        for n, expected in [(794, 800), (992, 1000), (2347, 2300), (18276, 18500),
                            (99,100), (9999,10000), (99999,100000), (102505,103000)]:
            self.assertEqual(retail(n), expected)
        self.assertEqual(neighbors(827), [800,850])
        self.assertEqual(neighbors(2347), [2300,2400])
        self.assertEqual(retail(Fraction(46311,56), Window(814,850)), 850)
        self.assertEqual(retail(Fraction(82499,100)), 800)
        self.assertEqual(retail(Fraction(82501,100)), 850)
        for n in [-1,0,True,99.5,10**9+1]:
            with self.assertRaises(ValueError):
                retail(n)
        with self.assertRaises(ValueError):
            retail(827, Window(814,849))

    def test_reference_precision_and_relative_value(self):
        from tools.qualification.economy import exact_quote
        ref = references()
        self.assertEqual(exact_quote(ref["table_set"], 7, "12.5", True)[1], Fraction(46311,56))
        for value in range(1, 10001):
            from tools.qualification.economy_rounding import retail
            self.assertLessEqual(retail(value), retail(value+1))

    def test_basket_and_rounding(self):
        self.assertEqual(quote([Fraction(7, 4)], Fraction(7), 15), [8, 8, 8])
        self.assertEqual(quote([Fraction(70)], Fraction(7), 10, True), [100, 150, 200])
        refs = references()
        catalog = [dict(kind="register", price=0), dict(kind="table_set", price=280)]
        result = prices(catalog, POLICIES["A"], refs)
        self.assertEqual(result["table_set"]["suggested"], 800)
        self.assertTrue(result["table_set"]["outside"])
        for invalid in [0, -1, True, 1.2, 2**53]:
            with self.assertRaises(ValueError):
                prices([dict(kind="plant", price=invalid)], POLICIES["A"], refs)
        with self.assertRaises(ValueError):
            prices([dict(kind="missing", price=1)], POLICIES["A"], refs)

    def test_settlement_and_debt(self):
        self.assertEqual(audit(fixture()), 50)
        for field in range(5):
            row = fixture()
            row["samples"][-1][field] += 1
            with self.assertRaises(ValueError):
                audit(row)
        for change in ([[1606, 7, 200]] * 2, [[1, 7, 200]], [[1606, 9, 200]],
                       [[1606, 7, 201]], [[1900, 7, 200]]):
            with self.assertRaises(ValueError):
                audit(dict(fixture(), payments=change))

    def test_basis_and_ownership(self):
        old = [(2, "buy", 141)]
        self.assertEqual(audit_sales(old), 141)
        self.assertEqual(audit_sales(old + [(2, "undo", 141)]), 0)
        self.assertEqual(audit_sales(old + [(2, "sell", 70)]), 0)
        for tail in [[(2, "sell", 140)], [(2, "undo", 142)], [(3, "sell", 70)],
                     [(2, "sell", 70)] * 2, [(2, "undo", 141), (2, "sell", 70)]]:
            with self.assertRaises(ValueError):
                audit_sales(old + tail)

    def test_migration_order_snapshot_and_replay(self):
        p = Progress(10)
        for key in (9, 10, 11):
            p.observe_order(key, 5)
        for event in ("buy", "place", "sell", "reload"):
            self.assertEqual(p.finish(10, event), 0)
        p.finish(11, "cancel")
        p = Progress.restore(json.loads(json.dumps(p.snapshot())))
        for key in (11, 9, 10):
            p.observe_order(key, 7)
            p.finish(key, "meal_completed")
        restored = Progress.restore(p.snapshot())
        restored.observe_order(10, 7)
        self.assertEqual(restored.finish(10, "meal_completed"), 0)
        self.assertEqual(restored.xp, 5)
        self.assertEqual(restored.level([0, 5, 6]), 2)
        with self.assertRaises(ValueError):
            Progress.restore([10, 5, [10], [[10, 5], [10, 7]]])

    def test_milestones(self):
        starter = Goal("starter", 1)
        recipe = Goal("soup", 1, ingredients=("pea",), capabilities=("boil",))
        goal = Goal("garden", 2, 500)
        validate([0, 25], [starter, recipe, goal])
        self.assertEqual(goal.availability(1, 0, {"garden"}, set(), set()), (True, True, True))
        self.assertEqual(goal.availability(2, 499, set(), set(), set()), (True, False, True))
        self.assertEqual(recipe.availability(1, 0, set(), {"boil"}, set()), (True, True, False))
        for curve in ([1, 25], [0, 0], [0, -1], [0, 1.5], [0, 25, 20]):
            with self.assertRaises(ValueError):
                validate(curve, [starter, goal])
        for bad in [[goal], [starter, Goal("x", 2, requires=("x",))],
                    [starter, Goal("early", 1, requires=("garden",)), goal],
                    [starter, Goal("soup", 2, ingredients=("pea",))]]:
            with self.assertRaises(ValueError):
                validate([0, 25], bad)

    def test_insolvent_projection_and_roi(self):
        row = deepcopy(fixture())
        row["samples"].extend([[1, 200, 200, 50 * n - 200, 0, 7, 1] for n in range(4, 61)])
        row["parcels"] = [{"cost": 10000}]
        result = replay(row, POLICIES["current"], {"table_set": 280})
        self.assertEqual(result["net"], -2800)
        self.assertNotIn("parcel", result["first"])
        for delta, label in [(0, "no return"), (6000, "short"), (1, "long"), (60, "within")]:
            after = dict(result, net=result["net"] + delta, capex=100)
            self.assertEqual(returns(result, after)["flag"], label)

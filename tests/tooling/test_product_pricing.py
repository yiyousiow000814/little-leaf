"""Independent synthetic product examples and opt-in batch measurements."""
from copy import deepcopy
import gc
from time import perf_counter
import tracemalloc
import unittest

from tools.qualification.product_pricing import Review

# Fixed expected medians from the reference basket. Fixtures never consult the engine.
FAMILIES = {
    "table_set": ("table_set", "kit", 30874, 300),
    "stove": ("stove", "unit", 9499, 150),
    "sink": ("sink", "unit", 37149, 250),
    "lamp": ("lamp", "unit", 5999, 200),
    "floor": ("warm_oak", "ft2", 950, 5),
}
RATIOS = [1, 2, 3, 6, 12]


def basic(role):
    key, _, _, price = FAMILIES[role]
    return dict(kind=key, role=role, live=price, cells=[1, 2] if role == "table_set" else [1, 1])


def variant(role, index, key="sample"):
    _, unit, cents, _ = FAMILIES[role]
    evidence = dict(tier=f"T{index + 1}", material="steel", quality="tested finish", level=2,
                    source="synthetic comparison", specification=[role, "steel", "tested finish"],
                    unit=unit, usd=[f"{cents * RATIOS[index]}/100"])
    return dict(basic(role), kind=key, live=0, pricing=evidence)


def trace(product, meals):
    return dict(product=product, capital=1200, start=1200, seed=1, layout="same", revision="test",
                duty=dict(chef=0, waiter=0, cleaner=0, cashier=0),
                payments=[[i + 2, i, 200] for i in range(1, meals + 1)],
                orders={str(i): 1 for i in range(1, meals + 1)},
                samples=[[meals, meals*200, 0, 0, 1200+meals*200, meals, 0]] * 300)


class Products(unittest.TestCase):
    def test_all_classes_and_families(self):
        for role, (_, _, _, base) in FAMILIES.items():
            for i, ratio in enumerate(RATIOS):
                with self.subTest(role=role, ratio=ratio):
                    row = variant(role, i)
                    row["pricing"]["special"] = True
                    result = Review([row, basic(role)], 600).run()["sample"]
                    self.assertEqual(result["recommended"], base * ratio)
                    self.assertEqual(result["level"], 2)
                    self.assertIn("steel", result["reason"])

    def test_required_fields(self):
        for key in variant("lamp", 1)["pricing"]:
            row = variant("lamp", 1)
            del row["pricing"][key]
            with self.assertRaisesRegex(ValueError, "sample"):
                Review([row, basic("lamp")], 600).run()

    def test_invalid_or_unjustified(self):
        for field, value in (("tier", "T6"), ("unit", "kit"), ("level", True), ("special", 6),
                             ("usd", ["94.99"]), ("usd", [0]), ("usd", [1.2]), ("usd", ["1/0"]),
                             ("attractiveness", 1), ("material", "wood"), ("quality", ""),
                             ("functional", True), ("proposed", 301), ("source", " ")):
            row = variant("stove", 1)
            row["pricing"][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                Review([row, basic("stove")], 600).run()

    def test_identity_dimensions_and_budget(self):
        oak = basic("table_set")
        for rows in ([oak, oak], [variant("stove", 1)], [dict(oak, cells=[0, 1])],
                     [dict(oak, role="unknown")], [dict(oak, live=600)],
                     [oak, dict(variant("table_set", 0), pricing={})]):
            with self.assertRaises(ValueError):
                Review(rows, 600).run()
        with self.assertRaises(ValueError):
            Review([oak], 599).run()

    def test_existing_exception_is_not_inherited(self):
        row = dict(basic("table_set"), kind="table_set_retro", live=1200)
        rows = [basic("table_set"), row]
        result = Review(rows, 600).run()["table_set_retro"]
        self.assertEqual(result["candidate"], 1300)
        self.assertNotIn("recommended", result)
        row["pricing"] = {"tier": "T3"}
        with self.assertRaises(ValueError):
            Review(rows, 600).run()

    def test_inversion_and_rounding(self):
        a = variant("lamp", 1, "a")
        b = deepcopy(a)
        b["kind"] = "b"
        # Overlapping intervals allow either proposal in isolation.
        for row, point, proposed in ((a, "100", 400), (b, "110", 300)):
            row["pricing"].update(usd=["89.985", point, "119.98"], proposed=proposed)
        with self.assertRaisesRegex(ValueError, "price inversion"):
            Review([a, b, basic("lamp")], 600).run()
        for point, expected in (("97.48", 300), ("97.49", 350), ("119.98", 400)):
            a["pricing"].update(usd=[point], proposed=expected)
            self.assertEqual(Review([a, basic("lamp")], 600).run()["a"]["recommended"], expected)

    def test_coverage_and_band_gaps(self):
        row = variant("floor", 1)
        row["cells"] = [2, 1]
        row["pricing"]["usd"] = ["9.50"]
        self.assertEqual(Review([row, basic("floor")], 600).run()["sample"]["recommended"], 10)
        row["pricing"]["usd"] = ["19"]
        with self.assertRaises(ValueError):
            Review([row, basic("floor")], 600).run()

    def test_investment_requires_matched_net(self):
        row = variant("stove", 2)
        row["pricing"]["functional"] = True
        pair = [trace("stove", 1), trace("sample", 3)]
        review = Review([basic("stove"), row], 600, {"sample": pair})
        self.assertEqual(review.run()["sample"]["recommended"], 450)
        for change in (dict(seed=2), dict(product="other"), dict(revision="other"),
                       dict(samples=[]), dict(payments=[])):
            pair[1] = dict(trace("sample", 3), **change)
            with self.assertRaises(ValueError):
                review.run()
        for meals in (1, 2):
            pair[1] = trace("sample", meals)
            with self.assertRaises(ValueError):
                review.run()


def benchmark(count):
    roles = list(FAMILIES)
    rows = [basic(role) for role in roles] + [
        variant(roles[i % 5], (i // 5) % 5, f"sample-{i}") for i in range(count)]
    start = perf_counter()
    results = Review(rows, 600).run()
    seconds = perf_counter() - start
    if len(results) != count + len(roles):
        raise ValueError("missing products")
    del results
    gc.collect()
    tracemalloc.start()
    Review(rows, 600).run()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"{count}: {seconds:.4f}s, {peak / 1048576:.3f} MiB peak above inputs")


if __name__ == "__main__":
    for size in (100, 1000, 10000):
        benchmark(size)

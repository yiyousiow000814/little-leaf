"""Offline product review. Never mutate a shop, save or receipt."""
import argparse
import csv
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from math import ceil, floor
from pathlib import Path
from statistics import median

from .economy import HERE, audit, references
from .economy_basic import opening_budget, validate_catalog
from .economy_probe import PROBE, execute
from .economy_progression import natural
from .economy_retail import read
from .economy_rounding import Window, denomination, retail

BANDS = {"T1": (1, 1), "T2": (Fraction(3, 2), 2), "T3": (Fraction(5, 2), 4),
         "T4": (5, 8), "T5": (10, 20)}


@dataclass(frozen=True)
class Basis:
    category: str
    market: str
    unit: str
    method: str
    essential: bool = False


# Rules are keyed by installed role. Prices and physical definitions stay upstream.
FAMILIES = {
    "table_set": Basis("furniture", "commercial", "kit", "seating", True),
    **dict.fromkeys(("stove", "beverage", "counter"),
                    Basis("kitchen", "commercial", "unit", "service", True)),
    **dict.fromkeys(("sink", "bin"), Basis("cleaning", "commercial", "unit", "service", True)),
    **dict.fromkeys(("plant", "lamp", "bookshelf", "rug", "divider"),
                    Basis("decoration", "household", "unit", "comparable")),
    "floor": Basis("construction", "renovation", "ft2", "coverage"),
}
# These existing candidates have style policy, no measured upgrade. No new exemptions.
STYLE = {"table_set_cottage": "table_set", "table_set_retro": "table_set",
         "table_set_refined": "table_set", "cream_tile": "floor", "sage_tile": "floor"}
BASIC = {"floor": "warm_oak"}
CONFIG = read(HERE.parents[1] / "tests/fixtures/economy-basic.json")
PRICES = CONFIG["catalog"] | CONFIG["floors"]


def label(value):
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError("missing or invalid label")
    return value


def measured_return(pair, key, basic):
    """Five-hour incremental net ceiling. Only matched service observations count."""
    before, after = pair
    for row, identity in zip(pair, (basic, key)):
        audit(row)
        label(row["revision"])
        if row["product"] != identity or len(row["samples"]) != 300:
            raise ValueError("wrong investment observation")
    if any(before[k] != after[k] for k in ("seed", "revision", "layout", "capital")):
        raise ValueError("unmatched investment controls")

    def net(row):
        _, gross, paid, debt, *_ = row["samples"][-1]
        return gross - paid - debt

    delta = net(after) - net(before)
    if delta <= 0:
        raise ValueError("no measured functional premium")
    return delta


class Review:
    def __init__(self, definitions, budget, controls=None):
        self.limit = natural(budget, 1) // 2
        self.controls = controls or {}
        self.rows = {}
        for row in definitions:
            key = label(row["kind"])
            if key in self.rows:
                raise ValueError("duplicate identity " + key)
            natural(row["live"])
            if type(row.get("hidden", False)) is not bool:
                raise ValueError("invalid visibility")
            self.rows[key] = row
        self.refs = references()
        with (HERE / "economy_us.csv").open(encoding="utf8") as stream:
            self.units = {r["key"]: (r["category"], r["unit"]) for r in csv.DictReader(stream)}

    def quote(self, row):
        key, family = row["kind"], label(row["role"])
        rule = FAMILIES.get(family)
        if rule is None:
            raise ValueError("unknown family")
        basic = BASIC.get(family, family)
        anchor = self.rows.get(basic)
        if (not anchor or anchor["role"] != family or anchor.get("hidden") or
                basic not in PRICES or anchor.get("pricing")):
            raise ValueError("missing or conflicting Basic reference")
        if self.units.get(family) != (rule.market, rule.unit):
            raise ValueError("incompatible reference unit")
        width, depth = row["cells"]
        area = natural(width, 1) * natural(depth, 1)
        base = PRICES[basic]
        usd = median(self.refs[family])
        capability = family if rule.method in ("service", "seating") else None
        info = dict(capability=capability, category=rule.category, family=family, basis=rule.method, basic=basic,
                    cells=row["cells"], reference_usd=str(usd), unit=rule.unit)
        evidence = row.get("pricing", {})
        if not isinstance(evidence, dict):
            raise ValueError("malformed pricing evidence")
        minimum = row["live"] // 2 + 1
        if key in STYLE:
            if family != STYLE[key] or evidence or PRICES[key] < minimum:
                raise ValueError("invalid style exception")
            return dict(info, status="held", candidate=PRICES[key], tier=None,
                        special=False, level=None, quality="unverified", material="unspecified",
                        reason="Existing style policy only. No measured upgrade or class assignment.")
        if key == basic:
            evidence = dict(tier="T1", material="unspecified", quality="baseline", level=None)
        elif not evidence:
            raise ValueError("missing classification")
        tier = label(evidence["tier"])
        if tier not in BANDS:
            raise ValueError("invalid class")
        special = evidence.get("special", False)
        if type(special) is not bool:
            raise ValueError("invalid edition")
        level = evidence["level"]
        if level is not None:
            natural(level, 1)
        material, quality = label(evidence["material"]), label(evidence["quality"])
        info.update(tier=tier, special=special, level=level, material=material, quality=quality)
        low, high = BANDS[tier]
        maximum = self.limit if rule.essential and tier == "T1" else 10**9
        if key == basic:
            target = base
            reason = "retained Basic candidate"
        else:
            allowed = {"tier", "material", "quality", "level", "special", "unit",
                       "source", "usd", "proposed", "functional", "specification"}
            if set(evidence) - allowed or evidence["unit"] != rule.unit:
                raise ValueError("unsupported claim or incompatible reference unit")
            source = label(evidence["source"])
            spec = evidence["specification"]
            if spec != [family, material, quality]:
                raise ValueError("comparable does not match family, material and quality")
            values = evidence["usd"]
            if not isinstance(values, list) or not values or any(type(v) not in (str, int) for v in values):
                raise ValueError("provide exact comparable observations")
            points = [Fraction(v) for v in values]
            if min(points) <= 0:
                raise ValueError("invalid observation")
            # Relative comparable cost already includes material and grade. Never stack bonuses.
            coverage = area if rule.method == "coverage" else 1
            scale = base * coverage / usd
            target = median(points) * scale
            functional = evidence.get("functional", False)
            if type(functional) is not bool:
                raise ValueError("invalid capability claim")
            reason = f"{material}, {quality} via {source}, USD {median(points)}/{rule.unit} × {coverage}"
            if functional:
                if rule.method not in ("service", "seating") or key not in self.controls:
                    raise ValueError("unverified functional claim")
                lift = measured_return(self.controls[key], key, basic)
                maximum = min(maximum, base + lift)
                reason += f", measured five-hour incremental net {lift}"
            if tier != "T1" and not functional and (
                    material == "unspecified" or quality == "baseline"):
                raise ValueError("unjustified premium")
            # Allow only retail neighbors of the observed range, never snap distant evidence to a band.
            minimum = max(minimum, retail(min(points) * scale))
            maximum = min(maximum, retail(max(points) * scale))
        info["comparable_coins"] = str(target)
        window = Window(max(minimum, ceil(base * low)), min(maximum, floor(base * high)))
        if window.minimum > window.maximum:
            raise ValueError("no overlap between evidence, class and economic limits")
        price = retail(target, window)
        listed = row["live"] if key != basic else 0
        proposed = natural(evidence.get("proposed", listed or price), 1)
        if listed and listed != proposed:
            raise ValueError("proposal contradicts listed price")
        if proposed % denomination(proposed) or not window.accepts(proposed):
            raise ValueError("proposed price outside justified retail range")
        return dict(info, status="review", minimum=window.minimum, maximum=window.maximum,
                    recommended=price, proposed=proposed,
                    reason=f"{basic} {base}, {tier} {low}–{high}×, {reason} → {price}")

    def run(self):
        results = {}
        for key, row in self.rows.items():
            if row.get("hidden") or (key == "register" and row["live"] == 0):
                continue
            try:
                results[key] = self.quote(row)
            except (ValueError, KeyError, TypeError, ZeroDivisionError) as error:
                raise ValueError(f"{key}: {error}") from error
        # Compare the same family and method, including two proposals in one class.
        groups = defaultdict(list)
        for key, result in results.items():
            if result["status"] == "review":
                groups[result["family"]].append((Fraction(result["comparable_coins"]),
                                                  result["proposed"], key))
        for group in groups.values():
            group.sort()
            for left, right in zip(group, group[1:]):
                if left[1] > right[1]:
                    raise ValueError(f"price inversion: {left[2]} and {right[2]}")
        return results


def installed(godot, source, controls=None):
    rows = execute(godot, PROBE.with_name("product_definitions.gd"), [], "PRODUCTS ", 60)
    starters = [read(p) for p in source.glob("starter-*.json")]
    if (len(starters) < 3 or len({r["revision"] for r in starters}) != 1 or
            len({r["seed"] for r in starters}) != len(starters) or
            any(len(r["samples"]) != 60 for r in starters)):
        raise ValueError("missing, mixed or duplicate starter controls")
    budget = opening_budget(starters)
    live = {r["kind"]: r["live"] for r in rows if r["kind"] in CONFIG["catalog"] and not r.get("hidden")}
    for starter in starters:
        observed = [item for item in starter["catalog"] if item["kind"] in CONFIG["catalog"]]
        if len(observed) != len(live) or {r["kind"]: r["price"] for r in observed} != live:
            raise ValueError("opening catalog drift")
    validate_catalog(CONFIG, budget, live)
    results = Review(rows, budget, controls).run()
    if not PRICES.keys() <= results.keys():
        raise ValueError("missing candidate definition")
    return results


if __name__ == "__main__":
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("godot")
    parser.add_argument("source", type=Path)
    parser.add_argument("--controls", type=Path)
    args = parser.parse_args()
    pairs = read(args.controls) if args.controls else None
    print(json.dumps(installed(args.godot, args.source, pairs), indent=2))

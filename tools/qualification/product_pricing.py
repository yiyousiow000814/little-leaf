"""Offline product review. Never mutate a shop, save or receipt."""
import argparse
import csv
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date
from fractions import Fraction
from math import ceil, floor
from pathlib import Path
from statistics import median
from urllib.parse import urlsplit

from .economy import HERE, audit, references
from .economy_basic import opening_budget, validate_catalog
from .economy_probe import PROBE, execute, revision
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
    essential: bool
    basic: str
    reference: str
    coins: int | None = None
    comparables: dict = field(default_factory=dict)


METHODS = {"seating": ("commercial", "kit"), "service": ("commercial", "unit"),
           "comparable": ("household", "unit"), "coverage": ("renovation", "ft2")}
RULES = read(HERE / "product_rules.json")
# These existing candidates have style policy, no measured upgrade. No new exemptions.
STYLE = {"table_set_cottage": "table_set", "table_set_retro": "table_set",
         "table_set_refined": "table_set", "cream_tile": "floor", "sage_tile": "floor"}
CONFIG = read(HERE.parents[1] / "tests/fixtures/economy-basic.json")
PRICES = CONFIG["catalog"] | CONFIG["floors"]


def label(value):
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError("missing or invalid label")
    return value


def verify_substitution(pair, key, basic):
    before, after = pair
    # Observe the installed objects. A product label on a receipt is insufficient.
    def layout(row, identity):
        objects = row["installed"]
        changed = [obj for obj in objects if obj["id"] == row["slot"]]
        if (len(changed) != 1 or changed[0]["kind"] != identity or
                len({obj["id"] for obj in objects}) != len(objects)):
            raise ValueError("wrong installed product")
        prices = [item["price"] for item in row["catalog"] if item["kind"] == identity]
        if prices != [changed[0]["paid_cost"]] or row["layout"] != "substitution":
            raise ValueError("purchase or layout mismatch")
        normalized = dict(changed[0], kind=basic)
        del normalized["paid_cost"]
        return [normalized if obj is changed[0] else obj for obj in objects]

    if key == basic or layout(before, basic) != layout(after, key):
        raise ValueError("non-isolated substitution")
    for row, identity in zip(pair, (basic, key)):
        audit(row)
        label(row["revision"])
        if row["product"] != identity:
            raise ValueError("wrong investment observation")
    matched = ("seed", "revision", "layout", "capital", "slot", "start", "duty", "catalog")
    if any(before[k] != after[k] for k in matched):
        raise ValueError("unmatched investment controls")


def measured_return(pair, key, basic):
    verify_substitution(pair, key, basic)
    before, after = pair
    if any(len(row["samples"]) != 300 for row in pair):
        raise ValueError("need five-hour observations")

    def net(row):
        _, gross, paid, debt, *_ = row["samples"][-1]
        return gross - paid - debt

    delta = net(after) - net(before)
    if delta <= 0:
        raise ValueError("no measured functional premium")
    return delta


def compare_service(godot, key, results):
    """Optional slow check. Never accept a JSON claim as production evidence."""
    product = results[key]
    if product.get("basis") != "service" or product["basic"] == key:
        raise ValueError("need an installed service variant")
    head = revision()
    pair = []
    for identity in (product["basic"], key):
        row = execute(godot, PROBE, ["substitution", "0", "18000", identity], "ECONOMY ", 1500)
        if revision() != head:
            raise ValueError("source changed during comparison")
        pair.append(dict(row, revision=head))
    lift = measured_return(pair, key, product["basic"])
    if product["proposed"] - results[product["basic"]]["recommended"] > lift:
        raise ValueError("premium exceeds measured return")
    return dict(revision=head, incremental_net=lift, controls=pair)


class Review:
    def __init__(self, definitions, budget, controls=None, *, synthetic=False, rules=None):
        self.synthetic = synthetic
        if controls and not synthetic:
            raise ValueError("external controls are synthetic only")
        self.rules = {}
        for family, data in (RULES if rules is None else rules).items():
            rule = Basis(**data)
            if (METHODS.get(rule.method) != (rule.market, rule.unit) or
                    type(rule.essential) is not bool):
                raise ValueError("invalid valuation method or unit")
            label(rule.category)
            label(rule.basic)
            if rule.coins is not None:
                if rule.basic in PRICES or natural(rule.coins, 1) % denomination(rule.coins):
                    raise ValueError("invalid or conflicting Basic price")
            self.rules[label(family)] = rule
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
            self.sources = {r["key"]: r for r in csv.DictReader(stream)}
        for rule in self.rules.values():
            self.source(rule, rule.reference)
            for ref, spec in rule.comparables.items():
                self.source(rule, ref)
                if ref == rule.reference or not isinstance(spec, list) or len(spec) != 2:
                    raise ValueError("invalid reviewed comparable")
                for value in spec:
                    label(value)

    def source(self, rule, key):
        record = self.sources.get(label(key))
        if not record or (record["category"], record["unit"]) != (rule.market, rule.unit):
            raise ValueError("missing reference or incompatible reference unit")
        date.fromisoformat(record["observed"])
        if not record["urls"].split() or any(not urlsplit(url).hostname for url in record["urls"].split()):
            raise ValueError("invalid source provenance")
        return record

    def quote(self, row):
        key, family = row["kind"], label(row["role"])
        evidence = row.get("pricing", {})
        if not isinstance(evidence, dict):
            raise ValueError("malformed pricing evidence")
        if "family" in evidence:
            evidence = evidence.copy()
            requested = label(evidence.pop("family"))
            if requested != family:
                # Unaliased decoration may select a comparable family. Never infer service.
                if (family != key or family in self.rules or requested not in self.rules or
                        self.rules[requested].method != "comparable"):
                    raise ValueError("family contradicts installed role")
                family = requested
        rule = self.rules.get(family)
        if rule is None:
            raise ValueError("unknown family")
        basic = rule.basic
        anchor = self.rows.get(basic)
        if (not anchor or anchor["role"] != family or anchor.get("hidden") or
                (basic not in PRICES and rule.coins is None) or anchor.get("pricing")):
            raise ValueError("missing or conflicting Basic reference")
        width, depth = row["cells"]
        area = natural(width, 1) * natural(depth, 1)
        base = PRICES.get(basic, rule.coins)
        usd = median(self.refs[rule.reference])
        capability = family if rule.method in ("service", "seating") else None
        info = dict(gameplay_value="unqualified (#541)", evidence="synthetic" if self.synthetic else "catalog",
                    reference=rule.reference, capability=capability, category=rule.category, family=family, basis=rule.method, basic=basic,
                    cells=row["cells"], reference_usd=str(usd), unit=rule.unit)
        minimum = row["live"] // 2 + 1
        if key in STYLE:
            if family != STYLE[key] or row.get("pricing") or PRICES[key] < minimum:
                raise ValueError("invalid style exception")
            return dict(family=family, cells=row["cells"], gameplay_value="unqualified (#541)",
                        status="held", candidate=PRICES[key], tier=None,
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
            if not self.synthetic:
                # Production items select a reviewed observation. Never trust inline quotes.
                if set(evidence) - {"tier", "level", "material", "quality", "special",
                                    "reference", "proposed"}:
                    raise ValueError("unreviewed evidence or gameplay claim")
                ref = evidence["reference"]
                record = self.source(rule, ref)
                expected = (["unspecified", "baseline"] if ref == rule.reference
                            else rule.comparables.get(ref))
                if expected != [material, quality]:
                    raise ValueError("unrelated comparable or unverified material or quality")
                info.update(observation=ref, observed=record["observed"], urls=record["urls"])
                evidence = dict(evidence, unit=record["unit"], source=ref,
                                specification=[family, material, quality], usd=record["usd"].split())
                del evidence["reference"]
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
            reason = f"{material}, {quality} via {source}, USD {median(points)}/{rule.unit} x {coverage}"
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
        listed = row["live"] if key not in PRICES else 0
        proposed = natural(evidence.get("proposed", listed or price), 1)
        if listed and listed != proposed:
            raise ValueError("proposal contradicts listed price")
        if proposed % denomination(proposed) or not window.accepts(proposed):
            raise ValueError("proposed price outside justified retail range")
        return dict(info, status="review", minimum=window.minimum, maximum=window.maximum,
                    recommended=price, proposed=proposed,
                    reason=f"{basic} {base}, {tier} {low}-{high}x, {reason} -> {price}")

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


def accept_catalog(rows, budget=600):
    """Native content gate using the retained #539 opening limit, without simulation."""
    live = {r["kind"]: r["live"] for r in rows if r["kind"] in CONFIG["catalog"] and not r.get("hidden")}
    validate_catalog(CONFIG, budget, live)
    review = Review(rows, budget)
    for family, rule in review.rules.items():
        if (rule.basic not in review.rows or review.rows[rule.basic].get("hidden") or
                review.rows[rule.basic]["role"] != family):
            raise ValueError("missing Basic definition " + rule.basic)
    results = review.run()
    for key in results:
        if not review.rows[key]["live"]:
            raise ValueError("missing listed price " + key)
    if not PRICES.keys() <= results.keys():
        raise ValueError("missing candidate definition")
    return results


def check_project(godot, project):
    script = project / "tests/diagnostics/product_definitions.gd"
    return accept_catalog(execute(godot, script, [], "PRODUCTS ", 60, project=project))


def installed(godot, source):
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
    return accept_catalog(rows, budget)


if __name__ == "__main__":
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("godot")
    parser.add_argument("source", type=Path)
    parser.add_argument("--compare-service", metavar="KIND")
    args = parser.parse_args()
    report = installed(args.godot, args.source)
    if args.compare_service:
        report[args.compare_service]["experiment"] = compare_service(args.godot, args.compare_service, report)
    print(json.dumps(report, indent=2))

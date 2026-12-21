"""Generate an inactive opening-budget alternative from actual starter receipts."""
import argparse
import csv
from fractions import Fraction
import json
from pathlib import Path
from statistics import median

from .economy import HERE, POLICIES, RESERVE, audit, prices, references
from .economy_rounding import Window, denomination, retail

STATIONS = ("stove", "sink", "beverage", "bin")
DINING = ("table_set", "table_set_cottage", "table_set_retro", "table_set_refined")


def opening_budget(rows):
    # Keep ten minutes of payroll even at the low point before first settlement.
    limits = []
    for row in rows:
        audit(row)
        if row["layout"] != "starter" or not row["payments"]:
            raise ValueError("unproductive opening")
        limits.append(min([row["start"]] + [s[4]-s[3] for s in row["samples"] if not s[0]]) - RESERVE)
    if not limits or min(limits) <= 0:
        raise ValueError("insufficient reserve")
    return min(limits)


def validate_catalog(config, budget, live):
    catalog = config["catalog"]
    if set(catalog) != set(live):
        raise ValueError("incomplete merchandise")
    for key, value in catalog.items():
        if type(value) is not int or value % denomination(value) or value <= live[key]//2:
            raise ValueError("invalid denomination or below historical sale value")
    if max(catalog[k] for k in (*STATIONS, "table_set"))*2 > budget:
        raise ValueError("unaffordable basic")
    for group in (DINING, ("bin", "stove", "sink", "beverage")):
        amounts = [catalog[k] for k in group]
        if sorted(set(amounts)) != amounts:
            raise ValueError("family inversion")


def calibrate(rows):
    refs = references()
    with (HERE / "economy_us.csv").open(encoding="utf8") as f:
        specs = {r["key"]: (r["category"], r["unit"]) for r in csv.DictReader(f)}
    budget = opening_budget(rows)
    if any(r["catalog"] != rows[0]["catalog"] for r in rows):
        raise ValueError("mixed catalogs")
    raw = prices(rows[0]["catalog"], dict(POLICIES["A"], compression_percent="12.5"), refs)
    live = {k: v["live"] for k,v in raw.items()}
    result = {}
    for key,q in raw.items():
        spec = ("commercial","kit") if key in DINING else (
            ("commercial","unit") if key in STATIONS else ("household","unit"))
        ref = "table_set" if key in DINING else "lamp" if key == "record_player" else key
        if specs[ref] != spec:
            raise ValueError("incompatible reference unit: "+key)
        # A seat and any one station should fit together before first income.
        # Give each family half the safe spend. Keep the decoration basket.
        anchor = ("table_set" if key in DINING else
                  max(STATIONS, key=lambda k: median(refs[k])) if key in STATIONS else None)
        factor = min(1, budget / (2*Fraction(raw[anchor]["exact"]))) if anchor else 1
        exact = Fraction(q["exact"]) * factor
        limit = budget//2 if key in STATIONS or key == "table_set" else 10**9
        # Do not let selling the starter and buying it back generate cash.
        floor = live[key]//2+1
        result[key] = retail(max(exact,floor), Window(floor, limit))
    config = dict(catalog=result, floors=dict(warm_oak=5, cream_tile=10, sage_tile=15),
                  curve=POLICIES["A"]["curve"], reward=POLICIES["A"]["xp"],
                  goals=["starter","plant","table_set","bookshelf","stove","parcel"])
    prior = json.loads((HERE.parents[1]/"tests/fixtures/economy-policy.json").read_text())["catalog"]
    config["historical_dining"] = {k:[prior[k]] for k in DINING}
    validate_catalog(config,budget,live)
    return config


def verify_path(row, config):
    """Rebuild spend, payroll, receipts and restaurant XP from controller events."""
    catalog = dict(config["catalog"], table_set=row["seat"], parcel=10000, waiter=2200)
    if type(row["seat"]) is not int or row["seat"] <= 0 or row["seat"] % denomination(row["seat"]):
        raise ValueError("invalid seat")
    if type(row["buffer"]) is not int or row["buffer"] < 0:
        raise ValueError("invalid reserve")
    events = list(row["events"])
    for minute, key, charge, cash in events:
        if any(type(x) is not int for x in (minute, charge, cash)) or minute < 0:
            raise ValueError("invalid purchase")
    if [e[1] for e in events] != row["plan"].split(","):
        raise ValueError("unreached or unexpected purchase")
    if not row["samples"] or len({i for i,_ in row["payments"]}) != len(row["payments"]):
        raise ValueError("duplicate payment or missing path")
    if any(type(i) is not int or i <= 0 or type(price) is not int or price != 200 for i,price in row["payments"]):
        raise ValueError("invalid settlement")
    # Older receipts carry IDs but lack ticks. Never invent their payment times.
    timeline = row.get("timeline", [])
    if "timeline" in row:
        if [[i, amount] for _, i, amount in timeline] != row["payments"]:
            raise ValueError("settlement identity mismatch")
        last = 1
        for tick, i, amount in timeline:
            if any(type(v) is not int for v in (tick, i, amount)) or tick < last:
                raise ValueError("invalid settlement clock")
            last = tick
    rate, wages, spent, count, plants = 50, 0, 0, 0, 0
    for minute, sample in enumerate(row["samples"]):
        t, served, gross, paid, debt, cash, xp = sample
        if any(type(v) is not int or v < 0 for v in sample):
            raise ValueError("invalid path metric")
        if minute:
            wages += rate
        if t != minute or served < count or gross != served*200 or xp != served*config["reward"]:
            raise ValueError("service or reward drift")
        if timeline and (served > len(timeline) or
                         (served and timeline[served-1][0] > minute*600) or
                         (served < len(timeline) and timeline[served][0] <= minute*600)):
            raise ValueError("settlement outside service minute")
        count = served
        if paid+debt != wages or debt and cash:
            raise ValueError("payroll drift")
        while events and events[0][0] == minute:
            _, key, charge, remaining = events.pop(0)
            if key == "resell":
                if not plants:
                    raise ValueError("duplicate refund")
                plants -= 1
                expected = -(catalog["plant"]//2)
            else:
                expected = catalog[key]
                plants += int(key == "plant")
                rate += 11*int(key == "waiter")
            spent += charge
            if charge != expected or remaining != 1200+gross-paid-spent or remaining-debt < row["buffer"]:
                raise ValueError("charge, reserve or receipt mismatch")
        if cash != 1200+gross-paid-spent:
            raise ValueError("wallet drift")
    if events or count != len(row["payments"]):
        raise ValueError("incomplete transaction history")
    return {"minimum_cash":min(r[5] for r in row["samples"]), "spend":spent,
            "net":gross-wages, "xp":xp, "cash":cash}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("--paths",type=Path)
    args = parser.parse_args()
    receipts = [json.loads(p.read_text()) for p in sorted(args.source.glob("starter-*.json"))]
    config = calibrate(receipts)
    if args.paths:
        records = {p.stem:verify_path(json.loads(p.read_text()),config) for p in args.paths.glob("*.json")}
        if not records:
            raise ValueError("empty sweep")
        print(json.dumps(records,indent=2))
    else:
        print(json.dumps(config,indent=2))

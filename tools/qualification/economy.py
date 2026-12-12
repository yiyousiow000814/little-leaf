"""Independent checks and offline counterfactuals on production payment traces."""
import csv
from fractions import Fraction
import json
from pathlib import Path
from statistics import median

from .economy_rounding import Window, retail, neighbors
from .economy_progression import Goal, Progress, natural, validate

HERE = Path(__file__).parent
POLICIES = json.loads((HERE / "economy_policy.json").read_text())
WAGES = dict(chef=18, waiter=11, cleaner=10, cashier=11)
MEAL = 200
RESERVE = 500  # ten minutes of starter payroll


def references():
    result = {}
    with (HERE / "economy_us.csv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            key = row["key"]
            values = list(map(Fraction, row["usd"].split()))
            if (not all(row.values()) or key in result or min(values) <= 0 or
                    any(not u.startswith("https://") for u in row["urls"].split())):
                raise ValueError(key)
            result[key] = values
    return result


def exact_quote(values, anchor, compression, kit=False):
    # One chair removed from a two-chair kit. Its unknown share is 0..1/2.
    # Report the full uncertainty interval and use its midpoint share.
    if not values or min(values) <= 0 or anchor <= 0:
        raise ValueError("missing reference")
    scale = Fraction(MEAL, 100) * Fraction(compression) / anchor
    if scale <= 0:
        raise ValueError("invalid compression")
    points = (min(values), median(values), max(values))
    shares = (Fraction(1, 2), Fraction(3, 4), 1) if kit else (1, 1, 1)
    return [v * scale * s for v, s in zip(points, shares)]


def quote(values, anchor, compression, kit=False):
    return [natural(int(v + Fraction(1, 2)), 1) for v in exact_quote(values, anchor, compression, kit)]


def prices(catalog, policy, refs, windows=None):
    result = {}
    for item in catalog:
        key = item["kind"]
        live = natural(item["price"], 0 if key == "register" else 1)
        if key in result:
            raise ValueError("duplicate catalog key")
        if item.get("hidden") or key == "register":
            continue
        # Current collection premiums are policy, not measured material values.
        style = key in ("table_set_cottage", "table_set_retro", "table_set_refined")
        ref = "table_set" if style else key
        if ref not in refs:
            raise ValueError("missing price reference: " + key)
        rate = policy["compression_percent"]
        band = exact_quote(refs[ref], median(refs["meal"]), rate, ref == "table_set") if rate else None
        if style and rate:
            base = next(x["price"] for x in catalog if x["kind"] == ref)
            band = [x * live / base for x in band]
        suggested = live
        if band:
            window = (windows or {}).get(key, Window())
            suggested = retail(band[1], window)
        result[key] = dict(live=live, suggested=suggested, exact=str(band[1]) if band else None,
                           options=neighbors(band[1]) if band else [],
                           interval=[int(x + Fraction(1, 2)) for x in band] if band else None,
                           outside=bool(band and not band[0] <= live <= band[2]), premium=style)
    return result


def audit(row):
    rate = sum(natural(row["duty"][r]) * w for r, w in WAGES.items())
    seen = set()
    previous = 0
    for tick, guest, amount in row["payments"]:
        natural(guest, 1)
        natural(tick, max(1, previous))
        if (guest in seen or natural(amount) != MEAL or tick > len(row["samples"]) * 600
                or not 0 < row["orders"].get(str(guest), 0) < tick):
            raise ValueError("duplicate, unearned or invalid payment")
        previous = tick
        seen.add(guest)
    start = natural(row["start"])
    if start > natural(row["capital"]):
        raise ValueError("profitable purchase")
    count = 0
    for minute, sample in enumerate(row["samples"], 1):
        served, gross, paid, debt, wallet, generated, cleaned = map(natural, sample)
        while count < len(seen) and row["payments"][count][0] <= minute * 600:
            count += 1
        bill = rate * minute
        if (served != count or generated < served or gross != MEAL * count or
                paid + debt != bill or paid != min(bill, start + gross) or wallet != start + gross - paid):
            raise ValueError(f"accounting divergence at minute {minute}")
    if not row["samples"]:
        raise ValueError("empty trace")
    return rate


def goals(price, parcel):
    return [Goal("starter", 1), Goal("plant collection", 2, price["plant"]),
            Goal("second seat target", 3, price["table_set"]),
            Goal("reading corner", 4, price["bookshelf"] + price["lamp"]),
            Goal("two cook target", 5, price["stove"] + 2800, capabilities=("two fronts",)),
            Goal("garden expansion", 6, parcel, capabilities=("adjacent",))]


def replay(row, policy, price, wage_delta=0, cost_per_meal=0):
    """Repeat measured hours only as a stationary projection, with no assumed growth."""
    rate = natural(audit(row) + wage_delta)
    margin = MEAL - natural(cost_per_meal)
    if len(row["samples"]) != 60:
        raise ValueError("need one hour")
    parcels = [natural(p["cost"], 1) for p in row["parcels"]]
    parcel = min(parcels)
    curve = policy["curve"]
    targets = goals(price, parcel) if policy["xp"] else [Goal("starter", 1)]
    validate(curve, targets)
    state = Progress(1)
    for key in row["orders"]:
        if policy["xp"]:
            state.observe_order(int(key), policy["xp"])
    for _, key, _ in row["payments"]:
        state.finish(key, "meal_completed")
    if state.xp != len(row["payments"]) * policy["xp"]:
        raise ValueError("reward mismatch")
    net = len(row["payments"]) * margin - rate * 60
    # Reprice only purchases that differ from live. No staffing or land revaluation.
    layout = row["layout"]
    mature = layout in ("mature", "team", "cleaner")
    seats = 4 if mature else int(layout not in ("starter", "debt", "decor"))
    capex = seats * price["table_set"]
    capex += price["stove"] if mature or layout in ("stove", "chef") else 0
    capex += parcel if layout == "land" else 0
    capex += price["plant"] if layout == "decor" else 0
    fees = 2800 if mature or layout == "chef" else 0
    fees += 2200 if layout in ("waiter", "team") else 0
    fees += 1800 if layout == "cleaner" else 0
    if not policy["compression_percent"] and row["capital"] - row["start"] != capex + fees:
        raise ValueError("purchase basis mismatch")
    opening = row["capital"] - capex - fees
    snapshots = {}
    first = {}
    land_budget = sum(parcels)
    for minute in range(6001):
        hours, part = divmod(minute, 60)
        orders = hours * len(row["payments"]) + (row["samples"][part-1][0] if part else 0)
        cash = opening + margin * orders - minute * rate
        xp = orders * policy["xp"]
        level = sum(xp >= t for t in curve)
        if minute == 60 and level != state.level(curve):
            raise ValueError("level mismatch")
        for name, threshold in (("seat", price["table_set"]), ("parcel", parcel),
                                ("all_land", land_budget), ("reserve", RESERVE)):
            if cash >= threshold + (0 if name == "reserve" else RESERVE):
                first.setdefault(name, minute)
        if minute and cash < 0:
            first.setdefault("debt", minute)
        if "debt" in first and cash >= 0:
            first.setdefault("recovered", minute)
        first.setdefault("level_" + str(level), minute)
        for g in targets:
            if level >= g.level and cash >= g.price + RESERVE:
                first.setdefault(g.name, minute)
        if minute in (10, 30, 60, 300, 600, 1500, 3000, 6000):
            snapshots[minute] = dict(gross=orders * MEAL, expenses=rate * minute + orders * cost_per_meal,
                                     cash=max(0, cash), debt=max(0, -cash), wealth=cash + capex,
                                     savings=cash - RESERVE, xp=xp, level=level,
                                     choices=sum(cash >= p + RESERVE for p in price.values()))
    return dict(net=net, wages=rate * 60, capex=capex, fees=fees, funded=opening >= 0,
                first=first, horizons=snapshots, land_budget=sum(parcels))


def audit_sales(events):
    """Check observed buy/sell receipts. Each id denotes one logical purchase."""
    basis = {}
    sold = set()
    for key, action, coins in events:
        natural(coins)
        if action == "buy" and key not in basis:
            basis[key] = coins
        elif action in ("undo", "sell") and key in basis and key not in sold:
            expected = basis[key] if action == "undo" else basis[key] // 2
            if coins != expected:
                raise ValueError("incorrect historical refund")
            sold.add(key)
        else:
            raise ValueError("invalid ownership transition")
    return sum(cost for key, cost in basis.items() if key not in sold)


def reconcile_long(short, long):
    """Independent check on the repeated-hour projection, including warm service."""
    audit(long)
    if (short["revision"], short["seed"], short["layout"], short["samples"]) != (
            long["revision"], long["seed"], long["layout"], long["samples"][:60]):
        raise ValueError("unmatched long run")
    if len(long["samples"]) != 300:
        raise ValueError("expected five hours")
    actual = long["samples"][-1][0]
    predicted = short["samples"][-1][0] * 5
    return dict(actual=actual, projected=predicted, revenue_error=(predicted - actual) * MEAL,
                cash=long["samples"][-1][4], execution_ms=long["ms"])

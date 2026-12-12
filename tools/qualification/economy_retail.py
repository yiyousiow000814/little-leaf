"""Qualify retail quotes against paired production service and payroll receipts."""
import argparse
import json
from fractions import Fraction
from pathlib import Path

from .economy import POLICIES, RESERVE, audit, audit_sales, prices, references, replay
from .economy_probe import LAYOUTS
from .economy_report import PAIRS, returns, strategy
from .economy_rounding import denomination, retail, seat_window, Window


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def affordability(price, samples, start):
    # Each goal is evaluated separately, without assuming production from purchases.
    for minute in range(6001):
        hours, part = divmod(minute, 60)
        cash = start + hours * (samples[-1][4]-start)
        if part:
            cash += samples[part-1][4] - start
        if cash >= price + RESERVE:
            return minute
    return None


def verify_pair(base, actual, expected, catalog):
    audit(actual)
    for field in ("revision", "seed", "layout", "capital", "orders", "payments", "duty", "parcels"):
        if base[field] != actual[field]:
            raise ValueError(f"unmatched {field}")
    if actual["catalog"] != catalog or len(actual["samples"]) != len(base["samples"]):
        raise ValueError("catalog or duration drift")
    if actual["start"] != actual["capital"] - expected["fees"] - expected["capex"]:
        raise ValueError("purchase charge drift")
    for minute, (a, b) in enumerate(zip(base["samples"], actual["samples"]), 1):
        if a[:2]+a[5:] != b[:2]+b[5:] or a[2]+a[3] != b[2]+b[3]:
            raise ValueError("service or payroll drift")
        if minute in expected["horizons"]:
            snap = expected["horizons"][minute]
            if [snap["cash"], snap["debt"]] != [b[4], b[3]]:
                raise ValueError("balance mismatch")
    if actual["xp"] != expected["horizons"][len(base["samples"])]["xp"]:
        raise ValueError("reward drift")


def verify_sales(source, revision, prices):
    sale = read(source / "resale.json")
    entries = [x for x in sale["catalog"] if not x.get("hidden") and x["kind"] != "register"]
    if sale["revision"] != revision or sale["failures"] or audit_sales(sale["events"]):
        raise ValueError("resale mismatch")
    if {x["kind"]: x["price"] for x in entries} != prices or len(sale["events"]) != 4*len(entries):
        raise ValueError("incomplete catalog")
    for i, entry in enumerate(entries):
        events = sale["events"][4*i:4*i+4]
        if [x[1] for x in events] != ["buy", "sell", "buy", "undo"] or any(
                events[j][2] != entry["price"] for j in (0, 2)):
            raise ValueError("display and charge differ")
    return sale["catalog"]


def qualify(source, long_source, out, candidate=None, alternative=None):
    refs = references()
    rows = {}
    for path in source.glob("*-*.json"):
        row = read(path)
        audit(row)
        seed, name = row["seed"], row["layout"]
        group = rows.setdefault(seed, {})
        if name in group or len(row["samples"]) != 60:
            raise ValueError("duplicate or short scenario")
        group[name] = row
    if 0 not in rows or len(rows) < 3 or any(set(group) != set(LAYOUTS) for group in rows.values()):
        raise ValueError("incomplete sweep")
    controls = [read(long_source / f"{k}-0.json") for k in ("starter", "seat")]
    for control in controls:
        audit(control)
        if control["samples"][:60] != rows[0][control["layout"]]["samples"]:
            raise ValueError("unmatched opening trace")
    if len({r["revision"] for group in rows.values() for r in group.values()} |
           {x["revision"] for x in controls}) != 1:
        raise ValueError("mixed source")
    starters = [group["starter"] for group in rows.values()]
    window = seat_window(starters, [controls])
    policy = dict(POLICIES["A"], compression_percent="12.5")
    quotes = prices(starters[0]["catalog"], policy, refs, {"table_set": window})
    catalog = {k: q["suggested"] for k,q in quotes.items()}
    if any(v % denomination(v) for v in catalog.values()):
        raise ValueError("off-grid")
    family = [catalog[k] for k in ("table_set","table_set_cottage","table_set_retro","table_set_refined")]
    if sorted(set(family)) != family:
        raise ValueError("style inversion")
    # Building units are normalized by function. Keep one distinct step per floor tier.
    floors = {"warm_oak": retail(8, Window(1, 9)), "cream_tile": retail(10),
              "sage_tile": retail(12, Window(11, 99))}
    config = dict(catalog=catalog, floors=floors, curve=policy["curve"], reward=policy["xp"],
                  goals=["starter", "plant", "table_set", "bookshelf", "stove", "parcel"])
    costs = {**catalog, **floors, "half_wall": 35, "wall": 55, "door": 40, "window": 30,
             "chef": 2800, "waiter": 2200, "cleaner": 1800, "parking": 50000}
    for p in starters[0]["parcels"]:
        costs["parcel_" + p["id"]] = p["cost"]
    if any(price % denomination(price) for price in costs.values()):
        raise ValueError("non-retail catalog quote")
    revision = starters[0]["revision"]
    live = verify_sales(source, revision, {k: q["live"] for k, q in quotes.items()})
    if candidate:
        if config != read(Path(__file__).parents[2] / "tests/fixtures/economy-policy.json"):
            raise ValueError("policy fixture drift")
        rounded = verify_sales(candidate, revision, catalog)
    if alternative:
        alternate = verify_sales(alternative, revision, dict(catalog, table_set=800))
    cases = {}
    for seed, group in rows.items():
        base = group["starter"]
        scenario = {}
        for amount in sorted({800, 827, 850, catalog["table_set"]}):
            profile = dict(catalog, table_set=amount)
            runs = {k: replay(r, policy, profile) for k,r in group.items()}
            for name, row in group.items():
                if row["catalog"] != live or row["xp"] != 0:
                    raise ValueError("invalid live control")
                path = f"{name}-{seed}.json"
                if candidate and amount == catalog["table_set"]:
                    verify_pair(row, read(candidate / path), runs[name], rounded)
                if alternative and amount == 800 and name == "seat":
                    verify_pair(row, read(alternative / path), runs[name], alternate)
            parcel = min(p["cost"] for p in base["parcels"] if p["unlocked"])
            plan = strategy(["table_set", "parcel"], group, profile, parcel)
            delta = (controls[1]["samples"][-1][4]-controls[1]["start"]
                     - controls[0]["samples"][-1][4]+controls[0]["start"])
            scenario[amount] = dict(first=plan["purchases"], payback_5h=round(300*amount/delta, 3),
                                    payback_1h=returns(runs["starter"],runs["seat"])["minutes"],
                                    eligible=window.accepts(amount) and amount % denomination(amount) == 0,
                                    returns={k: returns(runs[v], runs[k]) for k,v in PAIRS.items()},
                                    strategies={k: strategy(seq, group, profile, parcel) for k,seq in
                                        dict(save=["parcel"], decorate=["plant","table_set","parcel"],
                                             collect=["table_set_refined","parcel"]).items()},
                                    layouts=runs)
        cases[seed] = scenario
    opportunities = {}
    for name, cost in costs.items():
        opportunities[name] = dict(price=cost,
            minutes=[affordability(cost,r["samples"],r["start"]) for r in starters],
            # No imaginary output uplift. This is the hurdle for a 5-hour payback.
            required_gain_per_hour=str(Fraction(cost, 5)),
            post_purchase_cash_100h=[r["start"]+100*(r["samples"][-1][4]-r["start"])-cost
                                     for r in starters])
    out.mkdir(parents=True, exist_ok=True)
    (out / "policy.json").write_text(json.dumps(config, indent=2))
    evidence = dict(source=starters[0]["revision"], quotes=quotes, window=vars(window),
                    opportunities=opportunities, cases=cases, candidate_checked=bool(candidate),
                    alternative_checked=bool(alternative))
    (out / "retail.json").write_text(json.dumps(evidence, indent=2))
    print(window, catalog, floors)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "long_source", "out"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--candidate", type=Path)
    parser.add_argument("--alternative", type=Path)
    qualify(**vars(parser.parse_args()))

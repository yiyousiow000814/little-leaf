"""Run python -m tools.qualification.economy_report RECEIPTS OUTPUT."""
import argparse
import json
from pathlib import Path
from statistics import median

from .economy import MEAL, POLICIES, RESERVE, audit, audit_sales, prices, reconcile_long, references, replay
from .economy_probe import LAYOUTS

PAIRS = {"seat": "starter", "far": "starter", "stove": "seat", "chef": "stove",
         "waiter": "seat", "land": "seat", "decor": "starter", "mature": "chef", "team": "mature", "cleaner": "mature"}


def returns(before, after):
    cost = after["capex"] + after["fees"] - before["capex"] - before["fees"]
    delta = after["net"] - before["net"]
    expense = after["wages"] - before["wages"]
    payback = round(60 * cost / delta, 2) if delta > 0 else None
    flag = "no return" if payback is None else "short" if payback < 10 else "long" if payback > 300 else "within"
    return dict(cost=cost, gross_delta=delta + expense, wage_delta=expense, net_delta=delta,
                minutes=payback, flag=flag)


def strategy(sequence, runs, price, parcel):
    # A change of layout starts its measured hour again, so this is a conservative
    # cold-start scenario, not a continuous production trace.
    minute = age = basis = 0
    wallet = 1200
    layout = "starter"
    purchases = []
    for minute in range(601):
        if sequence:
            item = sequence[0]
            cost = parcel if item == "parcel" else price[item]
            if wallet >= RESERVE + cost:
                wallet -= cost
                basis += cost
                purchases.append([item, minute, wallet])
                sequence = sequence[1:]
                if item.startswith("table_set"):
                    layout, age = "seat", 0
                elif item == "parcel":
                    break
        if minute == 600:
            break
        data = runs[layout]["samples"]
        i = age % 60
        wallet += data[i][4] - (data[i-1][4] if i else runs[layout]["start"])
        age += 1
    return dict(purchases=purchases, cash=wallet, basis=basis, reached=not sequence)


def analyze(rows, policy):
    refs = references()
    bands = prices(rows["starter"]["catalog"], policy, refs)
    price = {k: v["suggested"] for k, v in bands.items()}
    runs = {k: replay(row, policy, price) for k, row in rows.items()}
    roi = {k: returns(runs[parent], runs[k]) for k, parent in PAIRS.items()}
    parcel = min(p["cost"] for p in rows["starter"]["parcels"] if p["unlocked"])
    plans = {"direct": ["parcel"], "efficiency": ["table_set", "parcel"],
             "decor": ["plant", "table_set", "parcel"], "collection": ["table_set_refined", "parcel"]}
    paths = {k: strategy(plan, rows, price, parcel) for k, plan in plans.items()}
    starter = runs["starter"]
    debt = runs["debt"]["first"]
    flags = []
    if starter["net"] <= 0:
        flags.append("starter loss")
    if "debt" not in debt or "recovered" not in debt or runs["debt"]["horizons"][60]["debt"]:
        flags.append("debt not recovered")
    if starter["first"].get("seat", 601) > 10:
        flags.append("first seat outside ten minutes")
    if "parcel" not in starter["first"]:
        flags.append("parcel unreachable within horizon")
    if "all_land" in runs["mature"]["first"]:
        flags.append("mature surplus can fund every parcel within horizon")
    if all(roi["seat"]["net_delta"] > roi[x]["net_delta"] for x in ("waiter", "stove", "land")):
        flags.append("seat leads tested alternatives in net gain")
    return dict(prices=bands, runs=runs, returns=roi, strategies=paths, flags=flags,
                arrival_seconds=rows["starter"]["payments"][0][0] / 10 if rows["starter"]["payments"] else None)


def summarize(group):
    def spread(values):
        return f"{median(values):g} [{min(values):g}, {max(values):g}]"

    lines = ["# Economy calibration", "",
             "Median [minimum, maximum] across opening phases. Minutes use a 500-coin reserve.",
             "First hour measured. Later hours repeat each layout. Current XP is disabled.", "",
             "| Metric | Current | A | B | Interpretation |", "|---|---|---|---|---|"]
    metrics = [
        ("First payment (s)", lambda r: r["arrival_seconds"], "Opening phase sensitivity"),
        ("Revenue/h", lambda r: r["runs"]["starter"]["horizons"][60]["gross"], "One seat"),
        ("Net/h", lambda r: r["runs"]["starter"]["net"], "After wages"),
        ("First seat", lambda r: r["runs"]["starter"]["first"].get("seat"), "Minutes to afford"),
        ("First parcel", lambda r: r["strategies"]["efficiency"]["purchases"][-1][1]
         if r["strategies"]["efficiency"]["reached"] else None, "Buy seat then save"),
        ("Seat payback", lambda r: r["returns"]["seat"]["minutes"], "Minutes at hourly gain"),
        ("Stove payback", lambda r: r["returns"]["stove"]["minutes"], "Second stove alone"),
        ("Waiter payback", lambda r: r["returns"]["waiter"]["minutes"], "Two-seat layout"),
        ("Cash at 1h", lambda r: r["runs"]["seat"]["horizons"][60]["cash"], "Seat bought at opening"),
        ("Wealth at 1h", lambda r: r["runs"]["seat"]["horizons"][60]["wealth"], "Cash + new basis less debt"),
        ("Reserve surplus", lambda r: 1200 - r["prices"]["table_set"]["suggested"] - RESERVE, "Immediate purchase"),
        ("Debt recovery", lambda r: r["runs"]["debt"]["first"].get("recovered"), "First clear minute from zero"),
        ("Starter L6", lambda r: r["runs"]["starter"]["first"].get("level_6"), "Minutes"),
        ("Mature L6", lambda r: r["runs"]["mature"]["first"].get("level_6"), "Minutes"),
        ("Garden goal", lambda r: r["runs"]["starter"]["first"].get("garden expansion"), "Level and money"),
        ("Choices at 1h", lambda r: r["runs"]["starter"]["horizons"][60]["choices"], "Affordable catalog entries"),
        ("Payment discrepancies", lambda r: 0, "Audit aborts on first error. See separate exploit suite")]
    for name, get, note in metrics:
        cells = []
        for key in POLICIES:
            values = [get(seed[key]) for seed in group]
            cells.append(spread(values) if None not in values else "n/a or not reached")
        lines.append("| " + " | ".join([name, *cells, note]) + " |")
    return "\n".join(lines) + "\n"


def report(source, out, long_source=None):
    sales = json.loads((source / "resale.json").read_text(encoding="utf-8"))
    products = [x for x in sales["catalog"] if not x.get("hidden") and x["kind"] != "register"]
    if sales["failures"] or len(sales["events"]) != 4 * len(products) or audit_sales(sales["events"]):
        raise ValueError("incomplete resale checks")
    data = {}
    revisions = {sales["revision"]}
    for path in source.glob("*.json"):
        if path.name == "resale.json":
            continue
        row = json.loads(path.read_text(encoding="utf-8"))
        if row["catalog"] != sales["catalog"]:
            raise ValueError("mixed catalog")
        revisions.add(row["revision"])
        rows = data.setdefault(row["seed"], {})
        if row["layout"] in rows:
            raise ValueError("duplicate scenario")
        rows[row["layout"]] = row
    if 0 not in data or len(revisions) != 1 or len(data) < 3 or any(set(rows) != set(LAYOUTS) for rows in data.values()):
        raise ValueError("incomplete or mixed evidence")
    result = []
    for seed, rows in sorted(data.items()):
        summary = {name: analyze(rows, policy) for name, policy in POLICIES.items()}
        summary["seed"] = seed
        summary["service"] = {}
        for name, r in rows.items():
            rate = audit(r)
            served, gross, _, _, _, generated, cleaned = r["samples"][-1]
            summary["service"][name] = dict(
                served=served, generated=generated, cleaned=cleaned, execution_ms=r["ms"],
                busy_share={k: round(v / (3600 * r["duty"][k]), 3) for k, v in r["busy"].items()},
                occupied_seconds=r["occupied"], sensitivity_net={
                    "wage_plus_10_percent": gross - rate * 66,
                    "ingredient_20": gross - 60 * rate - 20 * served,
                    "meal_180": 180 * served - 60 * rate,
                    "utility_1_per_minute": gross - 60 * (rate + 1)})
        result.append(summary)
    out.mkdir(exist_ok=True, parents=True)
    long_runs = {}
    if long_source:
        for name in ("starter", "seat"):
            long = json.loads((long_source / f"{name}-0.json").read_text(encoding="utf-8"))
            long_runs[name] = reconcile_long(data[0][name], long)
    lines = [summarize(result), f"Verified ordinary sale and undo for {len(products)} products.",
             "", "## Five-hour projection checks", ""]
    for key, check in long_runs.items():
        lines.append(f"- {key} paid {check['actual']} orders against {check['projected']} projected.")
    lines.extend(["", "## Opening phase zero", "",
                  "| Layout | Generated | Paid | Net/h | Busy waiter share |", "|---|---|---|---|---|"])
    baseline = next(r for r in result if r["seed"] == 0)
    for name, service in baseline["service"].items():
        net = baseline["current"]["runs"][name]["net"]
        busy = service["busy_share"].get("waiter", 0)
        lines.append(f"| {name} | {service['generated']} | {service['served']} | {net} | {busy:.1%} |")
    lines.extend(["", "## Purchases in minutes", ""])
    for key in POLICIES:
        for plan, path in baseline[key]["strategies"].items():
            steps = ", ".join(f"{item} at {minute}" for item, minute, _ in path["purchases"])
            lines.append(f"- {key} {plan} — {steps or 'none'}")
    lines.extend(["", "## Price screen", "", "| Product | Current | A low / mid / high | B low / mid / high |",
                  "|---|---|---|---|"])
    for item, info in baseline["current"]["prices"].items():
        a, b = [" / ".join(map(str, baseline[k]["prices"][item]["interval"])) for k in ("A", "B")]
        lines.append(f"| {item} | {info['live']} | {a} | {b} |")
    (out / "comparison.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out / "results.json").write_text(json.dumps(dict(revision=revisions.pop(), runs=result, long_runs=long_runs), indent=2),
                                      encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--long-source", type=Path)
    args = parser.parse_args()
    report(args.source, args.out, args.long_source)

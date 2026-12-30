"""Group B-class road contacts by 15 m connected components."""

from collections import deque
import csv
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/design/godot3d/small"
SOURCE = OUT / "rail_causes.csv"
CSV = OUT / "crossing_heights.csv"
MD = OUT / "crossing_heights.md"
FIELDS = ("X", "Z", "contacts", "max_height_m", "max_depth_m", "names")


def groups(rows):
    coords = [(Decimal(row["X"]), Decimal(row["Z"])) for row in rows]
    pending = set(range(len(rows)))
    components = []
    while pending:
        start = min(pending)
        pending.remove(start)
        queue = deque([start])
        members = [start]
        while queue:
            i = queue.popleft()
            x, z = coords[i]
            neighbors = [j for j in sorted(pending)
                         if (x - coords[j][0]) ** 2 + (z - coords[j][1]) ** 2 <= 225]
            for j in neighbors:
                pending.remove(j)
                queue.append(j)
                members.append(j)
        components.append(sorted(members))
    return components


def summarize(rows):
    n = len(rows)
    return {
        "X": f"{sum(Decimal(r['X']) for r in rows) / n:.6f}",
        "Z": f"{sum(Decimal(r['Z']) for r in rows) / n:.6f}",
        "contacts": n,
        "max_height_m": max(Decimal(r["max_height_m"]) for r in rows),
        "max_depth_m": max(Decimal(r["max_depth_m"]) for r in rows),
        "names": ";".join(sorted({r["name"] for r in rows})),
    }


def main():
    with SOURCE.open(encoding="utf-8-sig", newline="") as source:
        rows = [row for row in csv.DictReader(source) if row["answer"] == "B"]
    components = groups(rows)
    counts = sum(len(c) for c in components)
    if sorted(i for component in components for i in component) != list(range(len(rows))):
        raise ValueError("Components do not partition the source rows")
    result = sorted((summarize([rows[i] for i in c]) for c in components),
                    key=lambda row: (-row["max_height_m"], Decimal(row["X"]), Decimal(row["Z"])))
    print(f"B contact groups: {len(rows)}")
    print(f"Crossings: {len(result)}")
    print(f"Represented contacts: {counts}")
    if result:
        top = result[0]
        print(f"Highest crossing: {top['max_height_m']} m at X {top['X']}, Z {top['Z']}")
    if (len(result), len(rows), counts) != (19, 77, 77):
        raise ValueError("Expected 19 crossings and 77 contacts; no report written")
    with CSV.open("w", encoding="utf-8-sig", newline="") as report:
        writer = csv.DictWriter(report, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(result)
    lines = ["# Level crossing surface heights", "",
             "Height is measured from the top of the rail; the road surface should be level with the rail.",
             "", "Source: [classified rail contacts](rail_causes.csv).",
             "Full data: [crossing heights CSV](crossing_heights.csv).", "",
             "| " + " | ".join(FIELDS) + " |",
             "| ---: | ---: | ---: | ---: | ---: | --- |"]
    lines.extend("| " + " | ".join(str(row[key]) for key in FIELDS) + " |" for row in result)
    MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

"""Summarize the rail envelope contacts without changing source data."""

from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "docs/design/godot3d/homes/rail36/envelope/contacts.csv"
OUTPUT = ROOT / "docs/design/godot3d/small"
EXCLUDED = {"线路尽头车挡", "远景替身", "轨道与附属"}
LIMIT_SQUARED = Decimal(20) ** 2
FIELDS = ("category", "name", "X", "Z", "tracks", "segments",
          "max_height_m", "max_depth_m")


@dataclass(frozen=True)
class Contact:
    index: int
    category: str
    name: str
    track: str
    x: Decimal
    z: Decimal
    height: Decimal
    depth: Decimal


def squared_distance(a, b):
    return (a.x - b.x) ** 2 + (a.z - b.z) ** 2


def cluster(contacts):
    """Complete-link clustering: every pair in a group is at most 20 m apart.

    Merge the closest eligible pair of groups first, using the maximum
    cross-group distance. Break ties by original input row order.
    """
    groups = [(contact,) for contact in contacts]
    while True:
        best = None
        for i, j in combinations(range(len(groups)), 2):
            distance = max(squared_distance(a, b)
                           for a in groups[i] for b in groups[j])
            if distance <= LIMIT_SQUARED:
                key = (distance, groups[i][0].index, groups[j][0].index, i, j)
                if best is None or key < best:
                    best = key
        if best is None:
            return groups
        i, j = best[-2:]
        groups[i] = tuple(sorted(groups[i] + groups[j], key=lambda c: c.index))
        del groups[j]


def load_contacts():
    with SOURCE.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    if len(rows) != 2327:
        raise ValueError(f"Expected 2327 source rows, found {len(rows)}")
    high = [(i, row) for i, row in enumerate(rows)
            if Decimal(row["段内最高米"]) > Decimal("0.15")]
    print(f"Above 0.15 m: {len(high)}")
    if len(high) != 577:
        raise ValueError("Expected 577 rows above 0.15 m")
    retained = [(i, row) for i, row in high if row["分类"] not in EXCLUDED]
    print(f"After category exclusions: {len(retained)}")
    if len(retained) != 271:
        raise ValueError("Expected 271 rows after category exclusions")
    return [
        Contact(i, row["分类"], row["对象与表面"].split("#", 1)[0],
                row["轨道序号"], Decimal(row["接触X"]),
                Decimal(row["接触Z"]), Decimal(row["段内最高米"]),
                Decimal(row["见证点内深米"]))
        for i, row in retained
    ]


def group_contacts(contacts):
    by_name = defaultdict(list)
    for contact in contacts:
        by_name[contact.category, contact.name].append(contact)
    groups = [g for key in sorted(by_name)
              for g in cluster(by_name[key])]
    if sorted(c.index for g in groups for c in g) != sorted(c.index for c in contacts):
        raise ValueError("Grouping lost or duplicated source rows")
    for g in groups:
        if any(squared_distance(a, b) > LIMIT_SQUARED
               for a, b in combinations(g, 2)):
            raise ValueError("A group exceeds the 20 m pairwise limit")
    return groups


def summarize(group):
    # Preserve a measured position, selecting the deepest witness contact.
    point = min(group, key=lambda c: (-c.depth, c.index))
    return {
        "category": point.category, "name": point.name,
        "X": point.x, "Z": point.z,
        "tracks": len({c.track for c in group}), "segments": len(group),
        "max_height_m": max(c.height for c in group),
        "max_depth_m": point.depth,
    }


def write_reports(rows):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with (OUTPUT / "rail_contacts.csv").open("w", encoding="utf-8-sig", newline="") as report:
        writer = csv.DictWriter(report, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    counts = Counter(row["category"] for row in rows)
    lines = [
        "# Rail envelope contact summary", "",
        "Source: [original contacts](../homes/rail36/envelope/contacts.csv).",
        "See the [grouped CSV](rail_contacts.csv) for all groups.", "",
        "Source segments: 2,327. Above 0.15 m: 577. After exclusions: 271.",
        f"Grouped rows: {len(rows)}. Represented segments: {sum(r['segments'] for r in rows)}.",
        "",
        "Groups share the same category and object name (before #). "
        "Every pair of contact points within a group is at most 20 m apart "
        "in the X/Z plane. Closest complete-link groups merge first; ties use "
        "source order. X/Z are the recorded deepest witness point, not an average. "
        "Track counts use distinct track IDs. Height and depth are separate maxima.",
        "", "## Groups by category", "", "| Category | Groups |", "| --- | ---: |",
    ]
    lines.extend(f"| {category} | {count} |"
                 for category, count in sorted(counts.items()))
    lines.extend(["", "## 20 groups with greatest inner depth", "",
                  "| " + " | ".join(FIELDS) + " |",
                  "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"])
    lines.extend("| " + " | ".join(str(row[field]) for field in FIELDS) + " |"
                 for row in rows[:20])
    (OUTPUT / "rail_contacts.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    contacts = load_contacts()
    groups = group_contacts(contacts)
    rows = sorted((summarize(g) for g in groups),
                  key=lambda r: (-r["max_depth_m"], r["category"], r["name"],
                                 r["X"], r["Z"]))
    count = sum(row["segments"] for row in rows)
    if count != 271:
        raise ValueError(f"Expected 271 represented segments, found {count}")
    write_reports(rows)
    print(f"Grouped rows: {len(rows)}")
    print(f"Represented segments: {count}")


if __name__ == "__main__":
    main()

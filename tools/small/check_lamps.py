"""List close lamp pairs and duplicate identifiers without moving lamps."""

from collections import defaultdict
import csv
from decimal import Decimal
from itertools import combinations, product
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "game/terrain/places/world_lamps.json"
OUTPUT = ROOT / "docs/design/godot3d/small/lamps.csv"
RADIUS = 4


def distance_squared(a, b):
    return (a[0] - b[0]) ** 2 + (a[2] - b[2]) ** 2


def close_pairs(lamps):
    """Compare each lamp against prior entries in its nine neighboring cells."""
    cells = defaultdict(list)
    pairs = []
    for i, lamp in enumerate(lamps):
        x, _, z = lamp[:3]
        cx, cz = math.floor(x / RADIUS), math.floor(z / RADIUS)
        for dx, dz in product((-1, 0, 1), repeat=2):
            for j in cells[cx + dx, cz + dz]:
                d2 = distance_squared(lamps[j], lamp)
                if d2 <= RADIUS ** 2:
                    pairs.append((d2, j, i))
        cells[cx, cz].append(i)
    return sorted(pairs)


def duplicate_pairs(lamps):
    by_id = defaultdict(list)
    for i, lamp in enumerate(lamps):
        by_id[lamp[-1]].append(i)
    repeated = {key: ids for key, ids in by_id.items() if len(ids) > 1}
    pairs = [(distance_squared(lamps[i], lamps[j]), i, j)
             for ids in repeated.values() for i, j in combinations(ids, 2)]
    return len(repeated), sorted(pairs, key=lambda entry: (lamps[entry[1]][-1], entry))


def report_row(lamps, pair, note=""):
    d2, i, j = pair
    a, b = lamps[i], lamps[j]
    return (a[-1], b[-1], a[0], a[2], b[0], b[2],
            f"{Decimal(d2).sqrt():.6f}", f"{abs(a[1] - b[1]):.6f}", note)


def main():
    with SOURCE.open(encoding="utf-8-sig") as source:
        data = json.load(source, parse_float=Decimal)
    new, old = data["new"], data["old"]
    print(f"New lamps: {len(new)}")
    print(f"Old lamps: {len(old)}")
    if (len(new), len(old)) != (2703, 3965):
        raise ValueError("Expected 2703 new and 3965 old lamps")
    lamps = new + old
    pairs = close_pairs(lamps)
    within_one = sum(d2 <= 1 for d2, _, _ in pairs)
    repeated, duplicates = duplicate_pairs(lamps)
    print(f"Pairs within 4 m: {len(pairs)}")
    print(f"Pairs within 1 m: {within_one}")
    print(f"Duplicate identifiers: {repeated}")
    if len(pairs) != 16 or within_one != 2:
        raise ValueError("Expected 16 pairs within 4 m and two within 1 m")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", encoding="utf-8-sig", newline="") as report:
        writer = csv.writer(report, lineterminator="\n")
        writer.writerow(("id_1", "id_2", "X_1", "Z_1", "X_2", "Z_2",
                         "distance_m", "height_difference_m", "note"))
        writer.writerows(report_row(lamps, pair) for pair in pairs)
        writer.writerows(report_row(lamps, pair, "编号重复") for pair in duplicates)


if __name__ == "__main__":
    main()

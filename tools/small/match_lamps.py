"""Match existing world lamps to authored styles without editing the game."""

import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from itertools import product
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORLD = ROOT / "game/terrain/places/world_lamps.json"
CURRENT = ROOT / "game/terrain/places/lamp_styles.json"
OUT = ROOT / "docs/design/godot3d/small"
EXPECTED = {"styled": 5999, "挂墙": 27, "没有款式": 587,
            "2 米内找不到": 1, "skip": 54}


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"), parse_float=Decimal)


def cell(x, z):
    return math.floor(Decimal(x) / 2), math.floor(Decimal(z) / 2)


def design_index(folder, kinds):
    files = sorted(folder.rglob("小物件.geojson"))
    model_lines = (folder / "有模型的款式.txt").read_text(encoding="utf-8-sig").splitlines()
    if len(files) != 147 or len(model_lines) != 63:
        raise ValueError(f"Expected 147 design files and 63 model lines; got {len(files)}, {len(model_lines)}")
    models = set(model_lines)
    cells = defaultdict(list)
    invalid = Counter()
    for path in files:
        for index, feature in enumerate(load(path)["features"]):
            props = feature["properties"]
            if props.get("kind") not in kinds:
                continue
            geometry = feature["geometry"]
            if geometry["type"] != "Point":
                raise ValueError(f"Non-point lamp in {path}, feature {index}")
            style = props.get("style")
            if style and style not in models:
                invalid[style] += 1
                continue
            x, z = geometry["coordinates"][:2]
            cells[cell(x, z)].append((path.relative_to(folder).as_posix(), index, x, z, props))
    if set(invalid) != {"白鹤城_大街", "枫林城_大街"}:
        raise ValueError(f"Unexpected invalid styles: {dict(invalid)}")
    print(f"Design small-object files: {len(files)}")
    print(f"Model names: {len(model_lines)}")
    for name, count in sorted(invalid.items()):
        print(f"Excluded invalid style {name}: {count}")
    return cells


def nearest(cells, x, z):
    cx, cz = cell(x, z)
    candidates = []
    for dx, dz in product((-1, 0, 1), repeat=2):
        for path, i, u, v, props in cells[cx + dx, cz + dz]:
            d2 = (Decimal(x) - u) ** 2 + (Decimal(z) - v) ** 2
            if d2 <= 4:
                candidates.append((d2, path, i, props))
    if not candidates:
        return None
    return min(candidates, key=lambda item: item[:3])[3]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("design", type=Path)
    args = parser.parse_args()
    data = load(WORLD)
    new, old = data["new"], data["old"]
    lamps = new + old
    if (len(new), len(old)) != (2703, 3965) or len({row[-1] for row in lamps}) != 6668:
        raise ValueError("Unexpected game lamp counts or duplicated identifiers")
    cells = design_index(args.design, set(data["kinds"]))
    skips = set(data["skip"])
    styles = {}
    remaining = []
    counts = Counter()
    for lamp in sorted(lamps, key=lambda row: row[-1]):
        x, _, z = lamp[:3]
        id_ = lamp[-1]
        props = None
        if id_ in skips:
            reason = "skip"
        else:
            props = nearest(cells, x, z)
            if props is None:
                reason = "2 米内找不到"
            elif props.get("on_wall"):
                reason = "挂墙"
            elif not props.get("style"):
                reason = "没有款式"
            else:
                reason = "styled"
        counts[reason] += 1
        if reason == "styled":
            styles[str(id_)] = [props["style"], props["face"]]
        else:
            remaining.append((id_, x, z, reason, (props or {}).get("style", ""),
                              (props or {}).get("face", "")))

    for reason, expected in EXPECTED.items():
        print(f"{reason}: {counts[reason]}")
    print(f"Total lamps: {sum(counts.values())}")
    current = load(CURRENT)
    matches = sum(styles.get(id_) == value for id_, value in current.items())
    print(f"Existing style/heading matches: {matches}/{len(current)}")
    if dict(counts) != EXPECTED or sum(counts.values()) != 6668 or (matches, len(current)) != (98, 98):
        raise ValueError("Counts differ from the task's expected results; no reports written")

    OUT.mkdir(parents=True, exist_ok=True)
    # Preserve the numeric ordering and exact shape of the current mapping.
    output = {id_: [style, float(heading)] for id_, (style, heading) in styles.items()}
    (OUT / "lamp_styles_all.json").write_text(
        json.dumps(output, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    with (OUT / "lamp_styles_left.csv").open("w", encoding="utf-8-sig", newline="") as report:
        writer = csv.writer(report, lineterminator="\n")
        writer.writerow(("id", "X", "Z", "reason", "style", "heading"))
        writer.writerows(remaining)


if __name__ == "__main__":
    main()

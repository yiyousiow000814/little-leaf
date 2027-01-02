"""Register installed styles and exact old-pole removal intervals."""

from collections import Counter
import csv
import io
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
DESIGN = ROOT / "docs/design/godot3d/small/lamp_styles_all.json"
WORLD = ROOT / "game/terrain/places/world_lamps.json"
STYLES = ROOT / "game/terrain/places/lamp_styles.json"
SHIFTS = ROOT / "game/terrain/places/lamp_shifts.json"
STYLE_SHIFTS = ROOT / "game/terrain/places/lamp_shifts_styles.json"
NOT_REPLACED = ROOT / "docs/design/godot3d/small/lamps_not_replaced.csv"
INSTALLED = {
    "小叶镇_大街_高", "小叶镇_大街_低",
    "星川_步行街_高", "星川_步行街_低",
    "灯河港_街上_高", "灯河港_街上_低",
}
EXPECTED = {"leaf": 502, "star": 459, "fogport": 51}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def register_new(design, world, data):
    new = {str(lamp[-1]): lamp for lamp in world["new"]}
    if len(new) != len(world["new"]):
        raise ValueError("Duplicate identifiers in new placements")
    if any(value[0] not in INSTALLED for value in data.values()):
        raise ValueError("Current registration contains a style outside the installed six")
    eligible = {key: value for key, value in design.items()
                if key in new and value[0] in INSTALLED}
    additions = {key: eligible[key] for key in sorted(eligible, key=int) if key not in data}
    counts = Counter(new[key][6] for key in additions)
    print(f"Added lamps: {len(additions)}")
    for region in EXPECTED:
        print(f"{region}: {counts[region]}")
    print(f"Total registered lamps: {len(data) + len(additions)}")
    print(f"Installed styles in final map: {len({v[0] for v in (*data.values(), *additions.values())})}")
    if len(data) == 98:
        if len(additions) != 1012 or counts != EXPECTED:
            raise ValueError("Expected 1,012 additions with the specified regional counts")
    elif len(data) == 1110:
        if additions:
            raise ValueError("Expected no additions on a repeated run")
    else:
        raise ValueError(f"Unexpected registered lamp count: {len(data)}")
    if len(data) + len(additions) != 1110:
        raise ValueError("Expected 1,110 registered lamps")
    if any(data[key] != eligible[key] for key in data.keys() & eligible.keys()):
        raise ValueError("Registered new lamp style or heading differs from the design")
    data.update(additions)
    if set(v[0] for v in data.values()) != INSTALLED:
        raise ValueError("Final map must contain exactly the installed six styles")
    return data


REGION_TRIANGLES = {"leaf": 98, "star": 282, "fogport": 270}
EXPECTED_GROUPS = {
    "A": {"leaf": 325, "star": 118, "fogport": 6},
    "B": {"leaf": 242, "star": 196, "fogport": 26},
    "C": {"leaf": 4, "star": 7, "fogport": 123},
}


def verify_intervals(shifts, style_shifts, styles):
    for path in shifts.keys() | style_shifts.keys():
        regular = shifts.get(path, {})
        optional = style_shifts.get(path, {})
        for at in regular.keys() | optional.keys():
            records = [table[at] for table in (regular, optional) if at in table]
            total = records[0][0]
            if any(record[0] != total for record in records):
                raise ValueError(f"Different triangle totals: {path}:{at}")
            intervals = sorted(
                (row[0], row[1]) for record in records for row in record[1]
            )
            end = 0
            for start, count in intervals:
                if start < 0 or count <= 0 or start + count > total:
                    raise ValueError(f"Interval outside triangle total: {path}:{at}")
                if start < end:
                    raise ValueError(f"Overlapping intervals: {path}:{at}")
                end = start + count
            for _, _, lamp_id, _ in optional.get(at, [total, []])[1]:
                if str(lamp_id) not in styles:
                    raise ValueError(f"Style interval has no registered lamp: {lamp_id}")


def register_old(design, world, data, shifts, style_shifts, repeated):
    old = {str(lamp[-1]): lamp for lamp in world["old"]}
    if len(old) != len(world["old"]):
        raise ValueError("Duplicate identifiers in old placements")
    eligible = {
        key: old[key] for key, value in design.items()
        if key in old and key not in data and value[0] in INSTALLED
    }
    print(f"Eligible old lamps: {len(eligible)}")
    if len(eligible) != 1047:
        raise ValueError("Expected 1,047 eligible old lamps")
    counts = Counter()
    for cells in shifts.values():
        for _, rows in cells.values():
            for _, count, lamp_id, _ in rows:
                counts[str(lamp_id)] += count

    # Use the existing geometry matching function without running its generator.
    sys.dont_write_bytecode = True
    sys.path.insert(0, "tools/country")
    import lamp_shifts
    grouped = lamp_shifts.collect({
        int(key): row for key, row in eligible.items() if key not in counts
    })

    groups = {name: Counter() for name in EXPECTED_GROUPS}
    replacements = {}
    new_segments = []
    rejected = []
    for key in sorted(eligible, key=int):
        row = eligible[key]
        region = row[6]
        in_shifts = key in counts
        spans = grouped.get(int(key), []) if not in_shifts else []
        found = counts[key] if in_shifts else sum(span[4] for span in spans)
        if found != REGION_TRIANGLES[region]:
            groups["C"][region] += 1
            rejected.append([key, region, row[0], row[2], design[key][0], found])
            continue
        groups["A" if in_shifts else "B"][region] += 1
        replacements[key] = design[key]
        if not in_shifts:
            new_segments.extend(
                (path, str(at), total, [start, count, int(key), []])
                for path, at, total, start, count, _, _ in spans
            )

    for name, counts_by_region in groups.items():
        print(f"Group {name}: " + ", ".join(
            f"{region}: {counts_by_region[region]}" for region in REGION_TRIANGLES
        ) + f", total: {sum(counts_by_region.values())}")
    print(f"Group B segments: {len(new_segments)}")
    print(f"Total registered lamps: {len(data) + len(replacements)}")
    if groups != EXPECTED_GROUPS:
        raise ValueError("Old lamp group counts differ from the specified counts")
    if len(new_segments) != 931 or len(data) + len(replacements) != 2023:
        raise ValueError("Expected 931 group B segments and 2,023 registered lamps")

    for path, at, total, segment in new_segments:
        record = style_shifts.setdefault(path, {}).setdefault(at, [total, []])
        if record[0] != total:
            raise ValueError(f"Different triangle totals: {path}:{at}")
        if repeated:
            if segment not in record[1]:
                raise ValueError(f"Missing previously added style interval: {path}:{at}")
        else:
            if segment in record[1]:
                raise ValueError(f"Style interval already exists: {path}:{at}")
            record[1].append(segment)
            record[1].sort(key=lambda row: row[0])
    data.update(replacements)
    verify_intervals(shifts, style_shifts, data)
    print("Combined intervals do not overlap: PASS")
    print("Matching triangle totals and interval bounds: PASS")
    print("Every style interval has a registered lamp: PASS")

    report = io.StringIO(newline="")
    writer = csv.writer(report, lineterminator="\n")
    writer.writerow(["id", "region", "X", "Z", "style", "found_triangles"])
    writer.writerows(rejected)
    return data, style_shifts, report.getvalue()


def main():
    design = read(DESIGN)
    world = read(WORLD)
    original = read(STYLES)
    repeated = len(original) == 2023
    # The previous 1,110 registrations are kept in their original order.
    # On reruns, reconstruct that prefix and verify the complete result.
    data = dict(list(original.items())[:1110]) if repeated else dict(original)
    data = register_new(design, world, data)
    shifts = read(SHIFTS)
    optional = read(STYLE_SHIFTS) if STYLE_SHIFTS.exists() else {}
    data, optional, report = register_old(design, world, data, shifts, optional, repeated)
    if repeated and list(data.items()) != list(original.items()):
        raise ValueError("Repeated run would change the existing lamp registrations")

    # All count and interval checks pass before writing any output.
    STYLES.write_bytes((json.dumps(data, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    STYLE_SHIFTS.write_bytes((json.dumps(optional, separators=(",", ":")) + "\n").encode("utf-8"))
    NOT_REPLACED.write_bytes(report.encode("utf-8-sig"))


if __name__ == "__main__":
    main()

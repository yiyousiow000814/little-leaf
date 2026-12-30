"""Compare authored and game traffic signals by nearest X/Z position."""

import csv
from decimal import Decimal
import json
import math
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
DESIGN_REF = "origin/claude/project-thread-apkqn2"
DESIGN_DIR = "docs/design/world/codex/共用/红绿灯"
DESIGN_FILES = ("每个路口用哪一款.json", "三处用哪一款.json")
GAME = ROOT / "game/terrain/places/signal_moves.json"
OUTPUT = ROOT / "docs/design/godot3d/small/signals.csv"
LIMIT_SQUARED = Decimal("0.3") ** 2


def read_design():
    records = []
    for filename in DESIGN_FILES:
        content = subprocess.check_output(
            ["git", "show", f"{DESIGN_REF}:{DESIGN_DIR}/{filename}"], cwd=ROOT
        )
        data = json.loads(content.decode("utf-8-sig"), parse_float=Decimal)
        records.extend((filename, i, signal)
                       for i, signal in enumerate(data["红绿灯"], 1))
    return records


def angle_difference_degrees(a, b):
    # Both source angles are Godot rotation.y in radians.
    return abs(math.degrees((float(a) - float(b) + math.pi)
                            % (2 * math.pi) - math.pi))


def squared_distance(point, site):
    return (point[0] - site[0]) ** 2 + (point[1] - site[2]) ** 2


def main():
    design = read_design()
    with GAME.open(encoding="utf-8-sig") as source:
        sites = json.load(source, parse_float=Decimal)["sites"]
    print(f"Design signals: {len(design)}")
    print(f"Game signals: {len(sites)}")
    if len(design) != 148 or len(sites) != 148:
        raise ValueError("Expected 148 design and 148 game signals")

    used = set()
    far = heading = kind = 0
    maximum = Decimal(0)
    differences = []
    for filename, row, signal in design:
        point = signal["点"]
        ranked = sorted((squared_distance(point, site), j)
                        for j, site in enumerate(sites))
        distance_sq, j = ranked[0]
        if ranked[1][0] == distance_sq:
            raise ValueError(f"Ambiguous nearest site: {filename}, row {row}")
        if j in used:
            raise ValueError(f"Game site {j + 1} matched more than once")
        used.add(j)
        site = sites[j]
        distance = Decimal(distance_sq).sqrt()
        maximum = max(maximum, distance)
        angle = angle_difference_degrees(signal["朝"], site[3])
        far_flag = distance_sq > LIMIT_SQUARED
        heading_flag = angle > 5
        kind_flag = signal["款"] != site[4]
        far += far_flag
        heading += heading_flag
        kind += kind_flag
        if far_flag or heading_flag or kind_flag:
            differences.append((filename, row, j + 1, *point, site[0], site[2],
                                f"{distance:.6f}", signal["朝"], site[3],
                                f"{angle:.6f}", signal["款"], site[4],
                                str(not kind_flag).lower()))

    print(f"Unique game matches: {len(used)}")
    print(f"Distance above 0.3 m: {far}")
    print(f"Maximum distance: {maximum:.6f} m")
    print(f"Heading difference above 5 degrees: {heading}")
    print(f"Model mismatches: {kind}")
    print(f"Reported differences: {len(differences)}")
    if len(used) != 148 or far != 7:
        raise ValueError("Expected 148 unique matches and seven moved signals")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", encoding="utf-8-sig", newline="") as report:
        writer = csv.writer(report, lineterminator="\n")
        writer.writerow(("design_file", "design_row", "game_row", "design_X",
                         "design_Z", "game_X", "game_Z", "distance_m",
                         "design_heading_rad", "game_heading_rad",
                         "heading_difference_deg", "design_model", "game_model",
                         "model_matches"))
        writer.writerows(differences)


if __name__ == "__main__":
    main()

"""Register installed lamp styles for lamps in the new-placement list only."""

from collections import Counter
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DESIGN = ROOT / "docs/design/godot3d/small/lamp_styles_all.json"
WORLD = ROOT / "game/terrain/places/world_lamps.json"
STYLES = ROOT / "game/terrain/places/lamp_styles.json"
INSTALLED = {
    "小叶镇_大街_高", "小叶镇_大街_低",
    "星川_步行街_高", "星川_步行街_低",
    "灯河港_街上_高", "灯河港_街上_低",
}
EXPECTED = {"leaf": 502, "star": 459, "fogport": 51}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    design = read(DESIGN)
    world = read(WORLD)
    data = read(STYLES)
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
    STYLES.write_bytes((json.dumps(data, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()

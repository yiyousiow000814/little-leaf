"""Find 3D code that sets picture quality by itself instead of asking Quality.

python check_quality.py path/to/game            exit 1 if anything is left
python check_quality.py path/to/game --csv out  also write the list
"""
import csv, pathlib, re, sys

RULES = [
    (r"\bvisibility_range_(begin|end|end_margin)\s*=", "Quality.distance(节点, 种类, 近, 远, 边)，近的和远的两份用同一个交接数"),
    (r"\bdirectional_shadow_max_distance\s*=", "Quality.sun(灯, 原来的米数)"),
    (r"\bshadow_enabled\s*=", "点灯和射灯用 Quality.lamp(灯, 要不要影子, 是不是主灯)；太阳和月亮的开关可以留着"),
    (r"\b(msaa_3d|screen_space_aa|use_taa|scaling_3d_\w+|mesh_lod_threshold|anisotropic_filtering_level)\s*=", "玩家看的画面用 Quality.screen(视口)；小图和倒影的视口可以留着"),
    (r"\bpositional_shadow_atlas_size\s*=", "玩家看的画面由 Quality.screen 管；倒影的 0 可以留着"),
    (r"\b(glow|ssao|ssr|ssil|sdfgi|volumetric_fog)_enabled\s*=", "Quality.air(环境, 要不要光晕, 要不要角落暗影, 要不要屏幕倒影)"),
    (r"\bssr_max_steps\s*=", "拿掉，Quality.air 会设"),
    (r"\bvisible_instance_count\s*=", "Quality.scatter(节点, 种类)"),
    (r"Engine\.max_fps\s*=", "只留设置页一处"),
    (r"^\s*const\s+(REACH|SKYLINE|VIEW|RETAIN|RADIUS|WHEAT_SWITCH)\b", "数字留着，用的时候包一层 Quality.reach(种类, 数字)"),
]
# The 2D café keeps its own small views. quality/ is the owner.
SKIP = ("quality/", "scripts/", "prototype3d/")
# Fine as they are: sun and moon switches, reflection and icon views.
FINE = re.compile(r"\bsun\.")


def scan(game):
    for path in sorted(game.rglob("*.gd")):
        name = path.relative_to(game).as_posix()
        if name.startswith(SKIP):
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for pattern, advice in RULES:
                if re.search(pattern, line):
                    if "shadow_enabled" in pattern and FINE.search(line):
                        break
                    if "quality: ok" in line:
                        break
                    yield name, number, line.strip(), advice
                    break


def main():
    game = pathlib.Path(sys.argv[1])
    if not (game / "project.godot").exists():
        sys.exit(f"No project.godot in {game}")
    found = list(scan(game))
    if "--csv" in sys.argv:
        with open(sys.argv[sys.argv.index("--csv") + 1], "w", newline="", encoding="utf-8-sig") as f:
            csv.writer(f).writerows([("文件", "行", "现在", "改成"), *found])
    for name, number, line, _ in found:
        print(f"{name}:{number}: {line}")
    print(f"{len(found)} left in {len({r[0] for r in found})} files")
    return bool(found)


if __name__ == "__main__":
    sys.exit(main())

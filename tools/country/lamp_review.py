"""B19 comparisons from actual home_photo captures, no colour correction.

From the repository root, set CAFE_OUT to a scratch folder containing lamp/图
from #740 共用/路灯/款式 and run python tools/country/lamp_review.py views.
For each revision run Godot --path game --resolution 1200x675 --script
../tools/country/home_photo.gd -- L0 (before) or L2 (after). Use ClayBefore / ClayAfter for clay and
HeldBefore / HeldAfter for the overlap fixes, MovesBefore / MovesAfter for positions. Run this script
with 'report' after both captures. Optional last argument is a CJK font path.
"""
import json
import os
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

root = Path(os.environ["CAFE_OUT"])
docs = Path("docs/design/godot3d/maiqiu")
poses = Path(__file__).with_name("lamp_views.json")
font = sys.argv[2] if len(sys.argv) > 2 else "C:/Windows/Fonts/msyhbd.ttc"


def panel(file, entries, pair=("L0", "L2")):
    width, height, border = 720, 405, 14
    step = height + 60
    sheet = Image.new("RGB", (3 * (width + border) + border, step * len(entries) + 52), "#f8f6ee")
    label = ImageFont.truetype(font, 23)
    draw = ImageDraw.Draw(sheet)
    for i, (reference, caption, key) in enumerate(entries):
        name, nx, ny, cell = reference
        with Image.open(root / "lamp/图" / (name + ".jpg")) as ref:
            w, h = ref.width / nx, ref.height / ny
            x, y = cell % nx * w, cell // nx * h
            sample = ref.crop((x, y, x + w, y + h))
        y = i * step + 52
        for j, title in enumerate(["740 设计参考  ·  " + caption, "765 改前  ·  " + key, "765 更新实机  ·  同机位"]):
            x = border + j * (width + border)
            draw.text((x, y - 38), title, fill="#265854", font=label)
            frame = sample if not j else Image.open(root / pair[j - 1] / (key + ".jpg"))
            if j:
                assert frame.size == (1200, 675), key
            tile = ImageOps.pad(frame, (width, height), color="#172631", method=Image.Resampling.LANCZOS)
            sheet.paste(tile, (x, y))
    draw.text((border, sheet.height - 46), "B19   /   设计图取对应款式，机位可不同。中、右为游戏连通世界，保持相机与时刻一致。", fill="#265854", font=label)
    sheet.save(docs / file, quality=94, subsampling=0)


def pairs(file, group, keys, before, after):
    views = json.loads(poses.read_bytes())[group]
    sheet = Image.new("RGB", (1650, 510 * len(keys) + 26), "#f8f6ee")
    draw = ImageDraw.Draw(sheet)
    label = ImageFont.truetype(font, 22)
    for n, key in enumerate(keys):
        assert key in views
        y = 510 * n + 50
        for j, source in enumerate((before, after)):
            x = 16 + 818 * j
            draw.text((x, y - 37), "B19   /   " + key + ("   ·   更新实机" if j else "   ·   改前"), fill="#265854", font=label)
            with Image.open(root / source / (key + ".jpg")) as frame:
                assert frame.size == (1200, 675)
                sheet.paste(frame.resize((800, 450), Image.Resampling.LANCZOS), (x, y))
    sheet.save(docs / file, quality=93, subsampling=0)


def report():
    pairs("B19Moves4.jpg", "MovesBefore MovesAfter",
          ["10534", "10447", "494", "1152", "12752top", "12023"], "MovesBefore", "MovesAfter")
    pairs("B19Turns4.jpg", "MovesBefore MovesAfter",
          ["81", "1713", "2378", "13365", "13544", "13143"], "MovesBefore", "MovesAfter")
    pairs("B19Sites4.jpg", "HeldBefore HeldAfter",
          ["2675wall", "2675lamp", "13180", "13180base", "11135", "11135base", "11463", "11463base"],
          "HeldBefore", "HeldAfter")
    leaf = ("小叶镇_晚上_改前改后", 2, 1, 1)
    panel("B19Night4.jpg", [(leaf, title, key) for key, title in [
        ("10560wide", "小叶镇 · 街道"), ("10560", "高灯叶脉"), ("834wide", "路口"),
        ("963wide", "低灯"), ("10936", "挂墙款")]])
    clay = "红岩村_透光"
    panel("B19Clay4.jpg", [
        ((clay, 6, 1, 3), "低灯 · 傍晚", "2660dusk"), ((clay, 6, 1, 1), "低灯 · 夜", "2660night"),
        ((clay, 6, 1, 2), "低灯 · 背面", "2660back"), ((clay, 6, 1, 2), "高灯 · 侧面", "12972side"),
        ((clay, 6, 1, 1), "高灯 · 夜", "12972night"), ((clay, 6, 1, 1), "高灯 · 日间底座", "12972base")],
        ("ClayBefore", "ClayAfter"))
    close = "五款_晚上_近看_改前改后"
    street = "五款_晚上_在街上_改前改后"
    twin = "枫林城和灯河港_晚上_改前改后"
    panel("B19Regions4.jpg", [
        ((close, 5, 2, 5), "小村子", "13174"), ((close, 5, 2, 6), "雾泉乡", "13325"),
        ((close, 5, 2, 7), "樱花小镇", "11819"), ((close, 5, 2, 8), "热带岛屿", "1132"),
        ((street, 3, 2, 5), "星川", "1wide"), ((twin, 4, 1, 1), "枫林城", "1243wide"),
        ((twin, 4, 1, 3), "灯河港", "12446")])


if __name__ == "__main__":
    if sys.argv[1] == "views":
        for group, items in json.loads(poses.read_bytes()).items():
            for name in group.split():
                (root / (name + ".views")).write_text(json.dumps(items))
    elif sys.argv[1] == "report":
        report()
    else:
        raise SystemExit("select views or report")

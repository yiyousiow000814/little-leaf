"""Read-only recheck of #740's 29 December list. Run from the repository root."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import zlib

import numpy as np
from PIL import Image

sys.path.insert(0, "tools/country")
import snowedge


BASE = "83ed17294ebd083b7db5b931461e1648e207b4a4"
LOCAL = Path(__file__).parent
bank = Path("game/town/furnish")
plans = json.loads(subprocess.check_output([
    "git", "-c", "gc.auto=0", "show",
    BASE + ":docs/design/world/codex/星川/房子设计/大房子/大房子.json"
]))
hospital, = [p for p in plans if p["编号"] == 2350]
level = hospital["里面"][0]
offset, length, size = json.loads((bank / "star.json").read_bytes())["2350"]
with (bank / "star.bin").open("rb") as fp:
    fp.seek(offset)
    raw = zlib.decompress(fp.read(length))
assert len(raw) == size
items, _ = json.loads(raw)
row = [i for i in level["家具"] if "型号" in i]
ground = [i for i in items if 0 <= i[2] < level["层高"]]
assert len(row) == len(ground)
for src, dest in zip(row, ground):
    a, b, c, d = src["范围"]
    pos = [(a + c) * .5, src.get("离地", 0), -(b + d) * .5]
    assert dest[0] == src["型号"] and max(abs(x-y) for x,y in zip(pos,dest[1:4])) < .0001
print("2350 furniture", len(row), "lobby seats",
      sum(i["型号"].startswith("候诊长椅") and i["房间"]=="大厅" for i in row),
      "aisles", [i["型号"] for i in row if "走廊" in i["房间"] or "过道" in i["房间"]])
print("2350 doorways", Counter(i["式"] for i in level["门"]))
for sign in (-1, 1):
    print("u sign", sign, "wooden doors by v",
          sorted(d["中"] for d in level["门"]
                 if d["式"]=="木门" and d["向"]=="v" and sign*d["在"]>0))
for place, box in (("Station",(550,450,617,495)), ("Hospital",(1087,103,1130,150))):
    image = Image.open(LOCAL / (place + ".png"))
    assert image.size == (1600,900)
    pixels = np.asarray(image.crop(box).convert("RGB"))
    print(place, "10/90 channel mean", np.percentile(pixels.mean(axis=2), [10,90]),
          "all >=250", np.count_nonzero(pixels.min(axis=2)>=250), "/", pixels.size//3)

# Check extra terrain patches introduced after the original profile tool.
with Path("game/terrain/elder/soil.bin").open("rb") as f:
    while key := f.read(16):
        n = int.from_bytes(f.read(4),"little")
        assert key.rstrip(b"\0").decode() not in {
            f"{i}_{j}.bin" for i in range(14,16) for j in range(3,6)
        }
        f.seek(n*8, 1)
x, z = np.arange(10887, 11818)[:,None], np.arange(2800,4481)[None,:]
_, coverage = snowedge.covers(x,z)
for cutoff in (.1,.05):
    rows = snowedge.crossings(coverage,z,cutoff)
    print("11352", cutoff, rows[11352-10887])
    assert min(r[2] for r in rows if r[2] != "") >= 200

bridge = Path("game/terrain/trainbridges")
page, = [row for row in json.loads((bridge/"index.json").read_bytes())["pages"]
         if np.hypot(row[1][0]-23269.3, row[1][2]-14297.3) < 10]
file, offset, size, compressed, faces = page[4]
with (bridge/f"train{file}.bin").open("rb") as f:
    f.seek(offset)
    body = zlib.decompress(f.read(compressed))
patch = (bridge/"crossing56.bin").read_bytes()
assert len(body) == size and faces == 1536 and sha256(body).digest() == patch[:32]
print("56 patch matches", sha256(body).hexdigest())

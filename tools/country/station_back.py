"""Read only the retained rooms of station block one. All coordinates in metres."""
import json
from pathlib import Path
import subprocess
import sys

src = "7b3ac4cc:docs/design/world/codex/小叶镇/站前街第一段/程序/twelve.json"
homes = json.loads(subprocess.check_output(["git", "-c", "gc.auto=0", "show", src]))
frames = []
for h in homes:
    for f, info in zip(h["里面"], h["外观"]["层"], strict=True):
        i = f["层"]
        rooms = [r for r in f["房间"] if r["类"] not in ("land", "pass", "shop", "wc", "bath")]
        room = rooms[0]
        x0, z0, x1, z1 = room["范围"]
        face = 1 if i == 1 else -1
        edge = z0 if i == 1 else z1
        door, = [a for a in f["内门"] if a["向"] == "u" and abs(a["在"]-edge)<.08 and x0<a["中"]<x1]
        x, z = door["中"], door["在"]
        mid = (x0+x1)/2.
        # Frame a broad kitchen from the side opposite its working counter.
        if i == 1 and abs(x-mid) < .3:
            side = max(room["家具"], key=lambda a: (a["范围"][3]-a["范围"][1]))["范围"]
            mid += (1 if side[0]+side[2] > mid*2 else -1) * .2 * (x1-x0)
        # Check all partitions on the level, including shop backs and baths.
        gates = []
        for g in f["内门"]:
            assert g["向"]=="u"
            for r in f["房间"]:
                l, near, u, far = r["范围"]
                if r["类"] not in ("land", "pass") and l < g["中"] < u and min(abs(near-g["在"]), abs(far-g["在"]))<.08:
                    gates.append([r["名"], g["中"], g["在"], 1 if near > g["在"] else -1])
        assert len(gates) == len(f["内门"])
        frames.append([str(h["编号"]), i, room["名"], info["底"], x, z, face, mid,
                       (z0+z1)/2 + face*(z1-z0)*.21, gates])
assert len(frames)==29
folder = Path(sys.argv[1])
folder.mkdir(parents=True, exist_ok=True)
(folder/"back.json").write_text(json.dumps(frames, ensure_ascii=False), encoding="utf-8")

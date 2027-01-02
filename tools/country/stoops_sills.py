"""Add a stone threshold only where the entrance has no level surface.
Run after the exterior flights, then repeat the geometry and traversal checks.
"""
from pathlib import Path
import json
import sys

target = Path("game/terrain/places/stoops.json")
stairs = json.loads(target.read_bytes())
for zone, proposals in stairs.items():
    rows = [json.loads(line) for line in (Path(sys.argv[1]) / (zone + ".rows")).read_text().splitlines()]
    for p in proposals:
        r, = [r for r in rows if r[1] == p[0] and abs(r[3]-p[1]) < .005 and abs(r[5]-p[2]) < .005]
        if (r[2] in ("in_grade", "in_blocked") and -.02 < r[10] < .36
                and r[4]-r[12] > .30 and -.1 < p[4] < 0 and p[5] == -1 and len(p) == 11):
            p.append(True)
target.write_text(json.dumps(stairs, separators=(",", ":")), encoding="utf8")
print(sum(len(p)>11 for steps in stairs.values() for p in steps), "sills to check")

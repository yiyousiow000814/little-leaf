"""After stoops_fit and a full walk, discard trials without a clear round trip."""
import json
import sys
from pathlib import Path

folder = Path(sys.argv[1])
target = Path("game/terrain/places/stoops.json")
stairs = json.loads(target.read_bytes())
accepted = {}
for zone, proposals in stairs.items():
    gates = {}
    for line in (folder / (zone + ".rows")).read_text(encoding="utf8").splitlines():
        if line.endswith("]"):
            r = json.loads(line)
            gates[r[1], round(r[3], 2), round(r[5], 2)] = r[2]
    keep = [p for p in proposals if gates[p[0], round(p[1], 2), round(p[2], 2)] == "pass"]
    if keep:
        accepted[zone] = keep
target.write_text(json.dumps(accepted, separators=(",", ":")), encoding="utf8")
print(sum(map(len, accepted.values())), "verified approaches")

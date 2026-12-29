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
            gates.setdefault(r[1], []).append(r)
    keep = []
    for p in proposals:
        matches = [r for r in gates[p[0]] if abs(r[3]-p[1]) < .005 and abs(r[5]-p[2]) < .005]
        if len(matches) != 1:
            raise ValueError((zone, p, matches))
        if matches[0][2] == "pass":
            keep.append(p)
    if keep:
        accepted[zone] = keep
target.write_text(json.dumps(accepted, separators=(",", ":")), encoding="utf8")
print(sum(map(len, accepted.values())), "verified approaches")

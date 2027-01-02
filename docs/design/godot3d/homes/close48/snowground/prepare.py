import json
import sys
from pathlib import Path

dst = Path(sys.argv[1])
dst.mkdir(exist_ok=True, parents=True)
src = Path("docs/design/godot3d/homes")
cases = {}
for p in ["round19/confirm", "round22/rooms", "round23/kasa"]:
    for t in json.loads((src / p / "routes.json").read_bytes()):
        if t["slug"] == "kasa":
            cases[t["id"]] = t
assert len(cases) == 26
(dst / "routes.json").write_text(json.dumps(list(cases.values())), encoding="utf8")

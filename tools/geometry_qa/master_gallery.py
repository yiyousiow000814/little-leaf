"""Package native plates for local review. Preserve the unmodified PNGs."""
from hashlib import sha256
import json
from pathlib import Path
import sys

from .master import CURRENT, STANDARD


def render(folder):
    data = json.loads((folder / "plates.json").read_text())
    if [r["turn"] for r in data["frames"]] != list(range(4)):
        raise ValueError("Missing view")
    for row in data["frames"]:
        path = folder / f"turn-{row['turn']}.png"
        if sha256(path.read_bytes()).hexdigest() != row["sha256"]:
            raise ValueError("Stale plate")
        poses = [(a["species"], a["pose"]) for a in row["rows"] if "species" in a]
        if sorted(poses) != sorted((s, p) for s in STANDARD["measurements"]["species"]
                                   for p in ("stand", "sit", "cooking")):
            raise ValueError("Missing pose")
    fit = folder / "fit.json"
    doors = []
    if fit.exists():
        receipt = json.loads(fit.read_text())
        if (receipt["source_revision"] != data["source_revision"]
                or receipt["viewport"] != data["viewport"]
                or abs(receipt["unit_scale"] - data["scale"]) > 1e-5):
            raise ValueError("Mismatched camera or game revision")
        for frame in receipt["frames"]:
            if frame["case"] == "door-threshold":
                path = folder / frame["file"]
                if path.parent != folder or sha256(path.read_bytes()).hexdigest() != frame["sha256"]:
                    raise ValueError("Stale doorway")
                doors.append(dict(frame, source=receipt["source_revision"], scale=receipt["unit_scale"]))
        if sorted(d["species"] for d in doors) != sorted(STANDARD["measurements"]["species"]):
            raise ValueError("Incomplete threshold comparison")
    payload = json.dumps([data, CURRENT, doors, STANDARD["measurements"]["species"]], allow_nan=False).replace("<", r"\u003c")
    page = Path(__file__).with_suffix(".html").read_text(encoding="utf8")
    (folder / "index.html").write_text(page.replace("/*OBSERVATIONS*/", payload), encoding="utf8")


if __name__ == "__main__":
    render(Path(sys.argv[1]))

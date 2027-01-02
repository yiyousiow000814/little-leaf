"""Measure from a 50 cm round foot to both tactile triangle sets in plan."""

import csv
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree


def coverage(file):
    triangles = np.loadtxt(file, skiprows=1, delimiter=",").reshape(-1, 3, 2)
    centres = triangles.mean(axis=1)
    radius = np.linalg.norm(triangles - centres[:, None, :], axis=2).max()
    tree = cKDTree(centres)

    def gap(x, z):
        centre = np.array([x, z], float)
        d, _ = tree.query(centre)
        near = triangles[tree.query_ball_point(centre, d + radius + 1e-8)] - centre
        nxt = np.roll(near, -1, axis=1)
        side = nxt - near
        cross = near[:, :, 0] * nxt[:, :, 1] - near[:, :, 1] * nxt[:, :, 0]
        if ((cross > 0).all(1) | (cross < 0).all(1)).any():
            return -0.25
        t = -(near * side).sum(2) / np.maximum((side**2).sum(2), 1e-15)
        closest = near + side * np.clip(t, 0.0, 1.0)[:, :, None]
        return round(float(np.linalg.norm(closest, axis=2).min()) - 0.25, 5)

    return gap


def report(folder):
    docs = Path("docs/design/godot3d/homes/round27/pendant")
    lights = json.loads(Path("game/terrain/places/world_lamps.json").read_bytes())
    lamps = {r[10]: r for r in lights["old"] if r[3] == 1}
    probes = [
        coverage(folder / "Tactile" / fn) for fn in ("triangles.csv", "guide.csv")
    ]
    before = csv.DictReader(
        (folder / "Lamps/tactile_check.csv")
        .read_text(encoding="utf-8-sig")
        .splitlines()
    )
    data = []
    for row in before:
        k = int(row["id"])
        if k not in lamps:
            continue
        r = lamps[k]
        x, z = float(row["x"]), float(row["z"])
        old = [gap(x, z) for gap in probes]
        assert min(old) < 0.30, (k, old, row)
        line = [k, r[6], x, z, *old]
        if k in lights["skip"]:
            line.extend(["hold", "", "", "", ""])
        else:
            after = [gap(r[0], r[2]) for gap in probes]
            assert min(after) >= 0.30, (k, after)
            line.extend(["move", r[0], r[2], *after])
        data.append(line)
    assert len(data) == 29
    # Recheck even the poles which were never flagged by the first sweep.
    measured = []
    for k, r in lamps.items():
        if k in lights["skip"] or str(k) in lights["wall"]:
            continue
        measured.append((min(gap(r[0], r[2]) for gap in probes), k))
    assert min(measured)[0] >= 0.30, min(measured)
    print(
        "All active freestanding old lanterns",
        len(measured),
        "minimum metres and id",
        min(measured),
    )
    with (docs / "tactile.csv").open("w", encoding="utf8", newline="") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(
            [
                "id",
                "town",
                "previous_x",
                "previous_z",
                "gap_triangles",
                "gap_guide",
                "action",
                "final_x",
                "final_z",
                "final_gap_triangles",
                "final_gap_guide",
            ]
        )
        w.writerows(data)
    print(
        "Lights",
        len(data),
        "held",
        [r[0] for r in data if r[6] == "hold"],
        "minimum metres",
        min(min(r[-2:]) for r in data if r[6] == "move"),
    )


if __name__ == "__main__":
    report(Path(sys.argv[1]))

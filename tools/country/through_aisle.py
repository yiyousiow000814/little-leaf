"""Generate additional lines *on* an existing stair, without changing its width or height."""
import copy
import csv


def aisle(record, gap):
    r = copy.deepcopy(record)
    adjusted = False
    for kind, pts in r["flights"]:
        if kind != "fold":
            continue
        # Two parallel flights. Translate the footsteps across the run, never
        # along it. Keep the entire platform and riser sequence. Only retry
        # flights with room for the capsule on BOTH halves.
        span = abs(pts[-1][0] - pts[0][0])
        if abs(pts[0][0] - pts[1][0]) > .002 or span < 1.05:
            continue
        for v in pts:
            v[0] = round(v[0] + gap, 4)
        adjusted = True
    return r if adjusted else None


def reader(path):
    with path.open(encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))

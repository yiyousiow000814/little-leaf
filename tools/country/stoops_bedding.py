"""Reapply the retained, physically tested approach profiles after a stair bake.

python tools/country/stoops_bedding.py BASE_STOOPS_JSON OUTPUT_STOOPS_JSON [PROFILES_CSV]
"""
import csv
import json
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[2] / 'docs/design/godot3d/homes/doorway/bedding.csv'


def rebuild(source, target, profiles=SOURCE):
    stairs = json.loads(source.read_bytes())
    with profiles.open(encoding='utf-8-sig', newline='') as f:
        rows = csv.reader(f)
        next(rows)
        for slug, key, *raw in rows:
            x, z, a, face, side, width, low, high, count, run, sill, lip, heel, bed = raw
            p = [key, float(x), float(z), float(a), float(face), int(side),
                 float(width), float(low), float(high), int(count), float(run),
                 sill == 'True', float(lip), float(heel), float(bed)]
            assert p[13] > p[12] and p[8] > p[7]
            # A sill without a flight can be bedded deeper than one riser.
            assert (p[9]==0 and p[11]) or (p[9]>0 and (p[8]-p[7])/(p[9]+1)<.2265)
            district = stairs.setdefault(slug, [])
            if p in district:
                continue
            if any(row[:3] == p[:3] for row in district):
                raise ValueError(('conflicting flight', slug, key))
            district.append(p)
    target.write_bytes(json.dumps(stairs, separators=(',', ':')).encode())


if __name__ == '__main__':
    rebuild(*map(Path, sys.argv[1:]))

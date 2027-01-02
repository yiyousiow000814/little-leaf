"""Screen recorded successful walks for contact with surveyed posts on the ground.
Give one or more archives containing through_walk.gd walk.csv and paths.jsonl.
This is a conservative broad-phase check in plan, not a physics replay.
"""
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np


def recent(roots):
    files = {p for path in roots for p in path.rglob('paths.jsonl') if not p.parent.name.startswith(('LampWalk26','replay27')) and (p.parent / 'walk.csv').exists()}
    seen = set()
    for p in sorted(files, key=lambda f: f.stat().st_mtime, reverse=True):
        with p.open(encoding='utf-8-sig') as lines, (p.parent / 'walk.csv').open(encoding='utf-8-sig') as table:
            for row, line in zip(csv.DictReader(table), lines):
                key = row['area'], row['id']
                if row['result'] != 'pass' or key in seen:
                    continue
                area, number, floors, _, seq = json.loads(line)
                if (area, str(number)) != key or not seq or not floors:
                    continue
                seen.add(key)
                yield key, np.array(seq)


def check(rows, roots):
    cells = {}
    for x, y, z, kind, angle, scale, slug, _, _, _, number in rows:
        # Player radius plus the design's 50 cm base and half a step.
        r = .185 + .25 + .027
        if kind == 1:
            r += .317 * scale
        cells.setdefault((int(x // 32), int(z // 32)), []).append((x, z, r, number))
    with Path('walk-lamps.csv').open('w', encoding='utf8', newline='') as result:
        writer = csv.writer(result)
        writer.writerow(['area', 'id', 'samples', 'lamp', 'nearest_m', 'screen_m', 'x', 'z'])
        routes = samples = contacts = 0
        for (area, number), seq in recent(roots):
            routes += 1
            samples += len(seq)
            a = np.floor((seq.min(axis=0) - 1) / 32).astype(int)
            b = np.floor((seq.max(axis=0) + 1) / 32).astype(int)
            nearest = (math.inf, '', 0, 0, 0)
            for i in range(a[0], b[0]+1):
                for j in range(a[2], b[2]+1):
                    for x, z, r, ident in cells.get((i,j), []):
                        ds = (seq[:,0]-x)**2 + (seq[:,2]-z)**2
                        k = ds.argmin()
                        entry = math.sqrt(ds[k]), ident, r, seq[k,0], seq[k,2]
                        if entry[0] <= r:
                            contacts += 1
                            print(area, number, entry, flush=True)
                        if entry < nearest:
                            nearest = entry
            d, lamp, r, x, z = nearest
            writer.writerow([area, number, len(seq), lamp, round(d,4) if lamp else '', round(r,4), round(x,4), round(z,4)])
    print('routes', routes, 'samples', samples, 'contacts', contacts)


if __name__ == '__main__':
    data = json.loads(Path(sys.argv[1]).read_bytes())
    miss = set(map(int,data.get("wall", {})))
    posts = data['new'] + data['old']
    check([r for r in posts if r[10] not in data.get('skip', []) and r[10] not in miss], list(map(Path,sys.argv[2:])))

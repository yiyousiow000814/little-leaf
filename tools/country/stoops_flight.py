"""Correct exterior flights that lose the highest tread inside the foundation.

Run on the retained, tested approaches. Read the centreline section from
doorway_walk, then rerun the physics test and stoops_keep before release.
"""
import json
import math
from pathlib import Path

import numpy as np
from stoops_fit import profile, folder, target, stairs


def flight(row, t, h):
    _, key, _, x, y, z, c, s, w, _, hit, before, after, *_ = row
    if w < .8 or w > 2.3 or not -.99 < hit < .08:
        return
    landing = np.where((h > -.043) & (h < .055) & (t > hit-.08) & (t < .1))[0]
    face = float(t[landing[0]]) - .025 if len(landing) else -.055
    if abs(face-hit) > .35:
        return
    # A normal tread is 28 cm deep. A truncated 34 cm double step
    # needs a new nosing and an evenly spaced run all the way down.
    heights = h[(t > face-.23) & (t < face-.035)]
    if any((heights > -.26) & (heights < -.04)):
        return
    low = min(before, after)
    if y-low < .31 or y-low > 1.24:
        return
    width = max(.76, min(1.48, w-.04))
    if any(abs(heights+.34) < .015):
        # Detect the continuous 17 cm risers, excluding the sloping yard.
        level = 2
        while level < 8:
            sample = h[(t < face-.24*(level-1)) & (t > face-.32*level)]
            if not any(abs(sample+.17*(level+1)) < .012):
                break
            level += 1
        low = y-.17*level
        n = level-1
        run = .274
    else:
        n = math.ceil((y-low)/.198)-1
        run = .304
    if n*run-face > 2.35 or n < 1:
        return
    return [key, round(x,4), round(z,4), round(math.atan2(s,c),7), round(face-.01,3),
            -1, round(width,3), round(low,4), round(y-.005,4), n, run]


for p in sorted(folder.glob('*.rows')):
    rows = [json.loads(line) for line in p.read_text().splitlines()]
    failures = [r for r in rows if r[2] == 'in_blocked' and r[14] == 'door'
                and r[13] == 'shell' and r[4]-r[11] > .29]
    if failures:
        for section in profile(p.stem, failures):
            proposal = flight(*section)
            if proposal:
                stairs.setdefault(p.stem, []).append(proposal)
target.write_text(json.dumps(stairs, separators=(',', ':')), encoding='utf8')
print(sum(map(len, stairs.values())), 'approaches before retest')

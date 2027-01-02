"""Use the existing stair width where a new tread covers a shorter one."""
import json
import struct
import sys
from pathlib import Path

import numpy as np

target = Path("game/terrain/places/stoops.json")
stairs = json.loads(target.read_bytes())
count = 0
for zone, flights in stairs.items():
    # On these four sites the only clear path turns from the side.
    # Widening obstructed the landing or the return step in Godot.
    side_entry = {"cedar": "12906", "heron": "12718", "nori": "12388", "plum": "13049"}
    subset = [p for p in flights if p[0] != side_entry.get(zone) and len(p) > 10 and p[10] in (.274, .33)]
    if not subset:
        continue
    pieces = []
    with (Path(sys.argv[1]) / (zone + ".geo")).open('rb') as fp:
        fp.read(int.from_bytes(fp.read(4), 'little'))
        while buf := fp.read(8):
            layer, size = struct.unpack('<II', buf)
            vertices = np.frombuffer(fp.read(size), '<f4').reshape(-1, 3, 3)
            if layer == 0:
                pieces.append(vertices[np.ptp(vertices[:, :, 1], axis=1) < .002])
    faces = np.concatenate(pieces)
    center = faces.mean(axis=1)
    for p in subset:
        _, x, z, angle, face, _, width, _, high, *_ = p
        c, s = np.cos(angle), np.sin(angle)
        near = (np.abs(center - [x, high-.336, z]) < [2., .016, 2.]).all(axis=1)
        local = (faces[near] - [x, high, z]) @ np.array([[c, s], [0, 0], [s, -c]])
        for tri in local:
            left, front = tri.min(axis=0)
            right, back = tri.max(axis=0)
            if abs(left+right) < .025 and width < right-left < 2.2 and front < face < back:
                p[6] = round(float(right-left)+.016, 3)
                count += 1
                break
target.write_text(json.dumps(stairs, separators=(",", ":")), encoding="utf8")
print(count, "treads matched to the supporting flight")

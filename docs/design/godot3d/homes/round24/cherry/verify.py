"""Verify the saved footprints enter every named room via the correct opening."""
import json
import math
import sys
from pathlib import Path

paths = Path(sys.argv[1])
rooms = {
    "hall": (-7.9,2.05,7.9,14),
    "study": (-14.95,2.05,-8.05,9.4),
    "tea": (8.05,2.05,14.95,9.4),
    "storage": (-14.95,9.55,-8.05,17.95),
    "kitchen": (8.05,9.55,14.95,17.95),
    "petals": (-7.9,14.15,7.9,17.95),
}
for variant in ('','side'):
    record, = (paths/variant/'paths.jsonl').read_text().splitlines()
    region,key,visits,error,points = json.loads(record)
    assert region=='cherry' and key=='37' and visits and not error
    assert max(math.dist(p,q) for p,q in zip(points,points[1:]))<.31
    assert math.dist(points[0],points[-1])<.03
    results = {}
    for name,(x0,y0,x1,y1) in rooms.items():
        samples = [p for p in points if x0+.15<p[0]-21448<x1-.15 and y0+.15<12320-p[2]<y1-.15 and abs(p[1]-59)<.12]
        if samples:
            results[name]=len(samples)
    print(variant or 'main',len(points),results)
    if not variant:
        assert set(results)==set(rooms)
        gate=(21448,59,12318.4)
    else:
        assert 'kitchen' in results
        gate=(21463.45,59,12305.6)
    assert min(math.dist(p,gate) for p in points)<.10

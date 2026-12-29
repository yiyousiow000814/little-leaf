"""Index world-aligned indoor plans without changing any district payload."""
from collections import defaultdict
import json
from math import floor, hypot
from pathlib import Path
import struct
import zlib

GAME = Path(__file__).resolve().parents[2] / 'game'
OUTPUT = GAME / 'terrain' / 'rooms'
CELL = 24
PAD = 10  # 9 m hysteresis plus a metre for camera sampling.


def plans(filename):
    with filename.open('rb') as f:
        n, = struct.unpack('<I', f.read(4))
        return json.loads(f.read(n))


def pack(value):
    return json.dumps(value, separators=(',', ':')).encode('utf8')


def build():
    header = {}
    body = bytearray()
    samples = []
    total = 0
    seen = {}
    overlap = False
    footprints = {}
    for path in sorted((GAME/'town/interior_data').glob('*.bin')):
        key = path.stem
        if key in ('cape', 'shell'):
            continue
        entries = plans(path)
        assert len(entries) == len({p[0] for p in entries})
        cells = defaultdict(list)
        skip = []
        for i, row in enumerate(entries):
            x, y, z, a, b = row[1:6]
            assert abs(hypot(a, b)-1) < .001
            # Facade anchor plus u * right and v * inward, in map metres.
            corners = [(x+a*u+b*v, z+b*u-a*v)
                       for u in row[15:18:2] for v in row[16:19:2]]
            # District numbers need not be globally unique. Suppress only
            # the same surveyed building on the same floor, independent of
            # whether both sources use the same facade for their origin.
            prior = footprints.setdefault(row[0], [])
            if any(abs(y-level) < .05 and all(
                    min(hypot(px-u, pz-v) for u, v in other) < .10
                    for px, pz in corners) for other, level in prior):
                skip.append(i)
                print('Shared footprint, retained first district:', key, row[0])
                continue
            prior.append((corners, y))
            xx, zz = zip(*corners)
            for cx in range(floor((min(xx)-PAD)/CELL), floor((max(xx)+PAD)/CELL)+1):
                for cz in range(floor((min(zz)-PAD)/CELL), floor((max(zz)+PAD)/CELL)+1):
                    cells[cx, cz].append(i)
        rows = []
        for (cx, cz), ids in sorted(cells.items()):
            lo = min(entries[i][2]-3 for i in ids)
            hi = max(entries[i][2]+5+4*entries[i][11] for i in ids)
            rows.append([cx, cz, lo, hi, ids])
        raw = pack(rows)
        packed = zlib.compress(raw, 6)
        header[key] = [*[min(r[d] for r in rows) for d in (0, 2, 1)],
                       *[max(r[d] for r in rows) for d in (0, 3, 1)],
                       len(body), len(packed), len(raw), len(entries), skip]
        body.extend(packed)
        total += len(entries)-len(skip)
        # Prefer houses with actual furniture rather than empty halls.
        furniture = json.loads((GAME/'town/furnish'/f'{key}.json').read_bytes())
        available = [p for i,p in enumerate(entries) if i not in skip and p[0] in furniture and
                     p[15] <= 0 <= p[17] and p[16] <= 1.2 <= p[18]]
        samples.append([key, *available[0][:6]])
        # Include one address used in different districts for the handoff test.
        if not overlap:
            for p in available:
                if p[0] in seen:
                    i, previous = seen[p[0]]
                    samples[i] = previous
                    samples[-1] = [key, *p[:6]]
                    overlap = True
                    break
                seen[p[0]] = (len(samples)-1, [key,*p[:6]])
    assert len(header) == 56 and overlap
    raw = pack([CELL, header])
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT/'areas.bin').write_bytes(struct.pack('<I', len(raw))+raw+body)
    (OUTPUT/'samples.json').write_bytes(pack(samples)+b'\n')
    print(len(header), 'districts,', total, 'interiors,', len(raw), 'startup bytes,', len(body), 'paged bytes')


if __name__ == '__main__':
    build()

"""Locate original six-quad town jambs without rewriting any atlas or house stream.

Run python tools/country/jambs.py after a legacy towns rebake. Freshly
rebated facades no longer match the original flush 194 mm return layout.
"""
import json
import struct
import zlib
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2] / 'game'


def locate(v):
    # Local.tri reverses each triangle. Front / inward returns occur in
    # left, right, head order. Require exact shared coordinates at the corners.
    if len(v) < 36:
        return []
    a = np.arange(0, len(v)-35, 3)
    a = a[(v[a, 1] == v[a+6, 1]) & (v[a+1, 1] > v[a, 1]+.16)]
    for p, q in [(4,24),(2,6),(6,9),(1,30),(30,33),(12,18),(13,26),
                 (25,29),(18,21),(16,32),(7,34),(19,31),(31,35)]:
        a = a[np.all(v[a+p] == v[a+q], axis=1)]
        if not len(a):
            return []
    return a[np.abs(np.linalg.norm(v[a+8]-v[a+6], axis=1)-.194) < .0035].tolist()


def write():
    catalog = {}
    hits = 0
    for layout in sorted((ROOT/'town').glob('*/houses.json')):
        streams = json.loads(layout.read_bytes())['streams']
        for i, groups in enumerate(streams):
            path = layout.with_name(f'houses{i:02d}.bin')
            rows = {}
            with path.open('rb') as fp:
                for tag, key in groups:
                    address = fp.tell()
                    for component in range(4):
                        size, length = struct.unpack('<II', fp.read(8))
                        if component or tag not in ('Timber','Walls','Stone') or size<432:
                            fp.seek(length, 1)
                            continue
                        data = zlib.decompress(fp.read(length))
                        points = np.frombuffer(data, '<f4').reshape(-1, 3)
                        ids = locate(points)
                        if ids:
                            rows[address] = [size, *ids]
                            hits += len(ids)
                assert fp.tell() == path.stat().st_size
            if rows:
                catalog[path.relative_to(ROOT).as_posix()] = rows
    raw = json.dumps(catalog, separators=(',', ':')).encode()
    out = ROOT/'terrain/places/jambs.bin'
    out.write_bytes(struct.pack('<I',len(raw))+zlib.compress(raw,9))
    print(hits,'jambs in',len(catalog),'streams,',out.stat().st_size,'bytes')


if __name__ == '__main__':
    write()

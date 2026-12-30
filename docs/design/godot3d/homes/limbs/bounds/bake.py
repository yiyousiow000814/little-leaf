import json
import os
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

pieces = json.loads(Path('game/town/elder_near/near.json').read_bytes())['块']
result = bytearray()
cells = faces = 0


def read(f):
    return struct.unpack('<I', f.read(4))[0]


def boxes(vertices):
    # Bin by a corner but always enclose all three corners of each face.
    tri = vertices.reshape(-1, 3, 3)
    ids = np.lexsort(np.floor(tri[:, 0, :].T / 12))
    grid = np.floor(tri[ids, 0, :] / 12)
    first = np.r_[0, np.flatnonzero((np.diff(grid, axis=0) != 0).any(axis=1)) + 1]
    lo = np.minimum.reduceat(tri.min(axis=1)[ids], first, axis=0)
    hi = np.maximum.reduceat(tri.max(axis=1)[ids], first, axis=0)
    idx = np.repeat(np.arange(len(first)), np.diff(np.r_[first, len(ids)]))
    assert (tri[ids] >= lo[idx, None, :]).all()
    assert (tri[ids] <= hi[idx, None, :]).all()
    return lo, hi


with tempfile.TemporaryDirectory() as work:
    stream = Path(work) / 'raw'
    subprocess.run([sys.argv[1], '--headless', '--path', 'game', '--script',
                    str(Path(__file__).with_name('source.gd').resolve())],
                   env=dict(os.environ, BOUGH_RAW=str(stream)), check=True)
    with stream.open('rb') as f:
        for item in pieces:
            parts = []
            for _ in range(read(f)):
                v = np.fromfile(f, '<f4', read(f)*3).reshape(-1, 3)
                n = read(f)
                parts.append(v[np.fromfile(f, '<i4', n)] if n else v)
            if not parts:
                result.extend(struct.pack('<I', 0))
                continue
            vertices = np.vstack(parts)
            assert len(vertices) == item['三角'][0]*3, item['名']
            lo, hi = boxes(vertices)
            result.extend(struct.pack('<I', len(lo)))
            result.extend(lo.astype('<f4').tobytes())
            result.extend(hi.astype('<f4').tobytes())
            cells += len(lo)
            faces += len(vertices)//3
        assert not f.read(1)
print(len(pieces), 'pieces', cells, 'bounds', faces, 'triangles')
Path('game/terrain/elder/bough_bounds.bin').write_bytes(result)

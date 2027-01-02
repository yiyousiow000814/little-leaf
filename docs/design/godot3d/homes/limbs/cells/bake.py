"""Create an index of original matrix IDs, never duplicate the authored transforms.
Run from repository root. Leaf matrices use Godot's packed 3 by 4 row-major format.
"""
from pathlib import Path
import json
import zlib
import struct
import numpy as np

base = Path('game/town/elder_near')
data = (base / 'leaves.bin').read_bytes()
pieces = json.loads((base / 'near.json').read_bytes())['块']
output = bytearray()
total = 0
for piece in pieces:
    for offset, size, count in piece.get('簇', {}).values():
        buf = zlib.decompress(data[offset:offset+size])
        xyz = np.frombuffer(buf, '<f4').reshape(count, 12)[:, [3,7,11]]
        group = np.floor(xyz/16).astype(int)
        ids = np.lexsort(group.T)
        assert np.array_equal(np.sort(ids), np.arange(count))
        change = np.flatnonzero(np.any(np.diff(group[ids], axis=0),axis=1))+1
        first = np.r_[0,change]
        ordered = xyz[ids]
        lo = np.minimum.reduceat(ordered, first, axis=0)
        hi = np.maximum.reduceat(ordered, first, axis=0)
        output += struct.pack('<3I',offset,count,len(first))
        for arr,fmt in ((lo,'<f4'), (hi,'<f4'), (np.r_[first,count],'<i4'), (ids,'<i4')):
            output += arr.astype(fmt).tobytes()
        total += count
assert total == 257567
(base.parent.parent/'terrain/elder/leaf_cells.bin').write_bytes(output)
print(total,'unique matrices, index bytes', len(output))

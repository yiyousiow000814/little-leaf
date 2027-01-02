"""Re-open the baked tree, compare complete face payloads and seam positions.
Run at the repo root with the baker's dependencies and Pillow.
"""
import hashlib
import io
import struct
from compression import zstd
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from elder_lod import boundary, raw

ROOT = Path("game/terrain/elder")


def read(fp):
    return [np.frombuffer(raw(fp), kind).reshape(-1, size)
            for kind, size in [('<f4', 3), ('<f4', 3), ('<f4', 4), ('<i4', 3)]]


def triangles(block):
    v, n, c, f = block
    assert f.min() >= 0 and f.max() < len(v)
    # Each sortable record is an ordered triangle, with all three
    # positions, normals and RGBA values in original float32 precision.
    return np.hstack([v, n, c])[f].reshape(-1, 30).view('V120').ravel()


def silhouette(groups, axes):
    bitmap = Image.new('1', (768, 768))
    draw = ImageDraw.Draw(bitmap)
    origin = np.array([2970, 840, 3870])[list(axes)]
    for v, _, _, f in groups:
        pts = ((v[:, list(axes)]-origin)*.225+384).astype(np.int32)
        for poly in pts[f].reshape(-1, 6).tolist():
            draw.polygon(poly, 1)
    return np.asarray(bitmap)


def verify():
    target = ROOT / 'lod.bin'
    print('lod.bin', target.stat().st_size, hashlib.sha256(target.read_bytes()).hexdigest())
    with target.open('rb') as fp:
        count = struct.unpack('<I', fp.read(4))[0]
        data = np.frombuffer(fp.read(count*76), '<i4').reshape(count, -1)
        base = fp.tell()
        assert list(data[-2:, 0]) == [0, 1]
        totals = list(data[:-2, [10, 14, 18]].sum(axis=0)) + [data[-2:, 10].sum()]
        print('pages', count-2, 'peak', data[:-2, 10].max(), 'totals', [int(t) for t in totals])
        assert data[:-2, 10].max() <= 150000
        assert all(x <= limit for x, limit in zip(totals[1:], (1000000, 200000, 20000)))

        def decode(row, level):
            pos = 7+4*(level % 3)
            offset, length, size, faces = row[pos:pos+4]
            fp.seek(base+int(offset))
            buf = zstd.decompress(fp.read(length))
            assert len(buf) == size
            block = read(io.BytesIO(buf))
            assert len(block[-1]) == faces
            return block

        for mode, name in enumerate(['trunk', 'crown']):
            pages = [r for r in data[:-2] if r[0] == mode]
            levels = [[decode(r, level) for r in pages] for level in range(3)]
            levels.append([decode(data[-2+mode], 3)])
            with (ROOT / (name+'0.bin')).open('rb') as source:
                original = triangles(read(source))
            repacked = np.concatenate([triangles(row) for row in levels[0]])
            assert np.array_equal(np.sort(original), np.sort(repacked))
            edges = 0
            for group in zip(*levels[:3]):
                borders = [boundary(v, f) for v, _, _, f in group]
                assert borders[0] == borders[1] == borders[2]
                edges += len(borders[0])
            print(name, 'exact near faces', len(original), 'matching boundaries', edges)
            for axes in [(0, 1), (2, 1), (0, 2)]:
                reference = silhouette(levels[0], axes)
                scores = []
                for level in levels[1:]:
                    mask = silhouette(level, axes)
                    scores.append(float(np.sum(reference & mask)/np.sum(reference | mask)))
                print(name, axes, 'IoU', *(f'{s:.4f}' for s in scores))
    print('PASS')


if __name__ == '__main__':
    verify()

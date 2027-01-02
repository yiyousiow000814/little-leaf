"""Export the live foundation layers to PR 740's six-metre pixel grid."""
from collections import defaultdict, Counter
import csv
import gzip
import io
from pathlib import Path
import struct
import subprocess
import zlib

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / 'game/terrain'
OUT = ROOT / 'docs/design/godot3d/homes/surface_sync'
REF = 'e3ac664ec3fbb3d96a22d63b2249e707f51d8e19'
BASE = '7aa079954da47853e7cb29183cdd16207c018495'
LAYERS = ['rooms/soil', 'rooms/thresholds', 'rooms/crossing56', 'outland/grade',
          'terraces/soil', 'rooms/sill_grade', 'places/station_grade']


def png(ref, kind=''):
    name = f'{ref}:docs/design/world/codex/城外/全图/{kind}高度图_16位.png'
    raw = subprocess.check_output(['git', 'show', name], cwd=ROOT)
    return np.asarray(Image.open(io.BytesIO(raw)), dtype=np.int32)


def packet(name, previous=False):
    path = GAME / 'atlas' / name
    file = (io.BytesIO(subprocess.check_output(
        ['git', 'show', '3c06156a:' + path.relative_to(ROOT).as_posix()], cwd=ROOT))
        if previous else path.open('rb'))
    with file as f:
        size, encoded = struct.unpack('<II', f.read(8))
        data = zlib.decompress(f.read(encoded))
        assert len(data) == size
        return np.frombuffer(data, '<f4')


def patches():
    result = defaultdict(list)
    for layer in LAYERS:
        with (GAME / (layer + '.bin')).open('rb') as f:
            while key := f.read(16):
                n, = struct.unpack('<I', f.read(4))
                rows = np.frombuffer(f.read(n * 8), '<u4,<f4', count=n)
                result[key.rstrip(b'\0').decode()].append((layer, rows))
    return result


def old_city(x, y):
    return 9264 <= x <= 11442 and 9390 <= y <= 11244


def write(name, header, data):
    stream = io.StringIO()
    table = csv.writer(stream, lineterminator='\n')
    table.writerow(header.split())
    table.writerows(data)
    content = stream.getvalue().encode()
    if name.endswith('.gz'):
        buf = io.BytesIO()
        with gzip.GzipFile(fileobj=buf, mode='wb', mtime=0) as f:
            f.write(content)
        content = buf.getvalue()
    (OUT / name).write_bytes(content)


def export():
    OUT.mkdir(parents=True, exist_ok=True)
    design, base = png(REF), png(BASE)
    dem = packet('full.bin').reshape(base.shape)
    assert np.array_equal(np.rint((dem + 200) * 50), base)
    assert np.array_equal(png(REF, '水面'), png(BASE, '水面'))
    layers = patches()
    changed = defaultdict(list)
    for r, c in zip(*np.nonzero(base != design)):
        changed[f'{c//128}_{r//128}.bin'].append((int(c), int(r)))
    # Keep this handoff scoped to the two surveyed road cuts even when
    # subsequent work changes other atlas tiles.
    roads = {'10_10.bin', '31_17.bin', '31_18.bin'}
    sync, review, comparison, fine = [], [], [], {}
    totals = Counter()
    for page in sorted(set(changed) | set(layers) | roads):
        tx, ty = map(int, page[:-4].split('_'))
        local = {}
        exists = (GAME / 'atlas' / page).is_file()
        assert exists or not layers[page]
        delta = packet(page) if exists else None
        original = packet(page, True) if page in roads else delta
        if page in roads:
            for i in np.flatnonzero(delta != original):
                local[int(i)] = (float(delta[i]), 'road_cut')
        for source, rows in layers[page]:
            for idx, value in rows:
                local[int(idx)] = (float(value), source)
        for c, r in changed[page]:
            idx = (r%128)*6*769 + (c%128)*6
            offset, label = local.get(idx, (float(delta[idx]), 'atlas') if exists else (0., 'base'))
            x, y = 3+6*c, 3+6*r
            comparison.append([x,y,c,r,base[r,c],design[r,c],f'{dem[r,c]+offset:.4f}',
                               label,int(old_city(x,y))])
        for idx, (value, source) in local.items():
            x, y = 3+tx*768+idx%769, 3+ty*768+idx//769
            if old_city(x,y):
                totals['old_city'] += 1
                continue
            c, dx = divmod(x-3, 6)
            r, dy = divmod(y-3, 6)
            h = float(np.array([6-dy,dy]) @ dem[r:r+2,c:c+2] @ np.array([6-dx,dx])/36)
            prev, final = h + float(original[idx]), h + value
            if abs(prev-final) < .0005:
                totals['sub_mm'] += 1
                continue
            if (x,y) in fine:
                assert abs(float(fine[x,y][3])-final) < .001
                continue
            fine[x,y] = [x,y,f'{prev:.4f}',f'{final:.4f}',source]
            if dx or dy:
                continue
            code = round(50*(final+200))
            assert 0 <= code <= 65535
            if code == design[r,c]:
                totals['already'] += 1
                continue
            # Keep major regrading and the station's bespoke shopfront samples
            # out of the low-risk list, even when the base pixel is unchanged.
            conflict = design[r,c] != base[r,c]
            major = abs(code - int(design[r,c])) > 12
            dest = review if conflict or major or source in ('places/station_grade', 'road_cut') else sync
            dest.append([x,y,c,r,base[r,c],design[r,c],code,f'{code/50-200:.2f}',source])
    common = 'x y col row old_u16 design_u16 '
    for name, rows in [('changes',sync),('review',review)]:
        write(name+'.csv', common+'game_u16 game_m source', rows)
    write('map_delta.csv.gz', common+'game_m source old_city', comparison)
    write('metre.csv.gz','x y before_m after_m source',fine.values())
    assert len(comparison) == np.count_nonzero(base != design)
    print(len(sync),len(review),len(comparison),len(fine),totals,Counter(row[-1] for row in sync))


if __name__ == '__main__':
    export()

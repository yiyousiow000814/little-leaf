"""Reproduce the #740 height handoff at tile precision and six-metre centres."""
import ast
from collections import Counter, defaultdict
import csv
import io
import re
import struct
import subprocess
import zlib

import numpy as np

import surface_sync as sync

BASE = '961f9646f'
MAP = 'f26bba9460cd2b59f3e03df3bc123d21b6a07e30'
ROOT = sync.ROOT
OUT = ROOT / 'docs/design/godot3d/homes/close48/surface'


def git(*args):
    return subprocess.check_output(['git', '-c', 'gc.auto=0', *args], cwd=ROOT)


def layers(ref=None):
    def read(name):
        path = 'game/terrain/' + name
        return git('show', ref+':'+path) if ref else (ROOT/path).read_bytes()

    line = next(l for l in read('world.gd').decode().splitlines() if '"rooms/soil"' in l)
    order = ast.literal_eval(line[line.index('['):line.index(']')+1])
    pages = defaultdict(dict)
    for layer in order:
        f = io.BytesIO(read(layer+'.bin'))
        while key := f.read(16):
            n, = struct.unpack('<I', f.read(4))
            pairs = np.frombuffer(f.read(n*8), '<u4,<f4', count=n)
            pages[key.rstrip(b'\0').decode()].update(
                (int(idx), (float(v), layer)) for idx, v in pairs)
    return order, pages


def original(page):
    raw = git('show', BASE + ':game/terrain/atlas/' + page)
    n, size = struct.unpack_from('<II', raw)
    a = zlib.decompress(raw[8:8+size])
    assert len(a) == n
    return np.frombuffer(a,'<f4')


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    sync.OUT = OUT
    design = sync.png(MAP)
    dem = sync.packet('full.bin').reshape(design.shape)
    assert np.array_equal(np.rint((dem+200)*50), design)
    old_names, old = layers(BASE)
    new_names, now = layers()
    assert new_names[:len(old_names)] == old_names
    changed = {p.split('/')[-1] for p in git('diff','--name-only',BASE,'--','game/terrain/atlas').decode().splitlines()
               if re.fullmatch(r'game/terrain/atlas/\d+_\d+\.bin', p)}
    older = {}
    for name in ('changes', 'review'):
        with (OUT.parent.parent/'surface_sync'/(name+'.csv')).open(encoding='utf8') as f:
            for v in csv.DictReader(f):
                older[int(v['x']), int(v['y'])] = int(v['game_u16'])
    fine, grid = {}, []
    counts = Counter()
    for page in sorted(changed | set(old) | set(now)):
        tx, ty = map(int,page[:-4].split('_'))
        raw = sync.packet(page)
        prior = original(page) if page in changed else raw
        indices = set(old[page]) | set(now[page])
        if page in changed:
            indices.update(map(int, np.flatnonzero(prior!=raw)))
        for idx in sorted(indices):
            before, src0 = old[page].get(idx, (float(prior[idx]), 'atlas'))
            after, src1 = now[page].get(idx, (float(raw[idx]), 'atlas'))
            if abs(before-after)<.0005:
                continue
            x, y = 3 + tx*768 + idx%769, 3 + ty*768 + idx//769
            if sync.old_city(x,y) or 'places/oldcity_grade' in (src0,src1):
                counts['old_city'] += 1
                continue
            c, dx = divmod(x-3,6)
            r, dy = divmod(y-3,6)
            h = float(np.array([6-dy,dy]) @ dem[r:r+2,c:c+2] @ np.array([6-dx,dx])/36.)
            if (x,y) in fine:
                assert abs(float(fine[x,y][3])-h-after)<.001,(page,x,y)
                counts['seam'] += 1
                continue
            fine[x,y] = [x,y,f'{h+before:.4f}',f'{h+after:.4f}',src0,src1]
            if dx or dy:
                continue
            target = round(50*(h+after+200))
            assert 0<=target<=65535
            if target == design[r,c]:
                counts['already'] += 1
                continue
            grid.append([x,y,c,r,int(design[r,c]),target,f'{h+before:.4f}',f'{target/50-200:.2f}',src1,older.get((x,y),'')])
    sync.write('metre.csv.gz','x y prior_game_m current_game_m prior_layer layer',fine.values())
    sync.write('review.csv','x y col row design_u16 game_u16 prior_game_m game_m layer previously_sent_u16',grid)
    print('Number of layers',len(old_names),len(new_names),'tiles',len(changed),'fine',len(fine),'grid',len(grid),counts)
    print(Counter(a[-2] for a in grid))


if __name__ == '__main__':
    main()

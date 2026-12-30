"""List the zebra crossings that snow_paint.gd leaves out in the snow villages.

A crossing goes only where snow covers the road; on cleared streets it stays,
in 雪山村庄 in a cooler white because the cream one turns yellow beside snow.

python tools/country/snow_paint.py
Run again after changing the streets of one of PLACES. Needs numpy, scipy, shapely.
"""
from pathlib import Path
import json, struct, zlib
import numpy as np
import shapely as sh
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[2] / 'game'
PLACES = {'kasa': None, 'snow': 'SandRoad'}  # surface that lies under snow, None: every road
COOL = ['snow']
WHITE = np.array([241, 237, 219]); OCHRE = [(229, 173, 73), (244, 203, 103)]


def chunk(f):
    size, packed = struct.unpack('<II', f.read(8))
    return zlib.decompress(f.read(packed)) if packed else b''


def batches(slug):
    for layer in ('streets', 'earth'):
        info = json.loads((ROOT / f'town/{slug}/{layer}.json').read_text())
        for j, stream in enumerate(info['streams']):
            path = f'town/{slug}/{layer}{j:02d}.bin'
            with open(ROOT / path, 'rb') as f:
                for row in stream:
                    at = f.tell()
                    raw = [chunk(f) for _ in range(4)]
                    yield row[0], path, at, raw


def marking(slug):
    for kind, path, at, raw in batches(slug):
        if kind == 'Marking':
            p = np.frombuffer(raw[0], '<f4').reshape(-1, 3, 3)
            c = (np.frombuffer(raw[2], '<f4').reshape(-1, 3, 4)[:, 0, :3] * 255).round()
            yield path, at, p, c


def find(slug):
    """Group the 0.52 x 3.2 m white bars into crossings."""
    white, ochre, where, warn = [], [], [], []
    for path, at, p, c in marking(slug):
        w = (abs(c - WHITE) < 2).all(1)
        white.append(p[w]); where += [(path, at)] * int(w.sum())
        for o in OCHRE:
            pads = p[(abs(c - o) < 2).all(1)]; ochre.append(pads); warn += [(path, at)] * (len(pads) * 3)
    white = np.concatenate(white); ochre = np.concatenate(ochre).reshape(-1, 3)
    mid = white.mean(1)[:, [0, 2]]
    flat = sh.polygons(white[:, :, [0, 2]])
    flat = flat[sh.area(flat) > 1e-5]
    bars = []
    for g in sh.get_parts(sh.union_all(sh.buffer(flat, .004, join_style='mitre'), grid_size=.0005)):
        box = sh.oriented_envelope(g)
        q = np.array(box.exterior.coords)
        a, b = q[1] - q[0], q[2] - q[1]
        if np.hypot(*a) < np.hypot(*b): a, b = b, a
        if 1.6 < np.hypot(*a) < 3.6 and .3 < np.hypot(*b) < .62 and g.area / box.area > .85:
            bars.append((*box.centroid.coords[0], np.arctan2(a[1], a[0]), np.hypot(*a)))
    bars = np.array(bars); tree = cKDTree(bars[:, :2]); left = set(range(len(bars))); found = []
    while left:
        todo = [left.pop()]; group = list(todo)
        while todo:
            i = todo.pop()
            for j in tree.query_ball_point(bars[i, :2], 1.35):
                if j in left and abs(np.sin(bars[i, 2] - bars[j, 2])) < .12:
                    left.remove(j); group.append(j); todo.append(j)
        if len(group) < 3: continue
        g = bars[group]
        along = np.array([np.cos(g[0, 2]), np.sin(g[0, 2])]); u = np.array([along[1], -along[0]])
        r = (g[:, :2] - g[:, :2].mean(0)) @ u
        c = g[:, :2].mean(0) + u * (r.max() + r.min()) / 2
        half = (r.max() - r.min()) / 2 + .26
        d = ochre[:, [0, 2]] - c
        s, t = d @ u, d @ along
        near = (abs(t) < 3.) & (abs(s) > half - .5) & (abs(s) < half + 3.5)
        d = mid - c
        hit = (abs(d @ u) < half + .1) & (abs(d @ along) < g[:, 3].mean() / 2 + .1)
        found.append(dict(place=slug, x=float(c[0]), z=float(c[1]), u=u.tolist(), half=float(half), n=len(g),
                          long=float(np.median(g[:, 3]) / 2),
                          paint=sorted({where[i] for i in np.nonzero(hit)[0]} | {warn[i] for i in np.nonzero(near)[0]})))
    return sorted(found, key=lambda f: (f['x'], f['z']))


def covered(slug, found, surface):
    """The crossings whose middle lies on the snowed surface."""
    road = [np.frombuffer(raw[0], '<f4').reshape(-1, 3, 3)[:, :, [0, 2]] for kind, _, _, raw in batches(slug) if kind == surface]
    tree = sh.STRtree(sh.polygons(np.concatenate(road)))
    return [f for f in found if len(tree.query(sh.Point(f['x'], f['z']), predicate='intersects'))]


rows, paint = [], {}
for slug, surface in PLACES.items():
    found = find(slug)
    if surface: found = covered(slug, found, surface)
    for f in found:
        for path, at in f['paint']: paint.setdefault(path, {}).setdefault(str(at), []).append(len(rows))
        rows.append([round(v, 4) for v in (f['x'], f['z'], *f['u'], f['half'], f['long'])])
    print(slug, len(found), 'crossings')
cool = {}
for slug in COOL:
    for path, at, _, _ in marking(slug): cool.setdefault(path, []).append(at)
(ROOT / 'terrain/places/snow_paint.json').write_text(json.dumps(dict(crossings=rows, paint=paint, cool=cool), separators=(',', ':')) + '\n')

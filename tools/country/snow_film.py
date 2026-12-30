"""Relay the snow along the streets of 雪山村庄 so that its edge melts into the stones.

python tools/country/snow_film.py
Run again after changing the streets. Needs numpy, scipy, shapely.
The paving has holes where the flat white strips of town/snow/streets lie. Each
strip becomes the stone beside it, and one draped sheet per street batch lies on top. Colour alpha tells the shader how deep inside the snow a point
lies (.5 at the old edge), red which paving is below it.
"""
import json, struct, zlib
from collections import defaultdict
import numpy as np
import shapely as sh
from scipy.spatial import Delaunay, cKDTree
from snow_streets import ROOT, batches

STRIP = [(234, 241, 250), (189, 203, 216)]  # swept edge, slush beside the main road
STONES = {'WetSetts': 0., 'Asphalt': 0., 'Drain': 0., 'Paving': .5, 'Sidewalk': 1.}
BASE = {'WetSetts': 0, 'Paving': 1, 'Sidewalk': 2, 'Asphalt': 3}
STEP = .7       # spacing of the sheet
REACH = .36     # how far loose snow lies beyond the old edge
FADE = .9       # width over which alpha runs from 0 to 1


def flat(p):
    f = sh.polygons(p[:, :, [0, 2]])
    return f, sh.area(f) > 1e-6


def rim(area, points):
    """Distance to the outline, by a tree of its single segments."""
    xy, ring = sh.get_coordinates(sh.get_parts(sh.boundary(area)), return_index=True)
    pair = np.stack([xy[:-1], xy[1:]], 1)[ring[1:] == ring[:-1]]
    (i, _), d = sh.STRtree(sh.linestrings(pair)).query_nearest(points, return_distance=True, all_matches=False)
    out = np.empty(len(points)); out[i] = d
    return out


strips, owner, ground, floor, drift, kerb, top = [], [], [], [], [], [], []
beside, look, cap = [], [], []
for kind, path, at, raw in batches('snow'):
    if not raw[0] or len(raw[2]) != len(raw[0]) // 36 * 48: continue
    p = np.frombuffer(raw[0], '<f4').reshape(-1, 3, 3).astype(float)
    up = np.frombuffer(raw[1], '<f4').reshape(-1, 3, 3)[:, 0, 1] > .8
    c = (np.frombuffer(raw[2], '<f4').reshape(-1, 3, 4)[:, 0, :3] * 255).round()
    street = 'streets' in path
    if kind == 'SandRoad' and street:
        s = np.any([(abs(c - t) < 1.5).all(1) for t in STRIP], 0)
        if s.any(): strips.append(p[s]); owner += [(path, at)] * int(s.sum())
        ground.append(p[~s & up]); floor += [0.] * int((~s & up).sum())
    elif kind in ('SnowDrift', 'SandRoad'): drift.append(p[up])
    elif kind in STONES and street: ground.append(p[up]); floor += [STONES[kind]] * int(up.sum())
    if kind in BASE and street:
        beside.append(p[up]); look.append(np.c_[np.full(up.sum(), BASE[kind]), c[up]])
    if kind == 'Kerb' and street:
        cap.append(p[up]); ground.append(p[up]); floor += [1.] * int(up.sum())
        k = p[abs(np.frombuffer(raw[1], '<f4').reshape(-1, 3, 3)[:, 0, 1]) < .3]
        q = k[:, :, [0, 2]]; e = np.linalg.norm(q - np.roll(q, -1, 1), axis=2); far = e.argmax(1); r = np.arange(len(k))
        a, b = q[r, far], q[r, (far + 1) % 3]; long = e.max(1) > .05
        kerb.append(np.stack([a, b], 1)[long]); top.append(k[:, :, 1].max(1)[long])
strips = np.concatenate(strips); ground = np.concatenate(ground); drift = np.concatenate(drift)
kerb = np.concatenate(kerb); top = np.concatenate(top); floor = np.array(floor)
beside = np.concatenate(beside); look = np.concatenate(look)
# Which stone a strip continues: the nearest one, a step up or down counts tenfold.
stretch = np.array([1, 10, 1])
edge = np.concatenate([beside.mean(1), *[beside[:, k] * .6 + beside[:, (k + 1) % 3] * .4 for k in range(3)]])
base = look[cKDTree(edge * stretch).query(strips.mean(1) * stretch)[1] % len(beside)]
names = np.array([STONES[k] for k in BASE])
up = np.cross(strips[:, 1] - strips[:, 0], strips[:, 2] - strips[:, 0]); up *= np.where(up[:, 1:2] < 0, -1, 1)
up /= np.maximum(np.linalg.norm(up, axis=1, keepdims=True), 1e-9)
ground = np.concatenate([ground, strips]); floor = np.r_[floor, names[base[:, 0].astype(int)]]
near_strip = cKDTree(strips.mean(1))

sf, ok = flat(strips); snow = sh.union_all(sh.buffer(sf[ok], .01))
line = sh.linestrings(kerb); tree = sh.STRtree(sh.get_parts(sh.buffer(snow, .9)))
hit = np.unique(tree.query(line, predicate='intersects')[0])
line, top = line[hit], top[hit]
gutter = sh.union_all(sh.buffer(line, .16))
cf, ok = flat(np.concatenate(cap)); cf = cf[ok]  # kerb stones with a broad top
cf = cf[np.unique(tree.query(cf, predicate='intersects')[0])]
sheet = sh.union_all([snow, gutter, sh.union_all(sh.buffer(cf, .03))])
df, ok = flat(drift); near = np.unique(sh.STRtree(df[ok]).query(sh.get_parts(sheet.buffer(1.5)), predicate='intersects')[1])
solid = sh.union(sheet, sh.union_all(sh.buffer(df[ok][near], .01), grid_size=.001))
region = sheet.buffer(REACH)
sh.prepare(region); sh.prepare(solid)

# Points: two rows on the lip of each kerb, two at its foot, a loose grid elsewhere.
runs = sh.get_parts(sh.line_merge(sh.union_all(sh.set_precision(line, .02))))
lips, feet = [], []
for l in runs:
    n = max(1, int(np.ceil(l.length / .75))); at = (np.arange(n) + .5) * l.length / n
    a, b, m = (sh.get_coordinates(sh.line_interpolate_point(l, np.clip(at + k, 0, l.length))) for k in (-.05, .05, 0))
    d = (b - a) / np.maximum(np.linalg.norm(b - a, axis=1, keepdims=True), 1e-6); side = np.c_[-d[:, 1], d[:, 0]]
    lips += [m - side * .04, m + side * .04]; feet += [m - side * .36, m + side * .36]


def spread(p, gap):
    keep = np.ones(len(p), bool)
    for i, j in sorted(cKDTree(p).query_pairs(gap)):
        if keep[i] and keep[j]: keep[j] = False
    return p[keep]


lips = spread(np.concatenate(lips), .07); feet = np.concatenate(feet)
feet = spread(feet[cKDTree(lips).query(feet)[0] > .25], .3)
i, k = sh.STRtree(sh.buffer(line, .08)).query(sh.points(lips), predicate='intersects')
lift = np.full(len(lips) + len(feet), np.nan)
for a, b in zip(i, k): lift[a] = np.nanmax([lift[a], top[b]])
spots = np.r_[lips, feet]
x0, z0, x1, z1 = region.bounds
gx, gz = np.meshgrid(np.arange(x0, x1, STEP), np.arange(z0, z1, STEP * .866))
gx[1::2] += STEP / 2
grid = np.c_[gx.ravel(), gz.ravel()]
grid = grid[cKDTree(strips.mean(1)[:, [0, 2]]).query(grid, distance_upper_bound=4)[0] < 4]
wide = region.buffer(STEP); sh.prepare(wide)
grid = grid[sh.contains_xy(wide, *grid.T)]
grid = grid[cKDTree(spots).query(grid)[0] > .36]
spots = np.r_[spots, grid]; lift = np.r_[lift, np.full(len(grid), np.nan)]

# Height and kind of the stones below each point, near the height of the old strip.
gf, ok = flat(ground); gp, gk = ground[ok], floor[ok]
pts = sh.points(spots); a, b = sh.STRtree(gf[ok]).query(pts, predicate='intersects')
q = gp[b]; e1, e2 = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]; n = np.cross(e1, e2)
y = q[:, 0, 1] - (n[:, 0] * (spots[a, 0] - q[:, 0, 0]) + n[:, 2] * (spots[a, 1] - q[:, 0, 2])) / n[:, 1]
flatdist, w = cKDTree(strips.mean(1)[:, [0, 2]]).query(spots, k=4)
ref = strips.mean(1)[w, 1]
high = np.full(len(spots), -1e9); stone = np.zeros(len(spots))
for i, h, k in zip(a, y, gk[b]):
    if abs(ref[i] - h).min() < .8 and h > high[i]: high[i] = h; stone[i] = k
lip = ~np.isnan(lift); good = high > -1e8
use = lip & (~good | (abs(lift - high) < .3)); high[use] = np.maximum(high[use], lift[use]); good |= use
inside = np.where(sh.contains_xy(solid, *spots.T), 1, -1) * rim(solid, pts)
alpha = np.clip(.5 + inside / FADE, 0, 1)
depth = .012 + .03 * np.clip(alpha - .45, 0, 1) * 2

tri = Delaunay(spots).simplices
c = spots[tri].mean(1); edge = np.linalg.norm(spots[tri] - spots[np.roll(tri, 1, 1)], axis=2).max(1)
xyz = np.c_[spots[:, 0], high + depth, spots[:, 1]]
rise = np.ptp(xyz[tri][:, :, 1], axis=1)
fine = good[tri].all(1) & (edge < 1.1) & (rise < .45) & (alpha[tri].max(1) > .14) & sh.contains_xy(region, *c.T)
tri = tri[fine]
p = xyz[tri]; n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); down = n[:, 1] < 0
tri[down] = tri[down][:, ::-1]; n[down] *= -1
smooth = np.zeros_like(xyz)
for k in range(3): np.add.at(smooth, tri[:, k], n)
smooth /= np.maximum(np.linalg.norm(smooth, axis=1, keepdims=True), 1e-9)
print(len(strips), 'strip triangles ->', len(tri), 'area', round(np.linalg.norm(n, axis=1).sum() / 2))

groups = defaultdict(lambda: [[] for _ in range(5)])
for i, o in enumerate(near_strip.query(xyz[tri].mean(1))[1]): groups[owner[o]][4].append(i)
for i, o in enumerate(owner): groups[o][int(base[i, 0])].append(i)
index, blob = {}, b''
for (path, at), kinds in sorted(groups.items()):
    runs, raw = [], [b'', b'', b'']  # setts, slabs, pavement, asphalt, loose snow
    for kind, rows in enumerate(kinds):
        runs.append(3 * len(rows))
        if not rows: continue
        if kind == 4:
            t = tri[rows][:, ::-1].reshape(-1)  # clockwise from above
            part = xyz[t], smooth[t], np.c_[stone[t], np.ones((len(t), 2)), alpha[t]]
        else:
            part = strips[rows].reshape(-1, 3), np.repeat(up[rows], 3, 0), np.repeat(np.c_[base[rows, 1:] / 255, np.ones(len(rows))], 3, 0)
        for k in range(3): raw[k] += part[k].astype('<f4').tobytes()
    z = zlib.compress(b''.join(raw), 9)
    index.setdefault(path, {})[str(at)] = [len(blob), len(z), runs]; blob += z
head = json.dumps(index, separators=(',', ':')).encode()
(ROOT / 'terrain/places/snow_film.bin').write_bytes(struct.pack('<I', len(head)) + head + blob)
print('stones', np.bincount(base[:, 0].astype(int), minlength=4), 'bytes', len(blob))

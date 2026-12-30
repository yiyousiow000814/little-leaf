"""Loose snow over the edges of pavements that lie in snow.

python tools/country/snow_rim.py
The snow of the ground paint ended at the pavement like a sheet of paper. This lays a
thin draped sheet over the first metre of paving, its alpha falling to nothing (snow_film.gdshader).
雪山村庄 has snow_film.py, 雪笠村 its own snow. Writes terrain/places/snow_rim.bin. Needs numpy, scipy, shapely.
"""
import json, struct, zlib
from collections import defaultdict
from multiprocessing import Pool
import numpy as np
import shapely as sh
from scipy import ndimage as nd
from scipy.spatial import Delaunay, cKDTree
from bank_cover import T, base, foundations, lift
from snow_streets import ROOT, batches

WIDE, OUT = 1.25, .45
GRADES, pages = foundations(), {}


def page(i, j):
    if (i, j) not in pages:
        f = T / f'cover/pages/{i}_{j}.bin'; pages[i, j] = None
        if f.exists() and (T / f'atlas/{i}_{j}.bin').exists():
            raw = f.read_bytes(); n = struct.unpack_from('<I', raw)[0]
            kind = np.frombuffer(zlib.decompress(raw[4:]), np.uint8).reshape(n * 768, n * 768, 4)[..., 0]
            if (kind == 8).any():
                mask = np.isin(kind, (0, 8)) & (nd.distance_transform_edt(kind != 8) < 2.2 * n)
                wide = nd.distance_transform_edt(~mask) < 7 * n
                pages[i, j] = n, mask, wide, base(i, j) + lift(f'{i}_{j}.bin', GRADES)
    return pages[i, j]


def around(p, wide=False):
    """Is there snow at each point, and how high is the ground."""
    snow, high = np.zeros(len(p), bool), np.full(len(p), -1e9)
    cell = ((p - 3) // 768).astype(int)
    for i, j in np.unique(cell, axis=0):
        got = page(i, j)
        if got is None: continue
        n, *mask, y = got; mask = mask[wide]; k = np.nonzero((cell == (i, j)).all(1))[0]
        q = p[k] - (i * 768 + 3, j * 768 + 3)
        at = np.minimum((q * n).astype(int), 768 * n - 1); snow[k] = mask[at[:, 1], at[:, 0]]
        at = q.round().astype(int); high[k] = y[at[:, 1], at[:, 0]]
    return snow, high


def town(slug):
    tris, owner = [], []
    for kind, path, at, raw in batches(slug):
        if not raw[0] or len(raw[2]) != len(raw[0]) // 36 * 48: continue
        if kind not in ('Sidewalk', 'Path', 'SandRoad', 'Paving', 'Kerb', 'Asphalt'): continue
        p = np.frombuffer(raw[0], '<f4').reshape(-1, 3, 3).astype(float)
        c = (np.frombuffer(raw[2], '<f4').reshape(-1, 3, 4)[:, 0, :3] * 255).round()
        up = (np.frombuffer(raw[1], '<f4').reshape(-1, 3, 3)[:, 0, 1] > .8) & ~(c == (154, 165, 107)).all(1)
        tris.append(p[up]); owner += [(path, at)] * int(up.sum())
    if not tris: return
    tris = np.concatenate(tris)
    close = around(tris.mean(1)[:, [0, 2]], True)[0]
    for k in range(3): close |= around(tris[:, k][:, [0, 2]], True)[0]
    if not close.any(): return
    tris, owner = tris[close], [o for o, k in zip(owner, close) if k]
    flat = sh.polygons(tris[:, :, [0, 2]]); ok = sh.area(flat) > 1e-5
    tris, flat, owner = tris[ok], flat[ok], [o for o, k in zip(owner, ok) if k]
    paved = sh.union_all(sh.buffer(flat, .03, join_style='mitre')).buffer(-.02)
    tree = sh.STRtree(flat)

    def top(p, near=None):
        a, b = tree.query(sh.points(p), predicate='dwithin', distance=OUT + .12)
        q = tris[b]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
        y = q[:, 0, 1] - (n[:, 0] * (p[a, 0] - q[:, 0, 0]) + n[:, 2] * (p[a, 1] - q[:, 0, 2])) / n[:, 1]
        y = np.clip(y, q[:, :, 1].min(1), q[:, :, 1].max(1))
        out = np.full(len(p), -1e9); np.maximum.at(out, a, y); return out

    spans = []
    for ring in sh.get_parts(sh.boundary(paved)):
        n = max(3, int(ring.length / .5)); at = np.arange(n) * ring.length / n
        p = sh.get_coordinates(sh.line_interpolate_point(ring, at)); q = np.roll(p, -1, 0); d = q - p
        d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); side = np.c_[-d[:, 1], d[:, 0]]; mid = (p + q) / 2
        inside = sh.contains_xy(paved, *(mid + side * .06).T); side[inside] *= -1
        snow, ground = around(mid + side * .7); high = top(mid)
        good = snow & (abs(ground - high) < .3) & ~sh.contains_xy(paved, *(mid + side * .5).T)
        spans += list(sh.linestrings(np.stack([p, q], 1)[good]))
    if not spans: return
    edge = sh.line_merge(sh.union_all(np.array(spans)))
    edge = sh.multilinestrings([l for l in sh.get_parts(edge) if l.length > 1.4])
    region = sh.intersection(paved.buffer(OUT, join_style='mitre'), edge.buffer(WIDE)); sh.prepare(region)
    line = sh.get_parts(edge)
    lips = np.concatenate([sh.get_coordinates(sh.line_interpolate_point(l, np.linspace(0, l.length, max(2, int(l.length / .7))))) for l in line])
    out = sh.get_coordinates(sh.segmentize(sh.intersection(sh.boundary(paved.buffer(OUT)), edge.buffer(OUT * 1.6)), .7))
    x0, z0, x1, z1 = region.bounds; cells = np.unique((sh.get_coordinates(sh.segmentize(edge, 2.)) // 4).astype(int), axis=0)
    cells = np.unique(np.concatenate([cells + (a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)]), axis=0)
    g = np.stack(np.meshgrid(np.arange(8) * .5, np.arange(8) * .5), -1).reshape(-1, 2); g = g + (g[:, 1:] / .5 % 2) * (.25, 0)
    grid = (cells[:, None] * 4. + g).reshape(-1, 2); grid = grid[sh.contains_xy(region.buffer(.4), *grid.T)]
    fixed = np.r_[lips, out]; grid = grid[cKDTree(fixed).query(grid)[0] > .26]
    spots = np.unique(np.r_[fixed, grid].round(3), axis=0); y = top(spots); good = y > -1e8
    d = sh.distance(edge, sh.points(spots)); inner = sh.contains_xy(paved, *spots.T)
    alpha = np.where(inner, np.clip(.86 - .86 * d / WIDE, 0, 1), .95)
    rest = np.where(inner, 1, np.clip(1.1 - d / OUT * 1.1, 0, 1))  # lies down into the snow outside
    ground = around(spots)[1]; down = ~inner & (abs(ground - y) < .4)
    good &= inner | down; y[down] += ((ground - y + .03) * (1 - rest))[down]
    tri = Delaunay(spots).simplices; c = spots[tri].mean(1)
    long = np.linalg.norm(spots[tri] - spots[np.roll(tri, 1, 1)], axis=2).max(1)
    xyz = np.c_[spots[:, 0], y + .008 + .022 * alpha, spots[:, 1]]
    tri = tri[good[tri].all(1) & (long < 1.1) & (np.ptp(y[tri], axis=1) < .3) & sh.contains_xy(region, *c.T) & (alpha[tri].max(1) > .1)]
    n = np.cross(xyz[tri[:, 1]] - xyz[tri[:, 0]], xyz[tri[:, 2]] - xyz[tri[:, 0]]); down = n[:, 1] < 0
    tri[down] = tri[down][:, ::-1]; n[down] *= -1
    smooth = np.zeros_like(xyz)
    for k in range(3): np.add.at(smooth, tri[:, k], n)
    smooth /= np.maximum(np.linalg.norm(smooth, axis=1, keepdims=True), 1e-9)
    groups = defaultdict(list)
    for i, o in enumerate(cKDTree(tris.mean(1)[:, [0, 2]]).query(c := spots[tri].mean(1))[1]): groups[owner[o]].append(i)
    print(slug, 'edge', round(edge.length), 'm', len(tri), 'triangles')
    for key, rows in groups.items():
        t = tri[rows][:, ::-1].reshape(-1); paint = np.c_[np.ones(len(t)), np.zeros(len(t)), rest[t], alpha[t]]
        yield key, len(t), b''.join(a.astype('<f4').tobytes() for a in (xyz[t], smooth[t], paint))


def work(slug): return list(town(slug))


if __name__ == '__main__':
    slugs = [p.parent.name for p in sorted((ROOT / 'town').glob('*/streets.json')) if (p.parent / 'earth.json').exists()]
    index, blob = {}, b''
    with Pool() as pool: found = pool.map(work, [s for s in slugs if s not in ('snow', 'kasa')], chunksize=1)
    for (path, at), points, raw in sum(found, []):
        z = zlib.compress(raw, 9); index.setdefault(path, {})[str(at)] = [len(blob), len(z), points]; blob += z
    head = json.dumps(index, separators=(',', ':')).encode()
    (T / 'places/snow_rim.bin').write_bytes(struct.pack('<I', len(head)) + head + blob); print('bytes', len(blob))

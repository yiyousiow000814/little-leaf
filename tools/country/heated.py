"""Heated zebra crossings of the snow country: find, drape, write heated.bin.

python tools/country/heated.py find  centres.json      list the white-barred crossings
godot --headless --path game -s ../tools/country/heated_dump.gd -- centres.json dump.bin
python tools/country/heated.py bake  centres.json dump.bin

Run again after changing the streets of one of PLACES. Needs numpy, scipy, shapely.
"""
from pathlib import Path
import json, struct, sys, zlib
import numpy as np
import shapely as sh
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[2] / 'game'
PLACES = ['kasa']
# Villages whose streets carry the painted light of the terrain.
PAINTED = {'kasa'}
WHITE = np.array([241, 237, 219]); OCHRE = [(229, 173, 73), (244, 203, 103)]
ROAD = {'Asphalt', 'TideStone', 'PebbleWide', 'WetSetts', 'SandRoad', 'Paving'}
WALK = {'Sidewalk', 'Pebble', 'Path', 'Herringbone', 'ShellStone'}
LIFT = .008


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
    white, ochre, where, warn, shade = [], [], [], [], []
    for path, at, p, c in marking(slug):
        w = (abs(c - WHITE) < 2).all(1)
        white.append(p[w]); where += [(path, at)] * int(w.sum())
        for ridge, o in enumerate(OCHRE):
            pads = p[(abs(c - o) < 2).all(1)]; ochre.append(pads); shade += [ridge] * len(pads); warn += [(path, at)] * (len(pads) * 3)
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
        reach = [float(max(half + .75, (sign * s[near & (sign * s > 0)]).max(initial=0.) + .5)) for sign in (-1, 1)]
        d = mid - c
        hit = (abs(d @ u) < half + .1) & (abs(d @ along) < g[:, 3].mean() / 2 + .1)
        found.append(dict(place=slug, x=float(c[0]), z=float(c[1]), u=u.tolist(), half=float(half), n=len(g),
                          long=float(np.median(g[:, 3]) / 2), reach=reach,
                          pads=np.nonzero(near.reshape(-1, 3).all(1))[0].tolist(),
                          paint=sorted({where[i] for i in np.nonzero(hit)[0]} | {warn[i] for i in np.nonzero(near)[0]})))
    pads = ochre.reshape(-1, 3, 3)
    for f in found: f['pads'] = pads[f['pads']], np.array(shade)[f['pads']]
    return sorted(found, key=lambda f: (f['x'], f['z']))


def noise(x, y, seed):
    out = 0.
    for f, a, p in ((.9, .5, 1.3), (2.1, .32, 4.1), (4.7, .18, 2.2)):
        out = out + a * np.sin(f * x + p + seed) * np.cos(f * 1.13 * y - p * 1.7 + seed * .7)
    return out


class Street:
    def __init__(self, tri, kind):
        self.tri = tri; self.kind = kind
        self.flat = sh.polygons(tri[:, :, :2])
        self.tree = sh.STRtree(self.flat)
        a, b, c = tri.transpose(1, 0, 2)
        n = np.cross(b - a, c - a); n[n[:, 2] < 0] *= -1
        self.n = n / np.linalg.norm(n, axis=1)[:, None]

    def height(self, q):
        z = np.full(len(q), np.nan)
        i, j = self.tree.query(sh.points(q), predicate='intersects')
        h = self.plane(j, q[i])
        order = np.argsort(h); z[i[order]] = h[order]
        gap = np.isnan(z)
        if gap.any():
            i, j = self.tree.query_nearest(sh.points(q[gap]), all_matches=False)
            t = self.tri[j]; edge = sh.get_coordinates(sh.shortest_line(self.flat[j], sh.points(q[gap])))[::2]
            z[np.nonzero(gap)[0][i]] = self.plane(j, edge)
        return z

    def plane(self, j, q):
        n, a = self.n[j], self.tri[j, 0]
        return a[:, 2] - (n[:, 0] * (q[:, 0] - a[:, 0]) + n[:, 1] * (q[:, 1] - a[:, 1])) / n[:, 2]


def outline(f, seed):
    lo, hi = f['reach']; v = f['long'] + .62
    box = sh.box(-lo, -v, hi, v).buffer(-.55).buffer(.55, quad_segs=8)
    ring = box.exterior; s = np.arange(0, ring.length, .075)
    p = sh.get_coordinates(sh.line_interpolate_point(ring, s))
    n = np.roll(p, -1, 0) - np.roll(p, 1, 0); n = np.stack([n[:, 1], -n[:, 0]], 1)
    n /= np.linalg.norm(n, axis=1)[:, None]
    if (n * p).sum() < 0: n = -n
    return p + n * (.15 * noise(p[:, 0], p[:, 1], seed))[:, None]


def packed(*arrays):
    raw = b''.join(a.tobytes() for a in arrays)
    return zlib.compress(raw, 9), len(raw)


def bake(f, street, seed):
    """Local frame: x across the road, y along it, z up."""
    ring = outline(f, seed); poly = sh.Polygon(ring).buffer(0); sh.prepare(poly)
    edge = poly.exterior
    pitch = (2 * f['half'] - .52) / (f['n'] - 1)
    phase = lambda x: (x + f['half'] - .26) / pitch + .5 + 100 * f['n']
    # Cut the finished street itself, so the slab bends with camber and kerb.
    grid = np.array([sh.box(x, y, x + .35, y + .35) for x in np.arange(-10.5, 10.5, .35) for y in np.arange(-3.5, 3.5, .35)])
    P, N, C, I = [], [], [], []; count = 0

    def drape(region, lift, code=None):
        nonlocal count
        sh.prepare(region)
        cells = grid[sh.intersects(region, grid)]
        i, j = street.tree.query(cells, predicate='intersects')
        bits = sh.intersection(sh.intersection(cells[i], street.flat[j]), region)
        ok = sh.area(bits) > 1e-6; bits, i, j = bits[ok], i[ok], j[ok]
        high = street.plane(j, sh.get_coordinates(sh.point_on_surface(bits)))
        # Kerb, road and pavement overlap by a hand. The top one shows; the rest
        # stays just under it, so no snow is seen through the steps between them.
        done, pieces = {}, []
        for m in np.lexsort((-high, i)):
            under = done.get(i[m])
            g = bits[m] if under is None else sh.difference(bits[m], under)
            done[i[m]] = bits[m] if under is None else sh.union(under, bits[m])
            for part, low in [(x, 0.) for x in sh.get_parts(g)] + ([] if under is None else [(x, .006) for x in sh.get_parts(sh.intersection(bits[m], under))]):
                if part.geom_type != 'Polygon' or part.area < 1e-6: continue
                whole = sh.equals(sh.convex_hull(part), part)
                pieces += [(q, j[m], low) for q in ([part] if whole else sh.get_parts(sh.constrained_delaunay_triangles(part)))]
        for g, k, low in pieces:
            q = sh.get_coordinates(sh.get_exterior_ring(sh.normalize(g)))[:-1]
            P.append(np.c_[q, street.plane(np.full(len(q), k), q) + (lift - low) / max(street.n[k, 2], .3)]); N.append(np.repeat(street.n[k][None], len(q), 0))
            C.append(np.full(len(q), street.kind[k] if code is None else code)); m = np.arange(1, len(q) - 1)
            I.append(np.stack([np.zeros_like(m), m, m + 1], 1) + count); count += len(q)

    # Tactile strip: the surveyed plates and ridges are let into the slab.
    tiles, ridge = f['local_pads']; flat = sh.polygons(tiles)
    plates = sh.union_all(sh.buffer(flat[ridge == 0], .001, join_style='mitre')); bumps = sh.union_all(flat[ridge == 1])
    drape(poly.difference(plates), LIFT); drape(plates, LIFT, .2); drape(bumps, LIFT + .005, .3)
    # Upright kerb faces have no plan area. Bring them along whole, facing the road.
    for t in street.faces:
        if sh.contains_xy(poly, *t[:, :2].T).sum() < 2: continue
        n = np.cross(t[1] - t[0], t[2] - t[0]); n /= max(np.linalg.norm(n), 1e-9)
        if n[:2] @ t[:, :2].mean(0) > 0: n = -n
        P.append(t + n * .0015 + (0, 0, LIFT + .001)); N.append(np.repeat(n[None], 3, 0)); C.append(np.full(3, .5))
        I.append(np.array([[0, 1, 2]]) + count); count += 3
    P = np.concatenate(P); N = np.concatenate(N); C = np.concatenate(C); I = np.concatenate(I)
    depth = sh.distance(edge, sh.points(P[:, :2]))
    slab = dict(p=P, n=N, uv=P[:, :2], uv2=np.c_[phase(P[:, 0]), depth], i=I, c=np.c_[C, np.ones((len(C), 3))])

    # The rim: thick between lanes, crushed flat by tyres and by feet.
    n = np.roll(ring, -1, 0) - np.roll(ring, 1, 0); n = np.stack([n[:, 1], -n[:, 0]], 1)
    n /= np.linalg.norm(n, axis=1)[:, None]
    if (n * ring).sum() < 0: n = -n
    for _ in range(6): n = (np.roll(n, 1, 0) + n * 2 + np.roll(n, -1, 0)); n /= np.linalg.norm(n, axis=1)[:, None]
    x, y = ring.T
    lane = f['half'] / 2
    tyre = np.min([abs(abs(x) - lane - o) for o in (-.76, .76)], axis=0)
    crushed = np.clip((tyre - .13) / .22, 0, 1)
    ends = np.clip((abs(x) - f['half'] - .2) / .5, 0, 1)
    lump = np.clip(.72 + .75 * noise(2.6 * x, 2.6 * y, seed + 3) + .3 * noise(7 * x, 7 * y, seed), .12, 1.5)
    tall = .052 * lump * (.16 + .84 * np.maximum(crushed, ends)) * (1 - .62 * ends * (abs(y) < 1.5))
    wide = .75 + .5 * noise(1.9 * x, 1.9 * y, seed + 9)
    at = np.array([-.13, -.085, -.04, .0, .05, .11, .18, .27, .37, .48])
    up = np.array([-.05, .16, .55, .86, 1., .97, .8, .5, .2, -.02])
    a = np.where(at > 0, at[None] * wide[:, None] * 1.25, at[None])
    q = ring[:, None] + n[:, None] * a[:, :, None]
    base = street.height(q.reshape(-1, 2)).reshape(q.shape[:2])
    rough = .009 * noise(19 * q[:, :, 0], 19 * q[:, :, 1], seed) * np.clip(up, 0, 1)
    z = base + LIFT + .002 + tall[:, None] * up[None] + rough * np.minimum(1, tall[:, None] / .02)
    R, S = z.shape; r = np.arange(R)[:, None]; s = np.arange(S - 1)[None]; w = (r + 1) % R
    quad = np.stack([r * S + s, r * S + s + 1, w * S + s + 1, r * S + s, w * S + s + 1, w * S + s], 2).reshape(-1, 3)
    P = np.concatenate([q, z[:, :, None]], 2).reshape(-1, 3)
    t = P[quad]; fn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); fn[fn[:, 2] < 0] *= -1
    N = np.zeros_like(P)
    for k in range(3): np.add.at(N, quad[:, k], fn)
    N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
    A = np.tile(np.array([0, .75, 1, 1, 1, 1, 1, .8, .4, 0.]), R)
    H = np.repeat(np.clip(tall / .05, 0, 1), S)
    rim = dict(p=P, n=N, uv=P[:, :2], uv2=np.c_[phase(P[:, 0]), np.tile(-at, R)], i=quad, c=np.c_[np.zeros_like(A), H, A, np.ones_like(A)])
    return slab, rim


def main():
    if sys.argv[1] == 'find':
        spots = [f for slug in PLACES for f in find(slug)]
        Path(sys.argv[2]).write_text(json.dumps([[f['x'], f['z']] for f in spots]))
        for f in spots: print(f['place'], round(f['x'], 1), round(f['z'], 1), f['n'], [round(r, 2) for r in f['reach']], round(f['half'], 2))
        return
    dump = open(sys.argv[3], 'rb').read()
    head = 4 + struct.unpack_from('<I', dump)[0]
    kinds = {(path, at): kind for slug in PLACES for kind, path, at, _ in batches(slug)}
    tri, kind, owner = [], [], []
    for path, at, start, n in json.loads(dump[4:head]):
        name = kinds.get((path, at))
        code = 0. if name in ROAD else 1. if name in WALK else .5 if name in ('Kerb', 'Stone') else None
        if code is None: continue
        owner += [(path, at)] * (n // 3)
        tri.append(np.frombuffer(dump, '<f4', n * 3, head + start).reshape(-1, 3, 3).astype(float)); kind += [code] * (n // 3)
    tri = np.concatenate(tri); kind = np.array(kind); mid = tri.mean(1)[:, [0, 2]]
    rows, paint, beds, body = [], {}, {}, bytearray()
    for number, f in enumerate(f for slug in PLACES for f in find(slug)):
        ux, uz = f['u']; near = np.hypot(*(mid - (f['x'], f['z'])).T) < 11.
        d = tri[near] - (f['x'], 0, f['z'])
        local = np.stack([d[:, :, 0] * ux + d[:, :, 2] * uz, d[:, :, 2] * ux - d[:, :, 0] * uz, d[:, :, 1]], 2)
        ok = np.linalg.norm(np.cross(local[:, 1] - local[:, 0], local[:, 2] - local[:, 0]), axis=1) > 1e-6
        flat = kind[near][ok]; local = local[ok]
        n = np.cross(local[:, 1] - local[:, 0], local[:, 2] - local[:, 0]); steep = abs(n[:, 2]) < .3 * np.linalg.norm(n, axis=1)
        street = Street(local[~steep], flat[~steep]); street.faces = local[steep]
        tiles, ridge = f['pads']; e = tiles - (f['x'], 0, f['z'])
        f['local_pads'] = np.stack([e[:, :, 0] * ux + e[:, :, 2] * uz, e[:, :, 2] * ux - e[:, :, 0] * uz], 2), ridge
        y = float(street.height(np.zeros((1, 2)))[0]); row = [f['x'], y, f['z'], ux, uz, f['half'], f['long']]
        for part in bake(f, street, number * 1.7):
            def world(a, o=0.): return np.stack([a[:, 0] * ux - a[:, 1] * uz, a[:, 2] - o, a[:, 0] * uz + a[:, 1] * ux], 1).astype('<f4')
            i, p, n = part['i'], world(part['p'], y), world(part['n'])
            back = (np.cross(p[i[:, 2]] - p[i[:, 0]], p[i[:, 1]] - p[i[:, 0]]) * n[i[:, 0]]).sum(1) < 0
            i[back] = i[back][:, ::-1]
            data, size = packed(world(part['p'], y), world(part['n']), part['uv'].astype('<f4'), part['uv2'].astype('<f4'),
                                (part['c'] * 255).round().astype('u1'), part['i'].astype('<i4'))
            row.append([len(body), len(data), size, len(part['p'])]); body += data
        row += [int(f['place'] in PAINTED), f['reach'][0] - .35, f['reach'][1] - .35]; rows.append(row)
        for path, at in {owner[i] for i in np.nonzero(near)[0]}: beds.setdefault(path, {}).setdefault(str(at), []).append(number)
        for path, at in f['paint']: paint.setdefault(path, {}).setdefault(str(at), []).append(number)
        print(f['place'], number, [r[3] for r in row[7:9]], 'vertices')
    head = json.dumps(dict(crossings=rows, paint=paint, beds=beds), separators=(',', ':')).encode()
    (ROOT / 'terrain/places/heated.bin').write_bytes(struct.pack('<I', len(head)) + head + body)
    print(len(rows), 'crossings,', len(body), 'bytes')


main()

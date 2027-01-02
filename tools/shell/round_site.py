"""Shell-house revision. Independent static light map and passenger quay paving."""
from pathlib import Path
import json
import struct
import zlib

import numpy as np


ROOT = Path(__file__).resolve().parents[2] / 'game' / 'shell'
SCALE = 7
# The survey keeps the chime pavilion. All other building owners are replaced.
PAVILION = '2168'
# Original vertex spans in island.bin. The new landing covers these pile heads.
PILES = {'pier22': (2091, 2433, 2721, 3693, 3981, 4269),
         'pier35': (1092, 1380, 1722, 2280, 2784, 4926),
         'pier36': (1458, 1746, 2034)}

# 新平面.json > 加地 > 码头前的石板地. Consecutive duplicate points omitted.
QUAY = [(5871,15777.6),(5847.1,15787.9),(5847,15787.9),(5846.9,15787.9),
        (5829,15790.8),(5812.9,15796.5),(5812.7,15796.5),(5812.1,15796.7),
        (5809.3,15797.5),(5809.1,15797.5),(5808.8,15797.6),(5796,15800.53),
        (5796,15808.67),(5840.19,15796.98),(5847.29,15794.88),(5852.39,15793.38),
        (5857.19,15791.98),(5859.09,15791.48),(5859.1,15791.48),(5860.7,15791.08),
        (5862.2,15790.78),(5863.5,15790.48),(5864.7,15790.18),(5865.8,15789.98),
        (5866.9,15789.88),(5869.2,15789.58),(5871.5,15789.38),(5872.8,15789.28),
        (5876.8,15789.28),(5878.2,15789.38),(5879.9,15789.48),(5881.3,15789.58),
        (5882.6,15789.68),(5884.6,15789.98),(5886,15790.18),(5886,15781.17),
        (5877,15777.1)]


def pier(f, height):
    """Continuous 2.20 m landing over the two original wooden platforms."""
    import random
    import shapely as sh
    from shapely.affinity import rotate
    from mesh import shade
    rng = random.Random(13485)
    footprint = sh.orient_polygons(sh.Polygon(QUAY))
    top = 2.20
    def pave(poly, level, color, solid=False):
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(poly)):
            a, b, c, _ = sh.orient_polygons(tri).exterior.coords
            f.tri((*a,level), (*b,level), (*c,level), color, solid)

    # Keep the physical deck seamless, including the area over open water.
    pave(footprint, top-.009, '8b8374', True)
    pivot = footprint.centroid
    field = rotate(footprint, 15, origin=pivot)
    x0, y0, x1, y1 = field.bounds
    sh.prepare(field)
    y = y0
    row = 0
    while y < y1:
        depth = rng.uniform(.56, .78)
        x = x0 - (row % 2)*.51
        while x < x1:
            width = rng.uniform(.81, 1.36)
            tile = sh.box(x+.009, y+.009, x+width-.009, y+depth-.009)
            x += width
            if not field.intersects(tile):
                continue
            tile = rotate(field.intersection(tile), -15, origin=pivot)
            tint = rng.choice(('c1b59d','c4bca6','beb6a3','b4b2a3','c8b7a0'))
            pave(tile, top, shade(tint, rng.uniform(.95, 1.04)))
        y += depth
        row += 1
    # Wall down to the water wherever the surveyed edge extends beyond land.
    edge = list(footprint.exterior.coords)
    for a, b in zip(edge, edge[1:]):
        length = np.hypot(b[0]-a[0], b[1]-a[1])
        if length < .001:
            continue
        segments = max(1, round(length/1.06))
        prev = a
        for j in range(1, segments+1):
            pt = tuple(u+(v-u)*j/segments for u, v in zip(a, b))
            base = max(-.76, min(height(*prev), height(*pt), 1.64)-.26)
            f.q((*prev,base), (*pt,base), (*pt,2.033), (*prev,2.033),
                shade('918775', rng.uniform(.90, 1.08)))
            f.q((*prev,2.033), (*pt,2.033), (*pt,top), (*prev,top),
                shade('c1b59d', rng.uniform(.92, 1.04)))
            prev = pt


def read_chunk(fp, skip=False):
    expected, length = struct.unpack('<II', fp.read(8))
    if skip:
        fp.seek(length, 1)
        return
    data = zlib.decompress(fp.read(length))
    assert len(data) == expected
    return np.frombuffer(data, '<f4')


def static_meshes(fp, survey, origin):
    owners = json.loads((ROOT / 'island_owners.json').read_bytes())['owners']
    omit = {}
    for key, owner in owners.items():
        if key != PAVILION:
            for name, (_, count) in owner['groups'].items():
                omit[name] = omit.get(name, 0) + count
    for name, size in survey['groups']:
        if name in omit:
            assert omit[name] == size*3, f'Partially shared group {name}'
            for _ in range(3):
                read_chunk(fp, True)
            continue
        points = read_chunk(fp).reshape(-1, 3)
        read_chunk(fp, True)
        read_chunk(fp, True)
        if name == 'objects163_438':
            # Lamp inside the new entrance. Verify the span before skipping it.
            lamp = points[840:1263]
            assert np.max(abs(lamp[:, (0, 2)] - (5871.4, 15782.3))) < .32
            points = np.concatenate((points[:840], points[1263:]))
        if name in PILES:
            points = points.copy()
            for start in PILES[name]:
                y = points[start:start+288, 1]
                assert np.isclose(y.max(), 2.47) and y.min() == -4.
                y[y > 2.] -= .34
        points = points-origin
        if not name.startswith('Grove'):
            yield points
            continue
        # Preserve the original float32 rounding in sun.py for individual fronds.
        local = points+origin
        for variant, x, y, z, a, width, height in survey['grove']:
            if variant == int(name[-1]):
                c, s = np.cos(a)*width, np.sin(a)*width
                rot = np.array([[c, 0, -s], [0, height, 0], [s, 0, c]], 'f')
                yield local @ rot.T + (np.array([x, y, z], 'f')-origin)


def bake():
    """Match sun.py's two channels, omitting legacy houses and all drivable cars."""
    from scipy.ndimage import maximum_filter, gaussian_filter
    survey = json.loads((ROOT / 'island.json').read_bytes())
    w, d = survey['size']
    east, south = survey['origin']
    origin = np.array([east, 0., south], 'f')
    atlas = np.zeros((d*SCALE, w*SCALE), 'f')
    occ = np.zeros_like(atlas)

    def scatter(tris):
        x, y, z = tris.reshape(-1, 3).T
        for field, u, v in ((atlas, x+y*.658, z-y*.613), (occ, x, z)):
            i = np.clip((v*SCALE).astype(np.int32), 0, d*SCALE-1)
            j = np.clip((u*SCALE).astype(np.int32), 0, w*SCALE-1)
            np.maximum.at(field, (i, j), y)

    def draw(t):
        if not len(t):
            return
        extent = np.abs(t[:, [1, 2, 0]]-t).max(axis=2)
        large = extent.max(axis=1) > .161
        scatter(t[~large])
        # Bisect the longest edge until the face fits the reference sampling grid.
        i = extent[large].argmax(axis=1)
        big = t[large][np.arange(len(i))[:, None], (i[:, None]+np.arange(3)) % 3]
        for start in range(0, len(big), 60000):
            a, b, c = big[start:start+60000].transpose(1, 0, 2)
            mid = (a+b)*.5
            draw(np.concatenate([np.stack(row, axis=1) for row in ((a, mid, c), (b, c, mid))]))

    with (ROOT / 'island.bin').open('rb') as fp:
        heights = read_chunk(fp).reshape(d+1, w+1)
        read_chunk(fp, True)
        read_chunk(fp, True)
        for points in static_meshes(fp, survey, origin):
            draw(points.reshape(-1, 3, 3))
        assert fp.read(1) == b''
    floor = np.repeat(np.repeat(heights[:-1, :-1], SCALE, 0), SCALE, 1)
    mask = np.clip((occ-floor)*1.35, 0, 1)
    ao = gaussian_filter(mask, 2.8)*.57 + gaussian_filter(mask, 10.)*.43
    image = np.stack([maximum_filter(atlas, 2)/24., ao], axis=-1)
    assert np.isfinite(image).all()
    raw = np.rint(np.clip(image, 0, 1)*255).astype('u1').tobytes()
    (ROOT / 'round_light.bin').write_bytes(zlib.compress(raw, 3))
    print('round_light.bin', atlas.shape, len(raw), 'unpacked bytes')


if __name__ == '__main__':
    bake()

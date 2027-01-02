"""Restore the air inside Baihe's surveyed rooms and above their stairs.

The early exterior is a solid silhouette with full-width plinth caps.
Clip *only* the overlapping exterior primitives, against the room, not a
player trace. All inserted triangles retain the source colour and normals.
"""
import numpy as np

from flight_clearance import GAME, PLACES, append, corrected, dw, encode, meshes

# #740 7b3ac4cc: 白鹤城/房子设计/大房子/大房子.json. Coordinates [u, v, height],
# v positive inside. End the cut inside a lining, not coplanar with it.
GATE = [((-7.44, .56, -.015), (-4.16, 7.44, 5.19)),
        ((-7.58, .42, 5.18), (7.58, 7.58, 6.93))]
ROOMS = {
    215: GATE,
    217: GATE,
    205: [((-12.86, .72, .015), (12.86, 25.18, .76)),
          ((-12.86, 1.60, 8.48), (12.86, 24.40, 11.12)),
          ((5.16, 8.96, 8.95), (8.04, 14.24, 13.00)),
          ((-8.04, 6.16, 11.10), (8.04, 19.84, 15.84)),
          ((-1.38, 11.62, 11.18), (1.38, 14.38, 65.46))],
    206: [((-6.60, .37, .015), (6.60, 13.60, .31))],
    207: [((-3.10, .37, .015), (3.10, 25.60, .31))],
    208: [((-4.10, .37, .015), (4.10, 21.60, .31))],
    211: [((-2.60, 1.90, .015), (2.60, 7.10, .76)),
          ((-1.06, 3.44, .72), (1.06, 5.56, 23.4)),
          ((-2.28, 2.22, 23.4), (2.28, 6.78, 25.66))],
    216: [((-3.43, .56, -.015), (3.43, 3.84, 5.19)),
          ((-3.58, .42, 5.18), (3.58, 15.58, 6.93))],
    2416: [((-2.10, .37, .015), (2.10, 4.60, .31))],
}


def carve(face, low, high):
    """Subtract an axis-aligned room in local space, keeping source winding."""
    rem = face
    pieces = []
    for axis in (2, 0, 1):
        for sign, edge in ((1, low[axis]), (-1, high[axis])):
            dist = sign * (rem[:, axis] - edge)
            if min(dist) >= 0:
                continue
            if max(dist) <= 0:
                return [face]
            inside, outside = [], []
            for i, point in enumerate(rem):
                if dist[i-1] * dist[i] < 0:
                    t = dist[i-1] / (dist[i-1] - dist[i])
                    cut = rem[i-1] + t * (point-rem[i-1])
                    inside.append(cut)
                    outside.append(cut)
                if dist[i] >= 0:
                    inside.append(point)
                if dist[i] <= 0:
                    outside.append(point)
            pieces.append(np.asarray(outside))
            rem = np.asarray(inside)
    return pieces


def trim(data, frame, cuts):
    x, y, z, a, b = frame[1:6]
    local = (data[:, :, :3] - [x, y, z]) @ [[a, b, 0], [0, 0, 1], [b, -a, 0]]
    source = np.concatenate((local, data), axis=2)
    mask = np.zeros(len(data), dtype=bool)
    output = []
    candidate = np.zeros(len(data), dtype=bool)
    for lo, hi in cuts:
        candidate |= (local.max(1) > lo).all(1) & (local.min(1) < hi).all(1)
    for j in np.flatnonzero(candidate):
        face = source[j]
        polys = [face]
        for lo, hi in cuts:
            polys = [p for poly in polys for p in carve(poly, lo, hi)]
        if len(polys) == 1 and polys[0] is face:
            continue
        mask[j] = True
        p = data[j, :, :3].astype(float)
        normal = np.cross(p[1]-p[0], p[2]-p[0])
        for poly in polys:
            for i in range(2, len(poly)):
                t = poly[[0, i-1, i], 3:].astype("<f4")
                p = t[:, :3].astype(float)
                test = np.cross(p[1]-p[0], p[2]-p[0])
                if test @ normal > 0 and np.linalg.norm(test) > 2e-6:
                    output.append(t)
    return mask, output


# Gate inventory. Each yard is ordered along its outline. Preserve the little
# stepped plinth, wall and coping profile, clipping only across the approach.
# owner, tile offset, opening across u, masonry start/count, foundation start
GATES = [
    (13145, 6836363, (-1.58, .38), 2855, 20, None),
    (13145, 7775412, (-1.58, .38), 2848, 20, None),
    (13157, 7775412, (-.45, 1.05), 2332, 20, None),
    (16478, 5120420, (-1.82, 1.82), 552, 60, 347),
    (16502, 4024092, (-1.82, 1.82), 10555, 60, 10016),
    (16503, 4024092, (-1.82, 1.82), 10635, 40, 10056),
]


def arches(patches, plans):
    import shapely as sh
    from entry_passage import source
    from entry_audit import decode

    path = "town/crane/yards00.bin"
    prior = decode(PLACES/"yard_fix.bin", True)[1]
    passage = decode(PLACES/"passage.bin", True)[1]
    for off in sorted(set(g[1] for g in GATES)):
        raw = source(path, off, {})
        data = source(path, off, prior)
        if (path, off) in passage:
            data = corrected(data, passage[path, off])
        mask = np.zeros(len(data), bool)
        output = []
        for k, stream, (left, right), first, count, base in GATES:
            if stream != off:
                continue
            x, y, z, a, b = plans[k][1:6]
            origin = np.array([x, y, z])
            tangent = np.array([a, 0., b])
            tangent /= np.linalg.norm(tangent)
            frame = np.array([tangent, [0, 1, 0], [tangent[2], 0, -tangent[0]]])
            units = [(first, count)]
            if base is not None:
                units.append((base, count//2))
            ranges = np.concatenate([np.arange(start, start+length) for start,length in units])
            part = raw[ranges]
            local = (part[:, :, :3] - origin) @ frame.T
            assert local[:, :, 2].max() < -.45 and local[:, :, 2].min() > -3.32
            # Older gate clipping retained the bottom masonry right across
            # the entrance. Match all remaining pieces in the original span,
            # including the cropped triangles appended by yard_fix.
            source_pts = (data[:, :, :3] - origin) @ frame.T
            hit = ((source_pts >= local.min((0,1)) - .004) &
                   (source_pts <= local.max((0,1)) + .004)).all((1,2))
            if base is None:
                original = {t.tobytes() for t in part}
                hit = np.asarray([t.tobytes() in original for t in data])
                assert hit.sum() == len(part)
            expected = {16478: 124, 16502: 122, 16503: 80}.get(k, count)
            assert not (mask & hit).any() and hit.sum() == expected
            mask |= hit
            for side, edge in [(-1,left), (1,right)]:
                # The gate cap is the precise cross section of the cut, not
                # a square pillar. Each course was authored as a strip of quads.
                outlines = []
                for start, length in units:
                    strip = raw[start:start+length]
                    section = []
                    for j in range(0,length,2):
                        u,v,w = strip[j,:,:3].astype(float)
                        if base == start and j%10 not in (0,4,8):
                            continue
                        ends = [u,v,w,strip[j+1,2,:3].astype(float)]
                        for a0,a1 in zip(ends,ends[1:]+ends[:1]):
                            lo,hi = (np.array([a0,a1])-origin)@tangent - edge
                            if lo*hi < 0:
                                p = (a0+lo/(lo-hi)*(a1-a0)-origin) @ frame.T
                                section.append(tuple(p[1:]))
                    if start == base:
                        ring = sh.MultiPoint(section).convex_hull
                    else:
                        # Each pair traces one course, already in profile order.
                        ring = sh.Polygon(section)
                    assert ring.is_valid and ring.area > .06
                    outlines.append(ring)
                profile = sh.union_all(outlines)
                for t in sh.constrained_delaunay_triangles(profile).geoms:
                    face = np.tile(part[0,0],(3,1))
                    yz = np.asarray(t.exterior.coords)[:3]
                    face[:,:3] = origin + np.column_stack((np.full(3,edge),yz)) @ frame
                    face[:,3:6] = -side*tangent
                    v = face[:,:3]
                    cross = np.cross(v[1]-v[0],v[2]-v[0])
                    if np.linalg.norm(cross) > .000001:
                        output.append(face if cross@face[0,3:6] < 0 else face[::-1])
            cut, remaining = trim(part, plans[k], [((left,-3.5,-2),(right,0,3))])
            output.extend(remaining)
            output.extend(part[~cut])
        append(patches, (path,off), data, mask, output)
    # Brewery: one full bay in each parallel run. All remaining rails
    # terminate against their existing posts.
    data = source(path,8096591,prior)
    mask = np.zeros(len(data),bool)
    mask[7104:7140] = True
    mask[6336:6372] = True
    assert abs(data[7104,0,0]-25912.76)<.3
    assert abs(data[6336,0,0]-25912.0)<.3
    append(patches,(path,8096591),data,mask,[])


def bake():
    patches = {}
    with (GAME/"town/interior_data/crane.bin").open("rb") as f:
        plans = {int(r[0]): r for r in dw.header(f)}
    for k, material, addr, data in meshes("crane", ROOMS, {"Walls"}):
        print(k, material)
        append(patches, addr, data, *trim(data, plans[k], ROOMS[k]))
    assert len(patches) == len(ROOMS)
    arches(patches, plans)
    out = PLACES/"crane_flights.bin"
    tmp = out.with_suffix(".part")
    tmp.write_bytes(encode([], patches))
    tmp.replace(out)


if __name__ == "__main__":
    bake()

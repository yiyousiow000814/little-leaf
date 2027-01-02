"""Move each surveyed warning pad as one piece, leaving its map anchor alone."""

import json
import struct
from collections import defaultdict

import numpy as np
import places as c
import shapely as sh

xy = {
    "dongcha": [(10978.2, 6908.2)],
    "maple": [(24248.1, 7115), (24590.1, 7125.4)],
    "luoyu": [(6652.4, 7042.9)],
    "onsen": [(23063.11, 7028.03)],
    "antler": [(27010.43, 9366.17)],
    "barley": [(27010.43, 9366.17)],
}
g = c.ROOT


def blocks(slug):
    p = g / "town" / slug / "earth.json"
    if not p.is_file():
        p = g / "wheat" / slug / "village.json"
    for layer, path, names, head in c.sources(p, c.read_json(p)):
        if layer not in ("earth", "streets", "village"):
            continue
        with path.open("rb") as f:
            for _ in range(head):
                c.read(f, False)
            for key, _ in names:
                off = f.tell()
                v = c.read(f).reshape(-1, 3, 3)
                c.read(f, False)
                colors = c.read(f).reshape(-1, 3, 4)[:, 0, :3]
                if not head:
                    c.read(f, False)
                yield path.relative_to(g).as_posix(), off, key, v, colors


def gather(slug, x, y):
    rows = []
    apron = []
    kerb = []
    origin = np.array([x, y])
    for path, pos, key, v, color in blocks(slug):
        if key not in ("Walk", "Marking", "Sidewalk", "Kerb"):
            continue
        idx = np.flatnonzero(
            (np.min(abs(v[:, :, 0] - x), 1) < 8) & (np.min(abs(v[:, :, 2] - y), 1) < 8)
        )
        if not idx.size:
            continue
        cp = (color[idx, 0] * 255).round().astype(int)
        if key == "Walk" or key == "Marking":
            active = np.isin(cp, [229, 244, 199, 218]) & (
                np.linalg.norm(v[idx].mean(1)[:, [0, 2]] - origin, axis=1) < 2.8
            )
            if active.any():
                rows.append(
                    (path, pos, v.nbytes, idx[active], v[idx[active]], cp[active])
                )
        if key == "Walk":
            apron.extend(v[idx[cp == 226]])
        elif key == "Sidewalk":
            apron.extend(v[idx])
        elif key == "Kerb":
            kerb.extend(v[idx])
    return rows, np.asarray(apron, dtype=float), np.asarray(kerb, dtype=float)


def fit(slug, x, y, changes):
    rows, apron, lip = gather(slug, x, y)
    meshes = np.concatenate([q[4] for q in rows])
    origin = np.array((x, y))
    pts = meshes[:, :, [0, 2]].reshape(-1, 2) - origin
    mat = sh.MultiPoint(pts).minimum_rotated_rectangle
    axes = np.diff(np.asarray(mat.exterior.coords), axis=0)
    u = axes[np.argmax(np.linalg.norm(axes, axis=1))]
    u = u / np.linalg.norm(u)
    verts = apron[:, :, [0, 2]] - origin
    polygons = sh.polygons(verts)
    tree = sh.STRtree(polygons)
    walk = sh.union_all(polygons).buffer(0.004)
    kerb = sh.union_all(sh.polygons(lip[:, :, [0, 2]] - origin))
    sh.prepare(walk)
    variants = []
    for sign in (-1, 1):
        n = np.array([-u[1], u[0]]) * sign
        for factor in (1.0, 0.94, 0.86, 0.77, 0.68, 0.57):
            for width in (1.0, 0.93, 0.84, 0.72, 0.62):
                # Original warning bands run along the kerb.
                uv = np.array(
                    [
                        [i * max(abs(pts @ u)) * width, j * max(abs(pts @ n)) * factor]
                        for i, j in [(-1, -1), (-1, 1), (1, 1), (1, -1)]
                    ]
                )
                box = uv @ np.stack([u, n])
                step, t = np.meshgrid(
                    np.arange(0.0, 2.2, 0.01), np.arange(-0.64, 0.65, 0.08)
                )
                offset = step.reshape(-1, 1) * n + t.reshape(-1, 1) * u
                checks = sh.polygons(box + offset[:, None, :])
                ok = sh.contains(walk, checks)
                # The onsen porch projects over the northern pavement.
                if slug == "onsen":
                    ok &= (box[:, 1].min() + offset[:, 1]) > -0.81
                if not ok.any():
                    continue
                ix = np.flatnonzero(ok)
                gap = sh.distance(kerb, checks[ix])
                idx = ix[(gap >= 0.299) & (gap < 0.316)]
                if not idx.size:
                    continue
                scores = step.ravel()[idx] + abs(t.ravel()[idx]) * 2
                choice = idx[scores.argmin()]
                variants.append(
                    (
                        factor * width,
                        -float(scores.min()),
                        width,
                        factor,
                        offset[choice],
                        n,
                    )
                )
                if width == 1:
                    break
            if variants and variants[-1][0] == 1:
                break
    if not variants:
        raise ValueError((slug, x, y))
    _, _, width, factor, offset, n = max(variants, key=lambda q: q[:2])
    pos = (pts @ u)[:, None] * u * width + (pts @ n)[:, None] * n * factor + offset
    # Solve against the projected edge of the *whole* pad, not its centre.
    shape = sh.MultiPoint(pos).convex_hull
    gap = sh.distance(kerb, shape)
    correction = 0.0
    for delta in np.arange(0.001, 0.031, 0.001):
        candidate = sh.Polygon(np.asarray(shape.exterior.coords) - delta * n)
        if sh.contains(walk, candidate) and abs(
            sh.distance(kerb, candidate) - 0.30
        ) < abs(gap - 0.30):
            correction = delta
            gap = sh.distance(kerb, candidate)
    pos -= correction * n
    print(slug, x, y, width, factor, offset - correction * n, gap)
    # Exact heights on the baked triangles, keeping each stud just above its base.
    a, b = tree.query(sh.points(pos), predicate="intersects")
    b2 = np.full(len(pos), -1)
    b2[a] = b
    if (b2 < 0).any():
        b2[b2 < 0] = tree.nearest(sh.points(pos[b2 < 0]))
    xyz = apron[b2]
    normal = np.cross(xyz[:, 1] - xyz[:, 0], xyz[:, 2] - xyz[:, 0])
    assert abs(normal[:, 1]).min() > 1.0e-9
    h = (
        xyz[:, 0, 1]
        - ((pos + origin - xyz[:, 0, [0, 2]]) * normal[:, [0, 2]]).sum(1) / normal[:, 1]
    )
    start = 0
    for path, addr, size, idx, v, color in rows:
        end = start + 3 * len(v)
        out = v.copy()
        out[:, :, [0, 2]] = (pos[start:end] + origin).reshape(-1, 3, 2)
        out[:, :, 1] = (
            h[start:end].reshape(-1, 3)
            + {"luoyu": .016, "dongcha": .016, "onsen": .011}.get(slug, 0.)
            + np.where(np.isin(color, [229, 199]), 0.01, 0.015)[:, None]
        )
        changes[path, addr, size].append((idx, out))
        start = end


def onsen_crosswalk(changes):
    """Keep the warning grid out of the bridge landing, and check paint
    against every road triangle touched, not only its corner samples."""
    data = {}
    for name, off, kind, v, color in blocks("onsen"):
        if kind not in ("Marking","TideStone","Sidewalk"):
            continue
        idx = np.flatnonzero(np.linalg.norm(v.mean(1)[:,[0,2]]-[23066,7027],axis=1)<9.)
        if len(idx):
            data[kind] = (name,off,v.nbytes,idx,v[idx].astype(float),color[idx])
    name, off, size, idx, markings, colors = data["Marking"]
    channels = np.rint(colors[:,0]*255)
    road, walk = data["TideStone"][4], data["Sidewalk"][4]
    def substrate(surface):
        shapes = sh.polygons(surface[:,:,[0,2]])
        return shapes, sh.STRtree(shapes)
    def plane(t):
        matrix = np.column_stack((t[:,[0,2]]-t[0,[0,2]], np.ones(3)))
        return np.linalg.solve(matrix,t[:,1])

    # Thread a shorter pad between the end of the landing and the lamp.
    u = np.array([.3455,.9384])
    n = np.array([.9384,-.3455])
    origin = [23070.894,7025.165]
    ids = np.flatnonzero(np.isin(channels,[229,244]) & (markings[:,:,0].mean(1)>23068))
    patch = markings[ids].copy()
    delta = patch[:,:,[0,2]]-origin
    p = ((delta@u)*.385+1.392)[:,:,None]*u + ((delta@n)*.706+.38)[:,:,None]*n
    pos = (origin+p).astype(np.float32).astype(float)
    walk_shapes, trees = substrate(walk)
    for i, corners in enumerate(pos):
        for j,xy in enumerate(corners):
            candidates=trees.query(sh.Point(xy),predicate="intersects")
            k = max(candidates, key=lambda item: walk_shapes[item].area)
            height = plane(walk[k]) @ np.r_[xy-walk[k,0,[0,2]],1.]
            patch[i,j] = (xy[0],height+(.022 if channels[ids[i]]==229 else .027),xy[1])
    changes[name,off,size].append((idx[ids],patch))

    polys, tree = substrate(road)
    heights = defaultdict(float)
    ids = np.flatnonzero(channels==241)
    for t in markings[ids]:
        paint = sh.Polygon(t[:,[0,2]])
        for k in tree.query(paint,predicate="intersects"):
            overlap = paint.intersection(polys[k])
            if overlap.area<1.e-7:
                continue
            points = sh.get_coordinates(overlap)
            def elevation(tri):
                return np.column_stack((points-tri[0,[0,2]],np.ones(len(points)))) @ plane(tri)
            lift = np.max(elevation(road[k])-elevation(t))+.005
            for v in t:
                heights[tuple(v)] = max(heights[tuple(v)],lift)
    assert max(heights.values())<.026
    patch = markings[ids].copy()
    for t in patch:
        for v in t:
            v[1] += heights[tuple(v)]
    changes[name,off,size].append((idx[ids],patch))


def onsen_lamp(changes):
    # The upper bridge approach has a dedicated landing. Move the lamp
    # and its glass as one piece along the inner pavement, lifting its
    # footing by the difference between the two surveyed sidewalk heights.
    source = g/"town/onsen/earth.json"
    moved = {}
    for layer, path, parts, head in c.sources(source, c.read_json(source)):
        if layer!="town_traffic":
            continue
        with path.open("rb") as fp:
            for key,_ in parts:
                offset = fp.tell()
                data = c.read(fp, key in ("traffic","lampglass"))
                for _ in range(3):
                    c.read(fp,False)
                if key not in ("traffic","lampglass"):
                    continue
                v = data.reshape(-1,3,3)
                near = np.linalg.norm(v[:,:,[0,2]]-[23071.50,7026.50],axis=2)
                ix = np.flatnonzero(np.max(near,axis=1)<.48)
                if not ix.size:
                    continue
                moved[key] = len(ix)
                patch = v[ix]+np.float32([1.13,.18951,.47])
                changes[path.relative_to(g).as_posix(),offset,v.nbytes].append((ix,patch))
    assert moved == {"traffic":258,"lampglass":24}, moved


def make():
    changes = defaultdict(list)
    for slug, points in xy.items():
        for x, y in points:
            fit(slug, x, y, changes)
    onsen_crosswalk(changes)
    onsen_lamp(changes)
    chunks = bytearray()
    refs = defaultdict(dict)
    for (file, addr, size), updates in changes.items():
        ids = np.concatenate([q[0] for q in updates]).astype("<i4")
        assert len(ids) == len(np.unique(ids))
        refs[file][addr] = [len(chunks), len(ids), size]
        chunks.extend(ids.tobytes())
        chunks.extend(np.concatenate([q[1] for q in updates]).astype("<f4").tobytes())
    header = json.dumps(refs, separators=(",", ":")).encode()
    (c.OUT / "tactile_fix.bin").write_bytes(
        struct.pack("<I", len(header)) + header + chunks
    )


if __name__ == "__main__":
    make()

"""Bake the approaches to the river gate. #740 e3ac664e retains the f6179e47
controls. The east approaches must join south of the occupied gate wing.
Run after streets/fixtures are baked. Leave the source vertex buffers intact.
Requires Shapely 2.1+ for constrained triangulation. Reapply after cover.
"""

import hashlib
import struct
import json
import numpy as np
import places


# Old geometry is required only to *generate* the overlay. Repeated reads
# always replace complete triangles, never add relative offsets. A new
# source bake needs a fresh inspection before any correction can be reused.
SOURCES = {
    2370501: "3b229b012ae1a57c",
    2405581: "0861026bc44f5439",
    5045486: "ae0c8c807cb17de8",
    6103678: "97774224f95f7121",
    1030231: "2c79ae07e3de027c",
    3139871: "c45f058a257368f5",
    3233489: "cdd95a5f00439b07",
}


def project(x, z):
    # Work in the east path's local coordinates.
    return (
        (x - 25494.1) * 0.975 + (z - 11610.7) * 0.2225,
        (z - 11610.7) * 0.975 - (x - 25494.1) * 0.2225,
    )


def grade(mat, x, y, z):
    # The bridge approach is level at 16.70. Reconcile this with the path's
    # 16.60 over its first 4m, keeping the 16.65 and 16.70 controls intact.
    u, v = project(x, z)
    if mat == "traffic":
        s = (z - 11611.1) * 0.9794 - (x - 25494) * 0.2023
        # Measured frame elevations from the underside of the deck + 47mm.
        rise = np.interp(
            s, [-5.82, -4.36, -2.91, -1.453, 0], [0, 0.002, 0.0935, 0.3979, 0.59]
        )
        return y + rise * np.clip((y - 13.4) / 1.0, 0, 1)
    if mat in ("Pebble", "Paving"):
        target = np.interp(u, [1.65, 4.5, 9.44, 18.87], [16.70, 16.624, 16.65, 16.70])
        target += np.maximum(v - 2, 0) * 0.008 * np.clip(u / 4, 0, 1)
        w = np.clip((8 - v) / 2, 0, 1) * np.clip((20.7 - u) / 2, 0, 1)
        # Hold the last few cm of the tiling below the wooden deck.
        s = (z - 11611.1) * 0.9794 - (x - 25494) * 0.2023
        target -= np.clip(-s / 2, 0, 1) * 0.015
        return y + w * np.maximum(0, target - y)
    # Move the rail assembly with its foundations, keyed by post positions.
    # Keep buried parts down at the stream bed.
    rise = np.interp(
        x,
        [
            25501.7,
            25502.37,
            25503.675,
            25505,
            25506.3,
            25507.6,
            25508.9,
            25510.2,
            25511.5,
            25512.82,
            25514.1,
        ],
        [0.59, 0.54, 0.45, 0.38, 0.31, 0.24, 0.18, 0.12, 0.06, 0, 0],
    )
    return y + rise * np.clip((y - 14.3) / 1.3, 0, 1) * np.clip((0.15 - v) / 0.8, 0, 1)



def apron(mat, verts):
    """Route both east approaches around the south face of gate 217."""
    if mat not in ("Pebble", "Timber"):
        return
    local = verts.astype(float) - [25500., 0, 11610.]
    x, y, z = local.T
    if mat == "Timber":
        # Return the short rail to the curve at the outside of the walkway.
        rail = (x > 2) & (x < 2.7) & (z > 4.5) & (z < 7.1)
        verts[rail, 0] += 1.28
        verts[rail, 1] += .054
        verts[rail, 2] += .3
        return
    import shapely as sh
    t = local.reshape(-1, 3, 3)
    x, y, z = t.transpose(2, 0, 1)
    keep = ((x.min(1) > -6.65) & (x.max(1) < 7.85) &
            (z.max(1) > 1.3) & (z.max(1) < 15))
    original = t[keep].reshape(-1, 3)
    heights = {(a, b): h for a, h, b in original}
    poly = sh.union_all(sh.polygons(t[keep][:, :, [0, 2]]))
    rim = list(poly.exterior.coords)[:-1]
    start = rim.index((-6.408203125, 2.58203125))
    rim = rim[start:] + rim[:start]
    if rim[1][0] < -6:
        rim = rim[:1]+rim[:0:-1]
    assert len(rim) == 67 and keep.sum() == 234
    # Front apron. Clear the foundation by a full path width, taper back
    # before the original fork. All edges shared with outside triangles stay.
    # Reuse the graded paving seam, down to the source float coordinates.
    join = [(-6.509765625,7.2802734375,16.70672035), (-6.26953125,7.8701171875,16.7074585),
            (-6.140625,8.4501953125,16.70482445), (-6.099609375,8.9404296875,16.70070267),
            (-6.140625,9.5302734375,16.70031738), (-6.30078125,10.2001953125,16.70005798),
            (-6.509765625,10.7001953125,16.70002747)]
    for a,b,h in join:
        heights[(a,b)]=h
    # The short return shared with the west footpath encloses a pocket
    # between the first paving stone and the existing channel.
    west = [(-6.01953125,6.5400390625),(-6.189453125,6.6298828125),
            (-6.470703125,6.83984375),(-6.609375,6.8701171875),
            (-6.73046875,6.83984375),(-6.835931175,6.75259756)]
    for a,b in west:
        heights[(a,b)] = float(verts[(local[:,0]-a)**2+(local[:,2]-b)**2 < .00001,1].mean()) if a > -6.8 else 16.703
    south = west + [(a,b) for a,b,h in join] + [(-5.43,10.53),
             (-4.32,10.44),(-3.36,10.43),(-1.2,10.46),(.9,10.46),
             (2.83,10.49)]
    elbow = [(a+1.28, b+.3) for a,b in rim[26:39]]
    for a,b in elbow:
        heights[(a,b)] = np.interp(b,[4.54,7.85],[heights[rim[39]],heights[rim[24]]])
    for a,b in poly.interiors[0].coords:
        heights[(a,b)] = np.interp(b,[3,6.7],[16.647,16.743])
    edge = rim[:7]+south+rim[17:25]+elbow+rim[39:]
    surface = sh.Polygon(edge, poly.interiors)
    assert surface.is_valid
    pieces = [sh.get_coordinates(p)[:3] for p in sh.constrained_delaunay_triangles(surface).geoms]
    # Keep the binary draw ranges stable without coincident faces.
    assert (keep.sum()-len(pieces))%2==0
    def grade_point(a,b):
        return heights.get((a,b), 16.716 + .013 * max(a+4, 0) + .002 * (b-8))
    while len(pieces) < keep.sum():
        k = sh.area(sh.polygons(pieces)).argmax()
        tri = pieces.pop(k)
        center = tri.mean(0)
        heights[tuple(center)] = np.mean([grade_point(*p) for p in tri])
        pieces.extend([np.stack((a,b,center)) for a,b in zip(tri,np.roll(tri,1,0))])
    new = np.zeros_like(t[keep])
    for i,tri in enumerate(pieces):
        if not sh.is_ccw(sh.LinearRing(tri)):
            tri = tri[::-1]
        for k,(a,b) in enumerate(tri):
            new[i,k] = a, grade_point(a,b), b
    verts.reshape(-1,3,3)[keep] = new+[25500.,0,11610.]
    # Exclude grass only along the new apron, in the same half-metre
    # cell convention as the rest of the cover page.
    import zlib
    cover = places.ROOT / 'terrain/cover/pages/33_15.bin'
    raw = cover.read_bytes()
    assert int.from_bytes(raw[:4], 'little') == 2
    pixels = np.frombuffer(zlib.decompress(raw[4:]), np.uint8).reshape(1536,1536,4).copy()
    iz, ix = np.mgrid[181:197,293:318]
    active = sh.contains_xy(surface.buffer(.29), ix*.5 - 152.75, iz*.5 - 86.75)
    pixels[iz[active],ix[active],1] = 0
    cover.write_bytes(raw[:4]+zlib.compress(pixels,6))


def bake():
    root = places.ROOT / "town/crane"
    idx = {}
    verified = set()
    data = bytearray()
    for layer, path, names, head in places.sources(root / "earth.json", {}):
        if layer not in ("streets", "earth", "fixtures", "town_traffic"):
            continue
        with path.open("rb") as f:
            assert not head
            for mat, owner in names:
                offset = f.tell()
                take = (layer, mat) in {
                    ("streets", "Paving"),
                    ("streets", "Pebble"),
                    ("earth", "Timber"),
                    ("earth", "Stone"),
                    ("fixtures", "Timber"),
                    ("fixtures", "Stone"),
                    ("town_traffic", "traffic"),
                } and not owner
                raw = places.read(f, take)
                for _ in range(3):
                    places.read(f, False)
                if not take:
                    continue
                verts = raw.reshape(-1, 3)
                x, y, z = verts.T
                mask = (x > 25487) & (x < 25516) & (z > 11603) & (z < 11621)
                if mat == "traffic":
                    mask &= (x < 25499) & (z < 11613)
                elif mat not in ("Pebble", "Paving"):
                    mask &= x > 25501.6
                if not mask.any():
                    continue
                if hashlib.sha256(raw).hexdigest()[:16] != SOURCES.get(offset):
                    raise ValueError("Re-check gate height before applying f6179e47")
                verified.add(offset)
                local = verts[mask].astype(float)
                h = grade(mat, *local.T)
                assert np.max(abs(h - local[:, 1])) < 1.1
                new = verts.copy()
                new[mask, 1] = h
                apron(mat, new)
                ix = np.flatnonzero((new != verts).reshape(-1, 9).any(axis=1)).astype(
                    "<i4"
                )
                if len(ix):
                    idx.setdefault(path.relative_to(places.ROOT).as_posix(), {})[
                        offset
                    ] = [len(data), len(ix), verts.nbytes]
                    data.extend(ix.tobytes())
                    data.extend(new.reshape(-1, 3, 3)[ix].tobytes())
                    print(path.name, mat, len(ix), np.max(h - local[:, 1]))
    if verified != SOURCES.keys():
        raise ValueError("Gate source records no longer match")
    header = json.dumps(idx, separators=(",", ":")).encode()
    (places.OUT / "crane_fix.bin").write_bytes(
        struct.pack("<I", len(header)) + header + data
    )


if __name__ == "__main__":
    bake()

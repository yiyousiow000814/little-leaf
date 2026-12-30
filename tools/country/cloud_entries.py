"""#740 37e10e89 云端城市: downslope stoops and the flush workshop entrance."""

import numpy as np
from entry_corridor import GAME, PLACES, decode, dw, encode
from star_fronts import box, clip

PLOTS = {
    8321: (18240702, 0, 0, 0),
    2279: (1191667, 6, 0.98, 1.34),
    8398: (21370839, 11, 1.87, 0.92),
}
anchors = {
    int(row[0]): row[1:6]
    for row in decode(PLACES / "entries/cloud.bin")[0]
    if row[0].isdigit() and (int(row[0]) in PLOTS or row[0] == "16")
}


def frame(k):
    x, h, z, c, s = anchors[k]
    return np.array([x, h, z]), np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def packet(layer, off):
    path = f"town/cloud/{layer}00.bin"
    with (GAME / path).open("rb") as f:
        f.seek(off)
        d = np.concatenate(
            [np.frombuffer(dw.packet(f), "<f4").reshape(-1, 3, m) for m in (3, 3, 4)],
            axis=2,
        )
    return (path, off), d


def posed(k, parts):
    o, r = frame(k)
    out = np.array(parts)
    out[:, :, :3] = out[:, :, :3] @ r + o
    out[:, :, 3:6] = out[:, :, 3:6] @ r
    return out.astype("<f4")


def steps(k, patches):
    off, n, high, start = PLOTS[k]
    addr, d = packet("houses", off)
    parts = []
    w = 0.8

    if not n:
        box(parts, -0.73, 0.73, -0.26, -0.018, -0.01, 1.19)
    else:
        box(parts, -w, w, -0.55, -0.015, -0.01, start)
        for i in range(1, n + 1):
            y = high * i / n
            box(
                parts,
                -w,
                w,
                min(-0.65, y - 0.6),
                y,
                start + 0.3 * (i - 1),
                start + 0.3 * i,
            )
        if high > 0:
            for side in [-1, 1]:
                x = side * (w - 0.053)
                for i in range(0, n + 1, 3):
                    y = high * i / n
                    z = start + 0.30 * i - 0.12
                    box(
                        parts,
                        x - 0.031,
                        x + 0.031,
                        y - 0.12,
                        y + 0.93,
                        z - 0.031,
                        z + 0.031,
                        (115, 83, 59),
                    )
                box(
                    parts,
                    x - 0.018,
                    x + 0.018,
                    0.83,
                    0.866,
                    start - 0.2,
                    start + 0.3 * n - 0.09,
                    (175, 136, 91),
                    slope=high / (n * 0.30),
                )
    patches[addr] = [0, len(d)], [(-1, posed(k, parts))]



def academy(patches):
    # #740, 星象学院 16. The original straight flight runs out over the
    # descending public stair. Turn the ten treads along the facade and
    # meet the upper landing of the north approach at (14480.70, 3070.65).
    addr, d = packet("houses", 143425)
    origin, basis = frame(16)
    old = (d[:, :, :3] - origin) @ basis.T
    assert len(old) == 250 and old[:186, :, 2].min() > 1.07
    assert np.isclose(old[186:, :, 1].min(), -3.45, atol=0.001)
    parts = []
    s = (167, 163, 155)
    rise, tread = .163, .30
    base = -rise * 10
    # Leave the recess and sill intact. Bring the dressed plinth down to
    # the ground on both sides, with the toe set into the existing slope.
    box(parts, -.62, .60, -3.45, -.017, 1.12, 1.38, s)
    box(parts, -.62, .60, -3.45, -.022, .18, 1.12, s)
    for step in range(10):
        u = .60 + tread * step
        tint = ((182, 176, 165), (178, 174, 163), (181, 178, 170))[step % 3]
        box(parts, u, u + tread, -3.45, -(step + 1) * rise, .18, 1.38, tint)
    box(parts, 3.60, 4.76, -3.45, base, .18, 1.38, s)
    box(parts, 1.81, 4.76, -3.45, base, 1.38, 2.54, s)

    posts = set()

    def rope(points):
        for x, z, y in points:
            if (x, z) in posts:
                continue
            posts.add((x, z))
            box(parts, x-.034, x+.034, y-.18, y+.97, z-.034, z+.034, (117,80,57))
            box(parts, x-.036, x+.036, y+.80, y+.91, z-.036, z+.036, (145,103,66))
        for (x, z, y), (x1, z1, y1) in zip(points, points[1:]):
            # A slight catenary between stanchions, matching the outer rope.
            def knot(t):
                return x+(x1-x)*t, z+(z1-z)*t, y+(y1-y)*t+.86-.16*t*(1-t)
            for j in range(4):
                a, b, h = knot(j/4)
                c, e, k = knot((j+1)/4)
                if a == c:
                    box(parts, a-.018, a+.018, h-.018, h+.018, b, e, (185,146,93), slope=(k-h)/(e-b))
                else:
                    box(parts, a, c, h-.018, h+.018, b-.018, b+.018, (185,146,93), rise=(k-h)/(c-a))

    rope([(-.57, .29, 0.), (-.57, 1.332, 0.), (.58, 1.332, 0.)] +
         [(.58+tread*j, 1.332, -rise*j) for j in (3, 6, 9)])
    rope([(1.861, 2.49, base), (3.29, 2.49, base), (4.71, 2.49, base)])
    rope([(4.71, .23, base), (4.71, 1.36, base), (4.71, 2.49, base)])
    # Only the separate stoop and rail. The final 64 faces are the tower.
    patches[addr] = [0, 186], [(-1, posed(16, parts))]


def open_rail(patches):
    # The public sidewalk and shop sill differ by six centimetres. Preserve both
    # adjacent runs of guardrail and trim strictly within the level landing.
    addr, d = packet("streets", 9600605)
    o, r = frame(8321)
    q = (d[:, :, :3] - o) @ r.T
    hit = ((q.min(1) < [0.77, 1.1, 0.854]) & (q.max(1) > [-0.77, -0.35, 0.68])).all(1)
    out = []
    for i in np.flatnonzero(hit):
        for sign in (-1, 1):
            clip(out, d[i], q[i, :, 0] * sign - 0.77)
    cap = []
    for u in (-0.808, 0.808):
        box(cap, u - 0.041, u + 0.041, -0.10, 0.95, 0.71, 0.794, (107, 79, 58))
    out.extend(posed(8321, cap))
    o, r = frame(8398)
    q = (d[:, :, :3] - o) @ r.T
    other = ((q.min(1) < [0.80, 3.0, 3.90]) & (q.max(1) > [-0.80, 1.60, 3.53])).all(1)
    for i in np.flatnonzero(other):
        for sign in (-1, 1):
            clip(out, d[i], q[i, :, 0] * sign - 0.80)
    ids = np.flatnonzero(hit | other)
    spans = (
        np.stack(
            [
                ids[np.r_[True, np.diff(ids) > 1]],
                ids[np.r_[np.diff(ids) > 1, True]] + 1,
            ],
            axis=1,
        )
        .flatten()
        .tolist()
    )
    cap = []
    for u in (-0.845, 0.845):
        box(cap, u - 0.041, u + 0.041, 1.32, 2.78, 3.68, 3.762, (107, 79, 58))
    out.extend(posed(8398, cap))
    patches[addr] = spans, [(-1, np.array(out, "<f4"))]
    # The shop at 2279 is below the timber walk. Open the level link above its steps.
    addr, d = packet("fixtures", 2090019)
    o, r = frame(2279)
    q = (d[:, :, :3] - o) @ r.T
    hit = ((q.min(1) < [-4.95, 2.39, 3.60]) & (q.max(1) > [-5.96, 0.36, 2.14])).all(1)
    out = []
    for i in np.flatnonzero(hit):
        clip(out, d[i], 2.14 - q[i, :, 2])
        clip(out, d[i], q[i, :, 2] - 3.60)
    ids = np.flatnonzero(hit)
    spans = (
        np.stack(
            [
                ids[np.r_[True, np.diff(ids) > 1]],
                ids[np.r_[np.diff(ids) > 1, True]] + 1,
            ],
            axis=1,
        )
        .flatten()
        .tolist()
    )
    cap = []
    for u, v, t in ((-5.60, 2.085, 1.85), (-5.15, 3.655, 2.24)):
        box(cap, u - 0.06, u + 0.06, 0.24, t, v - 0.06, v + 0.06, (107, 79, 58))
    out.extend(posed(2279, cap))
    patches[addr] = spans, [(-1, np.array(out, "<f4"))]


if __name__ == "__main__":
    patches = {}
    for k in PLOTS:
        steps(k, patches)
    open_rail(patches)
    academy(patches)
    (PLACES / "cloud_entries.bin").write_bytes(encode([], patches))

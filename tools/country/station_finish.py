"""Station Street materials from #740 acba1454, after the connected-world cuts."""

from pathlib import Path
import json, struct, sys, zlib
import numpy as np


def attrs(name, v, n, col=None):
    """v (m,3,3)"""
    m = len(v)
    k = np.round(v * 500).astype(np.int64)
    key = (k[..., 0] * 73856093) ^ (k[..., 1] * 19349663) ^ (k[..., 2] * 83492791)
    if col is not None and name in ("Timber", "Joinery", "Props", "Paint"):
        key = (
            key
            + (
                np.round(col.reshape(-1, 3, 4)[..., :3] * 500).astype(np.int64)
                @ np.array([19, 3571, 900001])
            )
            * 131
        )
    _, ids = np.unique(key.reshape(-1), return_inverse=True)
    ids = ids.reshape(m, 3)
    fn = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    ar = np.linalg.norm(fn, axis=1)
    fn /= np.maximum(ar, 1e-9)[:, None]
    # 连在一起的三角形是一块料
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    N = ids.max() + 1
    g = coo_matrix(
        (np.ones(2 * m), (np.r_[ids[:, 0], ids[:, 1]], np.r_[ids[:, 1], ids[:, 2]])),
        (N, N),
    )
    _, lab = connected_components(g, False)
    comp = lab[ids[:, 0]].copy()
    if name in ("Timber", "Joinery"):  # 一整面钉在一起的板：一片一片拆开
        L = np.stack(
            [
                np.linalg.norm(v[:, (i + 1) % 3] - v[:, (i + 2) % 3], axis=1)
                for i in range(3)
            ],
            1,
        )
        g = L.argmax(1)
        r = np.arange(m)
        a, b = ids[r, (g + 1) % 3], ids[r, (g + 2) % 3]
        kk = np.minimum(a, b) * N + np.maximum(a, b)
        _, pair = np.unique(
            np.stack([kk, np.round(fn @ [3.0, 5.0, 7.0], 1) * 10], 1),
            axis=0,
            return_inverse=True,
        )
        pair = pair.ravel()
        for q in np.nonzero(np.bincount(comp) > 14)[0]:
            t = np.nonzero(comp == q)[0]
            p = v[t].reshape(-1, 3)
            p = p - p.mean(0)
            w, V = np.linalg.eigh(p.T @ p)
            sl = np.sort(L[t], 1)
            long = np.median(sl[:, 1] / np.maximum(sl[:, 0], 1e-4)) > 6
            if np.ptp(p @ V[:, 1]) > 0.45:
                if long:
                    comp[t] = N + pair[t]
                else:
                    comp[t] = (
                        2 * N
                        + m
                        + np.round(v[t].mean(1)[:, 1] / 0.25).astype(int) % 997
                    )  # 叠原木：同一根是一块
    # 边：另一边的三角形朝别的方向就是棱
    dist = np.full((m, 3), 9.0)
    A = np.sort(np.stack([ids[:, [1, 2]], ids[:, [2, 0]], ids[:, [0, 1]]], 1), 2)
    code = A[..., 0] * N + A[..., 1]
    o = np.argsort(code.reshape(-1), kind="stable")
    c = code.reshape(-1)[o]
    st = np.r_[0, np.nonzero(np.diff(c))[0] + 1, len(c)]
    hard = np.zeros(3 * m, bool)
    if name != "SnowDrift":
        cen = v.mean(1)
        sg = np.sign((fn * n.mean(1)).sum(1))
        sg[sg == 0] = 1
        run = np.diff(st)
        mx = min(int(run.max()), 6)
        for g1 in range(mx):
            for g2 in range(g1 + 1, mx):
                s0 = st[:-1][run > g2]
                t1 = o[s0 + g1]
                t2 = o[s0 + g2]
                i, j = t1 // 3, t2 // 3
                bent = np.abs((fn[i] * fn[j]).sum(1)) < 0.82
                out_ = ((fn[i] * sg[i][:, None]) * (cen[j] - cen[i])).sum(1) < 0.0005
                h = bent & out_ & (i != j)
                hard[t1[h]] = True
                hard[t2[h]] = True
    hard = hard.reshape(m, 3)
    for i in range(3):
        p, a, b = v[:, i], v[:, (i + 1) % 3], v[:, (i + 2) % 3]
        h = ar / np.maximum(np.linalg.norm(b - a, axis=1), 1e-6)
        dist[:, i] = np.where(hard[:, i], h, -1.0)
    out = np.zeros((m, 3, 10), np.float32)
    # 每个角到三条棱的距离：对着的那条是高，另外两条是 0；不是棱就写 9
    for corner in range(3):
        for ed in range(3):
            out[:, corner, 4 + ed] = np.where(
                dist[:, ed] < 0, 9.0, dist[:, ed] if corner == ed else 0.0
            )
    nn = n.mean(1)
    nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-9)[:, None]
    order = np.argsort(comp, kind="stable")
    cs = comp[order]
    st = np.r_[0, np.nonzero(np.diff(cs))[0] + 1, m]
    for a, b in zip(st[:-1], st[1:]):
        t = order[a:b]
        p = v[t].reshape(-1, 3)
        u = np.unique(np.round(p, 3), axis=0)
        c = u.mean(0)
        d = u - c
        # 长的那个方向：最长的棱
        w, V = np.linalg.eigh(d.T @ d + np.eye(3) * 1e-9)
        ax = V[:, 2]
        flat = w[1] > w[2] * 0.12
        f = nn[t]
        horiz = np.cross([0, 1, 0], f)
        hl = np.linalg.norm(horiz, axis=1)
        horiz = np.where(
            hl[:, None] > 0.25, horiz / np.maximum(hl, 1e-6)[:, None], [1, 0, 0]
        )
        if (
            name
            in (
                "Walls",
                "Stone",
                "Roofs",
                "SnowDrift",
                "Kerb",
                "Sidewalk",
                "Paving",
                "Asphalt",
                "SandRoad",
                "Path",
            )
            or flat
            and name not in ("Timber", "Joinery")
        ):
            U = horiz
        else:
            U = np.tile(ax, (len(t), 1))
            U -= (U * f).sum(1)[:, None] * f
            l = np.linalg.norm(U, axis=1)
            U = np.where(l[:, None] > 0.3, U / np.maximum(l, 1e-6)[:, None], horiz)
        W = np.cross(f, U)
        seed = (np.sin(c @ [12.9898, 78.233, 37.719]) * 43758.5453) % 1
        base = (
            np.zeros(3)
            if name
            in (
                "Walls",
                "Stone",
                "SnowDrift",
                "Kerb",
                "Sidewalk",
                "Paving",
                "Asphalt",
                "SandRoad",
                "Path",
                "Roofs",
            )
            else c
        )
        q = v[t] - base
        out[t, :, 0] = (q * U[:, None]).sum(2)
        out[t, :, 1] = (q * W[:, None]).sum(2)
        out[t, :, 2] = seed
        out[t, :, 3] = min(1, np.ptp((d @ V)[:, 1]))
        out[t, :, 7:10] = U[:, None]
    return out


N = 512


def noise(seed, lo, hi, aniso=(1, 1)):
    """只留每边 lo 到 hi 个波的随机起伏，天生接得上"""
    r = np.random.default_rng(seed)
    f = np.fft.fft2(r.normal(size=(N, N)))
    k = np.fft.fftfreq(N) * N
    ky, kx = np.meshgrid(k * aniso[1], k * aniso[0], indexing="ij")
    q = np.hypot(kx, ky)
    w = np.exp(-((q / hi) ** 2)) * (1 - np.exp(-((q / max(lo, 0.01)) ** 2)))
    a = np.fft.ifft2(f * w).real
    return a / a.std()


Y, X = np.mgrid[0:N, 0:N] / N


def courses(rows, mean, seed, jit=0.25, hjit=0.12, joint=0.012, warp=0.002):
    """一皮一皮砌：每皮高低不同，每块长短不同。返回 到缝的距离、每块编号"""
    r = np.random.default_rng(seed)
    h = 1 + r.uniform(-hjit, hjit, rows)
    y = np.r_[0, np.cumsum(h) / h.sum()]
    y[-1] = 1.0001
    wx = X + noise(seed + 5, 2, 12) * warp
    wy = (Y + noise(seed + 6, 2, 12) * warp) % 1
    row = np.searchsorted(y, wy, side="right") - 1
    row = np.clip(row, 0, rows - 1)
    d = np.minimum(wy - y[row], y[row + 1] - wy)
    idn = np.zeros((N, N), int)
    for a in range(rows):
        m = max(2, int(round(1 / mean)))
        w = 1 + r.uniform(-jit, jit, m)
        x = np.r_[0, np.cumsum(w) / w.sum()]
        x[-1] = 1.0001
        off = r.random()
        s = row == a
        u = (wx[s] + off) % 1
        c = np.clip(np.searchsorted(x, u, side="right") - 1, 0, m - 1)
        d[s] = np.minimum(d[s], np.minimum(u - x[c], x[c + 1] - u))
        idn[s] = a * 97 + c
    return d, idn


def perid(i, seed, n=9999):
    return np.random.default_rng(seed).normal(size=n)[i % n]


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def arcs(seed, n, r0, r1, w=0.02, depth=1):
    """抹刀划过的弧：一道一道，后来的盖住前面的"""
    r = np.random.default_rng(seed)
    h = np.zeros((N, N))
    for _ in range(n):
        cx, cy = r.random(2)
        R = r.uniform(r0, r1)
        a = r.uniform(0, 6.28)
        W = r.uniform(0.03, 0.08)
        dx = (X - cx + 0.5) % 1 - 0.5
        dy = (Y - cy + 0.5) % 1 - 0.5
        ox, oy = R * np.cos(a), R * np.sin(a)
        q = np.hypot(dx - ox, dy - oy) - R
        l = np.hypot(dx, dy)
        m = np.exp(-((q / W) ** 2)) * np.exp(-((l / (R * 0.9)) ** 4))
        h = h * (1 - m * 0.7) + m * (q / W) * depth * r.uniform(0.4, 1)
    return h


def finish(h, size, mm, tint):
    """h 随便的单位；mm 是起伏的总深度；size 是这张图铺几米"""
    h = h - h.mean()
    lo, hi = np.percentile(h, [1, 99])
    hm = h / (hi - lo) * mm / 1000
    p = size / N
    gx = (np.roll(hm, -1, 1) - np.roll(hm, 1, 1)) / (2 * p)
    gy = (np.roll(hm, -1, 0) - np.roll(hm, 1, 0)) / (2 * p)
    b = np.clip(0.5 + (h / (hi - lo)) * 0.9, 0, 1)
    t = np.clip(0.5 + tint * 0.16, 0, 1)
    return np.dstack(
        [np.clip(0.5 + gx * 1.0, 0, 1), np.clip(0.5 + gy * 1.0, 0, 1), b, t]
    )


def rounded(d, w):
    return step(0, w, d) ** 0.6


L = []


def add(name, size, mm, h, t):
    L.append((name, size, mm, finish(h, size, mm, t)))


n = noise
add(
    "木抹灰泥",
    2.6,
    4.0,
    n(11, 1, 5) * 0.9
    + arcs(12, 130, 0.06, 0.22, depth=1.0) * 0.55
    + n(13, 40, 150) * 0.28,
    n(14, 1, 6) * 0.5,
)
d, i = courses(8, 1 / 5, 41, 0.3, 0.16)
add(
    "方石",
    2.6,
    13.0,
    step(0.001, 0.012, d) * (1 + 0.12 * perid(i, 42)) + n(43, 10, 60) * 0.08,
    perid(i, 44) * 0.9 - (1 - step(0.0012, 0.004, d)) * 1.1 + n(45, 3, 20) * 0.25,
)
g = n(91, 1, 40, (5, 0.55))
g2 = n(92, 2, 90, (9, 0.5))
kn = np.zeros((N, N))
kr = np.random.default_rng(93)
ring = np.sin((Y * 9 + n(94, 0.5, 3, (3, 1)) * 0.22) * 6.283)
add("木纹", 1.6, 1.0, g * 0.5 + g2 * 0.45 + ring * 0.4, g * 0.55 + ring * 0.45)
d, i = courses(10, 1 / 12, 101, 0.05, 0.03, warp=0.0008)
yy = (Y * 10) % 1
add(
    "瓦",
    3.0,
    45.0,
    (1 - yy) * 1.6
    + np.cos(
        ((X * 12 + perid((np.floor(Y * 10)).astype(int), 102) * 0.2) % 1 - 0.5) * 6.283
    )
    * 0.5
    + perid(i, 103) * 0.18,
    perid(i, 104) * 1.0 - step(0.86, 1.0, yy) * 1.5,
)

d, i = courses(6, 1 / 4, 111, 0.34, 0.2, warp=0.0014)
add(
    "石板地",
    3.6,
    10.0,
    step(0.001, 0.009, d) * (1 + 0.12 * perid(i, 112)) + n(113, 6, 40) * 0.12,
    perid(i, 114) * 0.9 - (1 - step(0.0015, 0.0045, d)) * 1.3 + n(115, 2, 14) * 0.3,
)
add(
    "路面",
    3.0,
    2.0,
    n(131, 1, 6) * 0.5 + n(132, 40, 140) * 0.45,
    n(133, 1, 5) * 0.7 + n(134, 30, 120) * 0.35,
)


def street_rows():
    root = Path(__file__).resolve().parents[2] / "game/town/leaf"
    paths = {}
    for idx, rows in enumerate(
        json.loads((root / "streets.json").read_bytes())["streams"]
    ):
        with (root / f"streets{idx:02}.bin").open("rb") as f:
            for kind, _ in rows:
                at = f.tell()
                for channel in range(4):
                    n, l = struct.unpack("<II", f.read(8))
                    if channel == 0 and n and kind in ("Sidewalk", "Asphalt", "Kerb"):
                        pos = np.frombuffer(zlib.decompress(f.read(l)), "<f4").reshape(
                            -1, 3
                        )
                        if (
                            (pos[:, 0] > 8908)
                            & (pos[:, 0] < 8987)
                            & (pos[:, 2] > 7082)
                            & (pos[:, 2] < 7123)
                        ).any():
                            paths.setdefault(f"town/leaf/streets{idx:02}.bin", {})[
                                at
                            ] = kind
                    else:
                        f.seek(l, 1)
            assert not f.read(1)
    return paths


def encode(folder):
    data = bytearray()
    index = {}
    for path in sorted(folder.glob("*.raw")):
        key, slot = path.stem.split("-")
        geom = np.fromfile(path, "<f4")
        count = len(geom) // 10
        pos, normals, colors = np.split(geom, [3 * count, 6 * count])
        xyz = pos.reshape(-1, 3, 3).astype(float)
        xyz -= [8940, 60, 7100]
        kind = ("Walls", "Stone", "Timber", "Roofs")[int(slot)]
        q = attrs(kind, xyz, normals.astype(float).reshape(-1, 3, 3), colors).reshape(
            -1, 10
        )
        assert np.isfinite(q).all()
        buf = b"".join(
            q[:, i:j].astype("<f4").tobytes()
            for i, j in ((0, 2), (2, 4), (4, 7), (7, 10))
        )
        block = zlib.compress(buf, 9)
        index[key] = [len(data), len(block), count]
        data.extend(block)
    assert len(index) == 48
    header = json.dumps([index, street_rows()], separators=(",", ":")).encode()
    maps = (np.stack([a for *_, a in L]) * 255).round().astype("u1")
    output = (
        Path(__file__).resolve().parents[2] / "game/terrain/places/station_finish.bin"
    )
    pending = output.with_suffix(".bin.tmp")
    pending.write_bytes(
        struct.pack("<I", len(header))
        + header
        + data
        + zlib.compress(maps.tobytes(), 9)
    )
    pending.replace(output)
    print(len(index), len(data), maps.shape, output.stat().st_size)


if __name__ == "__main__":
    encode(Path(sys.argv[1]))

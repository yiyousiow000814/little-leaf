"""Shared station parts: stone platforms, tactile paving, railings, canopies,
footbridges, stairs and platform furniture. Metres, Y up, X along the track.

Colours are sRGB and squared by town/station/shaders/trim_core.gdshaderinc.
UV is in metres with U along the grain. UV2 = (kind, crease). Kinds: 0 paint
or metal, .2 rough stone, .4 fine stone, .8-1.1 timber, 1.3+w boards w wide.
"""
import math
import numpy as np

PI = math.pi
rng = np.random.default_rng(31)


def col(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def vary(c, a=.03):
    k = 1 + rng.uniform(-a, a)
    w = rng.uniform(-a, a) * .35
    return np.clip(np.asarray(c) * [k * (1 + w), k, k * (1 - w)], 0, 1)


def unit(a):
    a = np.asarray(a, float)
    return a / np.maximum(1e-9, np.linalg.norm(a, axis=-1, keepdims=True))


class Mesh:
    """Triangle soup. Faces are appended whole, vertex sharing is left to pack.gd."""

    def __init__(self, name, shade='trim'):
        self.name, self.shade = name, shade
        self.v, self.n, self.c, self.uv, self.kd = [], [], [], [], []

    def tri(self, v, n, c, uv, kind):
        v = np.asarray(v, float).reshape(-1, 3)
        k = len(v)
        self.v.append(v)
        self.n.append(np.broadcast_to(n, (k, 3)).astype(float))
        self.c.append(np.broadcast_to(c, (k, 3)).astype(float))
        self.uv.append(np.asarray(uv, float).reshape(-1, 2))
        self.kd.append(np.full(k, float(kind)))

    def quad(self, p, c, kind, n=None, uv=None, grain=None):
        """p: four corners in order. The normal follows from them if absent."""
        p = np.asarray(p, float)
        if n is None:
            n = unit(np.cross(p[1] - p[0], p[2] - p[0]))
        if uv is None:
            g = unit(p[1] - p[0]) if grain is None else unit(grain)
            nn = np.asarray(n, float)
            nn = nn if nn.ndim == 1 else nn[0]
            h = np.cross(nn, g)
            uv = np.c_[p @ g, p @ h] + rng.uniform(0, 9)
        i = [0, 1, 2, 0, 2, 3]
        n = np.asarray(n, float)
        self.tri(p[i], n[i] if n.ndim == 2 else n, c, np.asarray(uv)[i], kind)

    def box(self, size, at, c, kind=.8, bev=.006, axes=None, grain=0, skip=()):
        """Chamfered block. Chamfers share the face normals, so edges read round.
        axes: rows are the local x, y, z directions. skip: faces like '-y'."""
        A = np.eye(3) if axes is None else np.asarray(axes, float)
        s = np.asarray(size, float) / 2
        at = np.asarray(at, float)
        b = min(bev, s.min() * .6)
        off = rng.uniform(0, 9, 2)
        P = {}
        for ax in range(3):
            for sg in (-1, 1):
                if ('+-'[sg < 0] + 'xyz'[ax]) in skip:
                    continue
                u, w = [k for k in range(3) if k != ax]
                if u != grain and w == grain:
                    u, w = w, u
                q = []
                for su, sw in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    e = np.zeros(3)
                    e[ax], e[u], e[w] = sg * s[ax], su * (s[u] - b), sw * (s[w] - b)
                    q.append(e)
                    P[(ax, sg, su if u < w else sw, sw if u < w else su)] = e
                q = np.array(q)
                self.quad(q @ A + at, c, kind, sg * A[ax], q[:, [u, w]] + off)
        if b < .002:
            return
        for ax in range(3):  # twelve edges, one per direction and side pair
            u, w = [k for k in range(3) if k != ax]
            for su in (-1, 1):
                for sw in (-1, 1):
                    def corner(face, end):
                        side = su if face == u else sw
                        rest = [k for k in range(3) if k != face]
                        sg = {ax: end, u: su, w: sw}
                        return P.get((face, side, sg[rest[0]], sg[rest[1]]))
                    q = [corner(u, -1), corner(u, 1), corner(w, 1), corner(w, -1)]
                    if any(k is None for k in q):
                        continue
                    q = np.array(q)
                    n = np.array([su * A[u]] * 2 + [sw * A[w]] * 2)
                    t = q[:, ax] + off[0]
                    self.quad(q @ A + at, c, kind, n, np.c_[t, [0, 0, b, b]] + [0, off[1]])
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    q = [P.get((0, sx, sy, sz)), P.get((1, sy, sx, sz)), P.get((2, sz, sx, sy))]
                    if any(k is None for k in q):
                        continue
                    self.tri(np.array(q) @ A + at, np.array([sx * A[0], sy * A[1], sz * A[2]]), c, np.zeros((3, 2)) + off, kind)

    def beam(self, a, b, w, h, c, kind=.95, bev=.008, up=(0, 1, 0), skip=()):
        """Block from a to b (centre line), w across, h tall."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        x = unit(b - a)
        z = unit(np.cross(x, up))
        y = np.cross(z, x)
        self.box((np.linalg.norm(b - a), h, w), (a + b) / 2, c, kind, bev, (x, y, z), 0, skip)

    def strip(self, rows, c, kind, normals, closed=False, uv=None):
        """Smooth surface through rows of points, rows x n x 3."""
        P, N = np.asarray(rows, float), np.asarray(normals, float)
        m, n = P.shape[:2]
        if uv is None:
            le = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P.mean(1), axis=0), axis=1))]
            ac = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[m // 2], axis=0), axis=1))]
            uv = np.stack(np.broadcast_arrays(le[:, None], ac[None]), -1) + rng.uniform(0, 9)
        a = (np.arange(m - 1)[:, None] * n + np.arange(n - 1)[None]).ravel()
        i = np.stack([a, a + n, a + n + 1, a, a + n + 1, a + 1], 1).ravel()
        C = np.asarray(c, float)
        self.tri(P.reshape(-1, 3)[i], N.reshape(-1, 3)[i], C if C.ndim == 1 else C.reshape(-1, 3)[i], np.asarray(uv).reshape(-1, 2)[i], kind)

    def tube(self, path, r, c, kind=0., n=8, caps=True):
        p = np.asarray(path, float)
        g = unit(np.diff(p, axis=0))
        t = unit(np.r_[g[:1], g[:-1] + g[1:], g[-1:]])
        ref = np.array([0, 0, 1.]) if abs(t[0][2]) < .9 else np.array([1., 0, 0])
        u = [unit(np.cross(t[0], ref))]          # 沿着管子一路带着转，弯多大都不会拧
        for k in t[1:]:
            u.append(unit(u[-1] - k * (u[-1] @ k)))
        u = np.array(u)
        w = np.cross(t, u)
        a = np.linspace(0, 2 * PI, n + 1)
        d = u[:, None] * np.cos(a)[None, :, None] + w[:, None] * np.sin(a)[None, :, None]
        rr = np.broadcast_to(r, len(p))[:, None, None]
        self.strip(p[:, None] + d * rr, c, kind, d)
        if caps:
            for e, s in ((0, -1), (-1, 1)):
                ring = p[e] + d[e] * rr[e]
                for k in range(n):
                    self.tri([p[e], ring[k], ring[k + 1]], s * t[e], c, np.zeros((3, 2)), kind)

    def lathe(self, prof, at, c, kind=0., n=20):
        """prof: (radius, height) from bottom to top, turned about Y."""
        q = np.asarray(prof, float)
        a = np.linspace(0, 2 * PI, n + 1)
        P = np.stack([q[:, :1] * np.cos(a), np.repeat(q[:, 1:], n + 1, 1), q[:, :1] * np.sin(a)], -1)
        g = np.gradient(q, axis=0)
        nr = unit(np.c_[g[:, 1], -g[:, 0]])
        N = np.stack([nr[:, :1] * np.cos(a), np.repeat(nr[:, 1:], n + 1, 1), nr[:, :1] * np.sin(a)], -1)
        self.strip(P + np.asarray(at), c, kind, N)

    def extrude(self, prof, line, c, kind, sharp=35., closed=False):
        """Section prof (z, y) swept along line (x, y, z). Edges below sharp degrees are smooth."""
        q = np.asarray(prof, float)
        if closed:
            q = np.r_[q, q[:1]]
        e = unit(np.diff(q, axis=0))
        nr = np.c_[-e[:, 1], e[:, 0]]
        L = np.asarray(line, float)
        for i in range(len(e)):
            na = nb = nr[i]
            if (i or closed) and nr[i - 1] @ nr[i] > math.cos(math.radians(sharp)):
                na = unit(nr[i - 1] + nr[i])
            j = (i + 1) % len(e)
            if (i + 1 < len(e) or closed) and nr[j] @ nr[i] > math.cos(math.radians(sharp)):
                nb = unit(nr[j] + nr[i])
            P = np.stack([L + [0, q[i, 1], q[i, 0]], L + [0, q[i + 1, 1], q[i + 1, 0]]], 1)
            N = np.tile(np.array([[0, na[1], na[0]], [0, nb[1], nb[0]]])[None], (len(L), 1, 1))
            self.strip(P, c, kind, N)

    def arrays(self):
        return [np.concatenate(k) for k in (self.v, self.n, self.c, self.uv, self.kd)]


STONE, STONE2 = col('#cdc1ab'), col('#b7a993')
YELLOW = col('#dfae48')
POST, RAIL, BOARD, DECK = col('#a87a58'), col('#b98a62'), col('#d9b894'), col('#c09a70')
COPPER, COPPER2, IRON = col('#93bdb2'), col('#b6d3c6'), col('#47685f')
BRONZE = col('#8a6f4c')


def paving(m, x0, x1, z0, z1, y, wide=.62, c=STONE):
    """Stone flags in courses along Z. y(x, z) is the walking surface."""
    n = max(1, round((x1 - x0) / wide))
    xs = np.linspace(x0, x1, n + 1)
    g, b, dp = .0035, .006, .010
    for i in range(n):
        z = z0
        cuts = [z0]
        while z < z1 - .01:
            d = rng.uniform(.55, 1.05)
            z = z1 if z1 - z - d < .4 else z + d
            cuts.append(z)
        for a, d in zip(cuts[:-1], cuts[1:]):
            X, Z = (xs[i] + g, xs[i + 1] - g), (a + g, d - g)
            k = vary(c, .055)
            top = np.array([(X[0] + b, 0, Z[0] + b), (X[0] + b, 0, Z[1] - b), (X[1] - b, 0, Z[1] - b), (X[1] - b, 0, Z[0] + b)])
            low = np.array([(X[0], 0, Z[0]), (X[0], 0, Z[1]), (X[1], 0, Z[1]), (X[1], 0, Z[0])])
            for q in top:
                q[1] = y(q[0], q[2])
            for q in low:
                q[1] = y(q[0], q[2]) - dp
            m.quad(top, k, .4, (0, 1, 0))
            for j in range(4):
                o = [(-.7, .7, 0), (0, .7, .7), (.7, .7, 0), (0, .7, -.7)][j]
                m.quad([low[j], low[(j + 1) % 4], top[(j + 1) % 4], top[j]], k * .93, .4, o)
    m.quad([(x0, y(x0, z0) - .011, z0), (x0, y(x0, z1) - .011, z1), (x1, y(x1, z1) - .011, z1), (x1, y(x1, z0) - .011, z0)], c * .62, .2, (0, 1, 0))


def coping(m, x0, x1, edge, side, y, depth=.55, c=STONE * 1.05):
    """Edge stones with a rounded nose. side: +1 when the track lies at +Z."""
    n = max(1, round((x1 - x0) / 1.0))
    xs = np.linspace(x0, x1, n + 1)
    a = np.linspace(0, PI / 2, 5)
    nose = [(-.03 + .03 * math.sin(t), -.03 + .03 * math.cos(t)) for t in a]
    prof = [(-depth, 0)] + nose + [(0, -.13), (-.012, -.145), (-.16, -.15)]
    for i in range(n):
        p, q = xs[i] + .004, xs[i + 1] - .004
        sec = np.array([(edge + side * z, h) for z, h in prof])
        if side < 0:
            sec = sec[::-1]
        k = vary(c, .035)
        m.extrude(sec, [(p, y(p, edge), 0), (q, y(q, edge), 0)][:: 1], k, .4)
    # 缝的底：往里缩一厘米的一整条，缝里看不到外面的草地
    sec = np.array([(edge + side * (z - .010), h - .010) for z, h in [(-depth, 0)] + nose + [(0, -.125), (-.16, -.135)]])
    if side < 0:
        sec = sec[::-1]
    for u, v in zip(xs, xs[1:]):
        m.extrude(sec, [(u, y(u, edge), 0), (v, y(v, edge), 0)], np.clip(c * .66, 0, 1), .4)


def tactile(flat, dots, x0, x1, za, zb, y, inner):
    """Warning tiles, 30 cm, 5 x 5 domes and one bar on the safe side (inner = +-1)."""
    n = round((x1 - x0) / .3)
    xs = np.linspace(x0, x1, n + 1)
    lo, hi = min(za, zb), max(za, zb)
    for i in range(n):
        a, b = xs[i] + .002, xs[i + 1] - .002
        k = vary(YELLOW, .035)
        h = .004
        flat.quad([(a, y(a, lo) + h, lo), (a, y(a, hi) + h, hi), (b, y(b, hi) + h, hi), (b, y(b, lo) + h, lo)], k, .4, (0, 1, 0))
        for u in (.03, .09, .15, .21, .27):
            for w in (.03, .09, .15, .21, .27):
                X, Z = xs[i] + u, lo + (hi - lo) * w / .3
                Y = y(X, Z) + h
                r, s, t = .0165, .011, .005
                A = [(math.cos(q), math.sin(q)) for q in np.arange(6) * PI / 3]
                for j in range(6):
                    (c0, s0), (c1, s1) = A[j], A[(j + 1) % 6]
                    n0, n1 = (c0 * .7, .7, s0 * .7), (c1 * .7, .7, s1 * .7)
                    dots.quad([(X + r * c0, Y, Z + r * s0), (X + s * c0, Y + t, Z + s * s0), (X + s * c1, Y + t, Z + s * s1), (X + r * c1, Y, Z + r * s1)], k, .4, np.array([n0, n0, n1, n1]))
                    dots.tri([(X, Y + t, Z), (X + s * c0, Y + t, Z + s * s0), (X + s * c1, Y + t, Z + s * s1)], (0, 1, 0), k * 1.04, np.zeros((3, 2)), .4)
    z = (hi if inner > 0 else lo) + inner * .028
    for i in range(0, n, 3):
        a, b = xs[i] + .012, xs[min(n, i + 3)] - .012
        flat.beam((a, y(a, z) + .002, z), (b, y(b, z) + .002, z), .026, .012, YELLOW, .4, .004)


def masonry(m, a, b, top, foot, out, course=.36, c=STONE2, block=(.55, 1.05)):
    """Coursed stone face from a to b in plan (x, z). top, foot: functions of x and z."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    d = (b - a) / L
    o = np.array([out[0], out[1]], float)

    def at(s, h, depth=0.):
        p = a + d * s + o * depth
        return (p[0], h, p[1])
    hi = lambda s: top(*(a + d * s))
    lo = lambda s: foot(*(a + d * s))
    S = np.linspace(0, L, 60)
    rows = int(math.ceil(max(hi(s) - lo(s) for s in S) / course))
    n3 = np.array([o[0], 0, o[1]])
    for r in range(rows):
        s = 0.
        while s < L - .01:
            w = rng.uniform(*block)
            w = L - s if L - s - w < .4 else w
            e = s + w
            q0, q1 = hi(s) - r * course, hi(e) - r * course
            if max(q0 - lo(s), q1 - lo(e)) > 0:
                g, bv, pr = .006, .014, rng.uniform(.0, .008)
                k = vary(c, .075) * (1. - .02 * min(r, 6))
                i = np.array([at(s + g + bv, q0 - g - bv, pr), at(e - g - bv, q1 - g - bv, pr), at(e - g - bv, q1 - course + g + bv, pr), at(s + g + bv, q0 - course + g + bv, pr)])
                j = np.array([at(s + g, q0 - g, -.016), at(e - g, q1 - g, -.016), at(e - g, q1 - course + g, -.016), at(s + g, q0 - course + g, -.016)])
                m.quad(i, k, .2, n3, grain=(d[0], 0, d[1]))
                D = np.array([d[0], 0, d[1]])
                for t, w3 in enumerate(((0, 1, 0), D, (0, -1, 0), -D)):
                    u = (t + 1) % 4
                    nn = unit(n3 + np.asarray(w3, float))
                    m.quad([j[t], j[u], i[u], i[t]], k * .95, .2, np.array([nn, nn, n3, n3]))
            s = e
    cols = np.linspace(0, L, max(2, int(L / 4) + 1))
    for s, e in zip(cols[:-1], cols[1:]):
        m.quad([at(s, hi(s), -.014), at(e, hi(e), -.014), at(e, lo(e) - .4, -.014), at(s, lo(s) - .4, -.014)], c * .5, .2, n3)


def railing(m, path, h=1.10, bay=1.75, gap=.135, first=True, last=True, post=POST, rail=RAIL, cap=True):
    """Timber railing over a polyline of floor points. Posts stay upright on slopes."""
    P = [np.asarray(p, float) for p in path]
    up = np.array([0, 1., 0])
    for s, (a, b) in enumerate(zip(P[:-1], P[1:])):
        flat = b - a
        flat[1] = 0
        L = np.linalg.norm(flat)
        n = max(1, round(L / bay))
        d = flat / L
        side = np.cross(d, up)
        for i in range(n + 1):
            if i == n and s < len(P) - 2:
                continue
            if (i == 0 and s == 0 and not first) or (i == n and s == len(P) - 2 and not last):
                continue
            p = a + (b - a) * i / n
            m.box((.095, h + .08, .095), p + up * (h + .08) / 2, vary(post), 1., .010, (d, up, side), 1, ('-y',))
            m.box((.15, .05, .15), p + up * .02, STONE * .9, .2, .012, (d, up, side), 0, ('-y',))
            if cap:
                q = p + up * (h + .08)
                m.box((.118, .016, .118), q + up * .004, COPPER, 0., .004, (d, up, side))
                t = q + up * .045
                for e in range(4):
                    w = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
                    u0, u1 = w[e], w[(e + 1) % 4]
                    q0, q1 = [q + up * .012 + d * k[0] * .056 + side * k[1] * .056 for k in (u0, u1)]
                    nn = unit(np.cross(t - q0, q1 - q0))
                    nn = nn if nn[1] > 0 else -nn
                    m.tri([q0, q1, t], nn, COPPER, np.zeros((3, 2)), 0.)
        for i in range(n):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            u = unit(q - p)
            e = u * .046
            m.beam(p + e + up * (h + .005), q - e + up * (h + .005), .078, .060, vary(rail, .02), 1.05, .018)
            m.beam(p + e + up * (h - .115), q - e + up * (h - .115), .040, .062, vary(post), 1., .006)
            m.beam(p + e + up * .125, q - e + up * .125, .044, .070, vary(post), 1., .006)
            run = np.linalg.norm((q - p) * [1, 0, 1])
            k = max(1, round((run - .1) / gap))
            for j in range(1, k):
                o = p + (q - p) * (.05 + (run - .1) * j / k) / run
                m.box((.026, h - .305, .026), o + up * (.16 + (h - .305) / 2), post, 1., .004, (d, up, side), 1, ('-y', '+y'))


def arch(z0, z1, rise, n=14, lap=0.):
    """Circular segment over z0..z1, extended by lap on both sides. Returns z, height, slope."""
    w = (z1 - z0) / 2
    R = (w * w + rise * rise) / (2 * rise)
    t = np.linspace(-1, 1, n + 1) * (math.asin(min(1, w / R)) + lap / R)
    return (z0 + z1) / 2 + R * np.sin(t), rise - R + R * np.cos(t), t


def barrel(m, x0, x1, z0, z1, eave, rise, c=COPPER, lap=.35, ends=.35, seam=.46, ribs=None, along='x'):
    """Board vault under standing-seam copper. eave(x) is the spring line height."""
    def put(x, z, h):
        return np.array([x, eave(x) + h, z]) if along == 'x' else np.array([z, eave(z) + h, x])

    def vec(z, h):
        return np.array([0, h, z]) if along == 'x' else np.array([z, h, 0])
    z, h, t = arch(z0, z1, rise, 16, lap)
    N = np.array([vec(math.sin(k), math.cos(k)) for k in t])
    a, b = x0 - ends, x1 + ends
    ax = np.array([1., 0, 0]) if along == 'x' else np.array([0, 0, 1.])
    n = max(2, round((b - a) / seam))
    xs = np.linspace(a, b, n + 1)
    th = .085
    outer = lambda x: np.array([put(x, z[i], h[i]) + N[i] * th for i in range(len(z))])
    inner = lambda x: np.array([put(x, z[i], h[i]) for i in range(len(z))])
    for i in range(n):
        k = vary(c, .035)
        m.strip([outer(xs[i]), outer(xs[i + 1])], k, 0., [N, N])
    for x in xs[1:-1]:
        q = outer(x)
        for s in (-1, 1):
            m.strip([q + ax * s * .011, q + ax * s * .008 + N * .030], c * .93, 0., [np.tile(s * ax, (len(q), 1))] * 2)
        m.strip([q - ax * .008 + N * .030, q + ax * .008 + N * .030], c * 1.04, 0., [N, N])
    # boards run along the vault, one strip per board pair so each has its own tone
    S = np.r_[0, np.cumsum(np.linalg.norm(np.diff(inner(a), axis=0), axis=1))]
    cuts = np.linspace(a + .02, b - .02, max(2, round((b - a) / 2.6)) + 1)
    for p, q in zip(cuts[:-1], cuts[1:]):
        A, B = inner(p), inner(q)
        uv = np.stack([np.c_[np.full(len(S), p), S], np.c_[np.full(len(S), q), S]])
        m.strip([A, B], vary(BOARD, .02), 1.3 + .125, [-N, -N], uv=uv)
    for x, s in ((a, -1), (b, 1)):  # rolled verge
        q = (outer(x) + inner(x)) / 2 + N * .005
        m.tube(q, .056, c * .95, 0., 10)
        m.strip([inner(x) - N * .10 - ax * s * .02, inner(x) + N * .02 - ax * s * .02], vary(RAIL), 1., [np.tile(s * ax, (len(q), 1))] * 2)
        m.strip([inner(x) - N * .10 - ax * s * .06, inner(x) + N * .02 - ax * s * .06], vary(RAIL), 1., [np.tile(-s * ax, (len(q), 1))] * 2)
        m.strip([inner(x) - N * .10 - ax * s * .02, inner(x) - N * .10 - ax * s * .06], RAIL, 1., [-N, -N])
    for x in (ribs if ribs is not None else []):
        q = inner(x)
        w, d = .035, .115
        for s in (-1, 1):
            m.strip([q + ax * s * w, q + ax * s * w - N * d], POST, 1., [np.tile(s * ax, (len(q), 1))] * 2)
        m.strip([q - ax * w - N * d, q + ax * w - N * d], POST, 1., [-N, -N])
    for i, s in ((0, -1), (-1, 1)):  # half-round gutters under both eaves
        g = [(put(x, z[i], h[i]) + N[i] * .01 + vec(s * .055, -.02)) for x in (a + .02, b - .02)]
        A = np.linspace(0, PI, 9)
        r0 = [[p + vec(.062 * math.cos(q), -.062 * math.sin(q)) for q in A] for p in g]
        nn = [vec(math.cos(q), -math.sin(q)) for q in A]
        m.strip(r0, c * .86, 0., [nn, nn])
        r1 = [[p + vec(.052 * math.cos(q), -.052 * math.sin(q)) for q in A] for p in g]
        m.strip(r1, c * .7, 0., [[-k for k in nn]] * 2)
        for e in (-1, 1):
            m.tube([p + vec(e * .057, .002) for p in g], .008, c, 0., 6)


def brace(m, a, b, sag, w=.07, h=.10, c=POST):
    """Curved bracket between two points, bending towards the corner."""
    a, b, k = np.asarray(a, float), np.asarray(b, float), np.asarray(sag, float)
    t = np.linspace(0, 1, 7)[:, None]
    p = (1 - t) ** 2 * a + 2 * t * (1 - t) * k + t * t * b
    d = unit(np.gradient(p, axis=0))
    s = unit(np.cross(d[0], unit(k - (a + b) / 2)))
    u = np.cross(s, d)
    R = np.stack([p + s * w / 2 + u * h / 2, p + s * w / 2 - u * h / 2, p - s * w / 2 - u * h / 2, p - s * w / 2 + u * h / 2], 1)
    N = [s + 0 * u, -u, -s + 0 * u, u]
    for j in range(4):
        m.strip(np.stack([R[:, j], R[:, (j + 1) % 4]], 1), c, 1., np.stack([N[j]] * 2, 1) if N[j].ndim == 2 else np.tile(N[j], (7, 2, 1)))
    for i, q in ((0, -1), (-1, 1)):
        m.quad(R[i], c * .95, 1., np.tile(d[i] * q, (4, 1)), uv=np.array([(0, 0), (0, h), (w, h), (w, 0)]))


def post(m, foot, top, r=.09, c=POST):
    """Round timber post on a stone foot with a copper shoe."""
    x, y, z = foot
    m.lathe([(.0, -.05), (.20, -.05), (.20, .10), (.185, .125), (.13, .14), (.0, .14)], foot, STONE * .92, .2, 14)
    m.lathe([(r + .012, .13), (r + .012, .27), (r + .004, .285), (r - .01, .287)], foot, COPPER * .9, 0., 14)
    m.tube([(x, y + .12, z), (x, y + (top - y) * .5, z), (x, top, z)], [r, r * .97, r * .92], vary(c), 1., 14, True)


def lantern(m, glow, at, r=.19, drop=.35):
    """Round paper lantern. at: centre of the globe. Paper goes to glow."""
    at = np.asarray(at, float)
    a = np.linspace(-PI / 2 + .32, PI / 2 - .32, 19)
    prof = [(r * math.cos(t) * (1 + .018 * (i % 2)), r * .95 * math.sin(t)) for i, t in enumerate(a)]
    glow.lathe(prof, at, col('#fbf1dc'), .4, 20)
    for s in (-1, 1):
        y = s * r * .95 * math.cos(.32)
        m.lathe([(.0, y - .012), (.068, y - .012), (.072, y + .0), (.068, y + .014), (.0, y + .014)], at, POST * .7, 1., 14)
    m.tube([at + [0, r, 0], at + [0, r + drop, 0]], .006, IRON * .7, 0., 5)


def _slat(m, x0, x1, z, y, w, t, tilt, c, r=.011):
    """Rounded timber slat along X. tilt: radians, rotates the wide side towards +Y with +Z."""
    q = []
    for sz, sy, a0 in ((1, 1, 0), (-1, 1, PI / 2), (-1, -1, PI), (1, -1, PI * 1.5)):
        for k in range(4):
            a = a0 + k * PI / 6
            q.append((sz * (w / 2 - r) + r * math.cos(a), sy * (t / 2 - r) + r * math.sin(a)))
    q = np.array(q)
    ca, sa = math.cos(tilt), math.sin(tilt)
    q = np.c_[z + q[:, 0] * ca - q[:, 1] * sa, y + q[:, 0] * sa + q[:, 1] * ca]
    n = len(q)
    e = unit(q - q.mean(0))
    d = np.roll(q, -1, 0) - q
    nr = unit(np.c_[d[:, 1], -d[:, 0]])
    off = rng.uniform(0, 9)
    s = np.r_[0, np.cumsum(np.linalg.norm(d, axis=1))]
    for i in range(n):
        j = (i + 1) % n
        long_ = np.linalg.norm(d[i]) > .008
        na = nr[i] if long_ else unit(nr[i - 1] + nr[i])
        nb = nr[i] if long_ else unit(nr[j] + nr[i])
        p = [(x0, q[i, 1], q[i, 0]), (x1, q[i, 1], q[i, 0]), (x1, q[j, 1], q[j, 0]), (x0, q[j, 1], q[j, 0])]
        N = np.array([(0, na[1], na[0]), (0, na[1], na[0]), (0, nb[1], nb[0]), (0, nb[1], nb[0])])
        m.quad(p, c, 1.05, N, uv=np.array([(x0 + off, s[i]), (x1 + off, s[i]), (x1 + off, s[i + 1]), (x0 + off, s[i + 1])]) + off)
    o = q.mean(0)
    for x, sx in ((x0, -1), (x1, 1)):
        for i in range(n):
            j = (i + 1) % n
            m.tri([(x, o[1], o[0]), (x, q[i, 1], q[i, 0]), (x, q[j, 1], q[j, 0])], (sx, 0, 0), c * .93, np.array([o, q[i], q[j]]), 1.05)


def _curve(P, n=6):
    """Smooth curve through points (Catmull-Rom)."""
    P = np.asarray(P, float)
    Q = np.r_[[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]
    out = []
    for i in range(1, len(Q) - 2):
        for t in np.arange(n) / n:
            a, b, c, d = Q[i - 1:i + 3]
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [P[-1]])


def cast(m, X, path, wide, thick, c=IRON, smooth=True):
    """Cast-iron bar lying in the Y-Z plane at X. path (z, y), thick may vary along it. Rounded section."""
    p = _curve(path) if smooth else np.asarray(path, float)
    k = len(p)
    t = np.interp(np.linspace(0, 1, k), np.linspace(0, 1, len(np.atleast_1d(thick))) if np.ndim(thick) else [0, 1], thick if np.ndim(thick) else [thick, thick])
    d = unit(np.gradient(p, axis=0))
    h = np.c_[-d[:, 1], d[:, 0]]
    A = np.arange(12) / 12 * 2 * PI + PI / 12
    f = lambda v: np.sign(v) * np.abs(v) ** .62
    rows, nor = [], []
    for a in np.r_[A, A[:1]]:
        u, w = f(math.cos(a)), f(math.sin(a))
        rows.append(np.c_[np.full(k, X + u * wide / 2), p[:, 1] + h[:, 1] * w * t / 2, p[:, 0] + h[:, 0] * w * t / 2])
        nn = np.c_[np.full(k, math.cos(a)), h[:, 1] * math.sin(a), h[:, 0] * math.sin(a)]
        nor.append(unit(nn))
    for i in range(12):
        for j in range(k - 1):
            m.quad([rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]], c, 0., np.array([nor[i][j], nor[i][j + 1], nor[i + 1][j + 1], nor[i + 1][j]]))
    for e, s in ((0, -1), (-1, 1)):
        o = np.mean([r[e] for r in rows[:12]], 0)
        nn = (0, s * d[e, 1], s * d[e, 0])
        for i in range(12):
            m.tri([o, rows[i][e], rows[i + 1][e]], nn, c, np.zeros((3, 2)), 0.)


def bench(m, at, y, w=2.4, c=RAIL, face=0):
    """Double bench along X on three shared cast frames. Seat 43 cm high, 42 cm deep, 1.24 m overall.
    The backs lean 9 degrees away from the sitter and stay 12 cm apart at the top.
    face=+1/-1: the single bench of ordinary platforms, looking to +Z/-Z, rear feet 4 cm in front of at[1]."""
    x0, z0 = at
    lean = math.radians(9)
    for s in ((face,) if face else (-1, 1)):
        for k in range(5):                                       # seat, falling 4 degrees towards the back
            z = .219 + k * .0845
            h = y + .4145 - (.60 - z) * .055 - (.010 if k == 4 else 0)
            _slat(m, x0 - w / 2, x0 + w / 2, z0 + s * z, h, .074, .034, s * (math.radians(3.2) if k < 4 else -math.radians(9)), vary(c, .035))
        for k in range(4):                                       # back
            h = (.515, .611, .746, .843)[k]
            z = .178 - (h - .40) * math.tan(lean)
            _slat(m, x0 - w / 2, x0 + w / 2, z0 + s * z, y + h, .090, .028, s * (PI / 2 + lean), vary(c, .035))
    for i, X in enumerate((x0 - w / 2 + .16, x0, x0 + w / 2 - .16)):
        end = i != 1
        for s in ((face,) if face else (-1, 1)):
            Z = lambda q: [(z0 + s * a, y + b) for a, b in q]
            # front leg and arm in one casting, foot flat on the ground
            cast(m, X, Z([(.60, .022), (.572, .05), (.545, .15), (.540, .27), (.560, .372)]), .046, [.040, .034, .030, .032, .040])
            m.box((.090, .020, .125), (X, y + .010, z0 + s * .585), IRON, 0., .007)
            if face:
                cast(m, X, Z([(.13, .372), (.24, .366), (.38, .372), (.56, .382)]), .046, [.036, .036, .036, .040])
                cast(m, X, Z([(.095, .17), (.17, .275), (.29, .330), (.41, .325), (.505, .25), (.535, .16)]), .034, [.028, .024, .022, .022, .024, .028])
                cast(m, X, Z([(.022, .022), (.05, .055), (.090, .17), (.122, .30), (.138, .41), (.128, .52), (.085, .80), (.070, .872), (.045, .900), (.018, .888)]), .044, [.040, .034, .032, .036, .040, .034, .030, .028, .026, .024, .024])
                m.box((.090, .020, .125), (X, y + .010, z0 + s * .035), IRON, 0., .007)
            else:
              cast(m, X, Z([(.0, .374), (.22, .366), (.38, .372), (.56, .382)]), .046, [.040, .036, .036, .040])
              cast(m, X, Z([(.012, .085), (.105, .225), (.25, .315), (.40, .325), (.505, .25), (.535, .16)]), .034, [.030, .024, .022, .022, .024, .028])
              # back upright behind the slats
              cast(m, X, Z([(.125, .375), (.140, .42), (.128, .52), (.085, .80), (.074, .872)]), .044, [.044, .036, .030, .028, .026])
            if end:
                cast(m, X, Z([(.560, .375), (.585, .47), (.592, .575), (.565, .640), (.49, .664), (.34, .668), (.20, .676), (.104, .678)]), .040, [.036, .028, .026, .026, .026, .026, .026, .028])
                _slat_arm(m, X, z0 + s * .40, y + .688, vary(c, .02))
            for k in (0, 4):                                     # bolts
                z = .219 + k * .0845
                m.lathe([(.0095, 0), (.0095, .004), (.006, .0075), (0, .008)], (X, y + .4305 - (.60 - z) * .055 - (.008 if k == 4 else 0), z0 + s * z), BRONZE, 0., 10)
        if face:
            continue
        # shared pedestal in the middle, tie between the backs
        cast(m, X, [(z0, y + .02), (z0, y + .12), (z0, y + .26), (z0, y + .385)], .050, [.110, .062, .058, .120])
        m.box((.10, .022, .20), (X, y + .011, z0), IRON, 0., .008)
        cast(m, X, [(z0 - .072, y + .868), (z0 - .04, y + .905), (z0, y + .918), (z0 + .04, y + .905), (z0 + .072, y + .868)], .042, .026)
        cast(m, X, [(z0 - .10, y + .60), (z0, y + .60), (z0 + .10, y + .60)], .030, .022, smooth=False)
        if end:                                                  # five cast petals between the backs
            for k in range(5):
                a = PI / 2 + k * 2 * PI / 5
                b = np.array([z0, y + .725])
                q = [b + np.array([math.cos(a + t), math.sin(a + t)]) * r for t, r in ((0, .006), (-.42, .030), (-.30, .046), (0, .040), (.30, .046), (.42, .030), (0, .006))]
                cast(m, X, q, .020, .009, smooth=False)
            m.lathe([(.0, 0)], (X, y, z0), IRON, 0., 3) if False else None
            for e in (-1, 1):
                cast(m, X, [(z0, y + .725 + e * .044), (z0, y + .725 + e * .118)], .020, .014, smooth=False)
    zt = z0 + face * .108
    m.beam((x0 - w / 2 + .16, y + (.24 if face else .30), zt), (x0 + w / 2 - .16, y + (.24 if face else .30), zt), .030, .030, IRON, 0., .008)


def _slat_arm(m, X, z, y, c):
    """Short timber pad on the arm, along Z."""
    L, a, t, r = .30, .054, .022, .009
    m.box((a, t, L), (X, y, z), c, 1.05, r, None, 2)


def signboard(m, at, y, w=1.9, face=1, paper=col('#f6efe0')):
    """Name board on two posts under its own little copper roof. Lettering is set in the game."""
    x, z = at
    for s in (-1, 1):
        m.box((.09, 2.22, .09), (x + s * (w / 2 + .08), y + 1.11, z), vary(POST), 1., .010, None, 1, ('-y',))
        m.box((.17, .07, .17), (x + s * (w / 2 + .08), y + .03, z), STONE * .9, .2, .014)
    m.box((w, .74, .05), (x, y + 1.62, z), paper, .4, .004)
    for h in (1.225, 2.015):
        m.beam((x - w / 2 - .04, y + h, z), (x + w / 2 + .04, y + h, z), .085, .07, vary(RAIL), 1., .010)
    m.box((w - .06, .045, .056), (x, y + 1.345, z), col('#d58fa6'), .4, .002)
    barrel(m, x - w / 2 - .1, x + w / 2 + .1, z - .13, z + .13, lambda q: y + 2.16, .09, COPPER, .05, .06, .42)


def clock(m, glow, at, r=.29):
    """Double-faced platform clock hanging from a beam. Hands are added in the game."""
    x, y, z = at
    a = np.linspace(0, 2 * PI, 33)
    ring = [(-.085, .0), (-.085, .035), (-.06, .05), (.06, .05), (.085, .035), (.085, .0)]
    P = np.array([[(x + d, y + (r + e) * math.sin(q), z + (r + e) * math.cos(q)) for d, e in ring] for q in a])
    nr = unit(np.array([(-1, .0), (-.8, .6), (-.3, .9), (.3, .9), (.8, .6), (1, 0)]))
    N = np.array([[(d, e * math.sin(q), e * math.cos(q)) for d, e in nr] for q in a])
    m.strip(P, IRON, 0., N)
    for s in (-1, 1):
        for i in range(32):
            glow.tri([(x + s * .072, y, z), (x + s * .072, y + r * math.sin(a[i]), z + r * math.cos(a[i])), (x + s * .072, y + r * math.sin(a[i + 1]), z + r * math.cos(a[i + 1]))], (s, 0, 0), col('#fbf5e6'), np.zeros((3, 2)), .4)
        for k in range(12):
            q = k * PI / 6
            u = np.array([0, math.cos(q), math.sin(q)])
            big = k % 3 == 0
            m.beam(np.array([x + s * .074, y, z]) + u * r * (.74 if big else .82), np.array([x + s * .074, y, z]) + u * r * .92, .005, .022 if big else .011, col('#3b403d'), 0., .001, up=np.cross((1, 0, 0), u))
    for d in (-.16, .16):
        m.tube([(x, y + r + .02, z + d * .6), (x, y + r + .42, z + d)], .012, IRON, 0., 7)

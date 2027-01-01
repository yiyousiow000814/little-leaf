"""樱花车站 from its design (大房子.json, 编号 31): both platforms, canopies, footbridge.
python3 sakura.py <data dir> <out dir>, then pack.gd. Data: edge.json, ground.json (see README)."""
import json
import math
import sys
import numpy as np
from parts import *
import parts

DATA, OUT = sys.argv[1], sys.argv[2]
O = np.array([21448., 45.7, 13106.])          # mesh origin in the world
E = np.array(json.load(open(DATA + '/edge.json'))) - [O[0], O[1]]
G = np.array(json.load(open(DATA + '/ground.json'))) - O[1]
W0, W1 = E[0, 0], E[-1, 0]
FLOOR = 46.5 - O[1]                           # hall floor
EDGE = 1.90                                   # track centre to platform edge, fixed
BACK = 7.70


def edge(x):
    return float(np.interp(x, E[:, 0], E[:, 1]))


def ground(x, z):
    i, j = x + O[0] - 21376, z + O[2] - 13090
    i, j = np.clip(i, 0, G.shape[1] - 1.001), np.clip(j, 0, G.shape[0] - 1.001)
    a, b = int(i), int(j)
    u, w = i - a, j - b
    return float((G[b, a] * (1 - u) + G[b, a + 1] * u) * (1 - w) + (G[b + 1, a] * (1 - u) + G[b + 1, a + 1] * u) * w)


def smooth(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def north(x, z):
    """Follows the rails at the edge. Beside the hall the back comes down to its floor."""
    w = smooth(-25, -14.5, x) * (1 - smooth(14.5, 25, x))
    low = min(edge(x), FLOOR - .03)
    t = min(1, max(0, (-z - 2.9) / (7.2 - 2.9)))
    return edge(x) + (low - edge(x)) * w * t


def south(x, z):
    return edge(x)


M = {}


def mesh(name, shade='trim'):
    return M.setdefault(name, Mesh(name, shade))


# --- platforms -----------------------------------------------------------
CUT = [W0, -43, -21.4, 0, 21.4, 43, W1]
for side, y in ((-1, north), (1, south)):
    tag = 'n' if side < 0 else 's'
    for k, (a, b) in enumerate(zip(CUT[:-1], CUT[1:])):
        m, d = mesh(f'{tag}{k}_deck'), mesh(f'{tag}{k}_dots')
        coping(m, a, b, side * EDGE, -side, y)
        z = side * (EDGE + .555)
        tactile(m, d, a, b, z + side * .10, z + side * .40, y, side)
        zz = sorted((z, z + side * .10))
        m.quad([(a, y(a, zz[0]), zz[0]), (a, y(a, zz[1]), zz[1]), (b, y(b, zz[1]), zz[1]), (b, y(b, zz[0]), zz[0])], STONE * .82, .4, (0, 1, 0))
        rim = side * (BACK - .30)
        q = sorted((z + side * .46, rim))
        paving(m, a, b, q[0], q[1], y)
        q = sorted((z + side * .40, z + side * .46))
        m.quad([(a, y(a, q[0]), q[0]), (a, y(a, q[1]), q[1]), (b, y(b, q[1]), q[1]), (b, y(b, q[0]), q[0])], STONE * .74, .4, (0, 1, 0))
        n = round((b - a) / 1.2)
        for i in range(n):  # kerb along the back, carries the railing
            p, r = a + (b - a) * i / n + .004, a + (b - a) * (i + 1) / n - .004
            zc = side * (BACK - .15)
            m.beam((p, y(p, zc) - .06, zc), (r, y(r, zc) - .06, zc), .296, .14, vary(STONE, .05), .4, .012, skip=('-y',))
        out = (0, -side)
        masonry(m, (a, side * (EDGE + .13)), (b, side * (EDGE + .13)), lambda x, z: edge(x) - .15, lambda x, z: edge(x) - 1.62, out, .33)
        masonry(m, (a, side * BACK), (b, side * BACK), lambda x, z, y=y: y(x, z) - .10, lambda x, z: min(ground(x, z + side * .3), ground(x, z)) - .25, (0, side))
    m = mesh(f'{tag}0_deck')
    for x, s in ((W0, -1), (W1, 1)):
        mm = mesh(f'{tag}{0 if s < 0 else 5}_deck')
        q = sorted((side * (EDGE + .1), side * BACK))
        masonry(mm, (x, q[0]), (x, q[1]), lambda X, z, y=y: y(X, z) - .012, lambda X, z: min(edge(X) - 1.4, ground(X, z)) - .3, (s, 0))
# forecourt between the hall and the platform: same flags, up to the wall
m = mesh('n2_deck')
for a, b in ((-13., -4.05), (4.05, 13.)):
    paving(mesh('n2_deck' if a < 0 else 'n3_deck'), a, b, -8.46, -BACK, north)

# --- railings: back edges and both ends ----------------------------------
for tag, y, side in (('n', north, -1), ('s', south, 1)):
    zr = side * (BACK - .15)
    pt = lambda x, z, y=y: (x, y(x, z), z)
    runs = [(W0 + .15, -13.3), (13.3, W1 - .15)] if side < 0 else [(W0 + .15, W1 - .15)]
    for a, b in runs:
        n = max(1, round((b - a) / 21))
        xs = np.linspace(a, b, n + 1)
        for i in range(n):
            nm = f'{tag}{int(np.searchsorted(CUT, (xs[i] + xs[i + 1]) / 2)) - 1}_rail'
            railing(mesh(nm), [pt(xs[i], zr), pt(xs[i + 1], zr)], last=i == n - 1)
    for x, k in ((W0 + .15, 0), (W1 - .15, 5)):
        r = mesh(f'{tag}{k}_rail')
        railing(r, [pt(x, zr), pt(x, side * 3.62)], first=False)
        # staff gate, self-closing, stops 60 cm short of the edge
        a, b = np.array(pt(x, side * 3.52)), np.array(pt(x, side * 2.52))
        up = np.array([0, 1., 0])
        for h in (.16, 1.02):
            r.beam(a + up * h, b + up * h, .035, .055, IRON, 0., .006)
        for i in range(8):
            p = a + (b - a) * i / 7
            r.box((.022, .90, .022), p + up * .59, IRON, 0., .003)
        r.box((.02, .20, .42), (a + b) / 2 + up * .74, YELLOW, 0., .004)
if True:  # short returns beside the hall wing
    for s in (-1, 1):
        x = s * 13.3
        railing(mesh('n2_rail' if s < 0 else 'n3_rail'), [(x, north(x, -7.55), -7.55), (x, north(x, -8.4), -8.4)], first=False)

# --- canopies over the seats --------------------------------------------
GLOW = []
CX = [-49.4 + i * 5.08 for i in range(11)]
CX = [2.6 - 0.6 - 50.8 + i * 5.08 for i in range(11)]


def canopy(tag, y, za, zb):
    """za, zb: post lines. Everything follows the 1.2 percent fall of the platform."""
    zm = (za + zb) / 2
    base = lambda x: (y(x, za) + y(x, zb)) / 2
    eave = lambda x: edge(x) + 3.02
    for k, (a, b) in enumerate(((0, 5), (5, 10))):
        m = mesh(f'{tag}canopy{k}')
        g = mesh(f'{tag}canopy{k}_glow', 'paper')
        x0, x1 = CX[a], CX[b]
        ribs = [x0 + (x1 - x0) * i / 15 for i in range(16)]
        barrel(m, x0 - (.6 if k == 0 else 0), x1 + (.6 if k else 0), za - .35, zb + .35, eave, .55, lap=.12, ends=0, ribs=ribs[(0 if k == 0 else 1):])
        for i in range(a, b + 1):
            if k and i == a:
                continue
            x = CX[i]
            for z, s in ((za, -1), (zb, 1)):
                post(m, (x, y(x, z), z), eave(x) - .06)
                for e in (-1, 1):
                    if (i == 0 and e < 0) or (i == 10 and e > 0):
                        continue
                    brace(m, (x + e * .07, eave(x) - .82, z), (x + e * .74, eave(x + e * .74) - .15, z), (x + e * .16, eave(x) - .28, z))
                brace(m, (x, eave(x) - .82, z - s * .07), (x, eave(x) - .17, z - s * .66), (x, eave(x) - .28, z - s * .14))
            m.beam((x, eave(x) - .10, za - .42), (x, eave(x) - .10, zb + .42), .11, .16, vary(POST), 1., .014)
            m.box((.09, .50, .09), (x, eave(x) + .18, zm), POST, 1., .010, None, 1)
        for z in (za, zb):
            for i in range(a, b):
                m.beam((CX[i], eave(CX[i]) + .05, z), (CX[i + 1], eave(CX[i + 1]) + .05, z), .10, .17, vary(RAIL), 1., .012)
            for x, e in ((x0, -1),) if k == 0 else ((x1, 1),):
                m.beam((x, eave(x) + .05, z), (x + e * .56, eave(x) + .05, z), .10, .17, RAIL, 1., .012)
        for i in range(a, b):
            m.beam((CX[i], eave(CX[i]) + .42, zm), (CX[i + 1], eave(CX[i + 1]) + .42, zm), .08, .12, vary(RAIL), 1., .010)
        for i in range(a, b):
            if i % 2 == (0 if tag == 'n' else 1):
                x = (CX[i] + CX[i + 1]) / 2
                p = (x, eave(x) - .42, zm)
                lantern(m, g, p, .20, .60)
                GLOW.append([round(float(c), 3) for c in p])
        # rain chain into a stone bowl, at the two outer corners
        x = x0 - .5 if k == 0 else x1 + .5
        z = (za - .54) if tag == 'n' else (zb + .54)
        top, foot = eave(x) - .08, y(x, z)
        n = int((top - foot - .34) / .085)
        for i in range(n):
            h = top - .085 * i
            m.lathe([(.006, h - .078), (.016, h - .066), (.034, h - .012), (.036, h - .008), (.030, h - .012), (.012, h - .062)], (x, 0, z), COPPER * .8, 0., 8)
        m.lathe([(0, 0), (.20, 0), (.27, .10), (.285, .24), (.275, .27), (.245, .27), (.225, .20), (0, .19)], (x, foot, z), STONE * .86, .2, 18)


canopy('n', north, -6.45, -4.05)
canopy('s', south, 4.25, 6.95)

# --- footbridge ----------------------------------------------------------
BX0, BX1, BY = 45.0, 48.6, 51.89 - O[1]
m = mesh('bridge')
Z = [-7.0, -4.3, 4.3, 7.0]
roof = BY + 2.42
for x in (BX0 + .12, BX1 - .12):
    for z in Z:
        y = north if z < 0 else south
        f = y(x, z)
        m.lathe([(0, -.05), (.27, -.05), (.27, .22), (.25, .26), (.17, .28), (0, .28)], (x, f, z), STONE * .9, .2, 16)
        m.lathe([(.155, .27), (.155, .46), (.145, .48), (.12, .485)], (x, f, z), COPPER * .9, 0., 16)
        m.tube([(x, f + .26, z), (x, BY, z), (x, roof, z)], [.14, .135, .11], vary(POST), 1., 16, False)
    m.beam((x, BY - .38, -7.25), (x, BY - .38, 7.25), .20, .44, vary(POST), 1., .018)       # main girders
    for s in (-1, 1):                                                                        # long knees over the track
        brace(m, (x, BY - 2.0, s * 4.22), (x, BY - .62, s * 2.35), (x, BY - .85, s * 4.0), .13, .20)
        brace(m, (x, BY - 1.5, s * 4.38), (x, BY - .62, s * 5.3), (x, BY - .75, s * 4.5), .10, .14)
        brace(m, (x, roof - .75, s * 4.22), (x, roof - .10, s * 3.5), (x, roof - .2, s * 4.15))
        brace(m, (x, roof - .75, s * 4.38), (x, roof - .10, s * 5.1), (x, roof - .2, s * 4.45))
    m.beam((x, roof - .03, -7.3), (x, roof - .03, 7.3), .12, .18, vary(RAIL), 1., .012)
    for z in (-1.45, 1.45):
        m.box((.13, 2.35, .13), (x, BY + 1.17, z), vary(POST), 1., .014, None, 1)
        for e in (-1, 1):
            brace(m, (x, roof - .75, z + e * .07), (x, roof - .10, z + e * .74), (x, roof - .2, z + e * .14))
for z in np.linspace(-7.1, 7.1, 15):
    m.beam((BX0 + .1, BY - .23, z), (BX1 - .1, BY - .23, z), .10, .16, vary(POST), 1., .010)
    if abs(z) < 7:
        pass
z = -7.25
while z < 7.24:
    m.box((BX1 - BX0 - .02, .05, .137), ((BX0 + BX1) / 2, BY - .025, z + .071), vary(DECK, .06), 1., .006)
    z += .145
barrel(m, -7.3, 7.3, BX0 + .10, BX1 - .10, lambda q: roof, .82, COPPER2, .34, .15, .5, np.linspace(-7.0, 7.0, 11), along='z')
for z in Z[:2] + [-1.45, 1.45] + Z[2:]:
    m.beam((BX0, roof - .02, z), (BX1, roof - .02, z), .10, .15, vary(POST), 1., .012)
g = mesh('bridge_glow', 'paper')
for z in (-5.6, 0., 5.6):
    p = ((BX0 + BX1) / 2, roof - .30, z)
    lantern(m, g, p, .19, .92)
    GLOW.append([round(float(c), 3) for c in p])
r = mesh('bridge_rail')
xi, xo = BX0 + .12, BX1 - .12
S0, S1 = -7.15, -5.25                           # stair width, north; mirrored on the south side
floor = lambda x, z: (x, BY, z)
for a, b in ((Z[0], Z[1]), (Z[1], -1.45), (-1.45, 1.45), (1.45, Z[2]), (Z[2], Z[3])):
    railing(r, [floor(xo, a), floor(xo, b)], 1.15, first=False, last=False, cap=False)
railing(r, [floor(xi, S1 + .04), floor(xi, -1.45)], 1.15, last=False)
railing(r, [floor(xi, -1.45), floor(xi, 1.45)], 1.15, first=False, last=False)
railing(r, [floor(xi, 1.45), floor(xi, -S1 - .04)], 1.15, first=False)
for z in (-7.2, 7.2):
    railing(r, [floor(xi, z), floor(xo, z)], 1.15, first=False, last=False, cap=False)

# --- stairs, down towards the hall ---------------------------------------
RUN, LAND = .29, 1.30
for side, y in ((-1, north), (1, south)):
    tag = 'n' if side < 0 else 's'
    m, r = mesh(f'{tag}stair'), mesh(f'{tag}stair_rail')
    zc = side * (S0 + S1) / -2
    zl, zh = zc - .95, zc + .95
    total = 32
    x_end = BX0 - (30 * RUN + LAND)
    foot = y(x_end, zc)
    rise = (BY - foot) / total
    x, h = BX0, BY
    rows = []                                     # nosing points for stringers and rails
    for fl in range(2):
        top = (x, h)
        for i in range(1, 16):
            h -= rise
            m.box((RUN + .035, .055, zh - zl - .12), (x - RUN / 2 - .005, h - .0275, zc), vary(DECK, .05), 1., .010, None, 2)
            m.box((.045, .008, zh - zl - .16), (x - RUN + .02, h + .001, zc), BRONZE, 0., .002, None, 2)
            m.box((.022, rise - .06, zh - zl - .14), (x - .012, h + rise / 2 - .002, zc), vary(POST), 1., .003, None, 2)
            x -= RUN
        h -= rise
        rows.append((top, (x, h)))
        if fl == 0:
            for j in range(9):
                m.box((LAND / 9 - .006, .05, zh - zl - .1), (x - LAND * (j + .5) / 9, h - .025, zc), vary(DECK, .05), 1., .006, None, 2)
            m.box((.022, rise - .06, zh - zl - .14), (x - .012, h + rise / 2, zc), vary(POST), 1., .003, None, 2)
            for z in (zl + .06, zh - .06):
                m.beam((x + .05, h - .17, z), (x - LAND - .05, h - .17, z), .09, .24, vary(POST), 1., .010)
            for X in (x - .10, x - LAND + .10):
                for z in (zl + .06, zh - .06):
                    f = y(X, z)
                    m.lathe([(0, -.05), (.19, -.05), (.19, .10), (.13, .14), (0, .14)], (X, f, z), STONE * .92, .2, 14)
                    m.tube([(X, f + .12, z), (X, h - .06, z)], .09, vary(POST), 1., 14, False)
                m.beam((X, h - .19, zl), (X, h - .19, zh), .10, .18, vary(POST), 1., .010)
            for z, e in ((zl + .06, 1), (zh - .06, -1)):
                brace(m, (x - .10, h - 1.0, z + e * .05), (x - .10, h - .28, z + e * .62), (x - .10, h - .42, z + e * .12))
            x -= LAND
        else:
            m.box((.022, rise - .02, zh - zl - .14), (x - .012, h + rise / 2, zc), vary(POST), 1., .003, None, 2)
            m.box((.5, .10, 2.1), (x + .20, h - .035, zc), vary(STONE), .2, .012)
    for (a, b) in rows:
        ax, ay = a
        bx, by = b
        for z in (zl + .035, zh - .035):
            m.beam((ax + .02, ay - .20, z), (bx - .02, by + rise - .20, z), .07, .36, vary(POST), 1., .012)
    pts = [rows[0][0], rows[0][1], rows[1][0], rows[1][1]]
    for z in (zl + .035, zh - .035):
        q = [(px, py + (rise * .55 if k in (0, 2) else rise * .6) * (0 if k in (1, 2) else 1), z) for k, (px, py) in enumerate(pts)]
        q[0] = (pts[0][0] - .06, pts[0][1] + .0, z)
        q[1] = (pts[1][0], pts[1][1] + rise * .9, z)
        q[2] = (pts[2][0], pts[2][1] + rise * .5, z)
        q[3] = (pts[3][0] + .04, pts[3][1] + rise * .8, z)
        railing(r, q, 1.02, 1.5, first=True)
    # slats close the low space under the lower flight
    a, b = rows[1]
    for z in (zl + .035, zh - .035):
        for i in range(1, 28):
            X = b[0] + (a[0] - b[0]) * i / 28
            t = b[1] + (a[1] - b[1]) * (i / 28) - .30
            f = y(X, z)
            if t - f > .1:
                m.box((.05, t - f, .024), (X, (t + f) / 2, z), vary(POST), 1., .004, None, 1)
        X = a[0] - .02
        m.beam((b[0] + .8, y(b[0], z) + .09, z), (X, y(X, z) + .09, z), .05, .09, POST, 1., .006)

# --- things people use ----------------------------------------------------
f = mesh('n_things')
f2 = mesh('s_things')
fg = mesh('n_things_glow', 'paper')
# single benches in the middle between the two rows of posts, all looking to the train, not in every bay.
# seats 5.26 to 5.94 m from the track centre in the south: 2.4 m to the yellow line, 1.55 m to the railing
for n_, k in enumerate((0, 3, 4, 7)):
    x = CX[0] + 2.54 + 5.08 * k
    bench(f, (x, -5.56), north(x, -5.25), c=RAIL, face=1)
for n_, k in enumerate((1, 4, 5, 8)):
    x = CX[0] + 2.54 + 5.08 * k
    bench(f2, (x, 5.91), south(x, 5.6), c=RAIL, face=-1)
bench(f, (24.5, -5.56), north(24.5, -5.25), face=1)
bench(f2, (22.5, 5.91), south(22.5, 5.6), face=-1)
SIGNS = []
for m, y, x, z, s in ((f, north, 19.0, -7.15, 1), (f, north, -56.5, -7.15, 1), (f2, south, 12.0, 7.15, -1), (f2, south, 34.0, 7.15, -1), (f2, south, -56.5, 7.15, -1)):
    signboard(m, (x, z), y(x, z), face=s)
    SIGNS.append([x, y(x, z) + 1.66, z + s * .028, s])
CLOCKS = []
for m, y, i, zc in ((f, north, 9, -5.25), (f2, south, 6, 5.6)):
    x = (CX[i] + CX[i + 1]) / 2 if i < 10 else CX[i]
    p = (x, edge(x) + 3.02 - .54, zc)
    clock(m, mesh(m.name + '_glow', 'paper'), p)
    m.beam((x, p[1] + .73, zc - .45), (x, p[1] + .73, zc + .45), .06, .06, POST, 1., .008)
    CLOCKS.append([round(float(c), 3) for c in p])
# timetable, framed, on the platform side of the hall wing
x, z, y0 = 10.2, -7.35, north(10.2, -7.35)
for s in (-1, 1):
    f.box((.07, 1.95, .07), (x + s * .80, y0 + .975, z), POST, 1., .009, None, 1, ('-y',))
f.box((1.53, .95, .05), (x, y0 + 1.38, z), IRON, 0., .010)
f.box((1.42, .84, .012), (x, y0 + 1.38, z + .028), col('#f7f1e2'), .4, .002)
for r_ in range(9):
    h = y0 + 1.72 - r_ * .085
    f.box((1.30, .002 if r_ else .05, .003), (x, h, z + .036), col('#c9b9a2') if r_ else col('#d58fa6'), .4, 0.)
    for c_ in range(10):
        if r_ and rng.random() < .8:
            f.box((rng.uniform(.045, .085), .018, .002), (x - .60 + c_ * .133, h - .04, z + .035), col('#54605b'), .4, 0.)
f.beam((x - .9, y0 + 1.96, z), (x + .9, y0 + 1.96, z), .20, .035, COPPER, 0., .010)
# umbrellas nobody came back for, sorted by colour, most of them pink
x, z = -10.4, -7.45
y0 = north(x, z)
for h in (.12, .52):
    for s in (-1, 1):
        f.beam((x - .62, y0 + h, z + s * .13), (x + .62, y0 + h, z + s * .13), .025, .035, RAIL, 1., .005)
    for s in (-1, 1):
        f.beam((x + s * .62, y0 + h, z - .13), (x + s * .62, y0 + h, z + .13), .025, .035, RAIL, 1., .005)
for sx in (-1, 1):
    for s in (-1, 1):
        f.box((.035, .56, .035), (x + sx * .62, y0 + .28, z + s * .13), POST, 1., .005, None, 1)
for i, c in enumerate(['#d98ba3', '#e0a0b4', '#d98ba3', '#cf7f98', '#e6b3c1', '#d9939f', '#dcc079', '#8fb39a', '#6f93a8', '#5d7590']):
    X, t = x - .53 + i * .117, rng.uniform(-.05, .05)
    a_ = np.array([X, y0 + .02, z + rng.uniform(-.05, .05)])
    b_ = a_ + [t, .86, rng.uniform(-.04, .04)]
    P = lambda k: a_ + (b_ - a_) * k
    f.tube([P(0), P(.1), P(.35), P(.70), P(.78)], [.005, .012, .036, .030, .010], vary(col(c)), 0., 9)
    f.tube([P(.78), P(1.), P(1.06) + [.012, 0, 0], P(1.07) + [.045, 0, 0], P(1.02) + [.06, 0, 0]], .010, BRONZE, 1., 7)
# luggage barrow with two cases, left by the parcels door
x, z = 8.9, -6.55
y0 = north(x, z)
f.box((1.35, .05, .66), (x, y0 + .34, z), DECK, 1.3 + .11, .008)
for s in (-1, 1):
    f.beam((x - .68, y0 + .30, z + s * .28), (x + .68, y0 + .30, z + s * .28), .05, .05, IRON, 0., .006)
    f.tube([(x - .64, y0 + .34, z + s * .28), (x - .72, y0 + .75, z + s * .28), (x - .80, y0 + 1.02, z + s * .28)], .016, IRON, 0., 8)
    for e in (-.42, .42):
        a = np.linspace(0, 2 * PI, 21)
        f.tube([(x + e, y0 + .165 + .14 * math.sin(q), z + s * .30 + .0) + np.array([.14 * math.cos(q), 0, 0]) for q in a], .024, IRON * .7, 0., 7, False)
        for q in range(4):
            u = np.array([math.cos(q * PI / 4), math.sin(q * PI / 4), 0]) * .13
            f.tube([np.array([x + e, y0 + .165, z + s * .30]) - u, np.array([x + e, y0 + .165, z + s * .30]) + u], .007, IRON, 0., 5, False)
f.tube([(x - .80, y0 + 1.02, z - .28), (x - .80, y0 + 1.02, z + .28)], .018, RAIL, 1., 8)
for (cx, w, h, d, c) in ((.10, .74, .24, .48, '#a4684a'), (.16, .60, .20, .40, '#5f8177')):
    b0 = y0 + .365 + (0 if c == '#a4684a' else .245)
    f.box((w, h, d), (x + cx, b0 + h / 2, z), col(c), .4, .022)
    for s in (-.28, .28):
        f.box((.035, h + .008, d + .008), (x + cx + s * w, b0 + h / 2, z), BRONZE * .8, .4, .008)
    f.tube([(x + cx - .07, b0 + h / 2, z + d / 2), (x + cx - .055, b0 + h / 2 + .01, z + d / 2 + .035), (x + cx + .055, b0 + h / 2 + .01, z + d / 2 + .035), (x + cx + .07, b0 + h / 2, z + d / 2)], .010, BRONZE * .7, .4, 7)

# --- petals: most along the back kerb and under the eaves, few where people walk
pm = {}
PINK = [col('#f3c3cf'), col('#efb2c3'), col('#f8d8de'), col('#e9a5b8')]
for side, y in ((-1, north), (1, south)):
    tag = 'n' if side < 0 else 's'
    count = 0
    while count < 5200:
        x = rng.uniform(W0 + .3, W1 - .3)
        drift = .5 + .5 * math.sin(x * .31 + side) * math.sin(x * .117 + 1.3)
        d = rng.exponential(.55) if rng.random() < .72 else rng.uniform(0, 5.6)
        if d > 5.6 or rng.random() > .25 + .75 * drift:
            continue
        z = side * (BACK - .34 - d)
        k = int(np.searchsorted(CUT, x)) - 1
        p = mesh(f'{tag}{k}_petals')
        c = np.array([x, y(x, z) + rng.uniform(.004, .009), z])
        a = rng.uniform(0, 2 * PI)
        L, w = rng.uniform(.016, .025), rng.uniform(.010, .015)
        u, v = np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)])
        cup, cu, tw = rng.uniform(.10, .55) * L, rng.uniform(.05, .45) * L, rng.uniform(-.18, .18) * L
        q = np.array([(.05, 0), (-1, .07), (-.62, .42), (-.12, .80), (.36, .92), (.74, .74), (.97, .36), (.74, 0), (.97, -.36), (.74, -.74), (.36, -.92), (-.12, -.80), (-.62, -.42), (-1, -.07)])
        hh = cup * q[:, 1] ** 2 + cu * q[:, 0] ** 2 * (q[:, 0] > 0) + tw * q[:, 0] * q[:, 1]
        P = c + np.outer(q[:, 0] * L, u) + np.outer(q[:, 1] * w, v) + np.outer(hh, [0, 1, 0])
        du = (2 * cu * q[:, 0] * (q[:, 0] > 0) + tw * q[:, 1]) / L * .7
        dv = (2 * cup * q[:, 1] + tw * q[:, 0]) / w * .7
        nn = unit(np.array([0, 1, 0]) - np.outer(du, u) - np.outer(dv, v))
        k2 = vary(PINK[rng.integers(4)], .04)
        for i in range(1, 14):
            i2 = i % 13 + 1
            p.tri(P[[0, i, i2]], nn[[0, i, i2]], k2, np.zeros((3, 2)), 0.)
        count += 1

# --- light and shade: rays to the open sky, station and hall as occluders --
import trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector

solid = [x for x in M.values() if not x.name.endswith(('dots', 'petals'))]
tris = [np.concatenate(x.v) for x in solid]
X, Zz = np.meshgrid(np.arange(21376, 21521) - O[0], np.arange(13090, 13124) - O[2])
gv = np.stack([X, G[:-1, :-1] - .02, Zz], -1)
q = [gv[:-1, :-1], gv[1:, :-1], gv[1:, 1:], gv[:-1, :-1], gv[1:, 1:], gv[:-1, 1:]]
tris.append(np.stack([k.reshape(-1, 3) for k in q], 1).reshape(-1, 3))
try:
    tris.append(np.load(DATA + '/hall.npy').reshape(-1, 3) - O)
except FileNotFoundError:
    pass
T = np.concatenate(tris)
R = RayMeshIntersector(trimesh.Trimesh(T, np.arange(len(T)).reshape(-1, 3), process=False))


def shade(P, N, rays=40, reach=3.2):
    i = np.arange(rays) + .5
    ph, z = i * 2.399963, np.sqrt(1 - i / rays)
    s = np.sqrt(i / rays)
    a = unit(np.cross(N, np.where(np.abs(N[:, :1]) < .9, [[1., 0, 0]], [[0, 1., 0]])))
    b = np.cross(N, a)
    ao, near = np.zeros(len(P)), np.zeros(len(P))
    for k in range(rays):
        d = a * (s[k] * math.cos(ph[k])) + b * (s[k] * math.sin(ph[k])) + N * z[k]
        hit = R.intersects_location(P + N * .012 + d * .002, d, multiple_hits=False)
        L = np.full(len(P), 99.)
        L[hit[1]] = np.linalg.norm(hit[0] - P[hit[1]], axis=1)
        ao += np.clip(L / reach, 0, 1) ** .7
        near += np.clip(L / .09, 0, 1)
    return ao / rays, near / rays


rows = []
for x in M.values():
    v, n, c, uv, kd = x.arrays()
    key = np.round(np.c_[v * 400, n * 6]).astype(np.int64)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    if x.name.endswith(('dots', 'petals')):
        ao, near = np.ones(len(first)), np.ones(len(first))
    else:
        ao, near = shade(v[first], unit(n[first]))
    ao, near = ao[inv.ravel()], near[inv.ravel()]
    t = v.reshape(-1, 3, 3)
    flip = np.einsum('ij,ij->i', np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), n.reshape(-1, 3, 3).mean(1)) > 0
    o = np.arange(len(v)).reshape(-1, 3)
    o[flip] = o[flip][:, [0, 2, 1]]
    o = o.ravel()
    ao = .12 + .88 * ao
    cr = np.clip(.30 + .75 * near, 0, 1)
    with open(f'{OUT}/{x.name}.raw', 'wb') as fp:
        fp.write(np.uint32(len(o)).tobytes())
        for q in (v, n, uv, np.c_[np.clip(c, 0, 1), ao], np.c_[kd, cr]):
            fp.write(q[o].astype('f4').tobytes())
    rows.append((x.name, len(v) // 3))
LAMPS = {k: [] for k in ('11998', '12001', '12002', '12003', '12004', '12007')}   # under a roof or in the stairs
for k, x, side in (('11995', -59.5, -1), ('11996', 15.4, -1), ('11997', 30., -1), ('11999', 55., -1),
                   ('12000', -59.5, 1), ('12005', 6.5, 1), ('12006', 25., 1), ('12008', 55., 1)):
    z = side * 7.05
    LAMPS[k] = [x + O[0], round((north if side < 0 else south)(x, z) + O[1], 4), z + O[2]]
json.dump({'lamps': LAMPS, 'origin': O.tolist(), 'glow': GLOW, 'signs': SIGNS, 'clocks': CLOCKS, 'name': {'zh': '樱花车站', 'en': 'Sakura Station'},
           'parts': {x.name: x.shade for x in M.values()}}, open(OUT + '/station.json', 'w'), ensure_ascii=False, indent=1)
print(sum(r[1] for r in rows), rows)

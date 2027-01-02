"""Shell Island's village green. Map X east, Y south, Z relative to the local grade."""
import json
from math import atan2, ceil, cos, floor, pi, sin, sqrt, tau
from pathlib import Path
from random import Random

import numpy as np
import shapely as sh

from mesh import Frame, shade

PLAN = json.loads((Path(__file__).parent / "plans/square.json").read_bytes())
WOOD, DARK, BOARD = "8f5534", "643d2b", "b37546"
BRASS, CORD = "d09a56", "a77949"
SHELLS = ("fff4dc", "efac8f", "f8d9b3", "ffebce", "ed917a", "dff0e8")


def area():
    return sh.Polygon(PLAN["boundary"])


def polar(radius, a, z):
    return radius*cos(a), radius*sin(a), z


def fan(frame, radius, color, tilt, ribs=12):
    # The alternating raised folds carry all the way out to the scalloped lip.
    last = None
    for i in range(ribs+1):
        angle = 2.46*(i/ribs-.5)
        length = radius*(1-.26*(angle/1.23)**4-.045*(i%2))
        rise = radius*(.08*(i%2)-.11*cos(angle))
        u = length*cos(angle)
        edge = (length*sin(angle), rise*cos(tilt)-u*sin(tilt), u*cos(tilt)+rise*sin(tilt))
        if last:
            frame.tri((0, 0, 0), last, edge, shade(color, .87 if i%2 else 1.04))
        last = edge


def flowers(f, rng):
    tint = rng.choice(("e46673", "f19868", "ffe186", "fff7ca", "ce6590"))
    for i in range(7):
        q = f.sub(0, 0, 0, i*2.4)
        length = rng.uniform(.14, .28)
        tip = (length, 0, rng.uniform(.07, .18))
        mid = (length*.51, 0, tip[2]+.035)
        for sign, col in [(-1, "548743"), (1, "89ac49")]:
            side = (length*.48, sign*.075, tip[2]*.75)
            q.q((0, 0, 0), side, tip, mid, col)
    for x, y, z in [(0, .035, .22), (.09, -.05, .17)]:
        for i in range(5):
            p = f.sub(x, y, z, i*tau/5)
            p.q((0, 0, 0), (.06, -.032, .027), (.09, 0, .031), (.06, .032, .027), tint)
        f.tri((x-.019, y-.02, z+.012), (x+.023, y-.02, z+.012), (x, y+.025, z+.012), "ffce50")


def path_surface(ground, path, spine, rng):
    # Match the metre terrain cells even on the inside of the spiral. A 2 cm
    # layer rides over the ground collider and the painted brick approach.
    f = Frame(key="ShellSand")
    x, y, u, v = path.bounds
    gy, gx = np.mgrid[floor(y):ceil(v), floor(x):ceil(u)]
    cells = sh.box(gx, gy, gx+1, gy+1).ravel()
    parts = sh.intersection(cells[sh.intersects(cells, path)], path)
    triangles = sh.get_coordinates(sh.constrained_delaunay_triangles(parts)).reshape(-1, 4, 2)
    for tri in triangles:
        pts = [(a, b, ground(a, b)+.022) for a, b in tri[:3]]
        # Constrained triangles can arrive clockwise. Keep sand facing up.
        a,b,c=pts
        if (b[0]-a[0])*(c[1]-a[1]) < (b[1]-a[1])*(c[0]-a[0]):
            b,c=c,b
        f.tri(a,b,c,"e9cf9f")
    sh.prepare(path)
    for _ in range(12400):
        a, b = rng.uniform(x, u), rng.uniform(y, v)
        if not sh.intersects_xy(path, a, b):
            continue
        r = rng.uniform(.014, .056)
        grain = f.sub(a, b, ground(a, b)+.029, rng.random()*tau)
        grain.q((-r, 0, 0), (0, -.57*r, 0), (r*.76, 0, .002), (r*.28, r*.71, 0),
                rng.choice(("fff4da", "deae80", "fce1b4", "ebb28d", "fbebce")))
    # Edge shells face the lane. Leave both circular landings uninterrupted.
    for sign in [-1, 1]:
        distance = 3.6
        while distance < spine.length:
            pt = spine.interpolate(distance)
            ahead = spine.interpolate(distance+.32)
            a = atan2(ahead.y-pt.y, ahead.x-pt.x)
            distance += rng.uniform(1.32, 2.12)
            def border(offset):
                x = pt.x-sign*offset*sin(a)
                y = pt.y+sign*offset*cos(a)
                return Frame(x, y, ground(x, y)-.029, a if sign > 0 else a+pi, "ShellBorder")
            edge = border(1.82)
            if sh.intersects_xy(path, edge.x, edge.y):
                continue
            fan(edge.sub(0, 0, 0, rng.uniform(-.24, .24)), rng.uniform(.26, .48),
                rng.choice(SHELLS), rng.uniform(.21, .54), 18)
            if sin(.53*distance+sign) > -.24:
                for _ in range(rng.choice((1, 2, 3))):
                    patch = border(rng.uniform(2.16, 2.72)).sub(rng.uniform(-.86, .86), 0)
                    if not sh.intersects_xy(path, patch.x, patch.y):
                        flowers(patch, rng)


def strand(frame, length, rng):
    frame.rod((0, 0, 0), (0, 0, -length), .008, CORD, n=4)
    for j in range(4):
        z = -length*(j+1)/4
        if j == 1:
            frame.rod((0, 0, z-.048), (0, 0, z+.048), .036, "75b7ad", .027, 6)
        else:
            drop = frame.sub(0, 0, z, rng.uniform(-.81, .81))
            fan(drop, rng.uniform(.112, .161), rng.choice(SHELLS), pi-.18, 10)


def crook(frame, index, rng):
    frame.rod((0, 0, -.08), (0, 0, 3.56), .092, WOOD, .061, 10, True)
    frame.rod((0, 0, 0), (0, 0, .29), .134, DARK, .106, 8)
    for h in (.27, 3.39, 3.52):
        frame.rod((0, 0, h-.034), (0, 0, h+.034), .113 if h < 1 else .091, BRASS)
    # A bent wood arm over the path, lantern above its foot.
    frame.sub(0, 0, key="ChimeLamps").rod((0, 0, 3.54), (0, 0, 3.736), .112, "ffdf87", .14, 10)
    frame.rod((0, 0, 3.735), (0, 0, 3.75), .164, DARK, .087, 10)
    def arm(x):
        return (x, 0, 3.26+.32*sin(x*2.47))
    for i in range(10):
        frame.rod(arm(i*.122), arm((i+1)*.122), .049-i*.0018, DARK, n=6)
    for j in range(4):
        strand(frame.sub(*arm(.51+.21*j), key=f"Breeze{index}"), (.54, .77, .92, .64)[j], rng)


def pavilion(base, rng):
    deck = base.sub(0, 0, .20)
    # Low continuous apron's collision is a ramp, with no vertical step.
    for i in range(64):
        a, b = i*tau/64, (i+1)*tau/64
        deck.q(polar(4.24, a, -.189), polar(4.24, b, -.189),
               polar(3.70, b, 0), polar(3.70, a, 0), "cba66f", True)
        deck.tri((0, 0, -.009), polar(3.70, a, -.009), polar(3.70, b, -.009), DARK, True)
    for i in range(40):
        y, v = -.0925*40+.185*i+.003, -.0925*40+.185*(i+1)-.003
        w, d = sqrt(3.7**2-y*y), sqrt(3.7**2-v*v)
        deck.q((-w, y, 0), (w, y, 0), (d, v, 0), (-d, v, 0), shade(BOARD, rng.uniform(.91, 1.06)))
    for i in range(8):
        a = i*pi/4
        p = deck.sub(0, 0, 0, a)
        p.rod((3.1, 0, -.01), (3.1, 0, 3.69), .152, WOOD, .126, 12, True)
        for h, r in [(.05, .184), (.21, .174), (2.97, .153), (3.12, .162)]:
            p.rod((3.10, 0, h), (3.10, 0, h+.065), r, DARK if h in (.05, 3.12) else BRASS, n=10)
        p.rod((4.28, 0, 3.02), (0, 0, 5.46), .083, WOOD, n=7)
        s = deck.sub(0, 0, 0, a+pi/8)
        s.b(2.865, 0, 3.32, .19, 2.43, .22, DARK)
        for sign in [-1, 1]:
            s.rod((2.865, 1.16*sign, 2.74), (2.865, .64*sign, 3.26), .067, WOOD)
        # Alternating bays are seats or open passages.
        if i%2 == 0:
            for y in (-.79, .79):
                s.b(2.85, y, .208, .46, .143, .416, WOOD, True)
            s.b(2.85, 0, .302, .12, 2.02, .18, DARK)
            for j in range(3):
                s.b(2.657+j*.191, 0, .431, .183, 2.09, .089, shade(BOARD, 1+j*.034), True)
    # Suspended concentric wooden hoops, strings long and short in a wave.
    for radius, n, h in [(3.42, 56, 3.26), (1.77, 28, 3.39)]:
        for j in range(n):
            a, b = tau*j/n, tau*(j+1)/n
            deck.rod(polar(radius, a, h), polar(radius, b, h), .038, DARK, n=5)
            strand(deck.sub(*polar(radius, a, h), a+pi/2, "Breeze"),
                   .69+.124*sin(4*a)+rng.uniform(-.11, .1), rng)
        for j in range(8):
            a = tau*j/8
            deck.rod(polar(radius, a, h), polar(radius, a, 5.46-.57*radius), .026, BRASS, n=5)
    roof = deck.sub(0, 0, key="Thatch_square")
    # Concave profile with a lined underside, thick rolled eave and loose tips.
    profile = [(.08, 5.51), (1.65, 4.25), (3.12, 3.60), (4.36, 3.02),
               (4.40, 3.24), (4.28, 3.34), (2.68, 4.12), (1.24, 5.03), (.13, 5.91)]
    for j in range(96):
        a, b = tau*j/96, tau*(j+1)/96
        tint = rng.uniform(.953, 1.046)
        for k, ((r, z), (s, v)) in enumerate(zip(profile, profile[1:])):
            col = "b1874a" if k < 3 else "dcb464"
            roof.q(polar(r, a, z), polar(r, b, z), polar(s, b, v), polar(s, a, v), shade(col, tint))
        for _ in range(3):
            u = rng.uniform(a, b)
            roof.tri(polar(4.36, u-.006, 3.285), polar(4.42, u, rng.uniform(2.913, 3.094)),
                     polar(4.36, u+.006, 3.285), shade("cfa55a", rng.uniform(.87, 1.13)))
    deck.rod((0, 0, 5.34), (0, 0, 6.22), .154, DARK, .061, 10)
    for i in range(4):
        fan(deck.sub(0, 0, 6.18, pi*i/2), .60, SHELLS[i], .42, 22)


def swing(frame):
    for sign in (-1, 1):
        x = sign*1.71
        for y in [-1.09, 1.09]:
            frame.rod((x, y, -.106), (x, 0, 2.53), .092, WOOD, .076, 8, True)
        frame.rod((x, -.59, 1.16), (x, .59, 1.16), .05, BOARD)
        frame.rod((x, 0, 2.07), (x*.74, 0, 2.51), .046, BOARD)
        seat = frame.sub(sign*.79, 0)
        for u in (-.31, .31):
            seat.rod((u, 0, 2.35), (u, 0, 2.53), .041, DARK)
            for v in (-.102, .102):
                seat.rod((u, v, .48), (u, 0, 2.36), .019, "d6b97c", n=5)
                seat.rod((u, v, .443), (u, v, .478), .038, CORD)
        seat.b(0, 0, .49, .79, .31, .084, "419090" if sign > 0 else "dd7044", True)
    frame.rod((-1.8, 0, 2.51), (1.8, 0, 2.51), .09, BOARD, n=10)


def sandbox(frame):
    frame.rod((0, 0, -.07), (0, 0, .092), 2.47, "f2d49c", n=40)
    for j in range(40):
        a, b = j*tau/40, (j+1)*tau/40
        frame.rod(polar(2.43, a, .11), polar(2.43, b, .11), .12, BOARD if j%3 else WOOD, n=9)
    for x, y, r in [(-.74, -.55, .62), (-.22, -.28, .32), (.48, .51, .39)]:
        frame.ball(x, y, .089, r, "efbe7d", .82, .65, 9)
    p = frame.sub(.86, -.87, .092, .39)
    p.rod((0, 0, 0), (0, 0, .26), .112, "d66041", .156, 12)
    p.rod((0, 0, .26), (0, 0, .266), .136, "983d29", n=12)
    p.rod((.31, .04, .02), (.69, .09, .02), .024, "539897")
    p.b(.68, .09, .034, .17, .134, .039, "488984")


def rack(frame, rng):
    for x in [-1.16, 1.16]:
        for y in [-.52, .52]:
            frame.b(x, y, .25, .094, .094, .83, DARK, True)
        frame.b(x, 0, .55, .1, 1.28, .09, WOOD)
    for j in range(10):
        frame.b(0, (j-4.5)*.12, .612, 2.52, .112, .047, shade(BOARD, rng.uniform(.9, 1.1)))
    for s in [-1, 1]:
        frame.b(0, .625*s, .652, 2.60, .05, .096, WOOD)
        frame.b(1.275*s, 0, .652, .05, 1.2, .096, WOOD)
    for i in range(12):
        for j in range(6):
            if rng.random() < .24:
                continue
            p = frame.sub((i-5.5)*.194+rng.uniform(-.02, .02),
                          (j-2.5)*.166+rng.uniform(-.02, .02), .653, rng.uniform(0, tau))
            fan(p, rng.uniform(.061, .108), rng.choice(SHELLS), pi/2-.23)


def awning(frame):
    for x in [-4.105, 0, 4.105]:
        for s in [-1, 1]:
            frame.rod((x, 2.11*s, -.204), (x, 2.11*s, 3.1), .069, WOOD, .052, 8, True)
            frame.rod((x, 2.11*s, 2.89), (x, 2.11*s, 3.01), .07, CORD)
    for s in [-1, 1]:
        frame.rod((-4.2, 2.16*s, 3.0), (4.2, 2.16*s, 3.0), .049, WOOD)
    # Stitched canvas bows between the two rails with a scalloped valance.
    for i in range(13):
        color = "cc503a" if i%2 == 0 else "fff1d3"
        x, u = i*8.4/13-4.2, (i+1)*8.4/13-4.2
        def row(y):
            z = 2.56+.49*(y/2.2)**2
            return [(x, y, z), ((x+u)*.5, y, z+.033), (u, y, z)]
        for j in range(12):
            a, b = row((j-6)*4.4/12), row((j-5)*4.4/12)
            for k in (0, 1):
                frame.q(a[k], a[k+1], b[k+1], b[k], color)
        for sign in (-1, 1):
            points = row(sign*2.2)
            for a, b in zip(points, points[1:]):
                frame.q(a, b, (b[0], b[1], 2.89-2*(b[2]-3.05)),
                        (a[0], a[1], 2.89-2*(a[2]-3.05)), color)


def supper(frame):
    for s in [-1, 1]:
        for y in (-.42, .42):
            frame.b(s*1.43, y, .297, .132, .128, .894, WOOD, True)
        frame.b(s*1.43, 0, .68, .136, 1.08, .108, DARK)
        for x in (-1.28, 1.28):
            frame.b(x, s*.97, .16, .166, .34, .49, WOOD, True)
        frame.b(0, s*.97, .44, 3.43, .373, .088, BOARD, True)
        for x in (-1.22, -.41, .41, 1.22):
            frame.rod((x, s*.324, .805), (x, s*.324, .835), .113, "fff0ce", .15, 13)
            frame.rod((x+.218, s*.217, .805), (x+.218, s*.217, .917), .048, "639591", .059, 8)
    for j in range(5):
        frame.b(0, (j-2)*.222, .765, 3.6, .212, .08, shade(BOARD, .918+j*.032), True)
    frame.rod((0, 0, .806), (0, 0, .927), .117, "ce8550", .215, 12)
    for j in range(5):
        frame.ball(*polar(.124, tau*j/5, .951), .079, "e9a438" if j%2 else "d76236")


def build(ground, build_pavilion=pavilion):
    rng = Random(2168)
    path = sh.Polygon(PLAN["path"])
    spine = sh.LineString(PLAN["centerline"])
    path_surface(ground, path, spine, rng)
    exclusion = [path.buffer(.19)]

    def site(xy, a=0, size=None):
        frame = Frame(*xy, ground(*xy), a, "VillageGreen")
        if size:
            w, d = size
            exclusion.append(sh.Polygon([frame.at(w*s/2, d*t/2)[:2]
                                         for s, t in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]))
        return frame

    build_pavilion(site(PLAN["pavilion"]), rng)
    for index, (x, y) in enumerate(PLAN["poles"]):
        foot = sh.Point(x, y)
        near = spine.interpolate(spine.project(foot))
        crook(site((x, y), atan2(near.y-y, near.x-x)), index, rng)
        exclusion.append(foot.buffer(.24))
    sandbox(site(PLAN["sandbox"]))
    exclusion.append(sh.Point(PLAN["sandbox"]).buffer(2.73))
    swing(site(PLAN["swing"], size=(3.96, 3.15)))
    for center in PLAN["racks"]:
        rack(site(center, PLAN["angle"], (2.83, 1.51)), rng)
    awning(site(PLAN["canopy"], PLAN["angle"], (8.68, 4.64)))
    for center in PLAN["tables"]:
        supper(site(center, PLAN["angle"]))
    return sh.union_all(exclusion)

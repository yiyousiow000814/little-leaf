"""V14 walk mesh, except the forty bridges which have their own suspension geometry."""
from pathlib import Path
import csv

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree

from bough_mesh import Pages, source


REPORT = Path('docs/design/godot3d/homes/paths15')
UP = np.array([0., 0., 1.])
TRI = np.array([[0, 1, 2], [0, 2, 3]])


def stations(r, changes):
    s = np.array(r['段'], float)
    q = np.array(r['中线'])
    if q[-1, 0] > s[-1, 1] + .1:
        # The circular deck has a flat [0,1] height sample, not a 1 m perimeter.
        assert np.all(q[0, 1:] == q[-1, 1:]) and len(s) == 1
        s[0, 1] = q[-1, 0]
        s[:, 2:4] -= .04
    lengths = s[:, 1]-s[:, 0]
    flights = s[:, 4] > 0
    middle = np.r_[False, flights[:-1]] & np.r_[flights[1:], False] & ~flights
    if flights.any():
        assert s[:, 4].max() <= 12
        assert np.allclose(lengths[flights], s[flights, 4]*.3)
        assert np.all(abs(s[:, 3]-s[:, 2])[flights] <= s[flights, 4]*.17+1e-7)
    # Recover missing flat length from nearby spare flat sections only.
    short = np.flatnonzero(middle & (lengths < 1.1999))
    for j in short:
        need = 1.2-lengths[j]
        for k in np.argsort(abs(np.arange(len(s))-j), kind='stable'):
            if flights[k] or s[k, 2] != s[k, 3]:
                continue
            use = min(need, max(lengths[k]-(1.2 if middle[k] else .3), 0))
            lengths[k] -= use
            lengths[j] += use
            need -= use
            if need < 1e-7:
                break
        assert need < 1e-7
    if len(short):
        old = s.copy()
        s[:, 1] = np.cumsum(lengths)
        s[1:, 0] = s[:-1, 1]
        assert abs(s[-1, 1]-old[-1, 1]) < 1e-6
        for j in short:
            xy = [np.interp(s[j, :2].mean(), q[:, 0], c) for c in q.T[1:3]]
            changes.append([r['名'], *np.round([*old[j, :2], *s[j, :2], *xy, s[j, 2]], 3)])
    return s


def unit(a):
    return a/np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-8)


def sample(s, x, table):
    return np.column_stack([np.interp(s, x, v) for v in table.T])


class Route:
    def __init__(self, r, centre, changes):
        self.kind = r['类']
        self.seg = stations(r, changes)
        q = np.array(r['中线'])
        self.x, self.xy = q[:, 0], q[:, 1:3]
        self.length = self.seg[-1, 1]
        # One flat turn doubles back to its own centre within five centimetres.
        # Fair only that tiny loop, keeping both ends of the landing fixed.
        if self.kind == '主路':
            for i in np.flatnonzero(np.linalg.norm(self.xy[2:]-self.xy[:-2], axis=1) < .08):
                self.xy[i:i+3] = np.linspace(self.xy[i-1], self.xy[i+3], 5)[1:4]
        self.ring = np.all(q[0, 1:] == q[-1, 1:])
        if self.ring:
            from bough_rings import clear_ring
            self.xy = clear_ring(r, self.xy)
            delta = np.roll(self.xy[:-1], -1, axis=0)-np.roll(self.xy[:-1], 1, axis=0)
            tangent = unit(np.vstack((delta, delta[:1])))
            centre = self.xy[:-1].mean(axis=0)
        else:
            segments = unit(np.diff(self.xy, axis=0))
            tangent = unit(np.vstack((segments[0], segments[:-1]+segments[1:], segments[-1])))
            smooth = unit(gaussian_filter1d(tangent, 1.6, axis=0, mode='nearest'))
            # Keep the cross sections transverse at abrupt switchbacks.
            good = np.sum(np.vstack((segments[:1], segments))*smooth, axis=1) > .5
            good &= np.sum(np.vstack((segments, segments[-1:]))*smooth, axis=1) > .5
            tangent[good] = smooth[good]
        n = tangent[:, ::-1]*[-1, 1]
        self.outer = 0 if np.mean((self.xy-centre)*n) > 0 else 1
        self.edges = [self.xy+n*(r['宽']/2), self.xy-n*(r['宽']/2)]
        # Deck widths grow out from the helical centreline, not symmetrically.
        if self.kind == '台':
            offset = np.array(r['外边'])[:, :2]-self.xy
            out = unit(offset)
            span = np.linalg.norm(offset, axis=1, keepdims=True)+.4
            self.edges[self.outer] = self.xy+out*span
            self.edges[1-self.outer] = self.xy-out*(np.minimum(2., span)+.3)
        # On the inside of a hairpin a simple offset can fold back through
        # itself. Limit its reach just short of the adjacent section's apex.
        for j, edge in enumerate(self.edges):
            d = unit(edge-self.xy)
            a, b = d[:-1], d[1:]
            step = np.diff(self.xy, axis=0)
            cross = lambda v,w: v[:, 0]*w[:, 1]-v[:, 1]*w[:, 0]
            turn = cross(a, b)*(1-2*j)
            bound = np.linalg.norm(edge-self.xy, axis=1)
            k = turn > .0001
            for off, n0 in [(0,b),(1,a)]:
                indices = np.flatnonzero(k)+off
                limit = .95*abs(cross(step[k], n0[k]))/turn[k]
                bound[indices] = np.minimum(bound[indices], limit)
            self.edges[j] = self.xy+d*bound[:, None]
        if self.ring:
            self.edges[1-self.outer] = np.broadcast_to(centre, self.xy.shape)
            from bough_rings import dock_edge
            self.edges[self.outer] = dock_edge(r, self.edges[self.outer])
        self.zs = np.r_[self.seg[0, 2], self.seg[:, 3]]
        self.us = np.r_[0, self.seg[:, 1]]

    def level(self, u):
        return np.interp(u, self.us, self.zs)

    def sides(self, u):
        return [sample(u, self.x, e) for e in self.edges]

    def footprint(self):
        u = np.linspace(0, self.length, int(self.length/.42)+2)
        a, b = self.sides(u)
        # For round porches keep the ring and the house centre clear.
        if self.ring:
            a, b = self.edges_on_ring(u)
        width = np.linalg.norm(b-a, axis=1)
        n = int(width.max()/1.6)+1
        return np.vstack([np.c_[a+(b-a)*f, self.level(u), width/(2*n)+.21]
                          for f in (np.arange(n)+.5)/n])

    def edges_on_ring(self, u):
        a = sample(u, self.x, self.xy)
        b = self.sides(u)[self.outer]
        return 2*a-b, b


def quads(p, a, b, c, d, color, solid=True):
    if not len(a):
        return
    faces = np.arange(len(a))[:, None, None]*4+TRI
    verts = np.stack((a, b, c, d), axis=1)
    color = np.broadcast_to(color, verts.shape)
    p.add(verts, faces, color.reshape(-1, 3), solid=solid)


def deck(p, route):
    lengths = route.seg[:, 1]-route.seg[:, 0]
    steps = route.seg[:, 4].astype(int)
    # Keep the exact perimeter stations of the elliptical decks.
    if route.ring:
        u = route.x
        stairs = np.zeros(len(u)-1, bool)
    else:
        samples = np.where(steps, steps, np.ceil(lengths/1.28)).astype(int)
        u = np.r_[0., np.cumsum(np.repeat(lengths/samples, samples))]
        stairs = np.repeat(steps > 0, samples)
    z = route.level(u)
    if not route.ring:
        # Preserve offset break points where the path changes heading sharply.
        v = unit(np.diff(route.xy, axis=0))
        folds = route.x[1:-1][np.sum(v[1:]*v[:-1],axis=1) < .989]
        before = u.copy()
        u = np.unique(np.round(np.r_[u, folds], 6))
        z = route.level(u)
        flight = np.flatnonzero(stairs)
        end = np.searchsorted(u, np.round(before[flight+1], 6))
        start = np.searchsorted(u, np.round(before[flight], 6))
        for i,j in zip(start[end-start > 1],end[end-start > 1]):
            z[i+1:j] = z[j]
        stairs = np.zeros(len(u)-1, bool)
        stairs[start] = True
    l, r = route.sides(u)
    if not route.ring:
        # A small bearing lip keeps the end seam on top of a solid surface.
        for face in (l, r):
            face[[0,-1]] += .027*unit(face[[0,-1]]-face[[1,-2]])
    left, right = np.c_[l, z], np.c_[r, z]
    a, b = left[:-1].copy(), right[:-1].copy()
    # Each stair starts with a vertical face; ramps retain their graded surface.
    a[stairs, 2] = b[stairs, 2] = z[1:][stairs]
    shade = (.96 + np.sin(1.98*u[:-1])*.035 - .097*(np.arange(len(a)) % 2)*stairs)
    honey = [191, 157, 104] if route.kind in ('台', '主路') else [211, 182, 134]
    color = shade[:, None, None]*np.array(honey)*np.array([1.06, 1.07, .92, .9])[None, :, None]
    quads(p, a, b, right[1:], left[1:], color)
    quads(p, left[:-1][stairs], right[:-1][stairs], b[stairs], a[stairs],
          [[101, 76, 49], [104, 79, 52], [142, 105, 69], [137, 101, 64]])
    depth = {'树根':.9, '主路':.7, '台':1.}.get(route.kind, .34)
    il, ir = left-UP*depth, right-UP*depth
    # Only top faces and risers are walkable. Facets on the fascia/underside are visual.
    strip = [[146, 105, 66], [132, 95, 57], [87, 60, 46], [94, 66, 47]]
    quads(p, a, left[1:], il[1:], il[:-1], strip, False)
    quads(p, right[1:], b, ir[:-1], ir[1:], strip, False)
    quads(p, ir[:-1], il[:-1], il[1:], ir[1:], [98, 70, 47], False)
    if not route.ring:
        quads(p, np.stack((right[0], left[-1])), np.stack((left[0], right[-1])),
              np.stack((il[0], ir[-1])), np.stack((ir[0], il[-1])), strip, False)
    return len(a)


class Crossings:
    """Clip the handrails at other thoroughfares, doors and bridge landings."""
    def __init__(self, routes, homes):
        # Include the walking corridor at each route crossing and on
        # narrow bends. A circular porch can skirt a branch at an angle,
        # so clipping against the end points alone leaves a bar in midair.
        corridor = []
        for r in routes:
            u = np.linspace(0, r.length, int(np.ceil(r.length/.15))+1)
            corridor.append(np.c_[sample(u, r.x, r.xy), r.level(u)])
        self.walk = cKDTree(np.vstack(corridor)*[1., 1., .22])
        footprints = [r.footprint() for r in routes]
        for key, radius in [('门前的点', 1.22), ('桥接到', 1.27)]:
            footprints.append(np.array([[*h[key], radius] for h in homes if key in h]))
        # A marked gathering point can sit metres away from the true threshold.
        # Keep the passage between the two clear of adjacent path handrails.
        for group in ['住家', '公共屋子', '店']:
            for h in source('屋子/房子/'+group+'.json'):
                door=next(d for d in h['里面'][0]['门'] if d['种']=='大门')
                site=h['位置']
                local=np.linspace(door['中'],h['外观']['门前']['门前的点'],13)
                xy=local@np.array([site['往右'],site['往屋里']])+site['门面正中']
                footprints.append(np.array([[*p,site['一楼地板海拔'],.68] for p in xy]))
        self.owner = np.repeat(np.arange(len(footprints)), list(map(len, footprints)))
        f = np.vstack(footprints)
        self.radius = f[:, 3]
        self.tree = cKDTree(f[:, :3]*[1., 1., 1.8])

    def free(self, i, pts):
        d, j = self.tree.query(pts*[1., 1., 1.8], k=24)
        return ~np.any((self.owner[j] != i) & (d < self.radius[j]), axis=1)


def rails(p, route, crossings, owner, side):
    # Sample more often than the post spacing to locate the edge of each gap.
    u = np.linspace(0, route.length, int(route.length/.24)+2)
    xy = route.sides(u)[side]
    xy += unit(sample(u, route.x, route.xy)-xy)*.058
    free = crossings.free(owner, np.c_[xy, route.level(u)])
    # Open the rail before a landing or another path. Account for the
    # height of the top rail relative to the walker's centre.
    probe = np.c_[xy, (route.level(u)+.07)*.22]
    free &= crossings.walk.query(probe)[0] > .325
    gaps = np.flatnonzero(np.diff(np.r_[False, free, False])).reshape(-1, 2)
    total = 0.
    for start, end in gaps:
        x, y = u[start], u[end-1]
        if y-x < .82:
            continue
        total += y-x
        # The top edge follows the stair grade, with an elbow at each transition.
        corners = route.us[(route.us > x+.12) & (route.us < y-.12)]
        if route.ring:
            corners = route.x[(route.x > x+.12) & (route.x < y-.12)]
        pins = np.r_[x, corners, y]
        n = np.ceil(np.diff(pins)/2.25).astype(int)
        v = np.r_[x, x+np.cumsum(np.repeat(np.diff(pins)/n, n))]
        # Keep the exposed side of abrupt hairpins from cutting diagonally
        # across the stairs.
        direction = unit(np.diff(route.xy, axis=0))
        bends = route.x[1:-1][np.sum(direction[1:]*direction[:-1], axis=1) < .94]
        v = np.unique(np.round(np.r_[v, bends[(bends > x+.05) & (bends < y-.05)]], 5))
        pos = sample(v, u, xy)
        z = np.interp(v, u, gaussian_filter1d(route.level(u), 1.75, mode='nearest'))
        mid = np.c_[pos, z+1.03]
        lateral = unit(np.gradient(pos, axis=0)[:, ::-1]*[-1, 1])
        across = np.c_[lateral, np.zeros(len(mid))]*.061
        tube = np.stack((mid+across, mid+UP*.07, mid-across, mid-UP*.07), axis=1)
        axis = np.arange(4)
        adj = (axis+1) % 4
        faces = np.stack((axis, adj, adj+4, axis+4), axis=1)[:, TRI]
        faces = faces+np.arange(len(mid)-1)[:, None, None, None]*4
        caps = np.stack((TRI[:, ::-1], TRI+4*(len(mid)-1)))
        oak = np.array([[112, 128, 66], [159, 171, 86], [105, 129, 63], [77, 85, 49]])
        p.add(tube, np.vstack((faces.reshape(-1, 3), caps.reshape(-1, 3))),
              np.tile(oak, (len(mid), 1)), solid=True)
        # Uprights overlap the stair fascia to avoid daylight under the foot.
        k = np.unique(np.round(np.linspace(0, len(v)-1, int(np.ceil((y-x)/2.95))+1)).astype(int))
        a = np.c_[pos[k], route.level(v[k])-.19]
        ring = np.array([[.066, 0., 0.], [0., .066, 0.], [-.066, 0., 0.], [0., -.066, 0.]])
        rods = np.concatenate((a[:, None]+ring, mid[k, None]+ring*.78), axis=1)
        bark = np.array([[89, 66, 41], [136, 91, 58], [133, 94, 55], [91, 67, 43]])
        post = np.stack((axis, adj, adj+4, axis+4), axis=1)[:, TRI]
        p.add(rods, post+np.arange(len(k))[:, None, None, None]*8,
              np.tile(np.vstack((bark*.88, bark*1.13)), (len(k), 1)), solid=False)
    return total



def profiles(runs):
    """Resolve shared landings by moving whole flights, not lowering individual treads."""
    def slide(i, start, delta):
        s = runs[i]['段']
        k = next(k for k,v in enumerate(s) if v[0] == start)
        assert s[k][4] and not s[k-1][4] and not s[k+1][4]
        s[k-1][1] = s[k][0] = round(s[k][0]+delta, 2)
        s[k+1][0] = s[k][1] = round(s[k][1]+delta, 2)

    # The crossing must be on a landing, not above a partial flight.
    slide(22, 6.56, 2.9)
    slide(24, 65.62, -2.7)
    slide(31, 56.15, -2.2)
    slide(51, 121.79, -2.25)
    slide(65, 22.3, 3.35)
    slide(88, 15.6, -2.5)
    slide(65, 81.98, 1.36)
    slide(67, 355.88, -4.28)
    slide(73, 187.07, -2.16)
    slide(196, 2.48, -1.98)
    slide(67, 365.19, -4.9)
    slide(81, 3.09, .38)
    slide(148,145.28,7.15)
    slide(82,20.41,.66)
    slide(83,15.92,2.30)
    slide(83,20.43,1.5)
    switch = runs[82]['段']
    k = next(k for k,v in enumerate(switch) if v[0]==15.61)
    switch[k-1:k+2] = [
        [13.51,15.04,153.095,153.095,0],
        [15.04,15.64,153.095,152.755,2],
        [15.64,17.98,152.755,152.755,0],
        [17.98,19.78,152.755,151.739,6],
        [19.78,21.07,151.739,151.739,0]]
    slide(73,35.56,1.21)
    slide(343, 712.63, 1.07)

    slide(88, .8, 1.65)
    slide(93, 18.31, .56)
    slide(94, 3.01, .89)
    # The side branches meet the staircases part-way down. Give each
    # junction a landing at the branch entrance altitude.
    for i, start, left, right, level, steps in [
        (81, 3.47, 4.20, 5.80, 160.77, 5),
        (344, 453.42, 453.35, 455.35, 720.904, 3),
        (344, 634.36, 634.15, 636.15, 703.002, 2),
    ]:
        s = runs[i]['段']
        k = next(j for j,v in enumerate(s) if v[0] == start)
        _, _, z0, z1, count = s[k]
        remain = count-steps
        a, b = round(left-.30*steps, 2), round(right+.30*remain, 2)
        s[k-1][1], s[k+1][0] = a, b
        s[k:k+1] = [[a, left, z0, level, steps], [left, right, level, level, 0],
                    [right, b, level, z1, remain]]
    for start, offset in [(182.62,-.40), (186.83,-.95), (190.74,-1.25), (194.65,-1.55)]:
        slide(96, start, offset)
    slide(363, 1.80, -.60)
    # Reapportion the descent at the three houses where stairs cross
    # their own entrance. Keep over two metres of headroom underneath.
    for i,start,last,mid,k1,k2,end1,end2 in [
        (177, 9.9, 16.52, 539.045, 4, 12, 11.10, 20.50),
        (190, 17.84, 24.06, 540.29, 4, 12, 19.04, 26.35),
        (281, 12.94, 19.82, 573.501, 6, 12, 14.74, 23.9),
    ]:
        s = runs[i]['段']
        k = next(k for k,v in enumerate(s) if v[0] == start)
        assert s[k+2][1] == last
        high, low = s[k][2], s[k+2][3]
        s[k:k+3] = [[start, end1, high, mid, k1],
                    [end1, end2-.3*k2, mid, mid, 0],
                    [end2-.3*k2, end2, mid, low, k2]]
        s[k+3][0] = end2
        if i == 190:
            s[k+3:] = [[end2,28.79,low,538.121,0],[28.79,31.6,538.121,538.121,0]]
        else:
            s[k+3][1] = s[k+4][0] = end2+1.2
            s[k+4][1] = s[k+5][0] = end2+1.2+s[k+4][4]*.3

    # Carry the root crossing over to the same level as its third exit
    # (route 97). Both the preceding and following flights rejoin old grade.
    runs[82]['段'][-6:] = [
        [502.78,506.08,144.385,146.251,11],
        [506.08,507.28,146.251,146.251,0],
        [507.28,510.88,146.251,148.286,12],
        [510.88,513.98,148.286,148.286,0],
        [513.98,514.88,148.286,148.795,3],
        [514.88,517.48,148.795,148.795,0]]
    runs[82]['段'][-7][1] = 502.78
    slide(289, 2.90, 2.45)
    slide(67, 475.59, 1.65)
    slide(67, 524.07, -2.95)
    slide(26, 56.81, 1.1)
    slide(19, 31.77, 1.8)
    slide(294, 1.97, .85)
    slide(177, 1.23, .83)
    for start, offset in [(35.14,1.18),(38.93,1.0),(42.70,.84),
                          (46.83,2.95),(50.96,2.73),(54.79,2.51),(60.19,1.02)]:
        slide(63,start,offset)
    for start, offset in [(1.2,2.50),(5.5,1.82),(9.78,1.46),(13.76,1.10),(17.84,.94)]:
        slide(190,start,offset)
    slide(15, 103.9, -5.3)
    branch = runs[343]['段']
    for start, revised in [
        (1030.99, [[1030.99,1032.26,746.135,746.135,0],[1032.26,1032.86,746.135,745.795,2],
                    [1032.86,1034.16,745.795,745.795,0],[1034.16,1035.96,745.795,744.776,6],
                    [1035.96,1037.29,744.776,744.776,0]]),
        (101.12, [[101.12,102.62,758.274,759.123,5],
                 [102.62,103.97,759.123,759.123,0],
                 [103.97,107.27,759.123,760.992,11],
                 [107.27,108.92,760.992,760.992,0]]),
        (899.87, [[899.87,903.45,788.275,788.275,0],
                 [903.45,904.05,788.275,787.936,2],
                 [904.05,905.93,787.936,787.936,0],
                 [905.93,907.73,787.936,786.916,6],
                 [907.73,910.37,786.916,786.916,0]])]:
        k = next(j for j,v in enumerate(branch) if v[0]==start)
        m = next(j for j,v in enumerate(branch) if v[1]==revised[-1][1])
        branch[k:m+1] = revised


def local_paths(data):
    """Keep junction anchors. Fan diverging flights apart where the upper
    stair would pass through the lower one below head height."""
    from copy import deepcopy
    runs = deepcopy(data['走法'])
    q = [np.array(r['中线']) for r in runs]
    # Replace the initial up/down staircase pair under the 1113 balcony
    # with a single 4.82 % grade between the original resting levels.
    runs[367]['段'][:4] = [[0, 1.2, 785.557, 785.557, 0],
                          [1.2, 16.63, 785.557, 784.814, 0]]
    root = runs[14]['段']
    j = next(j for j,h in enumerate(root) if h[0]==56.88)
    assert root[j+6][1] == 73.84
    root[j:j+7] = [[56.88, 70.68, 112.954, 112.954, 0],
                   [70.68, 73.38, 112.954, 111.434, 9],
                   [73.38, 73.84, 111.434, 111.434, 0]]
    profiles(runs)
    for i in (0, 5, 6, 10, 13, 14, 15, 73, 96, 344, 363, 19, 22, 24, 26, 31, 51, 63, 65, 67, 81, 82, 83, 88, 93, 94, 148,
              177, 190, 196, 281, 289, 294, 343, 367, 493):
        s = stations(runs[i], [])
        if i == 0:
            s = root_landing(s, runs[92]['段'][-1][3])
        z = np.interp(q[i][:, 0], np.r_[0, s[:, 1]], np.r_[s[0, 2], s[:, 3]])
        mask = abs(z-q[i][:, 3]) > .01
        q[i][mask, 3] = z[mask]
    owners = np.repeat(np.arange(len(q)), list(map(len, q)))
    station, east, north, level = np.vstack(q).T
    xy = np.column_stack([east, north])
    freedom = np.concatenate([
        np.clip(np.minimum(line[:, 0], line[-1, 0]-line[:, 0])/1.2, 0, 1)
        * {'木桥':0., '门前':0., '台':.13, '接头':.38, '树根':.45, '枝路':.45}.get(r['类'], 1.)
        for r,line in zip(runs, q)])
    normal = unit(np.vstack([np.gradient(v[:, 1:3], axis=0)[:, ::-1]*[-1,1] for v in q]))
    a,b = cKDTree(xy).query_pairs(2., output_type='ndarray').T
    dz = abs(level[a]-level[b])
    ok = ((owners[a] != owners[b]) | (abs(station[a]-station[b]) > 2.25)) & (dz > .27) & (dz < 1.94)
    a,b = a[ok],b[ok]
    # Choose a consistent side through each curl. At a crossing, slides
    # parallel to a run cannot restore clearance: use its local normal.
    target = np.clip(.59+(dz[ok]-.27)*1.1, .59, 1.15)
    delta = xy[a]-xy[b]
    displacement = np.zeros(len(xy))
    for _ in range(18):
        new = delta+normal[a]*displacement[a,None]-normal[b]*displacement[b,None]
        need = np.maximum(target-np.linalg.norm(new, axis=1), 0.)
        vec = unit(new)
        pushes = np.zeros(len(xy))
        for l,r,sg in ((a,b,1),(b,a,-1)):
            forces = sg*(vec*normal[l]).sum(axis=1)*need
            pushes += np.bincount(l, weights=forces, minlength=len(xy))
        displacement += np.clip(pushes*freedom,-.24,.24)
        displacement = np.clip(gaussian_filter1d(displacement, .85)*.987, -1.25, 1.25)
        displacement[freedom==0] = 0.
    displacement[abs(displacement)<.012] = 0.
    index = 0
    for i,(line,r) in enumerate(zip(q,runs)):
        ids = slice(index,index+len(line))
        line[:,1:3] += normal[ids]*displacement[ids,None]
        index += len(line)
        if r['类']=='门前' and np.array_equal(line[0,1:3], line[-1,1:3]):
            from bough_rings import clear_ring
            line[:,1:3] = clear_ring(r, line[:,1:3])
        r['中线'] = np.round(line, 4).tolist()
    # Route 364 originally crosses 128 through its front door and rear
    # wall. Round the exposed end of the house instead, still meeting
    # the entry deck at the top of the first four stairs.
    from scipy.interpolate import PchipInterpolator
    bend = PchipInterpolator([1.2, 2.4, 3., 5.4, 7.21, 8.41, 9.61, 12.61, 16.8],
                             [0., .32, .78, 2.87, 3.97, 4.02, 3.53, 1.06, 0.])
    for p in runs[363]['中线']:
        if 1.2 < p[0] < 16.8:
            p[2] = round(float(p[2]-bend(p[0])), 4)
    # Swing the path a board's width out at the saddle of the eighth
    # root. Approach the landing beside the descending root step.
    for p in runs[96]['中线']:
        if 192.54 < p[0] < 197.96:
            p[1] = round(p[1]+.36*np.sin(np.pi*(p[0]-192.54)/5.42)**2, 4)
    branch = runs[92]['中线']
    root = np.asarray(runs[0]['中线'])[:, 1:3]
    axis = unit(root[14:15]-root[13:14])[0]
    # The last few stairboards approach the actual root landing squarely.
    for point in branch:
        d = branch[-1][0]-point[0]
        if 0 < d < 4.4:
            new = root[14]+(.38+.28*d)*axis+(1.01+d*.74)*axis[::-1]*[-1,1]
            t = min(1.,(4.4-d)/2.75)
            point[1:3] = np.round(np.asarray(point[1:3])*(1-t)+new*t,4).tolist()
    return runs


def root_landing(s, common):
    s[5:8, :] = [[7.21, 8.41, 211.139, common, 4],
                  [8.41, 9.61, common, common, 0],
                  [9.61, 12.01, common, 209.107, 8]]
    s[0, 1] -= .3
    s[1:6, :2] -= .3
    s[6, 0] -= .3
    return s


def adjustments(data, runs):
    for i,(ref, edited) in enumerate(zip(data['走法'],runs)):
        for j,(org,new) in enumerate(zip(ref['中线'],edited['中线'])):
            if org != new:
                yield [i+1,j,*org[1:],*new[1:]]


def profile_edits(data, routes):
    """Full replacements for each altered station profile. Keep the source ordering."""
    for i, (original, route) in enumerate(zip(data['走法'], routes), 1):
        if route.kind == '木桥' or np.array_equal(np.round(route.seg, 6), original['段']):
            continue
        for j, seg in enumerate(route.seg):
            yield [i, j, *np.round(seg[:4], 6), int(seg[4])]


def corrected(v):
    if not hasattr(corrected, 'points'):
        data = source('位置.json')
        corrected.points = {tuple(line[2:5]): line[5:] for line in adjustments(data, local_paths(data))}
    return corrected.points.get(tuple(v), list(v))


def junctions(routes):
    # Route 93 ends in the middle of a descending stair flight on root 1.
    # Regroup the steps on either side of that height as a true T landing.
    a, b = routes[0], routes[92]
    common = b.zs[-1]
    assert abs(a.level([8.41])[0]-common) < .005
    a.seg = root_landing(a.seg, common)
    a.us, a.zs = np.r_[0, a.seg[:, 1]], np.r_[a.seg[0, 2], a.seg[:, 3]]
    axis = unit(a.xy[14:15]-a.xy[13:14])[0]
    n = axis[::-1]*[-1, 1]
    # Tightly scribe the last boards against the main edge. The final
    # portion of the branch centreline is shared with the root tread.
    origin = a.xy[14]
    for e in b.edges:
        d = b.length-b.x
        k = d < 4.4
        t = np.clip((4.4-d[k])/2.75, 0, 1)[:, None]
        side = np.sign((e[-1]-origin)@axis)
        join = origin+.38*axis+side*.69*axis
        new = join+(1.01+d[k, None]*.74)*n + .28*d[k, None]*axis
        e[k] = e[k]*(1-t)+new*t
    center = .5*(b.edges[0]+b.edges[1])
    for e in b.edges:
        e[:-1] += b.xy[:-1]-center[:-1]

    # On the straight north landing the offset supplied for the outside
    # runs almost parallel to the stair axis. Square the corresponding
    # treads to the approach so nosings do not overlap in plan.
    q = routes[29]
    k = np.searchsorted(q.x, 124.33)
    across = unit(q.xy[k+1:k+2]-q.xy[k:k+1])[0, ::-1]*[-1, 1]
    for side, edge in enumerate(q.edges):
        edge[k:k+2] = q.xy[k:k+2]+across*(1-2*side)*.81
    # At bends and merges, cut back the uphill fascia where a lower
    # walk passes within head height. Preserve the central tread and
    # the authored floor at every station, including bridge ends.
    samples = [np.linspace(0,r.length,int(np.ceil(r.length/.24))+1) for r in routes]
    pts = np.vstack([np.c_[sample(u,r.x,r.xy),r.level(u)] for r,u in zip(routes,samples)])
    ids = np.repeat(np.arange(len(routes)), list(map(len,samples)))
    station = np.concatenate(samples)
    lookup = cKDTree(pts)
    for i, r in enumerate(routes):
        if r.ring or r.kind in ('门前', '木桥') or i == 92:
            continue
        near = lookup.query_ball_point(np.c_[r.xy, r.level(r.x)-.97], 6.5 if r.kind=='台' else 2.6)
        own = np.repeat(np.arange(len(r.x)), list(map(len, near)))
        j = np.concatenate(near).astype(int)
        dz = r.level(r.x[own])-pts[j, 2]
        mask = ((ids[j] != i) | (abs(station[j]-r.x[own]) > 2.25)) & (dz > .16) & (dz < 2.05)
        ix, delta = own[mask], pts[j[mask], :2]-r.xy[own[mask]]
        for edge in r.edges:
            offset = edge-r.xy
            direction = unit(offset)
            span = np.linalg.norm(offset, axis=1)
            proj = (direction[ix]*delta).sum(axis=1)
            dist = np.linalg.norm(delta-proj[:, None]*direction[ix], axis=1)
            front = (proj > .01) & (dist < 1.02)
            cap = span.copy()
            np.minimum.at(cap, ix[front], np.maximum(.39, proj[front]-.56))
            # Blend the shoulder of the notch into adjacent boards.
            cap[1:] = np.minimum(cap[1:], cap[:-1]+.42)
            cap[:-1] = np.minimum(cap[:-1], cap[1:]+.42)
            if i == 33:
                cap[(r.x > 58) & (r.x < 66)] = np.minimum(cap[(r.x > 58) & (r.x < 66)], 1.62)
            if i == 0:
                cap[r.x < 11.] = span[r.x < 11.]
            edge[:] = r.xy+direction*cap[:, None]


def bake():
    data = source('位置.json')
    changes = []
    runs = local_paths(data)
    routes = [Route(path, np.array(data['中心'][:2]), changes) for path in runs]
    assert len(changes) == 8
    junctions(routes)
    clear = Crossings(routes, data['屋'])
    p = Pages('paths')
    records = []
    for i, route in enumerate(routes):
        if route.kind == '木桥':
            continue
        patches = deck(p, route)
        outer = route.ring or route.kind in ('主路', '台')
        sides = [route.outer] if outer else [0, 1]
        if route.ring:
            sides = []  # Collision-bearing bridge rail follows the rim.
        length = sum(rails(p, route, clear, i, side) for side in sides)
        records.append([i, route.kind, data['走法'][i]['名'], route.length,
                        int(route.seg[:, 4].sum()), patches, round(length, 2)])
    assert len(records) == 454 and sum(r[4] for r in records) == 27896
    p.save()
    REPORT.mkdir(parents=True, exist_ok=True)
    for name, headers, rows in [
        ('revisions', '路线编号 点下标 原东 原北 原海拔 新东 新北 新海拔', adjustments(data, runs)),
        ('profiles', '路线编号 段下标 起里程 止里程 起海拔 止海拔 级数', profile_edits(data, routes)),
        ('landings', '路线 原起 原止 新起 新止 东 北 海拔', changes),
        ('paths', '走法下标 类 名 长度 台阶数 顶面分段数 扶手总长', records)
    ]:
        with (REPORT/(name+'.csv')).open('w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f, lineterminator='\n')
            writer.writerow(headers.split())
            writer.writerows(rows)


if __name__ == '__main__':
    bake()

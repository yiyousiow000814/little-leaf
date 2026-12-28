"""Oasis streets, pedestrian access and traffic paint in survey coordinates."""
from collections import Counter
from functools import lru_cache
import json

import numpy as np
import shapely as sh
from scipy.spatial import cKDTree

import streets as st
from mesh import Frame

KINDS = st.KINDS | {'zeb16'}

# Insert flat joint stones before either neighbouring surface. The source
# material polygons slightly overlap at crossings and at the ends of alleys.
PAVING = {
    '平石收边': ('Kerb', 'cbb799'),
    '巷子': ('Paving', 'd3bb99'),
    '石砖': ('Paving', 'cbb69a'),
    '柏油（公路）': ('Asphalt', 'bebcb0'),
    '柏油（大街）': ('Asphalt', 'bab5a8'),
    '柏油': ('Asphalt', 'c3bfb2'),
    '人行道石板': ('Sidewalk', 'e0cba9'),
    '步道红砖': ('Path', 'cc9876'),
}


def _objects(D):
    for row in st._read(D, '小物件'):
        p = row['properties']
        if p['kind'] in KINDS:
            yield (p['kind'], *row['geometry']['coordinates'], p['angle'], p['scale'])


@lru_cache(maxsize=1)
def _ramps(D):
    rows = []
    for kind, x, y, a, scale in _objects(D):
        if kind not in ('dropk', 'dropw', 'tactile'):
            continue
        # Drive arrows face into the lot. The warning strips run along the curb.
        if kind != 'tactile':
            a += np.pi / 2
        radius = (1.03 if kind == 'dropw' else 1.89) * scale
        rows.append((x, y, np.cos(a), np.sin(a), radius))
    data = np.asarray(rows)
    return data, cKDTree(data[:, :2])


def road_windows(D):
    """Footprints of the flush part of the pedestrian and vehicle ramps."""
    rects = []
    for x, y, c, s, w in _ramps(D)[0]:
        rects.append(sh.Polygon([(x+c*u-s*v, y+s*u+c*v)
                                 for u, v in ((-w,-1.81),(w,-1.81),(w,1.81),(-w,1.81))]))
    return sh.union_all(rects)


def walk_height(D, topo, x, y):
    """Shared by canal capstones and kerbs so every driveway stays flush."""
    ramps, tree = _ramps(D)
    x, y = np.broadcast_arrays(x, y)
    pts = np.column_stack((x.ravel(), y.ravel()))
    # Adjacent gates can share a single dropped edge. Use the lower ramp,
    # including at the bisector of two differently oriented entrances.
    ids = tree.query(pts, k=4, distance_upper_bound=4.1)[1]
    row, col = np.nonzero(ids < len(ramps))
    a, b, c, s, width = ramps[ids[row, col]].T
    dx, dy = pts[row, 0] - a, pts[row, 1] - b
    dist = np.maximum(abs(c*dx+s*dy)-width, abs(c*dy-s*dx)-1.81)
    lift = np.full(len(pts), .12)
    np.minimum.at(lift, row, .009 + .111*np.clip(dist/.68, 0, 1))
    z = topo.road(*pts.T).reshape(x.shape) + lift.reshape(x.shape)
    return float(z) if not z.ndim else z


def _areas(D, topo):
    survey = json.loads((D/'地图'/'街上的造型.json').read_bytes())
    canal = sh.union_all([sh.LineString(coords).buffer(.275, cap_style='flat')
                          for coords in survey['水渠']])
    used = sh.Polygon()
    areas = {}
    for material in PAVING:
        polys = [g.simplify(.022) for p, g in topo.paves if p['material'] == material]
        g = sh.union_all(polys).difference(used)
        if material == '人行道石板':
            road = used
            # The 81 surveyed stone crossings are supplied by oasis_water.
            g = g.difference(canal)
        areas[material] = g
        used = used.union(g)
    return areas, road, canal


class _Levels:
    def __init__(self, D, topo, road):
        self.D, self.topo = D, topo
        self.edge = cKDTree(sh.get_coordinates(road.boundary.segmentize(.18)))

    def walk(self, x, y):
        return walk_height(self.D, self.topo, x, y)


def _warning(tiles, x, y, a, scale):
    # Three courses occupy the surveyed 3.7 by 1.4 m pad. Leave an inset
    # around the kerb return and raise the ribs just 5 mm above each tile.
    f = Frame(x, y, 0, a)
    for i in range(10):
        u = (i-4.5)*.36*scale
        for j in (-1, 0, 1):
            v = j*.441
            tiles.rect(f, u, v, .35*scale, .43, st.TACT, .022)
            for du in (-.083, .083):
                tiles.rect(f, u+du*scale, v, .048, .311, 'f4cb67', .027)


def _street_ink(ink, tri, colour):
    """Feed mapped polygons through the same grade refinement as paint."""
    points = np.full((len(tri), 3, 3), .014)
    points[:,:,:2] = tri
    ink.tris.extend(points)
    ink.colors.extend([st.rgb(colour)] * len(points))


def _clip_outer_grate(ink, bounds):
    # A grate is centred on the northern map boundary. Cut its bars and
    # recess at the tile seam instead of extending them beyond the road.
    tile = sh.box(*bounds)
    for idx in range(len(ink.tris) - 1, -1, -1):
        pts = np.asarray(ink.tris[idx])
        if sh.covers(tile, sh.Polygon(pts[:,:2])):
            continue
        part = sh.Polygon(pts[:,:2]).intersection(tile)
        ink.tris.pop(idx)
        colour = ink.colors.pop(idx)
        for face in st._triangles(part, .81):
            ink.tris.append(np.column_stack((face, pts[:,2])))
            ink.colors.append(colour)


def _paint(D, topo, road, walk, sidewalk, crown, objects, counts):
    marks, tiles, grates, lots, walk_grates = (st._Marks() for _ in range(5))
    parking, guides = [], []
    mask = sh.STRtree([g for p,g in topo.paves])
    for row in st._read(D, '地块'):
        kind = row['properties']['kind']
        if kind == 'tact':
            # The ground pass supplies only the part outside the street masks.
            guides.append(sh.geometry.shape(row['geometry']).buffer(0))
        elif kind in ('sandp', 'parking') or kind.startswith('dv'):
            poly = sh.geometry.shape(row['geometry'])
            if not poly.is_valid:
                poly = poly.buffer(0)
            for i in mask.query(poly):
                paved = topo.paves[i][1]
                if poly.intersects(paved):
                    poly = poly.difference(paved)
            if not poly.is_empty:
                parking.append(poly)
    if guides:
        ribbon = sh.union_all(guides).intersection(walk).simplify(.012)
        _street_ink(tiles, st._triangles(ribbon, .59), 'dca851')
    counts['guide_m2'] = round(ribbon.area, 2) if guides else 0
    # The coach terminal has seven separate crossings within its own paving.
    # The lone grate by the canal entrance also sits off the carriageway.
    lots_mask = sh.union_all(parking)
    sh.prepare(lots_mask)
    sh.prepare(road)
    bus, edge_grate = st._Marks(), st._Marks()
    boundary = sh.box(*topo.bounds).boundary
    for obj in objects:
        k, x, y, a, scale = obj
        if k == 'tactile':
            _warning(tiles, x, y, a, scale)
            continue
        ink = marks
        drains = grates
        if k.startswith('zeb') and sh.contains_xy(lots_mask, x, y):
            ink = lots
            counts['terminal_crossings'] += 1
        elif k == 'busbox':
            ink = bus
        if k == 'grate':
            if boundary.distance(sh.Point(x, y)) < .4:
                drains = edge_grate
            elif not sh.contains_xy(road, x, y):
                drains = walk_grates
        st._details([obj], ink, tiles, drains, lots, topo)
    if bus.tris:
        # A straight coach bay on a bend can overhang the footway at its
        # corners. Trim only those corners, keeping the recorded stop centres.
        triangles = np.asarray(bus.tris)[:,:,:2]
        keep = sh.contains_xy(road, *triangles.reshape(-1,2).T).reshape(-1,3).all(axis=1)
        _street_ink(marks, triangles[keep], st.YELLOW)
        for face in sh.polygons(triangles[~keep]):
            _street_ink(marks, st._triangles(face.intersection(road), .81), st.YELLOW)
    counts['divider_dashes'] = st._centrelines(D, road, marks, objects)
    marks.emit(crown, 'Marking')
    grates.emit(crown, 'Drain')
    _clip_outer_grate(edge_grate, topo.bounds)
    edge_grate.emit(crown, 'Drain')
    tiles.emit(sidewalk, 'Marking')
    walk_grates.emit(sidewalk, 'Drain')

    # Sample the same plot triangles that carry the 24 mm lot finish.
    triangles = np.concatenate([st._triangles(g, 1.6) for g in parking])
    surface = st._Surface(st._xyz(triangles, topo.z), topo.z)
    lots.emit(lambda x,y: np.maximum(surface(x,y), topo.ground(x,y))+.028, 'Marking')


def build(D, topo):
    objects = list(_objects(D))
    counts = Counter(k for k, *_ in objects)
    areas, road, canal = _areas(D, topo)
    level = _Levels(D, topo, road)
    main = []
    for material, poly in areas.items():
        key, colour = PAVING[material]
        if poly.is_empty:
            continue
        if key == 'Sidewalk':
            tri = st._surfaced(poly, .89, level.walk, topo)
            sidewalk = st._Surface(tri, level.walk)
            counts['kerb_metres'] = round(st._kerbs(poly, level), 2)
        elif key == 'Path':
            tri = st._surfaced(poly, 1.29, topo.road, topo)
        else:
            tri = st._surfaced(poly, 1.81, topo.road, topo)
            main.append(tri)
        st._geometry(key, tri, colour, True)
    st._trails(D, topo, sh.union_all([*areas.values(), canal]), counts)
    crown = st._Surface(np.concatenate(main), topo.road)
    _paint(D, topo, road, areas['人行道石板'], sidewalk, crown, objects, counts)
    crossings = json.loads((D/'地图'/'停车和过马路.json').read_bytes())['斑马线']
    counts['crossings'] = len(crossings)
    counts['canal_opening_m2'] = round(canal.area, 2)
    counts['surface_m2'] = {k:round(g.area, 2) for k, g in areas.items()}
    return dict(counts)

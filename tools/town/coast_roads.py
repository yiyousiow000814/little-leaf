"""Coastal town paving, stairs and street paint; map metres, z up."""
from collections import Counter
from math import atan2, cos, sin, pi
import json

import numpy as np
import shapely as sh
from scipy.spatial import cKDTree

from mesh import Frame, rgb
import streets as st
import oasis_roads as shared

KINDS = set(st.KINDS)

# The seven named surfaces are skins over the general street polygons. Keep
# the measured flat transverse bands on top, then give the street skins priority.
PAVING = {
    '平石收边': ('Kerb', 'cbbfaa'),
    '贝壳街自己的铺地': ('ShellStone', 'f0e6d0'),
    '渔网巷自己的铺地': ('Pebble', 'cbc6b8'),
    '帆布巷自己的铺地': ('Pebble', 'd6cbb4'),
    '鱼市坡自己的铺地': ('PebbleWide', 'c4c6c0'),
    '盐罐巷自己的铺地': ('Sidewalk', 'f7f5ef'),
    '潮汐巷自己的铺地': ('TideStone', 'dfe2dd'),
    '船木巷自己的铺地': ('Shipboard', 'b8946a'),
    '巷子': ('Paving', 'c8bdab'),
    '石砖': ('Paving', 'd6c9b4'),
    '柏油（公路）': ('Asphalt', 'b7b9b5'),
    '柏油（大街）': ('Asphalt', 'a9b0b1'),
    '人行道石板': ('Sidewalk', 'ded4bc'),
    '步道红砖': ('Path', 'cc9676'),
}


def _routes(D):
    for f in st._read(D, '道路'):
        p = f['properties']
        if p['kind'] == 'steps':
            yield p['name'], sh.geometry.shape(f['geometry']), p['width']


def prepare(D, topo):
    """Keep the soil below the stone steps and their edge intersections."""
    x0, y0 = topo.bounds[:2]
    # One metre terrain cells can straddle a narrow kerb return missed by
    # rasterising the large pavement polygons. Include the adjoining corners.
    edges = sh.get_coordinates(sh.segmentize([g for p,g in topo.paves
                                             if p['material']=='人行道石板'],.33))
    ij = np.floor(edges - [x0,y0]).astype(int)
    for dx,dy in ((0,0),(1,0),(1,1),(0,1)):
        ix = np.clip(ij[:,0]+dx,0,topo._bed.shape[1]-1)
        iy = np.clip(ij[:,1]+dy,0,topo._bed.shape[0]-1)
        topo._bed[iy,ix] = np.minimum(topo._bed[iy,ix],topo._road[iy,ix]-.105)
    roads = json.loads((D/'地图'/'道路高度.json').read_bytes())['道路']
    for name, axis, width in _routes(D):
        a,b,c,d = axis.bounds
        sl = np.s_[int(b)-y0-5:int(d)-y0+6, int(a)-x0-5:int(c)-x0+6]
        j,i = np.mgrid[sl]
        x,y = i+x0, j+y0
        points = sh.points(x,y)
        dist = sh.distance(axis, points)
        bed = topo._bed[sl]
        survey = np.array(next(row['线形'] for row in roads if row['名字']==name))
        station = sh.line_locate_point(axis,sh.points(survey[:,:2]))
        stair = np.interp(sh.line_locate_point(axis,points),station,survey[:,2])
        h = np.minimum(topo.road(x,y),stair)
        w = np.clip(width/2 + 1.8 - dist, 0, 1)
        bed -= w*np.maximum(0,bed-h+.13)


def _areas(topo):
    used, areas = sh.Polygon(), {}
    for name in PAVING:
        parts = [g.simplify(.018) for p,g in topo.paves if p['material']==name]
        area = sh.union_all(parts).difference(used)
        if name == '人行道石板':
            road = used
        areas[name] = area
        used = used.union(area)
    return areas, road, used


def _crossings(D, walk):
    objects = list(shared._objects(D))
    rows = json.loads((D/'地图'/'停车和过马路.json').read_bytes())['斑马线']
    paths = [(f['properties'], sh.geometry.shape(f['geometry'])) for f in st._read(D,'道路')]
    stripes = sh.MultiPoint([(x,y) for k,x,y,_,_ in objects if k.startswith('zeb')])
    added = []
    # The separate crossing register also includes junctions without symbols.
    # Keep the existing split crossings and all additional mapped props intact.
    for r in rows:
        x, y, width = r['x'], r['y'], r['宽']
        center = sh.Point(x,y)
        if center.distance(stripes) < 5:
            continue
        axis = min((g for p,g in paths if p.get('name')==r['路']), key=center.distance)
        s = axis.project(center)
        delta = np.subtract(axis.interpolate(s+1).coords[0], axis.interpolate(max(s-1,0)).coords[0])
        a = atan2(delta[1],delta[0])+pi/2
        added.append([x,y])
        if r['安全岛']:
            objects.append(('refuge',x,y,a-pi/2,1.))
            for sign in (-1,1):
                u = sign*(width/4+.5)
                objects.append(('zeb5',x+u*cos(a),y+u*sin(a),a,(width-2)/10))
        else:
            n = round(width)
            objects.append(('zeb'+str(n),x,y,a,width/n))
        for sign in (-1,1):
            u = sign*(width/2+.84)
            px, py = x+u*cos(a), y+u*sin(a)
            if sh.contains_xy(walk,px,py):
                objects.append(('tactile',px,py,a-pi/2,1.))
    return objects, len(rows), added


class _Levels:
    def __init__(self, topo, road, objects):
        self.topo = topo
        self.edge = cKDTree(sh.get_coordinates(road.boundary.segmentize(.2)))
        rows = []
        for k,x,y,a,scale in objects:
            if k not in ('tactile','dropk','dropw'):
                continue
            if k != 'tactile':
                a += pi/2
            rows.append((x,y,cos(a),sin(a),(1.03 if k == 'dropw' else 1.89)*scale))
        self.ramps = np.array(rows)
        self.tree = cKDTree(self.ramps[:,:2])

    def walk(self, x, y):
        ids = self.tree.query(np.column_stack([x,y]),k=4,distance_upper_bound=4.1)[1]
        i, j = np.nonzero(ids<len(self.ramps))
        a,b,c,s,w = self.ramps[ids[i,j]].T
        dx,dy = x[i]-a,y[i]-b
        dist = np.maximum(abs(dx*c+dy*s)-w, abs(dx*s-dy*c)-1.81)
        lift = np.full(len(x), .12)
        np.minimum.at(lift,i,.009+.111*np.clip(dist/.68,0,1))
        return self.topo.road(x,y)+lift


def _section(axis, s):
    p = np.array(axis.interpolate(s).coords[0])
    d = np.subtract(axis.interpolate(s+.25).coords[0],axis.interpolate(max(0,s-.25)).coords[0])
    d /= np.linalg.norm(d)
    return p, d, np.array([-d[1],d[0]])


def _step_faces(poly, z, col):
    for ring in sh.get_rings(sh.get_parts(sh.orient_polygons(poly))):
        pts = sh.get_coordinates(ring)
        a,b = pts[:-1],pts[1:]
        lo = np.full(len(a),z-1.12)
        hi = lo+1.12
        p,q = np.column_stack([a,lo]),np.column_stack([b,lo])
        u,v = np.column_stack([a,hi]),np.column_stack([b,hi])
        st._geometry('Kerb',np.concatenate([np.stack([p,q,v],1),np.stack([p,v,u],1)]),col)


def _steps(D, topo, occupied, counts):
    houses = [(f['properties'],sh.geometry.shape(f['geometry']).buffer(0))
              for f in st._read(D,'房子')]
    info = {}
    clips = set()
    for name, axis, width in _routes(D):
        # The stair streets have no road polygons. The survey gives a width,
        # profile and axis. Cut the runs at through streets and shop walls.
        stair = axis.buffer(width/2,cap_style='flat',join_style='mitre').difference(occupied)
        for p,g in houses:
            if g.intersects(stair):
                clips.add(p['id'])
                stair = stair.difference(g)
        profile = next(r for r in json.loads((D/'地图'/'道路高度.json').read_bytes())['道路']
                       if r['名字']==name)
        survey = np.array(profile['线形'])
        station = sh.line_locate_point(axis,sh.points(survey[:,:2]))
        # Concentrate risers where the lane drops most. Shallow sections
        # become long stone landings, never a row of tilted blocks.
        height = survey[:,2]
        levels = np.linspace(height[0],height[-1],round((height[0]-height[-1])/.111)+1)
        spans = np.interp(levels[::-1],height[::-1],station[::-1])[::-1]
        spans[0],spans[-1] = 0,axis.length
        palette = ('cfc6b4','d6cfbc','d2c8b5','c9c1af') if name=='海星石阶' else (
                   'c7c6ba','d5d0be','c9cabe','ccc9be')
        left, count = stair, 0
        for i, s in enumerate(spans[1:]):
            pt,along,across = _section(axis,s)
            edge = pt+np.array([-420,420])[:,None]*across
            ahead = sh.Polygon([*edge,*(edge[::-1]+along*440)])
            part = left.difference(ahead) if s<axis.length else left
            left = left.intersection(ahead)
            if part.area<.005:
                continue
            z = levels[i]+.029
            top = Frame(h=z,key='Paving')
            lip = Frame(h=z,key='Kerb')
            front = sh.Polygon([*edge,*(edge[::-1]-along*.117)])
            top.flat(part.difference(front),0,palette[i%4],True)
            lip.flat(part.intersection(front),0,'efe4ca',True)
            _step_faces(part,z,'918c81' if z>5. else '7f8f84')
            count += 1
        info[name] = dict(treads=count, area=round(stair.area,2), length=round(axis.length,2))
    counts['stairs'] = info
    counts['stair_wall_contacts'] = sorted(clips)
    _pots(D,topo,houses,occupied,counts)


def _pots(D, topo, houses, occupied, counts):
    from coast_grove import pot
    props = sh.MultiPoint([f['geometry']['coordinates'] for f in st._read(D,'小物件')])
    walls = sh.union_all([g for _,g in houses])
    fences = sh.union_all([sh.geometry.shape(f['geometry']) for f in st._read(D,'线状物')])
    placed = []
    for name,axis,width in _routes(D):
        sides = {-1:0, 1:0}
        for p,g in sorted(houses,key=lambda h:h[0]['id'] % 17):
            # Sea Star is lined with stores. Only use frontages that the
            # shop pass leaves clear of its outdoor display tables.
            if 'door' not in p or ('use' in p and
                    ('name' in p or p['id']%5<2 or p.get('street')=='贝壳街')):
                continue
            door = sh.Point(p['door'])
            if not 3.1<axis.distance(door)<4.6:
                continue
            foot,along,across = _section(axis,axis.project(door))
            sign = np.sign(np.dot(across,np.array(p['door'])-foot))
            if sides[sign]>=3:
                continue
            for offset in (1.53,-1.53,1.23,-1.23):
                xy = foot + across*sign*(axis.distance(door)-.84) + along*offset
                v = sh.Point(xy)
                if v.distance(door)<1.05 or v.distance(axis)<width/2+.52:
                    continue
                if any(v.distance(q)<10 for q in placed):
                    continue
                if v.distance(walls)<.48 or v.distance(fences)<.45 or v.distance(props)<1.1:
                    continue
                if v.distance(occupied)<.45:
                    continue
                x,y = xy
                h = topo.ground(x,y)
                pot(Frame(x,y,h-.018,p['id']*.71,'Kerb'),scale=.8+.06*(p['id']%5))
                placed.append(v)
                sides[sign] += 1
                break
            if sum(axis.distance(q)<5 for q in placed)>=5:
                break
    counts['stair_pots'] = [[round(v.x,2),round(v.y,2)] for v in placed]


def _paint(D,topo,objects,road,walk,crown,sidewalk,counts):
    marks,grates,tiles,lots = (st._Marks() for i in range(4))
    bays = st._Marks()
    guides,parking = [],[]
    mask = sh.STRtree([g for p,g in topo.paves])
    for f in st._read(D,'地块'):
        kind = f['properties']['kind']
        if kind=='tact':
            guides.append(sh.geometry.shape(f['geometry']).buffer(0))
        elif kind in ('sandp','parking') or kind.startswith('dv'):
            g = sh.geometry.shape(f['geometry'])
            if not g.is_valid:
                g = g.buffer(0)
            for j in mask.query(g):
                paved = topo.paves[j][1]
                if paved.intersects(g):
                    g = g.difference(paved)
            if not g.is_empty:
                parking.append(g)
    ribbon = sh.union_all(guides).intersection(walk).simplify(.012)
    shared._street_ink(tiles,st._triangles(ribbon,.63),'d9a94d')
    counts['guide_m2'] = round(ribbon.area,2)
    sh.prepare(road)
    for obj in objects:
        k,x,y,a,scale = obj
        if k=='tactile':
            shared._warning(tiles,x,y,a,scale)
            continue
        # Arrow symbols on Fishmarket Hill and Boatwood Lane belong on
        # the one-way carriageway, not on the off-street parking surface.
        ink = bays if k in ('busbox','kbay','lbay') else marks
        target = marks if k=='arrow' and sh.contains_xy(road,x,y) else lots
        st._details([obj],ink,tiles,grates,target,topo)
    points = np.asarray(bays.tris)[:,:,:2]
    keep = sh.contains_xy(road,*points.reshape(-1,2).T).reshape(-1,3).all(axis=1)
    for col in {rgb(st.WHITE),rgb(st.YELLOW)}:
        same = (np.asarray(bays.colors)==col).all(axis=1)
        shared._street_ink(marks,points[keep & same],col)
        for triangle in sh.polygons(points[~keep & same]):
            shared._street_ink(marks,st._triangles(triangle.intersection(road),.81),col)

    # Keep the one-way hill free of the two-way centre line.
    single = sh.union_all([sh.geometry.shape(f['geometry']).buffer(.03)
                           for f in st._read(D,'路面')
                           if f['properties']['material']=='鱼市坡自己的铺地'])
    counts['divider_dashes'] = st._centrelines(D, road.difference(single), marks, objects)
    marks.emit(crown,'Marking')
    grates.emit(crown,'Drain')
    tiles.emit(sidewalk,'Marking')
    triangles = np.concatenate([st._triangles(g,1.6) for g in parking])
    surface = st._Surface(st._xyz(triangles,topo.z),topo.z)
    lots.emit(lambda x,y:np.maximum(surface(x,y),topo.ground(x,y))+.028,'Marking')


def build(D,topo):
    areas,road,occupied = _areas(topo)
    walk = areas['人行道石板']
    objects,registered,added = _crossings(D,walk)
    counts = Counter(k for k,*_ in objects)
    counts['supplement'] = dict(counts - Counter(k for k,*_ in shared._objects(D)))
    counts['crossings'] = registered
    counts['registry_only'] = added
    level = _Levels(topo,road,objects)
    main = []
    for name,poly in areas.items():
        key,colour = PAVING[name]
        if poly.is_empty:
            continue
        if name=='人行道石板':
            tri = st._surfaced(poly,1.05,level.walk,topo)
            sidewalk = st._Surface(tri,level.walk)
            counts['kerb_metres'] = round(st._kerbs(poly,level),2)
        elif name=='步道红砖':
            tri = st._surfaced(poly,1.32,topo.road,topo)
        else:
            tri = st._surfaced(poly,1.85,topo.road,topo)
            main.append(tri)
        st._geometry(key,tri,colour,True)
    crown = st._Surface(np.concatenate(main),topo.road)
    _paint(D,topo,objects,road,walk,crown,sidewalk,counts)
    st._trails(D,topo,occupied,counts)
    _steps(D,topo,occupied,counts)
    counts['surface_m2'] = {k:round(g.area,2) for k,g in areas.items()}
    return dict(counts)

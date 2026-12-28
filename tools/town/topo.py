"""Survey heights for the town bake. Coordinates are map metres, +y south.

setup(place) builds one-metre samples. ground is the mesh under roads and
water, road is the pavement datum before curbs, z is the exposed surface
(including sidewalks and footpaths), water is valid over wet. All four accept
scalars or broadcastable arrays. Nothing is sampled from the rendered meshes.
"""
import json
import re
from pathlib import Path

import numpy as np
import shapely as sh
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates, maximum_filter
from scipy.spatial import cKDTree
from shapely.geometry import shape


def _rows(name):
    path = _dir / (name + '.geojson')
    if path.exists():
        for feature in json.loads(path.read_bytes())['features']:
            g = shape(feature['geometry'])
            yield feature['properties'], g if g.is_valid else g.buffer(0)


def _image(path):
    with Image.open(_dir / path) as image:
        return np.asarray(image, dtype=np.float32) / 50 - 200


def _expand(grid, order=3):
    # Pixels are cell centres, three metres in from the corner of the map.
    y, x = np.indices(_size, dtype=np.float32)
    return map_coordinates(grid, [(y - 3) / 6, (x - 3) / 6], order=order, mode='nearest')


def _sample(field, x, y):
    x0, y0, x1, y1 = bounds
    if np.isscalar(x) and np.isscalar(y):
        u, v = min(x1, max(x0, x)) - x0, min(y1, max(y0, y)) - y0
        i, j = min(int(u), x1-x0-1), min(int(v), y1-y0-1)
        a, b, c, d = map(float, (field[j,i], field[j,i+1], field[j+1,i], field[j+1,i+1]))
        return a + (b-a)*(u-i) + (c-a)*(v-j) + (d+a-b-c)*max(0, u-i+v-j-1)
    u = np.clip(x, x0, x1) - x0
    v = np.clip(y, y0, y1) - y0
    i, j = np.minimum(u.astype(int), x1-x0-1), np.minimum(v.astype(int), y1-y0-1)
    a, b, c, d = field[j,i], field[j,i+1], field[j+1,i], field[j+1,i+1]
    return a + (b-a)*(u-i) + (c-a)*(v-j) + (d+a-b-c)*np.maximum(0, u-i+v-j-1)


def ground(x, y):
    return _sample(_bed, x, y)


def road(x, y):
    return _sample(_road, x, y)


def z(x, y):
    return _sample(_surface, x, y)


def water(x, y):
    return _sample(_water, x, y)


def _mask(polygons):
    """Rasterise holes in their own patch so they do not erase adjacent lots."""
    result = Image.new('I', _size[::-1])
    draw = ImageDraw.Draw(result)
    for g, value in polygons:
        for poly in sh.get_parts(g):
            if poly.is_empty or poly.geom_type != 'Polygon':
                continue
            def points(ring):
                return [(x-bounds[0]+.5, y-bounds[1]+.5) for x,y in ring.coords]
            if poly.interiors:
                mask = Image.new('L', result.size)
                brush = ImageDraw.Draw(mask)
                brush.polygon(points(poly.exterior), fill=255)
                for hole in poly.interiors:
                    brush.polygon(points(hole), fill=0)
                result.paste(value, mask=mask)
            else:
                draw.polygon(points(poly.exterior), fill=value)
    return np.asarray(result)


def _fade(dist, start, end):
    t = np.clip((end-dist)/(end-start), 0, 1).astype(np.float32)
    return t*t*(3-2*t)


def _foundations(bed):
    heights = {i: h for i,h,*_ in json.loads((_dir/'房子高度.json').read_bytes())['房子']}
    footprints = [(g, p['id']) for p,g in _rows('房子') if p['kind'] != 'footbridge']
    if not footprints:
        return
    floor = np.array([0] + [heights[i]-.14 for g,i in footprints], np.float32)
    ids = _mask((g,n) for n,(g,i) in enumerate(footprints, 1))
    dist, near = distance_transform_edt(ids == 0, return_indices=True)
    bed += (floor[ids[tuple(near)]]-bed)*_fade(dist, .5, 3.9)


def _profiles(lines):
    # At most half a metre between samples, even on long straight spans.
    points = []
    for xyz, radius in lines:
        d = np.r_[0., np.cumsum(np.linalg.norm(np.diff(xyz[:,:2], axis=0), axis=1))]
        if d[-1] == 0:
            continue
        s = np.linspace(0, d[-1], int(np.ceil(d[-1]*2))+1)
        a = np.column_stack([np.interp(s,d,col) for col in xyz.T] + [np.full_like(s,radius)])
        x0,y0,x1,y1 = bounds
        points.append(a[(a[:,0]>x0-24)&(a[:,0]<x1+24)&(a[:,1]>y0-24)&(a[:,1]<y1+24)])
    if not points:
        return None
    samples = np.concatenate(points)
    if not len(samples):
        return None
    tree = cKDTree(samples[:,:2] - bounds[:2])
    level = np.zeros(_size, np.float32)
    margin = np.full(_size, 100., np.float32)
    reach = samples[:,3].max()+7.
    for start in range(0, _size[0], 128):
        y,x = np.mgrid[start:min(start+128,_size[0]), :_size[1]]
        dist, index = tree.query(np.stack((x,y),axis=-1), distance_upper_bound=reach)
        hit = index < len(samples)
        key = y[hit],x[hit]
        level[key] = samples[index[hit],2]
        margin[key] = dist[hit] - samples[index[hit],3]
    return level, margin


def _streets(bed):
    lines = json.loads((_dir/'道路高度.json').read_bytes())['道路']
    profiles = [(np.asarray(p['线形']), p['宽']/2+p['人行道宽'], p['种类'])
                for p in lines if len(p['线形'])>1]
    # Trails have surveyed widths but no material polygons.
    trails = [sh.LineString(a[:,:2]).buffer(r) for a,r,t in profiles if t in ('track','trail')]
    path = _mask([(g,1) for p,g in paves if p['material']=='步道红砖']+[(g,1) for g in trails])
    motor = _mask((g,1) for p,g in paves if p['material']!='步道红砖')
    walk = _mask((g,1) for p,g in paves if p['material']=='人行道石板')
    level = bed.copy()
    # Separate paths from the carriageway. A lane beside a wide road may be
    # closer to its far curb than the road centreline, but on a different grade.
    footways = {'path','track','trail'}
    if _dir.parent.name=='雾泉乡':footways.add('steps')
    if _dir.parent.name == '沙漠绿洲':
        footways.add('alley')  # The oasis maps its narrow streets as brick footpaths.
    for pedestrian,mask in ((True,path),(False,motor)):
        data = _profiles((a,r) for a,r,t in profiles if (t in footways)==pedestrian)
        if data is None:
            continue
        samples,margin = data
        weight = _fade(margin,1.25,4.65)
        # Paving edges and crossroad fillets outrank centreline widths.
        weight[mask>0] = _fade(margin[mask>0],3.,6.6)
        if not pedestrian:
            weight[(path>0)&(motor==0)] *= .04
        level += (samples-level)*weight
    level = gaussian_filter(level,1.05)
    if _dir.parent.name=='枫林城':
        # Six shopfronts straddle the red pedestrian apron and pavement.
        # Continue the walk grade across the apron instead of interpolating
        # down to the raw terrain and back up at each material boundary.
        base=level.copy()
        for parcel,g in _rows('房子'):
            if parcel['id'] not in (3957,3981,5865,18651,18652,18746):continue
            door=np.array(parcel['door'])
            outward=door-np.array(g.centroid.coords[0])
            outward/=np.linalg.norm(outward)
            u,v=np.rint(door-bounds[:2]).astype(int)
            sl=np.s_[v-8:v+9,u-8:u+9]
            j,i=np.mgrid[sl]
            dx,dy=i+bounds[0]-door[0],j+bounds[1]-door[1]
            along=dx*outward[0]+dy*outward[1]
            side=dy*outward[0]-dx*outward[1]
            source=np.clip(2.6-along,0.,4.6)
            shoulder=_sample(base,i+bounds[0]+source*outward[0],j+bounds[1]+source*outward[1])
            weight=_fade(abs(side),2.2,6.5)*_fade(abs(along),1.,2.6)
            level[sl]+=(shoulder-level[sl])*weight
    for item in _rail.get('铁路和道路交叉', []):
        if '平交' not in item['方式']:
            continue
        dx = np.arange(_size[1])+bounds[0]-item['x']
        dy = np.arange(_size[0])+bounds[1]-item['y']
        zone = np.ix_(abs(dy)<14,abs(dx)<14)
        level[zone] += (item['路面高']-level[zone])*_fade(np.hypot(dx[zone[1]],dy[zone[0]]),3.,13.)
    return level, (path|motor).astype(bool), walk.astype(bool)


def _tracks(bed):
    # The survey stores grades on sparse control points. Project these onto
    # the actual curved rail centreline before interpolating the vertical run.
    axes = [g for p,g in _rows('铁路')]
    segments = []
    for p in _rail.get('铁路分段', []):
        if p['图层'] != 0:
            continue
        xyz = np.asarray(p['线形'])
        a, b = sh.Point(xyz[0,:2]), sh.Point(xyz[-1,:2])
        axis = min(axes, key=lambda g: g.distance(a)+g.distance(b))
        if axis.distance(a)+axis.distance(b)<3:
            d = sh.line_locate_point(axis, sh.points(xyz[:,:2]))
            s = np.linspace(d[0],d[-1],int(abs(d[-1]-d[0]))+2)
            if np.all(np.diff(d)>0):
                xy = sh.get_coordinates(sh.line_interpolate_point(axis,s))
                xyz = np.column_stack((xy,np.interp(s,d,xyz[:,2])))
        segments.append((xyz,3.7 if p['股道']=='双线' else 1.78))
    profile = _profiles(segments)
    if profile is not None:
        level,margin = profile
        bed += (level-.40-bed)*_fade(margin,.85,5.25)


def _station(bed):
    # The three Xiaoye platform deck datums are shared by the station pass.
    if _dir.parent.name != '小叶镇':
        return []
    polys = sorted((g for p,g in _rows('地块') if p['kind']=='platform'), key=lambda g:g.bounds[0])
    decks = list(zip(polys, (66.37,66.06,65.70), strict=True))
    for g,datum in decks:
        a,b,c,d = g.bounds
        sl = np.s_[int(b)-bounds[1]-3:int(d)-bounds[1]+5,int(a)-bounds[0]-3:int(c)-bounds[0]+5]
        y,x = np.mgrid[sl]
        distance = sh.distance(g,sh.points(x+bounds[0],y+bounds[1]))
        bed[sl] -= np.maximum(0,bed[sl]-datum+.07)*_fade(distance,.85,1.85)
    return decks


def _basins(original, bed, paved):
    rivers = [g for p,g in _rows('水面')]
    pools = [g for p,g in _rows('地块') if p['kind']=='water']
    combined = sh.union_all(rivers+pools)
    level = original-.32
    if combined.is_empty:
        return combined,level
    for poly in pools:
        # Unlevelled streams follow the slope. Isolated basins have one stage.
        if poly.area < poly.length**2*.015:
            continue
        coords = sh.get_coordinates(poly)
        datum = np.percentile(_sample(original,*coords.T),30)-.32
        a,b,c,d = poly.bounds
        # The elevation cut can end inside a pool. np.ogrid does not clip
        # oversized slices like the array views it will be aligned with.
        top,left = max(0,int(b)-bounds[1]-9),max(0,int(a)-bounds[0]-9)
        bottom,right = min(bed.shape[0],int(d)-bounds[1]+11),min(bed.shape[1],int(c)-bounds[0]+11)
        if bottom<=top or right<=left:
            continue
        sl = np.s_[top:bottom,left:right]
        yy,xx = np.ogrid[sl]
        inside = sh.contains_xy(poly,xx+bounds[0],yy+bounds[1])
        if not inside.any():
            continue
        distance = distance_transform_edt(~inside)
        nearby = paved[sl] & (distance<=2)
        if nearby.any():
            datum = min(datum, _road[sl][nearby].min()-.38)
        level[sl] += (datum-level[sl])*_fade(distance, 3., 9.)
    inside = _mask([(combined,1)]) > 0
    dist = distance_transform_edt(~inside)
    # In a drainage channel without measured stages, keep the water below
    # the deck and ease this correction upstream and downstream.
    cut = np.where((dist<=1.5)&paved,np.maximum(level-_road+.55,0),0)
    level -= gaussian_filter(maximum_filter(cut,7),1.6)
    if rivers and (_dir/'水面高度图_16位.png').exists():
        stages = _image('水面高度图_16位.png')
        if (stages>-200).any():
            near = distance_transform_edt(stages==-200,return_distances=False,return_indices=True)
            reach = distance_transform_edt(_mask((g,1) for g in rivers)==0)
            level += (_expand(stages[tuple(near)],1)-level)*_fade(reach, 3., 9.)
    # Carve continuously under bridges. A raised lip just outside each bank
    # keeps low terrain from exposing a cut edge at the water polygon.
    shore = level + np.clip(dist*.53-.72,-.72,.24)
    bed += (shore-bed)*_fade(dist,2.,8.)
    return combined,level


def setup(place):
    global _dir, _size, bounds, paves, wet, _bed, _surface, _road, _water, _rail, platforms
    _dir = Path(place)/'地图'
    readme = (_dir/'先看这里.md').read_text('utf-8')
    x0,x1,y0,y1 = map(int,re.search(r'范围：x (\d+) 到 (\d+)，y (\d+) 到 (\d+)',readme).groups())
    bounds = x0,y0,x1,y1
    _size = y1-y0+1,x1-x0+1
    dem = _image('高度图_16位.png')
    if dem.shape != ((y1-y0)//6,(x1-x0)//6):
        raise ValueError('Terrain extent and survey dimensions disagree')
    paves = list(_rows('路面'))
    rail = _dir/'铁路高度.json'
    _rail = json.loads(rail.read_bytes()) if rail.exists() else {}
    source = _expand(dem)
    _bed = source.copy()
    if _dir.parent.name!='雾泉乡':_foundations(_bed)
    _road,paved,walk = _streets(_bed)
    distance = distance_transform_edt(~paved)
    _bed += (_road-.11-_bed)*_fade(distance,1.,3.1)
    _tracks(_bed)
    wet,_water = _basins(source,_bed,paved)
    platforms = _station(_bed)
    # Cut back embankment ends and high pond banks where the paving crosses.
    # Keep the lower track bed underneath a road bridge.
    _bed -= np.maximum(0, _bed-_road+.11)*_fade(distance,1.5,4.5)
    _surface = np.where(paved | ((distance<=1.5)&(_bed<_road-.18)),_road,_bed)
    _surface[walk] += .12

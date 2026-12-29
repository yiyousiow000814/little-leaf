"""Connect the early village builder to the shared town street and parking grades."""
import json
from pathlib import Path
import sys

import numpy as np
import shapely as sh

sys.path.insert(1,str(Path(__file__).resolve().parents[1]/'town'))
import street_levels
import streets
import topo
import parking_grade
import path_stairs
from check_walks import PAVEMENT
from mesh import groups
from vehicle_support import Ground
sys.path.pop(1)


def _service_yards():
    """The ploughs and warehouse forklift stand on dirt without parking polygons."""
    yards = [g for p,g in topo.plots if p['kind'] in ('court_d','asphalt')]
    if not yards:return
    public = sh.union_all([g for _,g in topo.paves]+[g for _,g in topo._rows('房子')])
    for p,pt in topo._rows('小物件'):
        if p['kind'] not in ('plow','forklift'):continue
        site = next((g for g in yards if g.covers(pt)),None)
        if site is None:continue
        x,y = pt.coords[0]
        v,u = np.mgrid[-5:6,-5:6]
        xx,yy = round(x)+u,round(y)+v
        points = sh.points(xx,yy)
        # At narrow yards a wheel can fall on the last triangle beside
        # the verge. Include that triangle's outer vertex without pulling
        # a street or a wall into the yard.
        select = (sh.distance(points,site)<.92)&(sh.distance(points,public)>.15)
        i,j = yy[select]-topo.bounds[1],xx[select]-topo.bounds[0]
        h = min(topo.ground(x,y),float(np.min(topo._bed[i,j],initial=np.inf))+.09)
        radius = 2.4 if p['kind']=='forklift' else 3.8
        k = topo._fade(sh.distance(points[select],pt),radius,radius+1.2)
        for field in (topo._bed,topo._surface):
            field[i,j] += k*(h-field[i,j])


def setup(source, files, bounds, surface, bed, water, paves, plots):
    # One village is baked per process. The original fields include its mill,
    # river and rail cuttings. Keep these rather than rebuilding from a DEM.
    topo._dir = source/'地图'
    topo._rail = json.loads(files.get('铁路高度.json', '{}'))
    topo._size = bed.shape
    topo.bounds = tuple(map(int,bounds))
    topo.paves,topo.plots,topo.wet = paves,plots,water
    topo._road = surface + .07
    topo._bed = bed
    topo._surface = surface.copy()
    street_levels.apply(topo,source)
    _service_yards()
    parking_grade.prepare(topo,source)
    # Legacy prop and garden code adds the pavement thickness itself. Keep
    # it on the substrate, not on a second copy of the 12 cm sidewalk.
    paved = topo._mask((g,1) for p,g in paves if p['material']!='步道红砖')>0
    surface[:] = topo._surface
    surface[paved] = topo._road[paved] - .07
    return sh.union_all([g.union(r) for g,_,r in topo.parking.items])


# Small local longitudinal / lateral offsets (m) from the surveyed mark.
# Measured against the actual gate leaves, posts and projecting porches.
# Discard an offset when the source mark or the bay no longer matches.
_OFFSETS = {
    (7213.9,8525.1):(-0.2,-0.4),
    (7472.2,8659.6):(-0.05,0.15),
    (6572.7,7040.2):(-0.15,0.1),
    (6539.2,7041.7):(-0.15,-0.05),
    (6454.3,7045.7):(0.25,0.0),
    (6609.0,6987.1):(0.0,0.15),
    (6333.0,7048.0):(-0.05,-0.1),
    (6306.4,6869.6):(-0.2,0.0),
    (6544.2,7104.6):(0.0,0.2),
    (6333.3,6962.7):(-0.15,0.0),
    (6561.9,7124.1):(-0.1,0.15),
    (7831.2,4953.3):(0.0,-0.15),
    (7638.6,4868.6):(-0.05,-0.1),
    (7786.8,4913.4):(0.1,-0.25),
    (10593.3,6891.9):(0.15,0.0),
    (10848.1,6894.3):(-0.1,0.0),
    (10757.8,6800.3):(0.0,0.15),
    (10822.63,6754.58):(-0.2,0.05),
    (10590.3,6944.7):(-0.15,0.0),
    (10807.6,6801.1):(-0.25,-0.4),
    (10632.1,6944.5):(-0.15,0.2),
    (5982.6,5743.3):(-0.3,-0.3),
    (6028.29,5646.18):(-0.25,0.0),
    (10064.4,8736.7):(0.0,-0.25),
    (10153.29,8649.95):(-0.34,0.08),
}


def clear_entries(objects,houses,road):
    """Keep a margin at gates, porches and the two steps at 11235."""
    from mesh import Frame
    from transport import FLEET
    reserve=[]
    changes=[]
    doors=sh.union_all([sh.Point(p['door']) for p,g in houses if p.get('door')])
    for i,(p,g) in enumerate(objects):
        kind=p['kind']
        if kind not in FLEET:continue
        length,w=FLEET[kind][:2]
        a=length*p.get('scale',1.)/2
        b=w*p.get('scale',1.)
        def footprint(pt):
            f=Frame(pt.x,pt.y,0,p['angle'])
            return sh.Polygon([f.at(x,y)[:2] for x,y in ((a,b),(a,-b),(-a,-b),(-a,b))])
        body=footprint(g)
        offset=_OFFSETS.get((g.x,g.y))
        if offset:
            f=Frame(g.x,g.y,0,p['angle'])
            spot=sh.Point(*[round(v,2) for v in f.at(*offset)[:2]])
            new=footprint(spot)
            if (new.distance(doors)>.75 and new.distance(road)>.015 and
                    any(pad.covers(new) and pad.covers(g) for pad,_,_ in topo.parking.items)):
                changes.append([kind,g.x,g.y,spot.x,spot.y])
                objects[i]=p,spot
                body=new
        reserve.append(body.buffer(.06))
    return sh.union_all(reserve),changes


def levels(objects, road):
    marks = [(p['kind'],g.x,g.y,p.get('angle',0.),p.get('scale',1.)) for p,g in objects]
    return streets._Levels(topo,road,marks)


def build(source):
    counts=parking_grade.build(topo,source)
    # The seven villages call the equivalent stone paver shader Cobbles.
    groups['Cobbles'].extend(groups.pop('Paving',[]))
    return counts


def tyres():
    # Probe the same float32 triangles as the archived village geometry.
    faces = [np.asarray(batch,dtype='<f4')[:,:3,[0,2,1]] for key,batch in groups.items()
             if key in PAVEMENT and len(batch)]
    geom = Ground.from_geometry(topo.bounds,topo._bed.astype('<f4'),np.concatenate(faces))

    def height(x,y):
        xy = np.array([[x,y]])
        return float(geom.heights(xy,[topo.z(x,y)])[0])
    return height

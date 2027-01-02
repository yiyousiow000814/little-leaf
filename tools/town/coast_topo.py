"""Sea-town terrain pass. Run once after topo.setup and before making meshes.

sea and wet are disjoint plan areas. Draw the sea at 0, the other water at
topo.water, extending both a little under the banks. Pier and breakwater
elevations belong to the harbour meshes, not to the submerged terrain.
"""
from pathlib import Path

import numpy as np
import shapely as sh
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree


def _tide(t, frame):
    # The surveyed river continues over 100 m into the sea. Cut only where
    # both banks have entered open water and the measured stage is zero.
    river, = (g for p,g in t._rows('水面'))
    mouth = river.intersection(sh.box(*frame.bounds[:2], frame.bounds[2], 11038))
    pools = [g for p,g in t._rows('地块') if p['kind']=='water']
    t.garden_pools = [g for g in pools if g.area<90]
    t.wet = sh.union_all([mouth, *(g for g in pools if g.area>=90)])
    t.sea = frame.difference(t.land).difference(t.wet)

    # Fade lateral jumps between 6 m river observations and tidal pixels
    # across the mouth. The last few centimetres tuck under the sea mesh.
    reach = t._mask([(mouth.buffer(10),1)]) > 0
    j,i = np.nonzero(reach)
    y = j + t.bounds[1]
    level = t._water[j,i]
    stage = level * t._fade(y, 10951, 10990) - .018*(1-t._fade(y, 11028, 11035))
    t._bed[j,i] += (stage-level)*t._fade(sh.distance(mouth,sh.points(i+t.bounds[0], y)), 2., 9.)
    t._water[j,i] = stage
    ocean = t._mask([(t.sea,1)])>0
    t._water[ocean] = 0
    # The freshwater mesh extends two metres beyond its footprint. Submerge
    # just that apron where it overlaps the ocean to avoid coplanar triangles.
    apron = t._mask([(mouth.buffer(3.2),1)])>0
    t._water[ocean & apron] = -.018
    # The generic land bake raises banks along both sides of the river,
    # including the drowned reach, and fills in under roofed piers. Restore
    # the surveyed seabed instead of leaving small islands under the decks.
    dem = t._expand(t._image('高度图_16位.png'))
    t._bed[ocean] = np.minimum(dem[ocean],-.25)


def _shore(t, frame, lots):
    # Use the vector coast for the 0 m contour. The 6 m DEM alone can put
    # the same contour 10 m below sea level next to the tide steps.
    shore = t.land.boundary.difference(frame.boundary.buffer(.01)).difference(t.wet)
    sand = sh.union_all([g for p,g in lots if p['kind']=='sandlot' and p.get('name')=='晒网场'])
    t.beach = sh.union_all([shore.buffer(6), sand.buffer(2), shore.buffer(17).intersection(sand.buffer(18))])
    j,i = np.nonzero(t._mask([(shore.buffer(16),1)]))
    xy = np.column_stack((i+t.bounds[0],j+t.bounds[1]))
    samples = sh.get_coordinates(sh.segmentize(shore,.08))
    dist = cKDTree(samples).query(xy)[0]
    sh.prepare(t.land)
    inside = sh.contains_xy(t.land, *xy.T)
    d = np.where(inside,dist,-dist)
    low = t._fade(sh.distance(sand,sh.points(xy)), 9.5, 18)
    # At the five beached fishing boats ease the sand into a broad ramp.
    grade = .29 - .205*low
    w = t._fade(dist, 1.6 + 10*low, 6.0 + 10*low)
    bed = t._bed[j,i]
    value = bed + (grade*d-bed)*w
    value = np.where(inside,np.maximum(value,np.minimum(.09*d,.24)),
                     np.minimum(value,np.maximum(.09*d,-.45)))
    # Preserve the mouth and the small freshwater basins next to the beach.
    wet = t._mask([(t.wet,1)]) > 0
    t._bed[j,i] += (value-bed)*(1-t._fade(distance_transform_edt(~wet)[j,i],1.,4.))


def _banks(t):
    # The 1 m soil grid and the buffered water mesh use different triangles.
    # Locate the actual coastline of each pool rather than relying on rounded
    # pixel edges, especially at the sharp stream bends beside the highway.
    ring = t.wet.boundary.difference(sh.box(*t.bounds).boundary.buffer(.01))
    j,i = np.nonzero(t._mask([(ring.buffer(4.),1)]))
    xy = np.column_stack((i+t.bounds[0],j+t.bounds[1]))
    samples = sh.get_coordinates(sh.segmentize(ring,.08))
    dist = cKDTree(samples).query(xy)[0]
    sh.prepare(t.wet)
    d = np.where(sh.contains_xy(t.wet,*xy.T),-dist,dist)
    bed = t._bed[j,i]
    rim = t._water[j,i] + np.clip((d-.73)*.49,-.72,.35)
    at_mouth = (xy[:,0]<5960) & (xy[:,1]>10976)
    weight = t._fade(dist,2.2,4.) * np.where(at_mouth,t._fade(xy[:,1],10976,10990),1.)
    # Preserve road cuts and avoid lifting steep garden banks to the level of
    # the ornamental pond. Hide only the extra apron beneath the dry bank.
    high = np.minimum(bed+.35,np.maximum(bed,t._road[j,i]-.11))
    t._bed[j,i] = np.minimum(bed+(rim-bed)*weight, high)
    apron = np.maximum(0.,t._water[j,i]-t._bed[j,i]+.28)
    t._water[j,i] -= apron*(1-t._fade(d,.30,1.50))*weight


def _rail_stream(t):
    # At the three crossings west of the station the brook has no measured
    # water pixels. Its DEM includes the rail embankment and runs uphill.
    sl = np.s_[10676-t.bounds[1]:10800-t.bounds[1],6102-t.bounds[0]:6184-t.bounds[0]]
    y,x = np.mgrid[sl]
    x,y = x+t.bounds[0],y+t.bounds[1]
    fade = t._fade(np.hypot((x-6147)*.72,y-10761), 13, 31)
    limit = 18.32 + (x-6147)*.061
    change = np.maximum(0,t._water[sl]-limit)*fade
    t._water[sl] -= change
    wet = t._mask([(t.wet,1)])[sl] > 0
    t._bed[sl] -= change*t._fade(distance_transform_edt(~wet),2.,10.)
    for p in t._rail['铁路分段']:
        if p['图层']<0:
            continue
        a = np.asarray(p['线形'])
        if not (a[:,1].min()<10800 and a[:,1].max()>10676):
            continue
        axis = sh.LineString(a[:,:2])
        points = sh.points(x,y)
        s = sh.line_locate_point(axis,points)
        chainage = np.r_[0,np.cumsum(np.linalg.norm(np.diff(a[:,:2],axis=0),axis=1))]
        level = np.interp(s,chainage,a[:,2])
        weight = t._fade(sh.distance(axis,points), 2.6, 6.5)*t._fade(abs(y-10738),50,60)
        t._bed[sl] -= np.maximum(0,t._bed[sl]-level+.42)*weight


def _harbour(t, lots):
    # Leave room for the stone steps and timber pier decks in coast_port.
    steps = (g for p,g in lots if p['kind']=='step')
    caps = [(g,3.373-.429*j-.17) for j,g in enumerate(steps)]
    caps += [(g,1.55) for p,g in lots if p['kind']=='pier']
    for poly,limit in caps:
        a,b,c,d = poly.bounds
        sl = np.s_[int(b)-t.bounds[1]-4:int(d)-t.bounds[1]+6,
                   int(a)-t.bounds[0]-4:int(c)-t.bounds[0]+6]
        j,i = np.mgrid[sl]
        dist = sh.distance(poly,sh.points(i+t.bounds[0], j+t.bounds[1]))
        bed = t._bed[sl]
        bed -= np.maximum(0,bed-limit)*t._fade(dist,1.42,3.8)


def prepare(D, topo):
    if Path(D).name != '海边小镇' or Path(D)/'地图' != topo._dir:
        raise ValueError('Run topo.setup for this coast before preparing it')
    frame = sh.box(*topo.bounds)
    lots = list(topo._rows('地块'))
    topo.land = sh.union_all([g for p,g in topo._rows('海岸线')])
    terrain = topo._surface == topo._bed
    _tide(topo, frame)
    _shore(topo, frame, lots)
    _banks(topo)
    _rail_stream(topo)
    _harbour(topo, lots)
    topo._surface[terrain] = topo._bed[terrain]

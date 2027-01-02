"""Rebuild 雪口驿's metre samples from the six-metre survey, not the old yard offsets.

Run python tools/country/snowgate_steps.py <雪口驿 directory from #740>.
The chain workshop uses its separate half-metre survey.
"""
from pathlib import Path
import json
import struct

import numpy as np
import shapely as sh
from shapely.geometry import shape

from snow_streets import ROOT, batches
from bank_cover import base, lift, foundations

T = ROOT / 'terrain'
LAYER = 'places/snowgate_grade'
# Source feature order (zero based). Include the opening underneath the house in
# its plateau. 2162 and 2163 share a court at the same level. 12029 is the small
# independent outbuilding within 12028's yard, at a different elevation.
PARCELS = {
    2018: (), 2162: (0,), 2163: (0,), 2164: (1,), 2391: (3,), 2471: (4,),
    12015: (5,46), 12016: (6,48), 12017: (7,50), 12018: (8,52), 12019: (9,54),
    12020: (10,), 12021: (11,56,57), 12022: (59,), 12023: (12,61,62),
    12024: (13,64), 12025: (14,66), 12026: (15,68), 12027: (16,70),
    12028: (17,72), 12029: (), 12030: (18,), 12031: (19,73), 12032: (20,75),
    12033: (77,), 12034: (79,), 12035: (81,), 12036: (83,), 12037: (89,),
    12038: (91,), 12039: (85,), 12040: (93,), 12041: (95,), 12042: (97,),
    12043: (99,), 12044: (87,), 16589: (21,),
}


def unpack(s, name):
    return json.loads((Path(s) / name).read_bytes())


def footprints(s):
    levels = {k: h for k,h,*_ in unpack(s,'地图/房子高度.json')['房子']}
    houses = unpack(s,'房子/雪口驿.json')
    assert set(PARCELS) <= set(levels) and set(PARCELS) == {h['编号'] for h in houses} - {2312}
    for h in houses:
        k, a = h['编号'], h['位置']
        if k == 2312:
            continue
        rise = sum(t['每级高'] * t['级数'] for t in h['外观']['加的东西']
                   if t['名'] in ('门前台阶','门里台阶'))
        assert abs(rise-.17*a['门前台阶']) < 1e-5, k
        origin = np.array(a['门面正中'])
        rot = np.array([a['往右'],a['往屋里']])
        rot /= np.linalg.norm(rot,axis=1)[:,None]
        w = .5*h['宽']
        rects = [(-w,0,w,h['深'])] + [b['范围'] for b in h['旁边的块']]
        blocks = [sh.Polygon(np.array([[l,b],[r,b],[r,t],[l,t]])@rot+origin)
                  for l,b,r,t in rects]
        yield k, sh.union_all(blocks), round((a['一楼地板海拔'] if k==16589 else levels[k])-rise,2)


def plots(s):
    land = unpack(s,'地图/地块.geojson')['features']
    result = {}
    for k,house,h in footprints(s):
        pad = house.buffer(1.5,join_style='mitre')
        parcels = [shape(land[i]['geometry']).buffer(0) for i in PARCELS[k]]
        result[k] = (pad, sh.union_all([pad]+parcels), h)
    return result

# Coordinates in this bounded window are full world metres. Its east side
# crosses x=6915: both pages receive identical values at their shared edge.
Z, X = np.mgrid[1100:1371,6550:6971]


def previous():
    before = foundations(skip=[LAYER])
    h0, old = np.zeros(X.shape), np.zeros(X.shape)
    for i in (8,9):
        a = (X>=768*i+3)&(X<=768*i+771)
        q = Z[a]-771, X[a]-768*i-3
        h0[a] = base(i,1)[q]
        old[a] = h0[a] + lift(f'{i}_1.bin',before)[q]
    return h0, old


def ease(t):
    t = np.clip(t,0,1)
    return t*t*(3-2*t)


def window(geom, extra):
    x0,z0,x1,z1 = geom.bounds
    return np.where((X>=x0-extra)&(X<=x1+extra)&(Z>=z0-extra)&(Z<=z1+extra))


def shape_yards(s,h0,old):
    parcels = plots(s)
    priority = np.full(X.shape,np.inf)
    top, total, weights = (np.zeros(X.shape) for _ in range(3))
    distance = np.full(X.shape,999.)
    owner = np.zeros(X.shape,np.int32)
    for k,house,h in footprints(s):
        _, yard, _ = parcels[k]
        q = window(yard,11.)
        points = sh.points(X[q],Z[q])
        dr = sh.distance(points,house)
        d = sh.distance(points,yard)
        # Keep every metre belonging to a floor level. At shared boundaries
        # the nearest building takes precedence over its neighbour's garden.
        score = np.where(dr<=1.5,dr-2,d+dr*.0001)
        win = score < priority[q]
        at = tuple(v[win] for v in q)
        owner[at] = k
        top[at] = h-.035
        priority[at] = score[win]
        distance[q] = np.minimum(distance[q],d)
        weight = ((1-ease(d/10))/(d+.02))**2
        weights[q] += weight
        total[q] += (h-.035)*weight
    # Extend the selected platforms into the wild bank; use the survey itself
    # within six metres, fading into the untouched outer page from 6 to 10 m.
    on = (distance>0)&(distance<10)
    top[on] = total[on]/weights[on]
    tie = h0 + (old-h0)*ease((distance-6)/4)
    ground = top + (tie-top)*ease((distance-1)/9)
    return ground, distance, owner


def clamp_faces(ground,faces,depth=.065,reach=.96):
    # Project each road triangle plane to all of its supporting terrain
    # samples. Hit side vertices too, otherwise turf pokes through at turns.
    faces = np.asarray(faces,dtype=float)
    n = np.cross(faces[:,1]-faces[:,0],faces[:,2]-faces[:,0])
    up = (n[:,1]<-1.e-6)&(n[:,1]**2>.50*(n*n).sum(1))
    n, faces = n[up],faces[up]
    if not len(n):
        return
    tree = sh.STRtree(sh.polygons(faces[:,:,[0,2]]))
    q = window(sh.box(*faces[:,:,[0,2]].min((0,1)),*faces[:,:,[0,2]].max((0,1))),1)
    x,z = X[q],Z[q]
    i,j = tree.query(sh.box(x-reach,z-reach,x+reach,z+reach), predicate='intersects')
    a = faces[j,0]
    h = a[:,1]-((x[i]-a[:,0])*n[j,0]+(z[i]-a[:,2])*n[j,2])/n[j,1]
    h = np.clip(h,faces[j,:,1].min(1)-.12,faces[j,:,1].max(1)+.12)
    np.minimum.at(ground,(q[0][i],q[1][i]),h-depth)


def align(s,ground,surfaces):
    for name,faces in surfaces.items():
        clamp_faces(ground,faces,depth=.055 if name in ('streets','walk') else .035,reach=.36 if name=='parking' else .96)
    for kind,path,offset,raw in batches('snowgate'):
        if kind=='Stone' and 'streets' in path:
            clamp_faces(ground,np.frombuffer(raw[0],'<f4').reshape(-1,3,3),.10)


    # The lower promenade curves just centimetres from the high garden.
    # Keep surf and water on its seaward side. The crest is a separate,
    # physically walkable rock lip because a metre grid cannot resolve both.
    beach = shape(unpack(s,'地图/地块.geojson')['features'][29]['geometry'])
    q = window(beach,10)
    x,z = X[q],Z[q]
    ring = np.array(beach.exterior.coords)
    # Trace the seaward edge along increasing X (the original polyline
    # traverses it in the opposite direction).
    i = np.argmin(ring[:,1])
    line = np.vstack([ring[i::-1],ring[-2:i:-1]])
    line = line[:np.argmax(line[:,0])+1]
    line = line[np.r_[True,np.diff(line[:,0])>0]]
    dist = z-np.interp(x,*line.T)
    coast = (x>=6819.8)&(x<=6899.8)&(dist<=.12)
    ground[q] = np.where(coast,np.minimum(ground[q],np.clip(.08+.6*dist,-1.2,.1)),ground[q])


def generate(s,surfaces):
    h0,old = previous()
    h,d,owner = shape_yards(s,h0,old)
    align(s,h,surfaces)
    # Preserve the complete plough station worksite, including the metre
    # needed by bilinear interpolation. Keep the tie-in outside that border.
    dist = np.hypot(np.maximum.reduce([6741-X,X-6793,X*0]),np.maximum.reduce([1179-Z,Z-1214,Z*0]))
    alpha = ease(dist/2)*(1-ease((d-9)/1))
    h = old+alpha*(h-old)
    changed = (alpha>0)&(np.abs(h-old)>.00001)
    print('samples',changed.sum(),'worksite',np.sum(changed&(dist==0)))
    return changed,h,h0


def measure(s,h):
    for k,f,y in footprints(s):
        q = window(f,1.)
        on = sh.distance(sh.points(X[q],Z[q]),f)<.03
        diff = h[q][on]-y
        print(k,y,round(diff.min(),3),round(diff.max(),3))


def write(changed,h,h0):
    data = bytearray()
    for i in (8,9):
        x0 = 768*i+3
        a = changed&(X>=x0)&(X<=x0+768)
        key = f'{i}_1.bin'.encode()
        rows = np.empty(a.sum(),dtype='<u4,<f4')
        rows['f0'] = (Z[a]-771)*769+(X[a]-x0)
        rows['f1'] = (h-h0)[a]
        data += struct.pack('<16sI',key,len(rows))+rows.tobytes()
    (T/(LAYER+'.bin')).write_bytes(data)

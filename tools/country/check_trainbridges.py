"""Check the shipped #740 railway bridge pages against the surveyed routes.

Usage: python tools/country/check_trainbridges.py MAP/城外/全图
"""
from collections import defaultdict
import json
from pathlib import Path
import sys
import zlib

import numpy as np
from scipy.spatial import cKDTree

from trainbridges import Axis, BED, OUT, PLATE, markers, pass_ground, read, read_routes


def decode():
    summary = read(OUT, 'index')
    groups = defaultdict(list)
    blobs = {}
    for key, center, radius, surface, detail in summary['pages']:
        for item in (surface, detail):
            if not item:
                continue
            index, offset, size, length, triangles = item
            if index not in blobs:
                blobs[index] = (OUT / f'train{index}.bin').read_bytes()
            raw = zlib.decompress(blobs[index][offset:offset+length])
            assert len(raw) == size == triangles*84 and triangles % 2 == 0
            assert np.isfinite(np.frombuffer(raw,'<f4')).all()
            if item == surface:
                xyz = np.frombuffer(raw,'<f4',triangles*9).reshape(-1,6,3)
                assert np.linalg.norm(xyz-center,axis=2).max() < radius+.01
                groups[key].append(xyz)
    return summary, {k: np.concatenate(v) for k,v in groups.items()}


def check_decks(axis, mesh):
    # Compare both edges of each top quad to the projected route. This also
    # checks the boundary between separate compressed pages on long bridges.
    ends = []
    for a,b,spec in zip(axis.s,axis.s[1:],axis.b["跨"]):
        width = 3.76 if spec["样子"] == PLATE else 2.95
        for station in np.linspace(a,b,int(np.ceil((b-a)/1.5))+1):
            for side in (-width,width):
                x,z,y = axis.point(station,side,BED)
                ends.append((x,y,z))
    error = cKDTree(mesh.reshape(-1,3)).query(ends)[0].max()
    assert error < .003, (axis.key, error)
    return error


def check_piers(mesh):
    # Locate flared stone blocks by their horizontal bottom and cap. An
    # unflared, rectangular extension between two springs isn't a footing.
    flat = np.all(mesh[:,:,1]==mesh[:,0:1,1],axis=1)
    depths = []
    for i in np.flatnonzero(flat[:-1] & flat[1:]):
        b = mesh[i,[0,1,2,5],:]
        t = mesh[i+1,[5,2,1,0],:]
        x,y,z = b.mean(axis=0)
        if not (10985 < x < 11425 and 3330 < z < 4456):
            continue
        if t[0,1] <= y+.51 or np.linalg.norm(b[0]-b[1]) <= 2.002:
            continue
        if abs(np.linalg.norm(t[0]-t[1])-2) > .005 or abs(np.linalg.norm(t[1]-t[2])-5) > .005:
            continue
        assert np.linalg.norm(b.mean(axis=0)[[0,2]]-t.mean(axis=0)[[0,2]]) < .005
        edge = np.linspace(b,np.roll(b,-1,axis=0),201).reshape(-1,3)
        minimum = (pass_ground()(edge[:,[0,2]])-edge[:,1]).min()
        assert minimum >= .19, (x,z,minimum)
        depths.append(minimum)
    return depths


def road_clearance(data):
    """Minimum vertical gap over the actual E5 roadway triangle intersections."""
    import struct
    import shapely as sh

    folder = OUT.parent / 'paving'
    rows = struct.iter_unpack('<4s4f4I', (folder/'index.bin').read_bytes())
    row = next(r for r in rows if r[0].rstrip(b'\0') == b'E5' and
               r[1] <= 8103 < r[3] and r[2] <= 8305 < r[4])
    offset, length, size, n = row[5:]
    raw = zlib.decompress((folder/'E5.bin').read_bytes()[offset:offset+length])
    assert len(raw) == size
    xyz = np.frombuffer(raw, '<f4', n*3).reshape(-1,3)
    kind = np.frombuffer(raw, '<f4', n*2, n*12)[::2]
    faces = np.frombuffer(raw, '<i4', offset=n*20).reshape(-1,3)
    road = xyz[faces[kind[faces[:,0]] == 3]].astype(float)
    road = road[np.linalg.norm(road.mean(axis=1)[:,[0,2]]-[8120,8292], axis=1) < 88.]
    asphalt = sh.polygons(road[:,:,[0,2]])
    tree = sh.STRtree(asphalt)

    def elevations(tri, xy):
        plane = np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
        return tri[:,0,1] - np.sum((xy-tri[:,0][:,[0,2]])*plane[:,[0,2]],axis=1)/plane[:,1]

    for key in ('铁66','铁77'):
        tri = data[key].reshape(-1,3,3).astype(float)
        surface = sh.polygons(tri[:,:,[0,2]])
        i,j = tree.query(surface, predicate="intersects")
        keep = (sh.area(surface[i])>1e-7) & (sh.area(asphalt[j])>1e-7)
        i,j = i[keep],j[keep]
        xy,k = sh.get_coordinates(sh.intersection(surface[i],asphalt[j]),return_index=True)
        gaps = elevations(tri[i[k]],xy) - elevations(road[j[k]],xy)
        print(key, "pavement gap", round(gaps.min(),3), "at", xy[gaps.argmin()].round(2))
        assert gaps.min() >= 4.2


def main(folder):
    summary, data = decode()
    road_clearance(data)
    bridges = read(folder, "铁路桥")["铁路桥"]
    assert len(bridges) == len(summary['bridges']) == len(data) == 111
    assert sum(len(b['墩']) for b in bridges)==1196 and sum(len(b['跨']) for b in bridges)==1307
    assert {b['编号'] for b in bridges} == set(data) == {k.split('_')[0] for k in summary['shots']}
    routes = read_routes(folder)
    rescue = read(folder, '跨海铁路救援')['跨海桥']
    devices = markers(folder)
    errors = []
    for b in bridges:
        key = b['编号']
        axis = Axis(b,routes,rescue,devices)
        errors.append(check_decks(axis, data[key]))
        if key in ['铁109','铁110']:
            depths = check_piers(data[key])
            assert len(depths) == (55 if key=='铁109' else 9)
            print(key, 'piers', len(depths), 'minimum burial', round(min(depths),3))
        if key in ['铁60','铁66','铁77','铁109','铁110','铁111']:
            assert axis.audit['max_z'] <= .006
            print(key,'spans',len(b['跨']),'height error',axis.audit['max_z'])
    # The 40 m break includes two abutments. Keep at least 30 m clear
    # through the crossing after the sloped approach walls are included.
    assert data['铁110'][:,:,2].min() - data['铁111'][:,:,2].max() > 30
    print('111 bridges, 1307 spans, worst deck vertex error', round(max(errors),5))


if __name__ == '__main__':
    main(Path(sys.argv[1]))

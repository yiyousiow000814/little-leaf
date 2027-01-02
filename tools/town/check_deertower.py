"""Measure actual compressed boards and overhead clearance at all 864 panel midpoints."""
import json
import sys
import struct
import zlib
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from check_regions import check_antler, check_ground

FOLDER = Path(__file__).resolve().parents[2] / 'game/town/antler'


def read(name):
    return json.loads((FOLDER / (name+'.json')).read_bytes())


def triangles(houses):
    blocks = []
    for i, stream in enumerate(houses['streams']):
        with (FOLDER/f'houses{i:02}.bin').open('rb') as fp:
            for name, owner in stream:
                for j in range(4):
                    size, packed = struct.unpack('<II',fp.read(8))
                    if not j and owner==336 and name!='Sedge':
                        raw = zlib.decompress(fp.read(packed))
                        assert len(raw) == size
                        blocks.append(np.frombuffer(raw,'<f4').reshape(-1,3,3))
                    else:
                        fp.seek(packed,1)
    return np.concatenate(blocks)[:,:,[0,2,1]].astype(float)


def clearances(mesh, samples):
    # Broad phase on triangle extents. Test the vertical ray against actual faces.
    a,b,c = mesh.transpose(1,0,2)
    u,v = b-a,c-a
    def cross(l,r):
        return l[:,0]*r[:,1]-l[:,1]*r[:,0]
    det = cross(u,v)
    ok = abs(det)>1e-9
    sub = mesh[ok]
    centers = sub[:,:,:2].mean(axis=1)
    radius = np.linalg.norm(sub[:,:,:2]-centers[:,None,:],axis=2).max(axis=1)
    probes = cKDTree(samples[:,:2])
    indices = probes.query_ball_point(centers,radius+.001)
    n = np.fromiter(map(len,indices),dtype=int)
    k = np.repeat(np.flatnonzero(ok),n)
    i = np.concatenate(indices[n>0]).astype(int)
    xy = samples[i]-a[k]
    s = cross(xy,v[k])/det[k]
    t = cross(u[k],xy)/det[k]
    dz = s*u[k,2]+t*v[k,2]-xy[:,2]
    inside = (s>=-1e-6)&(t>=-1e-6)&(s+t<=1.000001)
    below = np.full(len(samples),-1000.)
    overhead = np.full(len(samples),1000.)
    floor = inside&(dz<.046)
    ceiling = inside&(dz>=.046)
    np.maximum.at(below,i[floor],dz[floor])
    np.minimum.at(overhead,i[ceiling],dz[ceiling])
    return below,overhead-below


def check(source):
    data=json.loads((source/'鹿影塔'/'鹿影塔.json').read_bytes())
    houses = read('houses')
    earth = read('earth')
    def rows(name):
        return json.loads((source/f'地图/{name}.geojson').read_bytes())['features']
    print('Door samples',check_ground(FOLDER,earth,houses['anchors']))
    print('Roofs',len(check_antler(FOLDER,houses,earth,read('fixtures'),rows('房子'),rows('小物件'))))
    mesh = triangles(houses)
    c = np.asarray(data['坡']['中线'])
    origin = np.asarray(data['塔心'])
    theta = np.pi/2+np.arange(864)*np.pi/72+np.pi/144
    radii = np.linalg.norm(c[:,:2]-origin,axis=1)
    times = np.arange(864)*.5+.25
    z = np.interp(times,np.arange(len(c)),c[:,2])
    radius = np.interp(times,np.arange(len(c)),radii)
    for offset in [0.,-.55,.55]:
        points = np.column_stack([np.cos(theta),np.sin(theta)])*(radius+offset)[:,None]+origin
        delta,gap = clearances(mesh,np.column_stack([points,z]))
        print('Path offset, height error range, minimum overhead, index',offset,delta.min(),delta.max(),gap.min(),gap.argmin())
        assert delta.min()>-.005 and delta.max()<.031
        assert gap.min()>2.77
    assert np.isfinite(mesh).all()
    floor,roof=clearances(mesh,np.array([[*origin,data['坡脚海拔']]]))
    assert roof.min()>26,roof
    print('Height',mesh[:,:,2].max()-data['坡脚海拔'])
    print('Centerline length',np.linalg.norm(np.diff(c[:,:2],axis=0),axis=1).sum())
    print('Survey peak grade',np.max(np.diff(c[:,2])/np.linalg.norm(np.diff(c[:,:2],axis=0),axis=1)))
    trees = np.asarray([t[:3] for t in read('leaves')['trees']])
    for p in data['院子里要挪的']:
        assert any(item['geometry']['coordinates']==p['到'] for item in rows('小物件'))
        if p['东西']=='pine':
            assert np.min(np.linalg.norm(trees[:,:2]-p['到'],axis=1))<.01
    print('Low lanterns',len(houses['tower_lights']))


if __name__ == '__main__':
    check(Path(sys.argv[1]))

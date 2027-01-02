"""Read back packed road, terrain and bridge meshes. Export the road profile for #740."""
import json
from pathlib import Path
import zlib
import numpy as np
from scipy.ndimage import map_coordinates
import shapely as sh
from coastal_underpass import ROW, ROOT
import pavegrade
from places import read


def paving():
    rows = list(ROW.iter_unpack((ROOT/'paving/index.bin').read_bytes()))
    record = next(t for t in rows if t[0].startswith(b'E5') and t[1]<=8103<t[3] and t[2]<=8305<t[4])
    _,_,_,_,_,offset,size,length,n = record
    data = zlib.decompress((ROOT/'paving/E5.bin').read_bytes()[offset:offset+size])
    assert len(data) == length
    v = np.frombuffer(data,'<f4',n*3).reshape(n,3)[:,[0,2,1]].astype(float)
    mat = np.frombuffer(data,'<f4',n*2,n*12).reshape(n,2)[:,0]
    tri = np.frombuffer(data,'<i4',offset=n*20).reshape(-1,3)
    return v[tri[mat[tri[:,0]] == 3]]


def bridge(key):
    root = ROOT/'trainbridges'
    bank = json.loads((root/'index.json').read_bytes())
    triangles = []
    for page in bank['pages']:
        if page[0] != key:
            continue
        for block in page[3:]:
            if not block:
                continue
            pack,offset,length,size,n = block
            with (root/f'train{pack}.bin').open('rb') as f:
                f.seek(offset)
                data = zlib.decompress(f.read(size))
            assert len(data)==length
            triangles.append(np.frombuffer(data,'<f4',n*9).reshape(-1,3,3)[:,:,[0,2,1]])
    return np.vstack(triangles).astype(float)


def ground(q):
    with (ROOT/'atlas/full.bin').open('rb') as f:
        base = read(f).reshape(2934,4668)
    with (ROOT/'atlas/10_10.bin').open('rb') as f:
        lift = read(f).reshape(769,769)
    return map_coordinates(base,(q[:,::-1].T-3)/6,order=1) + map_coordinates(lift,q[:,::-1].T-7683,order=1)


def heights(tris,q):
    M = np.concatenate([tris[:,:,:2],np.ones((*tris.shape[:2],1))],axis=2)
    coef = np.linalg.solve(M,tris[:,:,2,None])[:,:,0]
    return (coef*np.column_stack((q,np.ones(len(q))))).sum(axis=1)


def headroom(road,tree,key):
    # On each triangle overlap the clearance is affine, so the minimum
    # is at a vertex of that overlap. Use the rendered lower surfaces.
    spans = bridge(key)
    shape = sh.polygons(spans[:,:,:2])
    valid = sh.area(shape)>1.e-9
    spans,shape = spans[valid],shape[valid]
    i,j = tree.query(shape,predicate='intersects')
    xy,n = sh.get_coordinates(sh.intersection(shape[i],tree.geometries[j]),return_index=True)
    gap = heights(spans[i[n]],xy)-heights(road[j[n]],xy)
    print(key,'underside minimum',gap.min(),xy[gap.argmin()])
    assert gap.min()>=4.2


def main():
    road = paving()
    shape = sh.polygons(road[:,:,:2])
    valid = sh.area(shape)>1.e-9
    road,tree = road[valid],sh.STRtree(shape[valid])
    for key in ('铁66','铁77'):
        headroom(road,tree,key)

    from coastal_underpass import survey
    line,arc,s0 = survey()
    t = np.arange(-405,590)/5.
    xyz = pavegrade.sample(line,arc,s0+t)
    tangent = np.gradient(xyz[:,:2],axis=0)
    tangent /= np.linalg.norm(tangent,axis=1)[:,None]
    for offset in (-5.5,-3.,3.,5.5,0.):
        xy = xyz[:,:2]+tangent[:,::-1]*[-offset,offset]
        i,j = tree.query(sh.points(xy),predicate='intersects')
        h = np.full(len(xy),np.nan)
        h[i] = heights(road[j],xy[i])
        assert np.isfinite(h).all()
        gap = h-ground(xy)
        grade = np.max(np.abs(h[25:]-h[:-25]))/5
        print(offset,'points',len(h),'above ground',gap.min(),'max five metre grade',grade)
        assert gap.min()>.10 and grade<.13
    out = Path('docs/design/godot3d/homes/sea77')
    out.mkdir(exist_ok=True,parents=True)
    table = np.column_stack((s0+t,xyz,h,h-xyz[:,2]))
    samples = table[np.r_[np.arange(0,len(t),5),len(t)-1]]
    with (out/'south2570.csv').open('w', encoding='utf-8', newline='') as stream:
        np.savetxt(stream,samples,fmt='%.4f',delimiter=',',comments='',
               header='里程米,地图X,地图Y,740原路面高,3D路面高,高差米')


if __name__ == '__main__':
    main()

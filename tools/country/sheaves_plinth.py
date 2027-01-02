"""Fit the stone coping to the outer wall, clear of the indoor walkway.

Run after the sheaves entry overlays. Only the original 40 cm high stone
cap is cut back. The finished floor already extends under the wall.
"""
from pathlib import Path
import json

import numpy as np
import shapely as sh

import entry
from entry_audit import decode
from entry_finish import encode

TOWN = entry.ROOT / 'game' / 'town' / 'sheaves'
BANKS = TOWN.parents[1] / 'terrain' / 'places' / 'entries'
IDS = {'2361','7969','7971','7980','7986','7997','8000','8003','8008',
       '8012','8021','8028','8033','8035','8041','13564','16626'}


def coping(xyz, normals, colors, old, paired=False):
    # The original Stone owner begins with a box 100 mm wider on each
    # side than the walls. Its two top triangles have also been split
    # into front/back door facets. Trim the static AND hinged fragments.
    ring = sh.convex_hull(sh.multipoints(xyz[:12,:,[0,2]].reshape(-1,2).astype(float)))
    height = xyz[2,0,1]
    inside = ring.buffer(-(.06 if paired else .116), join_style=2)
    assert ring.area > 12 and inside.area > ring.area * .85
    spans, parts = old
    take = np.zeros(len(xyz), dtype=bool)
    for a,b in zip(spans[::2],spans[1::2]):
        take[a:b] = True
    raw = np.concatenate([xyz, normals, colors], axis=2)
    caps = [2,3]
    if paired:
        # Crane has an extra plaster underside at exactly the stone height.
        # Remove its inner face along with the top of the base box.
        assert np.all(abs(xyz[12:14,:,1]-height)<.001)
        caps.extend([12,13])
    pending = raw[caps][~take[caps]]
    take[caps] = True
    # Archive vertices are f32 at 23 km from the origin. Ignore an already
    # cut strip within two quantization intervals when rebuilding this pass.
    clear = inside.buffer(-.004, join_style=2)
    result = []
    for owner, tris in [*parts, (-1,pending)]:
        cut = (np.abs(tris[:,:,1]-height).max(1)<.001) & (tris[:,0,4]>.99)
        buried = (np.abs(tris[:,:,1]-height).max(1)<.001) & (tris[:,0,4]<-.99) & paired
        keep = list(tris[~(cut|buried)])
        for tri in tris[cut]:
            face = sh.Polygon(tri[:,[0,2]].astype(float))
            if face.area<1e-7:continue
            if face.intersection(clear).area<1e-7:
                keep.append(tri)
                continue
            remaining = face.difference(inside)
            for shape in sh.get_parts(remaining):
                if shape.area < 1e-7:continue
                for piece in sh.get_parts(sh.constrained_delaunay_triangles(shape)):
                    data = tri.copy()
                    data[:,[0,2]] = np.asarray(piece.exterior.coords)[:3]
                    a,b,c = data[:,:3]
                    area = np.cross(b-a,c-a)[1]
                    if abs(area)<1e-7:continue
                    keep.append(data if area<0 else data[::-1])
        if keep:result.append((owner,np.asarray(keep,dtype='<f4')))
    return np.flatnonzero(np.diff(np.r_[0,take,0])).tolist(), result


def main():
    src = BANKS/'sheaves.bin'
    catalog, patches = decode(src,True)
    fixed=set()
    for i,stream in enumerate(entry.places.read_json(TOWN/'houses.json')['streams']):
        path=TOWN/f'houses{i:02d}.bin'
        with path.open('rb') as streamfile:
            for label,owner in stream:
                token=path.relative_to(TOWN.parents[1]).as_posix(),streamfile.tell()
                if label!='Stone' or str(owner) not in IDS:
                    for _ in range(4):entry.places.read(streamfile,False)
                    continue
                xyz,norm,tint,trailer=(entry.places.read(streamfile) for _ in range(4))
                level=next(g[2] for g in catalog if g[0]==str(owner))
                assert not trailer.size and abs(xyz.reshape(-1,3,3)[2,0,1]-level-.42)<.001
                patches[token]=coping(xyz.reshape(-1,3,3),norm.reshape(-1,3,3),
                                       tint.reshape(-1,3,4),patches[token])
                fixed.add(str(owner))
    assert fixed==IDS
    data=encode(catalog,patches)
    if src.read_bytes()==data:
        print(len(fixed),'plinths already fitted')
        return
    tmp=src.with_suffix('.part')
    tmp.write_bytes(data)
    tmp.replace(src)
    ledger=BANKS/'ledger.json'
    meta=json.loads(ledger.read_bytes())
    next(row for row in meta if row[0]=='sheaves')[3]=len(data)
    ledger.write_bytes((json.dumps(meta,indent=1)+'\n').encode())
    print(len(fixed),'plinths',len(data),'bytes')


if __name__=='__main__':
    main()

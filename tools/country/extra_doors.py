"""Surveyed open sheds. Preserve the source anchors, mark actual exposed bays.
python tools/country/extra_doors.py rebuilds the overlay after changing the crane mesh.
"""
from pathlib import Path
import json
import struct
from functools import lru_cache
import numpy as np

GAME=Path(__file__).resolve().parents[2]/'game'
TARGET=GAME/'terrain/places/shelter_grade.json'
# Six open trailer shelters. Measurements at the paving directly in front
# of the posts. Both the room and the exterior follow the same correction.
LEVELS={'16473':20.76,'16494':16.035,'16496':16.04,'16500':15.245,'16504':17.425,'16546':13.495}


def bake():
    patch={}
    for slug,levels in [('crane',LEVELS),('sheaves',{'402':29.45})]:
        blocks(slug,levels,patch)
    TARGET.write_text(json.dumps(dict(levels={'crane':LEVELS,'sheaves':{'402':29.45}},offsets=patch),indent=2),encoding='utf8')


def blocks(slug,levels,patch):
    meta=json.loads((GAME/f'town/{slug}/houses.json').read_bytes())
    for i,records in enumerate(meta['streams']):
        path=f'town/{slug}/houses{i:02}.bin'
        with (GAME/path).open('rb') as f:
            for material,owner in records:
                start=f.tell()
                key=str(owner)
                for _ in range(4):
                    _,length=struct.unpack('<II',f.read(8))
                    f.seek(length,1)
                if key in levels:
                    base=meta['anchors'][key][1]
                    patch.setdefault(path,{})[str(start)]=[key,round(levels[key]-base,4)]
            assert f.tell()==(GAME/path).stat().st_size
    assert levels.keys()<={v[0] for path in patch.values() for v in path.values()}


@lru_cache(None)
def overlay():
    return json.loads(TARGET.read_bytes())


def vertices(file,offset,positions):
    entry=overlay()['offsets'].get(file,{}).get(str(offset))
    if not entry:return positions
    xyz=np.frombuffer(positions,'<f4').reshape(-1,3).copy()
    xyz[:,1]+=entry[1]
    return xyz.tobytes()


def patch(slug,rows,missing):
    if slug not in ('crane','kasa','onsen'):return rows
    with (GAME/f'town/interior_data/{slug}.bin').open('rb') as f:
        plans=json.loads(f.read(struct.unpack('<I',f.read(4))[0]))
    for plan in plans:
        key,x,y,z,rx,rz=plan[:6]
        if key not in missing:continue
        if slug=='crane' and key in LEVELS:
            # A post occupies the midpoint. The genuine clear opening is
            # between neighbouring posts at 0 and +1.70, diameter 0.18 m.
            y=LEVELS[key]
            u,v,width=.85,0.,1.52
        elif slug=='onsen' and key=='13386':
            # Covered cold spring, approach beside the corner posts.
            x+=rx*4+rz*5.0
            z+=rz*4-rx*5.0
            rx,rz=rz,-rx
            u,v,width=0.,0.,1.4
        elif slug=='onsen' and key=='13556':
            # End bay of the platform canopy, on the opposite side
            # from the foot bath at u=-24.13.
            u,v,width=24.95,0.,1.45
        elif slug=='onsen' and key=='16619':
            u,v,width=0.,0.,3.2
        elif slug=='kasa' and key=='2409':
            # Round hearth. Enter through the two front pillars.
            u,v,width=0.,0.,2.4
        else:continue
        rows.append([key,x+rx*u+rz*v,y,z+rz*u-rx*v,rx,rz,width,0,'open'])
        missing.remove(key)
    return rows


if __name__=='__main__':
    bake()

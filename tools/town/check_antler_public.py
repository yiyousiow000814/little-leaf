"""Check the emitted geometry, survey fixtures and compressed room index for Deer Plain."""
from collections import defaultdict
from pathlib import Path
import json
import struct
import sys
import zlib

import numpy as np
from scipy.spatial import cKDTree

from antler_public import lamps, survey, triangles
from check_deertower import FOLDER, read


def baked(layer, owners):
    result = defaultdict(list)
    for i, stream in enumerate(read(layer)['streams']):
        with (FOLDER/f'{layer}{i:02}.bin').open('rb') as fp:
            for part,owner in stream:
                for j in range(4):
                    size, packed = struct.unpack('<II',fp.read(8))
                    if j or owner not in owners or part=='Sedge':
                        fp.seek(packed,1)
                    else:
                        data = zlib.decompress(fp.read(packed))
                        assert len(data)==size
                        result[owner].append(np.frombuffer(data,'<f4').reshape(-1,3))
    return {k:np.concatenate(v)[:,[0,2,1]] for k,v in result.items()}


def check(D):
    rooms, special = survey(D)
    houses = read('houses')
    out = baked('houses',set(rooms)|set(special))
    assert set(out)==(set(rooms)|set(special))-{342}
    assert 342 in read('town_traffic')['station_parts']
    out[342] = baked('town_traffic',{0})[0]
    keys = {str(k) for k in rooms}|{'2363_1'}
    raw = (FOLDER.parent/'interior_data/antler.bin').read_bytes()
    length = struct.unpack_from('<I',raw)[0]
    index = json.loads(raw[4:4+length])
    furn = json.loads((FOLDER.parent/'furnish/antler.json').read_bytes())
    assert keys <= {row[0] for row in index} and keys <= set(furn)
    for r in index:
        if r[0] in keys:
            payload = zlib.decompress(raw[4+length+r[8]:4+length+r[8]+r[9]])
            assert len(payload)==r[10] and r[12]>0
    lightset = houses['antler_lamps']
    nlamps = nfurn = 0
    for k,path in sorted(special.items()):
        j = json.loads(path.read_bytes())
        origin = np.array([*j['中心'],j['地面海拔']])
        tree = cKDTree(out[k])
        def check_vertices(v):
            deviation = tree.query(v.reshape(-1,3))[0].max()
            assert deviation < .002,(k,deviation)
        for _,tri,_ in triangles(path.with_suffix('.glb')):
            check_vertices(tri+origin)
        for a in j['家具']:
            offset = origin+[a['东'],a['南'],a['高']]
            c,s = np.cos(a['转']),np.sin(a['转'])
            for _,tri,_ in triangles(D.parent/'共用/家具'/(a['型号']+'.glb')):
                check_vertices(tri @ [[s,-c,0],[c,s,0],[0,0,1]]+offset)
            nfurn += 1
        for point in lamps(j):
            assert any(np.allclose(point,b,atol=.003,rtol=0) for b in lightset),point
            nlamps += 1
    print('Public interiors',len(keys),'special meshes',len(special),'furnishings',nfurn,'pendants',nlamps)


if __name__=='__main__':
    check(Path(sys.argv[1]))

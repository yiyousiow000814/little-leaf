"""Minimum vertical gap between baked wire centrelines and bridge triangles.
Prints east, south, soffit, wire centre height and vertical gap in metres.
"""
from pathlib import Path
import json
import numpy as np,shapely as sh,zlib,struct
terrain=Path('game/terrain')
high=terrain/'roadbridges'
rail=terrain/'rails'
table=json.loads((high/'index.json').read_bytes())
pages=json.loads((rail/'lines.json').read_bytes())
for number in [130,137,145,101,126,70]:
    name,shard,off,size,count,*bb=next(f for f in table if f[0]=='路'+str(number))
    with (high/('spans%02d.bin'%shard)).open('rb') as stream:
        stream.seek(off)
        raw=zlib.decompress(stream.read(size))
    n=struct.unpack_from('<I',raw)[0]
    pts=np.frombuffer(raw,'<f4',12*n,4).reshape(-1,4,3).astype(float)
    tris=pts[:,[0,1,2,0,2,3]].reshape(-1,3,3)
    origin=pts.mean((0,1))
    polys=sh.polygons(tris[:,:,[0,2]])
    use=sh.area(polys)>1.e-8
    tree=sh.STRtree(polys)
    low=999
    for row in pages:
        mid=np.array(row[:3])
        if np.linalg.norm(mid-origin)>510:continue
        shard,start,size=row[3:6]
        with (rail/('line_%02d.bin'%shard)).open('rb') as stream:
            stream.seek(start)
            raw=zlib.decompress(stream.read(size))
        lens=struct.unpack_from('<6I',raw)
        data=np.frombuffer(raw,'<f4',lens[5]//4,24+sum(lens[:5])).reshape(-1,16)
        m=data[:,:12].reshape(-1,3,4).astype(float)
        m=m[(np.abs(np.linalg.norm(m[:,:,0],axis=1)-.026)<1.e-5)&(np.linalg.norm(m[:,:,3]+mid-origin,axis=1)<100)]
        for r in m:
            p=r[:,3]+mid
            line=sh.LineString([p-r[:,1]/2,p+r[:,1]/2])
            # Shapely works in xy and uses z as an optional altitude.
            line=sh.LineString(np.array(line.coords)[:,[0,2,1]])
            for i in tree.query(line,predicate='intersects'):
                if not use[i]:continue
                section=line.intersection(polys[i])
                v=tris[i]
                proj=np.linalg.solve(np.column_stack([v[:,[0,2]]-v[0,[0,2]],np.ones(3)]),v[:,1])
                for x,z,y in section.coords:
                    underside=proj@np.array([x-v[0,0],z-v[0,2],1])
                    if underside-y<low:
                        low=underside-y
                        record=np.round([x,z,underside,y,low],4)
    assert .15 < low < 900, (name, low)
    print(name,record.tolist())

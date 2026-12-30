"""Lower existing Old City soil only where the pedestrian deck would intersect it."""
import struct
import sys
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates
import shapely as sh
from places import read
from old_public22 import write, REV
import through_walk as w

def main(dest):
    root=Path("game/terrain")
    key='13_13.bin'
    with (root/'atlas/full.bin').open('rb')as f:
        grid=read(f).reshape(2934,4668)
    with (root/'atlas'/key).open('rb')as f:
        lift=read(f).copy().reshape(-1)
    for patch in ['rooms/soil','rooms/thresholds','rooms/crossing56','outland/grade','terraces/soil','rooms/sill_grade','places/station_grade','elder/soil','places/station_fill','places/star_ground']:
        file=root/(patch+'.bin')
        if not file.exists():continue
        data=file.read_bytes()
        i=0
        while i<len(data):
            page,n=struct.unpack_from('<16sI',data,i);i+=20
            if page.rstrip(b'\0').decode()==key:
                rows=np.frombuffer(data,'<u4,<f4',n,i)
                lift[rows['f0']]=rows['f1']
            i+=8*n
    w.REV=REV
    db=w.Source()
    roads=db.read('旧城区/地图/道路高度.json')['道路']
    db.close()
    records=[]
    for idx in [86,88]:
        g=sh.LineString(roads[idx]['线形'])
        for x in range(10173,10221):
            for z in range(10183,10225):
                p=sh.Point(x,z)
                if p.distance(g)>roads[idx]['宽']/2+1.12:continue
                s=g.project(p)
                if s<3 or s>(33 if idx==86 else 40):continue
                ip=(z-9987)*769+x-9987
                target=g.interpolate(s).z-.118
                base=float(map_coordinates(grid,[[(z-3)/6],[(x-3)/6]],order=1)[0])
                if base+lift[ip]>target:
                    records.append((ip,target-base))
    print(len(records),'surveyed heights beneath the two paths')
    write(dest/'terrain/places/oldcity_grade.bin',struct.pack('<16sI',key.encode(),len(records))+np.array(records,dtype='<u4,<f4').tobytes())

if __name__=='__main__':main(Path(sys.argv[1]))

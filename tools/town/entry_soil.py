"""Final localized relief beneath first-floor thresholds. Never edits street meshes."""
import argparse
import csv
from pathlib import Path
import struct
import zlib

import numpy as np
import shapely as sh

from check_anchors import OUT, PLACES, entrances, ground, read, resources, verify


def protect(source,place):
    path=source/'共用/停车的地方/停车平台'/(place+'.json')
    pads=[sh.Polygon(row['平台']).buffer(0) for row in read(path)['平台']] if path.is_file() else []
    return sh.STRtree(pads), sh.STRtree([p.buffer(-.86) for p in pads])


def patch(source,slug,place,apply):
    meta,plans=verify(source,slug)
    # The surveyed parking slabs and their collision meshes remain intact.
    # Only soil under their outer lip can be recessed for the adjacent step.
    pads,cores=protect(source,place)
    _,before,origin=resources(slug)
    result=before.copy()
    changes=[]
    for key,h in plans.items():
        row=meta[key]
        a,b=row[4:6]
        for u,v,step in entrances(h):
            x=row[1]+u*a+v*b
            y=row[3]+u*b-v*a
            surface=ground(before,origin,x,y)
            base=row[2]+step
            if surface is None or surface<=base+.1:
                continue
            # Recess only vertices that support the body-width threshold, with
            # a short smooth shoulder. Heights below the sill never rise.
            i,j=int(x-origin[0]),int(y-origin[1])
            throat=sh.LineString([(x-a*.36,y-b*.36),(x+a*.36,y+b*.36)])
            delta=0
            for iy in range(max(0,j-2),min(before.shape[0],j+4)):
                for ix in range(max(0,i-2),min(before.shape[1],i+4)):
                    z=result[iy,ix]
                    if z<=base-.032:
                        continue
                    p,q=ix+origin[0],iy+origin[1]
                    tile=sh.Polygon([(p+1,q),(p,q+1),(p-1,q+1),(p-1,q),(p,q-1),(p+1,q-1)])
                    t=min(1.,tile.distance(throat)/.72)
                    if t>=1 or cores.query(sh.Point(p,q),predicate='intersects').size:
                        continue
                    result[iy,ix]=base-.032+(z-base+.032)*t*t*(3-2*t)
                    delta+=1
            changes.append([place,key,round(x,3),round(y,3),round(base,3),round(surface,3),
                            round(ground(result,origin,x,y),3),delta])
    changed=int(np.count_nonzero(result!=before))
    for pad in pads.geometries:
        x,y=pad.centroid.coords[0]
        assert ground(before,origin,x,y)==ground(result,origin,x,y),(slug,x,y)
    if changed and apply:
        path=OUT.parent/slug/'ground.bin'
        if not path.exists():
            path=OUT.parents[1]/'wheat'/('' if slug=='wheat' else slug)/'village.bin'
        data=path.read_bytes()
        start=8+struct.unpack_from('<I',data,4)[0] if path.name=='ground.bin' else 0
        size,n=struct.unpack_from('<II',data,start)
        end=start+8+n
        assert size==result.nbytes and zlib.decompress(data[start+8:end])==before.tobytes()
        packed=zlib.compress(result.tobytes(),6)
        path.write_bytes(data[:start]+struct.pack('<II',size,len(packed))+packed+data[end:])
        assert np.array_equal(resources(slug)[1],result)
    print(slug,changed,len(changes),[r[1] for r in changes if r[6]>r[4]+.1],flush=True)
    return changes


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('source',type=Path)
    cli.add_argument('output',type=Path)
    cli.add_argument('areas',nargs='+',choices=list(PLACES)+['star'])
    cli.add_argument('--apply',action='store_true')
    args=cli.parse_args()
    args.output.mkdir(exist_ok=True,parents=True)
    for area in args.areas:
        rows=patch(args.source,area,dict(PLACES,star='星川')[area],args.apply)
        if rows:
            with (args.output/(area+'.csv')).open('w',encoding='utf-8-sig',newline='') as out:
                writer=csv.writer(out,lineterminator='\n')
                writer.writerow(['地区','编号','x','y','门槛','原地形','新地形','调整格点'])
                writer.writerows(rows)

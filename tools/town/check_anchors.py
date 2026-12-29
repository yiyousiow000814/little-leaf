"""Reconcile #740 room frames, exterior anchors and sampled threshold heights."""
import csv
import json
import struct
import sys
import zlib
from pathlib import Path

import numpy as np

from interior_check import OUT, PLACES, verify


def read(path):
    return json.loads(path.read_bytes())


def resources(slug):
    folder=OUT.parent/slug
    town=(folder/'earth.json').exists()
    if town:
        settings=read(folder/'earth.json')
        sites=read(folder/'houses.json')['anchors']
    else:
        folder=OUT.parents[1]/'wheat'/('' if slug=='wheat' else slug)
        settings=read(folder/'village.json')
        sites=settings['anchors']
    with (folder/('ground.bin' if town else 'village.bin')).open('rb') as handle:
        if town:
            _,size=struct.unpack('<II',handle.read(8))
            handle.seek(size,1)
        count,size=struct.unpack('<II',handle.read(8))
        grid=np.frombuffer(zlib.decompress(handle.read(size)),dtype='<f4')
        assert grid.nbytes==count and np.isfinite(grid).all()
    w,h=settings['size']
    return sites,grid.reshape(h+1,w+1),settings['origin']


def ground(grid,origin,x,y):
    # Same diagonal as the game's HeightMapShape3D surface.
    u,v=x-origin[0],y-origin[1]
    if not (0<=u<grid.shape[1]-1 and 0<=v<grid.shape[0]-1):
        return None
    j,i=int(v),int(u)
    u,v=u-i,v-j
    a,b,c,d=map(float,(grid[j,i],grid[j,i+1],grid[j+1,i],grid[j+1,i+1]))
    return a+(b-a)*u+(c-a)*v+(a+d-b-c)*max(0,u+v-1)


def entrances(h):
    # Probe the designed opening rather than assuming the door is centered.
    doors=h.get('外观',{}).get('门',[])
    if isinstance(doors,list):
        for d in doors:
            if d.get('层',1)!=1 or d.get('面')!='S':
                continue
            if not isinstance(d['中'],(int,float)):
                continue
            yield d['中'],d.get('墙在',d.get('在',0)),d.get('底',0)
    else:
        for d in h['里面'][0].get('门',[]):
            if d.get('种')=='大门':
                yield *d['中'],0


def verify_region(source,slug,place,alerts):
    meta,plans=verify(source,slug)
    sites,grid,origin=resources(slug)
    furnished=read(OUT.parent/'furnish'/(slug+'.json'))
    assert meta.keys()==furnished.keys(),(slug,meta.keys()^furnished.keys())
    entries=raised=matched=outside=0
    for key,h in plans.items():
        row=meta[key]
        k=key.split('_')[0]
        if k not in sites and slug in ('canopy','wheat','leaf'):
            k=str(int(k)//100)
        if slug=='kasa' and str(h.get('号','')).endswith('b'):
            k=str(h['号'])[:-1]
        site=sites[k]
        if (slug,key)!=('leaf','13308'):
            assert abs(site[1]-row[2])<.001,(slug,key,site[1],row[2])
            matched+=1
        for u,v,step in entrances(h):
            x=row[1]+u*row[4]+v*row[5]
            y=row[3]+u*row[5]-v*row[4]
            surface=ground(grid,origin,x,y)
            sill=row[2]+step
            entries+=1
            if surface is None:
                outside+=1
                alerts.append([place,key,round(x,3),round(y,3),round(sill,3),'超出地形',''])
            elif surface-sill>.1:
                raised+=1
                alerts.append([place,key,round(x,3),round(y,3),round(sill,3),
                               round(surface,3),round(surface-sill,3)])
    return [place,slug,len(meta),matched,entries,raised,outside]


def write(path,header,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as out:
        writer=csv.writer(out,lineterminator='\n')
        writer.writerow(header)
        writer.writerows(rows)


if __name__=='__main__':
    output=Path(sys.argv[2])
    output.mkdir(parents=True,exist_ok=True)
    alerts=[]
    stats=[]
    for slug,place in dict(PLACES,star='星川').items():
        info=verify_region(sys.argv[1],slug,place,alerts)
        stats.append(info)
        print(*info,flush=True)
    write(output/'anchors.csv',['地区','场景','室内索引','同高外观','正门抽样','高差超过10cm','超出地形'],stats)
    write(output/'thresholds.csv',['地区','编号','x','y','地板及门槛','地形','高出米数'],alerts)
    print(np.array([row[2:] for row in stats]).sum(axis=0))
    if any(r[5] for r in stats):
        raise SystemExit(1)

"""Screen the world sidewalk mesh before and after the street overlays.
Run from repo root, python tools/country/walk_profile.py. Not a walkability test.
"""
from pathlib import Path
import functools
import json
import struct
import numpy as np
import places as core

@functools.lru_cache(None)
def archive(bank):
    path=core.ROOT/'terrain/places'/(bank+'.bin')
    b=path.read_bytes()
    head=4+struct.unpack_from('<I',b)[0]
    return json.loads(b[4:head]),b[head:]

def surfaces(p):
    for layer,path,names,head in core.sources(p,core.read_json(p)):
        if layer not in ('streets','village','island'): continue
        with path.open('rb') as fp:
            for _ in range(head): core.read(fp,False)
            for label,_ in names:
                off=fp.tell()
                walk=label in ('Sidewalk','Walk') or label.startswith('Walk_') or label=='ElfTrail' or (p.parent.name in ('breeze','coconut','kiln') and label=='SandRoad')
                pts=core.read(fp,walk)
                for _ in range(2 if head else 3):core.read(fp,False)
                if walk:
                    yield path.relative_to(core.ROOT).as_posix(),off,pts.reshape(-1,3,3)

def grade(path,key,v,name):
    index,data=archive(name)
    hit=index.get(path,{}).get(str(key))
    if not hit:return v
    pos,n,size=hit
    assert v.nbytes==size,(name,path,key,v.nbytes,size)
    out=v.copy()
    out[np.frombuffer(data,'<i4',n,pos)]=np.frombuffer(data,'<f4',9*n,pos+4*n).reshape(-1,3,3)
    return out

def trim(path,key,v,name):
    index,data=archive(name)
    hit=index.get(path,{}).get(str(key))
    if not hit:return v
    size,offset,count,runs=hit
    assert size==len(v),(name,path,key,size,len(v))
    return np.concatenate([v[i:j] for i,j in runs]+[np.frombuffer(data,'<f4',count*9,offset).reshape(-1,3,3)])

def paved(path,key,v):
    if path.startswith(('town/star/','town/fogport/')):
        v=grade(path,key,v,'tram_grade')
    for layer in ['street_fix','tactile_fix','crane_fix','motorway_fit']:
        v=grade(path,key,v,layer)
    v=trim(path,key,v,'reveals')
    if path.startswith('town/leaf/'):
        v=grade(path,key,v,'station_lane')
        for layer in ['station_edges','station_paving']:v=trim(path,key,v,layer)
    return v

def scores(v):
    n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
    area=np.abs(n[:,1])
    slope=np.hypot(n[:,0],n[:,2])/area.clip(min=.00001)
    return (area>.02)&(np.ptp(v[:,:,1],axis=1)>.08)&(slope>.15)

def places():
    return sorted((core.ROOT/'town').glob('*/earth.json'))+sorted((core.ROOT/'wheat').rglob('village.json'))+[core.ROOT/'shell/island.json']

def scan():
    for p in places():
        slug=p.parent.name
        total=high=damaged=fixed=0
        worst=None
        for path,key,a in surfaces(p):
            v=paved(path,key,a)
            hotspots=scores(v)
            total+=len(v)
            high+=int(hotspots.sum())
            if len(a)==len(v):
                before=scores(a)
                damaged+=int((hotspots&~before).sum())
                fixed+=int((before&~hotspots).sum())
            if np.any(hotspots):
                band=v[hotspots]
                diff=np.ptp(band[:,:,1],axis=1)
                at=diff.argmax()
                mark=(float(diff[at]),path,key,band[at].mean(0).tolist())
                if worst is None or worst[0]<mark[0]:worst=mark
        yield slug,[total,high,damaged,fixed,worst]

if __name__=='__main__':
    print(json.dumps(dict(scan()),indent=1))

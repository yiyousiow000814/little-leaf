"""Cross-check mounted lamp triangles and detailed game surfaces dumped by ../clear/facades.gd.
Call from the repo root with one argument: the directory containing faces.csv and faces.bin.
"""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0,'tools/country')
from lamp_wall_check import ARCHIVE,ROOT,local,model,heads


def collect(folder,walls):
    raw=np.memmap(folder/'faces.bin','<f4','r')
    geom=defaultdict(list)
    with (folder/'faces.csv').open(encoding='utf8') as f:
        for cell,kind,offset,n,ids in csv.reader(f):
            start=int(offset)//4
            v=raw[start:start+int(n)*3].reshape(-1,3,3)
            low=v.min(1)
            high=v.max(1)
            for i in ids.split():
                p=np.array(walls[i][:3])
                span=np.array([2.,1.5,2.])
                mask=((low<p+span)&(high>p-span)).all(1)
                if mask.any():geom[i].append(v[mask].copy())
    return {i:np.concatenate(parts) for i,parts in geom.items()}


def hit(src,tgt):
    """Segment/triangle intersections. Parallel coplanar contact is not a crossing."""
    p,q,r=src.transpose(1,0,2)
    orig=tgt[:,0]
    u=tgt[:,1]-orig
    v=tgt[:,2]-orig
    def dot(a,b):
        return (a*b).sum(1)
    hits=[]
    for a,c in [(p,q),(q,r),(r,p)]:
        vec=c-a
        h=np.cross(vec,v)
        det=dot(u,h)
        s=a-orig
        t=np.cross(s,u)
        with np.errstate(invalid='ignore',divide='ignore'):
            d=dot(v,t)/det
            beta=dot(s,h)/det
            gamma=dot(vec,t)/det
            m=(d>0)&(d<1)&(beta>=0)&(gamma>=0)&((beta+gamma)<=1)
            if m.any():hits.extend(a[m]+vec[m]*d[m,None])
    return hits


def main(folder):
    data=json.loads((ROOT/'world_lamps.json').read_bytes())
    walls=data['wall']
    rows={str(r[10]):r for r in data['new']+data['old']}
    bank=heads()
    geom=collect(folder,walls)
    with (ARCHIVE/'contact.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f)
        out.writerow(['编号','检测面数','穿过墙座的边面相交次数','墙座外相交次数'])
        for i,base in walls.items():
            r=rows[i]
            vs=bank[model(r,base)]*r[5]
            ts=local(base,geom[i])
            ix,jx=np.where(((vs.max(1)[:,None]>ts.min(1))&(vs.min(1)[:,None]<ts.max(1))).all(2))
            hits=hit(vs[ix],ts[jx])+hit(ts[jx],vs[ix])
            outside=sum(pt[0]>.052 for pt in hits)
            out.writerow([i,len(ts),len(hits)-outside,outside])
            assert hits and not outside,i


if __name__=='__main__':
    main(Path(sys.argv[1]))

"""Recheck the packed surface at 17657 after reveals and station edge replacement."""
import csv
import json
from pathlib import Path

import numpy as np

from station_edges import OUT, blocks


def surfaces():
    with (OUT / 'station_edges.bin').open('rb') as fp:
        records = json.loads(fp.read(int.from_bytes(fp.read(4), 'little')))
        bank = fp.read()
    chunks = {}
    for src, pos, key, v, _ in blocks():
        if src == 'town/leaf/streets00.bin' and pos == 8974397:
            # The kerb skirt was exposed along this return in the old mesh.
            line = v[2042:2053,2].copy()
        slot = records.get(src,{}).get(str(pos))
        if slot:
            count,start,n,runs = slot
            assert len(v)==count
            tail = np.frombuffer(bank, '<f4', n*9, start).reshape(-1,3,3)
            v = np.concatenate([v[i:j] for i,j in runs]+[tail])
        mask = (abs(v[:,:,0]-8937)<3)&(abs(v[:,:,2]-7120)<5)
        a,b,d = v.transpose(1,0,2)
        mask = mask.any(axis=1) & (np.cross(d-a,b-a)[:,1]>1e-6)
        if mask.any():
            chunks.setdefault(key,[]).append(v[mask])
    return line, {key:np.concatenate(value) for key,value in chunks.items()}


def check():
    line, faces = surfaces()
    records = []
    for i,(a,b) in enumerate(zip(line,line[1:]),1):
        mid = .5*(a+b)
        sides = []
        for layer in ('Paving','Sidewalk'):
            triangles = faces[layer]
            match = np.all(triangles==a,axis=2).any(1) & np.all(triangles==b,axis=2).any(1)
            assert match.sum()==1, (layer,i)
            tri = triangles[match][0]
            outside = tri.sum(axis=0)-a-b
            sides.append(np.cross(b-a,outside-a)[1])
        # Both surfaces must share the exact two endpoints and cover
        # opposite sides. A duplicate triangle cannot close this seam.
        assert sides[0]*sides[1]<0
        records.append([i,*np.round(mid[[0,2,1]],5),round(np.linalg.norm(b-a),5),0])

    points = np.linspace([8936.08,7118.73], [8937.27,7119.74], 121)
    t = np.concatenate([faces['Paving'], faces['Sidewalk']])
    a,b,c = t.transpose(1,0,2)
    local = np.stack([b-a,c-a],axis=-1)[:,[0,2]]
    uv = np.einsum('fij,fpj->fpi',np.linalg.inv(local),points-a[:,None,[0,2]])
    inside = (uv.min(2)>-1e-7)&(uv.sum(2)<1.0000001)
    assert inside.any(axis=0).all()
    h = a[:,1,None]+uv[:,:,0]*(b-a)[:,1,None]+uv[:,:,1]*(c-a)[:,1,None]
    height = np.where(inside,h,-np.inf).max(0)
    assert abs(np.diff(height)).max()<.004
    path = Path('docs/design/godot3d/homes/station16/curb')
    path.mkdir(parents=True,exist_ok=True)
    with (path/'seam.csv').open('w',encoding='utf-8-sig',newline='') as fp:
        writer = csv.writer(fp,lineterminator='\n')
        writer.writerow('段 中点东 中点南 中点海拔 长度米 断差毫米'.split())
        writer.writerows(records)
    print(len(records), 'shared edges,', len(points), 'samples, maximum increment (mm)',
          round(1000*abs(np.diff(height)).max(),3))


if __name__=='__main__':
    check()

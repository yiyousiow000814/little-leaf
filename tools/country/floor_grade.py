"""Trim turf at verified rectangular ground-floor planks, never a whole parcel.
Usage: python tools/country/floor_grade.py (requires the current surface bake).
"""
from collections import defaultdict
import csv,json, struct, zlib
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates
from transfer import read

root = Path('game/terrain')
out = Path('docs/design/godot3d/homes/walk')


def foundations(path):
    data = path.read_bytes()
    start = 4+int.from_bytes(data[:4], 'little')
    for plan in json.loads(data[4:start]):
        if path.stem == 'crane' and plan[0] == '13732':
            continue
        pos = start + plan[8]
        raw = zlib.decompress(data[pos:pos+plan[9]])
        offset = 4+int.from_bytes(raw[:4],'little')
        n = json.loads(raw[4:offset])[0][0]
        batch = np.frombuffer(raw,'<f4',n*20,offset).reshape(n,20)
        for slab in batch[(abs(batch[:,5]-.17)<.0001)&(abs(batch[:,7]+.085)<.0001)]:
            if abs(slab[2])+abs(slab[8])>.0001:
                continue
            w,h = abs(slab[0]),abs(slab[10])
            if min(w,h)<.5:
                continue
            key,x,y,z,a,b = plan[:6]
            yield key,x+slab[3]*a-slab[11]*b,z+slab[3]*b+slab[11]*a,y,a,b,w*.5,h*.5


def bake():
    pages = defaultdict(list)
    for path in sorted(Path('game/town/interior_data').glob('*.bin')):
        for box in foundations(path):
            _,cx,cz,_,a,b,w,h = box
            r = w+h+2
            for i in range(int((cx-r-3)//768),int((cx+r-3)//768)+1):
                for j in range(int((cz-r-3)//768),int((cz+r-3)//768)+1):
                    pages[i,j].append((path.stem,box))
    with (root/'atlas/full.bin').open('rb') as fp:
        base=read(fp).reshape(2934,4668)
    changes = {}
    records = {}
    for (i,j),rows in sorted(pages.items()):
        page = f'{i}_{j}.bin'
        p = root/'atlas'/page
        if not p.exists():
            continue
        with p.open('rb') as fp:
            layer=read(fp).reshape(769,769)
        x0,z0=3+i*768,3+j*768
        amended={}
        for area,(key,cx,cz,y,a,b,w,h) in rows:
            u,v = abs(a)*w+abs(b)*h+1, abs(a)*h+abs(b)*w+1
            if cx+u<x0 or cz+v<z0 or cx-u>x0+768 or cz-v>z0+768:continue
            x,z = np.mgrid[max(x0,int(cx-u)):min(x0+769,int(cx+u)+1),
                           max(z0,int(cz-v)):min(z0+769,int(cz+v)+1)]
            dx,dz=x-cx,z-cz
            inside=(np.abs(a*dx+b*dz)<=w+.38)&(np.abs(b*dx-a*dz)<=h+.38)
            x,z=x[inside],z[inside]
            if not len(x):
                continue
            before=map_coordinates(base,[(z-3)/6,(x-3)/6],order=1)+layer[z-z0,x-x0]
            # Large differences can be retaining walls or underground spaces.
            bad=(before>y+.001)&(before<=y+.24)
            if not np.any(bad & (before>y+.001)):
                continue
            for px,pz,old in zip(x[bad],z[bad],before[bad]):
                target=round(y-.032,4)
                pos=int(pz-z0)*769+int(px-x0)
                if pos in amended and amended[pos][0]<=target:
                    continue
                delta=float(layer[pz-z0,px-x0])+target-float(old)
                amended[pos]=(target,delta)
                records[px,pz]=[area,key,px,pz,round(float(old),4),target]
        if amended:
            changes[page]=sorted((p,d) for p,(_,d) in amended.items())
    out.mkdir(parents=True,exist_ok=True)
    with (out/'soil.csv').open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['district','house','mapX','mapY','before_m','after_m'])
        writer.writerows(records.values())
    with (root/'rooms/soil.bin').open('wb') as f:
        for page,items in changes.items():
            f.write(struct.pack('<16sI',page.encode(),len(items)))
            for row in items:
                f.write(struct.pack('<If',*row))
    print(len(records),len(changes),len(set(tuple(r[:2]) for r in records.values())))

if __name__=='__main__':
    bake()

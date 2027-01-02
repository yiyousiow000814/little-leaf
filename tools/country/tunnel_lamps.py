"""Sparse tunnel stations and light coordinates, from the shipped tunnel meshes.

Run with --pilot for one railway, ordinary road and split motorway only.
The extra lane in bore.json is the new Maple alignment. No track edits.
"""
import json
import struct
import sys
import zlib
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[2] / 'game/terrain/tunnels'
routes = json.loads((ROOT/'bore.json').read_bytes())
pilot = '--pilot' in sys.argv
if pilot:
    routes = [routes[i] for i in (16,30,46)]

# Match the 52 x 25 cm luminous panels in tunnels.py, not the portal sconces.
lights = []
with (ROOT/'stone.bin').open('rb') as src:
    for off, size, n, *_ in json.loads((ROOT/'blocks.json').read_bytes()):
        src.seek(off)
        raw = np.frombuffer(zlib.decompress(src.read(size)), '<f4')
        pos = raw[:3*n].reshape(-1,3)
        rgb = raw[6*n:].reshape(-1,4)
        mask = (rgb[:,3]>.99) & (abs(rgb[:,1]-223/255)<.001)
        lights.extend(pos[mask])
# Some of the six faces are in a neighbouring stream page.
p = np.array(lights)
tree = cKDTree(p)
centres = []
used = np.zeros(len(p), bool)
for i, point in enumerate(p):
    if used[i]:
        continue
    ids = tree.query_ball_point(point,.7)
    assert len(ids)==36
    used[ids] = True
    centres.append(p[ids].mean(0))
centres = np.array(centres)

# 32 m world pages, sampled each metre. A one-texel border supports filtering.
keys = set()
lines = []
for i,route in enumerate(routes):
    a = np.array(route)
    v = np.diff(a[:,:2],axis=0)
    lengths = np.linalg.norm(v,axis=1)
    assert min(lengths) > .01
    s = np.r_[0,lengths.cumsum()]
    for i, length in enumerate(lengths):
        lines.append([*a[i],*v[i],a[i+1,2]-a[i,2],s[i],s[-1]])
    for dx in [-18,0,18]:
        for dz in [-18,0,18]:
            keys.update(map(tuple,((a[:,:2]+[dx,dz])//32).astype(int)))
line = np.array(lines)
track = cKDTree(line[:,:2]+line[:,4:6]/2)
near = track.query(centres[:,[0,2]])[1]
valid = (np.linalg.norm(line[near,:2]-centres[:,[0,2]],axis=1)<line[near,3]+4)
valid &= abs(centres[:,1]-line[near,2]-2.905)<1.5
if pilot:
    centres = centres[valid]
lamps = cKDTree(centres)

index = np.zeros((512,1024),'<f4')
# Three highway/road bores cross another line at a different elevation.
# Reserve additional tiles only near those overlaps. The signed page ID
# indicates an adjacent level. Filtering never mixes the two floors.
sheet = np.zeros((((len(keys)+96)//32)*34,32*34,4),'<f2')
grid = np.indices((34,34))[::-1].reshape(2,-1).T-.5
num = 0
for x,z in sorted(keys):
    pts=grid+[x*32,z*32]
    indices=track.query_ball_point([x*32+16,z*32+16],43.)
    if not indices:continue
    local=line[indices]
    lo=local[:,2].min()
    hi=local[:,2].max()
    layers=[local]
    if hi-lo>8:
        heights=np.sort(local[:,2])
        cut=1+np.argmax(np.diff(heights))
        if heights[cut]-heights[cut-1]>4:
            layers=[local[local[:,2]<heights[cut]],local[local[:,2]>=heights[cut]]]
    index[z,x]=(num+1)*(1 if len(layers)==1 else -1)
    for lines_here in layers:
        near=cKDTree(lines_here[:,:2]+lines_here[:,4:6]/2)
        r=lines_here[near.query(pts,k=min(4,len(lines_here)) if len(lines_here)>1 else [1])[1]]
        v=r[:,:,4:6]
        delta=pts[:,None]-r[:,:,:2]
        length=np.linalg.norm(v,axis=2)
        t=np.clip((delta*v).sum(2)/length**2,0,1)
        distance=np.linalg.norm(delta-v*t[:,:,None],axis=2)
        best=(np.arange(len(pts)),(distance-r[:,:,3]).argmin(1))
        loc=r[:,:,7]+length*t
        depth=np.minimum(loc,r[:,:,8]-loc)[best]
        bed=(r[:,:,2]+r[:,:,6]*t)[best]
        mask=np.minimum(r[:,:,3][best]+1.8-distance[best],depth)
        # Encode the nearest physical fixture as an index, not a gradient.
        ids=lamps.query(np.column_stack([pts[:,0],bed+2.905,pts[:,1]]))[1]
        data=np.stack([bed,mask,depth,ids],axis=1)
        y0,x0=divmod(num,32)
        sheet[y0*34:y0*34+34,x0*34:x0*34+34]=data.reshape(34,34,4)
        num+=1
sheet=sheet[:((num+31)//32)*34]
assert len(centres)<2048 and np.isfinite(sheet).all()
with (ROOT/'lamps.bin').open('wb') as dst:
    dst.write(struct.pack('<II',len(centres),len(sheet)))
    dst.write(centres.astype('<f4').tobytes())
    dst.write(zlib.compress(index.tobytes()+sheet.tobytes(),6))
print(len(routes),'bores',len(centres),'lamps',len(keys),'tiles')

# End skirts at the roof, not on the running surface. Keep pre-existing
# district corrections. Both neighbours use the same grid edge vertices.
seams = {tuple(p) for p in json.loads((ROOT/'seams.json').read_bytes())}
for route in routes:
    for x,z,y,w in route:
        for k,(a,b) in enumerate(((x,z),(z,x))):
            edge=3+round((a-3)/96)*96
            radius=w+3
            if abs(edge-a)>radius:
                continue
            reach=int(np.ceil(np.sqrt(radius**2-(edge-a)**2)))
            for j in range(int(b)-reach,int(b)+reach+2):
                seams.add((edge,j) if k==0 else (j,edge))
(ROOT/'seams.json').write_bytes((json.dumps(sorted(seams),separators=(',',':'))+'\n').encode())
print(len(seams),'edge vertices')

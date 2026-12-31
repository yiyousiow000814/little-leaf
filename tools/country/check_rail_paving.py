"""Screen road and approach triangles against the sleeper consist on the baked railway.
Use the actual tie transforms. A 0.8 m slice overlaps adjacent ties. This
checks road clearance, not vegetation, station props or every moving pose.
"""
from pathlib import Path
import json
import struct
import zlib

import numpy as np
from scipy.spatial import cKDTree

ROOT = Path('game/terrain')


def unpack(path, offset, length):
    with path.open('rb') as stream:
        stream.seek(offset)
        return zlib.decompress(stream.read(length))


def sleepers():
    rail = ROOT/'rails'
    segments = []
    for x,y,z,shard,start,size,*_ in json.loads((rail/'lines.json').read_bytes()):
        raw = unpack(rail/f'line_{shard:02d}.bin', start, size)
        sizes = struct.unpack_from('<6I', raw)
        data = np.frombuffer(raw, '<f4', sizes[4]//4, 24+sum(sizes[:4])).reshape(-1,16)
        m = data[:,:12].reshape(-1,3,4).astype(float)
        lengths = np.linalg.norm(m, axis=1)
        tie = (abs(lengths[:,0]-.25)<.001) & (abs(lengths[:,1]-.21)<.001)
        m = m[tie]
        m[:,:,3] += (x,y+.265,z)
        segments.append(m)
    return np.concatenate(segments)


def sections():
    p = ROOT/'paving'
    for name,x,z,X,Z,off,size,_,count in struct.iter_unpack('<4s4f4I',(p/'index.bin').read_bytes()):
        name = name.rstrip(b'\0').decode()
        def road():
            raw = unpack(p/(name+'.bin'),off,size)
            vertices = np.frombuffer(raw,'<f4',count*3).reshape(-1,3)
            index = np.frombuffer(raw,'<i4',offset=count*20).reshape(-1,3)
            return vertices[index]
        yield name, (x,z,X,Z), road
    p = ROOT/'roadbridges'
    for source in ['index','west22']:
        for name,shard,off,size,_,x,_,z,X,_,Z,*_ in json.loads((p/(source+'.json')).read_bytes()):
            def bridge():
                raw = unpack(p/f'spans{shard:02d}.bin',off,size)
                n = struct.unpack_from('<I',raw)[0]
                v = np.frombuffer(raw,'<f4',12*n,4).reshape(-1,4,3)
                return v[:,[0,1,2,0,2,3]].reshape(-1,3,3)
            yield name, (x,z,X,Z), bridge


def overlaps(t, half):
    # Box axes, triangle normal and nine edge/axis cross products.
    hits = ((t.min(1)<=half)&(t.max(1)>=-half)).all(1)
    e = t - np.roll(t,1,axis=1)
    def axis(n):
        d = (t*n[:,None,:]).sum(2)
        r = abs(n)@half
        return (d.min(1)<=r)&(d.max(1)>=-r)
    hits &= axis(np.cross(e[:,0],e[:,1]))
    for normal in np.eye(3):
        for side in range(3):
            hits &= axis(np.cross(e[:,side],normal))
    return hits


def main():
    m = sleepers()
    centres = m[:,:,3].copy()
    tree = cKDTree(centres[:,[0,2]])
    half = np.array([.40,2.01,1.83])
    centres[:,1] += 2.34
    side = m[:,:,(0,2)].copy()
    side[:,1,:] = 0.
    side /= np.linalg.norm(side,axis=1)[:,None,:]
    basis = np.stack([side[:,:,0],np.broadcast_to([0,1,0],centres.shape),side[:,:,1]],axis=-1)
    problems = set()
    checked = 0
    for name,(x,z,X,Z),read in sections():
        mid = np.array([(x+X)/2,(z+Z)/2])
        if not tree.query_ball_point(mid,np.hypot(x-X,z-Z)/2+2.):continue
        tri = read()
        checked += len(tri)
        lo,hi = tri.min(1),tri.max(1)
        mid = (lo+hi)*.5
        radius = np.linalg.norm((hi-lo)[:,[0,2]],axis=1)*.5+1.89
        dist,_ = tree.query(mid[:,[0,2]],distance_upper_bound=radius.max())
        use = np.flatnonzero(dist<=radius)
        if not len(use):continue
        pairs = tree.query_ball_point(mid[use][:,[0,2]],radius[use])
        at = np.repeat(use,[len(p) for p in pairs])
        tie = np.concatenate(pairs).astype(int)
        keep = (hi[at,1]>centres[tie,1]-half[1])&(lo[at,1]<centres[tie,1]+half[1])
        at,tie = at[keep],tie[keep]
        if not len(at):continue
        t = (tri[at]-centres[tie,None,:])@basis[tie]
        hit = np.unique(tie[overlaps(t,half)])
        if len(hit):
            problems.update(hit.tolist())
            print(name,len(hit),centres[hit[0]].round(2),centres[hit[-1]].round(2))
    print('Rail slices',len(m),'road triangles',checked,'flagged slices',len(problems))
    assert not problems


if __name__ == '__main__':
    main()

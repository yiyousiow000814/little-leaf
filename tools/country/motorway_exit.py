"""Cut only the motorway terminal. Run after tools/country/roadbridges.py."""
from io import BytesIO
from pathlib import Path
import sys
import struct
import zlib
import subprocess

import numpy as np
from scipy.ndimage import map_coordinates

import motorgrade as mg
from places import read

BASE = '3c06156ad4a49422c8a6976bf5ba73fe72da700b'
LAND = Path('game/terrain/atlas')


def trim_blades(i,j,p):
    # Grass was distributed before the cut. Only suppress foliage growing
    # directly into the two tapered lanes, leaving the banks unaffected.
    path=LAND.parent/'cover'/'pages'/f'{i}_{j}.bin'
    blob=path.read_bytes()
    scale=struct.unpack_from('<I',blob)[0]
    mask=np.frombuffer(zlib.decompress(blob[4:]),np.uint8).reshape(768*scale,768*scale,4).copy()
    a,b=np.mgrid[0:scale,0:scale]
    samples=(p[:,None,:]+(np.column_stack([a.ravel(),b.ravel()])+.5)/scale).reshape(-1,2)
    dist,idx=mg.tree.query(samples)
    s=mg.nodes[idx]
    r=np.clip((s-40200.)/72.,0.,1.)
    keep=(s>=39900.) & (dist<14.1-8.69*r*r*(3.-2.*r))
    x,z=np.floor((samples[keep]-[i*768+3,j*768+3])*scale).astype(int).T
    ok=(x<mask.shape[1])&(z<mask.shape[0])
    if np.any(mask[z[ok],x[ok],1]):
        print('trim',path,np.count_nonzero(mask[z[ok],x[ok],1]))
        mask[z[ok],x[ok],1]=0
        path.write_bytes(blob[:4]+zlib.compress(mask.tobytes(),6))


def main(folder):
    mg.configure(folder)
    assert mg.elevation[-1] == 39.9
    with (LAND/'full.bin').open('rb') as f:
        heights=read(f).reshape(2934,4668)
    for i in (31,32):
        for j in (17,18):
            target=LAND/f'{i}_{j}.bin'
            if not target.exists():
                continue
            x0,z0=3+i*768,3+j*768
            x,z=np.mgrid[max(24240,x0):min(24625,x0+769),max(13570,z0):min(13885,z0+769)]
            p=np.column_stack([x.ravel(),z.ravel()])
            if not len(p):
                continue
            backup=subprocess.check_output(['git','show',f'{BASE}:{target.as_posix()}'])
            f=BytesIO(backup)
            lift=read(f).copy().reshape(769,769)
            h=map_coordinates(heights,(p[:,::-1].T-3)/6.,order=1)+lift[(p[:,1]-z0),(p[:,0]-x0)]
            terrain=mg.grade(*p.T,h)
            # Fade the excavation down to the width of the two-lane link.
            dist,index=mg.tree.query(p)
            s=mg.nodes[index]
            r=np.clip((s-40200.)/72.,0.,1.)
            radius=14.6-8.5*r*r*(3.-2.*r)
            fade=np.clip((radius+13.4-dist)/12.8,0.,1.)
            fade[s<39900]=0.
            delta=(terrain-h)*fade*fade*(3.-2.*fade)
            keep=delta<-.001
            if not np.any(keep):
                continue
            trim_blades(i,j,p)
            x,z=p[keep].T
            print(target,len(x),x.min(),x.max(),z.min(),z.max(),delta.min())
            lift[z-z0,x-x0]+=delta[keep]
            raw=lift.astype('<f4').tobytes()
            packed=zlib.compress(raw,2)
            target.write_bytes(struct.pack('<II',len(raw),len(packed))+packed+f.read())


if __name__ == '__main__':
    main(Path(sys.argv[1]))

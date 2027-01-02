"""Fit narrow service entries. Run after entries, yard and passage corrections."""
from pathlib import Path
from functools import lru_cache
import json
import numpy as np
import doorway_walk as dw
from entry_audit import decode
from entry_finish import encode

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT/'game'
PLACES = GAME/'terrain/places'
TARGET = PLACES/'corridors.bin'

@lru_cache(None)
def index():
    f = TARGET.open('rb')
    _, tables = dw.header(f)
    return f, f.tell(), {k: dict(zip(v[::2],v[1::2])) for k,v in tables.items()}

def patch(file, pos, v):
    return dw.apply(v, index(), file, pos)


def corrected(mesh, ops):
    remove, insert = ops
    mask = np.ones(len(mesh),bool)
    for a,b in zip(remove[::2], remove[1::2]):
        mask[a:b] = False
    return np.concatenate([mesh[mask]] + [p for tag,p in insert if tag < 0])


def inputs(region, keys):
    gates, wall = decode(PLACES/'entries'/(region+'.bin'), True)
    planes = [r for r in gates if r[0] in keys]
    gardens = [decode(PLACES/(n+'.bin'), True)[1] for n in ['yard_fix','passage']]
    for layer in ('houses','yards'):
        if region == 'crane' and layer == 'yards':
            continue
        folder = GAME/'town'/region
        batches = json.loads((folder/(layer+'.json')).read_bytes())['streams']
        for j, labels in enumerate(batches):
            path = folder/(layer+'%02d.bin'%j)
            with path.open('rb') as f:
                for mat, owner in labels:
                    addr = path.relative_to(GAME).as_posix(), f.tell()
                    if layer == 'houses' and str(owner) not in keys:
                        for _ in range(4):
                            f.seek(int.from_bytes(f.read(8)[4:], "little"),1)
                        continue
                    data = np.concatenate([np.frombuffer(dw.packet(f),'<f4').reshape(-1,3,m)
                                           for m in (3,3,4)],axis=2)
                    assert not dw.packet(f)
                    for ops in ([wall] if layer=='houses' else gardens):
                        if addr in ops:
                            data = corrected(data, ops[addr])
                    for r in planes:
                        k, x, y, z, c, s = r[:6]
                        origin = [x,y,z]
                        basis = np.array([[c,0,s],[0,1,0],[s,0,-c]])
                        p = (data[:,:,:3] - origin) @ basis.T
                        window = ((p.min(1)<[1.5,1.82,.2])&(p.max(1)>[-1.88,.02,-1.45])).all(1)
                        if window.any():
                            yield k,addr,mat,str(owner),data,p,window,origin,basis

def build():
    patches = {}
    for region, keys in [('canopy', {'15415','15443'}),('crane',{'208','210'})]:
        for key, addr, mat, owner, data, p, window, origin, basis in inputs(region,keys):
            if key not in {'15415','15443','210'}:
                continue
            q = p.copy()
            u,h,d = q.transpose(2,0,1)
            if key == '210':
                if owner == '208' and mat in {'Windows','Walls'}:
                    # Recess the sill of the ground floor window into its reveal.
                    sel = ((p.min(1)>[-2.5,1.08,-.50]) & (p.max(1)<[-.1,2.46,-.20])).all(1)
                    d[sel] = -.462 + (d[sel]+.46)*.20
                elif owner == '210' and mat == 'Walls':
                    # Flush jamb above the existing ashlar sill.
                    sel = ((p.min(1)>[-.61,-.01,-.11]) & (p.max(1)<[.61,2.29,.14])).all(1)
                    d[sel] = .04 + (d[sel]+.09)*.4
                else:
                    continue
            elif owner == key and mat == 'Walls':
                # Store the split logs as one stack against the longer wall.
                sel = ((p.min(1)>[-.78,-.01,-.47]) & (p.max(1)<[1.13,.95,.02])).all(1)
                assert sel.sum() > 350
                # The door cutter left only the ends. Recover the *whole*
                # stack from the old stream before moving it along the wall.
                with (GAME/addr[0]).open('rb') as source:
                    source.seek(addr[1])
                    intact = np.concatenate([np.frombuffer(dw.packet(source),'<f4').reshape(-1,3,m)
                                             for m in (3,3,4)],axis=2)
                local = (intact[:,:,:3]-origin) @ basis.T
                logs = ((local.min(1)>[-.78,-.01,-.47]) & (local.max(1)<[1.13,.95,.02])).all(1)
                assert logs.sum()==600
                stack = intact[logs].copy()
                stack[:,:,:3] += 1.50*basis[0]
                spans = np.flatnonzero(np.diff(np.r_[0,sel,0])).tolist()
                patches[addr] = spans,[(-1,stack)]
                print(key,owner,mat,len(stack))
                continue
            elif owner == key and mat in {'Timber','Stone'}:
                # Flush-cut the projecting tips of the interlocking corner logs.
                sel = (u < -.81) & (u > -1.34) & (d < -.015) & (d > -.27)
                d[sel] = -.015 + .16*(d[sel]+.015)
            elif key=='15443' and mat=='Shrubs':
                # Shorten the end of the hedge only, retaining its natural return.
                sel = (u>-.88)&(u<-.83)&(d>-.68)&(d<-.01)&(h>-.52)&(h<1.05)
                u[sel] = -1.66
                # Return the other hedge end beyond the relocated woodpile.
                flank = (u>.82)&(u<2.65)&(d>-.68)&(d<-.01)&(h>-.52)&(h<1.05)
                u[flank] = 2.67 + .487*(u[flank]-.85)
            else:
                continue
            mask=(q!=p).any(axis=(1,2))
            if not mask.any():
                continue
            changed = data[mask].copy()
            changed[:,:,:3] = q[mask]@basis + origin
            spans = np.flatnonzero(np.diff(np.r_[0,mask,0])).tolist()
            patches[addr] = spans,[(-1,changed)]
            print(key,owner,mat,len(changed))
    assert len(patches) == 10
    import kasa_eaves
    kasa_eaves.apply(inputs,patches)
    import wheat_sills
    wheat_sills.hedge(patches)
    # The outer two treads of 1589 span the service entry at 1590.
    # The street rises another 16 cm under their edge. Bring the
    # underside up slightly and keep the post on the last tread.
    for key,addr,mat,owner,data,p,window,origin,basis in inputs('leaf',{'1589','1590'}):
        if key!='1590' or owner!='1589' or mat!='Stone':continue
        assert addr==('town/leaf/houses00.bin',27175857)
        fixed=data.copy()
        u,h,d=p.transpose(2,0,1)
        bottom=(u> -1.31)&(u<.36)&(d> -1.67)&(h>=1.445)&(h<1.96)
        fixed[:,:,1][bottom]+=np.clip((1.96-h[bottom])*.55,0,.112)
        sel=bottom.any(axis=1)
        spans = np.flatnonzero(np.diff(np.r_[0,sel,0])).tolist()
        patches[addr]=spans,[(-1,fixed[sel])]
    tmp = TARGET.with_suffix(".tmp")
    tmp.write_bytes(encode([],patches))
    tmp.replace(TARGET)

if __name__ == "__main__":
    build()

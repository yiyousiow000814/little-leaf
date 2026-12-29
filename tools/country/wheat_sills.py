"""Dress three Wheat hillside service entrances without moving their gates."""
import numpy as np


def hedge(patches):
    from entry_corridor import corrected, GAME, PLACES, decode, dw
    gate=next(r for r in dw.entrances('wheat')[0] if r[0]=='11065' and r[4]<0)
    origin=gate[1:4]
    a,b=gate[4:6]
    basis=np.array([[a,0,b],[0,1,0],[b,0,-a]])/np.array([[np.hypot(a,b)],[1.],[np.hypot(a,b)]])
    addr=('wheat/village.bin',11943514)
    with (GAME/addr[0]).open('rb') as fp:
        fp.seek(addr[1])
        mesh=np.concatenate([np.frombuffer(dw.packet(fp),'<f4').reshape(-1,3,n)
                             for n in (3,3,4)],axis=2)
    mesh=corrected(mesh,decode(PLACES/'passage.bin',True)[1][addr])
    local=(mesh[:,:,:3]-origin)@basis.T
    # Shorten the hedge and its two inner twig rails at the stair landing.
    select=((local.min(1)>[-4.22,-1.15,-1.89])&(local.max(1)<[1.16,.9,-1.1])).all(1)
    mask=select
    q=local[mask]
    assert len(q)>100 and addr not in patches
    q[:,:,0]=-4.20+(.622*(q[:,:,0]+4.20))
    q[:,:,1]-=.16*np.clip((q[:,:,0]+3.6)/2.6,0,1)
    part=mesh[mask].copy()
    part[:,:,:3]=q@basis+origin
    spans=np.flatnonzero(np.diff(np.r_[0,mask,0])).tolist()
    patches[addr]=spans,[(-1,part)]
    print("Entrance hedge",len(part))

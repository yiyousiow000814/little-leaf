"""Blend the thatch arch over both Kasa rear rooms up to standing height.
Run after passage.bin. Patches affect the actual snow, not just the capsule.
"""
import numpy as np


def ramp(x):
    a=np.clip(x,0.,1.)
    return a*a*(3.-2.*a)


def apply(inputs,patches):
    count=0
    for key,addr,mat,owner,data,p,window,origin,basis in inputs('kasa',{'284','2841','292','2921'}):
        if key not in {'2841','2921'} or mat not in ('Thatch','SnowDrift'):
            continue
        q=p.copy()
        u,h,v=q.transpose(2,0,1)
        # Keep the roof and snow mantle together with the same deformation.
        # The main house eave also crosses over its attached store.
        eave=ramp((2.52-np.abs(u))/1.66)*ramp((3.84-np.abs(v+.46))/2.17)
        h+=1.12*eave*ramp((h-.56)/.56)*ramp((4.98-h)/2.2)
        if mat=='SnowDrift':
            # Shovel the central approach. Leave low snow on the shoulders.
            spine=ramp((1.47-np.abs(u))/.82)*ramp((3.17-np.abs(v+.82))/1.38)
            h-=np.maximum(0.,h+.13)*spine*ramp((.73-h)/.16)
        mask=(q!=p).any(axis=(1,2))
        changed=data[mask].copy()
        changed[:,:,:3]=q[mask]@basis+origin
        spans=np.flatnonzero(np.diff(np.r_[0,mask,0])).tolist()
        assert addr not in patches and mask.any()
        patches[addr]=spans,[(-1,changed)]
        count+=1
    assert count==4

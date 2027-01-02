"""Seat the footpath at 12311 beneath the existing eave, preserving parking."""
from pathlib import Path
import struct
import numpy as np
from places import ROOT, OUT, read
atlas = ROOT / 'terrain/atlas'
with (atlas/'full.bin').open('rb') as f:
    dem=read(f).reshape(2934,4668)
with (atlas/'8_9.bin').open('rb') as f:
    lifts=read(f).reshape(769,769)
changes=[]
for z in range(7105,7113):
    for x in range(6511,6522):
        u=(6520.60224-x)*.92528+(7110.37862-z)*.37929
        d=(x-6520.60224)*.37929+(7110.37862-z)*.92528
        if not (1.0 < u < 8.35 and -.75<d<2.25):
            continue
        i,j=x-6147,z-6915
        a,b=(x-3)%6/6,(z-3)%6/6
        c,r=(x-3)//6,(z-3)//6
        h=(1-b)*((1-a)*dem[r,c]+a*dem[r,c+1])+b*((1-a)*dem[r+1,c]+a*dem[r+1,c+1])
        old=h+lifts[j,i]
        new=min(old,75.075+.011*u+.46*max(d-1.27,0.)+.48*max(u-7.6,0.))
        # The original corner at (6513,7107) poked through the edge
        # of the car apron where the walkway turns inward.
        if (x,z)==(6513,7107):
            new=min(new,75.204)
        if new < old-.005:
            print(x,z,'%.3f %.3f %.3f'%(old,new,new-old),sep=',')
            changes.append((j*769+i,new-h))
with (OUT/'luoyu_grade.bin').open('wb') as f:
    f.write(struct.pack('<16sI',b'8_9.bin',len(changes)))
    for pair in changes:
        f.write(struct.pack('<If',*pair))

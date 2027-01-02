"""Sweep leaves, handles and jambs in the immutable #740 plan. Run at repo root."""
from pathlib import Path
import json
import struct
import sys

import numpy as np
import shapely as sh
sys.path.insert(0,str(Path('tools/country').resolve()))
from star_hospital import HOME, TARGET, footprint


def test():
    raw=TARGET.read_bytes()
    meta=json.loads(raw[4:4+struct.unpack_from('<I',raw)[0]])
    assert len(meta)==len(HOME['里面'])==9
    n=0
    for floor,rows in zip(HOME['里面'],meta):
        walls=sh.union_all([footprint(layer) for layer in floor['墙'] if layer['底']<2.1])
        fixed=walls.union(sh.union_all([sh.box(*f['范围']) for f in floor['家具']+floor['楼梯']]))
        sweeps=[]
        for u,h,z,r,width,_,kind,sign,direction,thick in rows:
            if kind:continue
            tangent=np.array([0,1]) if r else np.array([1,0])
            normal=np.array([-tangent[1],tangent[0]])
            center=np.array([u,-z])
            pivot=center-tangent*sign*(width*.5-.042)
            a=np.deg2rad(np.arange(91))[:,None]
            x=np.cos(a)*sign*tangent+np.sin(a)*direction*normal
            y=np.cos(a)*direction*normal-np.sin(a)*sign*tangent
            # Handle is asymmetric on the spindle. Enclose both levers.
            leaves=[]
            for start,end,depth in [(-.026,width-.058,.02),(width-.271,width-.143,.08)]:
                corners=np.stack([pivot+x*long+y*short for long in [start,end] for short in [-depth,depth]],axis=1)
                leaves.append(sh.union_all(sh.convex_hull(sh.multipoints(corners))))
            # End jambs project eight millimetres into the clear opening.
            for side in [-1,1]:
                mid=center+side*tangent*(width*.5+.035)
                bound=np.abs(tangent*.043)+np.abs(normal*(thick*.5+.02))
                fixed=fixed.union(sh.box(*(mid-bound),*(mid+bound)))
            sweeps.append(sh.union_all(leaves))
            n+=1
        sh.prepare(fixed)
        for i,sweep in enumerate(sweeps):
            assert not sh.intersects(fixed,sweep),(floor['地板高'],i,sweep.bounds)
            assert not any(sweep.intersects(other) for other in sweeps[:i]),(floor['地板高'],i)
    print('Sweep checks',n,'leaves at 91 angles each')
    assert n==345


if __name__=='__main__':
    test()

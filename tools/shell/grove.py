"""Palm meshes shared by groves. XY follows the survey, Z points up."""
import csv
from math import sin,cos,pi,tau
from pathlib import Path
from random import Random

import shapely as sh
from mesh import Frame,shade

def frond(f,length,lift,colour,rng,steps):
    twist=rng.uniform(-.15,.15)
    def spine(t):
        return (length*t,twist*length*sin(t*pi),length*t*(lift+1.06*(1-t)))
    for j in range(steps):
        a=j/steps
        b=(j+1)/steps
        c=shade(colour,rng.uniform(.91,1.08))
        for side in (-1,1):
            def edge(t,slit):
                w=max(0,sin(t*pi))**.64
                x,y,z=spine(t)
                return (x+length*w*(.11+slit),y+side*w*length*.158,z-length*w*(.124+slit))
            f.q(spine(a),spine(b),edge(b,-.005),edge(a,.023),c)

def prototype(index):
    rng=Random(767+index)
    f=Frame(key='Grove'+str(index))
    lean=.39+.16*index
    def center(t):
        return (lean*t*(1.75-.75*t),.21*sin(t*pi),t*8)
    for i in range(12):
        t=i/12
        f.rod(center(t),center(t+1/12),.233-.107*t,rng.choice(['a07a56','937051','896a4d']),.216-.106*t,7)
    f.rod((0,0,-.53),center(.17),.345,'83644a',.214,8)
    c=Frame(*center(1),key='GroveLeaf'+str(index))
    for j in range(15):
        tilt=j/14
        leaf=c.sub(0,0,0,2.4*j+rng.uniform(-.14,.14))
        frond(leaf,(4-.8*tilt**4)*rng.uniform(.93,1.03),tilt*1.05-.74,
              shade(rng.choice(['69983e','438757','85a84a','569447']),.72+.49*tilt),rng,10)
    for j in range(3):
        c.ball(.23*cos(2*j),.23*sin(2*j),-.23,.192,'b38339',1,1.35,5)

def plant(ground,avoid,obstacles):
    rng=Random(685)
    for variant in range(8):prototype(variant)
    with (Path(__file__).parent/'plans'/'grove.csv').open() as src:
        rows=[tuple(map(float,row)) for row in list(csv.reader(src))[1:]]
    assert len(rows)==685
    clearance=sh.distance(sh.points([row[:2] for row in rows]),avoid)
    assert clearance.min()>=2,clearance.min()
    points=sh.points([row[:2] for row in rows])
    dense=sh.STRtree(points).query(points,predicate="dwithin",distance=12)
    from collections import Counter
    density=Counter(dense[0])
    saplings=set()
    i=rng.randrange(5)
    while i<len(rows):
        saplings.add(i)
        i+=rng.choice((5,6))
    transforms=[]
    for i,(x,y,width) in enumerate(rows):
        h=ground(x,y)
        ht=rng.uniform(5.,6.25) if i in saplings else rng.uniform(7.,11.)
        a=rng.uniform(0,tau)
        transforms.append([i%8,x,h,y,a,width/8,ht/8])
        # The collision post shares the base of the lower, curved trunk.
        f=Frame(x,y,h,a,'GroveCollider')
        f.rod((0,0,-.18),((.39+.16*(i%8))*.52*width/8,0,ht*.34),.2,'876243',.172,6,True)
        if density[i]<4:continue
        for j in range(rng.randrange(2,5)):
            u=x+rng.uniform(-3.2,3.2)
            v=y+rng.uniform(-3.2,3.2)
            if obstacles.intersects(sh.Point(u,v)):continue
            z=ground(u,v)
            bed=Frame(u,v,z-.025,rng.uniform(0,tau),'LeavesDetailGrove%d_%d'%(u//34,v//34))
            if j==0:
                bed.ball(0,0,.118,.169,rng.choice(['936541','b88d43']),1.29,.94,6)
                frond(bed.sub(0,0,.09),1.24,-.015,'b79b5b',rng,6)
            else:
                for k in range(6):
                    frond(bed.sub(0,0,.024,k*2.4),rng.uniform(.31,.73),
                          rng.uniform(.18,1.16 if j==1 else .58),rng.choice(['508347','87ad41','488145']),rng,4)
    # The post only contributes to the physics stream.
    from mesh import groups
    del groups['GroveCollider']
    print("Wild palms",len(rows),"small",len(saplings),"minimum access clearance",min(clearance),flush=True)
    return transforms

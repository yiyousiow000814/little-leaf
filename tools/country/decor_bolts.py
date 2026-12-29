"""Local models for the folded bolts at the fabric shop, in metres."""
from math import sin, cos, pi
import numpy as np
from decor_station import FABRIC, pipe, shell

# The original five stacks in each display row and four on the half shelf.
# Each tuple holds the shelf, depth, centre positions and colours, left to right.
ROWS = (
    (.800, .176, (-.590, -.300, -.012, .273, .563), "458375 e3b752 788fc0 809dc2 e7bd66"),
    (.800,-.176, (-.568, -.286, -.002, .287, .574), "8a9ecc cb6960 d98682 899aca eec669"),
    (.310, .000, (-.474, -.174, .120, .422), "dfad55 4b8e7b 4b8475 d67a72"),
)
DESK = ((.990, .000, (-.600, -.290), "c88389 718cc2"),)


def bolts(desk):
    folded_rows(DESK if desk else ROWS)


def folded_rows(rows):
    for j, (floor, z, centres, colors) in enumerate(rows):
        ends = []
        for i, (x, color) in enumerate(zip(centres,colors.split(),strict=True)):
            # Each bolt folds back under itself. Round the folded edge and
            # leave its opposite selvage visible. Keep the footprint clear.
            phase = i*1.72+j*.56
            a = .026*sin(phase)
            def point(u,y,v):
                return x+u*cos(a)-v*sin(a),y,z+u*sin(a)+v*cos(a)
            edges=[]
            for k in range(3):
                shift=.0025*sin(phase+2*k)
                w=.131-.002*k+.0015*cos(phase)
                d=.097-.001*k
                y=floor+.047*k
                dye=np.array(list(bytes.fromhex(color)))
                tint=bytes(np.minimum(249,dye*(.88+.053*k)).astype('u1')).hex()
                def rim(h,pad):
                    pts=[]
                    for q in range(4):
                        for angle in np.linspace(0,pi/2,5)+q*pi/2:
                            u=(w-.014)*(1 if q in [0,3] else -1)+(.014-pad)*cos(angle)
                            v=(d-.014)*(1 if q<2 else -1)+(.014-pad)*sin(angle)
                            pts.append(point(u+shift,y+h,v+.002*cos(phase+k)))
                    return pts
                rings=[rim(h,p) for h,p in [(0.,.012),(.003,.005),(.009,.001),(.020,0),(.024,.003),(.028,0),(.039,.001),(.045,.005),(.047,.012)]]
                shell(rings,tint,FABRIC)
                edges.extend(p[0] for r in rings for p in r)
                # A turned seam follows the free edge, away from the crease.
                front=1 if j==0 else -1
                pipe([point(u+shift,y+.034,front*(d-.001)+.002*cos(phase+k)) for u in (-w+.017,w-.017)],.00165,color,FABRIC,8)
            ends.append((min(edges),max(edges)))
        assert all(b+.006<c for (_,b),(c,_) in zip(ends,ends[1:]))

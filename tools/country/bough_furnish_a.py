"""Two functional vessels in the 31 homes of group A. No decorative trace layer.

The local origins below are on the original model triangles in furnish.bin.
Keep the other 29 households exactly as furnished in #740 cd169154f.
"""
from math import cos, sin, tau

from trace_models import ring


def thrown(f,profile):
    """Revolve a closed clay section, including the curved lip and inner glaze."""
    def point(r,h,j):
        a=tau*j/28
        return r*cos(a),r*sin(a),h

    r,h,_=profile[0]
    for radius,z,tint in profile[1:]:
        for j in range(28):
            a,b=point(r,h,j),point(r,h,j+1)
            c,d=point(radius,z,j+1),point(radius,z,j)
            if not r:
                f.tri(a,c,d,tint)
            elif not radius:
                f.tri(a,b,c,tint)
            else:
                f.q(a,b,c,d,tint)
        r,h=radius,z


def build(p):
    if p.id==1016:
        # 靠墙小桌 surface at (0.246, 0.059, 0.750) in the table frame.
        cup=p.at(1,(-1.50371,1.78215,.750,-3.10546))
        thrown(cup,[(0,0,None),(.027,0,'42685b'),(.032,.006,'477561'),
                    (.041,.026,'538d7c'),(.042,.067,'659989'),(.041,.071,'88af9a'),
                    (.037,.072,'dbbc80'),(.036,.068,'a0be9d'),(.032,.023,'518071'),
                    (.021,.012,'456557'),(0,.012,'476d5b')])
        ring(cup,.049,0,.039,.018,'538573',vertical=True,wire=.005,ratio=1.22)
    elif p.id==1027:
        # 小石炉 top at (0.125, 0.113, 0.760). Only the 52 mm foot touches it.
        pot=p.at(0,(4.15045,2.81595,.760,1.46782))
        thrown(pot,[(0,0,None),(.052,0,'613c2e'),(.073,.017,'724334'),
                    (.088,.046,'884f3d'),(.089,.076,'92553f'),(.083,.089,'a86349'),
                    (.085,.095,'b07250'),(.078,.095,'cc9267'),(.076,.088,'694638'),
                    (.079,.077,'653c34'),(0,.077,'dea759')])
        for s in (-1,1):
            ring(pot,s*.098,0,.068,.014,'874c32',wire=.007,ratio=1.34)

"""Cut the three surveyed Wheat Hill attic lights before packing the house banks."""
from math import atan2, cos, sin, tau

import numpy as np
import shapely as sh
from mesh import Frame, groups

HOMES = (11041, 11047, 11052)


def attic(h):
    pos = h['位置']
    spec, = h['外观']['山墙窗']
    base = Frame(*pos['门面正中'], pos['一楼地板海拔'], atan2(*reversed(pos['往右'])), 'Timber')
    width, height = spec['宽'], spec['高']
    centre = spec['底'] + height/2
    f = base.sub(spec['中'], 0, centre)
    circular = spec.get('形') == '圆'

    # Find the main front triangle in local coordinates. The narrower
    # wing at 11052 has a separate gable and must not get the same cut.
    def local(row):
        pts = np.asarray(row[:3]) - [f.x, f.y, f.h]
        return pts @ np.array([[f.c,-f.s,0],[f.s,f.c,0],[0,0,1]])

    def front(row):
        a = local(row)
        return (np.max(abs(a[:,1])) < .003 and a[:,2].max() > .9
                and a[:,2].min() > 3.18-centre and np.ptp(a[:,0]) > h['宽']-.01)

    idx, = [i for i, row in enumerate(groups['Walls']) if front(row)]
    wall = groups['Walls'].pop(idx)
    face = f.sub(0,0,0,key='Walls')
    glass = f.sub(0,0,0,key='Windows')
    if not circular:
        panes = groups['Windows']
        old = [j for j, row in enumerate(panes) if np.max(abs(local(row)[:,1]-.025)) < .002
               and np.max(abs(local(row)[:,2])) < height/2+.002]
        assert len(old) == 2
        for j in reversed(old):
            del panes[j]

    def outline(inset):
        a, b = width/2-inset, height/2-inset
        if circular:
            return [(a*cos(i*tau/48), b*sin(i*tau/48)) for i in range(48)]
        return [(-a,-b),(a,-b),(a,b),(-a,b)]

    opening = outline(0)
    masonry = sh.Polygon(local(wall)[:,[0,2]], [opening])
    assert masonry.is_valid
    for tri in sh.constrained_delaunay_triangles(masonry).geoms:
        xyz = [(x,0,z) for x,z in sh.orient_polygons(tri, exterior_cw=True).exterior.coords[:3]]
        face.tri(*xyz, wall[3])

    # A deep reveal, chamfered painted frame and inset pane. The projecting
    # sill belongs only to the two rectangular openings.
    profile = [(0,-.16), (0,.023), (.008,.031), (.053,.031), (.062,.022), (.062,-.16)]
    for (outer,y0),(inner,y1) in zip(profile,profile[1:]):
        a,b = outline(outer),outline(inner)
        for j in range(len(a)):
            def point(loop,k,y):
                return loop[k][0],y,loop[k][1]
            f.q(point(a,j-1,y0),point(b,j-1,y1),point(b,j,y1),point(a,j,y0),'f0e9da')
    rim = outline(.059)
    for j,(x,z) in enumerate(rim):
        u,v = rim[j-1]
        glass.tri((0,-.10,0),(x,-.10,z),(u,-.10,v),'adc7ce')
    if not circular:
        f.b(0,.025,-height/2-.028,width+.12,.19,.056,'d8ccb0')
    f.b(0,-.06,0,.034,.059,height-.114,'f0e9da')
    f.b(0,-.06,0,width-.114,.055,.034,'f0e9da')

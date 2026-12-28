"""Forest crossings. Measure at the footpath surface, in map metres (+y south)."""
from random import Random
from math import atan2, cos, sin, floor

import numpy as np
import shapely as sh

from bake_town import geo, mesh, topo


def _split_log(f, left, right, run, depth, colour, rng):
    """An adzed top, bevel catching the light, dark round bark underneath.

    The two end profiles are cut at slightly different angles. No nails or metal.
    """
    rings = []
    half = run * .5
    for y in (-left, right):
        k = rng.uniform(.8, 1.17)
        r = k * .021
        lean = rng.uniform(-.034, .034)
        rings.append([(x, y + lean * x / half, z)
                      for x, z in ((-half+r, 0), (half-r, 0),
                                   (half, -r), (.94*half, -.53*depth),
                                   (.65*half, -.92*depth), (-.38*half, -depth),
                                   (-.91*half, -.66*depth), (-half, -r))])
    a, b = rings
    for j, mult in enumerate((1., 1.12, .79, .61, .53, .51, .64, 1.07)):
        k = (j+1) % len(a)
        f.q(a[j], a[k], b[k], b[j], mesh.shade(colour, mult))
    for ring in (a, b[::-1]):
        for i in range(2, len(ring)):
            f.tri(ring[0], ring[i-1], ring[i], mesh.shade(colour, .88))


def _section(route, rng, water, junction):
    # Bending the side runners after sampling avoids corner gaps on curved paths.
    count = max(3, round(route.length / .36))
    pitch = route.length/count
    dist = np.linspace(0, route.length, count+1)
    points = sh.get_coordinates(sh.line_interpolate_point(route, dist))
    n = np.arange(len(points))
    tangent = points[np.minimum(n+2,count)] - points[np.maximum(n-2,0)]
    headings = np.arctan2(tangent[:,1],tangent[:,0])
    treads = []
    depth = .174
    for i in range(count):
        a = atan2(sin(headings[i])+sin(headings[i+1]),cos(headings[i])+cos(headings[i+1]))
        x, y = .5*(points[i]+points[i+1])
        # Alternate shorter and longer steps at each end. A track running
        # through a junction remains low enough to get on from the side.
        end = min(i, count-1-i)
        rise = .064 if junction else .111 + min(end, 3 if water else 4) * .119
        half = 1.14 if water else .96
        width = half + rng.uniform(-.072,.057)
        left, right = width+rng.uniform(-.098,.09), width+rng.uniform(-.098,.09)
        h = max(topo.road(x-sin(a)*s,y+cos(a)*s) for s in (-left,0.,right)) + rise
        f = mesh.Frame(x,y,h,a,'Timber')
        # Narrow the plank's chord where the inner ends would overlap.
        d = abs(np.sin(headings[i+1]-headings[i]))
        run = max(.17, pitch - .009 - max(left,right)*d)
        colour = rng.choice(('ba9267','bb966b','b58d62','b68f64','c29e70','b98f63','ae865e'))
        _split_log(f, left, right, run, depth, colour, rng)
        treads.append(f)

    wood = mesh.Frame(key='Timber')
    for side in (-1,1):
        axis = side * half * .63
        # Long, bark-covered branches under the treads, resting on forks.
        for i, (f, g) in enumerate(zip(treads,treads[1:])):
            wood.rod(f.at(0,axis,-.18),g.at(0,axis,-.18),.116,'795d45',n=6)
            if i%6 == 3 and 2<=i<count-3:
                x,y,z = f.at(0,axis,-.17)
                low = topo.ground(x,y)-.17
                if low<z:
                    wood.rod((x+.07*side,y,low), (x,y,z), .135,'675441',.103,n=6)
        if water:
            anchors = list(range(1,count-2,5))+[count-2]
            for i in anchors:
                f=treads[i]
                f.rod((0,.92*side,-.21),(0,.95*side,1.04),.086,'7b6443',.065,n=7)
                for h in (.85,.89,.93):
                    f.rod((0,.94*side,h),(0,.94*side,h+.034),.093,'bfa16b',n=7)
            for i,j in zip(anchors,anchors[1:]):
                for level,r in ((.93,.066),(.44,.037)):
                    wood.rod(treads[i].at(0,.92*side,level),treads[j].at(0,.92*side,level),
                             r,'90734b',n=7)
    return count


def build():
    """Cover every surveyed root crossing. Keep branches of the path accessible."""
    roads = [g for _,g in geo('道路')]
    creeks, ropes = [], []
    for p,g in geo('线状物'):
        if p['kind']=='rope':
            # These are between upper floors, not the crossings in the bridge
            # file. Keep them reserved until both treehouse anchors are available.
            ropes.append(list(g.coords))
        elif p['kind'] in ('brook','rill'):
            creeks.append(g)
    spans = steps = treads = 0
    for index, (p,g) in enumerate(geo('桥和隧道')):
        if p['kind']!='bridge' or p['on']!='road':
            continue
        rng = Random(31837+index)
        water = any(g.intersects(a) for a in creeks)
        samples = [g.interpolate(v,normalized=True) for v in (0,.5,1)]
        parent = min(roads,key=lambda r:sum(r.distance(s) for s in samples))
        free = g
        for path in roads:
            if path is not parent and g.distance(path)<1.55:
                free = free.difference(path.buffer(1.55))
        sections = [s for s in sh.get_parts(free) if s.length>1.35]
        for s in sections or [g]:
            treads += _section(s,rng,water,not sections)
        spans += water
        steps += not water
    return dict(root_steps=steps,creek_decks=spans,treads=treads,vine_reserves=ropes)

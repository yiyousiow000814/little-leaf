"""Align the deck centre and its safety rail outside the actual house and roots."""
from functools import lru_cache

import numpy as np
import shapely as sh

from bough_mesh import source


@lru_cache(maxsize=1)
def suspended():
    return {h['凹处编号']: h for group in ('住家','店','公共屋子')
            for h in source('屋子/房子/'+group+'.json') if h['凹处']=='枝下面'}


def obstacles(home):
    pos = home['位置']
    basis = np.array([pos['往右'],pos['往屋里']])
    def world(xy):
        return np.asarray(xy)@basis + pos['门面正中']
    hull = sh.Polygon(world(home['外边'])).buffer(.11)
    obstacles = [hull]
    for root in home['外观']['托']['气根']:
        base, top = np.array(root['下']), np.array(root['上'])
        axis = (top-base)/(top[2]-base[2])
        ends = base[:2] + (np.array([[.10],[2.]])-base[2])*axis[:2]
        obstacles.append(sh.LineString(world(ends)).buffer(root['粗']*1.16+.035))
    return sh.union_all(obstacles)


def clear_ring(route, xy):
    home = suspended()[int(route['名'][2:])]
    hull = obstacles(home)
    if hull.distance(sh.LineString(xy)) >= .31:
        return xy
    ring = xy[:-1]
    centre = ring.mean(axis=0)
    direction = ring-centre
    direction /= np.linalg.norm(direction,axis=1,keepdims=True)
    spread = np.zeros(len(ring))
    # Keep every straight chord clear, even where two original design
    # samples straddle a root. Distribute the move onto its neighbours.
    expanded = ring.copy()
    for _ in range(14):
        segments = sh.linestrings(np.stack([expanded,np.roll(expanded,-1,0)],axis=1))
        dist = sh.distance(hull,segments)
        if min(dist) >= .37:
            break
        gap = np.maximum(0.,.39-dist)
        spread += np.maximum(gap,np.roll(gap,1))
        spread = np.maximum(spread,.55*np.maximum(np.roll(spread,-1),np.roll(spread,1)))
        expanded = ring + spread[:,None]*direction
    assert min(dist)>.32 and max(spread)<2.4, (home['编号'],min(dist),max(spread))
    return np.vstack((expanded,expanded[0]))


def dock_edge(route, edge):
    """Keep the lip on the flat landing at the two steepest bridge mouths."""
    bridges = {'门前149': 450, '门前138': 485}
    if route['名'] not in bridges:
        return edge
    bridge = source('位置.json')['走法'][bridges[route['名']]-1]
    line = np.array(bridge['中线'])[:2,1:3]
    axis = line[1]-line[0]
    axis /= np.linalg.norm(axis)
    distance = edge-line[0]
    along = distance@axis
    lateral = abs(distance@np.array([-axis[1],axis[0]]))
    trim = np.maximum(0, along-bridge['段'][0][1]-.06) * np.clip((2.45-lateral)/.75,0,1)
    return edge-trim[:,None]*axis

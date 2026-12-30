"""Lower station contact wire on the rail archive, before final packing.
Axes follow Godot (x, altitude, z). Preserve all sleeper/rail vertices.
"""
import numpy as np

# Deck centre, horizontal track vector, half of the deck length across the
# tracks, half thickness along track. Source is the six-station amendment.
SITES = (
    ("leaf", 9333., 7109., 0., 1., 22.2, 7.35),
    ("leaf_north", 9330., 6997., 0., 1., 12., 3.),
    ("oasis", 14270., 8215., 1., 0., 17., 2.8),
    ("antler", 26000., 9345., 0., 1., 4., 11.),
    ("seagate", 18582.7, 7634., .999, .048, 7., 3.),
    ("crane", 26290., 12073.2, 0., 1., 8.2, 2.1),
    ("oldcity", 9916.1, 9813.7, .9394, -.3429, 19., 2.4),
    ("coast", 6156.6, 10889.9, .1205, .9927, 10., 2.4),
    ("fogport", 24470., 13399.6, 0., 1., 8., 2.1),
    ("fogport_road", 24467., 13485.3, -.133, .9911, 6., 7.6),
)


def descent(points):
    # Every contact span is <= 9 m. Keep the full drop one span either
    # side, then use a 30 m smooth approach. The radial support poles stay
    # vertical; their insulators and cantilevers move with the contact.
    drop = np.zeros(len(points))
    for name,x,z,tx,tz,half,width in SITES:
        dx, dz = points[:,0]-x, points[:,2]-z
        across = abs(dx*tz - dz*tx)
        along = abs(dx*tx + dz*tz)
        t = np.clip((along-width-9.)/30.,0.,1.)
        drop = np.maximum(drop,np.where(across<half+.55, .4*(1-t*t*(3-2*t)),0.))
    return drop


def lower(page_no, world_center, rods):
    o = np.asarray(world_center)[:3]
    if not len(rods) or not any(abs(o[0]-x)<310 and abs(o[2]-z)<310 for _,x,z,*_ in SITES):
        return rods
    pos = rods[:,[3,7,11]]+o
    cable = np.flatnonzero(abs(rods[:,12]-.09989873)<1.e-6)
    axis = rods[cable][:,[1,5,9]]
    a = descent(pos[cable]-axis*.5)
    b = descent(pos[cable]+axis*.5)
    hooks = np.flatnonzero(abs(rods[:,12]-.63075715)<1.e-6)
    shifts = descent(pos[hooks])
    if not a.any() and not b.any() and not shifts.any():
        return rods
    result = rods.copy()
    result[cable,7] -= (a+b)*.5
    result[cable,5] += a-b
    for j, dy in zip(hooks,shifts):
        if dy <= 0:
            continue
        # Each mast has two arm members, a dropper and three insulation
        # discs. Verify the arm sequence rather than moving adjacent assets.
        expected = [.16202937,.11953843,.63075715,.61049557,.61049557,.61049557]
        assert np.allclose(rods[j-2:j+4,12],expected),(page_no,j)
        result[j-2:j+4,7] -= dy
    return result

"""Snow Village public approaches. Rebuild after drive4626.py, preserving its fence cut."""
import numpy as np

from drive4626 import packet, patch, ops, PLACES, encode, face, trim
from entry_corridor import corrected, decode


ANNEX = [4627, 11563.77, 342.1, 2959.42, .8915, -.4531]
STATION = [5, 11390.499, 258., 3320.01, .0002, -1.]


def bridge(out, frame, start, end, height, n):
    """Last timber nosing to the matching contour of the snow bank."""
    _, x, y, z, a, b = frame

    def box(l, r, s, t, low, high, color):
        pts = [np.array([x+i*a-j*b, y+h, z+i*b+j*a]) for h in (low, high)
               for i, j in [(l,s), (r,s), (r,t), (l,t)]]
        for indices in [(4,5,6,7), (0,3,2,1), (0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7)]:
            face(out, [pts[i] for i in indices], color)

    if frame == ANNEX:
        for sign in [-1,1]:
            side = sign*.775
            for i in range(6):
                box(side-.042, side+.042, .3*i+.005, .3*i+.298, -.42, .17*i+.29, '745244')
    pitch = (end-start)/n
    for i in range(n):
        s = start + pitch*i
        box(-.8, .8, s, s+pitch-.004, height-.087, height, ['917663','876e5d','8b7059'][i%3])
    box(-.777, .777, start+.012, end-.012, height-.28, height-.088, '654a3e')
    for sign in [-1, 1]:
        side = sign*.65
        for j in [.18, .5, .78]:
            s = start+j*(end-start)
            box(side-.065, side+.065, s-.065, s+.065, -.96, height-.281, '63493e')


def bake():
    prev = decode(PLACES/'drive4626.bin', True)[1]
    for idx in [962998, 2734716]:
        addr, d = packet('yards', idx)
        d = corrected(d, prev[addr])
        mask, extra = trim(d, ANNEX, [((-.82,-1.72,-1.),(.82,-1.26,2.02))])
        assert mask.any()
        out = list(extra)
        if idx == 2734716:
            bridge(out, ANNEX, 1.8, 4.08, 1.02, 11)
        patch(addr, mask, out)
    addr, d = packet('yards', 1735834)
    out = []
    bridge(out, STATION, 1.5, 5.6, .85, 20)
    patch(addr, np.zeros(len(d), bool), out)

    # The double-post sign crosses the station stair at mid-height.
    addr, d = packet('town_traffic', 1158343)
    _, x, y, z, a, b = STATION
    local = (d[:,:,:3]-[x,y,z]) @ [[a,-b,0],[0,0,1],[b,a,0]]
    mask = (abs(local-[0,2,1.5]) < [1.8,1.,3.2]).all((1,2))
    assert mask.sum() == 216
    new = d[mask].copy()
    new[:,:,:3] += [-2.63*a, 0., -2.63*b]
    patch(addr, mask, new)
    (PLACES/'snow23.bin').write_bytes(encode([], ops))


if __name__ == '__main__':
    bake()

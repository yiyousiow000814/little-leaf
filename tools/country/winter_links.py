"""Timber infills below retained stoops. Rebuild with tools/country on sys.path."""
import json

import numpy as np
from drive4626 import PLACES, encode, face
from entry_corridor import GAME

SURVEY = {
    # district, source packet, sill centre, door unit xz
    13342: ('star', 38829, 25831., 14.6, 10711., -1., 0.),
    7: ('snow', 314036, 11595.9124, 384.8, 2813.331, .9394, .3429),
    2523: ('snow', 1002886, 11065.9858, 235.6, 2927.0306, .9928, .1197),
    2524: ('snow', 1064990, 11071.1867, 221.83, 2955.0842, .1197, -.9928),
    2527: ('snow', 1182045, 11112.4803, 217.2, 2919.2154, .3429, -.9394),
    16589: ('snowgate', 959468, 6917.0328, 32.2, 1282.5999, .0695, .9976),
}


class Deck:
    def __init__(self, key):
        district, pos, x, y, z, a, b = SURVEY[key]
        layer = 'yards' if key == 13342 else 'houses'
        self.offset = f'town/{district}/{layer}00.bin', pos
        self.center = np.array([x, y, z])
        self.basis = np.array([[a, 0, b], [-b, 0, a], [0, 1, 0]])
        self.faces = []
        self.tone = 0
        self.posts = set()
        folder = GAME / 'town' / district
        rows = json.loads((folder / (layer + '.json')).read_bytes())['streams'][0]
        with (GAME / self.offset[0]).open('rb') as f:
            for mat, owner in rows:
                if f.tell() == pos:
                    if key == 13342:
                        assert mat == 'Iron' and int(owner) == 0
                    else:
                        assert mat == 'Timber' and int(owner) == key
                    break
                for _ in range(4):
                    f.seek(int.from_bytes(f.read(8)[4:], 'little'), 1)
            else:
                raise ValueError(key)

    def prism(self, limits, color, slope=0., along=0):
        x, u, z, v, low, top = limits
        assert u > x and v > z and top > low
        pts = []
        for h in [low, top]:
            for i, j in [(x,z), (u,z), (u,v), (x,v)]:
                shift = (i-x if along == 0 else j-z)*slope
                pts.append(self.center+[i, j, h+shift] @ self.basis)
        for indices in [(4,5,6,7), (0,3,2,1), (0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7)]:
            face(self.faces, [pts[i] for i in indices], color)

    def boards(self, x, u, z, v, h, n=1, along=0):
        for j in range(n):
            r = [x, u, z, v, h-.08, h]
            a = 2*along
            step = (r[a+1]-r[a])/n
            r[a] += j*step
            r[a+1] = r[a]+step-.003
            self.prism(r, ('8b715a', '947a61', '8b7059', '886c57')[self.tone % 4])
            self.tone += 1
        self.prism((x+.015, u-.015, z+.015, v-.015, h-.21, h-.08), '664d3c')

    def pole(self, x, z, y, bottom):
        self.prism((x-.065, x+.065, z-.065, z+.065, bottom, y-.21), '5b4336')

    def edge(self, x, z, h, end, rise=0., axis=0):
        n = max(1, round(end/1.23))
        for i in range(n+1):
            j = i/n
            a, b, y = x+(1-axis)*end*j, z+axis*end*j, h+rise*j
            post = (round(a, 3), round(b, 3))
            if post not in self.posts:
                self.posts.add(post)
                self.prism((a-.033, a+.033, b-.033, b+.033, y-.12, y+.825), '674a39')
        for steps, depth in [(.447, .042), (.86, .068), (-.176, .17)]:
            # Two rails turning a corner meet inside a single post. Their
            # top facets stop short of each other, including at level joints.
            dx, dz = ((-.022, .026) if axis else (.025, -.022))
            self.prism((x+dx, x-dx+(1-axis)*end, z+dz, z-dz+axis*end,
                        h+steps-depth/2, h+steps+depth/2), '785746', rise/end, axis)


def make(i):
    m = Deck(i)
    if i in (2523, 2524, 2527, 7):
        # Cap the 8 cm seam between the stone sill and the room floor.
        m.boards(-.49, .49, -.309, -.22, -.016)
    if i == 13342:
        # Temporary walk-over grating. Leave the low rail and diagonal intact.
        for u in [-.82, -.28]:
            m.prism((u-.03,u+.03,7.498,8.502,.279,.29),'434753')
        for lower, upper, height in [(7.14,7.49,.122),(7.49,7.81,.318),
                                     (7.81,8.19,.318),(8.19,8.51,.318),(8.51,8.86,.122)]:
            m.prism((-.875,-.235,lower+.002,upper-.002,height-.028,height),'636f78')
            for u in [-.82, -.28]:
                if lower < 8. < upper:
                    continue
                m.prism((u-.03,u+.03,lower+.02,upper-.02,-.181,height-.028 if height < .2 else .279),'434753')
        for v in [7.493, 8.477]:
            m.prism((-.865,-.245,v,v+.029,.318,.322),'d3964c')
    elif i == 7:
        # The 21st tread projects beyond the downhill bank. Turn back to
        # the 380.55 m contour, keeping the whole existing flight.
        m.boards(-2.22, .8, 9.412, 10.72, -3.57, 6, 1)
        for j in range(4):
            v = 9.412-.3*j
            m.boards(-2.22, -.99, v-.3, v, -3.74-.17*j)
        for u in [-2.05, .6]:
            for v in [9.57, 10.54]:
                m.pole(u, v, -3.57, -8.15)
        m.edge(-2.18, 10.66, -3.57, 2.93)
        m.edge(.75, 9.49, -3.57, 1.17, axis=1)
        m.edge(-2.18, 9.4, -3.57, 1.26, axis=1)
        for u in [-2.18, -1.03]:
            m.edge(u, 8.28, -4.25, 1.12, .68, 1)
    elif i == 2523:
        # No railing cut. Keep the existing open end of the head landing,
        # and bring the nearer side of the bank up to it.
        m.boards(-.66, .70, 3.197, 4.404, -.007, 5, 1)
        for j in range(9):
            u = .70+j*.30
            m.boards(u, u+.30, 3.204, 4.404, -.17-j*.17)
        for u, h in [(-.53,-.007), (.55,-.007), (1.76,-.68), (2.96,-1.36)]:
            for v in [3.33,4.29]:
                m.pole(u, v, h, -2.08)
        m.edge(-.62, 3.28, -.007, 1.08, axis=1)
        m.edge(-.62, 4.36, -.007, 1.32)
        for v in [3.25, 4.36]:
            m.edge(.7, v, -.09, 2.64, -1.44)
    elif i == 2524:
        # Back down between the building and the stair, keeping the lane free.
        m.boards(-10.06, -8.80, .04, 2.45, -3.06, 5)
        m.boards(-8.8, -7.102, 1.25, 2.45, -3.06, 7)
        for j in range(11):
            u = -8.8+.30*j
            m.boards(u, u+.30, .04, 1.24, -3.23-j*.17)
        m.boards(-5.5, -4.3, .04, 1.24, -5.10, 5)
        for j in range(4):
            v = 1.24+.30*j
            m.boards(-5.5, -4.3, v, v+.30, -5.27-j*.17)
        for u in [-9.91, -8.95]:
            for v in [.2, 2.25]:
                m.pole(u, v, -3.06, -6.7)
        m.edge(-10., 2.4, -3.06, 2.83)
        m.edge(-10., .09, -3.06, 2.31, axis=1)
        m.edge(-10., .09, -3.06, 1.2)
        for v in [.09, 1.19]:
            m.edge(-8.8, v, -3.15, 3.3, -1.88)
        m.edge(-5.48, .09, -5.1, 1.13)
        m.pole(-7.4, 2.17, -3.06, -6.55)
        for u in [-5.3, -4.5]:
            m.pole(u, .24, -5.1, -6.43)
    elif i == 2527:
        # Level approach from the uphill end of the covered walk.
        m.boards(3.4, 8.88, .34, 1.76, -.007, 22)
        for u in [3.55, 5.8, 7.8]:
            for v in [.48, 1.63]:
                m.pole(u, v, -.007, -2.25)
        for v in [.39, 1.71]:
            m.edge(3.49, v, -.007, 5.22)
    elif i == 16589:
        m.boards(-.77, 1.99, .603, 1.238, -.008, 11)
        m.boards(.803, 1.99, .073, .60, -.008, 5)
        m.pole(-.49, .96, -.008, -1.7)
        m.pole(.56, .96, -.008, -1.7)
    return m


if __name__ == '__main__':
    pieces = {}
    for key in SURVEY:
        piece = make(key)
        print(key, len(piece.faces))
        pieces[piece.offset] = ([], [(-1, np.asarray(piece.faces, dtype='<f4'))])
    (PLACES/'winter_links.bin').write_bytes(encode([], pieces))

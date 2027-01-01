"""Bake the loose bale beside 13607 in its original yard pose. Run from repo root."""
from pathlib import Path
from math import sin, cos, tau
from random import Random
import numpy as np

N = 48
axis = np.array([-.4752, 0., .87988])
up = np.array([0., 1., 0.])
right = np.cross(up, axis)
origin = np.array([7641.2, 70.14, 8315.5])
straw = np.array([[199, 154, 69], [217, 180, 95]]) / 255.
twine = np.array([143, 107, 56]) / 255.


def bake():
    rng = Random(13607)
    faces = []

    def ring(r, z, slope, tint, ripple=0.):
        vertices = []
        for i in range(N):
            a = i*tau/N
            normal = cos(a)*right + sin(a)*up
            radius = r + ripple*(sin(5*a+z)*.6+sin(3*a+r*10)*.4)
            point = origin + axis*z + normal*radius
            shade = tint if tint is twine else straw[0]+(straw[1]-straw[0])*np.clip(
                tint + .15*sin(a*13+r*24) + rng.uniform(-.17,.17), 0., 1.)
            vertices.append(np.r_[point, normal*cos(slope)+axis*sin(slope), shade, 1.])
        return vertices

    def join(a, b):
        for i in range(N):
            faces.extend([(a[i-1], b[i-1], a[i]), (a[i], b[i-1], b[i])])

    # The outer cylinder has rounded shoulders, and each cord stands just
    # proud of the straw. Preserve the original diameter and tie spacing.
    for sign in (-1, 1):
        edge = ring(.792, 0., 0., .65)
        for r, z, slope in [(.792,.73,0.),(.781,.765,.61),(.754,.782,1.57)]:
            rim = ring(r, z*sign, slope*sign, .64)
            join(edge, rim)
            edge = rim
        # Successive layers pressed into the end. Change the radial offset
        # and value at each fold, keeping all fibres within the straw palette.
        for i in range(1, 19):
            r = .754*(1-i/18)
            inset = .004 if i%2 else .001
            rim = ring(r, sign*(.782-inset), sign*tau/4, .29 if i%2 else .76,
                       .014 if r else 0.)
            join(edge, rim)
            edge = rim
        tie = -.49 if sign < 0 else .53
        edge = ring(.791, tie-.012, -.9, twine)
        for r, d, slope in [(.798,-.006,-.52),(.798,.006,.52),(.791,.012,.9)]:
            rim = ring(r, tie+d, slope, twine)
            join(edge, rim)
            edge = rim

    # Short, slightly skewed strokes of straw lie across the compressed
    # layers. Keep them below the binding cord and flush with the surface.
    for i in range(780):
        a, z = rng.uniform(0, tau), rng.uniform(-.62,.62)
        normal = cos(a)*right + sin(a)*up
        tangent = -sin(a)*right + cos(a)*up
        shade = straw[i%2] * (.955 if i%2==0 else 1.)
        if i < 360:
            centre = origin + z*axis + normal*.795
            stalk = rng.uniform(.032,.115)*axis + tangent*rng.uniform(-.039,.039)
            width = tangent*rng.uniform(.002,.006)
        else:
            centre = origin + (.785 if i%2 else -.785)*axis + rng.uniform(.06,.735)*normal
            stalk = rng.uniform(.02,.086)*tangent + normal*rng.uniform(-.012,.012)
            width = normal*rng.uniform(.002,.006)
            normal = axis if i%2 else -axis
            shade = straw[(i//2)%2] * (.955 if (i//2)%2==0 else 1.)
        faces.append([np.r_[point, normal, shade, 1.] for point in
                      (centre-stalk-width, centre-stalk+width, centre+stalk)])

    data = np.array(faces, dtype='<f4')
    p = data[:,:,:3]
    n = np.cross(p[:,2]-p[:,0], p[:,1]-p[:,0])
    flip = (n*data[:,:,3:6].mean(1)).sum(1)<0
    data[flip] = data[flip, ::-1]
    data = data[np.linalg.norm(n,axis=1)>1e-6].reshape(-1,10)
    assert 69.33 < data[:,1].min() < 69.365
    with Path('game/terrain/places/mai_bale.bin').open('wb') as output:
        output.write(len(data).to_bytes(4,'little'))
        for block in (data[:,:3], data[:,3:6], data[:,6:]):
            output.write(block.tobytes())


if __name__ == '__main__':
    bake()

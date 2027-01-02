"""Give the common crossing planks and tracks clearance on Qianceng Bay's bridge."""
import numpy as np


def trim(points, key, center, tangent):
    # Godot stores east, up, south. The rail survey uses east, south, up.
    x, z, h = center
    dx = points[:, :, 0] - x
    dz = points[:, :, 2] - z
    a = dx * tangent[0] + dz * tangent[1]
    b = dx * tangent[1] - dz * tangent[0]
    local = (np.abs(a).max(axis=1) < 10.) & (np.abs(b).min(axis=1) < 3.0)
    level = h + tangent[2] * a
    dy = points[:, :, 1] - level
    # Hold back complete plank-side guard sections, not just their top faces.
    # The structural deck and supports continue below the crossing.
    if key == 'Timber':
        return local & (dy.min(axis=1) > -.42) & (dy.max(axis=1) < 1.6)
    cut = local & (dy.max(axis=1) > .32) & (dy.min(axis=1) > -.38) & (key == 'traffic')
    # A skew crossing sits on long triangles: some vertices lie 6-7 m
    # outside the crossing. Keep their height where the ordinary road resumes.
    if key in ('Stone', 'traffic'):
        near = (np.abs(a) < 10.) & (np.abs(b) < 7.2)
        near &= (dy > -.20) & (dy < .19)
        blend = np.clip((7.2 - np.abs(b)) / 1.8, 0., 1.)
        points[:, :, 1][near] -= (blend * np.maximum(0., dy + .095))[near]
    return cut

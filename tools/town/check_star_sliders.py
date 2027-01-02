"""Audit visible daylight at each #740 slider in the ordinary Xingchuan homes.

Run with the same PYTHONPATH as star_homes, passing the root above 星川.
Tests the swept width through the wall above the sill, before world transforms.
Interior navigation, furniture and collision are verified separately.
"""
from pathlib import Path
import sys

import numpy as np
import mesh
from star_homes import Local, designs, facade
from star_front import along, audit


def blocked(v, balcony, z):
    depth = balcony['深'] if balcony['式'] == '凹进屋里' else 0
    edge = balcony['墙']
    x, y = along(edge, balcony['趟门打开的位置'], depth)
    # Width 58 cm. The glass track cap ends at 5 cm + 6 cm.
    q = v[(v[:, :, 2].min(1) < z + 1.82) & (v[:, :, 2].max(1) > z + .115)]
    dx, dy = along(edge, 1)
    dx -= edge[0]
    dy -= edge[1]
    u = dx*(q[:, :, 0]-x) + dy*(q[:, :, 1]-y)
    n = dx*(q[:, :, 1]-y) - dy*(q[:, :, 0]-x)
    # Conservative triangle bounds in a basis parallel to the actual opening.
    return ((u.min(1) < .29) & (u.max(1) > -.29)
            & (n.min(1) < .21) & (n.max(1) > -.05)).any()


def main(root):
    bad = []
    seen = 0
    for home in designs(root):
        balconies = home.get('外观', {}).get('阳台', [])
        if not balconies:
            continue
        facade(Local(key='Walls'), home, lambda x, y: 0)
        materials = ('Walls', 'StarPane', 'Pane5', 'StarDetail')
        v = np.array([row[:3] for key in materials for row in mesh.groups[key]])
        v[:, :, 1] *= -1  # invert Local's v axis
        mesh.groups.clear()
        for b in balconies:
            f = b['层']
            if blocked(v, b, home['每层'][f-1]['地板']):
                bad.append((home['编号'], f, b['趟门打开的位置']))
            seen += 1
    print(f'{seen} balconies, {audit["from_inside"]} from interior records, '
          f'{len(bad)} obstructed')
    if bad or seen != 7531:
        raise SystemExit(f'Check slider dimensions or changed plans: {bad[:20]}')


if __name__ == '__main__':
    main(Path(sys.argv[1]))

"""Refit the two paved courts between 17653/17652 and the soil under the 17657 sill.

From the repository root run python tools/country/station_grade.py.
PR 740 e3ac664e, 小叶镇/地图/地块.geojson. Keep the two plaza
outlines and their narrow soil strip. No street or building relocation.
"""
import json
import struct

import numpy as np
from scipy.ndimage import map_coordinates

from places import ROOT, OUT, read

PAVING = "town/leaf/earth00.bin"
OFFSET = 5401242


def local(x, z):
    # Depth north of sidewalk and offset from middle of planting strip.
    d = 7091.26 - z - (x - 8932.99) * .126
    u = x - 8932.99 + d * .121
    return u, d


def ease(a, b, x):
    t = np.clip((x - a) / (b - a), 0., 1.)
    return t * t * (3. - 2. * t)


def profile(u, d):
    # Meet the sidewalk edge, both masonry plinths and the existing bin.
    lip = 60.6815 + .0159 * u
    yard = 61.105 + .041 * u
    y = lip + (yard - lip) * ease(0., 7.3, d)
    # Both flanks return to their established rear levels. Spread the rise
    # from the inner court to the back lane, not just along the last wall.
    flank = ease(1.25, 3.6, abs(u))
    crest = 62.56 - np.where(u < 0., .20, .30) * flank
    t = np.clip((d - 6.4) / 12.2, 0., 1.)
    return y + (crest - y) * t * (.34 + .66 * t * (3. - 2. * t))


def paving():
    with (ROOT / PAVING).open('rb') as f:
        f.seek(OFFSET)
        mesh = read(f).reshape(-1, 3, 3).copy()
    assert len(mesh) == 3507
    x, y, z = mesh.transpose(2, 0, 1)
    u, d = local(x.astype(float), z.astype(float))
    # Stop before both corner vertices shared with the rear lane.
    mask = (d > -.03) & (d < 18.75) & (u > -3.662) & (u < 3.50)
    y[mask] = profile(u, d)[mask]
    hit = np.flatnonzero(mask.any(axis=1))
    a, b, c = mesh[hit].astype(float).transpose(1, 0, 2)
    normal = np.cross(b - a, c - a)
    surface = normal[abs(normal[:, 1]) > 1e-6]
    slope = np.linalg.norm(surface[:, [0, 2]], axis=1) / abs(surface[:, 1])
    print('court slopes, median and max', np.percentile(slope, [50, 100]))
    assert len(hit) == 162 and len(surface) == 161 and slope.max() < .20
    idx = {PAVING: {str(OFFSET): [0, len(hit), mesh.nbytes]}}
    head = json.dumps(idx).encode()
    (OUT / 'station_lane.bin').write_bytes(
        struct.pack('<I', len(head)) + head + hit.astype('<u4').tobytes()
        + mesh[hit].astype('<f4').tobytes())
    print('plaza triangles', len(hit))
    print('affected x,z', x[mask].min(), x[mask].max(), z[mask].min(), z[mask].max())


def soil():
    atlas = ROOT / 'terrain/atlas'
    page = '11_9.bin'
    with (atlas / 'full.bin').open('rb') as f:
        dem = read(f).reshape(2934, 4668)
    with (atlas / page).open('rb') as f:
        lift = read(f)
    x, z = np.mgrid[8926:8938, 7072:7093].reshape(2, -1)
    # Lower only terrain behind the 17657 display sill, clear of its stairs.
    sx, sz = np.mgrid[8941:8946, 7119:7122].reshape(2, -1)
    x, z = np.r_[x, sx], np.r_[z, sz]
    # Trim buried ground only under the paved side court. Stop at the
    # rear gate line. Outside it the earth remains the walkable floor.
    px, pz = np.mgrid[8933:8940, 7127:7140].reshape(2, -1)
    x, z = np.r_[x, px], np.r_[z, pz]

    u, d = local(x, z)
    ids = (z - 3 - 9 * 768) * 769 + x - 3 - 11 * 768
    base = map_coordinates(dem, ((z - 3) / 6, (x - 3) / 6), order=1)
    target = profile(u, d) - .04 - .08 * ease(.3, 1.7, abs(u))
    # Cut one partial interpolation cell into the plinths. On the steeper
    # rear run use the lower of the curved and wall-constrained profiles.
    side = ease(1.45, 3.28, abs(u)) * ease(8.45, 10.65, d)
    target -= .13 * side
    active = (d > 0.) & (d < 18.8) & (u > -4.3) & (u < 4.)
    sill = x >= 8941
    target[sill] = 59.8 + np.where(z[sill] == 7119, .064, -.01)
    active |= sill
    plaza = (z >= 7127) & (z <= 7139) & (x <= 8939)
    # Constrain the soil to the local lower envelope. Several ground
    # samples under the bench previously protruded through the paving.
    from pathlib import Path
    finish = np.loadtxt(Path(__file__).with_name('station_south.csv'),
                        delimiter=',',skiprows=1)
    distance = np.hypot(x[plaza,None]-finish[:,0], z[plaza,None]-finish[:,1])
    target[plaza] = (finish[:,2]-.18*distance).max(axis=1)-.108
    active |= plaza & (x > 8934.2 - .28*(z-7131)) & (x < 8939.4+.10*(z-7132))

    # Respect earlier foundation/entry corrections on this page.
    lift = lift.copy()
    for name in ('rooms/soil', 'rooms/thresholds', 'rooms/crossing56',
                 'outland/grade', 'terraces/soil', 'rooms/sill_grade'):
        with (ROOT / 'terrain' / (name + '.bin')).open('rb') as f:
            while key := f.read(16):
                count, = struct.unpack('<I', f.read(4))
                if key.rstrip(b'\0').decode() != page:
                    f.seek(count * 8, 1)
                    continue
                data = np.frombuffer(f.read(8 * count), '<u4,<f4')
                lift[data['f0']] = data['f1']
    keep = active & (target < base + lift[ids])
    delta = target - base
    rows = b''.join(struct.pack('<If', i, h) for i, h in zip(ids[keep], delta[keep]))
    (OUT / 'station_grade.bin').write_bytes(
        struct.pack('<16sI', page.encode(), len(rows) // 8) + rows)
    print('ground samples', keep.sum())
    print('affected x,z', x[keep].min(), x[keep].max(), z[keep].min(), z[keep].max())


if __name__ == '__main__':
    paving()
    soil()

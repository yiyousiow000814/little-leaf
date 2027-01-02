"""Station street, e3ac664e. Refit only the window bays, after street_reveals.
Run from the repository root with python tools/country/station_edges.py.
"""
from collections import defaultdict
from pathlib import Path
import json
import struct

import numpy as np
from places import OUT
from street_reveals import streams
from station_courts import court, PAVING, OFFSET

# (left, right, station facade x,z, floor). Includes the stone sill returns.
BAYS = [(8941.03, 8944.15, 8941.31, 7120.72, 59.8),
        (8945.05, 8947.16, 8947.96, 7120.12, 60.3),
        (8948.78, 8950.88, 8947.96, 7120.12, 60.3)]


def blocks():
    with (OUT / 'reveals.bin').open('rb') as fp:
        records = json.loads(fp.read(int.from_bytes(fp.read(4), 'little')))
        bank = fp.read()
    for src, pos, key, v, _, c in streams('leaf'):
        if key not in ('Paving', 'Sidewalk', 'Kerb'):
            continue
        slot = records.get(src, {}).get(str(pos))
        if slot:
            total, start, n, runs = slot
            assert total == len(v)
            def join(a, k, at):
                tail = np.frombuffer(bank, '<f4', n * 3 * k, at).reshape(-1, 3, k)
                return np.concatenate([a[i:j] for i, j in runs] + [tail])
            v = join(v, 3, start)
            c = join(c, 4, start + 72 * n)
        yield src, pos, key, v.astype(float), c


def cut(poly, func):
    # Carry colours and original heights across every cut, including
    # the shared edges of triangles from neighbouring material batches.
    s = func(poly)
    if min(s) >= 0:
        return poly, None
    if max(s) <= 0:
        return None, poly
    inside, outside = [], []
    for i, p in enumerate(poly):
        if s[i] * s[i-1] < 0:
            q = p + (poly[i-1] - p) * (s[i] / (s[i] - s[i-1]))
            inside.append(q)
            outside.append(q)
        if s[i] >= 0:
            inside.append(p)
        if s[i] <= 0:
            outside.append(p)
    return np.array(inside), np.array(outside)


def inset(poly, bay):
    lo, hi, x, z, floor = bay

    def depth(p):
        return z - p[:, 2] - .1005 * (p[:, 0] - x)

    def along(p):
        return p[:, 0] + .10 * depth(p)

    def level(p):
        # Splayed stone reveal. No cut beneath display tables (0.545 m).
        d = depth(p)
        f = np.clip((d - .16) / .32, 0., 1.)
        # Low sill return below the blue display window. Keep the original
        # table feet and the stone stairs outside this recessed strip.
        height = .115 if bay == BAYS[0] else .31
        return floor + height + f * (p[:, 1] - floor - height)

    faces = []
    for test in (lambda p: .48-depth(p), lambda p: depth(p)+.10,
                 lambda p: along(p)-lo, lambda p: hi-along(p)):
        poly, leftover = cut(poly, test)
        if poly is None:
            return None
        if leftover is not None:
            faces.append(leftover)
    upper, lower = cut(poly, lambda p: depth(p)-.16)
    for panel in (upper, lower):
        if panel is None:
            continue
        moved = panel.copy()
        moved[:, 1] = level(panel)
        moved[:, 3:6] *= .79 if panel is upper else .64
        faces.append(moved)
        for j in range(len(panel)):
            edge = panel[[j-1, j]]
            if any(np.max(abs(along(edge)-x0)) < 1e-6 for x0 in (lo, hi)):
                faces.append(np.vstack([edge, moved[[j, j-1]]]))
    return faces


def adjust(key, v, c):
    x, y, z = v.transpose(2, 0, 1)
    modified = {}
    # Close the 7-17 cm strip between the rear kerb and masonry, continuing
    # the exact height and material of the existing sidewalk to the wall.
    dist = 7115.93 - z - .103 * (x - 8973.48)
    run = (x > 8969.8) & (x < 8983.84)
    if key in ('Sidewalk', 'Kerb'):
        select = run & (dist > .09) & (dist < .218)
        z[select] += dist[select] - .012
        # Pharmacy 17451 has a flush entrance. The old backing kerb and
        # walk ended 307 mm above the shop. Regrade both shared edge rows,
        # preserving the stone thickness and keeping the road edge fixed.
        u = (x-8975.0117)*.9946 - (z-7115.7701)*.1038
        d = (7115.7701-z)*.9946 - (x-8975.0117)*.1038
        weight = np.clip((3.65-abs(u))/2.42,0,1)*np.clip((3.32-d)/3.30,0,1)
        slope = (d>-.04) & (weight>0) & (abs(y-62.)<.7)
        # Local walk rises about 49 mm/m along this facade.
        y[slope] -= ((.295 + .049*u)*weight)[slope]
        select |= slope
    else:
        select = run & (abs(dist) < .25)
        y[select] -= .22
    for j in np.flatnonzero(select.any(axis=1)):
        modified[j] = [np.column_stack((v[j], c[j]))]
    if key in ('Sidewalk', 'Kerb'):
        for bay in BAYS:
            lo, hi, base_x, base_z, floor = bay
            d = base_z - z - .1005 * (x-base_x)
            mask = ((x.min(1)<hi+.03) & (x.max(1)>lo-.06)
                    & (d.min(1)<.48) & (d.max(1)>-.10))
            for j in np.flatnonzero(mask):
                source = modified.get(j, [np.column_stack((v[j], c[j]))])
                modified[j] = [q for p in source for q in (inset(p, bay) or [p])]
    return modified


def corner(patch, v, color, kerb):
    """Join the plaza below 17657 to both returns of the existing walk.

    The plaza has its own triangles, with vertices rounded differently
    from the street. Reuse the exact vertices on both bordering walks to
    remove the exposed 32 cm deep skirt without burying the crossing.
    """
    ids = [340,341,342,343,344,2451,2468,2469,2470,2471,2472,2473,
           2480,2481,2482,2483,2484,2490,2491,2492,2496]
    assert not set(ids).intersection(patch)
    assert np.allclose(v[2471,0], (8937.427,60.494,7117.69), atol=.003, rtol=0.)
    west = kerb[2046:2053,2].copy()
    east = np.vstack([kerb[2043:2046,2][::-1],kerb[2042,2]])
    assert np.allclose(east[-1],(8937.78,60.183,7121.11),atol=.003,rtol=0.)
    # Keep the original plaza boundary along the building. A consistent
    # fall across the corner reaches the back court without a sharp fold.
    rear = np.array([v[2480,2],v[2480,0]])
    rear[:,1] = [59.951,59.752]
    east = np.vstack([east,rear])
    last = v[2490,2]
    r = (last[2]-west[-1,2])/(kerb[2053,2,2]-west[-1,2])
    west = np.vstack([west,west[-1]+r*(kerb[2053,2]-west[-1])])
    for idx in ids:
        patch[idx] = []
    faces = patch[ids[0]]

    def triangle(a,b,c):
        p = np.array([a,b,c])
        normal = np.cross(p[2]-p[0],p[1]-p[0])
        assert normal[1] > 0.
        slope = np.linalg.norm(normal[[0,2]])/normal[1]
        grades.append(slope)
        t = np.clip((p[:,2]-7120.4)/4.2,0.,1.)
        stone = np.array([.851,.804,.718,1.])
        paint = stone+(color[2480,0]-stone)*t[:,None]
        faces.append(np.column_stack((p,paint)))

    grades = []
    for j in range(3):
        triangle(west[j],east[j],west[j+1])
        triangle(east[j],east[j+1],west[j+1])
    triangle(west[3],east[3],west[4])
    triangle(east[3],east[4],west[4])
    triangle(west[4],east[4],west[5])
    triangle(east[4],east[5],west[5])
    triangle(west[5],east[5],west[6])
    triangle(west[6],east[5],west[7])

    # Fade out towards the existing south court, sharing the two join
    # points with every adjacent triangle. No source outline is moved.
    x, y, z = v.transpose(2,0,1)
    joins = [(v[2490,2],west[7]),(v[2480,0],east[5])]
    copy = v.copy()
    for old, new in joins:
        match = (x==old[0]) & (z==old[2]) & (y==old[1])
        copy[match] = new
    # Merge the existing seam along the same plaza. The last strip of
    # sand was sampled 1.5 to 4.2 cm away from the kerb. Snap that mesh
    # boundary onto the kerb, retaining its plan and the original house.
    line = kerb[2051:2068, 2]
    sx = np.interp(z, line[:,2], line[:,0])
    sy = np.interp(z, line[:,2], line[:,1])
    dx = x-sx
    apron = (z>7125.) & (z<7137.3) & (dx>-.01) & (dx<2.6)
    outer = apron & (dx<.06)
    end = np.clip((z-7130.4)/4.5,0.,1.)
    fade = 1.-end*end*(3.-2.*end)
    copy[:,:,0][outer] = (x-dx*fade)[outer]
    t = np.clip((dx-1.8)/.8,0.,1.)
    rise = np.maximum(sy+.128*dx-y,0.)*(1.-t*t*(3.-2.*t))
    copy[:,:,1][apron] = (y+rise*fade)[apron]
    copy[:,:,1][outer] = (y+(sy-y)*fade)[outer]
    adjacent = np.flatnonzero(np.any(copy != v, axis=(1, 2)))
    adjacent = np.setdiff1d(adjacent, ids)
    def slopes(points):
        a, b, c = points.astype('<f4').astype(float).transpose(1, 0, 2)
        n = np.cross(c - a, b - a)
        assert (n[:, 1] > 1e-6).all()
        return np.linalg.norm(n[:, [0, 2]], axis=1) / n[:, 1]

    # Check the *packed* stream. Tiny legacy slivers near the far hedge
    # are more sensitive to float32 quantisation than the wide corner.
    assert (slopes(copy[adjacent]) <= np.maximum(.24, slopes(v[adjacent]) + .002)).all()
    for idx in adjacent:
        assert idx not in patch
        patch[int(idx)] = [np.column_stack((copy[idx], color[idx]))]
    print('Corner surface, max grade', max(grades))
    assert max(grades)<.22


def south(patch, v, color, kerb):
    """Side court of 17657. Keep the original footprint and gate.

    Surveyed finish heights in metres, constrained by the wall base,
    both sets of bench feet and the existing potted tree. The two seam
    slivers flatten to the kerb itself, so don't emit them as fins.
    """
    mesh = v.copy()
    for j, pieces in patch.items():
        if len(pieces) == 1 and len(pieces[0]) == 3:
            mesh[j] = pieces[0][:,:3]
    mx, _, mz = mesh.mean(axis=1).T
    ids = np.flatnonzero((mx>8932.) & (mx<8939.6) & (mz>7125.) & (mz<7141.))
    x, y, z = mesh.transpose(2,0,1)
    line = kerb[2051:2068,2]
    sx = np.interp(z,line[:,2],line[:,0])
    edge = (z>7130.3) & (z<7137.5) & (abs(x-sx)<.05)
    x[edge] = sx[edge]
    heights = np.loadtxt(Path(__file__).with_name('station_south.csv'),
                         delimiter=',',skiprows=1)
    points, index = np.unique(mesh[ids].reshape(-1,3),axis=0,return_inverse=True)
    assert np.allclose(points[:,[0,2]],heights[:,:2],atol=.00001,rtol=0.)
    y[ids] = heights[index.reshape(-1,3),2]
    for j in ids:
        patch[int(j)] = [] if j in (2452,2453) else [np.column_stack((mesh[j],color[j]))]
    a,b,c = mesh[np.setdiff1d(ids,[2452,2453])].astype('<f4').astype(float).transpose(1,0,2)
    n = np.cross(c-a,b-a)
    assert min(n[:,1]) > 1e-6
    slope = np.linalg.norm(n[:,[0,2]],axis=1)/n[:,1]
    print('Side court',len(slope),'max grade',max(slope))
    assert max(slope) < .20

    # The old retaining wall stops above the refitted soil halfway to
    # the gate. Bed it on damp, chamfered stone along the same survey.
    faces = patch[int(ids[0])]
    def section(t, setback, rise, shade):
        x = 8938.762 + .105*t + setback
        y = np.interp(t,[0.,1.9,3.78],[60.156,59.953,59.643])+rise
        return [x,y,7128.813+t-.105*setback,*shade,1.]

    profile = [(-.263,-.93),(-.263,-.306),(-.24,-.289),(-.24,-.27),
               (-.256,-.261),(-.256,-.017),(-.239,0.),(.073,.004),
               (.073,-.93)]
    breaks = [0.,.58,1.34,1.905,2.534,3.165,3.78]
    for k,(a,b) in enumerate(zip(breaks,breaks[1:])):
        tint = np.array([.752,.692,.614])*[.94,.99,.97,.92,.967,.987][k]
        for j,(offset,h) in enumerate(profile):
            before = profile[j-1]
            shade = tint*[.65,.82,.94,.66,.75,.94,1.02,1.06,.79][j]
            ring = [section(a,*before,shade),section(a,offset,h,shade),
                    section(b,offset,h,shade),section(b,*before,shade)]
            faces.append(np.array(ring))
        # Only the two exposed ends need a cap. No coplanar faces at
        # joints, and no triangle fan spanning the recessed mortar joint.
        for t,flip in [(a,1),(b,-1)]:
            if t not in (breaks[0],breaks[-1]):
                continue
            hub = section(t,.04,-.277,tint*.71)
            for j,pair in enumerate(profile):
                faces.append(np.array([hub,section(t,*profile[j-1],tint*.71),
                                       section(t,*pair,tint*.71)])[::flip])



def crossing(patch, pos, key, v, color, kerb):
    """Fit the two dropped kerbs to the actual crossing on the hill.

    The old coping occupied the same strip as the ramp and cut through
    it. Split the sidewalk itself at the stone line so the two materials
    share an edge. Leave both tactile tiles and all road paint untouched.
    """
    # Edging caps (two triangle streams). The vertical returns stay.
    caps = {12988575: [(696,701),(1405,1411)],
            16567159: [(292,297),(1001,1007)]}
    for first, end in caps.get(pos, []):
        for i in range(first,end):
            assert 8927 < v[i,0,0] < 8935 and 7122 < v[i,0,2] < 7128
            patch[i] = []
    x, y, z = v.transpose(2,0,1)
    # Continue the same soft nosing along the western approach and
    # return, without moving the existing raised kerb.
    if key=='Kerb':
        near = (x.mean(1)>8923.) & (x.mean(1)<8928.7) & (z.mean(1)>7118.) & (z.mean(1)<7142.)
        skirt = near & (np.ptp(y,axis=1)>.26)
        for j in np.flatnonzero(skirt):
            if z[j].max() <= 7122.11 or z[j].min() >= 7127.12:
                patch.setdefault(int(j),[np.column_stack((v[j],color[j]))])
    # Control elevations over surveyed asphalt. Millimetre lip on the
    # crossing, feathered shoulders rising back to the 120 mm high walk.
    for line, direction, levels in [
            (kerb[299:305,2],-1,[59.577198,59.431,59.300,59.176,59.117,59.13475]),
            (kerb[1984:1991,2][::-1],1,[59.730244,59.503,59.465,59.314,59.189,59.142,59.170555])]:
        lo, hi = line[0,2],line[-1,2]
        def offset(px,pz):
            return direction*(px-np.interp(pz,line[:,2],line[:,0]))*.973
        def stone(points):
            return .154-offset(points[:,0],points[:,2])
        d = offset(x,z)
        candidates = (z.max(1)>lo) & (z.min(1)<hi) & (d.min(1)<.40) & (d.max(1)>-.004)
        if key == 'Kerb':
            candidates &= (np.ptp(y,axis=1)>.2) & (abs(d).min(1)<.004)
        if direction==1 and key=="Sidewalk":
            seam = abs((z-7122.87256)-(x-8934.22754)*.613333)<.124
            candidates |= (seam & (x>8934.23) & (x<8935.12)).any(axis=1)
        for j in np.flatnonzero(candidates):
            if j in patch:
                continue
            p = np.column_stack((v[j],color[j]))
            base = np.interp(z[j],line[:,2],line[:,1])
            delta = np.interp(z[j],line[:,2],levels)-base
            # Taper within the lip, well short of the tactile band.
            t = np.clip(1.-abs(d[j])/.39,0.,1.)
            p[:,1] += np.where((abs(y[j]-base)<.17)&(z[j]>lo)&(z[j]<hi),
                               delta*t,0.)
            if key == 'Kerb':
                patch[int(j)] = [p]
                continue
            # Some sidewalk triangles meet the kerb in the middle of a
            # long stone. Fit those intermediate samples to the same line.
            rise = np.interp(z[j],line[:,2],levels)+.098*d[j]
            fit = np.clip((.37-abs(d[j]))/.18,0.,1.)
            fit *= np.clip(np.minimum(z[j]-lo,hi-z[j])/.55,0.,1.)
            p[:,1] += fit*(rise-p[:,1])
            # Collapse the folded millimetre-wide seam along the uphill
            # expansion joint to its surveyed straight span.
            dx = p[:,0]-8934.2275390625
            dz = p[:,2]-7122.87255859375
            seam = (dx>0.) & (dx<.89) & (abs(dz-dx*.613333)<.124)
            p[seam,1] = 59.730244 - .03878*dx[seam]-.17*(dz[seam]-dx[seam]*.613333)
            if pos == 5615911 and j in (108,183,245,320):
                patch[int(j)] = []
                continue
            # Average two sharp returns into the surrounding crossfall.
            for tx,tz,h in ((8933.3311,7127.8735,59.173),
                            (8933.4746,7127.8081,59.176),
                            (8927.2031,7126.3828,59.171)):
                p[:,1][(abs(p[:,0]-tx)<.001)&(abs(p[:,2]-tz)<.001)] = h
            # The two material strips meet on this single cut.
            edge, walk = cut(p,stone)
            if edge is not None:
                edge[:,3:6] = [.784,.725,.62]
            patch[int(j)] = []
            for part in (edge,walk):
                if part is None:
                    continue
                for k in range(2,len(part)):
                    tri = part[[0,k-1,k]]
                    a,b,c = tri[:,:3].astype('<f4').astype(float)
                    n = np.cross(c-a,b-a)
                    if abs(n[1]) < 1e-7:
                        continue
                    assert n[1] > 0 and np.linalg.norm(n[[0,2]]) < .37*n[1]
                    patch[int(j)].append(tri)


def build():
    kerb = next(v for src,pos,key,v,c in blocks()
                if src == 'town/leaf/streets00.bin' and pos == 8974397)
    index = defaultdict(dict)
    bank = bytearray()
    for src, pos, key, v, c in blocks():
        patch = adjust(key, v, c)
        if key in ("Sidewalk","Kerb"):
            crossing(patch,pos,key,v,c,kerb)
        if (src, pos) == (PAVING, OFFSET):
            court(patch)
            corner(patch, v, c, kerb)
            south(patch, v, c, kerb)
        if not patch:
            continue
        start = 0
        runs = []
        for j in sorted(patch):
            if start < j:
                runs.append((start, int(j)))
            start = int(j)+1
        if start < len(v):
            runs.append((start, len(v)))
        out = np.asarray([poly[[0, j-1, j]] for faces in patch.values()
                          for poly in faces for j in range(2, len(poly))], '<f4').reshape(-1,3,7)
        xyz = out[:, :, :3]
        normals = np.cross(xyz[:, 2]-xyz[:, 0], xyz[:, 1]-xyz[:, 0])
        size = np.linalg.norm(normals, axis=1)
        good = size > 1e-6
        normals = normals[good] / size[good, None]
        if key == 'Kerb':
            # Soften the stone edge as it turns out of the sun. Restrict
            # the blend to the two short ramps, leaving the back returns.
            x,y,z = xyz[good].mean(axis=1).T
            area = (x>8923.) & (x<8928.7) & (z>7118.) & (z<7142.)
            vertical = area & (abs(normals[:,1])<.001) & (normals[:,0]>.65)
            rounded = normals[vertical]+np.array([0.,1.15,0.])
            normals[vertical] = rounded/np.linalg.norm(rounded,axis=1)[:,None]
        if (src, pos) == (PAVING, OFFSET):
            # Thin blades take light from the sky on both faces. Keep the
            # full face normal for masonry, metal, gravel and the stone lip.
            leaves = (out[good, :, 4] > out[good, :, 3]).all(axis=1)
            tips = normals[leaves] * .47 + [0., 1., 0.]
            normals[leaves] = tips / np.linalg.norm(tips, axis=1)[:, None]
        index[src][pos] = [len(v), len(bank), len(normals), runs]
        print(src, pos, key, len(patch), '->', len(normals))
        for arr in (xyz[good], normals.repeat(3, axis=0), out[good, :, 3:]):
            bank.extend(arr.tobytes())
    head = json.dumps(index, separators=(',', ':')).encode()
    (OUT / 'station_edges.bin').write_bytes(struct.pack('<I', len(head)) + head + bank)


if __name__ == '__main__':
    build()

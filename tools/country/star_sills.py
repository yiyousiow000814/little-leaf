"""Feather elevated footpaths into the new Xingchuan entrance slopes."""
from collections import defaultdict
from functools import lru_cache
import numpy as np
import entry_street as es
import entry_finish
import street_reveals as sr

TARGET = es.TARGET.with_name('star_sills.bin')
# The 37 raised pavement lips and one short landing found in doorway_walk.
# House and gate ordinal in the design, never a fixed world coordinate.
LIPS = [
    (6906, 0), (18307, 1), (6922, 0), (6922, 1), (6922, 2), (15178, 0),
    (7111, 0), (18144, 0), (18175, 0), (7288, 1), (7011, 1), (15224, 1),
    (18081, 0), (18132, 0), (18132, 1), (18176, 0), (18200, 0), (18238, 0),
    (18287, 0), (18188, 0), (18189, 0), (18131, 0), (18083, 1), (18090, 0),
    (15286, 1), (10368, 0), (10369, 0), (18168, 0), (10374, 1), (7080, 0),
    (6838, 1), (10310, 0), (10217, 0), (10247, 0), (15163, 1), (15167, 1), (4130, 4),
]


@lru_cache(None)
def index():
    from doorway_walk import header
    f = TARGET.open('rb')
    _, tables = header(f)
    return f, f.tell(), {k: dict(zip(v[::2], v[1::2])) for k, v in tables.items()}


def patch(file, pos, v):
    from doorway_walk import apply
    return apply(v, index(), file, pos)


def pavement():
    # The local entries bank is applied after street_fix.gd, including the
    # older stair cutbacks. Preserve identical vertex order and colours.
    records, data = es.reveals()
    for name, pos, key, v, n, c in sr.streams('star'):
        if key not in {'Paving', 'Kerb', 'Sidewalk', 'Path'}:
            continue
        hit = records.get(name, {}).get(str(pos))
        if hit:
            size, offset, count, runs = hit
            assert len(v) == size
            def rebuild(old, start, dim):
                new = np.frombuffer(data, '<f4', count*3*dim, start).reshape(-1, 3, dim)
                return np.concatenate([old[i:j] for i, j in runs]+[new])
            v = rebuild(v, offset, 3)
            c = rebuild(c, offset+count*72, 4)
        yield name, pos, key, v, c


def extension(q):
    # Close the gap between the bottom of the single step and the slanted
    # paving edge. The last few centimetres overlap under the tread.
    x, y, z, c, s = q[1:6]
    def pt(u, d, h):
        return [x+c*u+s*d, y+h, z+s*u-c*d]
    a, b = pt(-.62,-.96,-.11), pt(.62,-.96,-.11)
    d, e = pt(-.62,-.26,-.064), pt(.62,-.26,-.064)
    return np.array([[a,d,b],[b,d,e]],'<f4')


def walls(raised, door_packets):
    from entry_corridor import corrected
    folder = es.core.ROOT / 'town/star'
    for j, rows in enumerate(es.core.read_json(folder / 'houses.json')['streams']):
        name = folder / f'houses{j:02d}.bin'
        with name.open('rb') as fp:
            for mat, owner in rows:
                if mat != 'Walls' or owner not in raised:
                    for _ in range(4):
                        es.core.read(fp, False)
                    continue
                addr = name.relative_to(es.core.ROOT).as_posix(), fp.tell()
                data = np.concatenate([es.core.read(fp).reshape(-1, 3, m)
                                       for m in (3, 3, 4)], axis=2)
                es.core.read(fp, False)
                if addr in door_packets:
                    data = corrected(data, door_packets[addr])
                yield owner, addr, data


def drape_hems(grouped, patches, door_packets):
    # Keep the specified 1.75 m outer hem. Gather the middle so a raised
    # street does not bring a rigid noren into the entry capsule.
    raised = {18307:1, 15178:0, 7111:0, 18144:0, 18175:0, 7288:1, 15224:1,
              18081:0, 18176:0, 18200:0, 18238:0, 18083:1, 18090:0,
              6838:1, 10247:0, 15163:1, 15167:1}
    changed = set()
    for k, addr, data in walls(raised, door_packets):
        x, y, z, c, s = grouped[k][raised[k]][1:6]
        basis = np.array([[c, 0, s], [0, 1, 0], [s, 0, -c]])
        local = (data[:,:,:3] - [x, y, z]) @ basis.T
        u, h, d = local.transpose(2,0,1)
        bottom = (abs(h-1.75)<.004)&(abs(d+.06)<.004)&(abs(u)<.68)
        selected = bottom.any(1)
        if not selected.any():
            continue
        part = data.copy()
        part[:,:,1][bottom] += .145*np.clip(1-(u[bottom]/.68)**2,0,1)
        spans = np.flatnonzero(np.diff(np.r_[0,selected,0])).tolist()
        patches[addr] = (spans,[(-1,part[selected])])
        changed.add(k)
    print('Gathered hems', len(changed))
    if changed != set(raised):
        raise ValueError(('missing drapes', set(raised) - changed))


def build(gates, door_packets):
    grouped = defaultdict(list)
    for g in gates:
        grouped[int(g[0])].append(g)
    lips = [grouped[i][j] for i, j in LIPS]
    lower = grouped[18393][1]
    patches = {}
    changed, landing = set(), False
    for name, pos, key, v, color in pavement():
        low, high = v.min((0,1)), v.max((0,1))
        dst = v.copy()
        for i, gate in enumerate(lips):
            x, y, z, c, s, width = gate[1:7]
            if not (low[0]-3 < x < high[0]+3 and low[2]-3 < z < high[2]+3):
                continue
            u = (v[:,:,0]-x)*c + (v[:,:,2]-z)*s
            d = (v[:,:,0]-x)*s - (v[:,:,2]-z)*c
            h = v[:,:,1]-y
            fade = np.clip(np.maximum(abs(u)-width/2-.14, 0)/.9, 0, 1)
            fade = np.maximum(fade, np.clip((abs(d)-.14)/1.46, 0, 1))
            weight = 1-fade*fade*(3-2*fade)
            take = (h>.022)&(h<.55)&(weight>0)
            if not take.any():
                continue
            changed.add(i)
            adjusted = y + h - np.maximum(0,h-.022)*weight*.91
            dst[:,:,1][take] = np.minimum(dst[:,:,1], adjusted)[take]
        mask = (dst != v).any(axis=(1,2))
        points, colors = dst[mask], color[mask]
        if not landing and key=='Sidewalk' and np.any(np.hypot(v[:,:,0]-lower[1],v[:,:,2]-lower[3])<1.):
            points = np.concatenate([points,extension(lower)])
            colors = np.concatenate([colors,np.broadcast_to([.76,.70,.64,1.],(2,3,4))])
            landing = True
        if not len(points):
            continue
        cross = np.cross(points[:,2]-points[:,0], points[:,1]-points[:,0])
        normals = cross / np.maximum(np.linalg.norm(cross,axis=1)[:,None],1.e-9)
        normals = np.repeat(normals[:,None,:], 3, axis=1)
        tri = np.concatenate([points,normals,colors], axis=2).astype('<f4')
        spans = np.flatnonzero(np.diff(np.r_[0,mask,0])).tolist()
        patches[name,pos] = (spans,[(-1,tri)])
    print('Pavement lips',len(changed),'landing',landing,'streams',len(patches))
    if not landing or len(changed)!=len(lips):
        raise ValueError([LIPS[i] for i in range(len(lips)) if i not in changed])
    drape_hems(grouped, patches, door_packets)
    return entry_finish.encode([], patches)

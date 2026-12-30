"""Dress V14's existing closed crowns with #740's leaf cards; lod.bin stays immutable.
Run from repo root with Python 3.14, numpy, scipy. Source equations: gushu14.py
(shape/sky/leafy) and 6914b995 近看/程序/put5.py (quad construction, split, normals).
"""
from compression import zstd
from pathlib import Path
import csv
import io
import struct

import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import maximum_filter

from bough_cut import BASE, domain, leaf_cut, source
from elder_lod import buffers, raw

REPORT = Path("docs/design/godot3d/homes/limbs/crown")


def length(x):
    return np.linalg.norm(x, axis=-1, keepdims=True)


def unit(x):
    return x / np.maximum(length(x), 1.e-9)


def centerlines():
    # All walks, not just B2/G10. Interpolate sparse 1m+ linework.
    lines = []
    for r in source()['走法']:
        samples = np.array(r['中线'])
        t = np.arange(0., samples[-1, 0]+.4, .4)
        lines.append(np.column_stack([np.interp(t, samples[:, 0], v)
                                      for v in samples[:, [1, 3, 2]].T]))
    return cKDTree(np.vstack(lines))


def palette(rgb):
    # V14 encoded direct sun in RGB and had no openness. Preserve clump hue
    # but take the five base paints from gushu14 before applying sky lighting.
    swatches = np.array([[138,186,92], [152,192,90], [120,178,96],
                         [164,196,90], [110,170,100]]) / 255.
    paints = .6*swatches + .4*swatches[0]
    return paints[(unit(rgb) @ unit(paints).T).argmax(1)]


class Canopy:
    def __init__(self, full):
        self.walk = centerlines()
        self.axes = cKDTree(domain()[0][0][:, [0, 2, 1]])
        houses = source()['屋']
        self.buildings = np.array([h['地板中心'] for h in houses])[:, [0, 2, 1]]
        self.extent = .5*np.array([[max(h['宽'], h.get('最大宽', 0)), h['高'],
                                     h.get('最大深', h.get('最多往里', h['宽']))] for h in houses])
        self.buildings[:, 1] += self.extent[:, 1]
        self.radius = length(self.extent).ravel() + 3.6
        self.homes = cKDTree(self.buildings)
        # Estimate the nearest overhead clump at every vertex. Existing crown
        # buffers have opaque alpha 1, but the reference expects sky exposure.
        v = full[0]
        self.origin = v[:, [0, 2]].min(0)
        self.top, self.bottom = v[:, 1].max(), 94.16+560.
        ij = self.grid(v)
        height = np.zeros(ij.max(0)+1)
        np.maximum.at(height, tuple(ij.T), v[:, 1])
        self.sky = maximum_filter(height, 3)

    def grid(self, v):
        return ((v[:, [0, 2]] - self.origin) / 22.).astype(int)

    def sky_light(self, v, n):
        lay = np.clip((v[:, 1] - self.bottom) / (self.top - self.bottom), 0, 1)
        exposure = np.clip(1-(self.sky[tuple(self.grid(v).T)]-v[:, 1])/128, 0, 1)
        slope = ((v[:, 0]-2970)*.765-(v[:, 2]-3870)*.644-250.)/520
        return np.clip(-.02+.17*lay+.34*(n[:, 1]*.5+.5)+.27*exposure-.13*np.tanh(slope), 0, 1)

    def safe(self, quad):
        # Bound the entire quad, not just its pivot. Include the tip drift
        # and conservative spherical envelopes around all 176 houses.
        center = quad.mean(1)
        r = length(quad-center[:, None]).max(1)[:, 0]
        path = self.walk.query(center, distance_upper_bound=60.)[0] - r
        free = path > 17.4
        nearby = self.homes.query(center, distance_upper_bound=80.)[0] < r+self.radius.max()
        idx = np.flatnonzero(nearby)
        if len(idx):
            clearance = length(center[idx, None] - self.buildings)[..., 0] - self.radius
            free[idx] &= clearance.min(1) > r[idx]
        return free

    def patch(self, mesh, seed):
        v, n, c, f = mesh
        rng = np.random.default_rng(seed*7+1)
        # In V14 an entire leaf cushion is a shared-index surface. Keep its
        # topology, using the authored triangles as anchors for gushu14's
        # loose leaves. Sample one surface per pair, biased to exposed faces.
        face = f[~leaf_cut(v, f)]
        p = v[face]
        normal = unit(n[face].mean(1))
        light = self.sky_light(p.mean(1), normal)
        near = self.axes.query(p.mean(1), distance_upper_bound=340.)[0] < 330.
        chosen = rng.random(len(p)) < np.where(near, .75, .24+.65*light)
        # Keep the 3-km canopy affordable but concentrate extra anchors along
        # the walkways, where single oversize clumps can dominate a whole view.
        d = self.walk.query(p.mean(1), distance_upper_bound=140.)[0]
        freq = (chosen.astype(int) + 4*(d<85.) + (d<140.))
        idx = np.repeat(np.arange(len(p)), freq)
        loc, xyz, normal = face[idx], p[idx], normal[idx]
        weight = rng.dirichlet([2., 2., 2.], len(loc))
        q = np.einsum('ij,ijk->ik', weight, xyz)
        rgb = c[loc, :3].mean(1)
        tint = np.column_stack((palette(rgb), self.sky_light(q, normal)))
        edge = length(xyz[:, 1] - xyz[:, 2])
        axis = unit(normal*[.7, .14, .7]+rng.normal(0., .6, q.shape)+[0, -.25, 0])
        side = unit(np.cross(normal+rng.normal(0., .5, q.shape), axis))
        # The same triangle proportions and float32 hash selection as put5.
        scale = (4.6+.011*np.clip(edge*3., 8, 185))*rng.uniform(.6, 1.45, edge.shape)
        a, s = axis*scale, side*scale
        triangle = np.stack([q-.8*a+.3*s, q+a, q-.3*a-.42*s], 1).astype('<f4')
        pick = (np.abs(np.sin(triangle[:, 0, 0]*12.9898+triangle[:, 0, 2]*78.233))*43758.5)%1 < .5
        wide = self.foliage(triangle[pick], normal[pick], tint[pick], rng)

        # Small sprays form the trailing fringe behind the 17m walking buffer.
        # Neither hanging gates nor the 231 new bough meshes are copied here.
        fringe = self.walk.query(q, distance_upper_bound=70.)[0] < 70.
        base = np.repeat(q[fringe], 3, axis=0)
        q = base + rng.normal(0., [.8, .7, .8], base.shape)
        axis = unit(rng.normal(0., .5, q.shape)+[0, -.7, 0])
        side = unit(np.cross(axis, rng.normal(size=q.shape)))
        norm = np.cross(axis, side)
        norm *= np.sign(norm[:, 1:2]+1.e-6)
        size = rng.uniform(.35, .8, (len(q), 1))
        mid = q+.1*size*axis
        # Diagonal of the original diamond is 1.8 * size.
        a = axis*size*.9*1.55
        s = side*size*.9*1.3
        spray = np.stack([mid-a-s, mid-a+s, mid+a+s, mid+a-s], 1)
        safe = self.safe(spray)
        colors = np.repeat(tint[fringe], 3, axis=0)
        small = spray[safe], np.repeat(norm[safe, None], 4, axis=1), colors[safe]
        return wide, small

    def foliage(self, p, normal, color, rng):
        apex = length(np.roll(p, 1, axis=1)-np.roll(p, -1, axis=1)).argmin(1)[:, 0]
        i = np.arange(len(p))
        a, b, c = [p[i, (apex+k)%3] for k in range(3)]
        height = (b+c)*.5-a
        mid = a+.5*height
        side = c-b
        side -= height * np.sum(side*height, axis=1, keepdims=True)/np.maximum(length(height)**2, 1.e-6)
        v, u = height*.74, unit(side)*length(height)*.74
        split = self.axes.query(mid, distance_upper_bound=340.)[0] < 330.
        idx = np.r_[np.flatnonzero(~split), np.repeat(np.flatnonzero(split), 7)]
        big = split[idx]
        number = int(big.sum())
        u, v, mid = (x[idx].astype(float) for x in (u, v, mid))
        x, y = u[big], v[big]
        n, size = unit(np.cross(x, y)), length(x)
        angle = rng.uniform(0., 6.28, (number, 1))
        offset = (x*np.cos(angle)+y*np.sin(angle))*np.sqrt(rng.random((number, 1)))*.62
        mid[big] += offset+n*size*rng.normal(0., .2, (number, 1))
        turn = rng.uniform(0., 6.28, (number, 1))
        x = unit(x)*np.cos(turn)+unit(y)*np.sin(turn)
        y = np.cross(n, x)
        tilt = rng.normal(0., .5, (number, 2))
        width = size*rng.uniform(.34, .60, (number, 1))
        u[big], v[big] = unit(x+n*tilt[:, :1])*width, unit(y+n*tilt[:, 1:])*width
        quad = np.stack([mid-v-u, mid-v+u, mid+v+u, mid+v-u], 1)
        shade = color[idx].copy()
        shade[big, 3] += rng.normal(0., .13, number)
        norm = unit(.55*normal[idx, None]+.85*unit(quad-mid[:, None]))
        keep = self.safe(quad)
        return quad[keep], norm[keep], np.clip(shade[keep], 0, 1)


class Anchor:
    """Keep the painted center attached to a real retained surface at every tier.

    A simplified clump can retreat by tens of metres. Restrict attachment to
    the same neighborhood; never move a card across an empty gap to another tree.
    """
    def __init__(self, tri):
        self.tri = tri.astype(float)
        self.idx = cKDTree(tri.mean(1))

    def pin(self, p):
        if not len(p):
            return p
        center = p.mean(1)
        candidates = self.idx.query(center, k=4)[1]
        a,b,c = np.moveaxis(self.tri[candidates], 2, 0)
        ab, ac = b-a, c-a
        w = center[:,None]-a
        n = np.cross(ab, ac)
        den = np.maximum((n*n).sum(-1, keepdims=True), 1.e-12)
        u = (np.cross(w,ac)*n).sum(-1, keepdims=True) / den
        v = (np.cross(ab,w)*n).sum(-1, keepdims=True) / den
        u, v = np.maximum(u,0.), np.maximum(v,0.)
        xyz = a+(u*ab + v*ac)/np.maximum(1., u+v)
        # The resulting barycentric coordinates are always on the triangle.
        vec = xyz - center[:, None]
        offset = vec[np.arange(len(vec)), length(vec)[...,0].argmin(1)]
        moved = p + offset[:, None]
        return moved

def encode(layer, stride, anchor, canopy):
    # Prefix thinning preserves VERTEX_ID and atlas orientation of retained
    # quads. The split operation batches neighbours, so shuffle once per page.
    n = len(layer[0])
    index = np.random.default_rng(41).permutation(n)[:(n+stride-1)//stride]
    p, normals, paint = [values[index] for values in layer]
    moved = anchor.pin(p)
    keep = (length(moved[:,0]-p[:,0])[:,0] < 10.) & canopy.safe(moved)
    p, normals, paint = moved[keep], normals[keep], paint[keep]
    tri = np.arange(len(p))[:, None, None]*4 + np.array([[0,1,2],[0,2,3]])
    return buffers(p.astype('<f4'), normals.astype('<f4'),
                   np.repeat(paint, 4, axis=0).astype('<f4'), tri.astype('<i4')), len(p)


def read(fp):
    return [np.frombuffer(raw(fp), kind).reshape(-1, size)
            for kind, size in [('<f4', 3), ('<f4', 3), ('<f4', 4), ('<i4', 3)]]


def bake():
    with (BASE/'crown0.bin').open('rb') as fp:
        canopy = Canopy(read(fp))
    payloads = [bytearray(), bytearray()]
    header, rows = [], []
    with (BASE/'lod.bin').open('rb') as stream:
        count = struct.unpack('<I', stream.read(4))[0]
        data = np.frombuffer(stream.read(count*76), '<i4').reshape(count, -1)
        base = stream.tell()
        for page, row in enumerate(data):
            if row[0] != 1:
                continue
            for tier in ([3] if page == count-1 else range(3)):
                pos = 7+4*(tier%3)
                offset, packed, size, total = row[pos:pos+4]
                stream.seek(base+int(offset))
                block = zstd.decompress(stream.read(packed))
                assert len(block) == size
                v, n, c, f = mesh = read(io.BytesIO(block))
                if tier == 0:
                    wide, small = canopy.patch(mesh, page)
                mask = leaf_cut(v, f)
                # The original buffer did not carry sky openness.
                color = c.copy()
                color[:, :3] = .85 * palette(c[:, :3])
                color[:, 3] = np.clip(canopy.sky_light(v, n)-.13, 0., 1.)
                core = buffers(color, f[~mask] if mask.any() else f[:0])
                anchor = Anchor(v[f[~mask]])
                cards, nw = encode(wide, (1, 2, 30)[tier], anchor, canopy) if tier < 3 else (bytes(16), 0)
                sprays, ns = encode(small, (1, 3)[tier], anchor, canopy) if tier < 2 else (bytes(16), 0)
                buf = core + cards + sprays
                blob = zstd.compress(buf, level=5)
                faces = total - int(mask.sum()) + 2*(nw+ns)
                rows.append([page, tier, total, mask.sum(), nw, ns, faces])
                bank = int(tier == 0)
                payload = payloads[bank]
                header.append([offset+base, bank, len(payload), len(blob), len(buf), faces])
                payload.extend(blob)
    counts = np.array(rows)
    for i in range(4):
        sample = counts[counts[:, 1] == i]
        base_faces = data[:-2, 10+4*i].sum() if i<3 else data[-2:, 10].sum()
        total = base_faces + sum(sample[:, 6]-sample[:, 2])
        print(i, sample[:, 2:].sum(0), 'whole tree', total)
        assert total < [1800000, 1000000, 200000, 20000][i]
    prefix = struct.pack('<I',len(header)) + np.asarray(header, dtype='<i4').tobytes()
    for i, payload in enumerate(payloads):
        path = BASE / ('crown_cards.bin', 'crown_near.bin')[i]
        print(path, len(payload))
        assert len(payload) < 45_000_000
        path.with_suffix('.tmp').write_bytes((prefix if i==0 else b'') + payload)
        path.with_suffix('.tmp').replace(path)
    REPORT.mkdir(parents=True, exist_ok=True)
    with (REPORT/'pages.csv').open('w', newline='', encoding='utf8') as fp:
        writer = csv.writer(fp, lineterminator='\n')
        writer.writerow(['page','tier','core_triangles','cut','foliage_cards','spray_cards','triangles'])
        writer.writerows(rows)


if __name__ == '__main__':
    bake()

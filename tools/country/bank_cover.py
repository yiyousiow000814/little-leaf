"""Banks beside hard yards, and the shoulders of parking places.

python tools/country/bank_cover.py
Regrades the bank of the plough station at 雪口驿 (places/gate_bank.bin) and
plants it, then lists the flat green shoulders for places/verge_paint.gd. Run after rebuilding terrain/atlas,
cover/pages or the towns. Needs numpy, shapely, Pillow.
"""
import io, json, struct, zlib
import numpy as np
import shapely as sh
from PIL import Image
from snow_streets import ROOT, batches, chunk

T = ROOT / 'terrain'
with open(T / 'atlas/full.bin', 'rb') as f: DEM = np.frombuffer(chunk(f), '<f4').reshape(2934, 4668)
with open(T / 'atlas/full.bin', 'rb') as f: EARTH = np.frombuffer([chunk(f) for _ in range(6)][5], np.uint8).reshape(2934, 4668, 3)
TONE = np.array(Image.open(io.BytesIO((T / 'cover/region.bin').read_bytes())).convert('RGB')).astype(int)


def layers():
    text = (T / 'world.gd').read_text()
    line = next(l for l in text.splitlines() if 'for path in ["rooms/soil"' in l)
    return json.loads(line[line.index('['):line.rindex(']') + 1])


def foundations(skip=()):
    out = {}
    for name in layers():
        p = T / (name + '.bin')
        if name in skip or not p.exists(): continue
        b, at = p.read_bytes(), 0
        while at < len(b):
            page, n = struct.unpack_from('<16sI', b, at); at += 20
            out.setdefault(page.rstrip(b'\0').decode(), []).append(np.frombuffer(b, '<u4,<f4', n, at)); at += n * 8
    return out


def base(i, j):
    """Survey height on the 1 m lattice of a page."""
    u = (np.arange(769) + i * 768) / 6; v = (np.arange(769) + j * 768) / 6
    u = np.clip(u, 0, DEM.shape[1] - 1.001); v = np.clip(v, 0, DEM.shape[0] - 1.001)
    a, b = u.astype(int), v.astype(int); fu, fv = u - a, (v - b)[:, None]
    top = DEM[b][:, a] * (1 - fu) + DEM[b][:, a + 1] * fu
    return top * (1 - fv) + (DEM[b + 1][:, a] * (1 - fu) + DEM[b + 1][:, a + 1] * fu) * fv


def lift(name, grades):
    with open(T / 'atlas' / name, 'rb') as f: out = np.frombuffer(chunk(f), '<f4').copy()
    for g in grades.get(name, []): out[g['f0']] = g['f1']
    return out.reshape(769, 769)


def gate():
    """The drop from 雪口公路 to the court: an even slope instead of a ledge and a hump.
    Under the raised parking place the ground follows what lies outside, so that it ends cleanly at the walls."""
    ox, oz = 8 * 768 + 3, 771
    ground = base(8, 1); old = ground + lift('8_1.bin', foundations(skip=['places/gate_bank']))
    high, low, raised = [sh.box(6797.2, 1212.4, 6802, 1222)], [], []
    for kind, path, at, raw in batches('snowgate'):
        if not raw[0] or kind not in ('Sidewalk', 'Paving'): continue
        p = np.frombuffer(raw[0], '<f4').reshape(-1, 3, 3).astype(float); m = p.mean(1)
        near = (abs(m[:, 0] - 6789) < 14) & (abs(m[:, 2] - 1214) < 14)
        f = sh.polygons(p[:, :, [0, 2]]); near &= sh.area(f) > 1e-6; up = m[:, 1] > 26.4
        if kind == 'Sidewalk': high += list(f[near])
        else: raised += list(f[near & up]); low += list(f[near & ~up])
    high, low, raised = (sh.union_all(sh.buffer(np.array(a), .01)) for a in (high, low, raised))
    new, inner = {}, []
    for x in range(6782, 6800):
        for z in range(1202, 1220):
            q = sh.Point(x, z)
            if raised.distance(q) < .4: inner.append((x, z)); continue
            if x > 6797 or z < 1211 or high.contains(q) or low.contains(q): continue
            a, b = q.distance(high), q.distance(low)
            t = min(a / max(min(a + b, 7.), 1e-6), 1); t = t * .55 + t * t * (3 - 2 * t) * .45
            new[x, z] = 27.08 * (1 - t) + 24.92 * t
    around = [(x, z) for x in range(6787, 6801) for z in range(1202, 1218) if raised.distance(sh.Point(x, z)) >= .4 and raised.distance(sh.Point(x, z)) < 2.4]
    level = np.array([new.get(k, old[k[1] - oz, k[0] - ox]) for k in around]); around = np.array(around)
    for x, z in inner:
        w = ((around - (x, z)) ** 2).sum(1) ** -2.; new[x, z] = min(26.95, (w * level).sum() / w.sum())
    records = [((z - oz) * 769 + x - ox, y - ground[z - oz, x - ox]) for (x, z), y in new.items()]
    with open(T / 'places/gate_bank.bin', 'wb') as f:
        f.write(struct.pack('<16sI', b'8_1.bin', len(records)) + np.array(records, dtype='<u4,<f4').tobytes())
    print('gate bank', len(records), 'points')


def tufts():
    """Wild grass on the bank at the gate. The shader paints every other bank as grass by its slope."""
    page = T / 'cover/pages/8_1.bin'; raw = page.read_bytes(); n = struct.unpack_from('<I', raw)[0]; w = n * 768
    cover = np.frombuffer(zlib.decompress(raw[4:]), np.uint8).reshape(w, w, 4).copy()
    h = base(8, 1) + lift(page.name, foundations()); gz, gx = np.gradient(h)
    z, x = np.nonzero(np.isin(cover[..., 0], (2, 5))); px, pz = x / n + 8 * 768 + 3, z / n + 771
    near = (px > 6780) & (px < 6797) & (pz > 1210) & (pz < 1220) & (np.hypot(gx, gz)[(z / n).astype(int), (x / n).astype(int)] > .2)
    z, x = z[near], x[near]; rng = np.random.default_rng(81)
    cover[z, x] = np.c_[np.full(len(z), 2), 9 + 16 * rng.random(len(z)), np.zeros(len(z)), 255 - 70 * (rng.random(len(z)) > .7)].astype(np.uint8)
    page.write_bytes(struct.pack('<I', n) + zlib.compress(cover.tobytes(), 9)); print('grass on', len(z), 'cells')


def shoulders():
    """Which batches hold flat green shoulders, and what kind of ground surrounds them."""
    index, spots = {}, []
    for info in sorted((ROOT / 'town').glob('*/earth.json')):
        for j, stream in enumerate(json.loads(info.read_text())['streams']):
            path = info.parent / f'earth{j:02d}.bin'
            with open(path, 'rb') as f:
                for row in stream:
                    at = f.tell(); raw = [chunk(f) for _ in range(4)]
                    if row[0] != 'Paving' or not raw[0]: continue
                    c = (np.frombuffer(raw[2], '<f4').reshape(-1, 3, 4)[:, 0, :3] * 255).round()
                    k = (c == (154, 165, 107)).all(1)
                    if k.any():
                        index.setdefault(str(path.relative_to(ROOT)), []).append(at)
                        spots.append(np.frombuffer(raw[0], '<f4').reshape(-1, 3, 3)[k].mean(1)[:, [0, 2]])
    (T / 'places/verge_paint.json').write_text(json.dumps(index, separators=(',', ':')))
    spots = np.concatenate(spots); cells = np.unique((spots // 48).astype(int), axis=0)
    tint = np.array(Image.fromarray(EARTH).resize((584, 367), Image.BOX))
    out = np.zeros((367, 584, 4), np.uint8); out[...] = (2, 12, 0, 255); pages = {}
    for x, z in np.unique(np.concatenate([cells + (a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)]), axis=0):
        votes = np.zeros(256)
        name = f'{int((x * 48 - 3) // 768)}_{int((z * 48 - 3) // 768)}.bin'; f = T / 'cover/pages' / name
        if name not in pages and f.exists():
            raw = f.read_bytes(); n = struct.unpack_from('<I', raw)[0]
            with open(T / 'atlas' / name, 'rb') as g: chunk(g); local = np.frombuffer(chunk(g), np.uint8).reshape(769, 769, 4)
            pages[name] = np.frombuffer(zlib.decompress(raw[4:]), np.uint8).reshape(n * 768, n * 768, 4), n, local
        if name not in pages: continue
        page, n, local = pages[name]; u, v = int((x * 48 - 3) % 768) * n, int((z * 48 - 3) % 768) * n
        votes += np.bincount(page[max(0, v - 24 * n):v + 72 * n, max(0, u - 24 * n):u + 72 * n, 0].ravel(), minlength=256)
        a, b = u // n, v // n; near = local[max(0, b - 24):b + 72, max(0, a - 24):a + 72].reshape(-1, 4); near = near[near[:, 3] > 127, :3]
        if len(near) > 200: tint[z, x] = np.median(near, 0)
        sand, snow, green = votes[6], votes[8], votes[[1, 2, 3, 7]].sum()
        if snow > max(sand, green): out[z, x] = (8, 0, 0, 255)
        elif sand > green or votes[5] > 0 and TONE[z, x, 0] > TONE[z, x, 1] + 10: out[z, x] = (6 if votes[6] > 4 * votes[5] else 5, 0, 0, 255)
    Image.fromarray(out).save(T / 'cover/verge.bin', 'PNG')
    Image.fromarray(tint).save(T / 'cover/verge_tint.bin', 'PNG')
    print('shoulders', len(spots), 'triangles', {a: len(b) for a, b in index.items()}, 'kinds', np.unique(out[cells[:, 1], cells[:, 0], 0], return_counts=True))


if __name__ == '__main__':
    gate(); tufts(); shoulders()

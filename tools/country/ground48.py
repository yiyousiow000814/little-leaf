"""#740 f26bba94. After the yard and lamp cuts, before building walk surfaces."""

import json
import numpy as np
from scipy.spatial import cKDTree
import places as c
from entry_audit import decode
from entry_finish import encode


def packets(slug, sources):
    p = c.ROOT / "town" / slug / "earth.json"
    for layer, path, names, head in c.sources(p, c.read_json(p)):
        if layer not in sources:
            continue
        with path.open("rb") as f:
            for key, _ in names:
                offset = f.tell()
                tri = np.concatenate(
                    [c.read(f).reshape(-1, 3, k) for k in [3, 3, 4]], axis=2
                )
                c.read(f, False)
                yield (path.relative_to(c.ROOT).as_posix(), offset), key, tri


def shared():
    for slug in ["antler", "barley"]:
        hits = {}
        for addr, key, tri in packets(slug, {"earth", "streets", "fixtures", "yards"}):
            t = tri[:, :, :3]
            near = np.max(abs(t[:, 0, [0, 2]] - [27010.43, 9366.17]), axis=1) < 8
            if not near.any():
                continue
            assert key not in hits
            hits[key] = addr, t, near
        if slug == "antler":
            main = hits
    _, yard = decode(c.OUT / "yard_fix.bin", True)
    lamps = json.loads((c.OUT / "lamp_shifts.json").read_bytes())
    for key, (addr, t, near) in hits.items():
        other, source, _ = main[key]

        # Same world streaming grid. Only identical triangles at this crossing.
        def tile(t):
            return ((t.min((0, 1)) + t.max((0, 1))) * 0.5 // 64)[[0, 2]]

        assert np.array_equal(tile(t), tile(source))
        if key == "Marking":
            # Both crossing exports receive exactly the same surveyed correction.
            assert addr[1] == 768086 and other[1] == 2702535
        if key == "Props":
            path, off = addr
            length, items = lamps[path][str(off)]
            assert length == len(t) and all(
                not gap and start + n < np.flatnonzero(near)[0]
                for start, n, _, gap in items
            )
            prefix = sum(n for _, n, _, _ in items)
            near, t = near[prefix:], t[prefix:]
        if key == "Stone":
            spans, _ = yard[addr]
            assert (
                spans == [4640, 4678]
                and np.flatnonzero(near)[0] > 4678
                and other not in yard
            )
            near, t = near[38:], t[38:]
        d, _ = cKDTree(source.reshape(-1, 9)).query(t.reshape(-1, 9), p=np.inf)
        mask = near & (d < 0.00001)
        spans = np.flatnonzero(np.diff(np.r_[False, mask, False])).tolist()
        print(key, addr, mask.sum())
        yield addr, (spans, [])


def winter():
    rows = json.loads((c.ROOT / "town/kasa/yards.json").read_bytes())["terraces"]
    # Keep naturally waterlogged paddies first. Select remaining wet plots
    # from the original mirror material, not per-triangle random noise.
    water = {r[0] for r in rows if r[1] == "paddyw"}
    wet = sorted({r[0] for r in rows if r[1] == "paddy"})
    count = len(set(r[0] for r in rows))
    ice = water.union(
        np.asarray(wet)[
            np.linspace(0, len(wet) - 1, count // 3 - len(water)).round().astype(int)
        ]
    )
    assert count == 231 and len(ice) == 77
    print("ice plots", len(ice), "snow plots", count - len(ice))
    tags = np.array([r[0] for r in rows])
    centres = np.asarray([r[2:5] for r in rows])
    cells = cKDTree(centres * [1, 1, 100000])
    rng = np.random.default_rng(74048)
    for addr, key, t in packets("kasa", {"yards"}):
        if key not in ("Field", "RiceMirror", "Bund"):
            continue
        old = len(t)
        xyz = t[:, :, :3]
        if key == "Bund":
            # Preserve vertical sides below the old rim. Raise only the
            # horizontal cap and the connected upper edge of its riser.
            delta = np.ptp(t[:, :, 1], axis=1)
            cap = delta < 0.001
            lip = np.abs(delta - 0.153) < 0.001
            selected = cap | lip
            top = (xyz[:, :, 1] == xyz[:, :, 1].max(1, keepdims=True)) & selected[
                :, None
            ]
            t[:, :, 1][top] += 0.22
            t[:, :, 6:9][cap] = [0.96, 0.97, 0.99]
            t[:, :, 6:9][lip] = [0.75, 0.82, 0.89]
            # Preserve variation on exposed lower faces.
        else:
            h = xyz.mean(1, dtype=float)[:, [0, 2, 1]]
            dist, _ = cells.query(h * [1, 1, 100000])
            assert dist.max() < 120
            frozen = np.zeros(old, dtype=bool)
            for value, cls in [(141, "paddyw"), (160, "paddy")]:
                choose = np.rint(t[:, 0, 6] * 255) == value
                if not choose.any():
                    continue
                candidates = np.flatnonzero([r[1] == cls for r in rows])
                d, n = cKDTree(centres[candidates] * [1, 1, 100000]).query(
                    h[choose] * [1, 1, 100000]
                )
                assert d.max() < 120
                frozen[choose] = np.isin(tags[candidates[n]], list(ice))
            xyz[:, :, 1] += np.where(frozen, 0.014, 0.22)[:, None]
            x, z = xyz[:, :, 0], xyz[:, :, 2]
            tone = (np.sin(x * 1.3 + z * 0.51) + np.cos(z * 0.67 - x * 0.13)) * 0.008
            t[:, :, 6:9] = (
                np.where(frozen[:, None, None], [0.69, 0.81, 0.85], [0.92, 0.95, 0.984])
                + tone[:, :, None]
            )
            # Cut rice ears left just above the drift. Sample mapped triangles
            # by surface area, not tessellation density.
            a, b, c0 = xyz.transpose(1, 0, 2)
            area = abs(np.cross(b - a, c0 - a)[:, 1]) * 0.5
            idx = np.flatnonzero(
                ~frozen
                & (rng.random(old) < np.minimum(area * 0.42, 0.86))
                & (area > 0.12)
            )
            if len(idx):
                centre = xyz[idx].mean(1)
                base = centre.copy()
                base[:, 1] -= 0.009
                angle = rng.uniform(-2.0, 2.0, len(base))
                width = (
                    np.column_stack([np.cos(angle), angle * 0, np.sin(angle)]) * 0.016
                )
                tip = centre + width * 1.5
                tip[:, 1] += rng.uniform(0.031, 0.081, len(tip))
                blades = np.stack((base - width, base + width, tip), axis=1)
                # shell.gdshader is double-sided. A back face would fight the front.
                n = np.cross(blades[:, 2] - blades[:, 0], blades[:, 1] - blades[:, 0])
                n /= np.linalg.norm(n, axis=1, keepdims=True)
                extra = np.ones((len(n), 3, 10), "<f4")
                extra[:, :, :3] = blades
                extra[:, :, 3:6] = n[:, None, :]
                extra[:, :, 6:9] = [0.65, 0.49, 0.29]
                t = np.concatenate([t, extra])
        yield addr, ([0, old], [(-1, t.astype("<f4"))])


if __name__ == "__main__":
    pieces = dict(shared())
    pieces.update(winter())
    for name in ("platforms", "platforms_out"):
        with (c.OUT / (name + ".bin")).open("rb") as fp:
            old = json.loads(fp.read(int.from_bytes(fp.read(4), "little")))[1]
            assert not set(old).intersection(addr[0] for addr in pieces)
    payload = encode([], pieces)
    print("packets", len(pieces), "bytes", len(payload))
    (c.OUT / "ground48.bin").write_bytes(payload)

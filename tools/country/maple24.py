"""Restore the court, bell tower and lookout from #740 大房子, rule 2.
Run in a checkout immediately before this change. Default only writes a shard.
"""

import json
import zlib
from math import cos, pi, sin
from pathlib import Path

import entry
import indoor_stairs as steps
import interior_bake as ib
import large_plan as lp
import numpy as np
import quay23 as q
import shapely as sh
from entry_finish import encode

KEYS = ("151", "157", "171")
REV = "37e10e89"
ENTRY = q.ENTRY.with_name("maple.bin")
ROOM = q.LOC.with_name("maple.bin")
timber = "5b3d28"
stone = "b9b1a0"
tile = "4a5563"
paper = "f5e3bb"
plaster = "efe8d8"


def region(game, shard):
    return q.region(game, shard, "maple", KEYS)


def octagon(vol):
    # The entrance is on a side, not an octagon vertex.
    a, b, c, d = vol["范围"]
    return sh.Polygon(
        [
            ((a + c) / 2 + (c - a) / 2 * cos(t), (b + d) / 2 + (d - b) / 2 * sin(t))
            for t in np.arange(8) * pi / 4 + pi / 8
        ]
    )


def plan(h):
    k = str(h["编号"])
    home = lp.normalize(h, "maple")
    p = home["位置"]
    x, z = p["门面正中"]
    y = p["一楼地板海拔"]
    c, s = p["往右"]
    first = h["里面"][0]["地板高"]
    for i, f in enumerate(home["里面"]):
        f["地板高"] -= first
        f.pop("护墙板", None)
        for r in f["房间"]:
            r.pop("地面", None)
            r.pop("吊灯", None)
            r["天花"] = None
        if k == "157" and i:
            # A new spiral hub per landing. Preserve the actual upper treads'
            # swept space as well as the next stair's drawing.
            prev = home["里面"][i - 1]["楼梯"][0]
            f["地板开口"] = [prev["范围"]]
    home["里面的东西"] = [r for r in home.get("里面的东西", []) if r["东西"] == "栏杆"]
    room = ib.Home(home, "maple")
    original = lp.footprint
    try:
        if k == "157":
            lp.footprint = octagon
            for f in home["里面"][1:]:
                # East landing, between the arriving and departing spirals.
                c1 = f["楼梯"][0]["范围"][2]
                c0 = f["地板开口"][0][2]
                room.z = f["地板高"]
                x0, x1 = c0 - 1, max(c0, c1) - 1
                poly = sh.Polygon(
                    [
                        (x0, 6.5),
                        (x0 + 1, 6.5 + np.tan(0.35)),
                        (x1 + 1, 6.5 + np.tan(0.35)),
                        (x1 + 1, 6.5 + np.tan(0.35 + 5.6)),
                        (x0 + 1, 6.5 + np.tan(0.35 + 5.6)),
                    ]
                ).buffer(0)
                room.slab(poly, 0, 0.14, *lp.PAVING[f["地面"]])
        payload, counts = room.export()
        base = sh.union_all([lp.footprint(r) for r in home["体量"]])
    finally:
        lp.footprint = original
    _, _, issues = steps.inspect(payload)
    if "foot" in issues:
        payload = steps.extend(payload, "maple", k)
    assert steps.inspect(payload) == (len(home["里面"]) - 1, counts[3], [])
    assert np.isfinite(steps.decode(payload)[2]).all()
    print(k, counts, steps.inspect(payload), flush=True)
    rec = [
        k,
        x,
        y + first,
        z,
        c,
        s,
        home["深"],
        home["宽"],
        0,
        0,
        len(payload),
        *counts,
        *base.bounds,
    ]
    return rec, zlib.compress(payload, 4)


class Shell:
    # Local coordinates u, v (into the building), height.
    def __init__(self, h, catalog):
        from collections import defaultdict

        self.h = h
        self.key = str(h["编号"])
        self.tris = defaultdict(list)
        self.catalog = catalog
        p = h["位置"]
        self.c, self.s = p["往右"]
        self.x, self.z = p["门面正中"]
        self.y = p["一楼地板海拔"]
        self.matrix = np.array([[self.c, 0, self.s], [self.s, 0, -self.c], [0, 1, 0.0]])

    def part(self, channel, tag, points, color):
        self.tris[channel, tag].append((points, color))

    def face(self, channel, points, color, tag=-1, both=False):
        for j in range(1, len(points) - 1):
            self.part(channel, tag, [points[0], points[j + 1], points[j]], color)
            if both:
                self.part(channel, tag, [points[0], points[j], points[j + 1]], color)

    def box(self, chan, rect, lo, hi, color, tag=-1):
        a, b, c, d = rect
        low = [(i, j, lo) for i, j in ((a, b), (c, b), (c, d), (a, d))]
        high = [(i, j, hi) for i, j, _ in low]
        self.face(chan, low[::-1], color, tag)
        self.face(chan, high, color, tag)
        for n in range(4):
            self.face(chan, [low[n - 1], low[n], high[n], high[n - 1]], color, tag)

    def rod(self, p, r, radius, color, chan="Timber", n=8):
        d = np.subtract(r, p)
        if np.linalg.norm(d) < 0.001:
            return
        d = d / np.linalg.norm(d)
        a = np.cross(d, [0, 0, 1] if abs(d[2]) < 0.95 else [1, 0, 0])
        a *= radius / np.linalg.norm(a)
        b = np.cross(d, a)
        offsets = np.array([a * cos(t) + b * sin(t) for t in np.arange(n) * 2 * pi / n])
        for i in range(n):
            u, v = offsets[i - 1 : i + 1] if i else (offsets[-1], offsets[0])
            self.face(chan, [p + u, p + v, r + v, r + u], color)
        self.face(chan, (p + offsets)[::-1], color)
        self.face(chan, r + offsets, color)

    def turn(self, x, v, y, profile, color):
        # Bell flares at the lip, gilded finial is spherical.
        def ring(a):
            return [(x + r * cos(a), v + r * sin(a), y + z) for r, z in profile]

        prev = ring(0)
        for i in range(1, 25):
            nxt = ring(pi * i / 12)
            for j in range(1, len(prev)):
                self.face(
                    "Paint",
                    [prev[j - 1], nxt[j - 1], nxt[j], prev[j]],
                    color,
                    both=True,
                )
            prev = nxt

    def material(self, name):
        records = []
        for (channel, tag), batch in self.tris.items():
            if channel != name:
                continue
            tri = np.array([r[0] for r in batch]) @ self.matrix
            n = np.cross(tri[:, 2] - tri[:, 0], tri[:, 1] - tri[:, 0])
            area = np.linalg.norm(n, axis=1)
            mask = area > 1e-7
            out = np.empty((len(batch), 3, 10), "<f4")
            out[:, :, :3] = tri + [self.x, self.y, self.z]
            out[:, :, 3:6] = (n / np.maximum(area[:, None], 1.0e-12))[:, None]
            out[:, :, 6:9] = (
                np.array([list(bytes.fromhex(col)) for _, col in batch])[:, None]
                / 255.0
            )
            out[:, :, 9] = 1
            records.append((tag, out[mask]))
        return records

    def walls(self):
        # House interiors use the exact wall rings inset 16 mm. Emit just
        # the weather side over that inset, including the open arcade.
        for f in self.h["里面"]:
            level = f["地板高"]
            blocks = {piece["体量"] for band in f["墙"] for piece in band["块"]}
            if not blocks:
                continue
            footprint = octagon if self.key == "157" else lp.footprint
            outer = sh.union_all([footprint(self.h["体量"][i - 1]) for i in blocks])
            for band in f["墙"]:
                low = level + band["底"]
                high = level + band["顶"]
                for piece in band["块"]:
                    for polygon in sh.get_parts(lp.polygon(piece["形"])):
                        poly = sh.geometry.polygon.orient(polygon)
                        for (x, y), (u, v) in zip(
                            poly.exterior.coords, list(poly.exterior.coords)[1:]
                        ):
                            if (
                                outer.boundary.distance(
                                    sh.Point((x + u) / 2, (y + v) / 2)
                                )
                                > 0.013
                            ):
                                continue
                            self.face(
                                "Walls",
                                [(x, y, low), (u, v, low), (u, v, high), (x, y, high)],
                                plaster,
                            )
            for window in f["窗"]:
                self.frame(window, level)
        for u, v, a, d, style in entry.doors(lp.normalize(self.h, "maple")):
            t = a * pi / 180
            tag = len(self.catalog)
            z = self.h["里面"][0]["地板高"]
            self.catalog.append(
                [
                    self.key,
                    self.x + u * self.c + v * self.s,
                    self.y + z,
                    self.z + u * self.s - v * self.c,
                    self.c * cos(t) + self.s * sin(t),
                    self.s * cos(t) - self.c * sin(t),
                    d["宽"],
                    d["高"],
                    3 if style in ("推拉门", "双开木门") else 0,
                ]
            )
            self.frame(d, z, tag)

    def frame(self, r, y, tag=-1):
        side = r["面"]
        a, p, w, h = r["中"], r["在"], r["宽"] / 2, r["高"]
        y += r.get("底", 0)
        front = side in "SN"
        sign = 1 if side in "SE" else -1

        def part(left, right, b, t, d, e, mat, col, idx=-1):
            l, j = sorted((a + sign * left, a + sign * right))
            u, v = sorted((p + sign * d, p + sign * e))
            self.box(
                mat, (l, u, j, v) if front else (u, l, v, j), y + b, y + t, col, idx
            )

        for i in [-1, 1]:
            part(i * w - 0.045, i * w + 0.045, 0, h, -0.08, 0.1, "Timber", timber)
        part(-w - 0.05, w + 0.05, h - 0.04, h + 0.07, -0.085, 0.12, "Timber", timber)
        if tag >= 0:
            halves = ((-w, 0), (0, w)) if self.catalog[tag][-1] == 3 else ((-w, w),)
            for l, right in halves:
                part(
                    l + 0.016,
                    right - 0.016,
                    0.018,
                    h - 0.04,
                    0.06,
                    0.12,
                    "Timber",
                    "895b38",
                    tag,
                )
                for b in (0.2, h - 0.25, h * 0.45):
                    part(
                        l + 0.03,
                        right - 0.03,
                        b,
                        b + 0.09,
                        0.034,
                        0.06,
                        "Timber",
                        timber,
                        tag,
                    )
                j = l + 0.13 if l == 0 else right - 0.13
                part(
                    j - 0.03,
                    j + 0.03,
                    0.93,
                    1.16,
                    -0.018,
                    0.04,
                    "Timber",
                    "ce9944",
                    tag,
                )
        else:
            part(-w, w, 0, h, 0.1, 0.14, "Windows", paper)
            part(-w - 0.08, w + 0.08, -0.07, 0.04, -0.125, 0.12, "Timber", timber)
            for i in np.linspace(-w, w, max(3, round(2 * w / 0.36) + 1))[1:-1]:
                part(i - 0.018, i + 0.018, 0, h, 0.025, 0.1, "Timber", timber)
            for i in np.linspace(0, h, max(3, round(h / 0.68) + 1))[1:-1]:
                part(-w, w, i - 0.018, i + 0.018, 0.015, 0.055, "Timber", timber)

    def roofs(self):
        for vol in self.h["体量"]:
            roof = vol["屋顶"]
            if not roof:
                continue
            y = vol["顶"]
            a, b, c, d = vol["范围"]
            x = (a + c) / 2
            rise = roof["升高"]
            if roof["形"] == "四面坡":
                r = (c - a) / 2
                t = y - 0.5 * rise / r
                l = (x, b + r, y + rise)
                h = (x, d - r, y + rise)
                front, back = [
                    [(i, v, t) for i in (a - 0.5, c + 0.5)] for v in (b - 0.5, d + 0.5)
                ]
                self.face("Roofs", [*front, l], tile, both=True)
                self.face("Roofs", [*back, h], tile, both=True)
                for j in range(2):
                    self.face("Roofs", [front[j], l, h, back[j]], tile, both=True)
                    for p, r in [(front[j], l), (back[j], h)]:
                        self.rod(p, r, 0.09, tile, "Roofs")
                self.rod(l, h, 0.12, tile, "Roofs")
                continue
            # Curved gables. Same profile and projecting ridge as lao.js.
            radius = (c - a) / 2 + roof["出檐"]

            def point(k, t, u, roof=roof, x=x, radius=radius, b=b, d=d, y=y, rise=rise):
                run = 0.5 + roof["屋脊往外探"] * (1 - t) ** 1.3
                return [
                    x + k * t * radius,
                    b - run if u < 0 else d + run,
                    y - 0.1 + (rise + 0.1) * (1 - t) ** 1.55,
                ]

            self.rod(point(1, 0, -1), point(1, 0, 1), 0.2, plaster, "Roofs")
            for k in (-1, 1):
                for i in range(12):
                    t = i / 12
                    r = t + 1 / 12
                    points = [
                        point(k, p, j) for p, j in [(t, 1), (r, 1), (r, -1), (t, -1)]
                    ]
                    self.face("Roofs", points, tile, both=True)
                    for u, v in [(-1, b), (1, d)]:
                        l, j = point(k, t, u), point(k, r, u)
                        self.rod(l, j, 0.12, plaster, "Roofs")
                        self.face(
                            "Walls",
                            [
                                (l[0], v, y - 0.1),
                                (j[0], v, y - 0.1),
                                (j[0], v, j[2]),
                                (l[0], v, l[2]),
                            ],
                            paper,
                            both=True,
                        )
                        if i % 2 == 0 and (k == 1 or i):
                            self.rod(
                                (l[0], v + 0.05 * u, y - 0.08),
                                (l[0], v + 0.05 * u, l[2]),
                                0.072,
                                timber,
                            )
                for t in np.arange(y + 0.1, y + rise - 0.8, 1.3):
                    run = radius * (1 - ((t + 0.1 - y) / (rise + 0.1)) ** (1 / 1.55))
                    v = b - 0.07 if k < 0 else d + 0.07
                    self.rod([x - run, v, t], [x + run, v, t], 0.068, timber)

    def outside(self):
        doors = [d for d in self.h["里面"][0]["门"] if d.get("大门") and d["面"] == "S"]
        for prop in self.h["外面的东西"]:
            kind = prop["东西"]
            color = prop.get("料", timber).split("#")[-1]
            if color == "pap":
                color = paper
            if kind == "斜面":
                points = prop["点"]
                # The closed door proxy lies in front of the moving leaf.
                if color == "8a5f3c":
                    # The other eight brown facets are a full disk through
                    # the stair hole. Its replacement is the actual ninth floor.
                    continue
                if self.key == "157":
                    # Trim the tapered skin at the physical doorway and
                    # stop the stone terrace before the interior floor.
                    if color == stone and min(p[2] for p in points) > 1.59:
                        continue
                    if (
                        max(p[1] for p in points) < 2.5
                        and min(p[2] for p in points) < 4.1
                        and color != stone
                    ):
                        for side in (-1, 1):
                            clipped = [
                                (side * max(side * x, 0.7), v, z) for x, v, z in points
                            ]
                            self.face("Walls", clipped, color, both=True)
                        continue
                self.face(
                    "Roofs" if color == tile else "Walls", points, color, both=True
                )
            elif kind == "方块":
                a, b, c, d = prop["范围"]
                low = prop["底"]
                top = low + prop["高"]
                if self.key == "157" and a == -1.2:
                    d = round(b + 0.3, 2) if b < 0.89 else 1.04
                self.box("Stone", (a, b, c, d), low, top, color)
            elif kind == "杆":
                p, r = prop["起点"].copy(), prop["终点"]
                for door in doors:
                    if (
                        abs(p[1] - door["在"]) < 0.28
                        and abs(p[0] - door["中"]) < door["宽"] / 2 + 0.11
                        and p[0] == r[0]
                    ):
                        p[2] = max(p[2], door["高"] + 0.08)
                if prop["起点"] == p or p[2] < r[2] or p[0] != r[0] or p[1] != r[1]:
                    self.rod(p, r, prop["半径"], color)
            elif kind == "圆柱":
                u, v, b = prop["u"], prop["v"], prop["底"]
                self.rod(
                    (u, v, b),
                    (u, v, b + prop["高"]),
                    prop["半径"],
                    color,
                    "Paint",
                    prop.get("数", 12),
                )
            elif kind == "栏杆":
                start, end = prop["起点"], prop["终点"]
                y = prop["底"]
                for t in (y + 0.5, y + prop["高"]):
                    self.rod((*start, t), (*end, t), 0.044, timber)
                for p in np.linspace(start, end, 7):
                    self.rod((*p, y), (*p, y + prop["高"]), 0.036, timber)
            elif kind in ("钟", "球"):
                x, v, y = prop["u"], prop["v"], prop["底"]
                if kind == "钟":
                    self.turn(
                        x,
                        v,
                        y,
                        [
                            (0.86, 0),
                            (0.86, 0.08),
                            (0.8, 0.14),
                            (0.72, 0.26),
                            (0.65, 0.59),
                            (0.62, 1.39),
                            (0.55, 1.55),
                            (0.26, 1.68),
                            (0.0, 1.7),
                        ],
                        "7d6348",
                    )
                    self.turn(
                        x, v, y, [(0.87, 0.01), (0.87, 0.09), (0.81, 0.16)], "b08c52"
                    )
                else:
                    self.turn(
                        x,
                        v,
                        y,
                        [
                            (0.4 * cos(a), 0.4 * sin(a))
                            for a in np.linspace(-pi / 2, pi / 2, 11)
                        ],
                        color,
                    )
            elif kind == "长椅":
                u, v = prop["u"], prop["v"]
                for d in [-0.15, 0, 0.15]:
                    self.box(
                        "Timber",
                        (u - 1, v + d - 0.07, u + 1, v + d + 0.07),
                        0.4,
                        0.46,
                        "9b6942",
                    )
                for x in [u - 0.78, u + 0.78]:
                    self.box(
                        "Timber",
                        (x - 0.07, v - 0.155, x + 0.07, v + 0.155),
                        0,
                        0.4,
                        timber,
                    )
            elif kind == "铺地":
                self.box("Stone", prop["范围"], -0.23, -0.008, "cdc2aa")
        if self.key == "157":
            # Nine risers meet a continuous stone landing.
            # The apron finishes under the first stone on the terrace.
            self.box("Stone", (-1.2, 1.04, 1.2, 1.17), 0.68, 1.59, stone)
            for i in range(8):

                def corner(k, r):
                    t = (k + 0.5) * pi / 4
                    return r * cos(t), 6.5 + r * sin(t), 1.6

                self.face(
                    "Stone",
                    [
                        corner(i, 4.73),
                        corner(i, 5.9),
                        corner(i + 1, 5.9),
                        corner(i + 1, 4.73),
                    ],
                    stone,
                    both=True,
                )
        else:
            for vol in self.h["体量"]:
                if vol["底"] != 0:
                    continue
                self.box("Stone", vol["范围"], -1.2, -0.143, stone)


def build(shard):
    q.w.REV = REV
    db = q.w.Source()
    plans = {
        str(h["编号"]): h
        for h in db.read("枫林城/房子设计/大房子/大房子.json")
        if str(h["编号"]) in KEYS
    }
    db.close()
    catalog = []
    patches = {}
    recs = []
    body = bytearray()
    lookup = {}
    town = entry.base / "maple"
    for index, rows in enumerate(
        json.loads((town / "houses.json").read_bytes())["streams"]
    ):
        file = town / f"houses{index:02d}.bin"
        with file.open("rb") as f:
            for mat, uid in rows:
                addr = file.relative_to(town.parent.parent).as_posix(), f.tell()
                for i in range(4):
                    size, n = np.frombuffer(f.read(8), "<u4")
                    if i == 0 and str(uid) in KEYS:
                        lookup[str(uid), mat] = (addr, int(size) // 36)
                    f.seek(int(n), 1)
    for key in KEYS:
        h = plans[key]
        shell = Shell(h, catalog)
        shell.walls()
        shell.roofs()
        shell.outside()
        for (owner, mat), (addr, size) in lookup.items():
            if owner == key:
                patches[addr] = ([0, size], shell.material(mat))
        rec, compressed = plan(h)
        rec[8:10] = len(body), len(compressed)
        body.extend(compressed)
        recs.append(rec)
    assert len(patches) == 19 and len(catalog) == 8
    q.write(shard / ENTRY, encode(catalog, patches))
    q.write(shard / ROOM, q.pack(recs, body))


def merge(game, shard):
    patch = region(game, shard)
    coast = [q.LOC, q.ENTRY]
    before = [q.read(game / path)[0] for path in coast]
    assert all(any(row[0] == k for row in before[0]) for k in ("59", "2421"))
    assert all(any(row[0] == k for row in before[1][0]) for k in ("59", "2421"))
    assert not set(coast).intersection(patch)
    for rel, data in patch.items():
        q.write(game / rel, data)
    assert before == [q.read(game / path)[0] for path in coast]


# These intermediate targets replace no points or checks. Use the actual
# temple gate, then the public vestibule and the circulation behind the stairs.
TEMPLE = """\tif subject.slug=="maple" and subject.id=="157":
\t\tfor mark in [Vector2(24296.,7036.),Vector2(24265.,7024.),Vector2(24264.,7006.)]:
\t\t\tvar step_goal:=Vector3(mark.x,walker.foot.y,mark.y)
\t\t\tstep_goal.y=walker.ground(step_goal)
\t\t\tif not await go(step_goal,.49):return false
"""
LOOKOUT = """\tif subject.slug=="maple" and subject.id=="171":
\t\tfor uv in [Vector2(-6.4,11.25),Vector2(-6.4,12.85),Vector2(-4,29.1),Vector2(-4,30.7),Vector2(.4,32.66),Vector2(.4,35.42),Vector2(4.075,35.48)]:
\t\t\tif not await go(origin*Vector3(uv.x,0.,-uv.y),.1):return false
"""


def test(directory, godot):
    import through_batches as batches
    from through_walk import Pack, Source, stairs, starts

    q.w.REV = REV
    src = Source()
    roads = src.roads("枫林城")
    designs = src.designs("枫林城")
    src.close()
    directory.mkdir(exist_ok=True, parents=True)
    bank = Pack(ROOM)
    catalog = q.read(q.w.GAME / ENTRY)[0][0]
    banks = {"stair": Pack("town/stair_fixes.bin")}
    cases = []
    for key in KEYS:
        (rec,) = [r for r in bank.index if r[0] == key]
        candidates = [g for g in catalog if g[0] == key]
        gate = candidates[-1] if key == "151" else candidates[0]
        # Start from the short road by the palace's north door. The
        # nearest road to the bell tower is behind a 1.8 m perimeter wall.
        road = {"151": [24506.0, 6275.8], "157": [24296.0, 7050.0]}.get(key)
        if road is None:
            road = starts(gate, roads)[0]
        assert (
            roads.geometries[roads.nearest(sh.Point(road))].distance(sh.Point(road))
            < 0.004
        )
        cases.append(
            {
                "detour": True,
                "id": key,
                "slug": "maple",
                "use": designs[key][0],
                "name": designs[key][1],
                "storeys": rec[11],
                "gates": [[gate[1:8], [road]]],
                "flights": stairs("maple", rec, bank, banks),
            }
        )
    bank.fp.close()
    banks["stair"].fp.close()
    (directory / "routes.json").write_text(json.dumps(cases), encoding="utf8")
    original = batches.SCRIPT
    script = original.read_text(encoding="utf8")
    for marker, lines in [
        ("\t# Feet are still outdoors", TEMPLE),
        ("\t# Follow the clear side", LOOKOUT),
    ]:
        assert script.count(marker) == 1
        script = script.replace(marker, lines + marker)
    try:
        batches.SCRIPT = directory.resolve() / "maple_walk.gd"
        batches.SCRIPT.write_text(script, encoding="utf8")
        batches.run((directory.resolve(), len(cases)), godot)
    finally:
        batches.SCRIPT = original


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--walk", metavar="GODOT")
    args = parser.parse_args()
    if args.walk:
        test(args.folder, args.walk)
    else:
        build(args.folder)
        if args.apply:
            merge(q.w.GAME, args.folder)

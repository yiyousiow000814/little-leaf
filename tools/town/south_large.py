"""Cape exteriors. #740 35eb5e0b, 城外/房子/南角/大房子.

All offsets are in surveyed front-right / inward coordinates, metres.
The interior stream owns floors and modelled furniture, including outdoor GLBs.
"""

import json
from math import atan2, ceil, cos, pi, sin
from pathlib import Path

from facades5 import Local, face, wall
from large_plan import instances
from mesh import shade


def rows(c):
    path = Path(c) / "大房子/大房子.json"
    for h in json.loads(path.read_bytes()):
        yield from instances(h, "cape")


def material(code):
    if code == "pap":
        return "PorchLight", "ffe6b1"
    return {"s:": "Stone", "v:": "Timber", "t:": "Tile", "m:": "Iron"}.get(
        code[:2], "Walls"
    ), code.split("#")[-1]


def window(f, w, colors):
    span, z = w["宽"], w["高"]
    grid = w["式"] == "竖木格窗"
    frame = colors["窗框"]
    col = colors["石线和框"]
    timber = colors["梁"].split("#")[-1]
    q = f.sub(key="Timber")
    if grid:
        n = max(3, round(span / 0.137))
        for j in range(n):
            q.b(span * ((j + 0.5) / n - 0.5), 0.105, z / 2, 0.051, 0.092, z, timber)
    else:
        f.sub(key="Pane5").b(0, 0.117, z / 2, span, 0.016, z, "bddad9")
        q.b(0, 0.073, z / 2, 0.055, 0.10, z, frame)
        if w["式"] == "石框十字格窗":
            q.b(0, 0.073, z * 0.56, span, 0.11, 0.052, frame)
    for side in (-1, 1):
        q.b(
            side * (span / 2 + 0.025),
            0.026,
            z / 2,
            0.105,
            0.212,
            z + 0.18,
            timber if grid else frame,
        )
    q.b(0, 0.03, z + 0.039, span + 0.19, 0.242, 0.103, timber if grid else col)
    q.b(0, -0.036, -0.043, span + 0.256, 0.315, 0.10, timber if grid else col)


def entry(f, d, colors, topo):
    w, h = d["宽"], d["高"]
    col = colors["大门"]
    iron = colors["铁件"]
    timber = f.sub(key="Timber")
    for s in (-1, 1):
        timber.b(s * (w / 2 + 0.052), 0.04, h / 2, 0.104, 0.195, h, "7b6046")
    timber.b(0, 0.04, h + 0.072, w + 0.276, 0.225, 0.144, "72543b")
    if d["式"] == "往上拉的大门":
        opening = topo.entrance(f,w,h,"lift")
        for j in range(8):
            with opening.part(0,.18,0) as section:
                section.b(0,0,0,w-.028,.073,h/8-.006,shade(col,.97+.03*(j%2)))
                section.b(0,-.039,h/16-.014,w-.034,.012,.018,iron)
        for side in (-1,1):
            rail = f.sub(side*w/2,.18,key="Iron")
            rail.rod((0,0,0),(0,0,h-.33),.038,iron)
            for k in range(8):
                def curve(t):
                    return 0,.4*(1-cos(t)),h-.33+.4*sin(t)
                rail.rod(curve(k*pi/16),curve((k+1)*pi/16),.038,iron)
            rail.rod((0,.4,h+.07),(0,h+.2,h+.07),.038,iron)
        return
    both = d["式"] == "双开木门"
    glass = d["式"] == "木框玻璃门"
    opening = topo.entrance(f,w,h,"double" if both else "glass" if glass else "wood")
    width = (w/2 if both else w)-.02
    for s in (1,-1) if both else (1,):
        with opening.part(s*(w/2-.012),-.043,s) as q:
            mid = -s*width/2
            if glass:
                q.sub(key="Pane5").b(mid,0,h*.62,width-.12,.024,h*.64,"c6e0dd")
                for x in (.055,width-.055):
                    q.b(-s*x,0,h/2,.109,.075,h-.042,col)
                q.b(mid,0,h*.15+.01,width,.077,h*.30-.02,col)
                q.b(mid,0,h-.075,width,.077,.114,col)
            else:
                num = max(4,round(width/.17))
                for j in range(num):
                    q.b(-s*(j+.5)*width/num,0,h/2,width/num-.002,.07,
                        h-.042,shade(col,1-(j%3)*.035))
            for z in (.24,h-.24):
                q.sub(key="Iron").b(-s*.046,0,z,.138,.093,.052,iron)
                q.rod((0,-.044,z-.06),(0,-.044,z+.06),.021,iron)
            grip = -s*(width-.126)
            q.rod((grip,-.088,1.03),(grip,.088,1.03),.045,"c39351",n=9)


def shell(f, h, volume, part, topo):
    rect = volume["范围"]
    colors = h["颜色"]
    for level, storey in enumerate(h["里面"]):
        base = storey["地板高"]
        top = min(volume["顶"], base + storey["层高"])
        if top <= base:
            continue
        key, color = material(volume["墙料"][min(level, len(volume["墙料"]) - 1)])
        apertures = storey["窗"] + [d for d in storey["门"] if d.get("大门")]
        for side in "SNEW":
            g, lo, hi, sign = face(f, rect[0], rect[2], rect[1], rect[3], side)
            # Join the two wings of the old ferry office. The interior
            # partition (with its own door) spans the common wall.
            if h["编号"] == 2299:
                if not part and side == "W":
                    lo = -2.0
                if part and side == "E":
                    continue
                if part and side == "N":
                    lo = 5.0
                if part and side == "S":
                    hi = -5.0
            plane = rect["WSEN".index(side)]
            holes = []
            thickness = 0.25 if h["编号"] >= 17242 else 0.5
            for item in apertures:
                x = sign * item["中"]
                if (
                    item["面"] != side
                    or abs(item["在"] - plane) > 0.08
                    or not lo < x < hi
                ):
                    continue
                z = base + item.get("底", 0)
                holes.append(
                    (x - item["宽"] / 2, x + item["宽"] / 2, z, z + item["高"])
                )
                frame = g.sub(x, 0, z)
                if item.get("大门"):
                    entry(frame, item, colors, topo)
                    # Bridge the reveal where the interior floor meets the sill.
                    frame.b(0, thickness/2, .002, item["宽"], thickness+.026, .018, "ab9f8b")
                else:
                    window(frame, item, colors)
            g.key = key
            wall(g, lo, hi, base, top, thickness, color, holes)
            if key == "Timber":
                count = ceil((hi - lo) / 0.20)
                for j in range(1, count):
                    u = lo + j * (hi - lo) / count
                    start = base
                    for bot, end in sorted(
                        (b, t) for l, r, b, t in holes if l - 0.02 < u < r + 0.02
                    ) + [(top, top)]:
                        g.b(
                            u,
                            -0.009,
                            (start + bot) / 2,
                            0.016,
                            0.023,
                            bot - start,
                            shade(color, 0.80),
                        )
                        start = end
            if not level:
                left = lo
                for l, r in sorted((l, r) for l, r, b, t in holes if b < 0.35) + [
                    (hi, hi)
                ]:
                    g.sub(key="Stone").b(
                        (left + l) / 2, -0.018, 0.165, l - left, 0.084, 0.33, "a9a49a"
                    )
                    left = r


def crown(f, v, h, part):
    r = v["屋顶"]
    a, b, c, d = v["范围"]
    along = r["屋脊沿"] == "u"
    eave = v["顶"]
    rise = r["升高"]
    length, span = (c - a, d - b) if along else (d - b, c - a)
    over = r["出檐"]
    half = span * 0.5
    end = 0.2 if "同样的还有" not in h else over
    q = f.sub((a + c) / 2, (b + d) / 2, a=0 if along else pi / 2, key="Roofs")
    wood = q.sub(key="Timber")
    trim = h["颜色"]["檐口木板"].split("#")[-1]
    ridge = eave + rise
    gable = material(v["墙料"][-1])[1]
    tile = material(r["料"])[1]
    ext = length / 2 + end
    # The brick gable ends meet both planes at the surveyed ridge.
    for sign in (-1, 1):
        x = sign * length / 2
        ends = [(x, -half, eave), (x, half, eave), (x, 0, ridge)]
        if part and sign == 1:
            continue
        q.tri(*(ends if sign > 0 else ends[::-1]), gable)
        q.tri(*(ends[::-1] if sign > 0 else ends), shade(gable, 0.83))
    edge = half + over
    for side in (-1, 1):

        def roof_point(x, y, side=side):
            return x, y * side, ridge - y * rise / half

        outside = [
            roof_point(-ext, 0),
            roof_point(ext, 0),
            roof_point(ext, edge),
            roof_point(-ext, edge),
        ]
        if side < 0:
            outside.reverse()
        inside = [(x, y, z - 0.112) for x, y, z in outside]
        q.q(*outside, tile)
        wood.q(*inside[::-1], shade(trim, 0.78))
        for j in range(4):
            wood.q(inside[j - 1], inside[j], outside[j], outside[j - 1], trim)
        for x in (-ext + 0.022, ext - 0.022):
            wood.rod(roof_point(x, edge), roof_point(x, 0), 0.055, trim, n=5)
        if length > 3:
            # Subtle horizontal tile lips. Do not stretch the roof texture
            # through the eave, where the timber soffit is visible.
            m = ceil(edge / 0.31)
            for j in range(1, m):
                y = edge * j / m
                q.rod(
                    roof_point(-ext + 0.05, y),
                    roof_point(ext - 0.05, y),
                    0.014,
                    shade(tile, 0.854),
                    n=4,
                )
        wood.b(
            0,
            edge * side,
            ridge - edge * rise / half - 0.084,
            ext * 2 + 0.035,
            0.078,
            0.156,
            trim,
        )
    for p in h["外面的东西"]:
        if p["东西"] == "罩在屋顶上的旧渔网":
            from nanjiao import roof_net

            nt = {
                "颜色": p["中"],
                "网眼": p["式"],
                "线粗": p["厚"],
                "浮球": {"每隔": p["gap"], "直径": p["dia"], "颜色": p["ball"]},
            }
            roof_net(q, length, span, eave, rise, p["ov"], p["oe"], nt)


def canopy(f, p):
    w = p["宽"]
    q = f.sub(p["中"], p["在"], p["底"], key="Paint")
    depth = p["伸出"]
    pieces = 2 * ceil(w / 0.46) + 1
    for j in range(pieces):
        a = w * (j / pieces - 0.5)
        b = a + w / pieces
        c = p["颜色"] if j % 2 == 0 else "f3ebdb"
        q.q((a, -depth, -0.25), (b, -depth, -0.25), (b, 0, 0), (a, 0, 0), c)
        q.q(
            (a, 0, -0.015),
            (b, 0, -0.015),
            (b, -depth, -0.265),
            (a, -depth, -0.265),
            shade(c, 0.865),
        )
        for k in range(5):

            def valance(k, a=a, b=b):
                return (a + (b - a) * k / 5, -depth, -0.328 - 0.068 * sin(pi * k / 5))

            q.q(
                valance(k),
                valance(k + 1),
                (a + (b - a) * (k + 1) / 5, -depth, -0.25),
                (a + (b - a) * k / 5, -depth, -0.25),
                c,
            )
    for s in (-1, 1):
        q.rod(
            (s * w * 0.48, -depth, -0.285),
            (s * w * 0.48, -0.01, -0.035),
            0.027,
            "625046",
        )
    q.rod((-w / 2, -depth, -0.273), (w / 2, -depth, -0.273), 0.024, "614834")


def drying_fish(f, p, index):
    # Each hanging fish stays within the specified proxy. The cord runs
    # from the mouth to the horizontal spar.
    x0, y0, x1, y1 = p["范围"]
    x, y, z = (x0 + x1) / 2, (y0 + y1) / 2, p["底"]
    col = p["料"]
    q = f.sub(x, y, z, index * 0.91 % 1 - 0.5, key="Paint")
    q.rod((0, 0, 0.71), (0, 0, 0.76), 0.012, "745e44", n=4)
    q.ball(0, 0, 0.431, 0.055, col, 2.46, 0.282 / 0.055, n=8)
    for s in (-1, 1):
        q.tri((0, 0, 0.25), (0, 0.094 * s, 0.009), (0, 0, 0.059), shade(col, 0.76))
        q.tri((0, 0, 0.059), (0, 0.094 * s, 0.009), (0, 0, 0.25), shade(col, 0.76))
        q.ball(0.043 * s, -0.01, 0.579, 0.014, "514944", n=5)


def _apron(f, p, h, topo):
    """Preserve the authored footprint but never paint over an older street or a building."""
    import shapely as sh
    from shapely.geometry import shape

    if not hasattr(topo, "cape_obstacles"):
        paths = topo.D / "城外/格子/C6"
        items = []
        for name in ("路面", "房子", "地块"):
            for feature in json.loads((paths / (name + ".geojson")).read_bytes())[
                "features"
            ]:
                if name == "地块" and feature["properties"]["kind"] != "court":
                    continue
                geom = shape(feature["geometry"]).buffer(0)
                items.append(geom)
        topo.cape_obstacles = sh.STRtree(items)
    tree = topo.cape_obstacles
    a, b, c, d = p["范围"]
    boundary = sh.Polygon(
        [f.at(x, y)[:2] for x, y in ((a, b - 1), (c, b - 1), (c, d), (a, d))]
    )
    obstacles = sh.union_all(tree.geometries[tree.query(boundary)])
    # Doorstep and apron are separate: tape the last course against the
    # existing footway rather than placing another step in a driving lane.
    from itertools import pairwise

    import mesh

    flags = mesh.Frame(key="Paving")

    def block(x0, y0, x1, y1, z, tone):
        footprint = sh.Polygon(
            [f.at(x, y)[:2] for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        )
        shape = footprint.difference(obstacles)
        for patch in sh.get_parts(shape):
            if patch.area < 0.028:
                continue
            flags.flat(patch, z, tone, True)
            for line in (patch.exterior, *patch.interiors):
                for i, j in pairwise(line.coords):
                    flags.q(
                        (*i, z - 0.77),
                        (*i, z),
                        (*j, z),
                        (*j, z - 0.77),
                        shade(tone, 0.79),
                        True,
                    )

    count = ceil((c - a) / 0.83)
    width = (c - a) / count
    for i in range(count):
        block(
            a + i * width + 0.002,
            b,
            a + (i + 1) * width - 0.002,
            d,
            f.h - 0.003,
            shade("c9c1b3", 1 - 0.017 * (i % 3)),
        )
    for i in range(h["位置"]["门前台阶"]):
        block(a, b - 0.318 * (i + 1), c, b - 0.318 * i, f.h - 0.15 * (i + 1), "b1a99b")


def features(f, h, topo):
    for j, p in enumerate(h["外面的东西"]):
        kind = p["东西"]
        if kind in ("家具", "罩在屋顶上的旧渔网"):
            continue
        key, col = material(p.get("料", "#4a5254"))
        g = f.sub(key=key)
        z = p.get("底", 0)
        if kind == "方块":
            a, b, c, d = p["范围"]
            if h["编号"] == 2021 and z == 5.1:
                drying_fish(f, p, j)
            else:
                # Reserve the finish thickness for the interior floor mesh.
                # The plinth retains the measured bottom and a visible lip.
                thick = p["高"] - (0.035 if z < 0 else 0)
                g.b(
                    (a + c) / 2,
                    (b + d) / 2,
                    z + thick / 2,
                    c - a,
                    d - b,
                    thick,
                    col,
                    True,
                )
        elif kind == "铺地":
            _apron(f, p, h, topo)
        elif kind == "杆":
            g.rod(p["起点"], p["终点"], p["半径"], col, n=8)
        elif kind == "斜面":
            xy = p["点"]
            g.q(*xy, col)
            g.q(*(xy[::-1]), shade(col, 0.8))
        elif kind == "布棚":
            canopy(f, p)
        elif kind == "圆柱":
            u, v = p["u"], p["v"]
            g.rod((u, v, z), (u, v, z + p["高"]), p["半径"], col, p.get("上半径"), n=12)
            if p["料"] == "pap":
                g.rod((u, v, z + p["高"]), (u, v, 2.94), 0.012, "6e5b41", n=5)
                for level in (z, z + p["高"]):
                    g.rod(
                        (u, v, level - 0.016),
                        (u, v, level + 0.016),
                        0.166,
                        "7e4332",
                        n=12,
                    )
        elif kind == "钟面":
            q = g.sub(p["中"], p["在"], z)
            q.rod((0, 0, 0), (0, -0.075, 0), p["半径"], col, n=24)
            q.rod((0, -0.075, 0), (0, -0.079, 0), p["半径"] - 0.026, "f1ebdc", n=24)
            for angle in range(12):
                theta = angle * pi / 6
                q.rod(
                    (0.20 * sin(theta), -0.085, 0.20 * cos(theta)),
                    (0.236 * sin(theta), -0.085, 0.236 * cos(theta)),
                    0.010,
                    col,
                    n=4,
                )
            for u, v in ((-0.105, 0.096), (0.024, 0.193)):
                q.rod((0, -0.092, 0), (u, -0.092, v), 0.017, col)
        elif kind == "球":
            g.ball(p["u"], p["v"], z, p["半径"], col, rz=p["大小"], n=7)
        elif kind == "长椅":
            bench = g.sub(p["u"], p["v"], key="Timber")
            for n in range(3):
                bench.b(0, 0.144 * (n - 1), 0.447, 1.64, 0.136, 0.063, "ae7954")
            for u in (-0.63, 0.63):
                bench.b(u, 0, 0.225, 0.079, 0.39, 0.45, "78533f")
        elif kind == "花":
            q = g.sub(p["u"], p["v"])
            for i in range(36):
                angle = i * 2.40
                dist = p["半径"] * (i / 36) ** 0.5
                u, v = cos(angle) * dist, sin(angle) * dist
                hgt = 0.47 + 0.095 * sin(i)
                q.ball(u, v, 0.175, 0.18, "6e8a4c", rz=1.46, n=5)
                q.rod((u, v, 0.21), (u, v, hgt), 0.011, "658258", n=4)
                q.ball(u, v, hgt, 0.073, p["颜色"], rz=0.61, n=5)
        else:
            raise ValueError((h["编号"], kind))


def build(row, topo):
    pose = row["位置"]
    height = topo.floor(row["编号"])
    assert abs(pose["一楼地板海拔"] - height) < 0.001
    f = Local(*pose["门面正中"], height, atan2(*pose["往右"][::-1]), "Walls")
    for i, v in enumerate(row["体量"]):
        shell(f, row, v, i, topo)
        crown(f, v, row, i)
    features(f, row, topo)
    if not any(p["东西"] == "铺地" for p in row["外面的东西"]):
        gate = next(d for d in row["里面"][0]["门"] if d.get("大门"))
        n = pose["门前台阶"]
        step = f.sub(gate["中"], 0, key="Stone")
        # Only the seven sheds with an explicit stair count have risers.
        # The level entrances receive a flush threshold instead.
        for j in range(max(1, n)):
            drop = min(n, j + 1) * 0.15
            step.b(
                0,
                -0.195 - j * 0.32,
                -drop - 0.163,
                gate["宽"] + 0.14,
                0.325,
                0.31,
                "bab1a2",
                True,
            )

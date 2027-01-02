"""#740 fitted small cupboards, open shelves and counter props. No text decals.

Low bins are reachable at child height. The cabinet back is at v=0, the open
face is +v. All wall fittings, including pulled drawers, fit a 78 x 17 cm slot.
Only visual fragments of a note are claimed, never scents/ownership/actions.
"""

import itertools
from math import cos, pi, sin, tau

from mesh import Frame, shade
from trace_models import CLOTH, GOLD, INK, ring

RULES = """
low sweets 最下面一格的糖 最下面一格放糖 最下面一格是糖
mid herb 每只钉一片干叶子 粘着一片里面的叶子 每一格挂着一片叶子
mid seeds 黏着一颗里面的种子
mid broken 自己家的抽屉有一只一直没有修
mid buttons 抽屉里一整盒别人掉在车上的扣子
mid shiny 最常开的抽屉 第三排左边的抽屉拉手换过
mid half 抽屉拉开三寸 有一格抽屉常常开着
mid fabric 布头按颜色塞满
mid marbles 抽屉里一盒没收的弹珠
mid cats 抽屉边有抓痕
mid shell 抽屉外面粘着一枚里面的贝壳
mid leather 抽屉拉手
mid thread 有一格抽屉系着红线
mid keys 抽屉里一串别人寄放的钥匙
low scuffs 最下面那排全是小孩踢的印
mid books 一格书脊朝里
high moss 书架最上面一格长了一点青苔
mid envelopes 信封按季节放
mid loose 柜子里有几封地址找不到的信
mid drawing 孩子送的画贴在药柜里面
mid pinned 走掉的客人留下的字条
mid tickets 旧票根贴满一整面柜门 票根按颜色贴满了一面柜门
low empty 最低那一格是空的
mid weave 每只篮子底下都编进一根红的
mid wicker 篮子依大小坐成一排
mid crooked 架子上一排烧歪的小碗
mid gilt 补过金线的碗
high chips 柜子里最上面一格都是有缺口的碗
mid pickles 架子上最旧的一罐
mid stain 架子最下层颜色深一块
mid cheese 架子上每一轮奶酪都缺一小角
mid mugs 常客的杯子放在自己那一格
mid dyes 架子上每只漆罐盖子
mid trophy 架子上最大的奖杯
low nuts 书架最下面一格放的是坚果
low oil 灯油放在最低一格
mid candles 一格一格的蜡烛
mid hooks 玻璃柜里一只咬断的鱼钩
mid cups 架子上一整排歪歪的玻璃杯
mid prints 玻璃柜最低的地方有一排小指印
mid boots 鞋架有一格放着小孩的鞋
mid lunch 墙上一格一格的，是熟客的木饭盒
mid leaves 架上每颗黑石头下面垫着
mid gaps 架上有五个空格
mid vacant 柜子有一格空着，灰印子还是石头的形状
t scales 秤盘擦得比柜台还亮
t clock 只有柜台上那只准
t onion 柜台上的葱花罐
t conch 一只海螺放在柜台边
t wax 柜台上一圈一圈的蜡印
t ink 柜台的木头上有一圈圈墨印
t dough 柜台上一块面团按着爪印
t biscuits 柜台上一盘客人吃剩的点心 柜台上有一只小盘
t rope 柜台上的绳子永远是新的
""".strip().splitlines()
RULES = [(s, k, tuple(tokens)) for s, k, *tokens in map(str.split, RULES)]
DRAWERS = {
    "herb",
    "seeds",
    "broken",
    "buttons",
    "shiny",
    "half",
    "fabric",
    "marbles",
    "cats",
    "shell",
    "leather",
    "thread",
    "keys",
    "scuffs",
}
WOOD = "965f40"
TRIM = "c18a59"
PAPER = "e8cc98"


def carcass(f, n, tiers, depth):
    w = 0.69
    h = 0.18 * tiers
    f.b(0, 0.006, h / 2, w, 0.02, h, "56342a")
    for j in range(tiers + 1):
        f.b(0, depth / 2, j * 0.18, w + 0.02, depth, 0.018, WOOD)
        f.b(0, depth, j * 0.18, w + 0.021, 0.006, 0.014, TRIM)
    for i in range(n + 1):
        f.b((i / n - 0.5) * w, depth / 2, h / 2, 0.014, depth - 0.007, h, WOOD)
    for side in (-1, 1):
        x = side * 0.295
        f.b(x, 0.024, -0.042, 0.018, 0.038, 0.075, WOOD)
        f.rod((x, 0.023, -0.064), (x, depth - 0.02, -0.012), 0.011, TRIM, n=4)


def drawers(f, k):
    carcass(f, 3, 3, 0.11)
    for i in range(9):
        col, row = i % 3, i // 3
        x = (col - 1) * 0.23
        z = 0.09 + row * 0.18
        pulled = i == 4 and k in (
            "half",
            "broken",
            "buttons",
            "keys",
            "marbles",
            "fabric",
        )
        y = 0.137 if pulled else 0.097
        q = f.sub(x, y, z)
        c = shade(TRIM, 0.68 + 0.23 * sin(1.3 * i) ** 2)
        if pulled:
            q.b(0, -0.05, -0.064, 0.208, 0.096, 0.011, WOOD)
            for s in (-1, 1):
                q.b(s * 0.1, -0.05, -0.025, 0.009, 0.093, 0.082, c)
        if k == "fabric":
            q.b(0, -0.04, -0.035, 0.176, 0.07, 0.049, WOOD)
            for j in range(4):
                q.b(
                    0.004 * sin(i + j),
                    -0.024,
                    -0.003 + j * 0.017,
                    0.157,
                    0.067,
                    0.018,
                    shade(CLOTH[i % 8], 1 - j * 0.09),
                )
        if pulled and k in ("buttons", "marbles", "keys"):
            q.b(0, -0.023, -0.008, 0.182, 0.062, 0.105, INK)
            q.b(0, -0.02, 0.046, 0.17, 0.055, 0.006, "d7aa6a")
            for j in range(6):
                u = (j % 3 - 1) * 0.051
                v = -0.007 - 0.025 * (j // 3)
                if k == "keys":
                    if j >= 3:
                        break
                    q.rod(
                        (u, v - 0.024, 0.052),
                        (u + 0.031, v - 0.002, 0.052),
                        0.004,
                        GOLD,
                    )
                    q.rod((u, v - 0.024, 0.05), (u, v - 0.024, 0.055), 0.01, GOLD)
                    q.b(u + 0.024, v, 0.052, 0.004, 0.014, 0.005, GOLD)
                elif k == "buttons":
                    q.rod((u, v, 0.048), (u, v, 0.054), 0.015, CLOTH[j], n=10)
                    for s in (-1, 1):
                        q.b(u + s * 0.004, v, 0.055, 0.003, 0.003, 0.0015, INK)
                else:
                    q.ball(u, v, 0.061, 0.013, CLOTH[j])
        short = k == "fabric" or (pulled and k != "half")
        q.b(
            0,
            0,
            -0.04 if short else 0,
            0.206,
            0.017,
            0.067 if short else 0.15,
            c,
            rot=0.09 if k == "broken" and pulled else 0,
        )
        q.b(0, 0.009, -0.068, 0.194, 0.004, 0.005, TRIM)
        if k == "broken" and pulled:
            q.b(0.026, 0.01, -0.03, 0.008, 0.004, 0.008, INK)
            continue
        h = -0.036 if short else -0.012
        metal = "ffdc7c" if i == 0 and k == "shiny" else "8f6236"
        q.rod((0, 0.008, h), (0, 0.022, h), 0.009, metal)
        if k == "leather":
            for s in (-1, 1):
                q.rod((s * 0.037, 0.011, h), (0, 0.024, h - 0.014), 0.007, "633825")
        else:
            for j in range(8):

                def pt(n, h=h):
                    return (
                        0.017 * cos(n * pi / 4),
                        0.022,
                        h - 0.015 + 0.016 * sin(n * pi / 4),
                    )

                q.rod(pt(j), pt(j + 1), 0.0033, metal, n=4)
        if k == "herb":
            p = q.sub(0, 0.012, 0.036)
            dx = 0.033 * (-1) ** i
            leaf = ("9b9b44", "c7833a", "98702e", "718043")[i % 4]
            p.q(
                (-dx, 0, -0.015),
                (-0.006, 0.002, 0.018),
                (dx, 0, 0.015),
                (0.007, 0.002, -0.018),
                leaf,
            )
            p.rod((-dx, 0.003, -0.017), (dx, 0.003, 0.015), 0.002, PAPER, n=4)
            p.ball(-dx, 0.005, -0.017, 0.005, GOLD)
        elif k == "seeds":
            q.ball(0, 0.015, 0.031, 0.012, CLOTH[i % 8], 0.65, 1.53)
        elif k == "shell":
            for j in range(-3, 4):
                q.rod(
                    (0, 0.013, 0.017),
                    (j * 0.009, 0.016, 0.056 - 0.002 * j * j),
                    0.003,
                    PAPER,
                    0.006,
                )
        elif k == "cats" and i == 2:
            for j in range(4):
                q.rod(
                    (0.027 + 0.013 * j, 0.011, 0.062),
                    (0.009 + 0.012 * j, 0.011, 0.028 - 0.004 * j),
                    0.002,
                    PAPER,
                    n=4,
                )
        elif k == "scuffs" and row == 0:
            q.ball(0.04 * cos(i), 0.01, -0.039, 0.035, "714632", 0.063, 0.47)
        elif k == "thread" and i == 1:
            for s in (-1, 1):
                q.rod((0, 0.023, h), (s * 0.017, 0.023, h - 0.047), 0.004, "ba3226")


def jar(f, c, old=False):
    f.rod((0, 0, 0), (0, 0, 0.086), 0.04, c, 0.05, n=10)
    f.rod((0, 0, 0.082), (0, 0, 0.101), 0.05, c, 0.033, n=10)
    f.rod((0, 0, 0.1), (0, 0, 0.116), 0.036, WOOD, n=10)
    if old:
        f.rod((0, 0, 0.089), (0, 0, 0.109), 0.052, "a4997e", 0.042, n=8)
        f.rod((0, 0, 0.108), (0, 0, 0.118), 0.044, "b6a78e", n=8)
        f.b(0.015, 0.05, 0.079, 0.017, 0.009, 0.052, "7d624b", rot=0.095)


def books(f, inside=False):
    for j in range(5):
        x = (j - 2) * 0.036
        c = CLOTH[(j + 1) % 8]
        h = 0.117 + 0.019 * cos(3 * j)
        f.b(x, 0, h / 2, 0.033, 0.094, h, c)
        f.b(x, 0, h / 2, 0.026, 0.095, h - 0.006, PAPER)
        if not inside:
            f.b(x, 0.048, h / 2, 0.032, 0.004, h, c)
            for z in (0.016, h - 0.019):
                f.b(x, 0.051, z, 0.031, 0.003, 0.004, GOLD)


def basket(f, r, thread):
    n = 12
    h = r * 1.39
    f.rod((0, 0, 0), (0, 0, h), r * 0.8, WOOD, r, n=n)
    f.rod((0, 0, h - 0.001), (0, 0, h + 0.0005), r * 0.92, "65442b", n=n)
    for j in range(n):
        a = j * pi / 6
        f.rod(
            (r * 0.8 * cos(a), r * 0.8 * sin(a), 0.001),
            (r * cos(a), r * sin(a), h),
            0.003,
            TRIM,
            n=4,
        )
    for j in range(5):
        z = h * (0.055 + j * 0.231)
        radius = r * (0.84 + 0.048 * j)
        f.rod(
            (0, 0, z),
            (0, 0, z + 0.006),
            radius,
            "ba382b" if thread and not j else "dbae69",
            n=n,
        )
    for j in range(8):

        def arc(t):
            return (r * cos(t * pi / 8), 0, h + r * 0.74 * sin(t * pi / 8))

        f.rod(arc(j), arc(j + 1), 0.004, TRIM, n=5)


def sector(f, wide, deep, h, c, miss, tilt=0):
    # Open ceramic bowl, modeled lip and a genuine gap in chipped rims.
    start = pi * 0.5 + miss
    for j in range(16):
        a, b = (start + (tau - 2 * miss) * t / 16 for t in (j, j + 1))

        def p(t, rad, z):
            return (rad * cos(t), rad * sin(t), z)

        if deep:

            def top(t, r):
                return (r * cos(t) + tilt, r * sin(t), h + sin(3 * t) * tilt * 0.44)

            e1, e2 = top(a, wide), top(b, wide)
            u, v = top(a, wide - 0.005), top(b, wide - 0.005)
            f.q(p(a, deep, 0), p(b, deep, 0), e2, e1, c)
            f.q(e1, e2, v, u, PAPER)
            f.q(
                p(b, deep - 0.003, 0.009),
                p(a, deep - 0.003, 0.009),
                u,
                v,
                shade(c, 0.73),
            )
            f.tri(p(a, deep, 0.009), p(b, deep, 0.009), (0, 0, 0.009), shade(c, 0.6))
        else:
            f.q(p(a, wide, 0), p(b, wide, 0), p(b, wide, h), p(a, wide, h), c)
            f.tri(p(a, wide, h), p(b, wide, h), (0, 0, h), "f4cb76")
    if not deep:
        for a in (start, start - 2 * miss):
            f.q((0, 0, 0), p(a, wide, 0), p(a, wide, h), (0, 0, h), "ffe296")


def display(f, k):
    tiers = (
        2
        if k
        in (
            "moss",
            "books",
            "nuts",
            "empty",
            "lunch",
            "gaps",
            "envelopes",
            "sweets",
            "vacant",
            "mugs",
            "boots",
        )
        else 1
    )
    count = 2 if k == "envelopes" else 3
    carcass(f, count, tiers, 0.158)
    if k in ("drawing", "pinned"):
        # Sliding doors sit open. The unprinted pages are inside the cubby.
        for sign in (-1, 1):
            f.b(sign * 0.228, 0.158, 0.09, 0.207, 0.015, 0.155, TRIM)
            f.ball(sign * 0.153, 0.168, 0.09, 0.009, GOLD, 0.65)
        if k == "drawing":
            f.b(0, 0.019, 0.092, 0.168, 0.004, 0.126, PAPER)
            f.b(0, 0.022, 0.044, 0.168, 0.003, 0.027, "88a764")
            f.b(-0.016, 0.024, 0.077, 0.05, 0.003, 0.048, "b47354")
            f.tri(
                (-0.053, 0.028, 0.099),
                (-0.016, 0.028, 0.138),
                (0.019, 0.028, 0.099),
                "aa4b36",
            )
            f.b(-0.017, 0.026, 0.072, 0.014, 0.003, 0.028, WOOD)
            f.ball(0.05, 0.024, 0.122, 0.016, "ffc557", 0.13)
            f.ball(0, 0.023, 0.148, 0.005, "ac492d")
        else:
            for i in range(6):
                x = 0.061 * (i % 3 - 1)
                z = 0.059 + 0.066 * (i // 3)
                f.b(x, 0.019, z, 0.049, 0.005, 0.059, shade(PAPER, 1 - 0.05 * (i % 3)))
                f.ball(x, 0.023, z + 0.021, 0.005, CLOTH[i])
        return
    if k == "tickets":
        palette = ["b75042", "cf7742", "e8ab49", "9ba34c", "639583", "557ba6", "895474"]
        f.b(0, 0.159, 0.09, 0.676, 0.012, 0.16, WOOD)
        for j in range(14):
            for i in range(5):
                f.b(
                    (j - 6.5) * 0.047,
                    0.167,
                    0.03 + 0.029 * i,
                    0.041,
                    0.002,
                    0.024,
                    shade(palette[j // 2], 1 - 0.05 * i),
                    rot=0.06 * sin(i + j),
                )
        return
    if k == "stain":
        f.ball(0.159, 0.084, 0.009, 0.064, "633321", 0.87, 0.053)
        f.b(0.172, 0.162, 0.001, 0.105, 0.003, 0.013, "673827")
    if k == "prints":
        f.b(0, 0.158, 0.089, 0.668, 0.004, 0.156, "6e9999")
        for j in range(8):
            f.ball(
                (j - 3.5) * 0.03,
                0.162,
                0.037 + 0.011 * cos(j * 1.7),
                0.008,
                "cadaaf",
                0.26,
                1.35,
            )
    for i in range(tiers * count):
        x = (i % count - (count - 1) * 0.5) * 0.69 / count
        q = f.sub(x, 0.089, 0.009 + 0.18 * (i // count))
        c = CLOTH[(i + 1) % 8]
        if k == "gaps" and i != 3:
            continue
        if (k == "mugs" and i == 1) or (k == "empty" and i < 3):
            continue
        if k == "vacant" and i == 2:
            q.ball(0, 0, 0.001, 0.065, "947759", 0.72, 0.033)
        elif k in ("books", "moss") or (k == "nuts" and i > 2):
            books(q, k == "books" and i == 4)
            if k == "moss" and i == 4:
                for j in range(10):
                    q.ball(
                        (j - 4.5) * 0.019,
                        0.05 + 0.008 * sin(j),
                        0.008,
                        0.017,
                        shade("70873d", 1 - 0.15 * cos(j)),
                        1,
                        0.95 + 0.5 * cos(j),
                    )
        elif k in ("envelopes", "loose"):
            if k == "envelopes" and i == 0:
                continue
            n = 3 + i % 3
            for j in range(n):
                z = 0.009 + 0.017 * j
                q.b(
                    0.003 * sin(j),
                    0,
                    z,
                    0.138,
                    0.08,
                    0.016,
                    shade(PAPER, 0.9 + 0.1 * sin(j)),
                )
            q.tri(
                (-0.069, -0.04, z + 0.009),
                (0.069, -0.04, z + 0.009),
                (0, 0.021, z + 0.009),
                "eac48a",
            )
            q.rod((0, 0.019, z + 0.009), (0, 0.019, z + 0.012), 0.01, c)
        elif k in ("wicker", "weave"):
            basket(q, 0.044 + i * 0.008, k == "weave")
        elif k == "sweets" and i < 3:
            q.b(0, 0, 0.006, 0.171, 0.1, 0.012, TRIM)
            q.b(0, 0.05, 0.014, 0.171, 0.009, 0.025, WOOD)
            for j in range(i + 1):
                t = q.sub(
                    (j - i / 2) * 0.048, 0.022 * cos(j * 3), 0.026, 0.35 * sin(j + i)
                )
                t.ball(0, 0, 0, 0.015, CLOTH[i + j], 0.83, 0.96)
                for a in (-1, 1):
                    t.rod((a * 0.01, 0, 0), (a * 0.025, 0, 0), 0.004, PAPER, 0.011, n=4)
        elif k in ("chips", "gilt", "crooked", "cups"):
            w = 0.052 if k == "cups" else 0.059
            h = 0.108 if k == "cups" else 0.072
            t = 0.009 * cos(i * 3) if k in ("crooked", "cups") else 0
            sector(
                q,
                w,
                0.028,
                h,
                "87ada4" if k == "cups" else c,
                0.17 if k == "chips" else 0,
                t,
            )
            if k == "gilt" and i == 1:
                pts = [
                    (0, 0.028, 0),
                    (0.011, 0.038, 0.026),
                    (-0.008, 0.049, 0.05),
                    (0.003, 0.06, 0.072),
                ]
                for a, b in itertools.pairwise(pts):
                    q.rod(a, b, 0.003, "ffcf60")
        elif k == "cheese":
            sector(q, 0.06, 0, 0.041, shade("d68635", 1 + 0.07 * i), 0.35 + i * 0.057)
        elif k == "mugs":
            q.rod((0, 0, 0), (0, 0, 0.09), 0.039, c, 0.043, n=12)
            q.rod((0, 0, 0.09), (0, 0, 0.091), 0.037, INK, n=12)
            ring(q, 0.044, 0, 0.048, 0.024, c, True, 0.006)
        elif k == "dyes":
            q.rod((0, 0, 0), (0, 0, 0.082), 0.053, "686565", n=10)
            q.rod((0, 0, 0.082), (0, 0, 0.09), 0.056, "bebdb1", n=10)
            q.rod((0, 0, 0.09), (0, 0, 0.093), 0.018, c, n=8)
            q.b(0, 0.054, 0.076, 0.012, 0.004, 0.027, c)
        elif k == "trophy":
            q.b(0, 0, 0.012, 0.088, 0.073, 0.024, INK)
            z = 0.081 if i == 1 else 0.054
            q.rod((0, 0, 0.023), (0, 0, z), 0.016, GOLD, 0.009)
            sector(q.sub(0, 0, z), 0.056, 0.013, z * 0.85, "eabd5a", 0)
            if i == 1:
                q.rod((0, -0.013, z), (0, -0.056, z * 1.84), 0.003, "714d31")
        elif k == "nuts":
            sector(q, 0.061, 0.037, 0.038, TRIM, 0)
            for j in range(6):
                q.ball(
                    0.031 * cos(j),
                    0.031 * sin(j),
                    0.04,
                    0.015,
                    shade("bd753b", 0.8 + 0.19 * cos(j)),
                    1,
                    1.21,
                )
        elif k == "candles":
            z = 0.06 + 0.037 * i
            q.rod((0, 0, 0), (0, 0, z), 0.027, PAPER, n=10)
            q.rod((0, 0, z), (0.004, 0, z + 0.015), 0.002, INK)
        elif k == "hooks":
            if i != 1:
                continue
            q.b(0, 0, 0.009, 0.129, 0.1, 0.018, "365e6c")
            q.rod((0, 0, 0.017), (0, 0, 0.118), 0.004, "cec8ab")
            pts = [
                (0, 0, 0.027),
                (0.015, 0, 0.021),
                (0.026, 0, 0.03),
                (0.024, 0, 0.044),
            ]
            for a, b in itertools.pairwise(pts):
                q.rod(a, b, 0.004, "cec8ab")
        elif k == "boots":
            for s in (-1, 1):
                size = 0.018 if i == 0 else 0.03
                q.ball(s * 0.045, 0.011, size * 0.67, size, c, 1.8, 0.72)
                q.rod(
                    (s * 0.045, -0.011, 0.005), (s * 0.045, -0.011, size * 2.4), size, c
                )
        elif k == "lunch":
            q.b(0, 0, 0.032, 0.149, 0.113, 0.064, WOOD)
            q.b(0, 0, 0.073, 0.155, 0.118, 0.016, TRIM)
            q.b(0, 0, 0.043, 0.016, 0.121, 0.086, c)
        elif k == "leaves":
            q.ball(0, 0, 0.006, 0.079, "778753", 0.53, 0.08)
            q.ball(0, 0, 0.032, 0.041, "292930", 1, 0.63)
        else:
            jar(q, "bb8749" if k in ("stain", "oil") else c, k == "pickles" and i == 1)
            if k == "oil":
                q.b(0, 0.046, 0.043, 0.042, 0.006, 0.038, PAPER)


def counter(f, k):
    if k == "scales":
        f.rod((0, 0, 0), (0, 0, 0.021), 0.064, INK, 0.052, n=12)
        f.rod((0, 0, 0.018), (0, 0, 0.22), 0.012, GOLD, 0.009)
        f.rod((-0.114, 0, 0.205), (0.114, 0, 0.205), 0.006, GOLD)
        f.ball(0, 0, 0.222, 0.015, GOLD)
        for s in (-1, 1):
            x = s * 0.099
            f.rod((x, 0, 0.061), (x, 0, 0.084), 0.039, GOLD, 0.06, n=12)
            f.rod((x, 0, 0.084), (x, 0, 0.086), 0.057, "ffd983", n=12)
            for a in (0, 2.09, 4.19):
                f.rod(
                    (x, 0, 0.205),
                    (x + 0.058 * cos(a), 0.058 * sin(a), 0.084),
                    0.0018,
                    INK,
                    n=4,
                )
    elif k == "clock":
        f.b(0, 0, 0.013, 0.123, 0.061, 0.026, WOOD)
        f.rod((0, -0.024, 0.085), (0, 0.024, 0.085), 0.071, GOLD, n=18)
        for s in (-1, 1):
            y = s * 0.025
            f.rod((0, 0, 0.085), (0, y, 0.085), 0.065, PAPER, n=18)
            for a in (pi * 0.29, pi * 0.73):
                f.rod(
                    (0, y, 0.085),
                    (0.047 * cos(a), y, 0.085 + 0.047 * sin(a)),
                    0.003,
                    INK,
                )
            f.ball(s * 0.043, 0, 0.145, 0.025, GOLD, 1, 0.78)
    elif k == "onion":
        for i in (-1, 1):
            q = f.sub(i * 0.067, 0, 0)
            sector(q, 0.057, 0.045, 0.075, "86a993", 0)
            for j in range(12):
                q.b(
                    0.032 * cos(j * 2),
                    0.029 * sin(j * 2),
                    0.069 + 0.004 * sin(j),
                    0.018,
                    0.014,
                    0.012,
                    shade("82af42", 1 + 0.24 * cos(j)),
                    rot=0.67 * j,
                )
    elif k == "conch":
        for i in range(7):
            r = 0.044 - i * 0.005
            f.ball(
                0.049 - i * 0.019,
                0,
                0.043,
                r,
                shade("ecbf87", 1 + 0.08 * cos(i * 3)),
                1.13,
                1,
                n=10,
            )
        f.ball(0.061, -0.034, 0.043, 0.029, "b76a49", 0.47, 1.17)
    elif k in ("ink", "wax", "rope"):
        for j in range(3):
            cord = k == "rope"
            ring(
                f,
                (j - 1) * (0.005 if cord else 0.04),
                0.013 * sin(j),
                0.005 + 0.009 * j if cord else 0.002,
                0.047,
                TRIM if cord else INK if k == "ink" else PAPER,
                wire=0.005 if cord else 0.0018,
                ratio=0.87,
            )
    elif k == "biscuits":
        sector(f, 0.093, 0.072, 0.014, "bc7142", 0)
        for i in range(3):
            for j in range(5):
                f.ball(
                    0.044 * cos(i) + 0.013 * cos(j * 1.257),
                    0.044 * sin(i) + 0.013 * sin(j * 1.257),
                    0.019,
                    0.011,
                    "eabb6f",
                    1,
                    0.72,
                )
    elif k == "dough":
        f.ball(0, 0, 0.029, 0.074, "ecd0a4", 0.93, 0.99 * 0.41, n=12)
        f.ball(0, 0, 0.059, 0.018, "ae814a", 1, 0.12)
        for i in range(4):
            f.ball(
                0.029 * cos(0.2 + i * 0.89),
                0.029 * sin(0.2 + i * 0.89),
                0.056,
                0.007,
                "ae814a",
                1,
                0.32,
            )
    else:
        raise ValueError(k)


SITES = {k: s for s, k, _ in RULES}


def draw(key):
    k = key.removeprefix("M/storage_")
    site = SITES[k]
    f = Frame(key=key)
    if site == "t":
        return counter(f, k)
    # Offset relative to the wall anchor so the shared clearance checks use
    # the actual lower edge, including brackets and reachable lower bins.
    f = f.sub(0, 0, {"low": -0.864, "mid": -0.42, "high": 0.071}[site])
    if k in DRAWERS:
        drawers(f, k)
    else:
        display(f, k)


def supplement(h, used, rows, notes, counters, api):
    import trace_lived

    for line in notes:
        if line[3] != "待处理":
            continue
        rule = next(
            ((s, k) for s, k, tokens in RULES if any(t in line[2] for t in tokens)),
            None,
        )
        if not rule:
            continue
        s, k = rule
        key = "M/storage_" + k
        if s == "t":
            # Keep the mark on the actual counter, never a bedroom table or
            # a proxy shelf. The shared routine checks the mesh's top faces.
            rooms = []
            for r in trace_lived._rooms(h):
                pieces = [
                    q
                    for q in trace_lived._furniture(h, r)
                    if any(
                        n in q.get("东西", q.get("型号", ""))
                        for n in (
                            "柜台",
                            "吧台",
                            "收银台",
                            "秤台",
                            "服务台",
                            "案台",
                            "台面",
                            "操作台",
                            "工作台",
                        )
                    )
                ]
                if pieces:
                    rooms.append({**r, "家具": pieces})
            view = {**h, "里面": [{**h["里面"][0], "房间": rooms}]}
            row = trace_lived._surface(view, key, rows, api)
            if not row:
                continue
            extra = [row]
        else:
            # A planar cabinet needs a straight wall. A bounding box for a
            # round grain store is not a valid mounting surface.
            win = h["里面"][0].get("窗", (h.get("外观") or {}).get("窗", []))
            if isinstance(win, list) and any(w.get("面") == "圆" for w in win):
                continue
            extra = trace_lived.recover(h, "w", key, used, rows, api)
        if not extra:
            continue
        rows.extend(extra)
        counters.update(q[0] for q in extra)
        line[3] = "已放置局部细节"

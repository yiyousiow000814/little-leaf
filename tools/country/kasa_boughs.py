"""Winter variants, in the same unit envelope as the summer tree stand."""

import struct
import zlib
from io import BytesIO
from math import cos, pi, sin
from pathlib import Path
from random import Random

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
UP = np.array([0.0, 1.0, 0.0])


def delta(a):
    return np.array([cos(a), 0.0, sin(a)])


def rgb(t):
    return np.array(tuple(bytes.fromhex(t))) / 255.0


def norm(direction):
    return direction / np.linalg.norm(direction)


class Bough:
    def __init__(self, species, variant, lod):
        self.tier = lod
        self.rng = Random(638 + variant * 13)
        self.pos = []
        self.nor = []
        self.col = []
        self.uv = []
        self.faces = []
        self.phase = 0.948 * variant
        self.bark = rgb(("70503e", "725348", "907560", "594446")[species])
        if species == 0:
            self.fir()
        else:
            self.hardwood(species)

    def vertex(self, p, n, c, h=0.0, whiten=0.0):
        self.pos.append(p)
        self.nor.append(n)
        self.col.append([*np.clip(c, 0.0, 1.0), 1.0])
        self.uv.append([h, whiten])

    def link(self, n):
        start = len(self.pos) - n * 2
        for i in range(n):
            a, b = start + i, start + (i + 1) % n
            self.faces.extend(((a, b, b + n), (a, b + n, a + n)))

    def shoot(self, line, radii, n, cap=None, pale=1.0):
        # Rings share their boundary vertices even as the axis sweeps up.
        prev = None
        res = len(line)
        for i, centre in enumerate(line):
            axis = norm(line[min(i + 1, res - 1)] - line[max(0, i - 1)])
            if prev is None:
                prev = UP if abs(axis[1]) < 0.94 else delta(0.7)
            side = norm(np.cross(axis, prev))
            top = np.cross(side, axis)
            prev = top
            for j in range(n):
                a = pi * 2 * j / n
                d = cos(a) * top + sin(a) * side
                if cap and d[1] > 0:
                    cover = max(0.0, d[1]) ** 0.68
                    height = cover * cap[i]
                else:
                    cover, height = 0.0, 0.0
                wood = (
                    self.bark
                    * pale
                    * (0.98 + 0.112 * cos(a * 2.0 + 0.3) + 0.04 * sin(5 * a + i * 0.2))
                )
                self.vertex(
                    centre + d * radii[i], d, wood, height, min(1.0, height * 16.0)
                )
            if i:
                self.link(n)
        for j in range(1, n - 1):
            bottom = len(self.pos) - n * res
            end = len(self.pos) - n
            self.faces.extend(
                ((bottom, bottom + j, bottom + j + 1), (end, end + j, end + j + 1))
            )

    def rod(self, base, end, r0, r1, n):
        self.shoot([base, end], [r0, r1], n)

    def hardwood(self, species):
        lod = self.tier
        rand = self.rng.uniform

        def stem(t):
            sway = 0.089 * cos(self.phase + 0.7)
            return (
                UP * t
                + delta(self.phase + 1.3 * t) * sway * t
                + delta(self.phase + 4.0) * (t * t * 0.18 + 0.037 * sin(10.0 * t))
            )

        def radius(t):
            return 0.062 * max(0.0, 1 - t) ** 1.16 + 0.003

        levels = [
            -0.036,
            0.013,
            0.11,
            0.19,
            0.27,
            0.34,
            0.422,
            0.513,
            0.63,
            0.706,
            0.78,
            0.912,
            1.0,
        ]
        if lod > 0:
            levels = levels[::2]
        self.shoot(
            [stem(t) for t in levels],
            [radius(t) + max(0, 0.072 - t) * 0.49 for t in levels],
            (9, 6, 4)[lod],
        )
        if not lod:
            for k in range(5):
                self.rod(
                    stem(0.064),
                    delta(self.phase + k * 1.257) * 0.171 - UP * 0.008,
                    0.035,
                    0.019,
                    5,
                )
        # Swept branches are distributed over the trunk rather than sitting
        # at the same set of forks. Only weight-bearing segments catch snow.
        for k in range((13, 11, 8)[lod]):
            t = 0.266 + 0.64 * ((k * 3) % 13) / 13.0 + rand(-0.019, 0.019)
            start = stem(t)
            v = delta(self.phase + 2.39996 * k + rand(-0.46, 0.46) + species * 0.54)
            side = np.cross(UP, v)
            bend = rand(-0.23, 0.23)
            length = rand(0.74, 1.12) * (1.18 - t * 0.77)
            reach = rand(0.43, 0.87) * (1.0 - t)
            h = rand(0.111, 0.168)
            thick = rand(0.032, 0.046) * (1.32 - 0.84 * t)

            def branch(
                u, start=start, v=v, length=length, reach=reach, side=side, bend=bend
            ):
                curl = u * 0.24 + 0.76 * u**1.4
                return (
                    start
                    + v * length * (1.0 - (1.0 - u) ** 1.43)
                    + UP * reach * curl
                    + side * bend * (u * 0.8 + 0.36 * sin(6 * u))
                    + UP * 0.028 * sin(u * 7.7)
                )

            if lod == 0:
                steps = [0.0, 0.087, 0.234, 0.398, 0.51, 0.604, 0.779, 0.902, 1.0]
            elif lod == 1:
                steps = [0.0, 0.247, 0.517, 0.733, 1.0]
            else:
                steps = [0.0, 0.48, 1.0]
            line = [branch(u) for u in steps]
            cap = (
                [
                    h * min(1.0, 0.62 + u * 4.0) * min(1.0, max(0.0, (0.702 - u) * 5.0))
                    for u in steps
                ]
                if t < 0.792
                else None
            )
            self.shoot(
                line,
                [thick * (1.0 - u) ** 1.35 + 0.0021 for u in steps],
                (8, 5, 4)[lod],
                cap,
            )
            if lod == 2:
                continue
            for arm in range(3 if not lod else 2):
                l = 2 + arm * 2 if not lod else 1 + arm
                base = line[l]
                spread = (-1) ** (arm + k)
                yaw = side * spread * rand(0.094, 0.23) + v * rand(0.014, 0.17)
                height = min(rand(0.099, 0.284), 1.0 - base[1])
                elbow = base + yaw * 0.65 + UP * height * 0.47
                tip = base + yaw + UP * height + v * 0.073 * spread
                r = thick * (0.50 - l * 0.032)
                self.shoot(
                    [base, elbow, tip], [r, 0.55 * r, 0.002], (5, 3)[lod], None, 1.05
                )
                if lod == 0:
                    for j in range(2):
                        foot = elbow if j == 0 else 0.55 * elbow + 0.45 * tip
                        reach2 = min(rand(0.066, 0.168), 1.008 - foot[1])
                        to = (
                            foot
                            + UP * reach2
                            + side * rand(-0.102, 0.082)
                            - v * 0.076 * (-1) ** j
                        )
                        if species == 2 and j == 1:
                            to -= UP * 0.09
                        self.rod(foot, to, 0.0068, 0.0016, 3)

    def fir(self):
        lod = self.tier
        rand = self.rng.uniform
        self.rod(-UP * 0.03, UP, 0.083, 0.007, (9, 6, 4)[lod])
        # Multiple overhanging fans per tier. The top edge turns under to
        # expose the dark needles beneath each supporting branch.
        tiers = (9, 7, 5)[lod]
        for i in range(tiers):
            t = i / (tiers - 1)
            height = 0.193 + t * 0.729 + rand(-0.021, 0.021) * (1.0 - t)
            width = (1.0 - 0.827 * t) * rand(0.84, 1.03)
            tone = rgb("254a46") * (0.95 + 0.21 * t)
            count = (48, 24, 12)[lod]
            a = np.arange(count) * pi * 2 / count + self.phase + 2.39996 * i
            angle = a + 0.031 * np.sin(a * 4.0 + i)
            edge = (
                1.0
                + 0.16 * np.cos(7 * a + i)
                + 0.073 * np.sin(3 * a - 0.4 * i)
                + 0.058 * np.sin(12 * a + 2 * i)
            )
            low = (
                0.039 + 0.025 * np.sin(a * 6.0 + i) + 0.018 * np.sin(a * 3.0 + i)
            ) * (1.0 - 0.62 * t)
            snow = 0.142 + 0.021 * np.sin(i + angle * 3.0)
            profile = [
                (0.055, -0.004, 0.0, 0.0),
                (0.73, -0.01, 0.0, 0.0),
                (1.0, -0.008, 0.0, 0.0),
                (0.91, 0.004, 0.17, 0.09),
                (0.838, 0.009, 0.89, 0.92),
                (0.55, 0.038, 1.0, 1.0),
                (0.014, 0.104, 1.0, 1.0),
            ]
            if lod == 1:
                profile = [profile[j] for j in (0, 2, 4, 5, 6)]
            if lod == 2:
                profile = [profile[j] for j in (0, 2, 4, 6)]
            for j, (r, d, h, w) in enumerate(profile):
                for l, b in enumerate(angle):
                    v = delta(b)
                    y = height + d * (1.0 - 0.27 * t) - low[l] * r * r
                    if j == len(profile) - 1 and i == tiers - 1:
                        y = 1.0
                    p = width * r * edge[l] * v + UP * y
                    n = norm(
                        v * (0.65 if h > 0.4 else 0.45) + UP * (0.85 if h else -0.42)
                    )
                    self.vertex(
                        p, n, tone * (0.78 + 0.22 * h + 0.16 * edge[l]), h * snow[l], w
                    )
                if j:
                    self.link(count)
            if not lod:
                # Paired sprigs bend down from beneath the loaded boughs.
                for k in range(0, count, 3):
                    v = delta(angle[k])
                    pos = width * edge[k] * v * 0.96 + UP * (height - low[k])
                    across = np.cross(UP, v)
                    for sign in (-1, 1):
                        base = pos - v * width * 0.31 + UP * 0.021
                        tip = (
                            pos
                            + across * width * 0.059 * sign
                            + v * width * 0.085
                            - UP * (0.027 + 0.014 * sin(k))
                        )
                        for j in range(3):
                            p = base * (1 - j * 0.27) + tip * j * 0.27
                            wing = across * width * sign * (0.075 - j * 0.011)
                            for q in (
                                p,
                                p + wing - v * 0.04 * width,
                                tip + wing * 0.84,
                            ):
                                self.vertex(
                                    q,
                                    norm(v + UP * 0.29),
                                    tone * (1.0 + 0.19 * sin(i * 4.0 + k + j)),
                                )
                            self.faces.append(
                                tuple(range(len(self.pos) - 3, len(self.pos)))
                            )

    def save(self, out):
        points = np.asarray(self.pos)
        points[:, ::2] /= np.linalg.norm(points[:, ::2], axis=1).max()
        points[:, 1] /= points[:, 1].max()
        tri = np.asarray(self.faces)
        a, b, c = points[tri].transpose(1, 0, 2)
        n = np.asarray(self.nor)
        reverse = np.sum(np.cross(b - a, c - a) * n[tri[:, 0]], axis=1) > 0.0
        tri[reverse] = tri[reverse, ::-1]
        assert np.isfinite(n).all()
        for chunk, dtype in [
            (points, "<f4"),
            (n, "<f4"),
            (self.col, "<f4"),
            (self.uv, "<f4"),
            (tri, "<i4"),
        ]:
            raw = np.asarray(chunk, dtype=dtype).tobytes()
            z = zlib.compress(raw, 7)
            out.write(struct.pack("<II", len(raw), len(z)) + z)


if __name__ == "__main__":
    bank = BytesIO()
    for species in range(4):
        for lod in range(3):
            for variant in range(4):
                obj = Bough(species, variant, lod)
                obj.save(bank)
                if variant == 0:
                    print(species, lod, len(obj.pos), len(obj.faces))
    dest = ROOT / "game/terrain/places/kasa_boughs.bin"
    dest.write_bytes(bank.getvalue())
    print(dest.stat().st_size)

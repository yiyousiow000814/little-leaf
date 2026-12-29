"""Snow village terrace garage, #740 99704103. Verify exported meshes and swept paths."""

from pathlib import Path

import numpy as np
import shapely as sh
import topo
from check_walks import Surface, data
from snow_garage import L


def flight(site, folder):
    meta = data(folder / "earth.json")
    anchors = data(folder / "houses.json")["anchors"]
    surf = Surface(folder, meta, {"2425": anchors["2425"]}, False)
    topo._bed = surf.dem
    l = L(site["露台车库"])
    row = site["楼梯"][0]
    a, b = np.array(row["从"]), np.array(row["到"])
    # Ignore the gallery roof, over 2.4 metres above the highest landing.
    tri = surf.tri
    surf.tri = tri[tri[:, :, 1].max(axis=1) < 294.8]
    xy = surf.tri[:, :, [0, 2]]
    surf.idx = sh.STRtree(sh.box(*xy.min(axis=1).T, *xy.max(axis=1).T))
    direction = (b - a)[:2] / np.linalg.norm((b - a)[:2])
    # Follow the open side of the landing and the gallery around the
    # exterior bench to the chalet's actual sill (0.84 m off centre).
    points = [
        a[:2],
        b[:2] + 0.51 * direction,
        l.q(1.53, 9.655),
        l.q(1.47, 11.98),
        l.q(0.42, 12.08),
    ]
    for i, (p, q) in enumerate(zip(np.array(points), np.array(points)[1:])):
        u = (q - p) / np.linalg.norm(q - p)
        grid = p + u * np.arange(0.035, np.linalg.norm(q - p), 0.035)[:, None]
        grid = grid[:, None, :] + np.array([-0.29, 0.0, 0.29])[
            None, :, None
        ] * np.array([-u[1], u[0]])
        h, hit, _ = surf.heights(grid)
        dh = np.abs(np.diff(h, axis=0))
        gap = h - topo.ground(*grid.transpose(2, 0, 1))
        print(
            i,
            "height range",
            h.min(),
            h.max(),
            "max step",
            dh.max(),
            "hits",
            hit.mean(),
            "terrain clearance",
            gap.min(),
        )
        assert hit.all() and gap.min() > 0.0 and dh.max() < 0.18
        if i == 0:
            levels = np.unique(h.round(3))
            assert len(levels) == 28 and np.isclose(levels[-1], 293.5)
            assert np.allclose(np.diff(np.r_[a[2], levels]), 4.75 / 28, atol=0.002)


def swept(g):
    # #740 swept.py, 5.10 x 2.28 m design envelope. Ingress is the
    # reverse of egress. Both short and long steering arcs are required.
    n0, n1 = g["宽从到"]
    v0, v1 = g["深从到"]
    a, b = g["门从到"]
    for centre in g["车"]:
        other = next(v for v in g["车"] if v != centre)
        obstacles = sh.union_all(
            [
                sh.box(n0, v0 - 0.06, a, v0 + 0.3),
                sh.box(b, v0 - 0.06, n1, v0 + 0.3),
                sh.box(n0, v0, n0 + 0.3, v1),
                sh.box(n1 - 0.3, v0, n1, v1),
                sh.box(n0, v1 - 0.25, n1, v1),
                sh.box(-60, -13.2, 60, -12.0),
                sh.box(other - 1.14, 2.2, other + 1.14, 7.3),
            ]
        )
        body = np.array([[-1.05, -1.14], [4.05, -1.14], [4.05, 1.14], [-1.05, 1.14]])
        for turn in (-1, 1):
            for radius in (6.0, 7.0):
                best = 0.0
                for straight in np.arange(2.0, 9.0, 0.25):
                    angle = np.linspace(0, turn * np.pi / 2, 160)
                    pos = np.column_stack(
                        [
                            centre + turn * radius * (1.0 - np.cos(angle)),
                            6.25 - straight - turn * radius * np.sin(angle),
                        ]
                    )
                    approach = np.column_stack(
                        [np.full(90, centre), 6.25 - np.linspace(0.0, straight, 90)]
                    )
                    h = np.r_[np.zeros(90), angle] - np.pi / 2
                    c, s = np.cos(h), np.sin(h)
                    xy = np.vstack([approach, pos])[:, None, :] + np.einsum(
                        "ij,jkt->tik", body, np.array([[c, s], [-s, c]])
                    )
                    best = max(
                        best, float(sh.distance(sh.polygons(xy), obstacles).min())
                    )
                print(
                    "bay",
                    centre,
                    "turn",
                    turn,
                    "radius",
                    radius,
                    "gap m",
                    round(best, 3),
                )
                assert best > 0.05


if __name__ == "__main__":
    site = data(Path(__file__).with_name("snow_site.json"))
    swept(site["露台车库"])
    flight(site, Path(__file__).resolve().parents[2] / "game/town/snow")

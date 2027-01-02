"""Check actual static street and yard triangles under the #740 sample locations."""
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import shapely as sh

import doorway_walk as dw
from home_screen import read, read_list, num, slope, write


def hit_heights(xz, expected, tolerance, sidewalk, blocks):
    # Index test points instead of all mesh triangles. Reject vertical faces.
    tree = sh.STRtree(sh.points(xz))
    best = np.full(len(xz), -np.inf)
    for label, block in blocks:
        if label not in ("street", "yard"):
            continue
        faces = np.frombuffer(block, "<f4").reshape(-1, 3, 3)
        a, b, c = faces[:, 0], faces[:, 1], faces[:, 2]
        normal = np.cross(b-a, c-a)
        valid = np.abs(normal[:, 1]) > 1e-6
        valid &= normal[:, 0]**2 + normal[:, 2]**2 <= normal[:, 1]**2
        tris = faces[valid]
        for start in range(0, len(tris), 30000):
            part = tris[start:start+30000]
            lo, hi = part.min(1), part.max(1)
            i, j = tree.query(sh.box(lo[:, 0], lo[:, 2], hi[:, 0], hi[:, 2]))
            if not len(i):
                continue
            a, b, c = part[i].astype(float).transpose(1, 0, 2)
            u, v = b-a, c-a
            x, z = (xz[j] - a[:, [0, 2]]).T
            det = u[:, 0]*v[:, 2]-u[:, 2]*v[:, 0]
            s = (x*v[:, 2]-z*v[:, 0])/det
            t = (z*u[:, 0]-x*u[:, 2])/det
            y = a[:, 1] + s*u[:, 1] + t*v[:, 1]
            inside = (s >= -1e-5) & (t >= -1e-5) & (s+t <= 1.00001)
            # Only plausible surfaces near the surveyed door or parked vehicle.
            inside &= np.abs(y-expected[j]) < tolerance[j]
            if label == "yard":
                inside &= ~sidewalk[j]
            np.maximum.at(best, j[inside], y[inside])
    return best


def run(folder):
    data = read(folder/"catalog.json")
    axes = read(folder/"axes.json")
    parked = read(folder/"street.json")
    groups = defaultdict(list)
    with (folder/"levels.jsonl").open(encoding="utf8") as src:
        for line in (folder/"samples.jsonl").open(encoding="utf8"):
            area, batch = json.loads(line)
            walks = sh.STRtree([sh.make_valid(sh.geometry.shape(f["geometry"]))
                                for f in read_list(folder/area/"路面.geojson")
                                if f["properties"].get("material") in ("人行道石板","步道红砖")])
            for key, rings in batch:
                _, k, *height = json.loads(next(src))
                assert k == key
                if key.isdigit() and key in axes:
                    slug = axes[key][0][0]
                    if rings[1]:
                        groups[slug].append((key, "门至步道", rings[1], height[1], data[key][6]))
                        # Follow a short chord 40 cm inside the walk. Skip corners
                        # where a straight chord would leave this paving polygon.
                        edge = sh.Point(rings[1][-1])
                        paving = walks.geometries[walks.nearest(edge)]
                        line = paving.boundary
                        if line is not None and line.geom_type in ("LinearRing","LineString"):
                            t = line.project(edge)
                            ends = [line.interpolate(max(0,t-.2)),line.interpolate(t+.2)]
                            v = np.subtract(ends[1].coords[0],ends[0].coords[0])
                            if np.linalg.norm(v) > .01:
                                v /= np.linalg.norm(v)
                                for side in (-1,1):
                                    start = edge.coords[0]+side*.4*np.array([-v[1],v[0]])
                                    strip = [list(start+v*i*.25) for i in range(-6,7)]
                                    if paving.covers(sh.LineString(strip)):
                                        groups[slug].append((key,"人行道",strip,None,height[1][-1]))
                                        break
                    for idx, kind in [(2, "邻院"), (3, "邻车道")]:
                        if rings[idx]:
                            groups[slug].append((key, kind, rings[idx], height[idx], None))
                elif key.startswith("车") and key[1:].isdigit():
                    groups[area].append((key, "停放点", rings[0], height[0], parked[int(key[1:])][4]))
    with (dw.PLACES/"index.bin").open("rb") as f:
        paths, regions = json.loads(dw.packet(f))
    out = []
    with (dw.PLACES/"atlas.bin").open("rb") as atlas:
        for slug, entries in sorted(groups.items(), key=lambda item:len(item[1])):
            if slug not in regions:
                print("No atlas",slug)
                continue
            _, patches = dw.entrances(slug)
            # Use the same atlas and patch path as the collision harness.
            region = list(regions[slug])
            region[4] = [cell for cell in region[4] if cell[6] in (1,2)]
            blocks = dw.sources(slug, paths, atlas, {slug:region}, patches, exclude_traffic=True)
            pts = np.array([p for _, _, ring, _, _ in entries for p in ring])
            expected = np.array([y if ref is None else ref for _, _, _, levels, ref in entries for y in (levels or [ref]*13)])
            tolerance = np.array([.22 if k=="停放点" else 1.25 for _, k, ring, _, _ in entries for _pt in ring])
            sidewalk = np.array([k=="人行道" for _, k, ring, _, _ in entries for _pt in ring])
            hit = hit_heights(pts, expected, tolerance, sidewalk, blocks)
            if patches:
                patches[0].close()
            cursor = 0
            for key, kind, points, bare, _ in entries:
                surface = hit[cursor:cursor+len(points)]
                cursor += len(points)
                levels = np.maximum(surface, bare) if bare else surface
                if not np.isfinite(levels).all():
                    out.append([key, slug, kind, len(points), int(np.isfinite(surface).sum()), "", "", ""])
                    continue
                diff = np.abs(np.diff(levels))
                linear = kind in ("门至步道", "人行道")
                reverse = (sum(diff)-abs(levels[-1]-levels[0]))*.5 if linear else None
                peak = slope(points, levels) if not linear else None
                out.append([key, slug, kind, len(points), int(np.isfinite(surface).sum()),
                            num(np.ptp(levels)), num(reverse), num(peak)])
            assert cursor == len(hit)
            print(slug, len(entries), cursor, flush=True)
    write(folder/"paving.csv", "编号 区域 类型 样点 命中铺面 极差米 起伏米 坡度百分比", out)


if __name__ == "__main__":
    run(Path(sys.argv[1]))

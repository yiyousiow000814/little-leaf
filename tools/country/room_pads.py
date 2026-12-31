"""Audit the connected terrain against ground-floor slabs; bake only inspected pads.

Run from repo root with the same dependencies as floor_grade.py.
python tools/country/room_pads.py --audit > floor-peaks.csv
python tools/country/room_pads.py
The audit is a screen, not a verdict. A moved interior, hillside vault or
raised walkway must be checked in the streamed world before changing the land.
"""
import argparse
from collections import defaultdict
from functools import lru_cache
import csv
import struct
import sys

import numpy as np
import shapely as sh

from floor_grade import foundations
from maiqiu_field import LAND, block, grades, interpolate
from snow_streets import batches, ROOT


@lru_cache(maxsize=2)
def street_edges(area):
    # Existing road elevations and retaining edges take precedence outside
    # a floor. Distance is measured against triangles, not street centrelines.
    faces = []
    if (ROOT / "town" / area / "streets.json").exists():
        for kind, _, _, raw in batches(area):
            if not raw[0] or kind not in {"Asphalt", "Sidewalk", "SandRoad", "Kerb",
                                         "Paving", "Path", "Drain", "Stone"}:
                continue
            points = np.frombuffer(raw[0], "<f4").reshape(-1, 3, 3)
            triangles = sh.polygons(points[:, :, [0, 2]])
            faces.extend(triangles[sh.area(triangles) > 1e-6])
    return sh.STRtree(faces)


def protect_streets(area, x, z, distance, cut):
    outside = (cut > .0001) & (distance > 1.42)
    if not outside.any():
        return
    samples = sh.points(x[outside], z[outside])
    pairs, gap = street_edges(area).query_nearest(samples, max_distance=3.,
                                                  return_distance=True, all_matches=False)
    weights = np.ones(len(samples))
    t = ((gap-.8)/2.2).clip(0, 1)
    weights[pairs[0]] = t*t*(3-2*t)
    cut[outside] *= weights


OUTPUT = "rooms/room_pads"
CHECKED = {
    "qiaotou": {11740},
    "luoyu": {12309},
    "fogport": {10678},
    "oldcity": {9073},
    "crane": {4367},
    "barley": {2195},
    "shingle": {11513},
    "pans": {11411},
    "nori": {12365, 12379},
    "sail": {12796, 12819},
    "strand": {13834, 13836},
    "tea": {11671, 11676},
    "plum": {2037, 13027, 13045},
    "leaf": {17372, 17399, 422, 1549, 1557},
    "westbay": {2006, 11471, 11501},
    "kiln": {11769, 11771, 11807},
    "oyster": {11838, 11864, 11889, 11891},
    "wheat": {1999, 2243, 2307, 2435, 13603, 13604, 11096},
    "sheaves": {402, 13388, 8024, 8025, 8008, 7981, 8019},
    "fishnet": {2296, 11520, 11527, 11528, 11536},
    "indigo": {12414, 12449, 12461, 12427},
    "breeze": {9865, 9903, 9800, 3693, 2205, 16693, 3683, 2203, 9763, 9774, 15768, 9755, 9872},
    "canopy": {2837, 2839, 18884, 5223, 5226, 5227, 15513, 8663, 45, 18820, 18827, 18885, 18906, 18915, 2956, 15553, 18856, 5134, 15611, 15612, 15613, 8640, 2899, 2858, 8639, 15428, 18886, 18863, 8682, 8684, 8692, 5148, 2840},
    "bamboo": {12958, 12977, 12987, 12988, 12998, 13766},
    "aurora": {2010, 11619, 11621, 11624, 11628, 11637, 11648, 11655},
    "moss": {12332, 12334},
    "sandpost": {11344, 11356},
}
HALO = 1.5
BLEND = 6.
CLEARANCE = .045


def tiles(audit):
    pages = defaultdict(list)
    for src in sorted((LAND.parent / "town/interior_data").glob("*.bin")):
        if not audit and src.stem not in CHECKED:
            continue
        for slab in foundations(src):
            key, x, z, _, _, _, w, h = slab
            if not audit and int(key) not in CHECKED[src.stem]:
                continue
            r = float(w + h) + HALO + BLEND
            for i in range(int((x-r-3)//768), int((x+r-3)//768)+1):
                for j in range(int((z-r-3)//768), int((z+r-3)//768)+1):
                    pages[i, j].append((src.stem, slab))
    return pages


def survey(audit):
    with (LAND / "atlas/full.bin").open("rb") as fp:
        dem = np.frombuffer(block(fp), "<f4").reshape(2934, 4668)
    layers = defaultdict(list)
    for name, raw in grades(skip=() if audit else (OUTPUT,)):
        layers[name].append(np.frombuffer(raw, [("pos", "<u4"), ("h", "<f4")]))
    peaks, edits, found = {}, bytearray(), set()
    surroundings = {} if audit else tiles(True)
    for (i, j), rows in sorted(tiles(audit).items()):
        name = f"{i}_{j}.bin"
        page = LAND / "atlas" / name
        if not page.exists():
            continue
        with page.open("rb") as fp:
            lift = np.frombuffer(block(fp), "<f4").copy()
        for layer in layers[name]:
            lift[layer["pos"]] = layer["h"]
        x0, z0 = 3+i*768, 3+j*768
        amended = {}
        for area, (key, cx, cz, y, a, b, w, h) in rows:
            margin = 0 if audit else HALO + BLEND
            u = abs(a)*w + abs(b)*h + margin
            v = abs(a)*h + abs(b)*w + margin
            if cx+u < x0 or cx-u > x0+768 or cz+v < z0 or cz-v > z0+768:
                continue
            # Both copies of a shared border must receive the same grade.
            x, z = np.mgrid[max(x0,int(cx-u)):min(x0+769,int(cx+u)+1),
                            max(z0,int(cz-v)):min(z0+769,int(cz+v)+1)]
            dx, dz = x-cx, z-cz
            du, dv = abs(a*dx+b*dz)-w, abs(a*dz-b*dx)-h
            if audit:
                mask = (du < -.12) & (dv < -.12)
            else:
                distance = np.hypot(du.clip(0), dv.clip(0))
                mask = distance < margin
            x, z = x[mask], z[mask]
            if not len(x):
                continue
            found.add((area, int(key)))
            pos = (z-z0)*769 + x-x0
            ground = interpolate(dem, (np.column_stack((x, z))-3)/6) + lift[pos]
            if audit:
                t = (ground-y).argmax()
                hit = (float(ground[t]-y), int(x[t]), int(z[t]), y)
                peaks[area, key] = max(hit, peaks.get((area, key), hit))
                continue
            # Cut only the uphill side. Keep existing lower terraces and
            # combine adjoining slabs by minimum height, never by adding cuts.
            t = ((distance[mask]-HALO)/BLEND).clip(0, 1)
            cut = (ground-y+CLEARANCE) * (1-t*t*(3-2*t))
            protect_streets(area, x, z, distance[mask], cut)
            # The apron must end before the next building. Use both oriented
            # footprints even when the two floors lie on the same tile.
            for other, (num, ox, oz, _, c, s, ow, oh) in surroundings[i, j]:
                if (other, num) == (area, key):
                    continue
                if max(abs(ox-cx)-u, abs(oz-cz)-v) > ow+oh+4:
                    continue
                dx, dz = x-ox, z-oz
                gap = np.maximum(abs(c*dx+s*dz)-ow, abs(c*dz-s*dx)-oh)
                t = ((gap-1.42)/2.).clip(0, 1)
                # Never leave a high vertex inside this room for the sake
                # of a neighbouring terrace. Resolve close corners locally.
                weight = np.where(distance[mask] <= 1.42, 1., t*t*(3-2*t))
                cut *= np.where(gap <= 0., 0., weight)
            # The raised entrance path is east of the kitchen in 12334.
            # Blend the cut into the rear bank, leaving its abutment intact.
            if area == "moss" and key == "12334":
                cut *= ((2110-x)/3).clip(0, 1)
            for p, delta in zip(pos[cut > .0001], cut[cut > .0001]):
                amended[p] = max(amended.get(p, 0.), delta)
        if amended:
            edits.extend(struct.pack("<16sI", name.encode(), len(amended)))
            for p, delta in sorted(amended.items()):
                edits.extend(struct.pack("<If", p, lift[p]-delta))
    if audit:
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(["district", "house", "peak_above_m", "x", "z", "floor_m"])
        for (area, key), (excess, x, z, y) in sorted(peaks.items()):
            writer.writerow([area, key, round(excess, 5), x, z, y])
    else:
        missing = {(k, num) for k, ids in CHECKED.items() for num in ids} - found
        if missing:
            raise ValueError(f"Missing floor slabs: {sorted(missing)}")
        (LAND / (OUTPUT+".bin")).write_bytes(edits)
        print(f"{len(found)} homes, {len(edits)} bytes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", action="store_true")
    survey(parser.parse_args().audit)

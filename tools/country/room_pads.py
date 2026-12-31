"""Audit the connected terrain against ground-floor slabs; bake only inspected pads.

Run from repo root with the same dependencies as floor_grade.py.
python tools/country/room_pads.py --audit > floor-peaks.csv
python tools/country/room_pads.py
The audit is a screen, not a verdict. A moved interior, hillside vault or
raised walkway must be checked in the streamed world before changing the land.
"""
import argparse
from collections import defaultdict
import csv
import struct
import sys

import numpy as np

from floor_grade import foundations
from maiqiu_field import LAND, block, grades, interpolate

OUTPUT = "rooms/room_pads"
CHECKED = {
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

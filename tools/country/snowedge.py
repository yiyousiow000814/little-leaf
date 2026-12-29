"""Compare the southern pass base snow band on the loaded terrain at one-metre intervals.

Run from the project root. This measures thaw_cover before drift, cliff and
biome blending, not a pixel-colour threshold. Keeps the tightest full crossing
if a north-south section descends into several valleys.
"""
import csv
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates

import places


def terrain(x, z):
    root = Path("game/terrain")
    with (root / "atlas/full.bin").open("rb") as fp:
        dem = places.read(fp).reshape(2934, 4668)
    xx, zz = np.broadcast_arrays(x, z)
    ground = map_coordinates(dem, [(zz-3.)/6., (xx-3.)/6.], order=1)
    # As in world.gd height_at(), bilinear DEM plus one-metre local corrections.
    layers = ("rooms/soil", "rooms/thresholds", "rooms/crossing56", "outland/grade",
              "terraces/soil", "rooms/sill_grade", "places/station_grade")
    for i in np.unique((x-3)//768):
        for j in np.unique((z-3)//768):
            name = f"{i}_{j}.bin"
            path = root / "atlas" / name
            if not path.exists():
                continue
            with path.open("rb") as fp:
                lift = places.read(fp).copy()
            for layer in layers:
                with (root / (layer + ".bin")).open("rb") as f:
                    while key := f.read(16):
                        n = int.from_bytes(f.read(4), "little")
                        if key.rstrip(b"\0").decode() != name:
                            f.seek(8*n, 1)
                            continue
                        vals = np.frombuffer(f.read(n*8), "<u4,<f4")
                        lift[vals["f0"]] = vals["f1"]
            u, v = x[:, 0]-3-i*768, z[0]-3-j*768
            a, b = (u >= 0) & (u < 768), (v >= 0) & (v < 768)
            ground[np.ix_(a,b)] += lift.reshape(769,769)[np.ix_(v[b],u[a])].T
    return ground


def smooth(a, b, h):
    t = np.clip((h-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def covers(x, z):
    # Mirror snowline.gdshaderinc, using the same heights for both cases.
    h = terrain(x, z) + np.clip((3820.-z)*.052, -20., 25.)
    before = smooth(103., 242., h)
    west = (1.-smooth(72.,185.,abs(x-11082.)))*(1.-smooth(174.,332.,abs(z-3290.)))
    shoulder = 172.5 + .245*(3292.+np.clip((11082.-x)*1.15,-51.,131.)-z)
    h += .70*west*(shoulder-h)
    east = (1.-smooth(58.,156.,abs(x-11661.)))*(1.-smooth(115.,258.,abs(z-4025.)))
    h += .39*east*(172.5+.26*(4025.-z)-h)
    return before, smooth(103., 242., h)


def crossings(w, z, limit):
    last = np.maximum.accumulate(np.where(w >= 1.-limit, z, 0), axis=1)
    spans = np.where((w <= limit) & (last > 0), z-last, np.inf)
    width = spans.min(axis=1)
    end = z[0, spans.argmin(axis=1)]
    print("minimum", width.min(), "under 200", sum(width < 200), "incomplete", sum(~np.isfinite(width)))
    return [[int(e-m), int(e), int(m)] if np.isfinite(m) else [""]*3 for e, m in zip(end,width)]


def main():
    x, z = np.arange(10887,11818)[:, None], np.arange(2800,4481)[None,:]
    before, after = covers(x, z)
    assert np.array_equal(before[x[:,0]==11352], after[x[:,0]==11352])
    output = Path("docs/design/godot3d/homes/snowedge/profiles.csv")
    header = ["x"]
    rows = [[i] for i in x[:,0]]
    for limit in [.05,.10]:
        for tag, values in [("before", before), ("after", after)]:
            label = f"{tag}_{int(100*(1-limit))}"
            header.extend(label+"_"+k for k in ("north_z", "south_z", "m"))
            print(label, end=" ")
            for row,crossing in zip(rows, crossings(values,z,limit)):
                if tag == "after":
                    assert crossing[2] == "" and limit == .05 or crossing[2] >= 200
                row.extend(crossing)
    with output.open("w", newline="", encoding="utf8") as f:
        writer = csv.writer(f,lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


if __name__ == "__main__":
    main()

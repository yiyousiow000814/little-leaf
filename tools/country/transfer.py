"""Report or export the connected world's grade deltas, without altering #740.

Run from the repository root with Python and numpy. --bounds uses inclusive
east/south metre coordinates. On the 6 m source lattice only, the original
and revised ground are both in metres. 1 m samples are render detail.
"""
import argparse
import csv
import json
import struct
import zlib
from pathlib import Path

import numpy as np

ROOT = Path("game/terrain/atlas")


def read(fp):
    n, k = struct.unpack("<II", fp.read(8))
    raw = zlib.decompress(fp.read(k))
    if len(raw) != n:
        raise ValueError(fp.name)
    return np.frombuffer(raw, dtype="<f4")


def terrain():
    with (ROOT/"full.bin").open("rb") as fp:
        source = read(fp).reshape(2934, 4668)
    for name in json.loads((ROOT/"manifest.json").read_bytes())["pages"]:
        i, j = map(int, Path(name).stem.split("_"))
        x, y = 3+768*i, 3+768*j
        with (ROOT/name).open("rb") as fp:
            delta = read(fp).reshape(769, 769)
        # Shared edges belong to the next page. Only offer source centres.
        tile = source[j*128:(j+1)*128, i*128:(i+1)*128]
        d = delta[0:768:6, 0:768:6][:tile.shape[0], :tile.shape[1]]
        v, u = np.nonzero(d)
        if len(u):
            yield name, u*6+x, v*6+y, tile[v, u].astype(float), d[v, u].astype(float)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bounds", nargs=4, type=float, metavar=("WEST","NORTH","EAST","SOUTH"))
    parser.add_argument("--thresholds", action="store_true",
                        help="Changes at source centres within 6 m of recorded entrances, excluding oldcity")
    parser.add_argument("--minimum", type=float, default=0., help="Minimum absolute change in metres")
    parser.add_argument("--summary", action="store_true")
    parser.add_argument("csv", type=Path)
    args = parser.parse_args()
    if args.thresholds:
        from scipy.spatial import cKDTree
        homes = Path("docs/design/godot3d/homes")
        doors = []
        for name in ["rooms/coordinates.csv","cape/levels.csv"]:
            with (homes/name).open(encoding="utf-8-sig") as f:
                for t in csv.DictReader(f):
                    if t.get("场景")=="oldcity":
                        continue
                    doors.append((float(t.get("X") or t["东"]),float(t.get("Y") or t["南"])))
        nearest = cKDTree(doors)
        old = json.loads(Path("game/town/oldcity/earth.json").read_bytes())
        a,b = old["origin"]
        width,height = old["size"]
    total = 0
    with args.csv.open("w", encoding="utf-8-sig", newline="") as fp:
        out = csv.writer(fp, lineterminator="\n")
        if args.summary:
            out.writerow(["page","minX","minY","maxX","maxY","changed","min_delta_m","max_delta_m","peakX","peakY"])
        else:
            out.writerow(["page","mapX","mapY","base_m","preview_m","delta_m"])
        for page, x, y, base, diff in terrain():
            if args.minimum:
                sel = abs(diff).round(2)>=args.minimum
                x,y,base,diff = (v[sel] for v in (x,y,base,diff))
            if args.thresholds:
                sel = nearest.query(np.c_[x,y])[0]<=6
                sel &= ~((x>=a)&(x<=a+width)&(y>=b)&(y<=b+height))
                x,y,base,diff = (v[sel] for v in (x,y,base,diff))
            if args.bounds:
                a,b,c,d = args.bounds
                sel = (x>=a)&(x<=c)&(y>=b)&(y<=d)
                x,y,base,diff = (v[sel] for v in (x,y,base,diff))
            if len(x)==0:
                continue
            total += len(x)
            if args.summary:
                k = int(np.argmax(abs(diff)))
                out.writerow([page,x.min(),y.min(),x.max(),y.max(),len(x),
                              round(diff.min(),2),round(diff.max(),2),x[k],y[k]])
            else:
                out.writerows(zip([page]*len(x),x,y,base.round(2),(base+diff).round(2),diff.round(2)))
    print(total, "nonzero terrain offsets on original centres")


if __name__ == "__main__":
    main()

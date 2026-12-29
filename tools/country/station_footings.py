"""Keep platform ramp embankments below the metre-grid triangles touching
station waiting rooms. Run after outland_ground.py. Only existing grade
samples owned by the station approach are lowered, never the world DEM.
"""
import json
import sys
import struct
from pathlib import Path

import shapely as sh
import numpy as np
from scipy.ndimage import map_coordinates

from places import ROOT, read

STATIONS = (1930, 1932, 1934, 1936, 1938, 1940, 1942, 1950, 1960, 1964, 35)


def apply(write=False, stations=STATIONS):
    base = ROOT / "terrain"
    path = base / "outland/grade.bin"
    anchors = json.loads((base / "outland/index.json").read_bytes())["anchors"]
    changes = bytearray(path.read_bytes())
    pages = {}
    offset = 0
    while offset < len(changes):
        name, count = struct.unpack_from("<16sI", changes, offset)
        offset += 20
        pages[name.rstrip(b"\0").decode()] = np.frombuffer(changes, "<u4,<f4", count, offset)
        offset += 8*count
    with (base / "atlas/full.bin").open("rb") as f:
        dem = read(f).reshape(2934,4668)
    for station in stations:
        x,h,z,_,_,angle = anchors[str(station)][:6]
        c,s = np.cos(angle),np.sin(angle)
        i,j = int((x-3)//768),int((z-3)//768)
        page = f"{i}_{j}.bin"
        table = pages[page]
        xx = 3+768*i+table["f0"]%769
        zz = 3+768*j+table["f0"]//769
        u = (xx-x)*c+(zz-z)*s
        d = (xx-x)*s-(zz-z)*c
        if station in (1932, 1950):
            # On raised platforms the stairwell sits in a retaining wall.
            # Do not grow a second grass bank up through the paving. Only
            # adjust grade samples, never the track reservation or road.
            mask = (d >= 8.1) & (d <= 17.3) & (abs(u) <= 37.5)
            ix = np.flatnonzero(mask)
            raw = map_coordinates(dem, ((zz[ix]-3)/6,(xx[ix]-3)/6),order=1)
            old = raw + table["f1"][ix]
            # Ease the cut into the verge. Keep the entire well clear
            # through the support triangle beyond either edge.
            t = np.minimum((d[ix]-8.1)/2, (37.5-abs(u[ix]))/1.9).clip(0.,1.)
            t = t*t*(3.-2.*t)
            ceiling = h - .16 + (1.-t)*3.2
            lower = old > ceiling + .0001
            table["f1"][ix[lower]] = ceiling[lower] - raw[lower]
            print("retaining wall",station,lower.sum())
        near = (d>=8.) & (d<=12.75) & (abs(u)<=10.25)
        cells = np.flatnonzero(near)
        elevations = map_coordinates(dem, ((zz[cells]-3)/6,(xx[cells]-3)/6),order=1)
        top = elevations + table["f1"][cells] - h
        # Six triangles meeting a corner, with exactly the same diagonal
        # as the renderer and the physics height probe. The union is a
        # hexagon. Test the actual occupied floor rather than compensating
        # steep terrain across the entire apron.
        ring = np.array([[1.,0.],[0.,1.],[-1.,1.],[-1.,0.],[0.,-1.],[1.,-1.]])
        faces = sh.polygons(np.column_stack((u[cells],d[cells]))[:,None,:]
                            + ring @ np.array([[c,s],[s,-c]]))
        # Small stations share the #740 cross plan with 25 cm walls.
        # Station 35 has one extra metre on each side of the main hall.
        half = 8.75 if station == 35 else 7.75
        floor = sh.union(sh.box(-half,.25,half,9.75),
                         sh.box(-3.75,-1.25,3.75,11.25))
        hall = sh.intersects(faces, sh.buffer(floor,.025))
        target = (top > -.06) & hall
        print(station, len(cells), top[hall].max(initial=-99), target.sum())
        for k in np.flatnonzero(target):
            r=cells[k]
            print("  ",int(xx[r]),int(zz[r]),round(u[r],2),round(d[r],2),round(float(top[k]),3))
            table["f1"][r] = h - .072 - elevations[k]
        assert np.all(elevations[hall] + table["f1"][cells[hall]] < h - .058)
    if write and changes != path.read_bytes():
        path.with_suffix(".tmp").write_bytes(changes)
        path.with_suffix(".tmp").replace(path)

if __name__ == "__main__":
    apply("--write" in sys.argv)

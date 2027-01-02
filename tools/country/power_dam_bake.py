"""Rebuild the dam's compact, faceted walking surfaces and absolute grade.

Run from the repository root with Python 3, numpy, Godot 4.6:
python -B tools/country/power_dam_bake.py path/to/godot
The geometry comes straight from #740 00668b41. The fixed offsets into dress
are the two top triangles of each 44-triangle dressed stone, never its bevels.
"""
import json
import math
import struct
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
AREA = ROOT / "game/terrain/power/dam"


def save(file, value):
    (AREA / file).write_text(json.dumps(value, separators=(",", ":")) + "\n", encoding="utf8", newline="\n")


def grade():
    g = json.loads((AREA / "ground.json").read_bytes())
    arr = np.fromfile(AREA / "height.f32", "<f4").reshape(g["h"], g["w"])
    with (AREA.parent.parent / "atlas/full.bin").open("rb") as f:
        raw, length = struct.unpack("<II", f.read(8))
        dem = np.frombuffer(zlib.decompress(f.read(length)), "<f4").reshape(2934, 4668)
        assert raw == dem.nbytes
    data = bytearray()
    for row, col in zip(*np.nonzero(np.isfinite(arr))):
        x = int(col) + g["x0"]
        z = int(row) + g["y0"]
        i, u = divmod(x - 3, 6)
        j, v = divmod(z - 3, 6)
        tiles = dem[j:j+2, i:i+2].astype(float)
        y = np.array([6-v, v]) @ tiles @ np.array([6-u, u]) / 36
        assert 0 <= x-8451 <= 768 and 0 <= z-3843 <= 768
        data.extend(struct.pack("<If", (z-3843)*769+x-8451, float(arr[row, col])-y))
    (AREA / "grade.bin").write_bytes(data)
    print("absolute grades", len(data)//8)


def centerline(mesh):
    # The three adjacent rows are welded. The centre has six incidents.
    xyz, counts = np.unique(mesh.reshape(-1, 3), axis=0, return_counts=True)
    return xyz[counts == 6].astype(float)


def water(line):
    # The capture script refers to an unshipped survey helper water.json.
    # Recover its (arc length, signed offset) from the deck. Only the
    # immediate spillway is cut out of the old lake, keeping the far shore.
    start = line[:-1, [0, 2]]
    edges = np.diff(line[:, [0, 2]], axis=0)
    lens = np.linalg.norm(edges, axis=1)
    axis = edges / lens[:, None]
    station = np.r_[0., np.cumsum(lens)[:-1]]
    cells = []
    for r in range(727, 742):
        for k in range(1504, 1528):
            d = np.array([6*k+3, 6*r+3]) - start
            t = np.clip((d*axis).sum(1), 0., lens)
            m = np.argmin(np.linalg.norm(d - axis*t[:, None], axis=1))
            s = station[m]+t[m]
            n = axis[m, 0]*d[m, 1]-axis[m, 1]*d[m, 0]
            if s < 48 or s > 204:
                continue
            if s < 150 and -9 < n < 60 and 6*r+3 < 4446:
                cells.append([k, r, 0, 66.6 if n < 0 else 56.])
            elif -22 <= n <= -9 and s > 58:
                cells.append([k, r, 1, 66.6])
    save("water_grid.json", cells)
    print("water samples",len(cells))


def bake(folder):
    def faces(k):
        return np.fromfile(folder / (k+".raw"), "<f4").reshape(-1, 3, 3)
    p = faces("pave")
    d = faces("dress")
    assert len(p) == 1260 and len(d) == 50456
    line = np.vstack([p[740,1], centerline(p[740:1140]), p[0,1], centerline(p[:740]), p[739,0]])
    water(line)
    walls = []

    def wall(a, b, width=.31, height=1.10):
        center = (a+b)/2
        x, _, z = b-a
        walls.append(np.round([center[0],center[1]+.43,center[2],
                      math.hypot(x,z)+.07,height,width,-math.atan2(z,x)],5).tolist())

    # Each pair of successive parapet blocks makes a single box. Keep
    # the surveyed breaks at the lake path, the tower and the power house.
    stone = faces("stone").astype(float)
    for start, count in [(6812,30),(8656,9),(9180,73)]:
        for i in range(start,start+60*count,60):
            a=(stone[i,0]+stone[i,2])/2
            b=(stone[i+3,0]+stone[i+3,1])/2
            a[1]-=.86
            b[1]-=.86
            wall(a,b)
    for start, end, width in [(0,100,3.2),(100,len(line)-1,2.47)]:
        for i in range(start,end,2):
            a, b = line[i], line[min(i+2,end)]
            dx, _, dz = b-a
            shift = np.array([-dz,0.,dx])*width/math.hypot(dx,dz)
            if 9059.2 < (a[0]+b[0])/2 < 9062.3:
                continue
            wall(a+shift,b+shift)
    for x in [-.97,.97]:
        for i in range(10):
            a=45704+6*44*i
            wall(d[a:a+2].astype(float).mean((0,1))+[x,0,0],
                 d[a+264:a+266].astype(float).mean((0,1))+[x,0,0],.17,1.9)
    for i in range(12):
        def ring(j):
            t = j * math.pi/6
            return np.array([9063.50+2.70*math.cos(t),68.2,4382.70+2.70*math.sin(t)])
        wall(ring(i),ring(i+1),.24,5.)
    save("walls.json", walls)
    west = np.arange(10856,15037,44)
    east = np.r_[np.arange(45704,48345,44), np.arange(49972,50413,44)]
    treads=[]
    # The final two 14 cm raised coping stones bridge the short side of
    # the landing to the upper deck.
    for part in [west, east, np.array([16928,16972])]:
        tops=d[(part[:,None]+[0,1]).reshape(-1)].copy()
        assert np.ptp(tops[:,:,1],axis=1).max()<.002
        # Stone bevels, unlike the decorative mesh, need no physical cracks.
        for pair in tops.reshape(-1,6,3):
            mid=pair.mean(0)
            pair[:,[0,2]] += (pair[:,[0,2]]-mid[[0,2]])*(.045 if len(part)>2 else .19)
        treads.append(tops)
    # Overlap the meadow edge by 2 cm. The first survey knot is exactly on
    # the open boundary of the source triangles.
    path = faces("path")
    path[:,:,0][np.abs(path[:,:,1]-64.03)<.0005] -= .02
    # The absolute survey leaves a half-metre drop at each road end.
    # Cap the last three metres in matching paving, without moving any DEM
    # points. Use the actual edges including the adjacent stair landing.
    aprons = []
    connectors = []
    for first, last, extension, end_y, probes in [
            (p[740,2],p[742,1],1.58,58.395,[line[0],d[west[0]:west[0]+2].mean((0,1))]),
            (p[739,1],p[737,0],0.,66.116,[line[-1]])]:
        along=(last-first).astype(float)
        along/=np.linalg.norm(along)
        out=np.array([-along[2],0,along[0]])
        a=first.astype(float)
        b=last+along*extension
        step=out*3.2+[0,end_y-a[1],0]
        aprons.append([a.tolist(),b.tolist(),(b+step).tolist(),(a+step).tolist()])
        a=a-.03*out
        for origin in probes:
            end=origin+out*(3.13-(origin-a)@out)
            end[1]=end_y
            connectors.append([origin.tolist(),end.tolist()])
    save("aprons.json",aprons)
    save("joins.json",connectors)
    extra=np.array(aprons)
    extra[:,:2]+=(extra[:,:2]-extra[:,[3,2]])*.01
    links=extra[:,[0,1,2,0,2,3]].reshape(-1,3,3)
    foot = np.concatenate([p,path,*treads,links,d[45132:45222][[0,1,44,45,88,89]]])
    foot.astype("<f4").tofile(AREA/"treads.bin")
    lamps=faces("glow").reshape(-1,44,3,3)
    points=(lamps.min((1,2)).astype(float)+lamps.max((1,2)))/2
    # Put light centres just over the edge of the recess, facing the walk.
    for i,point in enumerate(points):
        aim=line[np.argmin(np.linalg.norm(line[:,[0,2]]-point[[0,2]],axis=1))]-point
        aim[1]=0.
        point+=aim/np.linalg.norm(aim)*.32
    save("lamps.json",points.round(4).tolist())
    save("walks.json",[route.round(4).tolist() for route in [line,(d[west]+d[west+1]).astype(float).mean(1)/2,(d[east]+d[east+1]).astype(float).mean(1)/2]])
    print("walk triangles",len(foot),"wall boxes",len(walls),"lenses",len(points))


if __name__ == "__main__":
    grade()
    with tempfile.TemporaryDirectory() as work:
        subprocess.run([sys.argv[1],"--headless","--path",str(ROOT/"game"),"--script",
                       str(Path(__file__).with_name("power_dam_faces.gd")),"--",work],check=True)
        bake(Path(work))

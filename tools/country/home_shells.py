"""Independent static shell coverage. A top hit may be a canopy, never a visual sign-off."""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import shapely as sh

import doorway_walk as dw
from home_screen import catalog, read, write, num


def trace(queries, blocks):
    tree = sh.STRtree(sh.points(queries))
    best = np.full(len(queries), -np.inf)
    for label, blob in blocks:
        if label != "shell":
            continue
        faces = np.frombuffer(blob, "<f4").reshape(-1, 3, 3)
        for start in range(0, len(faces), 40000):
            v = faces[start:start+40000]
            a, b, c = v.transpose(1, 0, 2)
            u, w = b-a, c-a
            tri = v[np.abs(u[:, 0]*w[:, 2]-u[:, 2]*w[:, 0]) > .01]
            if not len(tri):
                continue
            lo, hi = tri.min(1), tri.max(1)
            i, j = tree.query(sh.box(lo[:, 0], lo[:, 2], hi[:, 0], hi[:, 2]))
            if not len(i):
                continue
            a, b, c = tri[i].astype(float).transpose(1, 0, 2)
            u, w = b-a, c-a
            x, z = (queries[j] - a[:, [0, 2]]).T
            det = u[:, 0]*w[:, 2]-u[:, 2]*w[:, 0]
            s = (x*w[:, 2]-z*w[:, 0])/det
            t = (z*u[:, 0]-x*u[:, 2])/det
            y = a[:, 1] + s*u[:, 1] + t*w[:, 1]
            inside = (s >= -1e-5) & (t >= -1e-5) & (s+t <= 1.00001)
            np.maximum.at(best, j[inside], y[inside])
    return best


def run(folder):
    data = read(folder/"catalog.json")
    axes = read(folder/"axes.json")
    raw = catalog(folder)
    by_area = defaultdict(list)
    match = defaultdict(Counter)
    for k, (a, f) in raw.items():
        if data[k][3]:
            continue
        by_area[a].append(k)
        for row in axes.get(k, []):
            match[a][row[0]] += 1
    maps = {s:read(dw.GAME/"terrain"/s/"index.json")["streams"] for s in ("cape","outland")}
    pearls = {str(r["map_id"]):r for r in read(dw.GAME/"shell/pearl.json")["buildings"] if r["id"]>0}
    with (dw.PLACES/"index.bin").open("rb") as f:
        paths, regions = json.loads(dw.packet(f))
    results = []
    with (dw.PLACES/"atlas.bin").open("rb") as atlas:
        for a, keys in sorted(by_area.items(), key=lambda q:len(q[1])):
            levels = {str(r[0]):r for r in read(folder/a/"房子高度.json")["房子"]}
            samples = {}
            for k in keys:
                if k in pearls:
                    row = pearls[k]
                    results.append([k,a,"贝壳记录","","",row["height"],levels[k][4]])
                    continue
                geo = sh.make_valid(sh.geometry.shape(raw[k][1]["geometry"]))
                p = geo.representative_point()
                pts = [[p.x,p.y]]
                for part in raw[k][1]["properties"]["parts"]:
                    x,z = part["x"],part["y"]
                    for u,v in [(0,0),(.6,0),(-.6,0),(0,.6),(0,-.6)]:
                        if geo.covers(sh.Point(x+u,z+v)):
                            pts.append([x+u,z+v])
                # Courtyard houses can have an open centre. Also trace
                # the ring inside their exterior walls before flagging a miss.
                inset = geo.buffer(-.42)
                if not inset.is_empty:
                    for piece in sh.get_parts(inset):
                        if piece.geom_type=="Polygon":
                            pts.extend([list(piece.exterior.interpolate(j/16, normalized=True).coords[0])
                                        for j in range(16)])
                samples[k] = pts
            if not samples:
                continue
            if match[a]:
                slug = match[a].most_common(1)[0][0]
                _, patches = dw.entrances(slug)
                region = list(regions[slug])
                region[4] = [cell for cell in region[4] if cell[6]==0]
                blocks = dw.sources(slug, paths, atlas, {slug:region}, patches)
                heights = trace(np.array([p for pts in samples.values() for p in pts]), blocks)
                if patches:
                    patches[0].close()
                cursor = 0
            for k,pts in samples.items():
                floor, target = levels[k][1], levels[k][4]
                if match[a]:
                    ys = heights[cursor:cursor+len(pts)]-floor
                    cursor += len(pts)
                    found = ys[ys>1.5]
                    if len(found):
                        results.append([k,a,slug,len(pts),len(found),num(max(found)),target])
                        continue
                bank = next((name for name in maps if k in maps[name]), None)
                if bank:
                    bounds = maps[bank][k][2]
                    results.append([k,a,bank+"包围盒","","",num(bounds[4]-floor),target])
                else:
                    results.append([k,a,"未确定",len(pts) if match[a] else "",0,"",target])
            print(a,len(results),flush=True)
    assert len(results)==sum(not v[3] for v in data.values())
    write(folder/"shells.csv","编号 地区 来源 取样数 高于地板1.5米 样点最高或包围盒 屋顶设计高",results)


if __name__=="__main__":
    run(Path(sys.argv[1]))

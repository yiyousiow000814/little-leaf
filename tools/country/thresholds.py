"""Cut only soil poking through graded entry aprons. Run after floor_grade.py.
python tools/country/thresholds.py
The input list stores the original street failures, not the passing recheck.
"""
from collections import defaultdict
import csv
import json
from pathlib import Path
import struct

import numpy as np
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree

from floor_grade import foundations
from transfer import read


ROOT = Path("game/terrain")
REPORTS = Path("docs/design/godot3d/homes/walk")
ROWS = Path(__file__).with_name("street_sills.json")


def floors(doors):
    """Guard neighbouring buildings, even on tightly packed city blocks."""
    tree = cKDTree([(x, z) for _, _, x, y, z, *_ in doors])
    nearby = defaultdict(list)
    for slug in sorted({r[0] for r in doors}):
        path = Path("game/town/interior_data") / (slug + ".bin")
        for other, x, z, _, a, b, w, h in foundations(path):
            for i in tree.query_ball_point((x,z), w+h+5.):
                if (slug, other) != tuple(doors[i][:2]):
                    nearby[i].append((x,z,a,b,w,h))
    return nearby


def sites(row, neighbours):
    """One-metre texels, in the same doorway frame as the pavement."""
    _, _, cx, y, cz, a, b = row
    x, z = np.mgrid[round(cx)-5:round(cx)+6,round(cz)-5:round(cz)+6]
    u = (x-cx)*a + (z-cz)*b
    v = (x-cx)*b - (z-cz)*a
    d = np.hypot(np.maximum(0.,abs(u)-1.15), np.maximum(0.,abs(v+.5)-1.5))
    valid = d < 1.5
    for x0,z0,s,t,w,h in neighbours:
        u = abs((x-x0)*s + (z-z0)*t)
        v = abs((x-x0)*t - (z-z0)*s)
        valid &= (u>w+.4) | (v>h+.4)
    return zip(x[valid].tolist(), z[valid].tolist(), d[valid].tolist())


def soil():
    result = {}
    with (ROOT/"rooms/soil.bin").open("rb") as fp:
        while name := fp.read(16):
            count = struct.unpack("<I",fp.read(4))[0]
            result[name.rstrip(b"\0").decode()] = list(struct.iter_unpack("<If",fp.read(count*8)))
    return result


def write_csv(name, cols, rows):
    REPORTS.mkdir(parents=True, exist_ok=True)
    with (REPORTS/name).open("w",newline="",encoding="utf-8-sig") as fp:
        w = csv.writer(fp,lineterminator="\n")
        w.writerow(cols)
        w.writerows(rows)


def bake():
    doors = json.loads(ROWS.read_bytes())
    risk = json.loads(ROWS.with_name('street_risk.json').read_bytes())
    guards = floors(doors)
    samples = defaultdict(list)
    pages = defaultdict(set)
    for i,row in enumerate(doors):
        for x,z,d in sites(row,guards[i]):
            samples[i].append((x,z,d))
            # Both tiles hold the shared texel on a 768 m boundary.
            for a in {(x-3)//768,(x-4)//768}:
                for b in {(z-3)//768,(z-4)//768}:
                    pages[a,b].add((x,z))

    with (ROOT/"atlas/full.bin").open("rb") as fp:
        base = read(fp).reshape(2934,4668)
    patch = soil()
    heights = {}
    offsets = {}
    for (i,j),points in sorted(pages.items()):
        name = f"{i}_{j}.bin"
        with (ROOT/"atlas"/name).open("rb") as fp:
            lift = read(fp).copy()
        for pos,val in patch.get(name,[]):
            lift[pos] = val
        x,z = np.asarray(sorted(points)).T
        ground = map_coordinates(base,[(z-3)/6,(x-3)/6],order=1)
        for key,h in zip(sorted(points),ground):
            pos = (key[1]-3-j*768)*769 + key[0]-3-i*768
            old = float(lift[pos])+float(h)
            assert abs(old-heights.setdefault(key,old)) < .001
            offsets[key] = float(h)

    changed = {}
    summary = []
    for i,(slug,house,x,y,z,*_) in enumerate(doors):
        cap = y-.08
        above = max((heights[u,v]-cap for u,v,d in samples[i] if d==0.),default=0.)
        n = 0
        drop, slope, _ = risk.get(f"{slug}_{house}", [0.,0.,0.])
        # Match the street adjustment exactly. Leave grade disputes and
        # untouched pavement alone, even if the old ground is too high.
        state = "no_pavement" if not drop else "deferred" if drop>.60 or slope>24. else "clear"
        if state == "clear" and above>.0001:
            for u,v,d in samples[i]:
                old = heights[u,v]
                if not cap<old<y+3.8:
                    continue
                f = 1.-d/1.5
                target = old + f*f*(3.-2.*f)*(cap-old)
                if old-target<.0001:
                    continue
                if (u,v) not in changed or changed[u,v][0]>target:
                    changed[u,v] = (target,i)
                n += 1
        summary.append([slug,house,round(x,4),round(z,4),round(y,4),round(above,4),drop,slope,"graded" if n else state,n])
    records = []
    for (x,z),(y,i) in sorted(changed.items()):
        records.append([*doors[i][:2],x,z,round(heights[x,z],4),round(y,4)])
    write_csv("thresholds.csv",["district","house","mapX","mapY","before_m","after_m"],records)
    write_csv("street_soil.csv",["district","house","mapX","mapY","sill_m","core_above_target_m","max_paving_drop_m","new_slope_deg","status","candidate_samples"],summary)

    target = ROOT/"rooms/thresholds.bin"
    tmp = target.with_suffix(".tmp")
    with tmp.open("wb") as fp:
        for (i,j),points in sorted(pages.items()):
            affected = sorted(points.intersection(changed))
            if not affected:
                continue
            fp.write(struct.pack("<16sI",f"{i}_{j}.bin".encode(),len(affected)))
            for x,z in affected:
                pos = (z-3-j*768)*769 + x-3-i*768
                fp.write(struct.pack("<If",pos,changed[x,z][0]-offsets[x,z]))
    tmp.replace(target)
    print(len(doors),"doors",sum(s[-1]>0 for s in summary),"graded",len(records),"samples")


if __name__ == "__main__":
    bake()

"""Build entrance treads from the baseline round-trip probe (metres).
Use the measured discontinuity, leaving gates and elevations in their original
places. Do not bridge unknown large drops, upper entrances or enclosed voids.
"""
import csv
import json
import math
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]


def fit(row):
    if len(row)<14:
        return
    slug,key,state,x,y,z,rx,rz,width,lateral,d,before,after,source=row[:14]
    if slug=='cape' or (slug,key)==('qiaotou','2012'):
        return
    # A riser taller than the capsule's toe clearance is reported as a
    # wall rather than a drop. Only use this inference very near a door.
    if state=='in_blocked' and abs(d)<.34 and 'shell' in source and .308<y-before<.76:
        d=min(-.12,d-.035)
        low,high=before,y-.004
        towards=-1
    elif state in ('out_grade','in_grade') and -.95<=d<=.16:
        outside,inside=(after,before) if state=='out_grade' else (before,after)
        if min(abs(outside-y),abs(inside-y))>.17:
            return
        low,high=sorted([outside,inside])
        towards=-1 if outside<inside else 1
        if towards==1 and (d<-.38 or high-low>.46):
            return
    else:
        return
    h=high-low
    if not .295<h<.76:
        return
    steps=max(1,math.ceil(h/.21)-1)
    if abs(d)+steps*.32>1.31:
        return
    w=max(.68,min(width-.08,1.52))
    # Radial basis measured at the actual opening. Extend each riser
    # slightly into the one above it to avoid a daylight seam.
    return [key,round(x,4),round(z,4),round(math.atan2(rz,rx),7),
            round(d,3),towards,round(w,3),round(low,4),round(high,4),steps]


def build(root):
    regions={}
    report=[]
    for file in sorted(root.glob('*.rows')):
        for line in file.read_text().splitlines():
            row=json.loads(line)
            stair=fit(row)
            if stair:
                regions.setdefault(row[0],[]).append(stair)
                report.append([row[0],*stair])
    if not report:
        raise ValueError('Missing baseline doorway walk data')
    dst=BASE/'docs/design/godot3d/homes/doorway'
    dst.mkdir(parents=True,exist_ok=True)
    with (dst/'first_steps.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow('district house x z heading_rad threshold_m lower_side width_m low_m high_m treads'.split())
        w.writerows(report)
    (BASE/'game/terrain/places/stoops.json').write_text(json.dumps(regions,separators=(',',':')),encoding='utf8')
    print(len(report),len(regions))


if __name__=='__main__':
    build(Path(sys.argv[1]))

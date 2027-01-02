"""Check the square-well landings against the original render and collision rows.
Run at repo root with NumPy and Shapely 2. Use --write to refresh slot indices.
"""
import csv
import json
import sys
from functools import cache
from pathlib import Path

import numpy as np
import shapely as sh
from indoor_stairs import decode, slices
from through_walk import Pack

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT/'docs/design/godot3d/homes/round18/spiral'
PLAN = ROOT/'game/terrain/rooms/spiral_landing.json'


@cache
def bank(name):
    src = Pack('town/'+name+'.bin')
    if isinstance(src.index, list):
        src.index = {r[0]: r for r in src.index}
    return src


def corners(row):
    c = row[[3,11]]
    return [c, c+row[[0,8]], c-row[[2,10]]]


def tread(q, indices):
    pts = []
    for i in indices:
        for v in corners(q[i]):
            if all(np.linalg.norm(w-v) > .0001 for w in pts):
                pts.append(v)
    assert len(pts) == 4
    return sorted(pts, key=lambda v: (round(float(v[0]), 5), -v[1]))


def overlap(extension, raw, counts, level):
    # Ignore internal divider faces. Only a coplanar outer face has a chance
    # to double-draw the extended wood on the visible walkable top.
    parts = []
    boxes, posts, wedges = counts[:3]
    for i in np.flatnonzero(abs(raw[:,7]+raw[:,5]*.5-level)<.0001):
        r = raw[i]
        if i < boxes:
            parts.append(sh.Polygon([r[[3,11]] + .5*(a*r[[0,8]]+b*r[[2,10]])
                                     for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]))
        elif boxes+posts <= i < boxes+posts+wedges:
            parts.append(sh.Polygon(corners(r)))
    return sum(sh.intersection(extension, s, grid_size=.00001).area for s in parts)


def patch(tris):
    parts = [sh.Polygon(t) for t in tris]
    assert all(p.area > .00001 and not p.exterior.is_ccw for p in parts)
    shape = sh.union_all(parts)
    assert abs(shape.area-sum(p.area for p in parts)) < 1e-7
    assert shape.geom_type == 'Polygon' and not shape.interiors
    return shape


def measure(slug, key, audit):
    local = bank('interior_data/'+slug)
    home = local.index[key]
    for other in ['stair_fixes','entry_rooms']:
        # Don't accidentally measure a superseded payload.
        if other=='entry_rooms' and slug!='star':
            continue
        old = bank(other).index.get(slug+'/'+key)
        assert not old or old[3:5] != [home[10],home[9]]
    q, keys, raw, counts = decode(local.payload(home[8:11]))
    thickness = .08 if slug=='star' else .17
    floors = q[(keys[:,0]==0) & (abs(q[:,5]-thickness)<.00001)]
    plans = []
    if slug=='star' and key in ('15189','15157'):
        f = raw[0]
        assert np.allclose(f[[0,5,7,10,11]], [1.75,.08,-.04,1.25,-.875])
        fill = sh.box(f[3]-.875,-3.25,f[3]+.875,-1.5)
        assert overlap(fill,raw,counts,0) < .00001
    for mode, idx in slices(q, keys):
        assert mode=='arc' and np.all(np.diff(keys[idx.flatten(),1])==1)
        head = float(q[idx[-1,0],7]+.035)
        base = float(q[idx[0,0],7]+.035)
        assert np.all(abs(q[idx,5]-.07)<1e-5) and np.all(q[idx,15]==0)
        toe, inner, _, other = tread(q,idx[0])
        left, right, _, tip = tread(q,idx[-1])
        x, z = toe
        assert abs(inner[0]-x)<.0001
        assert left[0]<right[0]<tip[0]<x and right[1]>left[1]>tip[1]
        top = floors[:,7]+floors[:,5]*.5
        # The narrow Star shops use a 14 mm reveal instead of 12 mm.
        reveal = floors[:,11]-floors[:,10]*.5-z
        at_lip = abs(reveal-.012)<.0001
        if slug=='star':
            at_lip |= abs(reveal-.014)<.0001
        rim, = floors[(abs(top-head)<.0001) & at_lip &
                      (floors[:,3]-floors[:,0]*.5<left[0]) & (floors[:,3]+floors[:,0]*.5>x-.001)]
        edge = round(float(rim[11]-rim[10]*.5),4)
        a, b = (left[0],edge), (inner[0],edge)
        shape = patch([(left,a,right),(right,a,b),(right,b,tip),(tip,b,inner)])
        over = overlap(shape,raw,counts,head)
        assert over < .00002, (slug,key,head,over)
        if slug=='star':
            bottom, = floors[(abs(top-base+.19)<.025) & at_lip &
                             (floors[:,3]-floors[:,0]*.5<x) & (floors[:,3]+floors[:,0]*.5>other[0])]
            assert abs(bottom[11]-bottom[10]*.5-edge)<.0001
            foot = patch([(toe,b,(other[0],edge)),(toe,(other[0],edge),other)])
            assert overlap(foot,raw,counts,base)<.00002
        audit.append([slug,key,len(plans)+2,round(head,4),round(float(edge-right[1]),5),
                      round(float(edge-left[1]),5),round(float(inner[0]-left[0]),5),
                      round(shape.area,6),round(over,8),int(slug=='star')])
        plans.append([int(keys[idx[0,0],1]),int(keys[idx[-1,0],1]),round(head,4),edge])
    return plans


def main():
    plans = {}
    audit = []
    with (DOC/'walk.csv').open(encoding='utf8') as f:
        for row in csv.DictReader(f):
            slug, key = row['area'],row['id']
            if not int(row['landings']):
                continue
            span = measure(slug,key,audit)
            assert len(span)==int(row['landings'])
            plans[slug+'/'+key] = span
    assert (len(plans),len(audit))==(276,495)
    # Later yard-gate access exposed additional examples of the same model.
    additions = []
    path = DOC.parents[1]/'round19/stairs/star_geometry.csv'
    with path.open(encoding='utf8') as stream:
        recorded = list(csv.DictReader(stream))
        for row in recorded:
            slug,key = row['area'],row['id']
            assert slug=='star'
            if slug+'/'+key in plans:continue
            span = measure(slug,key,additions)
            assert len(span)>=1
            plans[slug+'/'+key] = span
    assert additions==[[row["area"],row["id"],*map(float,list(row.values())[2:])] for row in recorded]
    # The second street candidate exposed a gap at the last arc.
    # Measure it separately to preserve the original batch manifest.
    plans['leaf/17579'] = measure('leaf','17579',additions)
    # These four old-city shops have the same quarter landing gap.
    # Keep each tread and the slab edge from its own baked floor.
    for key in ('2341','5424','5502','3343'):
        plans['oldcity/'+key] = measure('oldcity',key,additions)
    if '--write' in sys.argv:
        lines = ['  '+json.dumps(k)+': '+json.dumps(v,separators=(',',':')) for k,v in plans.items()]
        PLAN.write_bytes(('{\n'+',\n'.join(lines)+'\n}\n').encode())
    assert plans==json.loads(PLAN.read_bytes())
    with (DOC/'geometry.csv').open('w',encoding='utf8',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['area', 'id', 'floor', 'local_y_m', 'min_gap_m', 'max_gap_m', 'deck_contact_m', 'area_m2', 'top_overlap_m2', 'toe_closed'])
        writer.writerows(audit)
    audit.extend(additions)
    print('Verified',len(plans),'buildings,',len(audit),'landings,',sum(r[-1] for r in audit),'toes')


if __name__=='__main__':
    main()

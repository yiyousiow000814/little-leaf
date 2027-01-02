"""Check ground contact of every tree dwelling and doorstep in the #740 atlas."""
import csv
import json
from pathlib import Path
from collections import defaultdict
import struct
import zlib

import numpy as np
import shapely as sh
from scipy.ndimage import map_coordinates
from bough_mesh import source

ROOT = Path(__file__).resolve().parents[2]
TERRAIN = ROOT/'game/terrain'
REPORT = ROOT/'docs/design/godot3d/homes/tree_soil16'
PRIOR = ('rooms/soil','rooms/thresholds','rooms/crossing56','outland/grade',
         'terraces/soil','rooms/sill_grade','places/station_grade')


def block(path):
    with path.open('rb') as f:
        _, packed = struct.unpack('<II',f.read(8))
        return np.frombuffer(zlib.decompress(f.read(packed)), '<f4').copy()


def run():
    atlas = TERRAIN/'atlas'
    dem = block(atlas/'full.bin').reshape(2934,4668)
    pages = {}
    prior = defaultdict(list)
    for path in PRIOR:
        with (TERRAIN/(path+'.bin')).open('rb') as f:
            while page:=f.read(16):
                n, = struct.unpack('<I',f.read(4))
                prior[page.rstrip(b'\0').decode()].append(np.frombuffer(f.read(n*8),'u4,f4'))
    out = defaultdict(dict)
    rows, plots = [], []
    for group in ('住家','店','公共屋子'):
        for house in source('屋子/房子/'+group+'.json'):
            pos = house['位置']
            h = pos['一楼地板海拔']
            door = np.array(pos['门面正中'])
            axis = np.array([pos['往右'],pos['往屋里']])
            porch = house['外观']['门前']['边']
            hull = sh.union_all([sh.make_valid(sh.Polygon(np.array(ring)@axis+door))
                                 for ring in (house['外边'],porch)])
            low = np.floor(hull.bounds[:2]).astype(int)-7
            high = np.ceil(hull.bounds[2:]).astype(int)+8
            x,z = np.mgrid[low[0]:high[0],low[1]:high[1]]
            base = map_coordinates(dem, ((z-3)/6,(x-3)/6), order=1)
            ground = base.copy()
            names = []
            for i,j in np.unique((np.column_stack((x.ravel(),z.ravel()))-3)//768,axis=0):
                name = f'{i}_{j}.bin'
                if not (atlas/name).exists():continue
                if name not in pages:
                    heights = block(atlas/name)
                    for patch in prior[name]:
                        heights[patch['f0']]=patch['f1']
                    pages[name]=heights
                u,v = x-3-i*768,z-3-j*768
                mask = (u>=0)&(u<=768)&(v>=0)&(v<=768)
                ids = u+v*769
                ground[mask]=base[mask]+pages[name][ids[mask]]
                names.append((name,mask,ids))
            dist = sh.distance(sh.points(x,z),hull)
            # Every terrain triangle meeting a wall, floor, or apron has all
            # three corners within a single 1 m cell diagonal of the outline.
            cover = dist <= 1.42
            before = ground[cover].max()
            blend = np.clip((dist-1.42)/4.5,0,1)
            weight = 1-blend*blend*(3-2*blend)
            if before <= h-.145:
                weight.fill(0)
            target = ground - np.maximum(ground-(h-.145),0)*weight
            changed = target < ground
            if changed.any():
                assert names
                for name,mask,ids in names:
                    active = changed & mask
                    for key,delta in zip(ids[active],target[active]-base[active]):
                        out[name][key] = min(delta,out[name].get(key,np.inf))
            if before > h-1.5:
                for g in sh.get_parts(hull.buffer(.45,quad_segs=3)):
                    plots.append([house['编号'],h,sh.get_coordinates(g.exterior).round(4).tolist()])
            after = target[cover].max()
            assert after <= h-.144
            rows.append([house['编号'],*door,h,round(float(h-before),4),round(float(h-after),4),
                         changed.sum(),int(before>h-1.5)])
    assert len(rows)==176
    REPORT.mkdir(exist_ok=True,parents=True)
    with (REPORT/'clearance.csv').open('w',encoding='utf8',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow('house,x,z,floor,prior_min_gap_m,final_min_gap_m,soil_samples,grass_mask'.split(','))
        w.writerows(sorted(rows))
    with (TERRAIN/'elder/soil.bin').open('wb') as f:
        for name,values in sorted(out.items()):
            f.write(struct.pack('<16sI',name.encode(),len(values)))
            for k,v in sorted(values.items()):
                f.write(struct.pack('<If',k,v))
    (TERRAIN/'elder/plots.json').write_bytes(json.dumps(plots,separators=(',',':')).encode())
    print(len(rows),'checked,',len(plots),'grass masks,',sum(map(len,out.values())),'nodes')
    print('patched:',[r[0] for r in rows if r[6]])


if __name__=='__main__':
    run()

"""Bake rear terraces against the playable metric grid; run after the settlement atlas."""
import json
from collections import defaultdict
import struct
import subprocess
import zlib
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from scipy.ndimage import map_coordinates

import places

SOURCE = '47e367ad97e66cbc793d7cb38b920e47c4d664c0'
GAME = places.ROOT
OUT = GAME/'terrain/terraces'
REPORT = GAME.parent/'docs/design/godot3d/homes/terraces'
ATLAS = GAME/'terrain/atlas'
# For each ID, daylight-facing edge in metres relative to rear elevation.
# (left, right, depth of building return, outer limit at each end)
PROFILES = {
 11215: [(-8.85,-5.48,-1.94,1.14,1.67),(-5.48,5.48,0,2.00,3.39)],
 11216: [(-6.84,-5.28,.16,2.45,2.61),(-5.28,5.28,0,2.90,4.13)],
 11217: [(-9.06,-5.61,-2.20,-.35,.08),(-5.61,5.61,0,.31,1.72)],
 11218: [(-11.93,-6.07,-2.46,-.18,.18),(-6.07,6.07,0,.36,1.54)],
 11219: [(-6.67,-3.01,-3.50,-1.1,-.5),(-3.01,6.82,0,.14,.14)],
 2585: [(-5.95,5.95,0,2.12,2.12)],
 2301: [(-10.05,-3.61,0,.71,.71),(-3.61,6.58,0,3.30,2.25),(6.58,9.91,0,2.25,.18)],
 4620: [(-5.24,-.40,0,.19,1.14),(-.40,5.16,0,1.14,.18)],
 1969: [(-3.58,3.58,0,4.11,4.11)],
 8256: [(-5.77,5.77,0,3.74,3.74)],
 8219: [(-4.99,4.99,0,.73,.73)],
 3386: [(-4.03,2.59,0,.19,3.02)],
 5796: [(-5.63,5.63,0,4.16,2.16)],
 11495: [(-4.80,-1.66,-3.,3.74,3.50),(-1.66,4.8,0,3.50,3.00)]
}
targets={'渡口村':[11215,11216,11217,11218,11219],'雪山村庄':[2585,2301,4620,1969],'云端城市':[8256,8219],'旧城区':[3386],'沙漠绿洲':[5796],'西湾村':[11495]}
stages={'渡口村':'wheat/dukou','雪山村庄':'town/snow','云端城市':'town/cloud','旧城区':'town/oldcity','沙漠绿洲':'town/oasis','西湾村':'town/westbay'}
dirs={**{i:(-1,-.4) for i in range(11215,11220)},2585:(-1,0),2301:(-1,0),4620:(-1,.5),1969:(-1,0),8256:(0,1),8219:(-1,-1),3386:(1,0),5796:(-1,0),11495:(0,-1)}

def get(name, path):
    ref = f'{SOURCE}:docs/design/world/codex/{name}/地图/{path}'
    return json.loads(subprocess.check_output(['git', 'show', ref],cwd=GAME.parent))


def geometry(feature):
    return sh.geometry.shape(feature['geometry'])


class Ground:
    """World tile origin (3,3). Windowed corrections are absolute offsets to the DEM."""

    def __init__(self):
        with (ATLAS/'full.bin').open('rb') as f:
            self.base = places.read(f).reshape(2934,4668)
        self.existing = defaultdict(dict)
        self.changes = defaultdict(dict)
        self.rows = {}
        for file in ['rooms/soil','rooms/thresholds','rooms/crossing56','outland/grade']:
            path = GAME/'terrain'/(file+'.bin')
            if path.exists():
                with path.open('rb') as fp:
                    while header := fp.read(16):
                        name = header.rstrip(b'\0').decode()
                        count, = struct.unpack('<I',fp.read(4))
                        self.existing[name].update(struct.iter_unpack('<If',fp.read(count*8)))

    @lru_cache(None)
    def lift(self, name):
        with (ATLAS/name).open('rb') as f:
            tile = places.read(f).copy()
        for idx,h in self.existing[name].items():
            tile[idx] = h
        return tile.reshape(769,769)

    def sample(self, xz):
        xy = np.array(xz).reshape(-1,2)-3.
        height = map_coordinates(self.base,(xy[:,::-1]/6).T,order=1)
        for a,b in np.unique((xy//768).astype(int),axis=0):
            mask = ((xy//768)==[a,b]).all(axis=1)
            uv = (xy[mask]-[a*768,b*768])[:,::-1]
            height[mask] += map_coordinates(self.lift(f'{a}_{b}.bin'),uv.T,order=1)
        return height

    def lower(self, xyz, number):
        for x,z,h in xyz:
            xy = (int(x),int(z))
            old = self.rows.get(xy)
            if old and old[0]<=h:
                continue
            self.rows[xy] = (h,number)

    def export(self):
        out = ['house,x,z,existing_m,corrected_m']
        for (x,z),(h,number) in sorted(self.rows.items()):
            old = self.sample([[x,z]])[0]
            out.append(f'{number},{x},{z},{old:.3f},{h:.3f}')
            for a in set([(x-3)//768,(x-4)//768]):
                for b in set([(z-3)//768,(z-4)//768]):
                    idx = x-3-768*a+(z-3-768*b)*769
                    name = f'{a}_{b}.bin'
                    self.changes[name][idx] = self.lift(name).flat[idx]+h-old
        with (OUT/'soil.bin').open('wb') as f:
            for name,items in sorted(self.changes.items()):
                f.write(struct.pack('<16sI',name.encode(),len(items)))
                for idx,value in sorted(items.items()):
                    f.write(struct.pack('<If',idx,value))
        (REPORT/'terrain.csv').write_bytes(('\n'.join(out)+'\n').encode())


def walls(ground,name,ids):
    heights = {i[0]:i[1] for i in get(name,'房子高度.json')['房子']}
    homes = {i['properties']['id']:(geometry(i),sh.Point(i['properties'].get('door',[-1,-1])))
             for i in get(name,'房子.geojson')['features']}
    roads = [geometry(i) for i in get(name,'路面.geojson')['features']]
    for number in ids:
        g,door = homes[number]
        h = heights[number]
        region = g.buffer(17)
        obstacles = roads+[v[0] for k,v in homes.items() if k!=number]
        block = sh.union_all([i for i in obstacles if i.intersects(region)])
        sh.prepare(block)
        pts = np.array(sh.orient_polygons(g.minimum_rotated_rectangle).exterior.coords)
        for a,b in zip(pts,pts[1:]):
            u = (b-a)/np.linalg.norm(b-a)
            w = np.array([u[1],-u[0]])
            if w@dirs[number]<.88:
                continue
            q = (a+b)/2
            top = h-.13
            pieces = []
            for left,right,back,da,db in PROFILES[number]:
                polygon = sh.Polygon([q+i*u+z*w for i,z in
                    [(left,back),(right,back),(right,db+.08),(left,da+.08)]])
                assert polygon.distance(door)>2 and not polygon.intersects(block), (number,polygon.intersection(block))
                # Sample the lower shoulder in front of the wall. Embed half a
                # metre in the bank so a sloping kerb cannot expose the footing.
                xx = np.linspace(left,right,41)
                depth = np.interp(xx,[left,right],[da,db])
                front = q+xx[:,None]*u+depth[:,None]*w
                foot = float(ground.sample(front+1.1*w).min())-.48
                foot = min(foot,float(ground.sample(front).min())-.35)
                if number in (11215,11216,11217,11218):
                    foot = min(foot,39.)
                if number in (2301,11495):
                    foot = min(foot,top-(8.6 if number==2301 else 6.86))
                count = max(1,int(np.ceil((top-foot)/3.89)))
                rise = (top-foot)/count
                span = min(da,db)-back
                step = min(1.02,(span-.71)/max(1,count-1)) if span>=2 else 0.
                assert 0 < rise <= 4
                # Godot local +X is UP cross w, opposite the polygon tangent.
                pieces.append([-right,-left,back,db,da,count,rise,step])
                # Remove only the material hidden by the plinth. The overlap
                # covers the interpolation triangle where a vertical face
                # cannot be expressed by the one-metre surface grid.
                lo = np.floor(q-18)
                xz = np.indices((37,37)).reshape(2,-1).T+lo
                dx,dz = (xz-q)@u,(xz-q)@w
                depth = np.interp(dx,[left,right],[da,db])
                mask = (dx>=left-.36)&(dx<=right+.36)&(dz>=back-.82)&(dz<=depth+.65)
                mask &= ~sh.intersects_xy(block,xz[:,0],xz[:,1])
                levels = np.zeros_like(depth)
                if step>0:
                    levels = np.clip(np.floor((depth-dz-.86)/step),0,count-1)
                limit = foot+.32+levels*rise
                current = ground.sample(xz)
                mask &= (current>limit+.015)
                ground.lower(np.column_stack([xz[mask],limit[mask]]),number)
            yield [number,q[0],top,q[1],*w,pieces]


def patched_yard(path, offset, tri,bank):
    """Read the same entrance cutouts as entries.gd before indexing fence spans."""
    with (GAME/'terrain/places'/bank).open('rb') as fp:
        size, = struct.unpack('<I',fp.read(4))
        records = json.loads(fp.read(size))[1].get(path,[])
        where = dict(zip(records[::2],records[1::2])).get(offset)
        if where is None:
            return tri
        if where < 0:
            return tri[:0]
        fp.seek(where,1)
        _,size = struct.unpack('<II',fp.read(8))
        data = zlib.decompress(fp.read(size))
    n, = struct.unpack_from('<I',data)
    words = np.frombuffer(data,'<i4',n,4).tolist()
    start = words.index(-2)+1 if -2 in words else 0
    keep = np.ones(len(tri),bool)
    for a,b in zip(words[start::2],words[start+1::2]):
        keep[a:b] = False
    rows = [tri[keep]]
    cursor = 4+4*n
    for tag,count in zip(words[:start-1:2],words[1:start-1:2]):
        assert tag<0
        rows.append(np.frombuffer(data,'<f4',9*count,cursor).reshape(-1,3,3))
        cursor += count*120
    assert cursor==len(data)
    return np.concatenate(rows)


def fence_masks(sites):
    """Remove obsolete plunging fence runs only; streets and structures stay intact."""
    masks = defaultdict(dict)
    with (GAME/'terrain/places/reveals.bin').open('rb') as fp:
        size, = struct.unpack('<I',fp.read(4))
        reveals = json.loads(fp.read(size))
        tail = fp.read()
    for name,slug in stages.items():
        path = GAME/slug/('earth.json' if slug.startswith('town') else 'village.json')
        for layer,f,rows,header in places.sources(path,places.read_json(path)):
            if layer not in ('village','yards') and not (name=='西湾村' and layer in ('fixtures','earth')):
                continue
            with f.open('rb') as fp:
                for _ in range(header):
                    places.read(fp,False)
                for key,ref in rows:
                    offset = fp.tell()
                    take = key in ('Fences','Timber','Stone') or layer=='village' and key in ('Foot','Cobbles') or layer=='earth' and key=='Paving'
                    data = places.read(fp,take)
                    for _ in range(2 if header else 3):
                        places.read(fp,False)
                    if not take:
                        continue
                    tri = data.reshape(-1,3,3)
                    add = reveals.get(f.relative_to(GAME).as_posix(),{}).get(str(offset))
                    if add:
                        n, at, extra, runs = add
                        assert n == len(tri)
                        tri = np.concatenate([tri[a:b] for a,b in runs]+[
                            np.frombuffer(tail,'<f4',9*extra,at).reshape(-1,3,3)])
                    for bank in ['yard_fix.bin','passage.bin']:
                        tri = patched_yard(f.relative_to(GAME).as_posix(),offset,tri,bank)
                    bounds = tri[:,0,[0,2]]
                    drop = np.zeros(len(tri),bool)
                    for number,x,top,z,wx,wz,parts in sites:
                        if number not in targets[name]:
                            continue
                        box = np.abs(bounds-[x,z])<21
                        if not box.all(axis=1).any():
                            continue
                        center = tri.mean(axis=1)
                        a = center[:,0]-x
                        b = center[:,2]-z
                        dx = a*wz-b*wx
                        dz = a*wx+b*wz
                        if name=='渡口村':
                            # The lower pavement crosses the old property fences.
                            mask = np.zeros_like(drop)
                            if key in ('Fences','Timber','Stone'):
                                mask |= (np.abs(dx)<8.6)&(dz>-.86)&(dz<4.8)&(center[:,1]<top+1.36)
                            if number==11219:
                                t = (dx-8.98)*.96+(dz-.13)*.28
                                s = (dx-8.98)*.28-(dz-.13)*.96
                                mask |= (s>-.60)&(s<9.62)&(t>-1.97)&(t<2.01)
                        elif number==8256:
                            mask = (np.abs(dx)<7.)&(dz>-.8)&(dz<6.8)&(center[:,1]<top+1.35)
                        elif number==4620:
                            mask = (np.abs(dx)<5.25)&(dz>-.34)&(dz<2.58)&(center[:,1]<top+1.25)
                        elif number==11495:
                            mask = (np.abs(dx)<4.8)&(dz>.3)&(dz<3.6)&(center[:,1]>top-4.)
                            if layer=='earth':
                                # Old slanted curb reached across the lower landing.
                                mask = (dx>5.23)&(dx<8.9)&(dz>4.)&(dz<8.6)&(center[:,1]<top-1.5)&((np.ptp(tri[:,:,1],axis=1)>1.)|((dx<5.78)&(dz>6.6)))
                            elif key in ('Stone','Timber'):
                                mask |= (dx>3.85)&(dx<7.99)&(dz>6.2)&(dz<8.25)
                        else:
                            mask = np.zeros_like(drop)
                            for left,right,back,da,db,*rest in parts:
                                mask |= (dx>=left-.53)&(dx<=right+.53)&(dz>=back-.35)&(
                                    dz<=np.interp(dx,[left,right],[da,db])+.28)&(center[:,1]<top+1.24)
                        drop |= mask
                    if not drop.any():
                        continue
                    spans = np.flatnonzero(np.diff(np.r_[False,~drop,False])).tolist()
                    masks[f.relative_to(GAME).as_posix()][offset] = [len(tri),spans]
    return masks


def path_grades(ground,sites):
    # Preserve the upper and lower public walks. Cut just the lower gallery
    # and turn under the new stacked flights, and the shelf below the bench.
    for number,x,top,z,wx,wz,_ in sites:
        if number not in (11219,11495):
            continue
        xz = np.indices((43,43)).reshape(2,-1).T+np.floor([x-21,z-21])
        dx,dz = ((xz-[x,z])@np.array([[wz,wx],[-wx,wz]])).T
        old = ground.sample(xz)
        if number==11219:
            t = (dx-8.98)*.96+(dz-.13)*.28
            s = (dx-8.98)*.28-(dz-.13)*.96
            mask = (s>.1)&(s<8.89)&(t>-1.78)&(t<2.)
            h = top-10.2+np.clip((s-1.19)/6.3,0.,1.)*3.
        else:
            mask = (dx>=4.78)&(dx<=7.67)&(dz>=1.29)&(dz<=4.8)
            h = top-4.73-np.maximum(0.,dz-4.22)*.68
            # Recess the approach to the upper flight; the return wall
            # supports the upper verge. Preserve the side path above.
            near = (dx>=6.13)&(dx<=8.45)&(dz>=1.12)&(dz<=6.43)
            mask |= near
            h[near] = top-4.95-np.clip(dz[near]-2.58,0.,2.42)*.55
        mask &= old>h
        ground.lower(np.column_stack([xz[mask],h[mask]]),number)


def main():
    ground = Ground()
    sites = [r for n,ids in targets.items() for r in walls(ground,n,ids)]
    assert len(sites)==14
    masks = fence_masks(sites)
    path_grades(ground,sites)
    ground.export()
    for filename,rows in [('site',sites),('fence',masks)]:
        (OUT/(filename+'.json')).write_bytes(json.dumps(rows,separators=(',',':')).encode())
    print(len(sites),'walls,',len(ground.rows),'soil points,',len(masks),'fence files')


if __name__=='__main__':
    main()

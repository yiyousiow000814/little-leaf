"""Index existing settlement exteriors for the world camera.

Run after rebaking any source exterior. Original full-detail mesh blocks are
addressed in place. The atlas only adds far silhouettes and tree instances.
"""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import re
import struct
import zlib

import numpy as np
from scipy.spatial import ConvexHull, QhullError

ROOT = Path(__file__).resolve().parents[2] / 'game'
OUT = ROOT / 'terrain/places'
LAYERS = ('earth', 'streets', 'town_traffic', 'houses', 'fixtures', 'yards', 'leaves', 'ornaments')
SKIP = {'Tide', 'CloudBank', 'Foothills', 'UpperSlope', 'GrassSeed', 'RiceSeed',
        'Steam', 'rail', 'signallight', 'coast'}
GLASS = {'Pane5', 'Glass', 'StarPane', 'StarDoorGlass', 'StationPane', 'BeaconGlass', 'ArcadeGlass'}
# Slots 2 and 3 are used by the far hulls and the mill. See places/main.gd.
STAR_MATERIALS = {'StarDetail': 4, 'StarDetailWash': 5, 'StarPane': 6}
ROAD = {'Cobbles', 'Highway', 'Border', 'Walk', 'Foot', 'Bridge', 'Footbridge', 'BridgeStairs',
        'BridgeLift', 'Kerb', 'Asphalt', 'Paving', 'SandRoad', 'Water', 'Rink', 'SaltMirror'}
AZ = np.arange(12) * np.pi / 6
DIRECTIONS = np.concatenate([np.stack((np.cos(AZ), np.full(12, y), np.sin(AZ)))
                             for y in (-.8, .45, 2.2)] +
                            [np.array([[0.], [1.], [0.]])], axis=1).astype('f')


def read_json(p):
    return json.loads(p.read_bytes())


def compress(data):
    packed = zlib.compress(data, 5)
    return struct.pack('<II', len(data), len(packed)) + packed


def encode(obj):
    return compress(json.dumps(obj, separators=(',', ':')).encode())


def read(fp, take=True):
    size, length = struct.unpack('<II', fp.read(8))
    if not take:
        fp.seek(length, 1)
        return size
    raw = zlib.decompress(fp.read(length))
    assert len(raw) == size
    return np.frombuffer(raw, '<f4')


def sources(p, info):
    if p.stem == 'island':
        for name in ('island', 'homes', 'shops'):
            f = p.with_name(name + '.json')
            yield name, f.with_suffix('.bin'), read_json(f)['groups'], 3 if name == 'island' else 1
    elif p.stem == 'village':
        for name in ('village', 'homes'):
            yield name, p.with_name(name + '.bin'), info[name], 5 if name == 'village' else 1
    else:
        for name in LAYERS:
            f = p.with_name(name + '.json')
            if f.exists():
                for i, rows in enumerate(read_json(f)['streams']):
                    yield name, p.with_name(f'{name}{i:02}.bin'), rows, 0


def building(parts):
    # Find support vertices around the lower wall, eaves and roof ridges.
    v = np.concatenate([row[0] for row in parts])
    if np.ptp(v[:, 1]) < 1.3:
        return
    centers = v - (v.min(axis=0) + v.max(axis=0)) * .5
    ix = np.argmax(centers @ DIRECTIONS, axis=0)
    pts = v[np.unique(ix)]
    if len(pts) < 4:
        return
    try:
        hull = ConvexHull(pts)
    except QhullError:
        return
    faces = pts[hull.simplices]
    normals = hull.equations[:, :3].astype('f')
    wrong = (np.cross(faces[:, 2]-faces[:, 0], faces[:, 1]-faces[:, 0])*normals).sum(axis=1) < 0
    faces[wrong] = faces[wrong, ::-1]
    # Area-weighted roof and wall colours from original vertex paint.
    c = np.concatenate([row[1] for row in parts]).reshape(-1, 3, 4)[:, 0]
    a, b, d = v.reshape(-1, 3, 3).transpose(1, 0, 2)
    area = np.abs(np.cross(d-a, b-a))
    roof = area[:, 1] * (a[:, 1] > v[:, 1].min()+np.ptp(v[:, 1])*.48)
    walls = area[:, 0] + area[:, 2]
    wall = np.average(c, axis=0, weights=walls+1e-7)
    top = np.average(c, axis=0, weights=roof) if roof.sum() > .1 else wall
    paint = np.where(normals[:, 1:2] > .25, top, wall)
    return faces, np.repeat(normals, 3, axis=0), np.repeat(paint, 3, axis=0)


def trees(p, info):
    clusters = defaultdict(lambda: defaultdict(list))
    species = dict(old='round', young='round', linden='round', fruit='apple', willow='round',
                   pomegranate='apple', bush='round')
    if p.stem == 'earth':
        for x, z, y, kind, h, r in read_json(p.with_name('leaves.json'))['trees']:
            angle = 0 if kind in ('windleaf', 'windpine', 'cloudtree') else (x+z*1.6) % 6.283
            clusters[int(x//136), int(z//136)][species.get(kind, kind)].append(
                [x, round(y-.035, 3), z, r, h, round(angle, 3)])
    elif p.stem == 'island':
        for _, x, y, z, angle, r, h in info['grove']:
            clusters[int(x//136), int(z//136)]['palm'].append([x, y, z, 2.4*r, 6.8*h, -angle])
    else:
        for x, y, z, r, kind, angle in info['trees']:
            name = 'apple' if kind.startswith('fr_') else species.get(kind, kind)
            h = r * (1.55 if kind == 'bush' else 3.1)
            clusters[int(x//136), int(z//136)][name].append([x, y, z, r, h, -angle])
    for groups in clusters.values():
        data = np.array([row for rows in groups.values() for row in rows])
        lo = data[:, :3].min(axis=0)
        size = np.ptp(data[:, :3], axis=0)
        size[1] += data[:, 4].max()
        yield np.r_[lo, size].round(2).tolist(), groups, len(data)


def index(p, *, houses_only=False):
    info = read_json(p)
    cells = defaultdict(list)
    owners = defaultdict(list)
    # Star's expanded balconies and fittings can run to several GB uncompressed.
    # Archive.drain emits each owner's surfaces together, even across volumes.
    star = p.parent.name == 'star'
    previous = None
    hulls = {}
    if p.stem == 'earth':
        anchors = read_json(p.with_name('houses.json'))['anchors']
    elif p.stem == 'village':
        anchors = info['anchors']
    else:
        anchors = {str(h['id']): [h['door'][0], h['base'], h['door'][1]] for h in info['homes']}
    skipped = Counter()
    files = {}
    for layer, f, rows, header in sources(p, info):
        if houses_only and layer != 'houses':
            continue
        path = f.relative_to(ROOT).as_posix()
        files[path] = f.stat().st_size
        with f.open('rb') as fp:
            for _ in range(header):
                read(fp, False)
            for key, ref in rows:
                owner = ''
                if p.stem == 'earth' and layer == 'houses' and ref:
                    owner = str(0 if ref == -1 else ref)
                elif p.stem == 'village':
                    key, _, owner = key.partition('#')
                elif p.stem == 'island':
                    match = re.match(r'^(?:Home|Shop|H|I)(\d+)', key)
                    if match:
                        owner = match[1]
                skip = key in SKIP or key.startswith(('Rail', 'Grove'))
                # Shared border. The cedar byre has the same footprint and its own complete plan.
                if p.parent.name=='crane' and owner=='13732':
                    skip = True
                offset = fp.tell()
                v = read(fp, not skip)
                normals = read(fp, False)
                c = read(fp, bool(owner and not skip))
                if not header:
                    assert read(fp, False) == 0, (f, key, 'indexed')
                if skip:
                    skipped[key] += 1
                    continue
                assert v.nbytes == normals and v.size % 9 == 0, (f, key, v.size, normals)
                assert (c.nbytes if owner else c) == v.size//3*16, (f, key)
                n = v.size // 9
                v = v.reshape(-1, 3)
                lo, hi = v.min(axis=0), v.max(axis=0)
                x, _, z = (lo+hi)*.5
                if owner:
                    x, _, z = anchors[owner][:3]
                    if star and previous != owner:
                        if previous is not None:
                            hulls[previous] = building(owners.pop(previous))
                        assert owner not in hulls, ('non-contiguous building', owner)
                        previous = owner
                    owners[owner].append((v, c))
                    kind = 0
                elif layer == 'streets' or key in ROAD or key.startswith(('Lane_', 'Walk_', 'Drive')):
                    kind = 1
                else:
                    kind = 2
                mat = int(key in GLASS or key.startswith('WindowGlass') or key.endswith('_glass'))
                if star and owner:
                    mat = STAR_MATERIALS.get(key, mat)
                # Dense island shops benefit from independent building fades.
                span = 20 if kind == 0 and p.stem == 'island' else 64
                cells[kind, int(x//span), int(z//span)].append((path, offset, mat, n, lo, hi, owner))
            assert not fp.read(1), f
    if previous is not None:
        hulls[previous] = building(owners.pop(previous))
    count = len(hulls) + len(owners)
    out = []
    proxies = 0
    for cell, records in sorted(cells.items()):
        kind = cell[0]
        lo = np.min([r[4] for r in records], axis=0)
        hi = np.max([r[5] for r in records], axis=0)
        bounds = [round(float(v), 2) for v in np.r_[lo, hi-lo]]
        lod = b''
        if kind == 0:
            geom = [hulls[k] if star else building(owners[k]) for k in sorted({r[6] for r in records})]
            geom = [g for g in geom if g]
            proxies += len(geom)
            if geom:
                lod = b''.join(compress(np.concatenate(a).astype('<f4', copy=False).tobytes())
                               for a in zip(*geom))
        out.append((kind, bounds, [r[:4] for r in records], lod))
    print(p.parent.name, 'buildings', count, 'proxies', proxies, 'cells', len(out), flush=True)
    return files, out, count, proxies, skipped


def junctions(source):
    """Use the same rail axes, merged crossings and grades as crossings.py."""
    import rails
    import shapely as sh
    folder = source / '城外/全图'
    stations = read_json(ROOT/'terrain/crossings/index.json')['crossings']
    assert len(stations) == 62
    routes = rails.read_routes(folder)
    result = {}
    for i, name, road, x, z, mode, width, gap, level, status in stations:
        if status != '保留':
            continue
        p = sh.Point(x, z)
        route = min(routes, key=lambda r: r.line.distance(p) + (0 if r.name == name else .18))
        s = route.dist((x, z))
        a, b, c = route.sample([s-.5, s, s+.5])
        unit = (c-a) / np.linalg.norm((c-a)[:2])
        result[i] = (b, unit, width)
    return stations, result


def controls(p, info, source, crossings):
    """Match legacy plan symbols, including a pair straddling a skew crossing."""
    from scipy.spatial import cKDTree
    name = '麦丘村' if p.parent.name == 'wheat' else info['place']
    path = source / name / '地图/小物件.geojson'
    if not path.exists():
        raise FileNotFoundError(path)
    xy = [row[3:5] for row in crossings]
    tree = cKDTree(xy)
    result = []
    for feature in read_json(path)['features']:
        prop = feature['properties']
        kind = prop.get('kind')
        if kind not in ('boom','stopline'):
            continue
        x,z = feature['geometry']['coordinates'][:2]
        d,i = tree.query([x,z])
        # The two 12 m roads at 10 and 42 have posts slightly beyond 7 m.
        # Crossing 47 is paired with 46, with one stop line at 7.355 m.
        if d <= 7. or (i in (10,42,46,47) and d < 7.5) or (i in (7,19) and d < 9.):
            result.append((int(i),kind,x,z,prop.get('angle',0.),prop.get('scale',1.)))
    return result


def obsolete(points, key, marks, wheat):
    remove = np.zeros(len(points), bool)
    for i,kind,x,z,a,s in marks:
        if kind == 'boom' and key not in ('traffic','Props'):
            continue
        if kind == 'stopline' and key not in ('Marking','Paint','Props'):
            continue
        dx = points[:,:,0] - x
        dz = points[:,:,2] - z
        u = dx*np.cos(a) + dz*np.sin(a)
        v = dz*np.cos(a) - dx*np.sin(a)
        if kind == 'boom':
            body = (np.abs(u)<.284) & (np.abs(v)<.284)
            arm = (np.abs(v)<.124) & (u>-.125) & (u<1.26*s+(.25 if wheat else .12))
            hit = np.all(body | arm, axis=1)
        else:
            hit = np.all((np.abs(u)<(2. if wheat else 1.96)*s+.01) &
                         (np.abs(v)<(.2*s+.01 if wheat else .16)), axis=1)
        if hit.any():
            print('symbol',i,kind,x,z,key,int(hit.sum()),flush=True)
            remove |= hit
    return remove


def adjust(points, junctions, key):
    # A road topping or marking may cover the wooden deck on a sloping track.
    # Ease it onto the same plane over the last few metres of each approach.
    flat = points.reshape(-1,3)
    lo, hi = flat.min(axis=0), flat.max(axis=0)
    for i, (centre, tangent, width) in junctions.items():
        x,z,y = centre
        if i == 10:
            # The forest highway is 3 to 4 m below the new rail profile on
            # either side. A local dip alone leaves a steep spike in the road.
            # Use one grade across both lanes, preserving curb cross sections.
            import levelgrade
            v, old, deck, blend = levelgrade.profile(flat[:,0],flat[:,2])
            blend *= np.clip((10.-np.abs(v))/1.7,0.,1.)
            # Regrade sidewalk slabs consistently with the road, including
            # the narrow sliver next to the south edge of the deck.
            lift = {'Marking':.014,'Sidewalk':.085,'Kerb':.069}.get(key,0.)
            flat[:,1] += (deck+lift-flat[:,1])*blend
            continue
        if key in ('Kerb','Sidewalk'):
            continue
        reach = max(width*.5+4., 8.)
        if not (lo[0]-reach<x<hi[0]+reach and lo[2]-reach<z<hi[2]+reach):
            continue
        valid = np.flatnonzero((np.abs(flat[:,0]-x)<reach) & (np.abs(flat[:,2]-z)<reach))
        if not valid.size:
            continue
        dx = flat[valid,0]-x
        dz = flat[valid,2]-z
        along = dx*tangent[0]+dz*tangent[1]
        side = np.abs(dx*tangent[1]-dz*tangent[0])
        target = y+tangent[2]*along
        delta = target-flat[valid,1]
        weight = np.clip((reach-np.hypot(dx,dz))/2.,0.,1.) * np.clip((5.-side)/1.9,0.,1.)
        weight *= np.abs(delta)<1.7
        bottom = .043 if key in ('Marking','Paint') else .053
        changes = weight*weight*(3.-2.*weight)*(delta-bottom)
        if np.abs(changes).max()>.0002:
            flat[valid,1] += changes



def rail_openings(points, paint, house):
    """Clip only the station and maintenance hall to the rail clearance.

    Surveyed offsets in building coordinates vary by less than 5 cm over
    either hall. Use a shared opening for close tracks 4+5 and 86+87.
    """
    x,z,a,holes = {
        90: (9860.8,9836.1,-.35,[(-10.62,-1.72,94.9),(6.36,10.72,94.9)]),
        1978: (26162.5,11364.8,1.044,[(-4.77,4.71,29.96)]),
    }[house]
    c,s = np.cos(a),np.sin(a)
    def transverse(v):
        return (v[...,2]-z)*c - (v[...,0]-x)*s
    for left,right,top in holes:
        t = transverse(points.astype(float))
        hit = (t.max(axis=1)>left) & (t.min(axis=1)<right) & (points[:,:,1].min(axis=1)<top)
        if not hit.any():
            continue
        added, colours = [], []
        for vertices,rgba in zip(points[hit],paint[hit]):
            polygon = vertices.astype(float)
            for side in range(3):
                if len(polygon)<3:
                    break
                d = (left-transverse(polygon) if side==0 else
                     transverse(polygon)-right if side==1 else polygon[:,1]-top)
                outside,inside = [],[]
                for i,v in enumerate(polygon):
                    if (d[i-1]>0)!=(d[i]>0):
                        split = v+(polygon[i-1]-v)*(d[i]/(d[i]-d[i-1]))
                        outside.append(split)
                        inside.append(split)
                    (outside if d[i]>0 else inside).append(v)
                for i in range(2,len(outside)):
                    added.append([outside[0],outside[i-1],outside[i]])
                    colours.append(rgba)
                polygon = np.asarray(inside)
        points,paint = points[~hit],paint[~hit]
        if added:
            points = np.concatenate((points,np.array(added,'<f4')))
            paint = np.concatenate((paint,np.array(colours,'<f4')))
    return points,paint


def yard_cars(source, points):
    # The two freight sidings are live in the connected world. Retain the
    # stationary wagons only in the independent oasis presentation.
    features = read_json(source/'沙漠绿洲/地图/小物件.geojson')['features']
    cut = np.zeros(len(points),bool)
    for feature in features:
        p = feature['properties']
        if p['kind'] not in ('fw_b','fw_o','fw_t'):
            continue
        x,z = feature['geometry']['coordinates'][:2]
        if not (13600<x<13680 and 8020<z<8090):
            continue
        a = p['angle']
        dx,dz = points[:,:,0]-x,points[:,:,2]-z
        u = dx*np.cos(a)+dz*np.sin(a)
        v = dz*np.cos(a)-dx*np.sin(a)
        cut |= np.all((np.abs(u)<7.34)&(np.abs(v)<1.59)&
                      (points[:,:,1]>93.)&(points[:,:,1]<101.),axis=1)
    return cut


def overlay(places, source, out):
    # Leave the individual district scenes and their checksums unchanged.
    # Replace only the affected submeshes in the world index.
    import levelgrade
    levelgrade.configure(source)
    stations, decks = junctions(source)
    refs = {}
    with (out/'junctions.bin').open('wb') as dst:
        for p in places:
            if p.stem == 'island':
                continue
            info = read_json(p)
            x,z = info['origin']
            w,h = info['size']
            relevant = {i:row for i,row in decks.items()
                        if x-15<row[0][0]<x+w+15 and z-15<row[0][1]<z+h+15}
            slug = p.parent.name
            hall = {'oldcity':90,'crane':1978}.get(slug)
            if not relevant and not hall and slug!='oasis':
                continue
            marks = controls(p,info,source,stations)
            print('area',p.parent.name,len(marks),list(relevant),flush=True)
            for layer,f,rows,header in sources(p,info):
                if layer not in ('streets','town_traffic','village') and not (
                    (hall and layer=='houses') or (slug in ('oasis','sheaves') and layer=='fixtures')):
                    continue
                with f.open('rb') as fp:
                    for _ in range(header):
                        read(fp,False)
                    for key,owner in rows:
                        addr = fp.tell()
                        portal = layer=='houses' and owner==hall
                        wagons = slug=='oasis' and layer=='fixtures' and key=='Props'
                        bridge = slug=='sheaves' and (
                            (layer=='town_traffic' and key=='traffic') or
                            (layer=='fixtures' and key in ('Stone','Timber')))
                        if layer in ('houses','fixtures') and not (portal or wagons or bridge):
                            for _ in range(4):
                                read(fp,False)
                            continue
                        symbols = key in ('traffic','Marking','Props','Paint') and marks
                        road = key in ('Asphalt','Highway','Cobbles','Paving','Path','SandRoad','Foot','Marking','Paint','Kerb','Sidewalk')
                        if not (road or symbols or portal or wagons or bridge):
                            for _ in range(3 if header else 4):
                                read(fp,False)
                            continue
                        original = read(fp).reshape(-1,3,3)
                        points = original.copy()
                        cut = obsolete(points,key,marks,bool(header)) if symbols else np.zeros(len(points),bool)
                        if road:
                            adjust(points,relevant,key)
                        if bridge:
                            from sheaves_crossing import trim
                            blocked = trim(points,key,*relevant[56][:2])
                            if blocked.any():
                                print('bridge 56',key,int(blocked.sum()),flush=True)
                            cut |= blocked
                        if wagons:
                            cut |= yard_cars(source,points)
                            if cut.any():
                                print('wagons',int(cut.sum()),flush=True)
                        change = portal or cut.any() or not np.array_equal(points,original)
                        norm = read(fp,change)
                        color = read(fp,change)
                        if not header:
                            assert read(fp,False)==0
                        if not change:
                            continue
                        if portal:
                            points,color = rail_openings(points,color.reshape(-1,3,4),hall)
                            cut = np.zeros(len(points),bool)
                            print('gate',slug,hall,key,len(original),len(points),flush=True)
                        keep = ~cut
                        if road or portal or bridge:
                            dirs = np.cross(points[:,2]-points[:,0],points[:,1]-points[:,0])
                            length = np.linalg.norm(dirs,axis=1)
                            keep &= length > 1.e-7
                            n = dirs/np.maximum(length[:,None],1.e-7)
                            norm = np.repeat(n,3,axis=0)
                        refs[f.relative_to(ROOT).as_posix(),addr] = (dst.tell(),int(keep.sum()))
                        for data in [points,norm.reshape(-1,3,3),color.reshape(-1,3,4)]:
                            dst.write(compress(data[keep].astype('<f4',copy=False).tobytes()))
    return refs

def apply_overlay(out, refs):
    paths,manifest = json.loads(zlib.decompress((out/'index.bin').read_bytes()[8:]))
    with (out/'atlas.bin').open('r+b') as fp:
        for *_, cells in manifest.values():
            for row in cells:
                if row[6] == 3:
                    continue
                pos = row[7]+row[8]
                fp.seek(pos)
                entries = np.frombuffer(fp.read(row[9]*16),'<i4').copy().reshape(-1,4)
                modified = False
                for ref in entries:
                    key = paths[ref[0]][0], ref[1]
                    if key in refs:
                        addr,n = refs.pop(key)
                        row[10] -= int(ref[3]-n)
                        ref[0],ref[1],ref[3] = len(paths),addr,n
                        modified = True
                if modified:
                    fp.seek(pos)
                    entries = entries[entries[:,3]>0]
                    row[9] = len(entries)
                    fp.write(entries.tobytes())
    assert not refs, refs
    paths.append(['terrain/places/junctions.bin',(out/'junctions.bin').stat().st_size])
    (out/'index.bin').write_bytes(encode([paths,manifest]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--jobs', default=4, type=int)
    parser.add_argument('--out', type=Path, default=OUT)
    parser.add_argument('map', type=Path, help='Extracted #740 map directory')
    args = parser.parse_args()
    places = sorted((ROOT/'town').glob('*/earth.json')) + sorted((ROOT/'wheat').rglob('village.json')) + [ROOT/'shell/island.json']
    assert len(places) == 57
    paths = {}
    names = []
    manifest = {}
    skipped = Counter()
    stands = Counter()
    args.out.mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(args.jobs) as pool, (args.out/'atlas.bin').open('wb') as fp:
        for p, result in zip(places, pool.map(index, places)):
            files, cells, count, proxies, ignored = result
            skipped.update(ignored)
            for path, length in files.items():
                paths[path] = len(names)
                names.append([path, length])
            base = read_json(p)
            rows = []
            for kind, bounds, records, lod in cells:
                offset = fp.tell()
                fp.write(lod)
                refs = [(paths[path], pos, mat, faces) for path, pos, mat, faces in records]
                fp.write(np.array(refs, '<i4').tobytes())
                rows.append(bounds + [kind, offset, len(lod), len(records), sum(r[3] for r in records)])
            for bounds, groups, quantity in trees(p, base):
                rows.append(bounds + [3, fp.tell(), 0, quantity, 0])
                fp.write(encode(groups))
                stands.update({k:len(v) for k, v in groups.items()})
            manifest[p.parent.name] = [base['origin'], base['size'], count, proxies, rows]
    (args.out/'index.bin').write_bytes(encode([names, manifest]))
    apply_overlay(args.out, overlay(places, args.map, args.out))
    print('places', len(manifest), 'files', len(names), 'buildings', sum(x[2] for x in manifest.values()),
          'lod', sum(x[3] for x in manifest.values()), 'cells', sum(len(x[4]) for x in manifest.values()),
          'faces', sum(r[-1] for x in manifest.values() for r in x[4]), 'skipped', skipped)
    print('trees', sum(stands.values()), stands)


if __name__ == '__main__':
    main()

"""Select street starts and actual baked stair treads for through_walk.gd.
Run at the repository root. The game is always responsible for collision.
"""
import argparse
from collections import defaultdict, Counter
import csv
import json
from pathlib import Path
import math
import re
import subprocess
import zlib

import numpy as np
import shapely as sh
from doorway_walk import header, entrances, GAME, packet
from indoor_stairs import decode, points, slices, stamp

REV = '0f106335ae3e0f0a1d6ce018573d2dc2add4149c'
SPEC = 'docs/design/world/codex/'
DOC = GAME.parent / 'docs/design/godot3d/homes'


class Source:
    def __init__(self):
        git = ['git', '-c', 'gc.auto=0', '-c', 'core.quotepath=false']
        tree = subprocess.check_output([*git, 'ls-tree', '-r', REV, SPEC]).decode()
        self.ref = {path[len(SPEC):]: fields.split()[2] for fields, path in
                    (row.split('\t', 1) for row in tree.splitlines())}
        self.reader = subprocess.Popen([*git, 'cat-file', '--batch'], stdin=subprocess.PIPE,
                                       stdout=subprocess.PIPE)

    def read(self, filename):
        self.reader.stdin.write((self.ref[filename]+'\n').encode())
        self.reader.stdin.flush()
        size = int(self.reader.stdout.readline().split()[2])
        body = self.reader.stdout.read(size)
        assert self.reader.stdout.read(1) == b'\n'
        return json.loads(body)

    def close(self):
        self.reader.stdin.close()
        self.reader.stdout.close()
        assert not self.reader.wait()

    def designs(self, area):
        rows = {}
        pattern = (area + r'/(?:里面/[^/]+|房子设计/(?:房子/[^/]+|'
                   r'(?:公共房子/|大房子/)?(?:公共房子|大房子|大型建筑)))\.json')
        if area == '南角':
            pattern = '城外/房子/南角/(房子/南角|大房子/大房子)\\.json'
        if area == '散屋':
            pattern = '城外/房子/(散屋|三间小车坊)/大房子\\.json'
        halves = Counter()
        for name in sorted(self.ref):
            if not re.fullmatch(pattern, name):
                continue
            blob = self.read(name)
            for home in blob.values() if isinstance(blob, dict) else blob:
                if not isinstance(home, dict) or '编号' not in home:
                    continue
                for h in [home, *home.get('同样的还有', [])]:
                    key = str(h['编号'])
                    if area == '星川' and '哪一半' in home:
                        halves[key] += 1
                        key += str(halves[key])
                    if area == '星川' and home.get('名字') == '星川中央大楼':
                        key = '1330702'
                    rows[key] = [h.get('用途', home.get('用途')), h.get('名字', home.get('名字')),
                                 home.get('层数'), '大房子' in name or '公共房子' in name,
                                 name, bool(home.get('楼梯'))]
        return rows

    def roads(self, area):
        name = area + '/地图/道路.geojson'
        if area in ('南角','散屋'):
            name = '城外/全图/道路.geojson'
        if name not in self.ref:
            return None
        road = [sh.geometry.shape(f['geometry']) for f in self.read(name)['features']
                if f['geometry']['type'] == 'LineString']
        return sh.STRtree(road) if road else None


class Pack:
    def __init__(self, name):
        self.fp = (GAME/name).open('rb')
        self.index = header(self.fp)
        self.offset = self.fp.tell()

    def payload(self, row):
        self.fp.seek(self.offset + row[0])
        raw = zlib.decompress(self.fp.read(row[1]))
        assert len(raw) == row[2]
        return raw


def cape_return(q, keys):
    """South Cape's two surveyed doglegs. The stringers alternate with risers
    in the collision stream. The last rise is the second floor itself."""
    _, _, color = stamp(q, keys)
    box = keys[:, 0] == 0
    treads = np.flatnonzero(box & (color == 0xa8774c))
    turn = np.flatnonzero(box & (color == 0xad7951))
    assert len(treads) == 16 and len(turn) == 1
    tops = q[:, 7] + .5*q[:, 5]
    order = np.r_[treads, turn]
    order = order[np.argsort(tops[order])]
    assert order[8] == turn[0] and np.allclose(tops[order], np.arange(1,18)*3.2/18, atol=.001)
    path = np.column_stack((q[order, 3], tops[order], q[order, 11])).astype(float)
    # Cross the middle of the return board before turning back. A diagonal
    # shortcut between the two runs clips the stair divider.
    a, b = path[7], path[9]
    assert max(abs(a[0]-path[8,0]), abs(b[0]-path[8,0])) < .5*q[turn[0],0]
    crossing = [[a[0], path[8,1], path[8,2]], [b[0], path[8,1], path[8,2]]]
    exit_x, _, exit_z = path[-1]
    exit_z += q[order[-1],10]
    floor = np.flatnonzero(box & (color == 0xb58d5e) & (np.abs(tops-3.2)<.001)
                           & (np.abs(q[:,3]-exit_x)<.5*q[:,0])
                           & (np.abs(q[:,11]-exit_z)<.5*q[:,10]))
    assert len(floor) == 1
    return [['fold', np.vstack((path[:8], crossing, path[9:],
                                [exit_x,tops[floor[0]],exit_z])).round(4).tolist()]]


def stairs(slug, plan, local, banks):
    key = plan[0]
    data = None
    if slug == 'star' and key in ('13307', '1330702'):
        lift = banks['lift']
        lift.fp.seek(lift.offset + lift.index[key][0])
        data = packet(lift.fp)
    if slug == 'leaf' and key in banks['park'].index['plans']:
        data = banks['park'].payload(banks['park'].index['plans'][key]['payload'])
    for label in (['entry', 'stair'] if slug in ('star','snow','oasis') else ['stair']):
        row = banks[label].index.get(slug+'/'+key)
        if data is None and row and row[3:5] == [plan[10], plan[9]]:
            data = banks[label].payload(row)
    q, keys, *_ = decode(data if data else local.payload(plan[8:11]))
    if slug == 'cape' and key in ('2021', '2308'):
        return cape_return(q, keys)
    groups = []
    for mode, ids in slices(q, keys):
        treads = points(q, ids)
        y = q[ids[:, 0], 7] + .5*q[ids[:, 0], 5]
        if y[-1]-y[0] < .55:
            continue
        path = np.c_[treads[:, 0], y, treads[:, 1]].astype(float)
        groups.append([mode, path.round(4).tolist()])
    return groups


def starts(gate, roads):
    if roads is None:
        return []
    origin = np.array([gate[1], gate[3]])
    forward = np.array([gate[5], -gate[4]])
    candidates = []
    for idx in roads.query(sh.Point(origin).buffer(70)):
        line = roads.geometries[idx]
        nearest = sh.line_locate_point(line, sh.Point(origin))
        for shift in (0, -3., 3.):
            xy = np.array(line.interpolate(max(0, nearest+shift)).coords[0])
            out = np.dot(origin-xy, forward)
            if out < 1:
                continue
            distance = np.linalg.norm(origin-xy)
            candidates.append((distance+.65*(distance-out),xy))
    selected = []
    for _, xy in sorted(candidates,key=lambda p:p[0]):
        if all(np.linalg.norm(xy-other)>1.5 for other in selected):
            selected.append(xy)
        if len(selected) == 4:
            break
    return [p.round(4).tolist() for p in selected]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('districts',nargs='*')
    parser.add_argument('--only',nargs='+',help='House IDs in the selected district')
    parser.add_argument('--limit',type=int,help='Take the first N of each district')
    args = parser.parse_args()
    args.folder.mkdir(parents=True,exist_ok=True)
    src = Source()
    banks = {label:Pack(name) for label,name in [('park','terrain/rooms/decor/park.bin'),
            ('stair','town/stair_fixes.bin'),('entry','town/entry_rooms.bin'),
            ('lift','terrain/places/star_lift.bin')]}
    with (DOC/'wheat/traces.csv').open(encoding='utf-8-sig') as f:
        districts = {row[1]:row[0] for row in list(csv.reader(f))[1:]}
    districts.update(cape='南角',outland='散屋')
    output = []
    log = []
    for slug in args.districts or list(districts):
        area = districts[slug]
        local = Pack('town/interior_data/'+slug+'.bin')
        plans = {row[0]:row for row in local.index}
        designs = src.designs(area)
        roads = src.roads(area)
        gates = defaultdict(list)
        if slug == 'outland':
            index = json.loads((GAME/'terrain/outland/index.json').read_bytes())
            for key, items in index['doors'].items():
                for x,y,z,a,w,h,*_ in items:
                    gates[key].append([key,x,y,z,math.cos(a),math.sin(a),w,h])
        else:
            gates_in,opened = entrances(slug)
            for row in gates_in:
                gates[row[0]].append(row[:8])
            if opened:
                opened[0].close()
        queue = []
        for key, design in designs.items():
            use, name, levels, shared, path, drawn = design
            if args.only and key not in args.only:
                continue
            if not args.only and not shared and use=='住家' and slug!='star':
                continue
            status = ('unmapped' if key not in plans else 'no_gate' if not gates[key]
                      else 'no_road' if roads is None else 'candidate')
            log.append([slug,key,use,name,levels,status,path])
            if status != 'candidate':
                continue
            plan=plans[key]
            queue.append((plan, design))
        queue.sort(key=lambda pair:(-pair[0][11], not pair[1][3], pair[0][0]))
        print(area,slug,len(designs),len(queue),Counter(d[0] for d in designs.values()).most_common(6),flush=True)
        for plan,design in queue[:args.limit]:
            uid = plan[0]
            approaches = []
            for gate in gates[uid]:
                links = starts(gate,roads)
                if links:
                    approaches.append([gate[1:],links])
            output.append(dict(slug=slug,id=uid,use=design[0],name=design[1],storeys=plan[11],
                               gates=approaches,flights=stairs(slug,plan,local,banks)))
        local.fp.close()
    src.close()
    for bank in banks.values():bank.fp.close()
    with (args.folder/'inventory.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['area','id','use','name','levels','input','source'])
        writer.writerows(log)
    (args.folder/'routes.json').write_text(json.dumps(output,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    print('routes',len(output))


if __name__ == '__main__':
    main()

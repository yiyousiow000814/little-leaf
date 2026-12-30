"""Resolve round18 unmatched rows against #740 without changing any design or world data.

Run from repo root with numpy, shapely 2 and Godot 4.6.3. See round19/matching.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
import json
import math
from pathlib import Path

import numpy as np
import shapely as sh

import through_walk as walk
from through_batches import run, SCRIPT

REV = '83ed17294ebd083b7db5b931461e1648e207b4a4'
BASE = walk.DOC / 'round18'
OPEN = {'没有门扇的门口', '没有门扇的拱口', '石拱门'}


def table(path):
    with path.open(encoding='utf-8-sig') as fp:
        return list(csv.DictReader(fp))


def save(path, rows):
    with path.open('w', encoding='utf-8-sig', newline='') as fp:
        out = csv.DictWriter(fp, list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def dump(path, rows):
    path.write_text(json.dumps(rows, ensure_ascii=False, separators=(',', ':')), encoding='utf8')


def designs(db, path):
    entries = db.read(path)
    for h in entries.values() if isinstance(entries, dict) else entries:
        for part in [h, *h.get('同样的还有', [])]:
            key = str(part['编号'])
            if path.startswith('星川/') and h.get('名字') == '星川中央大楼':
                key = '1330702'
            yield key, h, h['位置'] if part is h else part


def footprint(floor):
    if '里面的边' in floor:
        return sh.Polygon(floor['里面的边'])
    parts = []
    for room in floor['房间']:
        if room.get('形状'):
            parts.extend(sh.Polygon(exterior, holes) for exterior, *holes in room['形状'])
        else:
            parts.append(sh.box(*room['范围']))
    return sh.union_all(parts)


def local(plan, x, z):
    dx, dz = x-plan[1], z-plan[3]
    return sh.Point(dx*plan[4]+dz*plan[5], dx*plan[5]-dz*plan[4])


def thresholds(h, plan):
    # No synthetic wall or door. For a shelter a threshold is a *sample point*
    # on its existing open edge. Use only points far enough from the opposite
    # edge to let the original 2.35 m aisle probe stay on the plan.
    key, x, y, z, c, s = plan[:6]
    f = h['里面'][0]
    def gate(u, v, a, b, w, height):
        return [key, x+u*c+v*s, y, z+u*s-v*c, c*a+s*b, s*a-c*b, w, height]
    doors = [d for d in f['门'] if d.get('大门')]
    if doors:
        for d in doors:
            if d['式'] in OPEN:
                a, b = {'S': (1,0), 'N': (-1,0), 'E': (0,1), 'W': (0,-1)}[d['面']]
                u, v = (d['中'], d['在']) if d['向']=='u' else (d['在'], d['中'])
                yield gate(u, v, a, b, d['宽'], d['高'])
        return
    if '体量' in h:
        shell, = h['体量']
        assert shell['四面敞开'] and f['没有墙的体量'] == [1] and not any(t['块'] for t in f['墙'])
        a, b, l, t = shell['范围']
        height = shell['顶'] - shell['底']
    else:
        assert h['外观']['墙'] is None and not h['外观'].get('门')
        a, b, l, t = sh.Polygon(h['外边']).bounds
        height = f['层高']
    for fraction in (.5, .25, .75):
        u, v = a+(l-a)*fraction, b+(t-b)*fraction
        if t-b > 2.35:
            yield gate(u, b, 1, 0, l-a, height)
            yield gate(u, t, -1, 0, l-a, height)
        if l-a > 2.35:
            yield gate(a, v, 0, -1, t-b, height)
            yield gate(l, v, 0, 1, t-b, height)
        if '体量' not in h:  # cardinal tangencies of the round roof
            return


def other_rooms():
    # Cross-check all indoor indices. Shared numbers alone do not establish a
    # match across districts (e.g. cedar and crane 13732).
    points, references = [], []
    for path in sorted((walk.GAME/'town/interior_data').glob('*.bin')):
        with path.open('rb') as stream:
            for item in walk.header(stream):
                points.append(sh.Point(item[1],item[3]))
                references.append((path.stem,item[0]))
    return sh.STRtree(points), references


def resolve(db, banks):
    all_rooms, refs = other_rooms()
    prior = table(BASE/'baseline/unmatched.csv')
    keys = {(r['地区'], r['编号']) for r in prior}
    assert len(keys) == len(prior) == 306
    assert not keys.intersection((r['area'], r['id']) for r in table(BASE/'walk.csv'))
    ledger, routes, interiors = {}, {}, {}
    for slug in sorted({r['地区'] for r in prior}):
        subset = [r for r in prior if r['地区'] == slug]
        path, = {r['设计档'] for r in subset}
        area = path.split('/')[0]
        plans = walk.Pack('town/interior_data/'+slug+'.bin')
        index = {p[0]:p for p in plans.index}
        anchors_path = walk.GAME / 'town' / slug / 'houses.json'
        if slug == 'outland':
            meta = json.loads((walk.GAME/'terrain/outland/index.json').read_bytes())
            actual = {k for k, doors in meta['doors'].items() if doors}
        else:
            meta = json.loads(anchors_path.read_bytes()) if anchors_path.exists() else {}
            entries, opened = walk.entrances(slug)
            actual = {e[0] for e in entries}
            if opened:
                opened[0].close()
        designs_by_id = {}
        for uid, h, pose in designs(db, path):
            designs_by_id.setdefault(uid, []).append((h, pose))
        roads = None
        for r in subset:
            uid = r['编号']
            key = slug, uid
            coord = [float(r['门面东']), float(r['门面南'])]
            aliases = [(h, p) for h, p in designs_by_id[uid] if p['门面正中'] == coord]
            h, pose = aliases[0]
            assert all(h == other and pose['往右'] == p['往右'] for other, p in aliases)
            floors = h['里面']
            doors = [d for f in floors for d in f['门'] if d.get('大门')]
            assert len(floors) == int(r['设计楼层数']) and len(doors) == int(r['大门标志'])
            plan = index.get(uid)
            mapped = [str(i) for i in h.get('地图编号', [h['编号']])]
            matching = sorted('/'.join(refs[i]) for i in all_rooms.query(
                sh.Point(coord),predicate='dwithin',distance=.05) if refs[i] != key)
            item = dict(r, 母编号=h['编号'], 地图编号=' '.join(mapped), 同址其他室内=' '.join(matching),
                        同号锚点=int(uid in meta.get('anchors', {})) if 'anchors' in meta else '',
                        关联室内=' '.join(k for k in mapped if k in index),
                        楼面高差=' '.join(str(l.get('地板高', l.get('底', 0))) for l in floors),
                        上行梯数=' '.join(str(sum(bool(t.get('往上')) for t in l.get('楼梯',[]))) for l in floors),
                        同号室内=int(plan is not None), 登记门=int(uid in actual),
                        分类='', 入口资料='', 最近投影=0, 可测组合=0)
            ledger[key] = item
            if key == ('cherry','13566'):
                other = next(p for p in db.read('城外/房子/散屋/大房子.json') if p['编号'] == h['编号'])
                assert matching == ['outland/13566'] and pose == other['位置']
                assert other['体量'][0]['范围'] == h['体量'][0]['范围']
                assert other['里面'][0]['门'] != h['里面'][0]['门']
                item.update(分类='缺设计', 入口资料='与城外13566同址，门位与屋顶不一致，待定唯一版本')
                continue
            if not floors:
                item.update(分类='无室内层', 入口资料='图纸里面为空')
                continue
            if r['原因'] == 'unmapped':
                assert doors and slug in {'cherry','coast','maple','oldcity'}
                item.update(分类='需接入游戏', 入口资料='图纸有门及室内')
                if not plan:
                    # Group IDs may already have other wings. Never substitute a
                    # neighbouring building or silently relabel a missing plan.
                    assert not any(math.dist(coord, p[1:4:2]) < .05 for p in index.values())
                    continue
            assert plan and plan[11] == len(floors)
            assert np.allclose(plan[1:6], [coord[0], pose['一楼地板海拔'], coord[1], *pose['往右']],
                               rtol=0, atol=.001), (key, plan, pose)
            if key == ('star', '1330702'):
                item.update(分类='空中楼层', 入口资料='车站13307转接玻璃电梯')
                continue
            if floors[0].get('地板高', 0) > 0:
                item.update(分类='高架首层', 入口资料=f"高出基础{floors[0]['地板高']}米，需另走外梯")
                continue
            if not doors and '体量' in h and not h['体量'][0]['屋顶']:
                item.update(分类='残垣', 入口资料='图纸无屋顶及门扇，四面敞开')
                continue
            if roads is None:
                roads = db.roads('散屋' if slug == 'outland' else area)
            poly = footprint(floors[0])
            interiors[key] = plan, poly
            inputs = []
            gates = [e[:8] for e in entries if e[0] == uid] if uid in actual else []
            if not gates:
                gates = list(thresholds(h, plan))
            for gate in gates:
                starts = [p for p in walk.starts(gate, roads)
                          if math.dist(p,gate[1:4:2]) <= 70 and not poly.covers(local(plan,*p))]
                if starts:
                    inputs.append([gate[1:], starts])
            if not inputs:
                # A road behind the building is still a street. Do not reverse
                # the door or spawn halfway up the hill to make a route pass.
                item['最近投影'] = 1
                for gate in gates:
                    pt = sh.Point(gate[1], gate[3])
                    line = roads.geometries[roads.nearest(pt)]
                    projected = line.interpolate(line.project(pt))
                    if not poly.covers(local(plan, projected.x, projected.y)):
                        inputs.append([gate[1:], [list(projected.coords[0])]])
            inputs.sort(key=lambda pair: math.dist(pair[0][0:3:2], pair[1][0]))
            item.update(分类='新接入' if r['原因']=='unmapped' else '开口' if doors else '敞面',
                        入口资料=' '.join(d['式'] for d in doors) or '无墙，按敞开边界取样',
                        可测组合=sum(len(p[1]) for p in inputs))
            if inputs:
                routes[key] = dict(slug=slug, id=uid, use=r['用途'], name=r['名称'],
                                   storeys=plan[11], gates=inputs,
                                   flights=walk.stairs(slug,plan,plans,banks))
        plans.fp.close()
    return ledger, routes, interiors


def inventory():
    walk.REV = REV
    db = walk.Source()
    banks = {label:walk.Pack(name) for label,name in [
        ('park','terrain/rooms/decor/park.bin'), ('stair','town/stair_fixes.bin'),
        ('entry','town/entry_rooms.bin'), ('lift','terrain/places/star_lift.bin')]}
    try:
        return resolve(db, banks)
    finally:
        db.close()
        for bank in banks.values():
            bank.fp.close()


def select(route, g, i):
    gate, starts = route['gates'][g]
    return dict(route, gates=[[gate, [starts[i]]]], alt=[g, i])


def execute(root, trials, godot):
    work = []
    for i in range(0,len(trials),20):
        folder = root/f'{i//20:03d}'
        folder.mkdir(parents=True, exist_ok=True)
        part = trials[i:i+20]
        data = json.dumps(part, ensure_ascii=False, separators=(',',':')).encode()
        dest = folder/'routes.json'
        if dest.exists() and dest.read_bytes() != data:
            raise ValueError('Changed inputs. Use a fresh folder')
        dest.write_bytes(data)
        work.append((folder,len(part)))
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(lambda job: run(job, godot), work))
    return work


def alternatives(route):
    # Try a new opening before retrying the positions along the same road.
    for s in range(4):
        for g, (_, points) in enumerate(route['gates']):
            if s < len(points):
                yield select(route, g, s)


def collect(work, interiors):
    digest = hashlib.sha256(SCRIPT.read_bytes()).hexdigest()
    for folder, n in work:
        metrics = json.loads((folder/'metrics.json').read_bytes())
        assert metrics['script'] == digest and metrics['total'] == n
        routes = json.loads((folder/'routes.json').read_bytes())
        logs = (folder/'godot.log').read_text(encoding='utf8')
        assert not any(msg in logs for msg in ('WARNING:', 'ERROR:'))
        with (folder/'paths.jsonl').open(encoding='utf8') as fp:
            for row, route, raw in zip(table(folder/'walk.csv'), routes, fp, strict=True):
                slug, uid, visits, detail, path = json.loads(raw)
                key = slug, uid
                assert key == (row['area'],row['id']) == (route['slug'],route['id'])
                assert int(row['steps']) == max(len(path)-1, 0)
                plan, poly = interiors[key]
                passed = row['result'] == 'pass'
                horiz = rise = gap = ''
                if passed:
                    assert len(visits) == int(row['reached']) == int(row['storeys']) == plan[11]
                    assert visits == sorted(set(visits)) and visits[-1] < len(path)
                    pts = np.array(path)
                    delta = np.diff(pts, axis=0)
                    horiz = max(np.hypot(delta[:,0],delta[:,2]))
                    rise = max(abs(delta[:,1]))
                    gap = np.linalg.norm(pts[0]-pts[-1])
                    assert horiz <= .053 and rise <= .29701 and gap <= .0101
                    assert math.dist(pts[0,::2], route['gates'][0][1][0]) <= .005
                    if len(visits) == 1:
                        x, _, z = path[visits[0]]
                        if not poly.covers(local(plan,x,z)):
                            passed = False
                            detail = 'visit_outside'
                    horiz, rise, gap = [round(float(v),6) for v in (horiz,rise,gap)]
                yield key, dict(**row, verified=int(passed), gate=route['alt'][0],
                                street=route['alt'][1], max_horizontal=horiz,
                                max_vertical=rise, return_gap=gap, detail=detail,
                                batch=folder.parent.name+'/'+folder.name)


def survey(routes, interiors, out, godot, count):
    attempts = []
    chosen = {}
    remaining = {key:list(alternatives(r)) for key,r in routes.items()}
    for i in [*range(min(count,5)), *range(5, count, 6)]:
        trials = [trial for key, rows in remaining.items()
                  if not chosen.get(key, {}).get('verified')
                  for trial in rows[i:min(count, i+(1 if i<5 else 6))]]
        if not trials:
            break
        work = execute(out/f'try{i:02}', trials, godot)
        for key, row in collect(work, interiors):
            attempts.append(row)
            if key not in chosen or (row['verified'] and not chosen[key]['verified']):
                chosen[key] = row
        print('Round',i,'tested',len(trials),'total verified',sum(r['verified'] for r in chosen.values()),flush=True)
    return attempts, chosen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work', type=Path, help='Fresh scratch directory')
    parser.add_argument('--godot', required=True)
    parser.add_argument('--report', type=Path, help='Export the winning routes and evidence')
    parser.add_argument('--confirm', type=Path, help='Replay a previous routes.json without searching')
    args = parser.parse_args()
    ledger, routes, interiors = inventory()
    work = args.work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    if args.confirm:
        trials = json.loads(args.confirm.read_bytes())
        keys = [(r['slug'],r['id']) for r in trials]
        assert len(set(keys)) == len(keys) and set(keys) <= set(routes)
        for key, trial in zip(keys,trials):
            assert select(routes[key],*trial['alt']) == trial, key
        jobs = execute(work/'replay',trials,args.godot)
        evidence = [r for k,r in collect(jobs, interiors)]
        save(work/'confirmation.csv',evidence)
        print('Replayed',len(evidence),'verified',sum(r['verified'] for r in evidence))
        return
    chosen, attempts = {}, []
    batches = []
    for label, prefix, limit in [('original', work, 11), ('nearest',work/'nearest',2),
                                 ('public',work/'public_verified',4)]:
        def subset_name(row):
            if row['最近投影']:
                return 'nearest'
            return 'public' if row['分类']=='新接入' else 'original'
        subset = {k:r for k,r in routes.items() if subset_name(ledger[k])==label}
        if not subset:
            continue
        samples, results = survey(subset, interiors, prefix, args.godot, limit)
        chosen.update(results)
        for r in samples:
            r['batch'] = label + '/' + r['batch']
        attempts.extend(samples)
        for batch in sorted({r['batch'] for r in samples}):
            folder = prefix / batch.split('/',1)[1]
            raw = json.loads((folder/'metrics.json').read_bytes())
            batches.append(dict(raw, batch=batch, inputs=hashlib.sha256((folder/'routes.json').read_bytes()).hexdigest()))
    assert len(routes) == len(chosen)
    counts = Counter((r['area'],r['id']) for r in attempts)
    winners = []
    outputs = {(r['地区'], r['编号']):r['通行层']
               for r in table(walk.DOC/'round19/public/sites.csv')}
    assert len(outputs) == 189
    for name in ('public2','public2/school'):
        extra = walk.DOC/'round19'/name/'sites.csv'
        if extra.exists():
            outputs.update({(r['地区'],r['编号']):r['通行层'] for r in table(extra)})
    assert {k for k,v in outputs.items() if v=='已接入'} == {
        k for k,r in ledger.items() if r['分类']=='新接入'}
    for key, r in ledger.items():
        r['接入检查'] = outputs.get(key,'')
        best = chosen.get(key)
        if best:
            winners.append(select(routes[key],best['gate'],best['street']))
        r.update(实测次数=counts[key],
                 结果=('通过' if best['verified'] else '待查') if best else '未测',
                 最佳记录=best['batch'] if best else '',
                 原因或限制=(best['detail'] if best['result']=='pass' else best['reason']) if best else
                 ('未取到道路起点' if key in interiors else r['入口资料']))
    print(Counter((r['分类'],r['结果']) for r in ledger.values()))
    if args.report:
        target = args.report
        target.mkdir(exist_ok=True, parents=True)
        save(target/'ledger.csv', list(ledger.values()))
        save(target/'attempts.csv', attempts)
        save(target/'walk.csv', [chosen[k] for k in ledger if k in chosen])
        save(target/'batches.csv',batches)
        dump(target/'routes.json', winners)


if __name__ == '__main__':
    main()

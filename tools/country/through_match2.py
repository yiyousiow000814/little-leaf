"""Recheck the previous round19 routes after public2 adds more entrances.

Nothing is moved. Only alternative access from real #740 road lines is
considered. Run from repository root with a fresh scratch folder.
"""
import argparse
import hashlib
import json
import math
from collections import Counter
from pathlib import Path

import shapely as sh

import through_match as tt

ROOT = tt.walk.DOC / 'round19'


def identity(r):
    return r['area'], r['id']


def trials_from_file(path, routes):
    rows = json.loads(path.read_bytes())
    keys = [(r['slug'], r['id']) for r in rows]
    assert len(keys) == len(set(keys))
    for key, row in zip(keys, rows):
        assert tt.select(routes[key], *row['alt']) == row, key
    return rows


def street_alternatives(routes, ledger, interiors):
    """Append one alternative street per gate. Never change an original index."""
    db = tt.walk.Source()
    current = None
    try:
        for key, route in routes.items():
            row = ledger[key]
            area = '散屋' if key[0]=='outland' else row['设计档'].split('/')[0]
            if current != area:
                current = area
                roads = db.roads(area)
            plan, poly = interiors[key]
            for gate, starts in route['gates']:
                p = sh.Point(gate[0], gate[2])
                if p.distance(sh.Point(starts[0])) > 70:
                    continue
                samples = []
                for idx in roads.query(p, predicate='dwithin', distance=70.):
                    line = roads.geometries[idx]
                    d = line.project(p)
                    for delta in (0., -6., 6., -12., 12.):
                        q = line.interpolate(max(0.,d+delta))
                        xy = list(q.coords[0])
                        if min(math.dist(s,xy) for s in starts)<1.5:
                            continue
                        length = q.distance(p)
                        if length<1. or length>70. or poly.covers(tt.local(plan,*xy)):
                            continue
                        # Prefer a different approach road rather than a tiny
                        # displacement along the same obstructed frontage.
                        existing = min(line.distance(sh.Point(s)) for s in starts)
                        samples.append((length+(9 if existing<.2 else 0), xy))
                if samples:
                    starts.append(min(samples)[1])
    finally:
        db.close()


def supplement(routes, ledger, chosen, attempts):
    # One more actual street when the initial approach or return failed.
    # A different starting point cannot cure a blocked stair or a dog-sized
    # doorway. Keep those failures explicit.
    tried = {(r['area'],r['id'],int(r['gate']),int(r['street'])) for r in attempts}
    tried.update((r['area'],r['id'],int(r['gate']),int(r['street']))
                 for r in tt.table(ROOT/'matching/attempts.csv'))
    result = []
    for key, row in chosen.items():
        if row['verified'] or row['stage'] not in ('street','return','entry') or ledger[key]['用途']=='狗屋':
            continue
        route = routes[key]
        moves = []
        for g,(gate, starts) in enumerate(route['gates']):
            for i, point in enumerate(starts):
                if (*key,g,i) in tried:
                    continue
                distance = math.dist(gate[0:3:2],point)
                if distance <= 70:
                    moves.append((i<len(starts)-1, distance, g, i))
        if moves:
            _,_,g,i = min(moves)
            result.append(tt.select(route,g,i))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work', type=Path)
    parser.add_argument('--godot', required=True)
    parser.add_argument('--report', type=Path)
    parser.add_argument('--confirm', type=Path)
    args = parser.parse_args()
    out = args.work.resolve()
    out.mkdir(exist_ok=True, parents=True)
    tt.REV = 'fcb84282189b6f5a164e5988619fcac5545e4450'
    ledger, routes, interiors = tt.inventory()
    if args.confirm:
        street_alternatives(routes, ledger, interiors)
        trials = trials_from_file(args.confirm, routes)
        jobs = tt.execute(out/'confirm',trials,args.godot)
        rows = [r for k,r in tt.collect(jobs,interiors)]
        tt.save(out/'confirmation.csv',rows)
        print('Replayed',len(rows),'verified',sum(r['verified'] for r in rows))
        return
    status = {}
    latest = set()
    for name in ['public','public2']:
        for r in tt.table(ROOT/name/'sites.csv'):
            key = r['地区'],r['编号']
            status[key] = r['通行层']
            if name=='public2' and r['通行层']=='已接入':
                latest.add(key)
    assert len(status)==189 and len(latest)==37
    new = {k:r for k,r in routes.items() if k in latest}
    old = trials_from_file(ROOT/'matching/routes.json', routes)
    prior = {identity(r):r for r in tt.table(ROOT/'matching/walk.csv')}
    assert set(prior)=={(r['slug'],r['id']) for r in old}
    assert len(old)==155 and set(prior).isdisjoint(latest)
    selected = set(prior) | latest
    assert selected <= set(routes)
    school_row, = tt.table(ROOT/'public2/school/sites.csv')
    school = school_row['地区'], school_row['编号']
    assert school==('coast','2232') and school_row['通行层']=='已接入'
    assert school in routes and len(routes[school]['flights']) == 2
    selected.add(school)
    status[school] = '已接入（三段共用，按左段索引）'
    assert len(selected)==193 and set(routes)==selected
    attempts, chosen = tt.survey(new, interiors, out/'added', args.godot, 4)
    for r in attempts:
        r['batch'] = 'added/' + r['batch']
    repeat = []
    for key, row in tt.collect(tt.execute(out/'repeat',old,args.godot), interiors):
        chosen[key] = row
        attempts.append(row)
        before = prior[key]
        repeat.append(dict(area=key[0], id=key[1], batch=row['batch'],
                           previous=before['verified'], current=row['verified'],
                           previous_stage=before['stage'], stage=row['stage'],
                           previous_reason=before['reason'], reason=row['reason'],
                           previous_steps=before['steps'], steps=row['steps']))
    assert len(chosen)==192
    street_alternatives(routes, ledger, interiors)
    extra = [tt.select(routes[school], 0, 0)]
    extra.extend(supplement(routes,ledger,chosen,attempts))
    for key, row in tt.collect(tt.execute(out/'alternate',extra,args.godot), interiors):
        attempts.append(row)
        if key not in chosen or row['verified']:
            chosen[key] = row
    # Where no route passes, retain the most advanced failed probe for
    # diagnosis. Never promote a partial visit to a successful round trip.
    def progress(row):
        return (row['verified'], int(row['reached']),
                row['stage']=='return', row['stage']!='street')
    for r in attempts:
        key = identity(r)
        if progress(r)>progress(chosen[key]):
            chosen[key] = r
    print('Previous vs current',Counter((int(r['previous']),r['current']) for r in repeat))
    counts = Counter(identity(r) for r in attempts)
    winners = []
    for key, r in ledger.items():
        r['接入检查'] = status.get(key,'')
        best = chosen.get(key)
        if best:
            winners.append(tt.select(routes[key],best['gate'],best['street']))
            r['可测组合'] = sum(len(points) for gate,points in routes[key]['gates'])
        r.update(实测次数=counts[key], 组='新增37' if key in latest else '复跑155' if key in prior else '海风小学' if key==school else '',
                 结果=('通过' if best['verified'] else '待查') if best else '未测',
                 最佳记录=best['batch'] if best else '',
                 原因或限制=(best['detail'] if best['result']=='pass' else best['reason']) if best else
                 (r['接入检查'] if r['分类']=='需接入游戏' else r['入口资料']))
    print(Counter((r['组'],r['结果']) for r in ledger.values()))
    batches = []
    for batch in sorted({r['batch'] for r in attempts}):
        folder = out / batch
        raw = json.loads((folder/'metrics.json').read_bytes())
        assert raw['script']==hashlib.sha256(tt.SCRIPT.read_bytes()).hexdigest()
        batches.append(dict(raw, batch=batch, inputs=hashlib.sha256((folder/'routes.json').read_bytes()).hexdigest()))
    assert sum(b['total'] for b in batches)==len(attempts)
    if args.report:
        target = args.report
        target.mkdir(exist_ok=True,parents=True)
        tt.save(target/'ledger.csv',list(ledger.values()))
        tt.save(target/'walk.csv',[chosen[k] for k in ledger if k in chosen])
        tt.save(target/'attempts.csv',attempts)
        tt.save(target/'batches.csv',batches)
        tt.save(target/'repeat.csv',repeat)
        tt.dump(target/'routes.json',winners)


if __name__ == '__main__':
    main()

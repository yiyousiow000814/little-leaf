"""Re-test the two harbour lights by walking along their actual breakwaters.

Run after through_match2.py, with a new scratch folder. No world geometry or
collision override. Reuses its gate, stairs and normal walk/return verifier.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import shapely as sh

import through_batches as batches
import through_match as tt
from through_match2 import identity, ROOT


# Targets on the actual quay top. The north path meets an inclined access
# ramp first. Do not place a flat-height target in the middle of that ramp.
LEGS = {
    '2332': [(11152,10120), (11171,10124), (11192,10131.5), (11218,10144),
             (11239,10157.5), (11260.5,10174), (11273,10187), (11288.5,10209),
             (11298,10226), (11308,10253), (11314,10273), (11319.5,10300),
             (11322.4,10330), (11323,10350), (11321.5,10372), (11318,10400),
             (11315,10410.5)],
    '2333': [(11108,10603), (11092,10622), (11072.4,10627.5), (11071.5,10631.9),
             (11090,10640.5), (11115,10647.5), (11141,10652.8), (11156,10654),
             (11171,10653.5), (11188,10652), (11204,10648.5), (11219,10644),
             (11232,10637.4), (11246,10627.6), (11256,10619), (11265,10610),
             (11271,10601), (11277,10588), (11280,10578)],
}


def guided(routes):
    db = tt.walk.Source()
    try:
        parcels = db.read('旧城区/地图/地块.geojson')['features']
        streets = db.read('旧城区/地图/道路.geojson')['features']
        north, = [f['geometry']['coordinates'][-1] for f in streets
                  if f['properties'].get('name')=='防波堤小径']
        roads = db.roads('旧城区')
        quays = [sh.geometry.shape(f['geometry']) for f in parcels
                 if f['properties']['kind']=='quay']
    finally:
        db.close()
    tests, decks = [], {}
    for uid, legs in LEGS.items():
        key = ('oldcity',uid)
        row = tt.select(routes[key],0,0)
        gate, starts = row['gates'][0]
        if uid=='2332':
            starts[0] = north
        start = starts[0]
        assert min(sh.Point(start).distance(line) for line in roads.geometries)<.005
        quay, = [q for q in quays if q.covers(sh.Point(gate[0],gate[2]))]
        line = sh.LineString([start,*legs])
        assert quay.covers(line)
        # Guiding points are for the original grid planner, never teleports.
        via = list(sh.segmentize(line,3.).coords)[1:]
        if uid=='2332':
            via = [legs[0], *list(sh.segmentize(sh.LineString(legs),3.).coords)[1:]]
        row['quay'] = via
        tests.append(row)
        decks[key] = quay
    return tests, decks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work', type=Path)
    parser.add_argument('--godot', required=True)
    parser.add_argument('--source', type=Path, default=ROOT/'matching2')
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    tt.REV = 'fcb84282189b6f5a164e5988619fcac5545e4450'
    _, routes, interiors = tt.inventory()
    tests, decks = guided(routes)
    runner = tt.SCRIPT
    original = {identity(r):r for r in tt.table(args.source/'walk.csv')}
    ledger = {(r['地区'],r['编号']):r for r in tt.table(args.source/'ledger.csv')}
    assert len(ledger)==306 and len(original)==193
    # Hard-bind the re-run to the exact two unresolved records.
    for key in decks:
        assert original[key]['verified']=='0' and original[key]['stage']=='street'
    try:
        batches.SCRIPT = tt.SCRIPT = Path(__file__).with_suffix('.gd').resolve()
        work = args.work.resolve()
        jobs = tt.execute(work/'quay', tests, args.godot)
        results = dict(tt.collect(jobs,interiors))
    finally:
        batches.SCRIPT = tt.SCRIPT = runner
    folder = jobs[0][0]
    assert set(results)==set(decks)
    metrics = json.loads((folder/'metrics.json').read_bytes())
    metrics['base_script'] = hashlib.sha256(runner.read_bytes()).hexdigest()
    metrics['routes'] = hashlib.sha256((folder/'routes.json').read_bytes()).hexdigest()
    metrics['source'] = tt.REV
    paths = (folder/'paths.jsonl').read_text(encoding='utf8').splitlines()
    checks = []
    for raw, trial in zip(paths,tests,strict=True):
        area,uid,visits,detail,path = json.loads(raw)
        key = area,uid
        assert key==(trial['slug'],trial['id'])
        row = results[key]
        if not row['verified']:
            raise ValueError((key,row['reason'],detail))
        pts = np.array(path)
        assert len(visits)==4 and pts[:,1].min()>=1.549
        assert decks[key].covers(sh.LineString(pts[:,::2]))
        checks.append(dict(area=area,id=uid,steps=len(path)-1,
                           floor_y=' '.join(f'{pts[i,1]:.4f}' for i in visits),
                           min_y=round(float(pts[:,1].min()),6),
                           max_y=round(float(pts[:,1].max()),6),outside=0))
        original[key] = row
        ledger[key].update(结果='通过',最佳记录=row['batch'],原因或限制='',
                           实测次数=int(ledger[key]['实测次数'])+1)
    print('Current unique passed:',sum(int(r['verified']) for r in original.values()))
    if args.report:
        target = args.report
        target.mkdir(exist_ok=True, parents=True)
        tt.save(target/'walk.csv', list(results.values()))
        tt.save(target/'checks.csv',checks)
        tt.save(target/'current.csv', list(original.values()))
        tt.save(target/'ledger.csv', list(ledger.values()))
        tt.dump(target/'routes.json',tests)
        tt.dump(target/'metrics.json',metrics)


if __name__ == '__main__':
    main()

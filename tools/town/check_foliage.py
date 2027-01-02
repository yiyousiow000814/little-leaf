"""Compare the playable cutouts against all available wild-tree surveys."""
from pathlib import Path
from collections import Counter
import argparse
import csv
import hashlib
import json
import math
import sys

GAME = Path(__file__).resolve().parents[2]/'game'


def audit(source):
    sys.path.insert(0,str(GAME.parent/'tools'/'wheat'))
    import survey as village_survey
    towns = GAME/'town'
    wheat = GAME/'wheat'
    locations = {}
    for file in sorted([*towns.glob('*/earth.json'), *wheat.glob('*/village.json'), wheat/'village.json']):
        village = file.stem == 'village'
        meta = json.loads(file.read_bytes())
        name = '麦丘村' if file.parent == wheat else meta['place']
        data = meta if village else json.loads((file.parent/'leaves.json').read_bytes())
        checksum = meta.get('exterior_source') if village else meta.get('survey',{}).get('野树.csv')
        coords = {}
        for row in data['trees']:
            x,y,r = (row[0],row[2],row[3]) if village else (row[0],row[1],row[5])
            assert all(math.isfinite(n) for n in [*row[:3],r]) and r>0,(name,row)
            coords.setdefault((x,y),[]).append(r)
        if name in locations:
            raise ValueError(f'Duplicate area {name}')
        locations[name] = file.parent.name,village,checksum,coords,data['wild'],data.get('merged_wild',[])

    for survey in sorted(source.glob('*/地图/野树.csv')):
        name = survey.parent.parent.name
        digest = hashlib.sha256(survey.read_bytes()).hexdigest()
        with survey.open(encoding='utf-8-sig') as f:
            requested = [(float(r['x']),float(r['y']),float(r['树冠半径'])) for r in csv.DictReader(f)]
        if name not in locations:
            yield [name,'',len(requested),0,0,len(requested),0,'待建场景',digest]
            continue
        slug,village,checksum,coords,wild,merged = locations[name]
        shared = Counter(tuple(row[:2]) for row in merged)
        missing = changed = 0
        for x,y,r in requested:
            if not coords.get((x,y)):
                missing += 1
            elif shared[x,y]:
                shared[x,y] -= 1
            else:
                radii = coords[x,y]
                best = min(radii,key=lambda v:abs(r-v))
                radii.remove(best)
                if abs(r-best) > .0051:
                    changed += 1
        # The seven farming villages hash the entire source bundle, including 野树.csv.
        target = village_survey.load(source/name)[2] if village else digest
        ok = checksum == target and wild+len(merged)==len(requested) and not (missing or changed or any(shared.values()))
        yield [name,slug,len(requested),wild,len(merged),missing,changed,'匹配' if ok else '需复查',digest]


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('source',type=Path)
    cli.add_argument('report',type=Path)
    args = cli.parse_args()
    rows = list(audit(args.source))
    with args.report.open('w',newline='',encoding='utf-8-sig') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['地区','场景','野树记录','独立野树','同点共用','缺少坐标','冠半径差异','核对','野树表SHA256'])
        writer.writerows(rows)
    print(Counter(r[-2] for r in rows),[sum(col) for col in list(zip(*rows))[2:7]])
    if not rows or any(row[-2]!='匹配' for row in rows):
        raise SystemExit(1)

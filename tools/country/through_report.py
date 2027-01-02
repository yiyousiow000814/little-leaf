"""Verify continuous path logs from through_walk.gd and summarize checks by batch."""
import argparse
import csv
import json
import math
import itertools
from pathlib import Path


def read(run, output):
    routes = {(r["slug"], r["id"]): r for r in json.loads((run/"routes.json").read_bytes())}
    with (run/"walk.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    with (run/"paths.jsonl").open(encoding='utf8') as stream:
        for row, line in itertools.zip_longest(rows, stream):
            assert row and line
            slug, key, visits, detail, points = json.loads(line)
            assert row['area'] == slug and row['id'] == key
            assert len(visits) == int(row['reached'])
            assert max(0,len(points)-1) == int(row['steps'])
            width = max((math.hypot(b[0]-a[0], b[2]-a[2]) for a,b in zip(points,points[1:])), default=0.)
            rise = max((abs(b[1]-a[1]) for a,b in zip(points,points[1:])),default=0.)
            # Float32 map coordinates at 25 km have a 1.95 mm quantum.
            assert width <= .053 and rise <= .29701
            if row['result'] != 'pass':
                continue
            miss = math.dist(points[0], points[-1])
            assert len(visits) == int(row['storeys']) and miss <= .01 and not detail
            prev = -math.inf
            for i, k in enumerate(visits,1):
                a,b,c = points[k]
                assert b > prev
                output.writerow([slug,key,routes[slug,key]['use'],i,k,*(f"{p:.4f}" for p in (a,c,b,width,miss))])
                prev = b
    return rows


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    jobs=sorted(args.folder.glob('*/metrics.json'))
    rows=[]
    with (args.out/'floors.csv').open('w',encoding='utf-8-sig',newline='') as f:
        t=csv.writer(f,lineterminator='\n')
        t.writerow(["地区","房子","用途","楼层","步序","东","南","高","本栋最大水平步长","回程偏差"])
        if jobs:
            with (args.out/'batches.csv').open('w',newline='') as m:
                w=csv.DictWriter(m,['batch','script','seconds','total','passes'],lineterminator='\n')
                w.writeheader()
                for job in jobs:
                    w.writerow(json.loads(job.read_bytes()))
                    for r in read(job.parent,t):
                        r['batch']=job.parent.name
                        rows.append(r)
        else:
            rows=read(args.folder,t)
    with (args.out/'walk.csv').open('w',newline='') as f:
        w=csv.DictWriter(f, list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    passed=[r for r in rows if r['result']=='pass']
    print('walks',len(rows),'passes',len(passed),'floors',sum(int(r['reached']) for r in passed),
          'steps',sum(int(r['steps']) for r in passed),'metres',sum(float(r['metres']) for r in passed))


if __name__=='__main__':
    main()

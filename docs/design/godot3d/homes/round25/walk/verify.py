"""Validate every recorded footprint. Pass a batch folder for a raw run."""
from pathlib import Path
import csv
import gzip
import json
import sys

import numpy as np

base = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
routes = json.loads((base/'routes.json').read_bytes())
with (base/'walk.csv').open(encoding='utf8') as f:
    rows = list(csv.DictReader(f))
if (base/'paths.jsonl.gz').exists():
    raw = gzip.decompress((base/'paths.jsonl.gz').read_bytes())
else:
    raw = (base/'paths.jsonl').read_bytes()
paths = [json.loads(line) for line in raw.splitlines()]
assert len(set(r['id'] for r in routes)) == len(routes) == len(rows) == len(paths)
count = 0
bad = []
summary = []
for route,row,(area,key,indices,detail,xyz) in zip(routes,rows,paths,strict=True):
    assert area == route['slug'] == row['area'] == 'leaf'
    assert key == route['id'] == row['id']
    assert len(indices) == int(row['reached'])
    assert int(row['storeys']) == route['storeys'] == 1 + len(route['flights'])
    if row['result'] != 'pass':
        print(key,row['stage'],row['reason'],detail)
        bad.append(key)
        continue
    assert not detail and row['stage']=='return' and not row['reason']
    assert len(indices)==route['storeys'] and np.all(np.diff(indices)>0)
    p = np.array(xyz)
    assert len(p)==int(row['steps'])+1
    gate,starts = route['gates'][0]
    assert np.min(np.linalg.norm(np.array(starts)-p[0,[0,2]],axis=1))<.002
    delta = np.diff(p,axis=0)
    horizontal = np.linalg.norm(delta[:,[0,2]],axis=1).max()
    vertical = np.abs(delta[:,1]).max()
    end = np.linalg.norm(p[0]-p[-1])
    assert horizontal<=.053 and vertical<=.29701 and end<=.0101,(key,horizontal,vertical,end)
    levels = p[indices,1]
    expected = gate[1]+np.array([0]+[flight[-1][1] for _,flight in route['flights']])
    error = np.abs(expected-levels).max()
    assert error<.025,(key,expected,levels)
    # A correct endpoint can still hide a drop to terrain in a tiny
    # paving seam, or a one-step spike from the legacy exterior.
    dy = delta[:,1]
    events = np.flatnonzero((dy[:-1]*dy[1:]<0) &
                            (np.minimum(abs(dy[:-1]),abs(dy[1:]))>.05))
    for j in events:
        print('check',key,int(j+1),p[j+1].round(4),dy[j:j+2].round(4))
    if events.size:
        bad.append(key)
    plane = (p[:,[0,2]]-np.array([gate[0],gate[2]])) @ np.array([gate[4],-gate[3]])
    assert plane[0]<-1. and plane[indices[0]]>.69 and plane[-1]<-1.
    count += len(indices)
    summary.append([key,*[round(float(v),5) for v in [horizontal,vertical,end,error]],
                    ' '.join(f'{v:.3f}' for v in levels)])
if not bad:
    print(len(rows),'round trips',count,'floors',sum(int(row['steps'])for row in rows),
          'steps',round(sum(float(row['metres']) for row in rows),3),'metres')
    print('max step xz / y, return / level error',np.max(np.asarray([r[1:5]for r in summary]),axis=0))
else:
    sys.exit(str(bad))

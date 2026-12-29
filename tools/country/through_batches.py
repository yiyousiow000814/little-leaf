"""Run through_walk.gd in bounded, independently reproducible district batches.
The output folder must already have routes.json and inventory.csv from through_walk.py.
No editor import or save profile is shared between workers.
"""
import argparse
import collections
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = Path(__file__).with_name('through_walk.gd').resolve()


def category(use, source):
    if re.search('棚|小祠|小仓|土仓|放水泵|放锄头|停车$', use):
        return 'auxiliary'
    if use in ('住家','住宅楼','公寓') or ('人家' in use and '店' not in use):
        return 'residence'
    if '大房子' in source or '公共房子' in source:
        return 'public'
    return 'shop_or_other'


def prepare(root, size):
    with (root/'inventory.csv').open(encoding='utf-8-sig') as stream:
        rows = {(r['area'],r['id']):r for r in csv.DictReader(stream)}
    groups = collections.defaultdict(list)
    report = collections.Counter()
    for key,row in rows.items():
        row['category'] = category(row['use'],row['source'])
        report[row['area'],row['category'],row['input']] += 1
    for route in json.loads((root/'routes.json').read_bytes()):
        key = route['slug'],route['id']
        label = rows[key]['category']
        if label != 'auxiliary' and (label != 'residence' or key[0]=='star'):
            groups[label].append(route)
    jobs = []
    for label in ['public','shop_or_other','residence']:
        routes = groups[label]
        # Keep adjacent lots in the same stream. Start with several different
        # districts before visiting the longest streets.
        def order(item):
            x,z = (item['gates'][0][0][i] for i in (0,2)) if item['gates'] else (0,0)
            return (item['slug'],int(x//100),int(z//100),item['id'])
        routes.sort(key=order)
        for i in range(0,len(routes),size):
            batch = routes[i:i+size]
            name = '%04d-%s-%s'%(len(jobs),label,batch[0]['slug'])
            folder = root/name
            folder.mkdir(exist_ok=True)
            content = json.dumps(batch,ensure_ascii=False,separators=(',',':')).encode()
            config = folder/'routes.json'
            if config.exists() and config.read_bytes()!=content:
                raise ValueError('Batch changed. Use a new folder for the new inputs.')
            config.write_bytes(content)
            jobs.append((folder,len(batch)))
            for item in batch:
                rows[item['slug'],item['id']]['batch']=name
    with (root/'index.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        w=csv.DictWriter(stream,['area','id','use','name','levels','input','source','category','batch'],lineterminator='\n')
        w.writeheader()
        w.writerows(rows.values())
    print(collections.Counter({label:len(group) for label,group in groups.items()}),len(jobs),'batches',flush=True)
    return jobs


def run(job, godot):
    folder,n=job
    stamp=time.perf_counter()
    env=dict(os.environ,APPDATA=str(folder/'profile'),LOCALAPPDATA=str(folder/'local'))
    for k in ('APPDATA','LOCALAPPDATA'):
        Path(env[k]).mkdir(exist_ok=True)
    cmd=[godot,'--headless','--fixed-fps','60','--path',str(ROOT/'game'),'--script',str(SCRIPT),'--',str(folder)]
    # Never silently substitute a previously collected sample.
    if (folder/'metrics.json').exists():
        return
    script=hashlib.sha256(SCRIPT.read_bytes()).hexdigest()
    with (folder/'godot.log').open('wb') as stdout:
        status=subprocess.run(cmd,env=env,stdout=stdout,stderr=subprocess.STDOUT).returncode
    elapsed=time.perf_counter()-stamp
    with (folder/'walk.csv').open() as stream:
        rows=list(csv.DictReader(stream))
    if status or len(rows)!=n or b'SCRIPT ERROR' in (folder/'godot.log').read_bytes():
        raise RuntimeError(folder)
    data=dict(batch=folder.name,script=script,seconds=round(elapsed,3),total=n,
              passes=sum(r['result']=='pass' for r in rows))
    (folder/'metrics.json').write_text(json.dumps(data),encoding='utf8')
    print(data,flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--godot')
    parser.add_argument('--size',type=int,default=24)
    parser.add_argument('--workers',type=int,choices=range(1,5),default=1)
    parser.add_argument('--start',type=int,default=0)
    parser.add_argument('--stop',type=int)
    args=parser.parse_args()
    root=args.root.resolve()
    jobs=prepare(root,args.size)
    if not args.godot:
        return
    with ThreadPoolExecutor(args.workers) as pool:
        work=[pool.submit(run,j,args.godot) for j in jobs[args.start:args.stop]]
        for task in as_completed(work):
            task.result()


if __name__=='__main__':
    main()

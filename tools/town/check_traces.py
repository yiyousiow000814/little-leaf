"""Check the streamed local trace bank without Godot or the source map.

python tools/town/check_traces.py [--against git-revision]
"""
from argparse import ArgumentParser
import csv
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
import subprocess
import zlib

import numpy as np

ROOT=Path(__file__).resolve().parents[2]
DIR=ROOT/'game/town/traces'


def check(against=None,report=None):
    def read(path):
        return json.loads(path.read_bytes())

    def old(path):
        rel=path.relative_to(ROOT).as_posix()
        return subprocess.check_output(['git','show',f'{against}:{rel}'],cwd=ROOT)

    bank=(DIR/'marks.bin').read_bytes()
    index=read(DIR/'marks.json')
    if against:
        previous=old(DIR/'marks.bin')
        offsets=json.loads(old(DIR/'marks.json'))
        assert offsets.keys()<=index.keys()
    count=active=homes=added=new_homes=changed=peak=0
    expected=0
    for name,(offset,size,unpacked,vertices) in index.items():
        raw=zlib.decompress(bank[offset:offset+size])
        assert expected==offset and len(raw)==unpacked==vertices*40 and vertices%3==0,name
        assert np.isfinite(np.frombuffer(raw,'<f4')).all(),name
        expected+=size
        if against and name in offsets:
            start,length,*_=offsets[name]
            assert raw==zlib.decompress(previous[start:start+length]),name
    assert expected==len(bank)
    summary=ROOT/'docs/design/godot3d/homes/wheat/traces.csv'
    with summary.open(encoding='utf-8-sig') as file:
        rows=list(csv.reader(file))[1:]
    if report:
        with report.open(encoding='utf-8-sig') as notes:
            tally=Counter((line['地区'],line['进度']) for line in csv.DictReader(notes))
        assert {a for a,_ in tally} <= {row[0] for row in rows}
        assert {s for _,s in tally} <= {'已放置局部细节','待定位','待处理'}
        for row in rows:
            area,district=row[:2]
            counts=[tally[area,status] for status in ('已放置局部细节','待定位','待处理')]
            n=sum(len(plan) for plan in read(DIR/(district+'.json')).values())
            assert int(row[2])==sum(counts),area
            assert counts[0]<=n,(area,n)
            row[3:]=map(str,[*counts,n])
    for area,district,total,placed,missing,unknown,instances in rows:
        assert int(total)==int(placed)+int(missing)+int(unknown),area
        path=DIR/(district+'.json')
        plans=read(path)
        before=json.loads(old(path)) if against else {}
        with (DIR.parent/'interior_data'/(district+'.bin')).open('rb') as file:
            length=int.from_bytes(file.read(4),'little')
            ids={str(r[0]) for r in json.loads(file.read(length))}
        assert before.keys()<=plans.keys()<=ids,area
        assert plans.keys()<=read(DIR.parent/'furnish'/path.name).keys(),area
        assert int(instances)==sum(map(len,plans.values())),area
        homes+=len(plans)
        active+=bool(plans)
        changed+=bool(against and before!=plans)
        for number,items in plans.items():
            existing=before.get(number,[])
            assert items[:len(existing)]==existing,(area,number)
            for key,*coords in items:
                assert key in index and len(coords)==4 and all(map(math.isfinite,coords)),(area,number,key)
            count+=len(items)
            peak=max(peak,len(items))
            if against:
                added+=len(items)-len(existing)
                new_homes+=items!=existing
    if report:
        with summary.open('w',encoding='utf-8-sig',newline='') as file:
            out=csv.writer(file,lineterminator='\n')
            out.writerow(['地区','地区代号','说明条数','已放置','待定位','待处理','实例数'])
            out.writerows(rows)
        print('Notes:',[sum(int(row[i]) for row in rows) for i in range(2,6)])
    print(len(index),'meshes',len(bank),'bytes',sha256(bank).hexdigest())
    print(active,'/',len(rows),'districts',homes,'homes',count,'instances, max',peak,'per home')
    if against:print(changed,'districts,',new_homes,'homes,',added,'added, all earlier meshes and transforms unchanged')


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('--against')
    parser.add_argument('--report',type=Path,help='Regenerate the district summary from the full bake CSV after checking the bank')
    args=parser.parse_args()
    check(args.against,args.report)

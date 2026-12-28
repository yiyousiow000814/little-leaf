"""Recheck #740 walking strips without writing any game data.
Run with: python tools/town/audit_walkable.py PATH_TO_MAP OUTPUT_FOLDER
The sample is a proxy on the height fields before mesh lifts, stairs and bridges.
"""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import hashlib
import json
import sys

import numpy as np

import reg_land
import reg_roads
import reg_track
import topo
import villages14
import walkable

ROOT = Path(__file__).resolve().parents[2]
FOCUS = set(villages14.PLACES)


def summary(src):
    """Group map hints separately from the fresh heightfield measurements."""
    audits = defaultdict(Counter)
    with (src/'共用/好走的地面_每一处.csv').open(encoding='utf-8-sig') as fp:
        for row in csv.DictReader(fp):
            audits[row['地方']][row['先后']] += 1
    surveys = {}
    for file in sorted((ROOT/'game/town').glob('*/earth.json')):
        meta = json.loads(file.read_bytes())
        place = meta['place']
        if place == '贝壳岛':
            continue
        folder = src/place/'地图'
        if not folder.exists():
            continue
        diff = []
        for key, value in meta['survey'].items():
            f = folder/key
            if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest() != value:
                diff.append(f.stem)
        surveys[place] = diff
    for place in sorted(set(audits)|surveys.keys(),key=lambda s:(-audits[s]['1'],s)):
        if place == '贝壳岛':
            continue
        diffs = surveys.get(place)
        if diffs is None:
            note = '没有区域版 earth.json，单独检查'
        elif diffs:
            note = '资料有变化，需联动各层'
        elif place in FOCUS:
            note = '新村庄适配'
        elif place in {'雪笠村','雾泉乡','精灵森林','旧城区'}:
            note = '有专用地形，不能套通用配置'
        else:
            note = '资料一致，先隔离试烤'
        yield (place,*[audits[place][str(i)] for i in (1,2,3)],note,'、'.join(diffs or []))


def thresholds(folder):
    houses = json.loads((folder/'房子'/(folder.name+'.json')).read_bytes())
    failures = []
    levels={k:z for k,z,*_ in json.loads((folder/'地图/房子高度.json').read_bytes())['房子']}
    for house in houses:
        face = house['位置']
        origin = np.array(face['门面正中'])
        along = -np.array(face['往屋里'])
        right = np.array(face['往右'])
        strip = (origin + np.linspace(.05,1.2,5)[:,None,None]*along
                 + np.linspace(-.29,.29,3)[None,:,None]*right)
        ground = topo.z(*strip.transpose(2,0,1))
        depth = levels.get(house['编号'],face['一楼地板海拔'])-ground
        if depth.min() < .02 or depth.max() > .15 or face['门前台阶'] > 7:
            failures.append((folder.name,house['编号'],*origin,face['门前台阶'],
                             round(depth.min(),3),round(depth.max(),3)))
    return len(houses),failures


def sample(folder):
    reg_land.setup(folder,topo)
    reg_land.prepare(folder,topo)
    reg_track.cut(folder,topo)
    reg_roads.prepare(folder,topo)
    _, prior = thresholds(folder)
    before = walkable.sample(topo,folder)
    walkable.fit(folder,topo)
    after = walkable.sample(topo,folder)
    count, doors = thresholds(folder)
    changes = [sum(v[6] for v in data if v[2] == key)
               for key in ('riser','cross','grade') for data in (before,after)]
    checks = folder.name,len(walkable.profiles(folder)),count,len(prior),len(doors),*changes
    return checks,doors,after


def save(file,header,rows):
    with file.open('w',encoding='utf-8-sig',newline='') as fp:
        w = csv.writer(fp,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)


def run(src,out):
    out.mkdir(parents=True,exist_ok=True)
    save(out/'source.csv','区域 原表第一批 原表第二批 原表第三批 状态 与工程记录不同的源文件',summary(src))
    stats,entries,axes = [],[],[]
    for name in villages14.PLACES:
        checks,doors,after = sample(src/name)
        print(*checks,flush=True)
        stats.append(checks)
        entries.extend(doors)
        axes.extend(after)
    save(out/'strips.csv','区域 路线 房子 旧门外异常 新门外异常 旧断差 新断差 旧横坡 新横坡 旧纵坡 新纵坡',stats)
    save(out/'doors.csv','区域 房号 x y 资料台阶数 最小门地高差米 最大门地高差米',entries)
    save(out/'axes.csv','区域 路段 复查类型 x y 最大值 连续取样数',axes)


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))

"""Place the shared furnishings in the local frame of each approved #740 house."""
from bisect import bisect_right
from collections import Counter
import json
from math import cos, sin, radians, pi
from pathlib import Path
import sys
import zlib

from furnish_glb import TARGET, PLACES, save

PLACES.update({'小叶镇':'leaf','樱花小镇':'cherry','沙漠绿洲':'oasis','鹿鸣原':'antler'})
VILLAGES = dict(zip(
    '潮见村 染井村 杉下村 麦笛村 竹里村 风渡村 东角村 枫脚村 东望港 极光湾 松林牧场 北角渔港 雪口驿 雾松哨'.split(),
    'nori indigo cedar barley bamboo sail plum persimmon oyster aurora dairy fishnet snowgate resin'.split()))
PIPES = {'小铁炉':2.6,'壁炉':2.6,'大烤炉':2.6,'瓷砖炉':2.55,'小瓷炉':2.6,'油桶炉':2.38}

# Right along the facade, positive v into the house, height relative to the sill.
BACK = {'前': pi, '后': 0, '左': pi/2, '右': -pi/2}
FACING = {'S': pi, 'N': 0, 'W': pi/2, 'E': -pi/2}


def placement(item, floor, height):
    if '范围' in item:
        a,b,c,d = item['范围']
        x,v = (a+c)/2, (b+d)/2
        angle = BACK[item.get('背靠') or '后']
    elif '中' in item and '朝' in item:
        x,v = item['中']
        angle = pi/2 + radians(item['朝'])
        floor += item.get('底',0)
    elif '弧' in item:
        arc = item['弧']
        a = radians((arc['从'] + arc['到']) / 2)
        x = arc['心'][0] + arc['外']*cos(a)
        v = arc['心'][1] + arc['外']*sin(a)
        angle = a - pi/2
    else:
        x,v = item['心']
        angle = pi/2 + radians(item['朝'])
    model = item['型号']
    row = [model, round(x,5), floor, round(-v,5), round(angle,7)]
    pipe = PIPES.get(item['东西'])
    if '放大' in item or pipe:
        row.extend(item.get('放大', [1,1]))
        row.append(round(height - pipe,4) if pipe else 0)
        row.append(pipe or 0)
    return row


def desert_curtains(floor, z):
    # sha.js places a gathered panel across one side of the inner opening.
    for door in floor['内门']:
        i = 0 if door['向']=='u' else 1
        u,v = door['中'],door['在']
        for room in floor['房间']:
            bounds = room['范围']
            if room['类'] not in ('bed','bed1','guest','bath'):
                continue
            if bounds[i] < u < bounds[i+2] and min(abs(k-v) for k in bounds[1-i::2]) < .4:
                x,y = (u,v) if not i else (v,u)
                top = door['高']-.3
                yield [x,round(z+top,4),-y,i*pi/2,door['宽'],round(top-.12,4),
                       room.get('窗布') or '#2f5f86',False,True]
                break


def curtains(h, floor, z):
    # Match the interior side of the window, including overhanging upper floors.
    if '内窗' in floor:
        yield from desert_curtains(floor,z)
        return
    rooms = [r for r in floor['房间'] if r.get('窗帘')]
    for w in h['外观'].get('窗', []):
        if '层' in h and w['底'] >= 1.75:
            continue
        if w['层'] != floor['层'] or w.get('式') in ('堵起来的旧窗', '店面石拱窗', '店面开口','打开的铺面'):
            continue
        side = w['面']
        u = w['中']
        bounds = [-h['宽']/2,0,h['宽']/2,h['深']]
        if w['面'] not in ('W','E','S','N') or not rooms:
            continue
        if w.get('块') and '墙在' not in w:
            bounds = h['旁边的块'][w['块'] - 1]['范围']
        edge = w.get('墙在',w.get('在',bounds['WSEN'.index(side)]))
        candidates = []
        for r in rooms:
            l,f,right,b = r['范围']
            start,end = (l,right) if side in 'NS' else (f,b)
            offset = abs(r['范围']['WSEN'.index(side)] - edge)
            if start < u < end and offset < .8:
                x,v = {'S':(u,f), 'N':(u,b), 'W':(l,u), 'E':(right,u)}[side]
                style = r['窗帘']
                candidates.append((offset, x, v, style))
        if candidates:
            _,x,v,style = min(candidates, key=lambda t:t[0])
            short = style['种'].startswith('短')
            base = (w['底'] + w['高']*.55 if short else
                    min(w['底'] + w['高'] + .12, floor['净高'] - .22))
            length = base - w['底'] + (-.02 if short else .15)
            if length <= 0:
                continue
            yield [x,round(z+base,4),-v,round(FACING[side],6),w['宽'],round(length,4),
                   style['颜色'],short]


def roof_clearance(roof, item):
    # Bilinear sampling at the flue directly beneath the grass roof.
    grid = roof['高度表']
    def bracket(axis,x):
        i = min(max(0,bisect_right(axis,x)-1),len(axis)-2)
        return i,min(1.,max(0.,(x-axis[i])/(axis[i+1]-axis[i])))
    a,b,c,d = item['范围']
    i,du = bracket(grid['u'],(a+c)/2)
    j,dv = bracket(grid['v'],(b+d)/2)
    rows = grid['高']
    top = sum(weight * ((1-du)*rows[row][i] + du*rows[row][i+1])
              for weight,row in ((1-dv,j),(dv,j+1)))
    return top - roof['厚']


def items(h):
    # Public station layouts use floor-level coordinates. The elevated
    # platforms already own their furniture in rail_halls.py.
    if str(h['编号']) == '91' and '外观' not in h and h.get('名字') == '旧城车站':
        return [[placement({**prop, '东西': ''}, floor['地板高'], floor['层高'])
                 for floor in h['里面'] if floor['名'] != '站台'
                 for prop in floor['家具']], []]
    bottoms = {s.get('层',i):s['底'] for i,s in enumerate(h['外观'].get('层', []),1)}
    if '层' in h:
        bottoms = {s['层']:s['地板高'] for s in h['层']}
    arrangements = []
    drapes = []
    levels = h['里面'] + [a['里面'] for a in h.get('旁屋', []) if a.get('里面')]
    for floor in levels:
        z = floor.get('底', bottoms.get(floor.get('层'), 0))
        height = floor.get('净高', floor.get('层高'))
        for room in floor['房间']:
            for item in room.get('家具',[]) + room.get('墙上',[]):
                if '型号' not in item:
                    continue
                lift = room.get('抬高',0)
                ceiling = room.get('净高',height)
                if isinstance(ceiling,str): ceiling=height
                roof = h['外观'].get('屋顶',{})
                if item['东西'] in PIPES and isinstance(roof,dict) and '高度表' in roof:
                    ceiling = roof_clearance(roof,item)
                arrangements.append(placement(item, z+lift+item.get('离地',0), ceiling-lift))
        if '窗' in h['外观']:
            drapes.extend(curtains(h, floor, z))
    return [arrangements, drapes]


def households(root,area):
    d = root/area
    if area in VILLAGES:
        faces = {h['编号']:h for h in json.loads((d/'房子'/(area+'.json')).read_bytes())}
        for h in json.loads((d/'里面'/(area+'.json')).read_bytes()):
            yield {**faces[h['编号']],**h}
        return
    for path in sorted((d/'房子设计'/'房子').glob('*.json')):
        group = json.loads(path.read_bytes())
        for h in group.values() if isinstance(group,dict) else group:
            if area=='长桥镇' and str(h['编号'])=='4596':
                continue
            yield h
    if area == '旧城区':
        public = json.loads((d/'房子设计/大房子/大房子.json').read_bytes())
        yield next(h for h in public if str(h['编号']) == '91')
    if area=='长桥镇':
        yield from json.loads((d/'房子设计/公共房子/公共房子.json').read_bytes())
    if area in ('小叶镇','沙漠绿洲'):
        public = json.loads((d/'房子设计/大房子.json').read_bytes())
        yield from public.values() if isinstance(public,dict) else public


def build(root):
    catalog = json.loads((TARGET/'catalog.json').read_bytes())
    regions = {}
    for area,slug in (PLACES|VILLAGES).items():
        index = {}
        refs = Counter()
        total = 0
        with (TARGET/(slug+'.bin')).open('wb') as out:
            for h in households(root,area):
                key = str(h['编号'])
                if slug == 'viaduct' and key == '410' and key in index:
                    key = '410_2' if '410_1' in index else '410_1'
                assert key not in index, (area,key)
                data = items(h)
                refs.update(entry[0] for entry in data[0])
                total += len(data[1])
                raw = json.dumps(data, ensure_ascii=False, separators=(',', ':')).encode()
                compressed = zlib.compress(raw)
                index[key] = [out.tell(), len(compressed), len(raw)]
                out.write(compressed)
        assert not refs.keys() - catalog.keys(), refs.keys() - catalog.keys()
        regions[slug] = sorted({face for key in refs for face in catalog[key][6]})
        save(slug+'.json',index)
        print(slug, len(index), sum(refs.values()), len(refs), total, flush=True)
    save('regions.json',regions)


if __name__ == '__main__':
    build(Path(sys.argv[1]))

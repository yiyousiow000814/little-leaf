"""Verify archive content and test doorway/stair clearances in the supplied plan."""
import json
from pathlib import Path
import subprocess
import math
import csv
import io

from shapely.geometry import Polygon, Point

from bough_furnish import ROOT, OUT, SOURCE

DOCS = ROOT / 'docs/design/godot3d/homes/furnish15'


def main():
    layout = json.loads((OUT / 'furnish.json').read_bytes())
    output = io.StringIO()
    writer = csv.writer(output, lineterminator='\n')
    writer.writerow(['house', 'floors', 'rooms', 'floor_items', 'wall_items', 'scaled', 'links',
                     'mats', 'doors', 'door_gap_m', 'stair_gap_m', 'outside_centres'])
    for group in ('住家', '店', '公共屋子'):
        homes = json.loads(subprocess.check_output(
            ['git', 'show', SOURCE + '精灵森林/古树/屋子/房子/' + group + '.json'], cwd=ROOT))
        for h in homes:
            rows = layout['homes'][str(h['编号'])]
            placements = iter(rows['items'])
            door = step = math.inf
            floors = walls = doors = scaled = outside = rooms = 0
            for level in h['里面']:
                base = level['底']
                doors += len(level['门'])
                samples = [Point(d['中']) for d in level['门']]
                steps = []
                if level.get('上楼'):
                    s = level['上楼']
                    u, v = s['心']
                    radius = (s['内'] + s['外']) / 2
                    for i in range(51):
                        angle = math.radians(s['起'] + (s['止'] - s['起']) * i / 50)
                        steps.append(Point(u+radius*math.cos(angle), v+radius*math.sin(angle)))
                for room in level['房间']:
                    rooms += 1
                    for wall, kind in enumerate(('家具', '墙上')):
                        for item in room[kind]:
                            model, x, y, z, angle, sx, sz, tag = next(placements)
                            assert model in layout['models'] and model == item['型号']
                            assert wall == tag and [x,z] == item['中' if wall else '心']
                            assert [sx,sz] == item.get('放大', [1,1])
                            assert abs(angle + item['朝'] - 90) < .0001
                            lift = (item['底']+layout['models'][model][5] if wall else
                                    .004 if room['名'] in ('洗澡间', '厕所') else 0)
                            assert abs(y - base - lift) < .00001
                            if wall:
                                walls += 1
                                continue
                            floors += 1
                            scaled += int('放大' in item)
                            outside += int(Polygon(room['边']).distance(Point(x,z)) > .005)
                            a = math.radians(angle)
                            c, s = math.cos(a), math.sin(a)
                            footprint = Polygon([
                                (x+i*item['宽']*c+j*item['深']*s, z-i*item['宽']*s+j*item['深']*c)
                                for i,j in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))])
                            for p in samples:
                                door = min(door, p.distance(footprint))
                            for p in steps:
                                step = min(step, p.distance(footprint))
            assert next(placements, None) is None
            writer.writerow([h['编号'],len(h['里面']),rooms,floors,walls,scaled,len(rows['links']),
                             len(rows['rugs']),doors,round(door,4),round(step,4) if step<math.inf else '',outside])
    DOCS.mkdir(exist_ok=True,parents=True)
    (DOCS / 'placements.csv').write_bytes(output.getvalue().encode())


if __name__ == '__main__':
    main()

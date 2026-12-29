"""Check the 14-village bus plaque positions and measure gaps in the original coastal models."""
import csv
from collections import Counter
import json
from math import sin, cos
from pathlib import Path
import subprocess

import numpy as np
from entry_cars import meshes

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT/'docs/design/godot3d/homes/facilitynext'
SOURCE = 'e3ac664ec3fbb3d96a22d63b2249e707f51d8e19'
NAMES = '潮见村 染井村 杉下村 麦笛村 竹里村 风渡村 东角村 枫脚村 东望港 极光湾 松林牧场 北角渔港 雪口驿 雾松哨'.split()
SLUGS = 'nori indigo cedar barley bamboo sail plum persimmon oyster aurora dairy fishnet snowgate resin'.split()


def main():
    rows, sites = [], []
    for number, (name, slug) in enumerate(zip(NAMES,SLUGS,strict=True),43):
        path = f'{SOURCE}:docs/design/world/codex/{name}/地图/小物件.geojson'
        items = json.loads(subprocess.check_output(['git','show',path],cwd=ROOT))['features']
        counts = json.loads((ROOT/'game/town'/slug/'town_traffic.json').read_bytes())['counts']
        stops = [p for p in items if p['properties']['kind'].startswith('bs_')]
        assert Counter(s['properties']['kind'] for s in stops)=={
            k:v for k,v in counts.items() if k.startswith("bs_")},slug
        if not stops:
            continue
        v = np.vstack([triangles.reshape(-1,3) for _,_,k,triangles in meshes(slug) if k=='traffic'])
        for i,p in enumerate(stops):
            x,y = p['geometry']['coordinates']
            k = p['properties']['kind']
            a = p['properties']['angle']
            c,s = cos(a),sin(a)
            # Inverse of tools/shell/mesh.py Frame.at, retaining local metres.
            uv = (v[:,::2]-[x,y])@np.array([[c,-s],[s,c]])
            center = {'bs_sea':(-2.263,.38),'bs_pole':(0,0),'bs_sak':(1.93,.769)}.get(k,(1.91,.791))
            half = [.2815,.0635] if k=='bs_sea' else [.348,.066]
            hit = v[(abs(abs(uv-center)-half).max(axis=1)<.005)]
            assert len(hit)==36,(slug,i,len(hit))
            gap = ''
            if k=='bs_sea':
                beam = v[(abs(abs(uv-[-2.288,0])-[.046,.9125]).max(axis=1)<.005)]
                assert len(beam)==36,(slug,i,len(beam))
                gap = round(float(beam[:,1].min()-hit[:,1].max()),4)
                assert abs(gap-.270)<.001
                h = round((float(hit[:,1].max())+float(hit[:,1].min()))*.5-2.169,4)
                sites.append([x,y,a,h])
            rows.append([number,name,slug+str(i),k,x,y,a,len(hit),gap,'双吊杆' if gap else '保留'])
    script = (ROOT/'game/terrain/places/sea_sites.gd').read_text('utf8')
    installed = [json.loads(line.split('#')[0].strip().rstrip(',')) for line in script.splitlines()
                 if line.strip().startswith('[')]
    assert sites==installed and len(rows)==49 and len(sites)==10
    REPORT.mkdir(parents=True,exist_ok=True)
    with (REPORT/'survey.csv').open('w',encoding='utf8',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['序号','村','镜头键','类型','地图X','地图Y','角度弧度','牌壳顶点数','改前梁底至牌顶间隔米','处理'])
        writer.writerows(rows)
    print(len(rows),'matched sign bodies,',len(sites),'coastal brackets')


if __name__=='__main__':
    main()

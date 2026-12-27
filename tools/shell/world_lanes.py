"""Build reusable, directed left lanes from the #740 map and reviewed island axes."""
from collections import Counter
from pathlib import Path
import hashlib
import json
import tarfile

import numpy as np
import shapely as sh
from shapely.geometry import shape
from shapely.ops import substring

from left_traffic import MOTOR, SHARED_BELOW, lane

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT/'tools/world_map/data/world_data.tar.xz'
OUT = ROOT/'game/traffic/roads.json'


def island_axes(links, main, quay):
    # R19 is the western continuation of R09. Do not expose retired stubs.
    axes = dict(links)
    north = axes.pop(19)
    s = main.project(sh.Point(5728,15912))
    axes[9] = sh.LineString([*sh.reverse(north).coords,*substring(main,s,main.length).coords])
    axes[14] = quay
    return axes


def catalog():
    with tarfile.open(SOURCE, 'r|xz') as f:
        for entry in f:
            if entry.name.removeprefix('./') == '道路.geojson':
                return json.loads(f.extractfile(entry).read())['features']
    raise ValueError("Roads missing")


def roads(features):
    mapped = {}
    for i,feature in enumerate(features):
        line = shape(feature['geometry'])
        props = feature['properties']
        x,z = line.coords[0]
        if 5457 <= x < 6195 and 15711 <= z < 16323:
            mapped[len(mapped)+1] = (line,props)
        elif props['kind'] in MOTOR:
            yield 'W%d'%i, props['kind'], props['width'], line
    links = json.loads((ROOT/'game/shell/street_links.json').read_bytes())['axes']
    axes = island_axes({int(i):sh.LineString(v) for i,v in links.items()},mapped[9][0],mapped[14][0])
    for i,line in axes.items():
        yield 'R%02d'%i, mapped[i][1]['kind'], {9:6.84,14:8.56}.get(i,6.2), line


def radius(path):
    # Minimum circumradius of three consecutive simplified lane vertices.
    delta = np.diff(path,axis=0)
    a,b = delta[:-1],delta[1:]
    lengths = np.linalg.norm(delta,axis=1)
    area2 = np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])
    return np.min(lengths[:-1]*lengths[1:]*np.linalg.norm(a+b,axis=1) /
                  (2*area2+1.e-9),initial=np.inf)


def pair(axis,width):
    shared = width < SHARED_BELOW
    for rounding in (.85,1.65,2.65,3.8):
        paths = [lane(axis,width,reverse,rounding) for reverse in (False,True)]
        if any(radius(sh.get_coordinates(p)) < 2.55 for p in paths):
            continue
        lines = [np.round(sh.get_coordinates(p.simplify(.009)),3) for p in paths]
        if any(len(p)<2 or not np.isfinite(p).all() or radius(p)<1.5 for p in lines):
            continue
        forward,back = map(sh.LineString,lines)
        if not forward.is_simple or not back.is_simple:
            continue
        if not shared and (forward.distance(back)<2.15 or
                           min(forward.distance(axis),back.distance(axis))<1.02):
            continue
        if not axis.buffer(width/2-1.02).covers(sh.MultiLineString([forward,back])):
            continue
        return [p.tolist() for p in lines]


def compile_network(features):
    output = {}
    stats = Counter()
    blocked = {}
    for key,kind,width,axis in roads(features):
        if width < 2.8 or axis.length < 2:
            blocked[key] = 'size'
            stats['unusable'] += 1
            continue
        lanes = pair(axis,width)
        shared = width < SHARED_BELOW
        if lanes is None:
            blocked[key] = 'geometry'
            stats['review'] += 1
            continue
        output[key] = dict(kind=kind,width=width,shared=shared,lanes=lanes)
        stats['alternate' if shared else 'dual'] += 1
    return output,blocked,stats


if __name__ == '__main__':
    digest = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    assert digest == json.loads((ROOT/'game/shell/island.json').read_bytes())['source']
    result,blocked,stats = compile_network(catalog())
    print(stats, len(result),sorted(k for k in result if k.startswith('R')))
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_bytes(json.dumps(dict(source=digest,roads=result,blocked=blocked),separators=(',',':')).encode())

"""Replay the wild-tree survey on baked terrain without rebaking towns or gardens.

Usage: python tools/town/replant.py <codex> [--apply] [--only slug ...]
No roads, houses, hedges or orchards are regenerated. Run after the final terrain bake.
"""
import argparse
import csv
import hashlib
import json
import math
import struct
import zlib
from collections import Counter
from pathlib import Path
from random import Random

import numpy as np
import shapely as sh

import coast_grove
import leaves
import oasis_grove
import reg_grove
import topo

GAME = Path(__file__).resolve().parents[2] / 'game'
VILLAGES = ['wheat','luoyu','qiaotou','dongcha','huwei','dukou','nanmai']
TOWNS = ('leaf oasis coast breeze oldcity canopy cloud snow maple crane cherry fogport '
         'viaduct antler sheaves kasa onsen brine shingle olive seagate westbay strand '
         'pans heron ridge lantern windgrass sandpost moss coconut').split()


def read_block(fp, skip=False):
    size,n = struct.unpack('<II',fp.read(8))
    if skip:
        fp.seek(n,1)
        return
    data = zlib.decompress(fp.read(n))
    assert len(data)==size
    return np.frombuffer(data,'<f4')


def outer_surface(folder, earth, points):
    """Intersect roots with the actual triangles of the non-playable boundary strip."""
    if not points:
        return {}
    triangles=[]
    key='Paint' if folder.name=='coast' else 'Foothills'
    for i,stream in enumerate(earth['streams']):
        with (folder/f'earth{i:02}.bin').open('rb') as fp:
            for k,_ in stream:
                data=read_block(fp,k!=key)
                for _ in range(3):
                    read_block(fp,True)
                if k==key:
                    triangles.append(data.reshape(-1,3,3))
    tri=np.concatenate(triangles).astype(float)
    xy=tri[:,:,[0,2]]
    pos=np.array(points)
    a,b=sh.STRtree(sh.polygons(xy)).query(sh.points(pos),predicate='intersects')
    assert set(a)==set(range(len(pos))), (folder,'outside a tiled boundary')
    # Solve each barycentric pair, preserving exact authored x and y.
    basis=xy[b,1:]-xy[b,:1]
    uv=np.linalg.solve(basis.transpose(0,2,1),(pos[a]-xy[b,0])[:,:,None])[:,:,0]
    height=tri[b,0,1]+np.sum(uv*(tri[b,1:,1]-tri[b,:1,1]),axis=1)
    return {tuple(pos[i]):float(z) for i,z in zip(a,height)}


def roots(slug, folder, earth, rows):
    x,y=earth['origin']
    width,height=earth['size']
    topo.bounds=(x,y,x+width,y+height)
    short=slug in VILLAGES
    with (folder/('village.bin' if short else 'ground.bin')).open('rb') as fp:
        if not short:
            read_block(fp,True)
        bed=read_block(fp).reshape(height+1,width+1)
    outside=[(u,v) for u,v,*_ in rows if not (x<=u<=x+width and y<=v<=y+height)]
    if short or slug in ('leaf','oasis'):
        # The legacy runtime extends the last terrain sample by one survey cell.
        assert all(x<=u<=x+width+6 and y<=v<=y+height+6 for u,v in outside), (slug,outside)
        fringe={}
    else:
        fringe=outer_surface(folder,earth,outside)

    def z(u,v):
        return fringe[u,v] if (u,v) in fringe else float(topo._sample(bed,u,v))
    return z,set(outside)


def species(name,slug,x,y,k,r):
    if slug=='leaf':
        kind=leaves.WILD[k]
        h,r0=leaves.PLANTED[kind]
        h=(1.7+(h-1.7)*r/r0)*reg_grove._seed(x,y).uniform(.90,1.09)
    elif slug=='coast':
        kind=coast_grove.WILD[k]
        h,r0=coast_grove.SIZES[kind]
        h=(1.84+(h-1.84)*r/r0)*Random(round(x*100)+round(y*100)*103).uniform(.86,1.16)
    elif slug=='oasis':
        kind=oasis_grove.WILD[k]
        h,r0=oasis_grove.DIMS[kind]
        h=1.72+(h-1.72)*r/r0
    else:
        return reg_grove._species(name,reg_grove.WILD[k],x,y,r,reg_grove._seed(x,y),True)
    return kind,round(h,2),r


def tower_pines(mapping,design,z):
    """Two explicit relocations in the separate revised deer tower plan."""
    markers=json.loads((design/'小物件.geojson').read_bytes())['features']
    pines=[m['geometry']['coordinates'] for m in markers if m['properties']['kind']=='pine']
    for old,new in [([26333.3,9231.6],[26335.,9231.2]),([26316.1,9223.4],[26315.,9221.2])]:
        assert new in pines
        tree,=[t for t in mapping if t[3]=='pine' and t[:2] in (old,new)]
        tree[:3]=[*new,z(*new)]


def compact(data):
    return json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()


def follow_planted(folder, earth, trees, z, baseline):
    """Carry only ground-bound planted trees with the changed street datum."""
    import io
    import subprocess
    name=folder.relative_to(GAME.parent).as_posix()
    def prior(file):
        return subprocess.check_output(['git','show',baseline+':'+name+'/'+file])
    old=json.loads(prior('leaves.json'))
    prior_trees={(t[0],t[1],t[3]):t[2] for t in old['trees']}
    with io.BytesIO(prior('ground.bin')) as fp:
        read_block(fp,True)
        w,h=earth['size']
        grid=read_block(fp).reshape(h+1,w+1)
    changed=0
    for tree in trees:
        key=(tree[0],tree[1],tree[3])
        if key not in prior_trees:continue
        old_h=prior_trees[key]
        delta=old_h-float(topo._sample(grid,*tree[:2]))
        if abs(delta)>.32:continue  # decks, arbors and raised planters
        seat=z(*tree[:2])+delta
        if abs(seat-old_h)>.025:
            tree[2]=seat
            changed+=1
    print(folder.name,'planted roots carried with DEM',changed)


def district(design,slug,apply,baseline=None):
    short=slug in VILLAGES
    folder=GAME/('wheat' if short else 'town')
    if slug!='wheat':
        folder/=slug
    path=folder/('village.json' if short else 'leaves.json')
    payload=json.loads(path.read_bytes())
    earthpath=folder/'earth.json'
    earth=payload if short else json.loads(earthpath.read_bytes())
    name='麦丘村' if slug=='wheat' else earth['place']
    mapping=design/name/'地图'
    src=mapping/'野树.csv'
    digest=hashlib.sha256(src.read_bytes()).hexdigest()
    with src.open(encoding='utf-8-sig',newline='') as fp:
        survey=[(float(t['x']),float(t['y']),t['种类'],float(t['树冠半径'])) for t in csv.DictReader(fp)]
    trees=payload['trees']
    oldn=payload['wild']
    if short:
        start=len(trees)-oldn
        assert start==payload['planted']+sum(n for t,n in payload.get('plantings',{}).items() if t.startswith('fr_'))
    elif slug in ('leaf','oasis','coast'):
        start=payload['planted']
    else:
        start=payload['surveyed']+int(slug=='oldcity')
    before,old,after=trees[:start],trees[start:start+oldn],trees[start+oldn:]
    if slug in ('onsen','kasa','sheaves'):
        # Already baked from this tree survey. These regions have special
        # landforms (elevated tunnel roofs, paddy terraces) above the roadbed.
        assert earth['survey']['野树.csv']==digest
        assert [(row[0],row[1],row[5]) for row in old]==[(x,y,r) for x,y,k,r in survey]
        fixed=hashlib.sha256(compact([before,after])).hexdigest()
        return [name,slug,len(survey),oldn,len(payload.get('outside_trees',[])),0,fixed,digest]
    z,outside=roots(slug,folder,earth,survey)
    if baseline and slug in ('leaf','coast','maple','oasis','cloud','cherry','oldcity'):
        follow_planted(folder,earth,before,z,baseline)
    if slug=='antler':
        tower_pines(before,mapping,z)
    if slug=='crane':
        # The revised moat changes both banks. Keep the authored species,
        # position, height and radius, seating only the roots on the new soil.
        plots=json.loads((mapping/'地块.geojson').read_bytes())['features']
        ring=sh.union_all([sh.geometry.shape(v['geometry']) for v in plots
                           if v['properties']['kind']=='moat'])
        rim=ring.buffer(9.)
        sh.prepare(rim)
        for tree in before:
            if sh.contains_xy(rim,*tree[:2]):
                tree[2]=z(*tree[:2])
    fixed=compact([before,after])
    def pt(t):
        return (t[0],t[2 if short else 1])
    taken={pt(t) for t in before+after+payload.get('landmarks',[])}
    merged=[]
    wild=[]
    for x,y,k,r in survey:
        if (x,y) in taken:
            merged.append([x,y,reg_grove.WILD[k]])
            continue
        taken.add((x,y))
        if short:
            t=[x,z(x,y),y,r,k,reg_grove._seed(x,y).uniform(0.,math.tau)]
        else:
            t=[x,y,z(x,y),*species(name,slug,x,y,k,r)]
        wild.append(t)
    payload.update(trees=before+wild+after,wild=len(wild))
    if short:
        payload['wild_source']=digest
    else:
        payload['tree_species']=dict(Counter(t[3] for t in payload['trees']))
        if 'outside_trees' in payload:
            payload['outside_trees']=[t for t in wild if pt(t) in outside]
        if 'merged_wild' in payload:
            payload.update(wild_markers=len(survey),merged_wild=merged)
        else:
            assert not merged
        earth['survey']['野树.csv']=digest
    assert len(survey)==len(wild)+len(merged)
    if apply:
        if short:
            path.write_bytes((json.dumps(payload,ensure_ascii=False,allow_nan=False,indent=1)+'\n').encode())
        else:
            path.write_bytes(compact(payload))
            earthpath.write_bytes(compact(earth))
    actual=json.loads(path.read_bytes())
    assert actual==payload and (short or json.loads(earthpath.read_bytes())==earth), slug
    assert fixed==compact([actual['trees'][:start],actual['trees'][start+len(wild):]])
    assert Counter(pt(t) for t in wild)+Counter(tuple(t[:2]) for t in merged)==Counter(t[:2] for t in survey)
    assert all(math.isfinite(z(*pt(t))) and t[1 if short else 2]==z(*pt(t)) for t in wild)
    print(name,oldn,len(wild),len(outside),len(merged),flush=True)
    return [name,slug,len(survey),len(wild),len(outside),len(merged),hashlib.sha256(fixed).hexdigest(),digest]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('codex',type=Path)
    parser.add_argument('--apply',action='store_true')
    parser.add_argument('--planted-base',help='Full git revision before the urban regrade')

    parser.add_argument('--only',nargs='+',choices=VILLAGES+TOWNS)
    parser.add_argument('--report',type=Path)
    args=parser.parse_args()
    if args.planted_base:
        assert len(args.planted_base)==40 and all(c in '0123456789abcdef' for c in args.planted_base)
    rows=[district(args.codex,s,args.apply,args.planted_base) for s in (args.only or VILLAGES+TOWNS)]
    if args.report:
        with args.report.open('w',encoding='utf-8-sig',newline='') as fp:
            out=csv.writer(fp,lineterminator='\n')
            out.writerow(['地区','场景','地图记录','渲染野树','边缘接地','同点合用','保留树行校验','野树源文件校验'])
            out.writerows(rows)


if __name__=='__main__':
    main()

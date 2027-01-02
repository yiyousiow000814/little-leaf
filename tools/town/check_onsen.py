"""Independent checks on the on-disk hot spring valley and photo pass."""
import csv, hashlib, json, struct, sys, zlib
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image, ImageStat
import shapely as sh
import topo
from audit import verify
from export_grades import ROOT, read_grid


def check(source,photos):
    folder=ROOT/'game/town/onsen'
    d=source/'地图'
    earth,roads,traffic,yards,flora,props=[verify(folder,k) for k in
        ('earth','streets','town_traffic','yards','leaves','fixtures')]
    for file,digest in earth['survey'].items():
        assert hashlib.sha256((d/file).read_bytes()).hexdigest()==digest,file
    def rows(name):
        return [(a['properties'],sh.geometry.shape(a['geometry']))
                for a in json.loads((d/(name+'.geojson')).read_bytes())['features']]
    homes=verify(folder,'houses')
    plotted=rows('房子')
    assert not earth.get('ground_only') and len(plotted)==homes['count']==68
    assert homes['designs']==68
    assert {p['id'] for p,g in plotted}==set(map(int,homes['anchors']))=={
        owner for stream in homes['streams'] for _,owner in stream if owner}
    for p,g in plotted:
        a=homes['anchors'][str(p['id'])]
        assert abs(a[0]-g.centroid.x)<.001 and abs(a[2]-g.centroid.y)<.001 and a[7]==p.get('door')
    assert sum(p['on']=='road' for p,g in rows('桥和隧道'))==traffic['bridges']==6
    assert len(rows('路面'))==52 and len(rows('道路'))==32
    assert Counter(p['kind']for p,g in rows('线状物'))==Counter(yards['lines'])+Counter(traffic['aerial'])+Counter(coppergut=props['channels'])
    objects=rows('小物件')
    assert len(objects)==4690 and not props['missing']
    trees={'round','redmaple','jpine','sakura'}
    counts=Counter(p['kind'] for p,g in objects if p['kind'] not in trees)
    counts.subtract(dict(springpool=props['basins'],gdoor=1,awning_g=3,sr_egg=1,pottedtree=flora['pots']))
    for data in [traffic['counts'],props['counts'],yards['objects'],roads['harbour']['counts']]:
        counts.subtract(data)
    assert all(n==roads.get(k,0) for k,n in counts.items()),counts
    xy=Counter((g.x,g.y) for p,g in objects if p['kind'] in trees)
    assert sum(xy.values())==flora['planted']==72
    with (d/'野树.csv').open(encoding='utf-8-sig') as f:
        xy.update((float(p['x']),float(p['y'])) for p in csv.DictReader(f))
    assert xy==Counter(tuple(t[:2]) for t in flora['trees'])
    assert len(flora['trees'])==3052 and flora['wild']==2980
    axes=json.loads((d/'道路高度.json').read_bytes())['道路']
    assert len(props['tunnels'])==sum(s['位置']=='隧道里' for p in axes for s in p['分段'])==3
    assert any(key=='UpperSlope' for part in props['streams'] for key,_ in part)
    assert len(props['lanterns'])==42
    assert len([p for p in props['vapor'] if p[3]!=2])==12
    topo.bounds=(*earth['origin'],*np.add(earth['origin'],earth['size']))
    topo._bed=read_grid(folder,earth)
    mirrors=Counter()
    exposed=0
    for i,stream in enumerate(props['streams']):
        with (folder/f'fixtures{i:02}.bin').open('rb') as fp:
            for k,_ in stream:
                for j in range(4):
                    size,n=struct.unpack('<II',fp.read(8))
                    buf=fp.read(n)
                    if j or k!='HotPool':continue
                    a=np.frombuffer(zlib.decompress(buf),'<f4').reshape(-1,3,3)
                    assert np.ptp(a[:,:,1],axis=1).max()==0
                    mirrors.update(map(tuple,a[:,0]))
                    for v in (a.reshape(-1,3),a.mean(axis=1)):
                        exposed+=np.count_nonzero(topo.ground(v[:,0],v[:,2])>=v[:,1])
    print('pool faces',sum(mirrors.values()),'pools',len(mirrors),'intersections',exposed)
    assert len(mirrors)==props['basins']==3837 and sum(mirrors.values())==props['water_faces']
    assert exposed==0
    log=(photos/'godot.log').read_bytes()
    text=log.decode('utf-16' if log.startswith(b'\xff\xfe')else 'utf8')
    assert not any(k in text for k in ('ERROR','WARNING','SCRIPT ERROR'))
    shots=json.loads((folder.parent/'itinerary.json').read_bytes())['onsen']
    for k in shots:
        with Image.open(photos/'Views'/(k+'.jpg')) as im:
            assert im.size==(1152,720) and max(ImageStat.Stat(im).stddev)>4,k
    print(len(shots),'views verified')


if __name__=='__main__':check(Path(sys.argv[1]),Path(sys.argv[2]))

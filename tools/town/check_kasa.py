"""Independent checks on the on-disk snow-free village and photo pass."""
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
    folder=ROOT/'game/town/kasa'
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
    assert not earth.get('ground_only') and len(plotted)==homes['count']==75
    assert homes['designs']==86
    assert {p['id'] for p,g in plotted}==set(map(int,homes['anchors']))=={
        owner for stream in homes['streams'] for _,owner in stream if owner}
    for p,g in plotted:
        a=homes['anchors'][str(p['id'])]
        assert abs(a[0]-g.centroid.x)<.001 and abs(a[2]-g.centroid.y)<.001 and a[7]==p.get('door')
    assert len(rows('桥和隧道'))==traffic['bridges']==3
    assert len(rows('路面'))==74 and len(rows('道路'))==54
    assert Counter(p['kind']for p,g in rows('线状物'))==yards['lines']
    objects=rows('小物件')
    assert len(objects)==545 and not props['missing']
    trees={'round','redmaple','jpine','pine'}
    counts=Counter(p['kind'] for p,g in objects if p['kind'] not in trees)
    for data in [traffic['counts'],props['counts'],yards['objects'],roads['harbour']['counts']]:
        counts.subtract(data)
    assert all(n==roads.get(k,0) for k,n in counts.items()),counts
    xy=Counter((g.x,g.y) for p,g in objects if p['kind'] in trees)
    assert sum(xy.values())==flora['planted']==49
    with (d/'野树.csv').open(encoding='utf-8-sig') as f:
        xy.update((float(p['x']),float(p['y'])) for p in csv.DictReader(f))
    assert xy==Counter(tuple(t[:2]) for t in flora['trees'])
    assert len(flora['trees'])==2064 and flora['wild']==2015
    plots={i:p['kind']for i,(p,g) in enumerate(rows('地块')) if p['kind'].startswith('paddy')}
    terraces=yards['terraces']
    assert len(plots)==231 and {r[0]:r[1]for r in terraces}==plots
    topo.bounds=(*earth['origin'],*np.add(earth['origin'],earth['size']))
    topo._bed=read_grid(folder,earth)
    mirrors=Counter()
    seeds=0
    for i,stream in enumerate(yards['streams']):
        with (folder/f'yards{i:02}.bin').open('rb') as fp:
            for k,_ in stream:
                for j in range(4):
                    size,n=struct.unpack('<II',fp.read(8))
                    buf=fp.read(n)
                    if j or k not in ('RiceMirror','Field','RiceSeed'):continue
                    a=np.frombuffer(zlib.decompress(buf),'<f4').reshape(-1,3,3)
                    if k=='RiceSeed':
                        seeds+=len(a)
                        continue
                    assert np.ptp(a[:,:,1],axis=1).max()==0
                    if k=='RiceMirror':mirrors.update(round(float(v),3)for v in a[:,0,1])
                    for v in (a.reshape(-1,3),a.mean(axis=1)):
                        assert np.all(topo.ground(v[:,0],v[:,2])<v[:,1]),k
    assert seeds==sum(r[-1] for r in terraces)
    assert set(mirrors)=={r[4]for r in terraces if r[1]!='paddyg'}
    log=(photos/'godot.log').read_bytes()
    text=log.decode('utf-16' if log.startswith(b'\xff\xfe')else 'utf8')
    assert not any(k in text for k in ('ERROR','WARNING','SCRIPT ERROR'))
    shots=json.loads((folder.parent/'itinerary.json').read_bytes())['kasa']
    for k in shots:
        with Image.open(photos/'Views'/(k+'.jpg')) as im:
            assert im.size==(1152,720) and max(ImageStat.Stat(im).stddev)>4,k
    print(len(shots),'views',len(terraces),'terraces',seeds,'root clusters',
          sum(mirrors.values()),'water triangles',sum(r[1]!='paddyg' for r in terraces),'wet terraces')


if __name__=='__main__':check(Path(sys.argv[1]),Path(sys.argv[2]))

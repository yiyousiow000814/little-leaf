"""Check the baked game payload against the supplied village survey."""
import json, zipfile, sys, struct, zlib, hashlib, io, csv
from pathlib import Path
from collections import Counter
import numpy as np
import shapely as sh
from shapely.geometry import shape

source=Path(sys.argv[1])
root=Path(__file__).resolve().parents[2]/'game/wheat'
data=json.loads((root/'village.json').read_text('utf8'))
assert hashlib.sha256(source.read_bytes()).hexdigest()==data['source']
with zipfile.ZipFile(source) as archive:
    raw={Path(name).name:archive.read(name) for name in archive.namelist()}
def features(name):
    return [(f['properties'], shape(f['geometry']).buffer(0) if f['geometry']['type']=='Polygon' else shape(f['geometry']))
            for f in json.loads(raw[name+'.geojson'])['features']]
def chunk(f):
    size,packed=struct.unpack('<II',f.read(8))
    buf=zlib.decompress(f.read(packed))
    assert len(buf)==size
    return buf
def points(f):
    pts=np.frombuffer(chunk(f),'<f4').reshape(-1,3)
    assert np.isfinite(pts).all()
    return pts
houses=features('房子')
anchors=data['anchors']
assert len(anchors)==109 and len(houses)==110
heights=json.loads(raw['房子高度.json'])['房子']
assert {str(i):row for i,*row in heights}==data['heights']
bounds={}
for name in ['village','homes']:
    with (root/(name+'.bin')).open('rb') as f:
        if name=='village':
            assert len(chunk(f))==673*625*4 and len(chunk(f))==672*624*75
            wheat=points(f)
            grass=points(f)
        faces=points(f)
        if name=='homes':
            assert sum(a[4] for a in anchors.values())==len(faces)
        for key,count in data[name]:
            v=points(f)
            n=points(f)
            assert len(n)==len(v)==count*3 and len(chunk(f))==len(v)*16
            if '#' in key:
                k=key.split('#')[1]
                assert k in anchors
                if key.startswith(('Rotor','Steam','Fences')):continue
                bounds[k]=max(bounds.get(k,-1),v[:,1].max())
        assert f.read(1)==b''
for p,g in houses:
    k=str(p['id'])
    if p['kind']=='footbridge':
        assert data['rail']['footbridges'][0]['id']==p['id']
        continue
    a=anchors[k]
    part=p['parts'][0]
    assert a[:3]==[part['x'],data['heights'][k][0],part['y']] and a[5]==part['angle']
    assert abs(bounds[k]-sum(data['heights'][k][::3][:2]))<.03,(k,bounds[k],data['heights'][k])
assert data['district']==[p['id'] for p,g in houses if p.get('place')=='麦丘']
objects=features('小物件')
assert Counter(p['kind'] for p,g in objects)==Counter(data['fixtures'])+Counter(person=2)
assert data['fixtures']['bs_wood']==4 and len(data['lights'])==27
wild=list(csv.DictReader(io.StringIO(raw['野树.csv'].decode('utf-8-sig'))))
assert len(wild)==data['wild']==91
assert [(float(t['x']),float(t['y']))for t in wild]==[(v[0],v[2])for v in data['trees'][-91:]]
assert len(data['trees'])==310
assert len(data['rail']['lines'])==2 and len(data['rail']['gates'])==8
assert len(data['rail']['bridges'])==data['road_bridges']==4
assert len(data['vegetables'])==11 and all(data['vegetables'])
plots=features('地块')
roads=features('路面')
assert len(roads)==32 and len(features('道路'))==31 and len(plots)==333
assert len(features('地标和店铺'))==8
for k in ('lowwall','hedge','fence'):
    assert data['edges'][k]==sum(p['kind']==k for p,g in features('线状物'))
extra=json.loads(raw['新平面.json'])['加地']
assert len(extra)==7
coords=wheat[:,[0,2]]
for p in extra:
    patch=sh.Polygon(p['边'])
    assert sh.contains_xy(patch,*coords.T).any()
avoid=sh.union_all([g for p,g in roads+houses]+[g for p,g in plots if p['kind'] not in ('wheat','park','green','lawn','farm','turf')])
sh.prepare(avoid)
assert not sh.contains_xy(avoid,*coords.T).any()
print('Survey and payload OK',len(houses),'structures,',len(objects),'source marks incl 2 inactive people,',len(wheat),'wheat,',len(grass),'grass')

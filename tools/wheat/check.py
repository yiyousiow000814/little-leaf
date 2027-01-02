"""Check the baked game payload against the supplied village survey."""
import json, zipfile, sys, struct, zlib, hashlib, io, csv
from pathlib import Path
from collections import Counter
import numpy as np
import shapely as sh
from shapely.geometry import shape

source=Path(sys.argv[1])
root=Path(__file__).resolve().parents[2]/'game/wheat'
if source.is_dir():
    import survey
    (region,slug,place,commit,x,xmax,y,ymax),raw,digest=survey.load(source)
else:
    sha=hashlib.sha256(source.read_bytes()).hexdigest()
    region,slug,place,commit,x,xmax,y,ymax=json.loads(Path(__file__).with_name('regions.json').read_text('utf8'))[sha]
if region>1:root=root/slug
w,h=xmax-x,ymax-y
data=json.loads((root/'village.json').read_text('utf8'))
if source.is_dir():
    assert digest==data['exterior_source']
else:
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
assert len(anchors)==sum(p['kind']!='footbridge' for p,g in houses)
heights=json.loads(raw['房子高度.json'])['房子']
assert {str(i):row for i,*row in heights}==data['heights']
bounds={}
roofs={}
reference={}
if data.get('designed') and region!=1:
    sys.path.append(str(Path(__file__).resolve().parents[1]/'town'))
    import villages21
    for key,spec,model,_,_ in villages21.models(source):
        # The authored model includes projecting ridge caps, chimney pots and
        # railings. Check the unscaled geometry rather than a box height.
        reference[str(key)]=max(p[2] for fs in model.values() for face in fs for p in face)
    assert reference.keys()==set(map(str,data['designed']))
for name in ['village','homes']:
    with (root/(name+'.bin')).open('rb') as f:
        if name=='village':
            assert len(chunk(f))==(w+1)*(h+1)*4 and len(chunk(f))==w*h*75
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
                if key.startswith(('Roofs#','Panel_200_280_')):
                    roofs[k]=max(roofs.get(k,-1),v[:,1].max())
                bounds[k]=max(bounds.get(k,-1),v[:,1].max())
        assert f.read(1)==b''
for p,g in houses:
    k=str(p['id'])
    if p['kind']=='footbridge':
        assert data['rail']['footbridges'][0]['id']==p['id']
        continue
    a=anchors[k]
    part=p['parts'][0]
    base=data.get('frontages',{}).get(k,data['heights'][k][0])
    assert a[:3]==[part['x'],base,part['y']] and a[5]==part['angle']
    if p['id'] in data.get('designed',[]) and region==1:
        # Ridge height excludes the 14 cm tile thickness and projecting chimneys.
        assert abs(roofs[k]-(base+data['heights'][k][3]))<.151,(k,roofs[k],data['heights'][k])
    else:
        peak=reference.get(k,data['heights'][k][3])
        assert abs(bounds[k]-(base+peak))<.03,(k,bounds[k],base,peak)
assert data['district']==[p['id'] for p,g in houses if p.get('place')==place]
objects=features('小物件')
counts=Counter(p['kind'] for p,g in objects)
counts.pop('person',None)
assert counts==Counter(data['fixtures'])
assert len(data['lights'])==counts['lamp']+len(data.get('docks',{}).get('lights',[]))
wild=list(csv.DictReader(io.StringIO(raw['野树.csv'].decode('utf-8-sig'))))
assert len(wild)==data['wild']
assert [(float(t['x']),float(t['y']))for t in wild]==[(v[0],v[2])for v in data['trees'][-len(wild):]]
assert len(data['trees'])==len(wild)+data['planted']+sum(n for t,n in data.get('plantings',{}).items() if t.startswith('fr_'))
assert len(data['rail']['lines'])==len(json.loads(raw['铁路.geojson'])['features'] if '铁路.geojson' in raw else [])
plots=features('地块')
roads=features('路面')
assert (len(plots),len(roads),len(features('道路')))==(data['plot_count'],data['paving_count'],data['road_count'])
for k in ('lowwall','hedge','fence'):
    assert data['edges'].get(k,0)==sum(p['kind']==k for p,g in features('线状物')),(k,data['edges'].get(k))
extra=json.loads(raw['新平面.json'])['加地'] if region==1 else []
coords=wheat[:,[0,2]]
for p in extra:
    patch=sh.Polygon(p['边'])
    assert sh.contains_xy(patch,*coords.T).any()
# Test independent surfaces: round-off at a shared edge must not merge two plots.
for p,g in roads+houses+[(p,g) for p,g in plots if p['kind'] not in ('wheat','park','green','lawn','farm','turf')]:
    if not g.is_valid:g=g.buffer(0)
    if not len(coords):continue
    a,b,c,d=g.bounds
    u,v=coords.T
    candidates=(u>=a)&(u<=c)&(v>=b)&(v<=d)
    assert not sh.contains_xy(g,u[candidates],v[candidates]).any(),p
print('Survey and payload OK',len(houses),'structures,',len(objects),'source marks,',len(wheat),'wheat,',len(grass),'grass')

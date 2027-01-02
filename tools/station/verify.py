"""Check the Godot scene against the exact map and original Blender files."""
from pathlib import Path
import sys,hashlib,struct,zlib,json
import numpy as np
root=Path(sys.argv[1])
stage=Path('game/station')
meta=json.loads((stage/'street.json').read_bytes())
zone=json.loads((root/'zone.json').read_bytes())
raw=(root/'world.tar.xz').read_bytes()
assert hashlib.sha1(('blob %s\0'%len(raw)).encode()+raw).hexdigest()=='282643d752d77ac34f285389329274f8d7d1f6f7'
street=next(r for r in zone['道路高度'] if r['名字']=='站前街')
assert street==meta['street']
assert street['宽']==16 and street['人行道宽']==3 and street['分段'][-1]['止']==1084
expected={f['properties']['id']:f['properties'] for f in zone['房子'] if f['properties'].get('street')=='站前街'}
actual=[f for f in meta['houses'] if f['street']=='站前街']
assert len(actual)==len(expected)==28 and {f['id'] for f in actual}==expected.keys()
for p in actual:
 f=expected[p['id']]
 assert p['number']==f['number'] and p['door']==f['door'] and [p['source']]==f['parts']
assert {419,462,2082,439}.issubset({p['id'] for p in meta['houses']})
for src,h in meta['blender'].items():
 assert hashlib.sha256((Path('docs/art-audio/blender/transport')/src).read_bytes()).hexdigest()==h
for i in [8874.1,8894.1]:
 assert any(p[0]=='shelter' and abs(p[1]+8952.1-i)<.001 for p in meta['props'])
sources=set()
for filename in ['willow','street','rooms']:
 raw=(stage/(filename+'.bin')).read_bytes()
 buf=memoryview(zlib.decompress(raw[4:]))
 assert len(buf)==int.from_bytes(raw[:4],'little')
 count=struct.unpack_from('<I',buf)[0];offset=4;total=0
 for _ in range(count):
  size=struct.unpack_from('<I',buf,offset)[0];offset+=4
  key=bytes(buf[offset:offset+size]).decode();offset+=size
  n,m=struct.unpack_from('<II',buf,offset);offset+=8
  values=np.frombuffer(buf,'<f4',10*n,offset);offset+=40*n
  indices=np.frombuffer(buf,'<u4',m,offset);offset+=4*m
  assert np.isfinite(values).all() and m%3==0 and indices.max()<n
  sources.add(key)
  total+=m//3
 assert offset==len(buf)
 print(filename,count,'meshes',total,'triangles')
assert all(t[0] in sources for t in meta['props'])
assert all(k in sources for k in meta['vehicles'])
for bank in {k.split('_')[0] for k in meta['vehicles']}:
 assert all(bank+'_w'+str(k) in sources for k in range(4))
print('Map blob, route, 28 addresses, footprints, door coordinates, 5 source hashes, street furniture, buses and cars OK.')
print('Street level adjustments (m):',[(a['number'],round(a['level']-a['base'],2)) for a in actual if a['level']!=a['base']])

# Openings are projected onto the centreline of the original outer wall.
import math
spaces=meta['spaces']
assert len(spaces)==33 and sum(p['levels'] for p in spaces)==90
assert set(p['id'] for p in spaces)==set(expected)|{419,462,2082,2087,2088}
assert set(meta['kits'])<=sources
for p in spaces:
 a=p['yaw']
 address=next(h for h in meta['houses'] if h['id']==p['id'])
 if address['door']:
  x=p['x']+8952.1+math.cos(a)*p['door']+math.sin(a)*p['depth']*.5
  y=p['z']+7078.9-math.sin(a)*p['door']+math.cos(a)*p['depth']*.5
  assert math.dist((x,y),address['door'])<.14
 assert p['levels']==zone['房子高度'][str(p['id'])][1]
 assert p['drop']/p['steps']<=.17401
 assert p['depth']-p['run']>=4.73 and p['width']*.5-p['stair']>=1.91
 for kit,*params in p['items']:
  assert (kit if kit.startswith('oak_') else 'kit_'+kit) in sources
print('33 buildings and 90 levels, entrance offsets < 14 cm, interior kits, step heights and landings OK.')
from fitcheck import audit
audit(spaces)

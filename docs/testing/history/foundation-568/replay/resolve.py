from service import *
import re
base=load(b.parent/'assets560/landed.json')
off=base['offline_assets']
atlas=Path('game/assets/cache/furniture-atlas.png')
if not atlas.exists():atlas=Path('game/assets/cache/furniture_atlas.png')
assert sha256(atlas.read_bytes()).hexdigest()==off['png_sha256']
exports=load(b/'export4/parts.json')
assets=exports['parts']|load(q/'shirts1/parts.json')['parts']|load(q/'tails1/parts.json')['parts']
commands={}
for name,row in off['layers'].items():
 key=name.replace('/','-')
 if row['empty']:
  assert name in exports['occluded'] and key not in assets
 else:
  assert assets[key]['crop']==name and assets[key]['asset']==row['asset']
 for request in row['requests']:
  assert request not in commands
  commands[request]=key if not row['empty'] else None
assert set(commands)=={f"{k.partition('/')[0]}/{i}" for k in off['layers'] for i in range(4)}
variants=json.loads(re.search(r'const PRODUCTS=(\{.*\})',Path('game/scripts/gameplay/cafe_dining_sets.gd').read_text()).group(1))
assert len(variants)==5
views=load(q/'beverage.json')['views']
proof=[]
for item,rotations in off['products'].items():
 name=item.partition(':')[2]
 assert len(rotations)==4
 for t,parts in enumerate(rotations):
  for row in parts:
   seq=[commands[f"{op}/{row['turn']}"] if op not in ('payload','heat') else '@'+op for op in row['sequence']]
   if name=='beverage':assert [('@_station_payloads' if slot=='@payload' else slot) for slot in seq]==views[t]['layers']
  if name in variants:
   variant=variants[name]
   table,seat=parts
   assert table['anchor']==[0,0] and seat['anchor']==[[0,1],[-1,0],[0,-1],[1,0]][t] and seat['turn']==t
   for slot in ('table','seat','back'):
    p=assets[f'{variant}-{t}-{slot}']
    assert p['turn']==t and p['slot']==slot and p['seat']==seat['kind'] and p['asset']=='dining:'+name
    if slot=='table':
     ref=base['square_dining'][t]
     for k,point in ref['anchors'].items():
      assert p[k]==point,(name,t,k)
  elif name in ('chair','plant','lamp','table'):
   for part in {'chair':['chair_seat','chair_back'],'table':['table_body']}.get(name,[name]):assert commands[f'{part}/{t}']
  elif name=='register':
   for mode in ['idle','paying','recent']:assert assets[f'register-{t}-{mode}']['turn']==t
  elif name=='bin':assert 'bin' in assets and assets['bin-trash']['offset']==[0,-25]
  else:assert parts[0]['sequence']
  proof.append([item,t])
roster=set()
for fixture in ('roles','valid1','valid2','valid3','counter','dirty2'):
 for row in load(b/'saveguard'/fixture/'requests.json'):
  if row[0]=='prop':continue
  kind,s,back,c,*etc=row
  view='back' if back else 'front'
  if kind=='body':k=f'shirt-{s}-{view}-{c}'
  elif kind=='head':
   toque,fur=etc
   assert fur==['efe5c7','c68b46','efe5c7'][s]
   k=f'head-{s}-{view}-'+('closed' if c and not back else 'open')+('-chef' if toque else '')
  else:
   assert kind=='wear' and c
   k=f'apron-{s}-{view}'
  assert k in assets
  roster.add(tuple(row))
print(len(proof),len(commands),len(roster))
(q/'resolution.json').write_text(json.dumps(dict(source_game='fdaa593e77479eb20d2b2a3730d995e3f8bc3268',scope='Source bindings only. No display, hit or pose acceptance.',atlas_requests=len(commands),empty=exports['occluded'],products=len(off['products']),turns=len(proof),dining_assemblies=4*len(variants),observed_body_requests=len(roster)),indent=2))

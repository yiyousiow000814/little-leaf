import sys,math,json,hashlib,collections
from pathlib import Path
from PIL import Image
d=Path(__file__).resolve().parent/sys.argv[1]
doc=json.loads((d/'walls.json').read_bytes())
for k,t in doc['textures'].items():
 p=d/t['file']
 assert hashlib.sha256(p.read_bytes()).hexdigest()==t['sha256']
 with Image.open(p) as img:
  assert hashlib.sha256(img.tobytes()).hexdigest()==k
def verify(row):
 layers=row['layers']
 pts=row['points']
 assert len(set(map(tuple,pts)))==len(pts)
 def xy(t,y,h):
  x,z=(t,y) if w['axis']=='x' else (y,t)
  return [39*(x-z),19.5*(x+z)-h]
 def test(ids,coords):
  assert len(ids)==len(coords)
  for i,p in zip(ids,coords):
   assert math.dist(pts[i],p)<.00002,(i,pts[i],p)
 for x in layers:
  assert str(x['type'])+str(x['id'])==x['tie']
  for q in x['quads']:
   assert len(q['points'])==len(q['tint'])>=3
   assert all(0<=p<len(pts) for p in q['points'])
   if q['texture']:assert q['texture'] in doc['textures'] and len(q['uv'])==len(q['points'])
 if len(row['walls'])==1:
  assert len(layers)==4
  w=row['walls'][0];h=dict(half=58,full=128)[w['height']]
  n=3 if w['material']=='original' else 1
  for i,part in enumerate(layers):
   a,b=i/4,(i+1)/4
   assert part['span']==[a,b] and abs(part['depth']-((a+b)/2+.13))<1e-6
   quads=part['quads']
   assert len(quads)==n+1+(i==3)
   test(quads[0]['points'],[xy(a,.13,0),xy(b,.13,0),xy(b,.13,h),xy(a,.13,h)])
   test(quads[n]['points'],[xy(a,.13,h),xy(b,.13,h),xy(b,-.13,h),xy(a,-.13,h)])
   if n==1:assert quads[0]['uv']==[[a,1],[b,1],[b,0],[a,0]]
   if i:
    for q,r in zip(quads[:n+1],layers[i-1]['quads']):
     assert q['points'][0]==r['points'][1] and q['points'][3]==r['points'][2]
   if i==3:test(quads[-1]['points'],[xy(b,.13,0),xy(b,-.13,0),xy(b,-.13,h),xy(b,.13,h)])
 else:
  assert len(row['walls'])==21 and len(row['mat'])==2 and row['threshold']
  assert len([x for x in layers if x['type']=='built_wall'])==84
  for obj in row['attachments']:
   slices=[x for x in layers if x['type']=='opening_frame' and x['id']==obj['id']]
   assert [x['part'] for x in slices[:3]]==['reveal','start','end']
   for p,q in zip(slices[3:],slices[4:]):assert p['span'][1]==q['span'][0]
   assert all(x['quads'] for x in slices[3:])
 print(name,len(pts),len(layers),sum(len(x['quads']) for x in layers))
assert len(doc['ordinary'])==19
for name,row in doc['ordinary'].items():verify(row)

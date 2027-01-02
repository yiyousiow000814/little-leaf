#!/usr/bin/env python3
"""Exact placement-only audit; no model packets or live project modified."""
from pathlib import Path
import json,hashlib,collections,re,copy
R=Path(__file__).resolve().parent
OLD=Path('/tmp/ll-westbay-11470-20270102')
BANKS=OLD/'b58-candidate/game/terrain/rooms/decor'
AUD=json.loads((OLD/'b58v2-source-audit.json').read_text())
LOCK=json.loads((OLD/'b58v2-handoff/lock.json').read_text())
DELTA=Path('/tmp/ll-v3-asset-independent/b58-b63-b65-latest-live-delta.json')
expect={'park':'19eee5bd928d5d39dd004ac4e50016ac2c8f5875','mai':'5a284804f7136a90afd0d5203b5594e61099f75a','qiaotou':'ea7b0cc2f823149b723ab11de19fb244195cc67b','luoyu':'0913e0ad2744abc89cd9e9371d1f43060366a2cb'}
def oid(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def canonical(x):return json.dumps(x,separators=(',',':'),ensure_ascii=False,sort_keys=True).encode()
assert oid(DELTA.read_bytes())=='e93923a27f2001780fc45b008401aac9b720ad37'
delta=json.loads(DELTA.read_bytes())
data=[json.loads((R/f'author-subset-{i}.json').read_text()) for i in range(2)]
latest={}
for group in data:
 for t in group['tables']:
  assert any(v=={'path':t['path'],'sha':t['sha']} for v in delta['refs'])
  for h in t['rows']:
   key=str(h['编号']);assert key not in latest
   assert AUD['live'][key]['path']==t['path']
   latest[key]=(t['path'],t['sha'],h)
assert set(latest)==set(AUD['live']) and len(latest)==47
cat={x['key']:x for x in data[1]['catalog']}
banks={};inputs={}
for k,sha in expect.items():
 b=(BANKS/(k+'.bin')).read_bytes();assert oid(b)==sha
 n=int.from_bytes(b[:4],'little');m=json.loads(b[4:4+n]);raw=b[4+n:];banks[k]=m
 inputs[k]={'blob':sha,'rawSha256':hashlib.sha256(raw).hexdigest(),'rawBytes':len(raw),'plansSha256':hashlib.sha256(canonical(m['plans'])).hexdigest(),'planCount':len(m['plans'])}
station_src=(OLD/'b58v2-runtime/game/town/station_rooms.gd').read_bytes()
portals=set(re.findall(r'"(\d+)":Vector3',station_src.decode().split('static func')[0]))
assert {'17449','17451','17654','17657'}<=portals
assert not {'11051','11082','11084','11090'} & set(latest)
def near(a,b,tol=1e-5):return abs(float(a)-float(b))<=tol
def yaw(a,b):return abs((float(a)-float(b)+180)%360-180)<1e-5
def basekey(row):return row[0].split('#screen_',1)[0]
def shares(row,x):
 return basekey(row)==x[0] and near(row[1],x[1]) and near(row[3],-x[2]) and yaw(row[4],x[4]) and row[5]==x[5]
def same(row,x,offset):
 return shares(row,x) and near(row[2],offset+x[3])
def roomid(x):return (x['层'],x['名'],tuple(x['范围']))
def supports(items,rom):
 off=[]
 for x in rom.get('东西',[]):
  matches=[r for r in items if shares(r,x)]
  if len(matches)==1:off.append(round(matches[0][2]-x[3],5))
 return collections.Counter(off)
def status_for(id,key):
 return 'HOLD_PORTAL' if key=='park' and id in portals else None
def placement(old,new,offset):
 return [new[0],new[1],offset+new[3],-new[2],new[4],new[5],copy.deepcopy(old[6])]
allrows=[];deltas=[];nondiff=[]
for id,(path,source_sha,new_house) in latest.items():
 prev=AUD['live'][id]['author_now'];bank=AUD['live'][id]['bank'];plan=banks[bank]['plans'][id];items=plan['items']
 assert len(prev['房间'])==len(new_house['房间'])
 assert not any(prev[k]!=new_house[k] for k in prev if k!='房间')
 for ri,(p,n) in enumerate(zip(prev['房间'],new_house['房间'])):
  assert roomid(p)==roomid(n)
  before=p.get('东西',[]);after=n.get('东西',[])
  assert len(before)==len(after)
  diff=[(i,x,y) for i,(x,y) in enumerate(zip(before,after)) if x!=y]
  if not diff:continue
  assert all(p[k]==n[k] for k in p if k!='东西')
  off=supports(items,p)
  for src_index,old,new in diff:
   candidates=[(i,row,round(row[2]-old[3],5)) for i,row in enumerate(items) if shares(row,old)]
   # Source has a unique room identity; actual row must be uniquely identified and
   # its floor lift supported by a second unchanged author item in that same room.
   resolved=[(i,row,h) for i,row,h in candidates if off[h]>=2 and (p['层']!=1 or near(h,0))]
   expected_scope='B63' if ('收音机' in old[0] or '唱机' in old[0] or '音箱' in old[0] or '音箱' in new[0]) else 'OTHER_EXACT_AUTHOR_DELTA'
   record={'bank':bank,'id':id,'path':path,'sourceSha':source_sha,'room':list(roomid(p)),'sourceIndex':src_index,'oldAuthor':old,'newAuthor':new,'scope':expected_scope,'floorSupport':dict(off),'candidateMatches':[(i,h) for i,row,h in candidates]}
   if len(resolved)!=1:
    record['status']='HOLD_AMBIGUOUS_OR_NO_RUNTIME_MATCH'
   else:
    i,row,h=resolved[0];nr=placement(row,new,h)
    # Preserve exact runtime numeric representations for author-unchanged axes.
    for runtime_i,author_i in [(1,1),(2,3),(3,2),(4,4)]:
     if old[author_i]==new[author_i]:nr[runtime_i]=row[runtime_i]
    record.update({'index':i,'oldRuntime':row,'newRuntime':nr,'floorOffset':h,'modelPresent':new[0] in banks[bank]['models']})
    if old[0].startswith('台_'):assert not row[6],'Tabletop item must retain no physical collision'
    if status_for(id,bank):record['status']='HOLD_PORTAL'
    elif len(new)>6 or len(old)>6:record['status']='HOLD_EXTRA_OPTIONS'
    elif len(new[5])!=3 or any(not c.isdigit() or int(c)>=len(plan['colors']) for c in new[5]):record['status']='HOLD_COLOR'
    elif old[0]==new[0] and new[0] in banks[bank]['models']:record['status']='READY_EXISTING_MODEL'
    elif new[0] in banks[bank]['models']:record['status']='READY_EXISTING_MODEL'
    elif new[0] in cat and new[0].startswith('台_') and not row[6]:record['status']='WAIT_EXACT_MODEL_PACKET'
    else:record['status']='HOLD_NEW_MODEL_OR_COLLISION'
   deltas.append(record)
# Compare our independent current vs old raw author rows with b18's delta count and identities.
expect_pairs=collections.Counter((h['id'],d['floor'],d['name'],tuple(a),tuple(b)) for h in delta['diffs'] for d in h['diffs'] for a,b in zip(d['removed'],d['inserted']))
actual_pairs=collections.Counter((d['id'],d['room'][0],d['room'][1],tuple(d['oldAuthor']),tuple(d['newAuthor'])) for d in deltas)

if actual_pairs!=expect_pairs:
 print("ACTUAL_ONLY",list((actual_pairs-expect_pairs).items()))
 print("EXPECTED_ONLY",list((expect_pairs-actual_pairs).items()))
 assert actual_pairs==expect_pairs
# Exact approved previous source-only B58 v2 two house rows, reconfirm latest source.
b58=[]
for e in LOCK['edits']:
 bank,id=e['bank'],e['id'];path,srcsha,h=latest[id];plan=banks[bank]['plans'][id]
 r=[r for r in h['房间'] if r['层']==e['layer'] and r['名']==e['room'] and r['范围']==e['room_range']]
 assert len(r)==1;rom=r[0];assert id not in portals and not e['new_overlap'] and e['new_tv_slipper_triangle_pairs']==0
 for key,idx,old,new in [('TV',e['tv_index'],e['old_tv'],e['new_tv']),('slippers',e['slip_index'],e['old_slippers'],e['new_slippers'])]:
  assert plan['items'][idx]==old
  target=[x for x in rom['东西'] if same(new,x,e['floor'])]
  assert len(target)==1
  if key=='TV':
   assert new[0].endswith('#screen_'+str(target[0][-1]['画面']))
   assert all(new[0].rsplit('#screen_',1)[0]+'#screen_'+str(s) in banks[bank]['models'] for s in range(7))
  assert new[0] in banks[bank]['models']
  b58.append({'bank':bank,'id':id,'path':path,'sourceSha':srcsha,'room':list(roomid(rom)),'index':idx,'oldRuntime':old,'newRuntime':new,'scope':'B58','status':'READY_EXISTING_MODEL','previousCollisionQA':{'refs':e['fixed_collision_refs'],'new_overlap':e['new_overlap'],'tvSlipperPairs':e['new_tv_slipper_triangle_pairs']}})
# Record TV-bearing exact current plans and source TV targets.
tvs=[]
for id,(path,srcsha,h) in latest.items():
 bank=AUD['live'][id]['bank'];plan=banks[bank]['plans'][id]
 old=[x for x in plan['items'] if '电视' in x[0]]
 src=[{'room':list(roomid(r)),'item':x} for r in h['房间'] for x in r.get('东西',[]) if '电视' in x[0]]
 if not old and not src:continue
 state='HOLD_PORTAL' if status_for(id,bank) else 'HOLD_COLLISION_6.271MM' if id=='11091' else 'REVIEW_READY_B58' if id in ['17604','11737'] else 'ALREADY_INSTALLED'
 if state=='ALREADY_INSTALLED':
  assert len(old)==len(src)==1 and shares(old[0],src[0]['item'])
  s=src[0]['item'];assert old[0][0].endswith('#screen_'+str(s[-1]['画面']))
 tvs.append({'id':id,'bank':bank,'status':state,'actual':old,'latest':src})
assert collections.Counter(x['status'] for x in tvs)=={'ALREADY_INSTALLED':9,'REVIEW_READY_B58':2,'HOLD_COLLISION_6.271MM':1,'HOLD_PORTAL':3}
out={'author':delta['author'],'production':delta['runtime'],'inputs':inputs,'portalLock':{'blob':oid(station_src),'ids':sorted(portals)},'all47':sorted(latest),'excludedMaiqiuA18':['11051','11082','11084','11090'],'tv_inventory':tvs,'B58':b58,'author_deltas':deltas}
(R/'placement-ledger.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print('BANKS',[(k,x['planCount'],x['blob']) for k,x in inputs.items()])
print('TV',collections.Counter(x['status'] for x in tvs),'READY_B58_ROWS',len(b58))
print('DELTA',collections.Counter((d['scope'],d['status']) for d in deltas))
for d in deltas:
 print(d['scope'],d['status'],d['bank'],d['id'],d.get('index'),d['oldAuthor'][0],'->',d['newAuthor'][0],'floor',d.get('floorOffset'),'support',d['floorSupport'])

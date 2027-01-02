#!/usr/bin/env python3
"""Isolated placement overlay. Assets are installed separately; never mutate input."""
import argparse,json,hashlib,zlib,copy
from pathlib import Path
R=Path(__file__).resolve().parent
LEDGER=json.loads((R/'placement-ledger.json').read_text(encoding='utf-8'))
SOURCE=json.loads((R/'audio-source-lock.json').read_text(encoding='utf-8'))
def oid(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def canon(x):return json.dumps(x,separators=(',',':'),ensure_ascii=False,sort_keys=True).encode()
def read_bank(b):
 n=int.from_bytes(b[:4],'little');assert 4+n<=len(b)
 return json.loads(b[4:4+n]),b[4+n:]
def pack(m,raw):
 h=json.dumps(m,separators=(',',':'),ensure_ascii=False).encode()
 return len(h).to_bytes(4,'little')+h+raw
def validate_packets(parts,raw):
 assert isinstance(parts,list) and parts
 seen=set()
 for p in parts:
  assert len(p)==10,p
  for span in p[4]+p[5:10]:
   if not span:continue
   assert len(span)==3 and all(type(x)==int for x in span),span
   off,n,un=span;assert off>=0 and n>0 and un>0 and off+n<=len(raw),span
   if tuple(span) in seen:continue
   seen.add(tuple(span));assert len(zlib.decompress(raw[off:off+n]))==un,span
 return len(seen)
EXPECTED_B58={'park':'411fc77e9277d198a950b409fb0301f2ae63b455','qiaotou':'0a77e2a32ed1978148e223cc4528982e69f23ad8'}
def apply(root,out,diagnostic,other,lockpath):
 root=root.resolve();out=out.resolve()
 if out==root or root in out.parents or (out.exists() and list(out.iterdir())):raise ValueError('Output must be a new empty isolated directory outside the input checkout')
 assert not (diagnostic and other),'Do not expand diagnostics'
 rows=list(LEDGER['B58'])
 if not diagnostic:
  rows += [r for r in LEDGER['author_deltas'] if r['scope']=='B63' and r['status']=='WAIT_EXACT_MODEL_PACKET']
  if other:raise ValueError('Optional placement evidence is separate: only contact-verified rows may be reconsidered after final furniture-owner re-audit; do not apply here.')
  if not lockpath:raise ValueError('Combined placement must wait for separately verified model-only banks and their exact lock')
  lock=json.loads(lockpath.read_text(encoding='utf-8'))
  assert lock['author']==LEDGER['author'],'wrong author'
 else:lock=None
 assert len(rows)==(4 if diagnostic else 18)
 assert len({(x['bank'],x['id'],x['index']) for x in rows})==len(rows)
 pending={}
 # All banks are checked before any output; never produce half-batches.
 for bank,expected in LEDGER['inputs'].items():
  p=root/'game/terrain/rooms/decor'/f'{bank}.bin'; b=p.read_bytes();m,raw=read_bank(b)
  assert hashlib.sha256(canon(m['plans'])).hexdigest()==expected['plansSha256'],f'{bank}: changed plan preimage; re-audit instead of overwrite'
  bankrows=[r for r in rows if r['bank']==bank]
  if not bankrows:continue
  if diagnostic:
   assert oid(b)==expected['blob'],f'{bank}: original bank mismatch'
  else:
   entry=lock['banks'][bank];assert oid(b)==entry['inputBlob'],f'{bank}: model-only bank differs from checked lock'
   model_names={r['newRuntime'][0] for r in bankrows if r['scope']=='B63'}
   for key in model_names:
    for source in [x for x in SOURCE if x['key']==key]:
     assert entry['sources'][source['name']]==source['sha'],f'{bank}: model source mismatch {source["name"]}'
    assert key in m['models'],f'{bank}: missing exact model {key}'
    count=validate_packets(m['models'][key],raw)
    print('MODEL_PACKET',bank,key,count)
  original=copy.deepcopy(m)
  for row in bankrows:
   assert row['id'] not in LEDGER['portalLock']['ids'] and row['id'] not in LEDGER['excludedMaiqiuA18']
   p=m['plans'][row['id']]
   assert p['items'][row['index']]==row['oldRuntime'],f'{bank}/{row["id"]}: exact row mismatch'
   assert row['newRuntime'][0] in m['models'],f'{bank}: missing new model'
   if row['scope']=='B63':
    assert row['oldRuntime'][1:5]==row['newRuntime'][1:5] and not row['oldRuntime'][6] and not row['newRuntime'][6]
   p['items'][row['index']]=row['newRuntime']
  assert {k:v for k,v in m.items() if k!='plans'}=={k:v for k,v in original.items() if k!='plans'}
  targets={(r['id'],r['index']) for r in bankrows}
  for id,p in original['plans'].items():
   now=m['plans'][id]
   assert {k:v for k,v in now.items() if k!='items'}=={k:v for k,v in p.items() if k!='items'}
   assert len(p['items'])==len(now['items'])
   assert {(id,i) for i,(a,c) in enumerate(zip(p['items'],now['items'])) if a!=c}=={x for x in targets if x[0]==id}
  data=pack(m,raw);mm,rr=read_bank(data)
  assert mm==m and rr==raw and hashlib.sha256(raw).digest()==hashlib.sha256(rr).digest()
  if diagnostic:assert oid(data)==EXPECTED_B58[bank],(bank,oid(data))
  pending[bank]=(data,oid(b),len(bankrows),hashlib.sha256(raw).hexdigest())
 # No writing before all banks and model locks have passed.
 for bank,(b,prev,n,raw_hash) in pending.items():
  p=out/'game/terrain/rooms/decor'/f'{bank}.bin';p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
  print('PLACEMENT_OVERLAY',bank,prev,'->',oid(b),'rows',n,'raw_sha256_unchanged',raw_hash)
 print('COMPLETE_ROWS',sum(x[2] for x in pending.values()),'MODE','B58_DIAGNOSTIC_ONLY' if diagnostic else 'COMBINED_PENDING_NATIVE')
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('--input',required=True,type=Path);p.add_argument('--out',required=True,type=Path)
 p.add_argument('--diagnostic-b58-only',action='store_true')
 p.add_argument('--include-other-author-deltas',action='store_true')
 p.add_argument('--model-lock',type=Path)
 a=p.parse_args();apply(a.input,a.out,a.diagnostic_b58_only,a.include_other_author_deltas,a.model_lock)

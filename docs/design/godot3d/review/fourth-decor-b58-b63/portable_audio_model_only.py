"""Deterministic append-only 13 exact audio models, four existing décor packs. No plan edits."""
#!/usr/bin/env python3
# Exact B63 audio model-only rebuild; no plan changes, no production modifications.
import argparse,shutil,os
import ast,collections,copy,hashlib,json,pathlib,struct,subprocess,zlib,numpy as np
p=argparse.ArgumentParser()
p.add_argument('--repo',type=pathlib.Path,required=True,help='repository with exact author/runtime commits; read-only git show')
p.add_argument('--out',type=pathlib.Path,required=True,help='new empty staging directory; do not target game')
p.add_argument('--materialized',type=pathlib.Path,help='optional QA fixture directory with source/, base/, decor_bake.py and texture-share.py')
args=p.parse_args()
R=args.out.resolve()
assert not R.exists() or not any(R.iterdir()),'output must be new or empty'
R.mkdir(parents=True,exist_ok=True)
Q=R/'candidate';Q.mkdir(exist_ok=True)
SOURCE=R/'source';SHARED=R/'shared';BASE=R/'base';BASE.mkdir()
code_path=R/'decor_bake.py'
author='cd550a02e1cb21732cafb89e80c88a70af2dde3a';runtime='865de35a8f5ba3dda9bd3f4f6ce9cd7f62e74c38'
source_lock={'清单.json': 'ddbcecdf3ec0f3b177db9391c869fcffd85fb7f2', '台_布面音箱.glb': '57a70ede9e42b06908b9166b8c3c5a4c67f7a0a3', '台_布面音箱_t0_底.png': '21fffbf00917b4e9aabd34c6220248543355e909', '台_布面音箱_t0_权.png': 'dd24529ee4ea3605ff749012c4591d1f001e26f4', '台_布面音箱小.glb': 'f1c56df92bc67ee396cc808fa35d1ea60665d98b', '台_布面音箱小_t0_底.png': '21fffbf00917b4e9aabd34c6220248543355e909', '台_布面音箱小_t0_权.png': 'dd24529ee4ea3605ff749012c4591d1f001e26f4', '台_条形音箱.glb': 'ee42a81a141d677c9f5cd757edf0a7ff7cd162e2', '台_条形音箱_t0_底.png': '21fffbf00917b4e9aabd34c6220248543355e909', '台_条形音箱_t0_权.png': 'dd24529ee4ea3605ff749012c4591d1f001e26f4', '台_直筒音箱.glb': '0b462177ddd8035358cf767b0a01f1a1ff7477cb', '台_直筒音箱_t0_底.png': '21fffbf00917b4e9aabd34c6220248543355e909', '台_直筒音箱_t0_权.png': 'dd24529ee4ea3605ff749012c4591d1f001e26f4', '台_带屏幕的音箱.glb': 'e9ae2222ca430c9b9ab369fe61649a24cd85dfbf', '台_带屏幕的音箱_t0_底.png': '21fffbf00917b4e9aabd34c6220248543355e909', '台_带屏幕的音箱_t0_权.png': 'dd24529ee4ea3605ff749012c4591d1f001e26f4', '台_圆音箱.glb': '5e94dcb2e84dc831107aac54a13fcdc913fce917', '台_圆音箱_t0_底.png': '21fffbf00917b4e9aabd34c6220248543355e909', '台_圆音箱_t0_权.png': 'dd24529ee4ea3605ff749012c4591d1f001e26f4', '台_圆饼音箱.glb': 'bc2e7cbdd570477fb08e1fc22f0aa2a129ad168a', '台_圆饼音箱_t0_底.png': '21fffbf00917b4e9aabd34c6220248543355e909', '台_圆饼音箱_t0_权.png': 'dd24529ee4ea3605ff749012c4591d1f001e26f4'}
expected={'park': 'd964c69a87b8c8c92dee2fab9fe4fa9882adc7a3', 'mai': '0b13279d2c809f90f2ff848ccfc491d3123b802b', 'qiaotou': 'f2c6c27e2f2218c11e12112d426c7fcad45e9338', 'luoyu': '800972b1d0158ddd3eda5d7b6601aacaef467bfb'}
old_locks={'park': '19eee5bd928d5d39dd004ac4e50016ac2c8f5875', 'mai': '5a284804f7136a90afd0d5203b5594e61099f75a', 'qiaotou': 'ea7b0cc2f823149b723ab11de19fb244195cc67b', 'luoyu': '0913e0ad2744abc89cd9e9371d1f43060366a2cb'}
def obj_hash(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def stage(ref,path,dest,sha):
 raw=subprocess.check_output(['git','-C',str(args.repo),'show',ref+':'+path])
 assert obj_hash(raw)==sha,(path,obj_hash(raw),sha)
 dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
if args.materialized:
 q=args.materialized.resolve()
 shutil.copytree(q/'source',SOURCE)
 for k,sha in old_locks.items():shutil.copyfile(q/'base'/(k+'.bin'),BASE/(k+'.bin'))
 shutil.copyfile(q/'decor_bake.py',code_path)
 shutil.copyfile(q/'texture-share.py',R/'texture-share.py')
else:
 prefix='docs/design/world/codex/共用/装修/东西/'
 for f,sha in source_lock.items():stage(author,prefix+f,SOURCE/'共用/装修/东西'/f,sha)
 (SOURCE/'source-lock.json').write_text(json.dumps(source_lock,ensure_ascii=False,indent=2))
 for k,sha in old_locks.items():stage(runtime,'game/terrain/rooms/decor/'+k+'.bin',BASE/(k+'.bin'),sha)
 stage(runtime,'tools/country/decor_bake.py',code_path,'2cdf7ca6d84be46a89cf5122ee795871c8d89922')
 stage(author,'docs/design/world/codex/麦丘村/合体回答/贴图共用.py',R/'texture-share.py','136b35cc473a29d035743b0010a88596c702ba41')
assert obj_hash((R/'texture-share.py').read_bytes())=='136b35cc473a29d035743b0010a88596c702ba41'
shutil.copytree(SOURCE,SHARED)
subprocess.run([__import__('sys').executable,str(R/'texture-share.py'),str(SHARED),'共用/装修/东西/tex','共用/装修/东西'],check=True)

def git(p):return subprocess.check_output(['git','hash-object',str(p)],text=True).strip()
assert git(code_path)=='2cdf7ca6d84be46a89cf5122ee795871c8d89922'
src=code_path.read_text();node=next(n for n in ast.parse(src).body if isinstance(n,ast.ClassDef) and n.name=='Library')
stock_code=ast.get_source_segment(src,node)
# Same normalized uint16 RGBA decode already independently accepted for B58.
# Same exact normalized uint16 RGBA decoding as accepted B58 converter blob 082f366f0fa17afb4fe0e9b16d171f0f38cc6314.
old="n = {'VEC3':12,'VEC2':8,'SCALAR':2}[acc['type']]"
new="n = {'VEC4':4,'VEC3':3,'VEC2':2,'SCALAR':1}[acc['type']]*{5126:4,5123:2}[acc['componentType']]"
assert stock_code.count(old)==1;stock_code=stock_code.replace(old,new)
old="rgb = np.frombuffer(data(attrs['COLOR_0']),'<f4').reshape((-1,3))\n                    vc = np.column_stack((rgb,np.ones(len(rgb),'<f4'))).tobytes()"
new="color=doc['accessors'][attrs['COLOR_0']];raw=data(attrs['COLOR_0'])\n                    if color['componentType']==5123:\n                        assert color['type']=='VEC4' and color.get('normalized') is True\n                        vc=(np.frombuffer(raw,'<u2').astype('<f4')/np.float32(65535.)).tobytes()\n                    else:\n                        assert color['componentType']==5126\n                        if color['type']=='VEC4':vc=raw\n                        else:\n                            assert color['type']=='VEC3'\n                            rgb=np.frombuffer(raw,'<f4').reshape((-1,3))\n                            vc=np.column_stack((rgb,np.ones(len(rgb),'<f4'))).tobytes()"
assert stock_code.count(old)==1;stock_code=stock_code.replace(old,new)
a={};exec(stock_code,{'Path':pathlib.Path,'json':json,'struct':struct,'zlib':zlib,'np':np},a)
Original=a['Library']
# Single external-image reader adaptation required after exact author dedup. Geometry/material packet code stays byte-identical.
before="tex.append(self.store(view(doc['images'][i]['bufferView'])))"
after="""im=doc['images'][i]
                    if 'uri' in im:
                        p=(self.path/im['uri']).resolve()
                        assert p.is_relative_to(self.path.resolve()/'tex')
                        tex.append(self.store(p.read_bytes()))
                    else:
                        tex.append(self.store(view(im['bufferView'])))"""
assert stock_code.count(before)==1
ns={};exec(stock_code.replace(before,after),{'Path':pathlib.Path,'json':json,'struct':struct,'zlib':zlib,'np':np},ns)
Shared=ns['Library']
keys_by_bank={
 'park':['台_圆音箱','台_布面音箱小','台_带屏幕的音箱'],
 'mai':['台_布面音箱'],
 'qiaotou':['台_圆音箱','台_布面音箱小','台_带屏幕的音箱','台_条形音箱','台_直筒音箱'],
 'luoyu':['台_圆音箱','台_圆饼音箱','台_带屏幕的音箱','台_直筒音箱']
}
pre={
 'park':'19eee5bd928d5d39dd004ac4e50016ac2c8f5875',
 'mai':'5a284804f7136a90afd0d5203b5594e61099f75a',
 'qiaotou':'ea7b0cc2f823149b723ab11de19fb244195cc67b',
 'luoyu':'0913e0ad2744abc89cd9e9371d1f43060366a2cb'
}
lock=json.loads((SOURCE/'source-lock.json').read_text())
p=SOURCE/'共用/装修/东西'
for name,sha in lock.items():assert git(p/name)==sha
def packet(payload,span):
 off,sz,raw=span
 assert 0<=off and off+sz<=len(payload)
 out=zlib.decompress(payload[off:off+sz]);assert len(out)==raw
 return out
def pieces_semantic(data,pieces):
 return [[*r[:4],[packet(data,x) for x in r[4]],*[packet(data,x) if x else b'' for x in r[5:]]] for r in pieces]
def spans(pieces):
 for r in pieces:
  yield from r[4]
  yield from [x for x in r[5:] if x]
allkeys=sorted(set(k for ks in keys_by_bank.values() for k in ks))
orig=Original(SOURCE)
for k in allkeys:orig.model(k)
# Independent standard original converter output source oracle; reuse only byte-exact compressed payloads.
out={'author':'cd550a02e1cb21732cafb89e80c88a70af2dde3a','runtime':'865de35a8f5ba3dda9bd3f4f6ce9cd7f62e74c38','banks':{}}
for bank,keys in keys_by_bank.items():
 f=BASE/(bank+'.bin');assert git(f)==pre[bank]
 raw=f.read_bytes();n=struct.unpack_from('<I',raw)[0]
 old=json.loads(raw[4:4+n]);payload=raw[4+n:]
 data=bytearray(payload)
 lib=Shared(SHARED)
 assert all(k not in old['models'] for k in keys)
 lib.index=copy.deepcopy(old)
 # Offset relative to payload, never change existing compressed spans.
 refs={}
 for records in old['models'].values():
  for sp in spans(records):
   sp=tuple(sp)
   if sp in refs:continue
   b=packet(payload,sp);refs[sp]=hashlib.sha256(b).digest()
 dedup={}
 for span,h in refs.items():dedup.setdefault(h,span)
 new_calls=0;reused=0
 def store(b):
  global new_calls,reused
  h=hashlib.sha256(b).digest();new_calls+=1
  if h in dedup and packet(data,dedup[h])==b:
   reused+=1;return list(dedup[h])
  z=zlib.compress(b,6);sp=[len(data),len(z),len(b)];data.extend(z);dedup[h]=sp;return sp
 lib.store=store
 for k in keys:
  lib.model(k)
  assert pieces_semantic(data,lib.index['models'][k])==pieces_semantic(orig.data,orig.index['models'][k]),k
 assert bytes(data[:len(payload)])==payload
 assert all(lib.index[k]==v for k,v in old.items() if k!='models')
 assert all(lib.index['models'][k]==v for k,v in old['models'].items())
 assert set(lib.index['models'])-set(old['models'])==set(keys)
 header=json.dumps(lib.index,separators=(',',':'),ensure_ascii=False).encode()
 post=struct.pack('<I',len(header))+header+data
 dst=Q/(bank+'.bin');dst.write_bytes(post)
 # Decode and validate all model offsets against real emitted bank bytes.
 size=struct.unpack_from('<I',post)[0];j=json.loads(post[4:4+size]);pout=post[4+size:]
 assert j==lib.index and pout[:len(payload)]==payload
 for key,rs in j['models'].items():
  for sp in spans(rs):packet(pout,sp)
 out['banks'][bank]={'inputBlob':git(dst),'preimage':pre[bank],
   'sources':{f:lock[f] for k in keys for f in [k+'.glb',k+'_t0_底.png',k+'_t0_权.png']},
   'keys':keys,'old_model_count':len(old['models']),'new_model_count':len(j['models']),
   'old_plans_count':len(old['plans']),'old_payload_bytes':len(payload),'added_payload_bytes':len(data)-len(payload),
   'packet_references':new_calls,'dedup_exact_raw_reused':reused,
   'old_payload_sha256':hashlib.sha256(payload).hexdigest(),'actual_output_sha256':hashlib.sha256(post).hexdigest()}
 print(bank, out['banks'][bank]['inputBlob'],'models',len(keys),'old/new payload',len(payload),len(data),'store',new_calls,'reuse',reused,'source semantic parity',len(keys))
(Q/'model-lock.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print('SOURCE MODELS',len(allkeys),'BANK MODEL RECORDS',sum(len(v) for v in keys_by_bank.values()),'old plan rows untouched',sum(x['old_plans_count'] for x in out['banks'].values()))

assert {k:v['inputBlob'] for k,v in out['banks'].items()}==expected, 'exact bank rebuild failed (check zlib version); do not integrate'
print('EXACT MODEL-ONLY REBUILD',expected)

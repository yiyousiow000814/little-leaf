#!/usr/bin/env python3
"""Prepare isolated headless checks; never run the full game or alter its checkout."""
from pathlib import Path
import argparse,json,struct,zlib,hashlib,shutil
from rebuild_from_git import HERE,LOCK,EXPECTED,oid,get,put
KEYS=['扶手椅_A@叶','扶手椅_C@叶','扶手椅_B@叶','扶手椅_A@麦','扶手椅_C@眠','扶手椅_A@眠']
p=argparse.ArgumentParser()
p.add_argument('--repo',required=True,type=Path);p.add_argument('--candidate',required=True,type=Path)
p.add_argument('--out',required=True,type=Path);p.add_argument('--base',default=LOCK['runtime_commit'])
a=p.parse_args();repo=a.repo.resolve();o=a.out.resolve();c=a.candidate.resolve()
if o==repo or repo in o.parents or (o.exists() and list(o.iterdir())):raise RuntimeError('Choose clean isolated QA output outside checkout')
game=o/'game';game.mkdir(parents=True)
for x in (HERE/'qa').iterdir():shutil.copy2(x,game/x.name)
for file,sha in LOCK['qa_inputs'].items():
 b=get(repo,a.base,file,sha)
 if file.endswith('park.gd'):
  # Exact methods extracted and diagnostic pose capture only; this source
  # file is kept as evidence instead of loading its unrelated dependencies.
  put(o,'original-park.gd',b)
 else:put(o,file,b)
for file,v in EXPECTED['files'].items():
 b=(c/file).read_bytes()
 assert oid(b)==v['candidate_git_blob'],file
 put(o,file,b)
put(game,'manifest.json',(HERE/'expected-manifest.json').read_bytes())
catalog=json.loads((game/'town/furnish/catalog.json').read_bytes())
bybank={}
for i,k in enumerate(KEYS):
 e=catalog[k];part=e[7] if len(e)>7 else 0;name='meshes'+(str(part) if part else '')+'.bin'
 bybank.setdefault(name,[]).append((i,e))
for name,rows in bybank.items():
 file='game/town/furnish/'+name;orig=repo/file;expected=LOCK['model_banks'][file]
 if orig.is_file():
  b=orig.read_bytes()
  if oid(b)!=expected:b=get(repo,a.base,file,expected)
 else:b=get(repo,a.base,file,expected)
 for i,e in rows:
  start,n,l=e[:3];blob=zlib.decompress(b[start:start+n]);assert len(blob)==l
  put(game,'model_packets/'+str(i)+'.bin',blob)
put(game,'model_packets/keys.json',json.dumps(KEYS,ensure_ascii=False).encode('utf-8'))
print('QA sandbox ready. No game checkout edits. Run Godot headless:')
print('godot --headless --path "'+str(game)+'" -s res://tv_check.gd')
print('godot --headless --path "'+str(game)+'" -s res://chair_pose_check.gd')

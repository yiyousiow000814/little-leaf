"""Read-only portable preflight. It never copies, imports, mounts or edits files.
Usage:
  python verify_a19_stage.py --repo /path/to/repository [--staged-game /path/to/isolated/game]
Required objects: the exact author/runtime refs recorded in the supplied manifest.
"""
from pathlib import Path
import subprocess, hashlib, csv, argparse, sys
p=argparse.ArgumentParser()
p.add_argument('--repo',type=Path,required=True)
p.add_argument('--staged-game',type=Path)
p.add_argument('--manifest',type=Path,default=Path(__file__).with_name('a19-install-manifest.tsv'))
a=p.parse_args()
with a.manifest.open(encoding='utf8',newline='') as f:rows=list(csv.DictReader(f,delimiter='\t'))
assert len(rows)==867
assert len({x['destination_game_path'] for x in rows})==867
assert sum(x['action']=='ISOLATED_STAGE_ONLY' for x in rows)==861
def git(*args):
 return subprocess.check_output(['git','-C',str(a.repo),*args],stderr=subprocess.DEVNULL)
def blob_hash(buf):
 return hashlib.sha1(b'blob '+str(len(buf)).encode()+b'\0'+buf).hexdigest()
failed=[];verified=0;staged=0
for row in rows:
 key=row['source_ref']+':'+row['source_git_path']
 try:
  actual=git('rev-parse','--verify',key).decode().strip()
  if actual!=row['git_blob_sha1']:raise ValueError('source Git blob mismatch')
  if int(git('cat-file','-s',actual))!=int(row['bytes']):raise ValueError('source size mismatch')
  verified+=1
  if a.staged_game:
   dest=a.staged_game/Path(row['destination_game_path']).relative_to('game')
   data=dest.read_bytes()
   if len(data)!=int(row['bytes']) or blob_hash(data)!=actual:raise ValueError('isolated staged bytes differ')
   staged+=1
 except Exception as e:failed.append((row['destination_game_path'],str(e)))
print('A19 repository objects verified:',verified,'/',len(rows))
if a.staged_game:print('A19 isolated staged bytes verified:',staged,'/',len(rows))
print('A19 failures:',len(failed))
for path,reason in failed:print('FAIL',path,reason)
sys.exit(bool(failed))

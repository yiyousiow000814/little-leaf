"""Verify exact target file Git object hashes for stock/full/diagnostic controls."""
import argparse, hashlib, json
from pathlib import Path
def blob(data):
    return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
a=argparse.ArgumentParser()
a.add_argument('worktree',type=Path)
a.add_argument('condition',choices=['stock','full','petals-off'])
a.add_argument('--manifest',type=Path,required=True)
a.add_argument('--diagnostic',type=Path,required=True)
args=a.parse_args()
rows=json.loads(args.manifest.read_text())
off=json.loads(args.diagnostic.read_text())
failed=[]
for r in rows:
    want=r['old_git_blob'] if args.condition=='stock' else r['new_git_blob']
    if args.condition=='petals-off' and r['path']==off['path']:
        assert want==off['full_git_blob']
        want=off['off_git_blob']
    p=args.worktree/r['path']
    actual=blob(p.read_bytes()) if p.exists() else None
    if actual!=want:failed.append((r['path'],want,actual))
print(f'{len(rows)-len(failed)}/{len(rows)} {args.condition} target paths exact')
for f in failed:print('MISMATCH',*f)
raise SystemExit(int(bool(failed)))

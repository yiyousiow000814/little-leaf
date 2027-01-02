#!/usr/bin/env python3
"""Apply the exact author texture sharing script in an isolated review checkout.

Never runs git checkout, push or deletes old sources. Verify every input SHA
before writes. Optional seed step writes verified original image bytes first
so Godot can import 14 images before any GLB rewrite. The author script itself
performs the only GLB transformation. Do not run in production.
"""
import argparse,hashlib,json,pathlib,struct,subprocess,sys
HERE=pathlib.Path(__file__).resolve().parent
def gitsha(b):return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def fail(msg):raise SystemExit("HOLD: "+msg)
def digest(path):return gitsha(path.read_bytes())
def verify_inputs(game,manifest,post=False):
 expected={r['path'][5:]:r for r in manifest['files']}
 actual={str(p.relative_to(game)).replace('\\','/') for rel in ['maiqiu_houses','house_11082','slope_homes'] for p in (game/rel).rglob('*.glb')}
 if actual!=set(expected):fail(f'GLB path mismatch missing={sorted(set(expected)-actual)} extra={sorted(actual-set(expected))}')
 for rel,row in expected.items():
  h=digest(game/rel)
  want=row['output_blob'] if post else row['old_game_blob']
  if h!=want:fail(f'{rel} expected {want}, actual {h}')
 print('GLB hashes verified',len(actual),'final' if post else 'preimage')
def check_images(game,manifest,optional=False):
 tex=game/'maiqiu_houses/tex'
 expected={r['file']:r for r in manifest['textures']}
 actual={p.name for p in tex.iterdir() if p.is_file() and p.name.lower().endswith(('.png','.jpg'))} if tex.exists() else set()
 if optional and not actual:return False
 if actual!=set(expected):fail('shared image names mismatch')
 for name,row in expected.items():
  p=tex/name
  if digest(p)!=row['git_blob']:fail('image mismatch '+name)
 print('shared image hashes verified',len(actual))
 return True
def images_of(path):
 b=path.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);buf=b[28+n:]
 for im in j.get('images',[]):
  if 'bufferView' not in im:continue
  v=j['bufferViews'][im['bufferView']];o=v.get('byteOffset',0);yield buf[o:o+v['byteLength']]
def seed(game,manifest):
 if check_images(game,manifest,True):return
 expected={r['sha256']:r for r in manifest['textures']}
 found={}
 for row in manifest['files']:
  if not row['embedded_images']:continue
  for data in images_of(game/row['path'][5:]):
   key=hashlib.sha256(data).hexdigest()
   if key in expected and key not in found:
    r=expected[key]
    if gitsha(data)!=r['git_blob']:fail('image Git blob mismatch '+r['file'])
    found[key]=data
  if len(found)==len(expected):break
 if set(found)!=set(expected):fail('not all 14 source images found')
 tex=game/'maiqiu_houses/tex';tex.mkdir(exist_ok=True)
 for key,b in found.items():
  path=tex/expected[key]['file']
  if path.exists() and path.read_bytes()!=b:fail('refuse replacing '+str(path))
  path.write_bytes(b)
 check_images(game,manifest)
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('repo',type=pathlib.Path,help='separate clean review checkout')
 ap.add_argument('--manifest',type=pathlib.Path,default=HERE/'texture_generated_manifest.json')
 ap.add_argument('--author-script',type=pathlib.Path,default=HERE/'texture_author_exact.py')
 ap.add_argument('--mode',choices=['preflight','prepare-shared','apply','verify'],required=True)
 args=ap.parse_args()
 repo=args.repo.resolve();game=repo/'game';m=json.loads(args.manifest.read_text(encoding='utf-8'))
 assert len(m['files'])==412 and m['summary']['images']==927 and len(m['textures'])==14
 if args.mode=='verify':
  verify_inputs(game,m,True);check_images(game,m);return
 verify_inputs(game,m)
 if args.mode=='preflight':check_images(game,m,True);return
 if args.mode=='prepare-shared':seed(game,m);return
 if gitsha(args.author_script.read_bytes())!=m['author_script']:fail('wrong original author script')
 check_images(game,m,True)
 rows=[r for r in m['files'] if r['source_update']]
 assert len(rows)==1
 row=rows[0];source=row['author_input_blob']
 try:
  replacement=subprocess.check_output(['git','-C',str(repo),'cat-file','blob',source])
 except subprocess.CalledProcessError:fail('author v3 Git blob missing; fetch exact approved author revision first')
 if gitsha(replacement)!=source:fail('wrong authorized v3 source')
 (repo/row['path']).write_bytes(replacement)
 subprocess.run([sys.executable,str(args.author_script.resolve()),str(game),'maiqiu_houses/tex','maiqiu_houses','house_11082','slope_homes'],check=True)
 verify_inputs(game,m,True);check_images(game,m)
 print('READY for independent full-game import and review; no commit or push.')
if __name__=='__main__':main()


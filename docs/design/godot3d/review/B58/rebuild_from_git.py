#!/usr/bin/env python3
"""Rebuild ONLY B58's ten reviewed data files into a clean output directory.

No write to the repository, branch, PR, game or user checkout. The two refs
must be locally available. All input and output Git blob IDs are pinned.
Works from Windows/macOS/Linux Python 3 with NumPy and command-line Git.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse,hashlib,json,subprocess,sys,zlib
HERE=Path(__file__).resolve().parent
LOCK=json.loads((HERE/'input-lock.json').read_text(encoding='utf-8'))
EXPECTED=json.loads((HERE/'expected-manifest.json').read_text(encoding='utf-8'))
def oid(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def git(repo,*args):return subprocess.check_output(['git','-C',str(repo),*args])
def get(repo,ref,path,expected):
    b=git(repo,'show',ref+':'+path)
    if oid(b)!=expected:raise RuntimeError(f'INPUT HASH STOP {path}: {oid(b)} expected {expected}')
    return b
def put(root,path,data):
    p=root/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
def rebuild(repo,design,base,out):
    if out.exists() and list(out.iterdir()):
        raise RuntimeError('Output must be a new, empty directory; no existing files overwritten.')
    if out==repo or repo in out.parents:
        raise RuntimeError('Select output outside the game checkout.')
    git(repo,'cat-file','-e',design+'^{commit}')
    git(repo,'cat-file','-e',base+'^{commit}')
    with TemporaryDirectory(prefix='b58-inputs-') as td:
        tmp=Path(td)
        for p,sha in LOCK['author_inputs'].items():
            put(tmp/'design',p,get(repo,design,LOCK['source_prefix']+p,sha))
        for p,sha in LOCK['runtime_inputs'].items():
            put(tmp/'runtime',p,get(repo,base,p,sha))
        print('All input Git blobs match reviewed source.')
        out.mkdir(parents=True,exist_ok=True)
        subprocess.run([sys.executable,str(HERE/'b58_build.py'),str(tmp/'runtime'),str(tmp/'design'),str(out)],check=True)
    actual=json.loads((out/'b58-candidate-manifest.json').read_text(encoding='utf-8'))
    if actual!=EXPECTED:
        print('Runtime zlib:',zlib.ZLIB_RUNTIME_VERSION, '(reviewed build uses 1.4)')
        for p,e in EXPECTED['files'].items():
            if actual['files'].get(p)!=e:print('OUTPUT DIFF',p,actual['files'].get(p),e)
        raise RuntimeError('Candidate manifest differs; STOP, do not copy files into production. Ask manager for exact archive.')
    for p,e in EXPECTED['files'].items():
        b=(out/p).read_bytes()
        if oid(b)!=e['candidate_git_blob']:raise RuntimeError('OUTPUT HASH STOP '+p)
    print('REBUILD VERIFIED: 10/10 exact candidate Git blob IDs; 9 TVs, 7 chair turns. No live checkout changed.')
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--repo',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--design',default=LOCK['design_commit'])
    p.add_argument('--base',default=LOCK['runtime_commit'])
    a=p.parse_args()
    rebuild(a.repo.resolve(),a.design,a.base,a.out.resolve())
if __name__=='__main__':main()

"""Prepare original B53/B55 only in a clean, isolated checkout; no commit/push."""
import argparse,hashlib,json,subprocess,os
from pathlib import Path

def blobhash(b):return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def blob(repo,sha):
    b=subprocess.check_output(['git','-C',str(repo),'cat-file','blob',sha]);assert blobhash(b)==sha;return b
def once(text,old,new):
    assert text.count(old)==1,old
    return text.replace(old,new)
def changes(m,regions,originals):
    assert regions and len(set(regions))==len(regions) and all(m['regions'][x]['candidate_allowed']for x in regions)
    rd='game/terrain/fleet/road.gd';ls='game/terrain/leafcar/leaf_six.gd';dr='game/terrain/leafcar/driver.gd'
    for path in (rd,ls,dr):assert blobhash(originals[path])==m['runtime_blobs'][path],path
    data={p:originals[p].decode('utf-8')for p in (rd,ls,dr)}
    data[rd]=once(data[rd],'const FINISHED = {"car_yuan":"yuan","car_xing":"xing","car_dou":"v2","car_dun":"dun"}','const FINISHED = {"car_yuan":"yuan","car_xing":"xing","car_dou":"v2","car_dun":"dun"'+''.join(f',"car_{r}":"{r}"'for r in regions)+'}')
    anchor='\t"dun": preload("res://terrain/leafcar/dun/装车.gd"),\n'
    data[ls]=once(data[ls],anchor,anchor+''.join(f'\t"{r}": preload("res://terrain/leafcar/{r}/装车.gd"),\n'for r in regions))
    anchor='\t"dun": Vector4(1.86,1.91,3.70,1.04),\n'
    def sizes(r):
        x=m['regions'][r];l,w,h=x['dimensions_lwh'];s=x['door_clearance_m']
        return f'\t"{r}": Vector4({w:.2f},{h:.2f},{l:.2f},{s:.2f}),\n'
    data[dr]=once(data[dr],anchor,anchor+''.join(sizes(r)for r in regions))
    return {p:s.encode('utf-8')for p,s in data.items()}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--regions',nargs='+',choices=['feng','jiu'],required=True);p.add_argument('--manifest',type=Path,default=Path(__file__).with_name('manifest.json'));p.add_argument('--base-ref',help='Explicit new manager base SHA; relevant baseline blobs must still all match.');p.add_argument('--apply',action='store_true',help='Write only to clean isolated checkout; otherwise dry-run');a=p.parse_args();m=json.loads(a.manifest.read_text(encoding='utf-8'));repo=a.repo.resolve()
    head=subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip()
    assert head==(a.base_ref or m['runtime_ref']),'Fresh manager head must be explicitly pinned; no silent rebase'
    assert not subprocess.check_output(['git','-C',str(repo),'status','--porcelain'],text=True).strip(),'Use clean isolated checkout'
    keys=['game/terrain/fleet/road.gd','game/terrain/leafcar/leaf_six.gd','game/terrain/leafcar/driver.gd']
    original={k:(repo/k).read_bytes()for k in keys};changed=changes(m,a.regions,original)
    # Check existing-game dependencies are the exact audited source. No old mesh, catalog, global shader, route or bus modification.
    for k,sha in (m['runtime_blobs']|m['old_material_blobs']).items():
        if k in keys:continue
        assert blobhash((repo/k).read_bytes())==sha,k
    for r in a.regions:
        d=m['regions'][r]
        for filename,sha in d['assets'].items():
            dest=d['runtime_prefix']+filename;target=repo/dest
            assert not target.exists(),f'Destination exists: {dest}'
            obj=blob(repo,sha);assert blobhash(obj)==sha
            changed[dest]=obj
    for k,v in changed.items():print(k,len(v),blobhash(v))
    print('candidate files:',len(changed),'region IDs',a.regions,'no B54')
    if a.apply:
        for k,v in changed.items():
            target=repo/k;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(v)
        print('Isolated checkout prepared. No commit or push. Import with Godot, repeat source QA, and confirm actual world.')

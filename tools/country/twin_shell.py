"""Check the actual occupied volumes before hiding a sealed neighbouring copy."""
from collections import defaultdict
import json
from pathlib import Path
import numpy as np
from doorway_walk import packet

GAME = Path(__file__).resolve().parents[2]/"game"
PAIRS = [('barley','antler'),('cedar','crane'),('persimmon','maple'),('nori','cherry'),('sail','viaduct'),('star','antler')]


def houses(area):
    folder = GAME / 'town' / area
    return json.loads((folder/'houses.json').read_bytes())['streams']


def scan(area, keys):
    vertices = defaultdict(list)
    offsets = defaultdict(list)
    for j, labels in enumerate(houses(area)):
        path = GAME/'town'/area/('houses%02d.bin'%j)
        with path.open('rb') as f:
            for material, key in labels:
                if key in keys:
                    offsets[key].append((path.relative_to(GAME).as_posix(), f.tell()))
                    vertices[key].append(np.frombuffer(packet(f),'<f4').reshape(-1,3))
                    channels = 3
                else:
                    channels = 4
                for _ in range(channels):
                    f.seek(int.from_bytes(f.read(8)[4:],'little'),1)
    return {k:(np.vstack(v).min(0),np.vstack(v).max(0),offsets[k]) for k,v in vertices.items()}


def compare():
    for owner,other in PAIRS:
        a,b = [{k for bank in houses(r) for _,k in bank if k and k>0} for r in (owner,other)]
        keep,shadow = [scan(r,a&b) for r in (owner,other)]
        for k in sorted(keep):
            first, last, parts = keep[k]
            lo, hi, old = shadow[k]
            margin = np.minimum(last,hi)-np.maximum(first,lo)
            overlap = np.maximum(0,margin)/np.maximum(.01,np.minimum(last-first,hi-lo))
            yield owner, other, k, (first+last)*.5, (lo+hi)*.5, overlap, old

def main():
    import csv
    from entry_audit import decode
    target = GAME / "terrain/places"
    gates = {}
    for pair in PAIRS:
        for region in pair:
            openings = decode(target/'entries'/(region+'.bin'),True)[0]
            gates[region] = {str(g[0]) for g in openings}
    import subprocess as sp
    names = ['麦笛村','杉下村','枫脚村','潮见村','风渡村','星川']
    specs = {}
    for (owner, _), name in zip(PAIRS,names,strict=True):
        ref='fcb84282189b6f5a164e5988619fcac5545e4450:docs/design/world/codex/'+name+'/地图/房子高度.json'
        specs[owner]={r[0] for r in json.loads(sp.check_output(['git','show',ref],cwd=GAME.parent))['房子']}
    table = {}
    samples = []
    for a,b,k,p,q,v,old in compare():
        # Check the owning survey, footprint and presence of a live entry.
        assert k in specs[a] and str(k) not in gates[b]
        confirmed = str(k) in gates[a] and str(k) not in gates[b]
        assert min(v[0],v[2])>.91 and abs(p[1]-q[1])<6, (a,b,k)
        if k not in (17182,17183,17175,17157):
            status = 'skip-sealed' if confirmed else 'skip-auxiliary'
            for path,addr in old:
                table.setdefault(path,{})[str(addr)] = k
        else:
            status = 'already-skipped'
        samples.append([a,b,k,*np.round(p[[0,2]],2),*np.round(q[[0,2]],2),round(float(min(v[0],v[2])),3),status])
    # The combined world also streams the real storage hut from outland.
    # Its doorway falls in the middle of the sealed island proxy.
    lo,hi,chunks=scan("breeze",{9867})[9867]
    assert lo[0]<6858.39<hi[0] and lo[2]<14427.77<hi[2] and len(chunks)==6
    for path,addr in chunks:
        table.setdefault(path,{})[str(addr)]=9867
    lo,hi,chunks=scan("pans",{13227})[13227]
    assert lo[0]<8904.29<hi[0] and lo[2]<10445.76<hi[2] and len(chunks)==7
    for path,addr in chunks:
        table.setdefault(path,{})[str(addr)]=13227
    # #740 7b3ac4cc: map shell 415 is the old hospital wing. 41401
    # encompasses it, ties into 414 and supplies the sole working entrance.
    wing=scan("leaf",{415,41401})
    entrances={str(g[0]) for g in decode(target/'entries/leaf.bin',True)[0]}
    assert '415' not in entrances and {'41401','414'}<=entrances
    lo,hi,chunks=wing[415]
    near,far,_=wing[41401]
    assert len(chunks)==8 and np.all(lo[[0,2]]>=near[[0,2]]-.08) and np.all(hi[[0,2]]<=far[[0,2]]+.08)
    for path,addr in chunks:
        table.setdefault(path,{})[str(addr)]=415
    assert sum(r[-1]=='skip-sealed' for r in samples)==184
    (target/'sealed.json').write_bytes((json.dumps(table,indent=1)+'\n').encode())
    docs=GAME.parent/'docs/design/godot3d/homes/round19/border'
    docs.mkdir(exist_ok=True,parents=True)
    with (docs/'sites.csv').open('w',encoding='utf-8-sig',newline='') as output:
        writer=csv.writer(output,lineterminator='\n')
        writer.writerow(['area','neighbour','id','center_x','center_z','other_x','other_z','min_axis_overlap','action'])
        writer.writerows(samples)


if __name__=='__main__':
    main()

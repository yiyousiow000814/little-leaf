"""Generate per-town shared-world wild-tree exclusions. Run after forest97.py.
Usage: python tools/country/wild_stems.py <#740 codex root>
"""
from pathlib import Path
import csv,struct,json,zlib,collections,sys,subprocess
import shapely as sh
import numpy as np

base=Path(__file__).resolve().parents[2]
docs=base/'docs/design/godot3d/homes/wildcheck'
docs.mkdir(exist_ok=True,parents=True)
root=Path(sys.argv[1])
p=base/'game/terrain/places'
def block(f):
    n,k=struct.unpack('<II',f.read(8))
    b=zlib.decompress(f.read(k))
    assert len(b)==n
    return json.loads(b)
with (p/'index.bin').open('rb') as f:
    idx=block(f)
local=collections.defaultdict(list)
with (p/'atlas.bin').open('rb') as f:
    for slug,reg in idx[1].items():
        for cell in reg[4]:
            if cell[6]!=3: continue
            f.seek(cell[7])
            for kind,trees in block(f).items():
                for x,h,y,*_ in trees:
                    local[x,y].append((slug,kind))
p=base/'game/terrain/forest97'
rural=[]
with (p/'canopy.bin').open('rb') as f:
    for key,start,length,size,groups in json.loads((p/'index.json').read_bytes())['pages']:
        f.seek(start)
        v=np.frombuffer(zlib.decompress(f.read(length)),dtype='<f4').reshape(-1,16)
        rural.append(v[:,[3,11]])
rural=np.concatenate(rural)
outside=set(map(tuple,rural.astype(float).round(2)))
source=set()
older=set()
for path in sorted(root.glob('*/地图/野树.csv')):
    for r in list(csv.reader(path.read_text(encoding='utf-8-sig').splitlines()))[1:]:
        source.add(tuple(map(float,r[:2])))
    name='ca22c245:docs/design/world/codex/'+path.relative_to(root).as_posix()
    old=subprocess.check_output(['git','show',name],cwd=base).decode('utf-8-sig')
    for r in list(csv.reader(old.splitlines()))[1:]:
        older.add(tuple(map(float,r[:2])))
assert not source-local.keys()
assert local[6446.8,15128.5]==[('breeze','palm')]
workshop={}
with (docs.parent/'grove/workshops.csv').open(encoding='utf-8-sig') as f:
    for row in csv.DictReader(f):
        workshop[float(row['X']),float(row['Z'])]=row['车坊']
assert len(workshop)==17 and not workshop.keys()-local.keys()
exclude=collections.defaultdict(list)
report=[]
def remove(slug,pos,reason):
    x,y=pos
    exclude[slug].append(round(x*10)*1000000+round(y*10))
    report.append([slug,x,y,reason])
for pos in sorted(older|source):
    stems=local[pos]
    assert len(stems)==len(set(a for a,b in stems))
    for i,(slug,kind) in enumerate(stems):
        if pos in workshop:
            report.append([slug,*pos,'车坊'+workshop[pos]+('仍在表' if pos in source else '已撤')])
        elif pos not in source:
            remove(slug,pos,'新版撤点')
        elif pos in outside:
            remove(slug,pos,'城外接管')
        elif i:
            remove(slug,pos,'同点保留'+stems[0][0])
wild=np.concatenate([rural,np.array(sorted(source-outside-workshop.keys()))])
for layer in ['路面','房子']:
    polys=sh.STRtree([sh.geometry.shape(f['geometry']) for path in root.rglob(layer+'.geojson')
                      for f in json.loads(path.read_bytes())['features']])
    pairs=polys.query(sh.points(wild),predicate='dwithin',distance=.35)
    print(layer,len(polys.geometries),len(pairs[0]))
    assert not len(pairs[0]),wild[pairs[0][:4]]
print(len(wild),len(rural),len(source),len(outside&source),len(report),collections.Counter(r[3][:4] for r in report))
with (docs/'changes.csv').open('w',encoding='utf-8-sig',newline='') as f:
    csv.writer(f,lineterminator='\n').writerows([['区域','地图x','地图y','处理'],*report])
(base/'game/look/wild_stems.json').write_bytes((json.dumps(exclude,sort_keys=True,separators=(',',':'))+'\n').encode())

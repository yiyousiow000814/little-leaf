from pathlib import Path
import zlib, json
from furnish_glb import TARGET as folder, save

def reindex():
    catalog=json.loads((folder/'catalog.json').read_bytes())
    regions={}
    missing=set()
    for path in sorted(folder.glob('*.json')):
        slug=path.stem
        bank=path.with_suffix('.bin')
        if not bank.exists():continue
        refs=set()
        data=bank.read_bytes()
        for offset,size,raw in json.loads(path.read_bytes()).values():
            packed=zlib.decompress(data[offset:offset+size])
            assert len(packed)==raw
            refs.update(obj[0] for obj in json.loads(packed)[0])
        missing.update(refs-catalog.keys())
        regions[slug]=sorted({i for key in refs if key in catalog for i in catalog[key][6]})
    assert not missing, (len(missing), sorted(missing)[:15])
    print('regions',len(regions),'max materials',max(map(len,regions.values())))
    save('regions.json',regions)

if __name__=='__main__':
    reindex()

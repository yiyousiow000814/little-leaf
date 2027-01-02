"""Read the expanded #740 district export, without repacking a legacy zip."""
from pathlib import Path
import hashlib,json

def load(directory):
    names=('麦丘村','落羽村','桥头村','东岔口','湖尾村','渡口村','南麦村')
    region=names.index(directory.name)+1
    registry=json.loads(Path(__file__).with_name('regions.json').read_text('utf8'))
    record=next(v for v in registry.values() if v[0]==region)
    files={p.name:p.read_bytes() for d in (directory/'地图',directory/'两处麦田')
           for p in d.glob('*') if p.suffix in ('.geojson','.json','.csv','.png')}
    files['说明.md']=(directory/'说明.md').read_bytes()
    digest=hashlib.sha256()
    for key in sorted(files):
        digest.update(key.encode()+b'\0'+hashlib.sha256(files[key]).digest())
    return record,files,digest.hexdigest()

from pathlib import Path
import json, zlib, sys
import interior_bake as ib
import furnish as fu
from furnish_glb import TARGET, save

def bake(base,slug):
    houses=list(ib.designs(base,slug))
    catalog=json.loads((TARGET/'catalog.json').read_bytes())
    index={}
    raw=bytearray()
    for h in houses:
        # Match the deferred named premises omitted from the interior stream.
        if slug=='oldcity' and h.get('名字'):
            continue
        key=str(h['编号'])
        assert key not in index,key
        data=fu.items(h)
        for obj in data[0]:
            assert obj[0] in catalog,(slug,key,obj[0])
        b=json.dumps(data,separators=(',',':'),ensure_ascii=False).encode()
        packed=zlib.compress(b)
        index[key]=[len(raw),len(packed),len(b)]
        raw.extend(packed)
    ib.build(base,slug)
    (TARGET/(slug+'.bin')).write_bytes(raw)
    save(slug+'.json',index)

if __name__=='__main__':
    for s in sys.argv[2:]:
        bake(Path(sys.argv[1]),s)
    import furnish_index
    furnish_index.reindex()

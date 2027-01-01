"""Build the two used B20 v3 aliases without changing the original district bank.
Usage: python tools/country/build_b20_lamps.py <approved-design-style-folder>
"""
from pathlib import Path
import json, struct, zlib, sys, hashlib
from petal_assets import load
import numpy as np
bank=Path(__file__).resolve().parents[2] / "game/terrain/petals/b20.bin"
source=Path(sys.argv[1]) / "模型"
meta={}; body=bytearray()
for style in ("沙漠绿洲_大街_低","沙漠绿洲_大街_高"):
    d={}; meta["b20_v3:"+style]=d
    for lod,folder in [("near",source),("far",source/"远")]:
        model=(folder/(style+".glb")).read_bytes()
        lights,parts=load(model,d)
        assert d.setdefault("lights",lights)==lights and lights
        d[lod]=[]
        for material,fields,faces in parts:
            d[lod].append([material,len(fields[0]),len(faces)])
            for a in fields+[faces]:body.extend(a.tobytes())
        verts=np.concatenate([p[1][0] for p in parts])
        print(style,lod,"triangles",sum(len(p[2]) for p in parts),"bounds",verts.min(axis=0),verts.max(axis=0),"sha256",hashlib.sha256(model).hexdigest())
h=json.dumps(meta,separators=(",",":"),ensure_ascii=False).encode()
bank.write_bytes(struct.pack("<II",len(h),len(body))+h+zlib.compress(body,7))
print("B20 v3 styles",len(meta),"original district bank unchanged")

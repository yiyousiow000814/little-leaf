"""Validate every newly modelled cab against the placement records."""
import csv
import json
from pathlib import Path
import struct
import zlib
import numpy as np

fleet=Path("game/terrain/fleet")
data=fleet/"coachbuilt"
records=json.loads((fleet/"catalog.json").read_bytes())
pivots=json.loads((data/"pivots.json").read_bytes())


def check(code):
    info=records[code]
    raw=(data/(code+".bin")).read_bytes()
    meshes=zlib.decompress(raw[4:])
    assert len(meshes)==struct.unpack_from("<I",raw)[0]
    cursor=0
    counts=[]
    for slot in range(2):
        parts=[]
        for k,width in enumerate((3,3,4,2,2,3,3,3)):
            size=struct.unpack_from("<I",meshes,cursor)[0]
            cursor+=4
            part=np.frombuffer(meshes,"<u4" if k>=5 else "<f4",size//4,cursor).reshape(-1,width)
            assert np.isfinite(part).all()
            parts.append(part)
            cursor+=size
        v,n,c,uv,j,*lods=parts
        assert all(len(v)==len(x) for x in (n,c,uv,j))
        for faces in lods:
            assert faces.max()<len(v) and np.ptp(j[faces],axis=1).max()==0
        if slot==0:
            assert 4 in j[:,0]
            for i,(x,r,z) in enumerate(info["axles"],1):
                for s in [-1,1]:
                    p=v[(j[:,0]==i)&(j[:,1]==s)]
                    assert abs(p[:,1].min())<.001 and abs(p[:,1].max()-2*r)<.001
                    assert abs((p[:,2].min()+p[:,2].max())/2-z)<.001
                    assert abs((p[:,0].min()+p[:,0].max())/2-x*s)<.05
            assert abs(v[:,2].min()-info["plates"][0][2])<.02
            assert abs(v[:,2].max()-info["plates"][1][2])<.02
            assert set(uv[uv[:,0]==5,1]).issuperset([1,2,3])
        counts.append([len(x) for x in lods])
    assert cursor==len(meshes)
    return np.sum(counts,axis=0).tolist()


folder=Path("docs/design/godot3d/integration")
with (folder/"road109/models.csv").open(encoding="utf8") as fp:
    rows=[r for r in list(csv.reader(fp))[1:] if not r[0].startswith("b_")]
assert len(rows)==93 and pivots.keys()<={r[0] for r in rows}
result=[]
for row in rows:
    code=row[0]
    if code in pivots:
        counts=check(code)
        state="Blender 已建初版，待验收"
    else:
        counts=["","",""]
        state="未从零重建"
    result.append([*row[:5],state,*counts,row[-1]])
with (folder/"cars93/vehicles.csv").open("w",encoding="utf8",newline="") as fp:
    out=csv.writer(fp,lineterminator="\n")
    out.writerow(["编号","地区或类型","车种","原落点记录","原位置数","重建状态","新近景面数","新中景面数","新远景面数","740原模型"])
    out.writerows(result)
print(len(pivots),"rebuilt,",len(result)-len(pivots),"remaining")

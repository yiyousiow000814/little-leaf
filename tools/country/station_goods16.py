"""Verify station frame positions, print numbers and jar placements in the archived rooms."""
import csv
import math
import json
import struct
import zlib
from collections import Counter

import audit_life as src

src.MAP = "cd169154fd521da1cc200cd86cc8f526f4f5c653"
src.GAME = "fcbcc4ecd234f5054616b0183b87294e94d0ec13"
STREET = "17655 17654 17653 17652 17651 17657 17656 17448 17449 17450 17451 17452".split()
COLORS = ["a35748","668a87","d1a352","62829c"]


def unpack(data):
    n=4+struct.unpack_from("<I",data)[0]
    return json.loads(data[4:n]),memoryview(data)[n:]


def check(db):
    game = src.ROOT / "game/town"
    idx,raw = unpack((game/"interior_data/leaf.bin").read_bytes())
    plans = {x[0]:x for x in idx}
    fixes,_ = unpack((game/"stair_fixes.bin").read_bytes())
    out = []
    for path in db.maps:
        if not path.startswith("小叶镇/房子设计/房子/") or not path.endswith(".json"):continue
        data = db.spec(path)
        for h in data.values() if isinstance(data,dict) else data:
            key = str(h["编号"])
            if key not in STREET:continue
            assert "leaf/"+key not in fixes
            r=plans[key]
            cfg,bank=unpack(zlib.decompress(raw[r[8]:r[8]+r[9]]))
            boxes=struct.iter_unpack("<20f",bank[:cfg[0][0]*80])
            frames=[p for p in boxes if round(255*p[15])==9]
            for floor in h["里面"]:
                for room in floor["房间"]:
                    for q in room.get("画",[]):
                        dye=COLORS[q["图"]]
                        uv=[q["u"],q["v"],q["宽"],q["高"]]
                        p,=[p for p in frames if math.dist(uv,[p[3],-p[11],-p[8],p[5]])<.001 and
                            bytes(round(255*v) for v in p[16:19]).hex()==dye]
                        frames.remove(p)
                        out.append([key,floor["层"],room["名"],q["图"],dye,*uv,round(p[7],3)])
            assert not frames
    assert len(out)==57 and {r[0] for r in out}==set(STREET)
    assert Counter(f[0] for f in src.furniture(db,"leaf")("17451") if f[2]==0 and (
        "jars" in f[0] or "药柜" in f[0]))==Counter({"药柜墙_A@叶":2,"货架_jars@叶":1,"货桌_jars@叶":1,"柜台_jars@叶":1})
    with (src.ROOT/src.BASE/"station16/goods/frames.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow("编号 楼层 房间 图 调色码 右 深 宽 高 中心标高".split())
        w.writerows(sorted(out))
    print(len(out),Counter(r[3] for r in out))


if __name__=="__main__":
    db=src.Reader()
    try:
        check(db)
    finally:
        db.close()

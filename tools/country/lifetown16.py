"""Cross-check room stair anchors against #740, excluding the station and prior rows."""
import csv
import json
import math
import struct
import zlib
from collections import Counter
from functools import lru_cache
from pathlib import Path

import audit_life as src

src.MAP = "cd169154fd521da1cc200cd86cc8f526f4f5c653"
src.GAME = "fcbcc4ecd234f5054616b0183b87294e94d0ec13"
DEST = src.ROOT / src.BASE / "lifetown16"
HERBS = "楼梯扶手上也绑满了草，走过去会香。"


def unpack(data):
    n = struct.unpack_from("<I", data)[0] + 4
    return json.loads(data[4:n]), memoryview(data)[n:]


def anchor(h, slug, raw, loc):
    # Use the same local wall and rod dimensions as stair_life.gd.
    payload = zlib.decompress(raw[loc[8]:loc[8]+loc[9]])
    assert len(payload) == loc[10]
    config, data = unpack(payload)
    boxes, rods = config[0][:2]
    assert slug == "snow"
    stair = h["里面"][0]["上楼"]
    rows = [p for p in struct.iter_unpack("<20f",data[80*boxes:80*(boxes+rods)])
            if abs(p[5]-.18)<.0001 and abs(math.hypot(p[1],p[9])-.26)<.0001
            and abs(math.hypot(p[0],p[4],p[8])-.07)<.0001]
    count = len(rows)
    for leg in stair["段"]:
        x, v = leg["起"]
        ux, uv = math.cos(math.radians(leg["朝"])), math.sin(math.radians(leg["朝"]))
        for j in range(1,leg["级数"]):
            dx, dv = x+ux*j*leg["深"], v+uv*j*leg["深"]
            height = .85 + (leg["从"]+j+.5)*stair["每级高"]
            row, = [p for p in rows if abs(p[7]-height)<.001 and
                    math.dist((p[3],-p[11]), (dx-uv*.465,dv+ux*.465))<.001 and
                    math.dist((p[1],-p[9]), (ux*.26,uv*.26))<.001]
            rows.remove(row)
    assert not rows
    return f"{len(stair['段'])} 段扶手共 {count} 个挂点，首段晾 3 束"


def run(db):
    source = db.rows("lifenext/ledger.csv")
    old = [tuple(r[:3]) for r in source if r[4]!="待查"]
    for f in ["lifetown15","lifeouter15"]:
        old.extend(tuple(r[:3]) for r in db.rows(f+"/ledger.csv"))
    assert len(set(old))==len(old)==156
    todo = [r for r in source if r[0]!="城外" and tuple(r[:3]) not in old]
    assert len(todo)==3777
    slugs = {a:s for a,s,*_ in db.rows("wheat/traces.csv")}
    shots = json.loads(Path(__file__).with_name("lifetown16_views.json").read_text())
    patches = [unpack(db.raw(db.game[f+".bin"]))[0] for f in ["entry_rooms","stair_fixes"]]

    @lru_cache(None)
    def houses(path):
        data = db.spec(path)
        return list(data.values()) if isinstance(data,dict) else data

    @lru_cache(None)
    def plans(slug):
        rows, raw = unpack(db.raw(db.game[f"interior_data/{slug}.bin"]))
        return {x[0]:x for x in rows}, raw

    result = []
    for a,k,num,s,_,_,_,path,*_ in todo:
        if "楼梯" not in s or "站前街" in path:
            continue
        matching = [h for h in houses(path) if str(h["编号"])==k]
        h, = [h for h in matching if h.get("痕迹",[])[int(num)-1:int(num)]==[s]]
        if h.get("街")=="站前街":
            continue
        slug = slugs[a]
        idx, raw = plans(slug)
        loc = idx[k]
        floors, steps = loc[11], loc[14]
        n = len(h["里面"])
        shot = why = ""
        if len(matching)>1:
            state = "同号多栋"
            why = "须另核主楼与附楼"
        elif n!=floors:
            state = "设计层数与索引不符"
        elif floors==1:
            state = "仅一层" if steps==0 else "一层带台阶"
            why = (h.get("阁楼") or {}).get("用","") if isinstance(h.get("阁楼"),dict) else ""
        elif s == HERBS and k=="2567":
            assert not any(slug+"/"+k in p for p in patches)
            why = anchor(h, slug, raw, loc)
            state = "晾草，未做气味"
            shot = "Herbs"+k
            assert shots.pop(shot)[:2]==[slug,k]
            shot += ".jpg"
            for path0 in [DEST,DEST/"before"]:
                assert (path0/shot).stat().st_size>3000
        else:
            state = "多层，故事参考"
        result.append([a,k,num,s,state,n,floors,steps,why,shot,path,loc[1],loc[3]])
    assert not shots
    assert len(result)==len({tuple(r[:3]) for r in result})
    with (DEST/"ledger.csv").open("w",encoding="utf-8-sig",newline="") as f:
        writer = csv.writer(f,lineterminator="\n")
        writer.writerow("地区 编号 句序 设计原句 结论 设计层数 实装索引层数 索引级数含入户 依据或阁楼注 实拍 文件 门面东 门面南".split())
        writer.writerows(result)
    print(len(result), Counter(r[4] for r in result))


if __name__=="__main__":
    reader = src.Reader()
    try:
        run(reader)
    finally:
        reader.close()

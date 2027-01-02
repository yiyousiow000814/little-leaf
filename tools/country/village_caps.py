"""Recover surveyed floor space and internal door from #740, without replacing source meshes."""
import argparse
from pathlib import Path
import numpy as np

import through_walk
from crane_flights import trim
from flight_clearance import GAME, append, dw, encode, meshes

REVISION = "29ae677d"
SHEAVES = {401:4755385, 16624:12102500, 8019:9813760}
WAREHOUSE = 2484


def plan(region, key):
    with (GAME / f"town/interior_data/{region}.bin").open("rb") as fp:
        return next(r for r in dw.header(fp) if int(r[0]) == key)


def design(db, region, key):
    source = db.designs(region)[str(key)][4]
    houses = db.read(source)
    rows = houses.values() if isinstance(houses,dict) else houses
    return next(h for h in rows if int(h["编号"]) == key)


def cap(db, key, patches):
    # The old foundation continues 42 cm above the design floor. Keep the
    # full perimeter inside and beyond the wall, including both door lips.
    home = plan("sheaves",key)
    record = design(db,"千层湾",key)
    assert record["位置"]["一楼地板海拔"] == home[2]
    assert record["宽"] == home[7] and record["深"] == home[6]
    _,_,addr,data = next(meshes("sheaves",[key],["Stone"]))
    assert addr == ("town/sheaves/houses00.bin",SHEAVES[key])
    top = np.all(np.abs(data[:,:,1]-home[2]-.42)<.002,axis=1)
    assert top.any() and np.all(np.abs(data[top,:,4])>.999)
    # .11 m reveal is behind the design lining, which starts at .20 or .40 m.
    width = home[7] / 2 - .11
    depth = home[6]
    mask = np.zeros(len(data),dtype=bool)
    mask[top],fragments = trim(data[top],home,[((-width,.11,.41),(width,depth-.11,.43))])
    assert mask.any() and np.all(top[mask])
    append(patches,addr,data,mask,fragments)


def warehouse(db, patches):
    # The front shed ends at v=2.40, the rear hall begins at v=2.22. Its
    # surveyed internal door pierces both shells and both foundation lips.
    home = plan("dongcha",WAREHOUSE)
    floor = design(db,"东岔口",WAREHOUSE)["里面"][0]
    door, = floor["内门"]
    assert door == {"向":"u","在":2.2,"中":-17.85,"宽":.95,"高":2.15,"种":"门"}
    assert [r["范围"] for r in floor["房间"]][:2] == [[-18.6,.4,18.6,2.],[ -18.64,2.4,18.56,13.82]]
    left = door["中"] - door["宽"]/2
    right = door["中"] + door["宽"]/2
    path = "wheat/dongcha/homes.bin"
    with (GAME/path).open("rb") as fp:
        for offset,expected in [(936659,24),(937124,34)]:
            fp.seek(offset)
            data = np.concatenate([np.frombuffer(dw.packet(fp),"<f4").reshape(-1,3,n)
                                  for n in (3,3,4)],axis=2)
            assert len(data) == expected
            mask,pieces = trim(data,home,[((left,2.04,-.01),(right,2.48,door["高"]))])
            assert mask.any()
            append(patches,(path,offset),data,mask,pieces)


def build(target, ids):
    through_walk.REV = REVISION
    db = through_walk.Source()
    patches = {}
    try:
        for key in ids:
            if key == WAREHOUSE:
                warehouse(db,patches)
            else:
                cap(db,key,patches)
    finally:
        db.close()
    target.write_bytes(encode([],patches))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    parser.add_argument("--ids",type=int,nargs="+",default=[*SHEAVES, WAREHOUSE])
    args = parser.parse_args()
    build(args.out,args.ids)

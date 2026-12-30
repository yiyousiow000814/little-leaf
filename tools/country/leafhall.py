"""Bake the 13308 transfer slab and the stair to 13310 from the #740 revision."""
from pathlib import Path
import json
import struct
import zlib
import numpy as np
from rail_halls import Hall, INK, LEAF, STONE

TARGET = Path("game/terrain/places")


def rooms():
    # The old furniture stream includes its own uncut floor and collision.
    with Path("game/town/interior_data/leaf.bin").open("rb") as f:
        n, = struct.unpack("<I", f.read(4))
        p = next(p for p in json.loads(f.read(n)) if p[0]=="13308")
        f.seek(p[8],1)
        data = zlib.decompress(f.read(p[9]))
    n, = struct.unpack("<I",data[:4])
    cfg=json.loads(data[4:4+n])
    assert cfg[0] == [29,99,0,33,33] and cfg[1]==[[0,0]]
    cfg[0][0] -= 1
    cfg[1]=[]
    header=json.dumps(cfg,separators=(",",":")).encode()
    return struct.pack("<I",len(header))+header+data[n+4+80:]


def bridge():
    h = Hall.__new__(Hall)
    h.faces, h.paint, h.slug = [], [], "leaf"
    h.origin = np.array([9311.,70.1,7109.])
    h.basis = np.array([[0,0,1],[1,0,0],[0,1,0]])
    h.slab(-7.1,.14,7.1,42.08,-.35,0,"c9c2ae")
    h.slab(-7.1,42.08,-1.1,43.9,-.35,0,"c9c2ae")
    h.slab(1.65,42.08,7.1,43.9,-.35,0,"c9c2ae")
    h.steps((.275,44.32,-1.4),(.275,42.08,0),2.75,8,rails=False)
    for side,x in [(-1,-1.1),(1,1.65)]:
        # Support the trim without superimposing a horizontal balustrade
        # on the raking stair rail. Seal the haunches below the landing.
        t, e = x - .065*side, x+.045*side
        h.beam((x,42.08,-.066),(x,44.32,-1.466),.14,.25,"a9a194")
        h.rail((t,42.08,0),(t,44.32,-1.4))
        h.rail((e,42.28,0),(e,43.8,0))
        a,b = sorted([e-.05,e+.05])
        h.solid([(a,42.17,-.07),(b,42.17,-.07),(b,43.93,-1.16),(a,43.93,-1.16)],
                [(a,42.17,-.018),(b,42.17,-.018),(b,43.93,-.018),(a,43.93,-.018)],"bda788")
        # Jamb and return at the east, retaining a single opening in both shells.
        h.slab(x-.04,43.82,x+.04,44.29,-1.4,1.64,LEAF)
    h.slab(-1.14,43.82,1.69,44.29,1.53,1.65,INK)
    h.slab(-3.95,-.28,3.95,.14,-.16,.007,STONE)
    return h.bake()


if __name__ == "__main__":
    (TARGET/"leafhall.bin").write_bytes(bridge())
    (TARGET/"leafhall_room.bin").write_bytes(rooms())

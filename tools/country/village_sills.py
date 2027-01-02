"""Replay the seven-step frontage and restore the first floor at 7981."""
from pathlib import Path
import argparse
import numpy as np
import through_walk as walk
from flight_clearance import meshes, append, encode
from village_caps import plan, design
from crane_flights import trim


def fish(db, out):
    key = 7981
    rec = design(db, "千层湾", key)
    home = plan("sheaves",key)
    assert rec["位置"]["台阶走向"] == "沿着墙往左下"
    assert rec["位置"]["门前台阶"] == 7
    assert rec["位置"]["一楼地板海拔"] == home[2] == 4.10
    _,_,addr,data = next(meshes("sheaves",[key],["Stone"]))
    assert addr == ("town/sheaves/houses00.bin",6808171)
    # As for 8019, cut the top of the obsolete solid only within the room.
    top = np.all(np.abs(data[:,:,1]-home[2]-.42)<.002,axis=1)
    w = rec["宽"]/2 - .11
    mask = np.zeros(len(data),dtype=bool)
    mask[top],pieces = trim(data[top],home,[((-w,.11,.41),(w,rec["深"]-.11,.43))])
    assert mask.any()
    # The hinged shop window projects 1.12 m over the old flight. Extend
    # the stone treads, not the hardware, leaving 1.05 m of clear passage.
    # Remove the shorter duplicate stone sill at the same elevation.
    t = data[22:118].copy()
    assert np.allclose(t.reshape(8,12,3,10)[:,:,:,1].max((1,2)),4.12-.17*np.arange(8))
    dx,dz = -home[5],home[4]
    d = (t[:,:,0]-home[1])*dx + (t[:,:,2]-home[3])*dz
    assert np.all((abs(d-1.10)<.005)|(abs(d)<.005))
    t[:,:,0] += dx*1.07*(d>.5)
    t[:,:,2] += dz*1.07*(d>.5)
    mask[10:118] = True
    pieces.extend(t)
    append(out,addr,data,mask,pieces)


def tea(db,out):
    # The red-brick approach used the whole interior elevation at its
    # end, then dropped 20 cm onto the first *interior* step. Meet
    # the actual first step (F1 minus two 17 cm risers) instead.
    floor = next(row[1] for row in db.read("桥头村/地图/房子高度.json")["房子"] if row[0]==2012)
    assert floor == 78.72
    home = plan("qiaotou",2012)
    addr = ("wheat/qiaotou/village.bin",3443219)
    from forecourts import packet
    data = packet(*addr)
    assert len(data)==2976
    dx,dz = data[:,:,0]-7758.618, data[:,:,2]-5032.878
    u = dx*home[4]+dz*home[5]
    v = dx*home[5]-dz*home[4]
    sel=(abs(u)<1.05)&(v> -1.50)&(v<.08)
    mask=sel.any(axis=1)
    assert mask.any()
    assert np.max(data[:,:,1][sel])<floor
    data[:,:,1][sel]=floor-.34+np.minimum(0,v[sel])*.083
    tri=data[mask]
    normal=np.cross(tri[:,1,:3]-tri[:,0,:3],tri[:,2,:3]-tri[:,0,:3])
    normal/=np.linalg.norm(normal,axis=1)[:,None]
    normal[normal[:,1]<0]*=-1.
    tri[:,:,3:6]=normal[:,None]
    append(out,addr,data,mask,list(tri))


def build(target):
    walk.REV = "37e10e89"
    db = walk.Source()
    patches = {}
    try:
        fish(db,patches)
        tea(db,patches)
    finally:
        db.close()
    target.write_bytes(encode([],patches))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    build(parser.parse_args().out)

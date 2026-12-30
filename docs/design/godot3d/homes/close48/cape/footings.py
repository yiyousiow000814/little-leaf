"""Retain existing paving heights and triangles at four Cape approaches."""
import json
import struct
import zlib
from pathlib import Path

import numpy as np

BASE = Path("game/terrain")
PAVE = BASE/"paving"
CAPE = BASE/"cape"
ANCHORS = json.loads((CAPE/"index.json").read_bytes())["anchors"]
AREAS = {
    "12183": (-3.65, 3.65, .04, 3.8),
    "12186": (-3.8, 3.8, .04, 3.5),
    "2021": (-2.38, 3.65, .0, 1.41),
    "12187": (-3., 1.5, 2.58, 4.85),
}


def patches(key):
    x, _, z, _, _, theta = ANCHORS[key][:6]
    c, s = np.cos(theta), np.sin(theta)
    a,b,d,e = AREAS[key]
    for name,x0,z0,x1,z1,start,size,_,count in struct.iter_unpack("<4s4f4I",(PAVE/"index.bin").read_bytes()):
        if x1<x-7 or x0>x+7 or z1<z-7 or z0>z+7:
            continue
        with (PAVE/(name.decode().strip("\x00")+".bin")).open("rb") as f:
            f.seek(start)
            payload = zlib.decompress(f.read(size))
        points = np.frombuffer(payload,"<f4",count*3).reshape(-1,3)
        indices = np.frombuffer(payload,"<u4",offset=count*20).reshape(-1,3)
        xy = (points[:,[0,2]]-[x,z]) @ np.array([[c,-s],[s,c]])
        triangles = xy[indices]
        low, high = triangles.min(1), triangles.max(1)
        mask = (low[:,0]<=b)&(high[:,0]>=a)&(low[:,1]<=e)&(high[:,1]>=d)
        t = points[indices[mask]]
        # Vertical kerbs should not be treated as a floor by the step probe.
        normals = np.cross(t[:,2]-t[:,0],t[:,1]-t[:,0])
        keep = np.abs(normals[:,1])>.75*np.linalg.norm(normals,axis=1)
        if keep.any():
            yield t[keep]


if __name__=="__main__":
    out = []
    for key in AREAS:
        tri = np.concatenate(list(patches(key)))
        print(key,len(tri),tri.min((0,1)),tri.max((0,1)))
        out.append(tri)
    (CAPE/"footings.bin").write_bytes(np.concatenate(out).astype("<f4").tobytes())

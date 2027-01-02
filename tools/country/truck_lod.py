"""Bake Godot distance levels from Blender exports, keeping each joint separate."""
from pathlib import Path
import json
import struct
import sys
import zlib

import meshoptimizer as opt
import numpy as np


def simplify(vertices,normals,col,uv,joints,faces,ratio,error):
    result=[]
    groups=np.column_stack([joints,uv,col[:,:3]])[faces[:,0]]
    keys,lookup=np.unique(groups,axis=0,return_inverse=True)
    for i,key in enumerate(keys):
        q=faces[lookup.ravel()==i].ravel()
        if key[2]==5:
            result.append(q)
            continue
        unique,index=np.unique(vertices[q],axis=0,return_inverse=True)
        src=index.ravel().astype(np.uint32)
        dst=np.empty_like(q)
        count=opt.simplify(dst,src,unique,target_index_count=max(3,int(len(q)*ratio)),
                           target_error=error,options=opt.SIMPLIFY_PRUNE)
        if not count:
            result.append(q)
            continue
        # Redirect only within the same material and rigid part.
        sel=dst[:count]
        ids=np.empty(len(unique),dtype=q.dtype)
        ids[src]=q
        chosen=ids[sel]
        # At a hard edge, pick the split vertex best aligned to this face.
        points=vertices[chosen].reshape(-1,3,3)
        n=np.cross(points[:,2]-points[:,0],points[:,1]-points[:,0]).repeat(3,axis=0)
        score=(n*normals[chosen]).sum(axis=1)
        order=np.argsort(src)
        first=np.searchsorted(src[order],sel)
        for j in range(6):
            idx=order[np.minimum(first+j,len(src)-1)]
            alt=q[idx]
            dot=(n*normals[alt]).sum(axis=1)
            better=(src[idx]==sel)&(dot>score)
            chosen[better]=alt[better]
            score[better]=dot[better]
        result.append(chosen)
    return np.concatenate(result).reshape(-1,3)


def bake(path):
    raw=zlib.decompress(path.read_bytes()[4:])
    at=0
    blocks=[]
    for i,width in enumerate((3,3,4,2,2,3,3,3)):
        length,=struct.unpack_from("<I",raw,at)
        blocks.append(np.frombuffer(raw,"<f4" if i<5 else "<u4",length//4,at+4).reshape(-1,width))
        at+=4+length
    vertices,normals,col,uv,joints,near,mid,far=blocks
    mid=simplify(vertices,normals,col,uv,joints,mid,.38,.003)
    far=simplify(vertices,normals,col,uv,joints,far,.15,.009)
    out=b"".join(struct.pack("<I",a.nbytes)+a.tobytes() for a in [*blocks[:6],mid,far])+raw[at:]
    print(path.stem,len(near),len(mid),len(far))
    return struct.pack("<I",len(out))+zlib.compress(out,7)


if __name__=="__main__":
    source=Path(sys.argv[1])/"raw"
    target=Path("game/terrain/fleet/coachbuilt")
    target.mkdir(exist_ok=True)
    for name in json.loads((source/"pivots.json").read_bytes()):
        (target/(name+".bin")).write_bytes(bake(source/(name+".bin")))
    (target/"pivots.json").write_bytes((source/"pivots.json").read_text("utf8").encode())

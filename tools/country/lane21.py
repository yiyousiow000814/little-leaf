"""Fit one dry stone street to its existing kerbs, 11735–11744 only."""
from pathlib import Path
import json, struct, subprocess, zlib
import numpy as np
from lane26 import OUT, project, block

DATA = "f26bba9460cd2b59f3e03df3bc123d21b6a07e30:docs/design/world/codex/桥头村/地图/道路.geojson"
ROAD = json.loads(subprocess.check_output(["git","-c","gc.auto=0","show",DATA]))["features"][21]
assert ROAD["properties"] == {"kind":"lane","width":4.2}
AXIS = np.asarray(ROAD["geometry"]["coordinates"])
SOURCE = "wheat/qiaotou/village.bin"
SETS = {
    2421085: {"d4ba93":0},  # gravel, no forecourts or driveways
    2799965: {"e2cfac":1},  # flags
    3562761: {"f1dfb8":2, "aa9476":3},  # coping and riser
}


def read(offset):
    with (Path("game")/SOURCE).open("rb") as f:
        f.seek(offset)
        tri = np.frombuffer(block(f),"<f4").reshape(-1,3,3)
        block(f)
        colors = np.round(np.frombuffer(block(f),"<f4").reshape(-1,3,4)[:,0,:3]*255).astype(int)
    # The place loader has already trimmed entrance landings. The selected
    # faces must be addressed after that split, not in the raw village file.
    with Path("game/terrain/places/reveals.bin").open("rb") as f:
        slot = json.loads(f.read(struct.unpack("<I",f.read(4))[0])).get(SOURCE,{}).get(str(offset))
        if slot:
            count,cursor,added,runs = slot
            assert len(tri)==count
            f.seek(cursor,1)
            extra = np.frombuffer(f.read(added*36),"<f4").reshape(-1,3,3)
            f.seek(added*36,1)
            paints = np.frombuffer(f.read(added*48),"<f4").reshape(-1,3,4)
            tri = np.concatenate([tri[a:b] for a,b in runs]+[extra])
            colors = np.concatenate([colors[a:b] for a,b in runs]+[np.round(paints[:,0,:3]*255).astype(int)])
    return tri[:,:,[0,2]],colors


def ramp(x,a,b):
    t = np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)


def borders():
    # Stations increase NW. Facing that way there are three distinct kerbs,
    # the left side continuous and the right interrupted by the lane 22 mouth.
    tri, colors = read(3562761)
    q = np.unique(tri[(colors==[170,148,118]).all(1)].reshape(-1,2),axis=0)
    local = q[((q>AXIS.min(0)-7)&(q<AXIS.max(0)+7)).all(1)]
    s,d = project(local,AXIS).T
    def strip(mask):
        active = mask & (s>20)&(s<150.)
        line = local[active][np.argsort(s[active])]
        line = line[np.r_[True,np.linalg.norm(np.diff(line,axis=0),axis=1)>.08]]
        assert np.max(np.linalg.norm(np.diff(line,axis=0),axis=1)) < 1.65
        return line
    left = strip((d<0)&(d>-2.65))
    near = strip((d>0)&(s<72.8)&(d<np.where(s<71.2,2.65,5.12)))
    far = strip((d>0)&(s>=76.52)&(d<np.where(s<77.72,4.65,2.65)))
    return left,near,far


def bake():
    strips = borders()
    header = {}
    payload = bytearray()
    for offset, palette in SETS.items():
        tri,colors = read(offset)
        centers = tri.mean(1)
        keep = ((centers>AXIS.min(0)-6)&(centers<AXIS.max(0)+6)).all(1)
        arc = np.zeros((len(tri),3,2))
        arc[keep] = project(tri[keep].reshape(-1,2),AXIS).reshape(-1,3,2)
        s,d = arc.mean(1).T
        mode = np.full(len(tri),-1)
        for hexcode,n in palette.items():
            hit = (s>21.5)&(s<148.5)&(abs(d)<4.94)&(colors==list(bytes.fromhex(hexcode))).all(1)
            mode[hit] = n
            print(offset,n,hit.sum())
        ids = np.flatnonzero(mode>=0)
        uv = arc[ids].reshape(-1,2).copy()
        s,d = uv.T.copy()
        points = tri[ids].reshape(-1,2)
        flags = np.repeat(mode[ids],3)
        weight = ramp(s,23.,29.)*ramp(s,147.,140.)
        # Return to original finish at the inner line of the side street.
        mouth = ramp(s,68.,71.5)*ramp(s,81.,77.5)
        if offset==2421085:
            uv[:,1]=project(points,strips[0])[:,1]-2.1
            weight *= 1.-ramp(s,67.,70.)*ramp(s,83.,79.)*ramp(uv[:,1],.87,2.03)
        else:
            weight *= 1.-mouth*ramp(d,2.05,3.65)
            weight *= ramp(abs(d),4.68,4.53)
            for k,selection in enumerate((d<0,(d>=0)&(s<74.),(d>=0)&(s>=74.))):
                st = project(points[selection],strips[k])
                st[:,1] *= -1. if k==0 else 1.
                uv[selection]=st
            # At the tightest turns right at the mouth, fade before any lap.
            assert np.ptp(uv.reshape(-1,3,2)[:,:,0],axis=1)[weight.reshape(-1,3).min(1)>.3].max()<2.25
        packed = ids.astype("<i4").tobytes()+uv.astype("<f4").tobytes()+np.c_[flags,weight].astype("<f4").tobytes()
        compressed = zlib.compress(packed,9)
        header[str(offset)] = [len(tri),len(ids),len(payload),len(compressed)]
        payload.extend(compressed)
    meta = json.dumps({SOURCE:header},separators=(',',':')).encode()
    (OUT/'lane21.bin').write_bytes(struct.pack('<I',len(meta))+meta+payload)


if __name__=="__main__":
    bake()

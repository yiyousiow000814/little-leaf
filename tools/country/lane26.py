"""Fit a hand-selected length of existing lane to its arc-length coordinates.
Run from the checkout root. No positions or traffic coordinates are rebuilt.
"""
from pathlib import Path
import json, struct, subprocess, zlib
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter

OUT = Path("game/terrain/hand")
DATA = "f26bba94:docs/design/world/codex/麦丘村/地图/道路.geojson"
STREET = json.loads(subprocess.check_output(["git","-c","gc.auto=0","show",DATA]))["features"][26]
assert STREET["properties"] == {"kind":"lane","width":4.2}
SURFACES = [
    ("wheat/village.bin",5008170,"e2cfac",1),
    ("wheat/village.bin",5735881,"f1dfb8",2),
    ("wheat/village.bin",5735881,"aa9476",3),
    ("terrain/places/junctions.bin",6514775,"d4ba93",0),
]


def block(f):
    raw, size = struct.unpack("<II",f.read(8))
    return zlib.decompress(f.read(size))


def project(q,axis):
    run = np.r_[0.,np.cumsum(np.linalg.norm(np.diff(axis,axis=0),axis=1))]
    curve = CubicSpline(run,axis)
    stations = np.arange(0.,run[-1],.06)
    _, close = cKDTree(curve(stations)).query(q)
    s = stations[close]
    for _ in range(3):
        v = curve(s,1)
        s += np.sum((q-curve(s))*v,axis=1) / np.sum(v*v,axis=1)
        np.clip(s,0.,run[-1],out=s)
    v = curve(s,1)
    v /= np.linalg.norm(v,axis=1)[:,None]
    d = np.sum((q-curve(s))*v[:,::-1]*[-1,1],axis=1)
    return np.c_[s,d]


def curb_lines(axis):
    # The existing kerb is offset subtly from the map at both bends.
    # Fit to the actual vertical face at the road edge, not a guessed offset.
    with Path("game/wheat/village.bin").open("rb") as f:
        f.seek(5735881)
        pos = np.frombuffer(block(f),"<f4").reshape(-1,3)
        block(f)
        tint = np.round(np.frombuffer(block(f),"<f4").reshape(-1,4)[:,:3]*255).astype(int)
    q = pos[np.all(tint==[170,148,118],axis=1)][:,[0,2]]
    q = q[np.all((q>axis.min(0)-6)&(q<axis.max(0)+6),axis=1)]
    s,d = project(np.unique(q,axis=0),axis).T
    for sign in (-1,1):
        line = (s>8)&(s<126)&(abs(d*sign-2.1)<.6)
        order = np.argsort(s[line])
        yield s[line][order], d[line][order]


def bake():
    axis = np.array(STREET['geometry']['coordinates'])
    left,right = curb_lines(axis)
    header = {}
    bits = bytearray()
    for source,offset in dict.fromkeys((s,p) for s,p,_,_ in SURFACES):
        with (Path("game")/source).open("rb") as f:
            f.seek(offset)
            tri = np.frombuffer(block(f),"<f4").reshape(-1,3,3)
            block(f)
            colors = np.round(np.frombuffer(block(f),"<f4").reshape(-1,3,4)[:,0,:3]*255).astype(int)
        centre = tri.mean(1)[:,[0,2]]
        region = np.all((centre>axis.min(0)-6)&(centre<axis.max(0)+6),axis=1)
        uv = np.zeros((len(tri),3,2))
        uv[region] = project(tri[region].reshape(-1,3)[:,[0,2]],axis).reshape(-1,3,2)
        s,d = uv.mean(1).T
        modes = np.full(len(tri),-1)
        for path,key,colour,style in SURFACES:
            if (path,key)!=(source,offset):
                continue
            hit = (s>12)&(s<124)&(abs(d)<4.63)&np.all(colors==list(bytes.fromhex(colour)),axis=1)
            modes[hit] = style
            print(path,key,style,hit.sum())
        ids = np.flatnonzero(modes>=0)
        assert len(ids) and np.max(np.ptp(uv[ids,:,0],axis=1))<2.
        u,v = uv[ids].transpose(2,0,1)
        l,r = np.interp(u,*left), np.interp(u,*right)
        v -= (l+r)*.5
        far = np.maximum(abs(v)-.85,0.)
        v -= np.sign(v)*np.clip(far/.9,0.,1.)*((r-l)*.5-2.1)
        uv[ids,:,1] = v
        idx = ids.astype("<i4").tobytes()
        st = uv[ids].astype('<f4').tobytes()
        flags = np.repeat(np.c_[modes[ids],np.zeros(len(ids))],3,axis=0)
        data = idx+st+flags.astype('<f4').tobytes()
        compressed = zlib.compress(data,9)
        header.setdefault(source,{})[str(offset)] = [len(tri),len(ids),len(bits),len(compressed)]
        bits.extend(compressed)
    meta = json.dumps(header,separators=(',',':')).encode()
    (OUT/'lane26.bin').write_bytes(struct.pack('<I',len(meta))+meta+bits)


def grain():
    # Tileable fine sand, mineral veins, soft aggregate and weathering.
    rng=np.random.default_rng(26)
    def band(radius):
        a=gaussian_filter(rng.normal(size=(512,512)),radius,mode='wrap')
        return a/a.std()
    grit = band(.68)
    pebble = np.clip((band(1.38)-1.26)*1.7,0,1)
    mineral = .58*band(4.)+.31*band(15.)+.24*band(1.7)
    tint = .61*band(25.)+.54*band(64.)
    rgba = np.stack((.5+grit*.16,pebble,.5+mineral*.22,.5+tint*.2),axis=2)
    (OUT/'lane_grain.bin').write_bytes(zlib.compress(np.clip(rgba*255,0,255).astype('u1').tobytes(),9))


if __name__=="__main__":
    bake()
    grain()

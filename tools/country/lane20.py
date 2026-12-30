"""20号巷（12309—12316）. Re-use the captured triangle positions and route fitter.
Road coordinates belong to the finished road, not to a replacement mesh.
"""
from pathlib import Path
import json, struct, subprocess, zlib
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from lane26 import OUT, project, block

DATA = "f26bba9460cd2b59f3e03df3bc123d21b6a07e30:docs/design/world/codex/落羽村/地图/道路.geojson"
ROAD = json.loads(subprocess.check_output(["git","-c","gc.auto=0","show",DATA]))["features"][20]
assert ROAD["properties"] == {"kind":"lane","width":4.2}
AXIS = np.asarray(ROAD["geometry"]["coordinates"])
SOURCE = "wheat/luoyu/village.bin"
SETS = {
    2777932: {"989992":4},  # asphalt within the 20/21 overlap, never beyond
    3128365: {"d4ba93":0},  # gravel only, not the parking or plots
    3664013: {"e2cfac":1},  # paving
    4539853: {"f1dfb8":2, "aa9476":3}, # coping and its side
}


def read(offset):
    with (Path("game")/SOURCE).open("rb") as f:
        f.seek(offset)
        tri = np.frombuffer(block(f),"<f4").reshape(-1,3,3)
        block(f)
        colors = np.round(np.frombuffer(block(f),"<f4").reshape(-1,3,4)[:,0,:3]*255).astype(int)
    return tri[:,:,[0,2]],colors


def ramp(x,a,b):
    t = np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)


def borders():
    # Measure both sides independently including the turns at the mouth of 21.
    tri, colors = read(4539853)
    q = np.unique(tri[(colors==[170,148,118]).all(1)].reshape(-1,2),axis=0)
    local = q[((q>AXIS.min(0)-7)&(q<AXIS.max(0)+7)).all(1)]
    s,d = project(local,AXIS).T
    top = (s>17)&(s<148)
    def points(mask):
        p = local[top & mask][np.argsort(s[top & mask])]
        # Very short bevels must not introduce a kink in the spline.
        p = p[np.r_[True,np.linalg.norm(np.diff(p,axis=0),axis=1)>.09]]
        assert np.max(np.linalg.norm(np.diff(p,axis=0),axis=1)) < 1.65
        return p
    left = points((d<0)&(d>-2.65))
    near = points((d>0)&(s<114.16)&(d<np.where(s<111.6,2.65,5.03)))
    far = points((d>0)&(s>120.99)&(d<np.where(s<124.,4.89,2.65)))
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
            hit = (s>22)&(s<145.9)&(abs(d)<4.95)&(colors==list(bytes.fromhex(hexcode))).all(1)
            if n==4:
                hit &= (s>111.)&(s<124.)&(d<2.8)
            mode[hit] = n
            print(offset,n,hit.sum())
        ids = np.flatnonzero(mode>=0)
        uv = arc[ids].reshape(-1,2).copy()
        s,d = uv.T.copy()
        points = tri[ids].reshape(-1,2)
        flags = np.repeat(mode[ids],3)
        weight = ramp(s,24.,32.)*ramp(s,144.,140.)
        # Do not carry this street finish across the side road or the track.
        mouth = ramp(s,108.,112.)*ramp(s,127.,123.)
        weight *= 1.-mouth*ramp(d,2.35,4.22)
        weight *= ramp(abs(d),4.78,4.51)
        if offset==2777932:
            # Take only triangles touching the shared mouth of the junction;
            # fragments across lane 20's width are further clipped in shader.
            uv[:,1] = project(points,strips[0])[:,1]-2.1
        elif offset==3128365:
            # Measure the flush stone thresholds from the actual asphalt joins.
            uv[:,0]=3.
            for start,end,sign in [(111.60,111.80,-1.),(123.60,123.8,1.)]:
                x = (s>start)&(s<end)
                line = np.unique(points[x],axis=0)
                assert len(line)>=4
                mid = line[0]
                normal = (line[-1]-mid)[::-1]*np.array([-1.,1.])
                normal /= np.linalg.norm(normal)
                normal *= np.sign(normal[0])*sign
                dist = (points-mid)@normal
                assert abs(dist[x]).min()<.001 and dist[x].min()>-.001
                near = abs(s-start)<4.
                uv[near,0] = 1.+np.maximum(dist[near],0.)
            # The continuous kerb remains the datum across the junction mouth.
            delta = project(points,strips[0])[:,1]
            uv[:,1]=delta-2.1
        else:
            for k,mask in enumerate((d<0,(d>=0)&(s<117.),(d>=0)&(s>=117.))):
                if not mask.any():
                    continue
                st = project(points[mask],strips[k])
                st[:,1] *= -1. if k==0 else 1.
                uv[mask]=st
            # A multi-metre UV jump indicates an incorrectly captured corner.
            assert np.ptp(uv.reshape(-1,3,2)[:,:,0],axis=1)[weight.reshape(-1,3).min(1)>.45].max()<2.2
        idx = ids.astype("<i4").tobytes()
        packed = idx+uv.astype("<f4").tobytes()+np.c_[flags,weight].astype("<f4").tobytes()
        compressed = zlib.compress(packed,9)
        header[str(offset)] = [len(tri),len(ids),len(payload),len(compressed)]
        payload.extend(compressed)
    meta = json.dumps({SOURCE:header},separators=(',',':')).encode()
    (OUT/'lane20.bin').write_bytes(struct.pack('<I',len(meta))+meta+payload)


def gravel():
    # One three-metre repeat of screened aggregate, ranging from stone chips
    # to the 14 cm nominal pieces, in pale limestone and a fine sand binder.
    rng = np.random.default_rng(20)
    def noise(radius):
        a = gaussian_filter(rng.normal(size=(512,512)),radius,mode="wrap")
        return a/a.std()
    q = np.indices((512,512)).transpose(1,2,0)/512.
    q += np.stack([noise(6.)*.0027+noise(1.3)*.0007 for _ in range(2)],axis=2)
    stones = rng.uniform(0.,1.,(500,2))
    dist,idx = cKDTree(stones,boxsize=1.).query(q,k=2)
    r = rng.uniform(.028,.078,len(stones))[idx[:,:,0]]
    space = np.minimum((dist[:,:,1]-dist[:,:,0])*1.5,r-dist[:,:,0]*3.)
    bead = ramp(space,-.002,.012)
    grain = noise(.92)
    color = (.36+.27*rng.random(len(stones))[idx[:,:,0]])*bead+.29*(1.-bead)
    texture = np.stack([color,bead,.5+.16*grain,.5+.17*noise(8.)],axis=2)
    (OUT/"lane_shingle.bin").write_bytes(zlib.compress(np.clip(texture*255,0,255).astype("u1").tobytes(),9))


if __name__=="__main__":
    bake()
    gravel()

"""Notch the surveyed fence, screen and hedge across a small set of gates.
Usage: python tools/country/entry_rails.py INPUT_YARD_BIN CLIP_DLL
"""
from pathlib import Path
import ctypes,sys
import numpy as np
import entry
from entry_audit import decode
from entry_finish import encode

# The last two numbers restrict the cut to the span of the obstructing rail.
GATES=[
 ('canopy','15614','Timber',-.91,-.61),
 ('canopy','5228','Timber',-.85,-.60),
 ('cloud','4674','Timber',-.06,.18),
 ('cloud','4772','Stone',-.10,.16),
 ('crane','14842','Stone',-.05,.18),
 ('leaf','622','Shrubs',-.75,.14),
]

def trim(raw,prior,gate,lib):
    spans,parts=prior
    assert all(i==-1 for i,v in parts)
    skip=np.zeros(len(raw),bool)
    for a,b in zip(spans[::2],spans[1::2]):skip[a:b]=True
    idx=np.flatnonzero(~skip)
    v=np.concatenate([raw[idx]]+[q for _,q in parts])
    ptr=lambda t:ctypes.c_void_p(t.ctypes.data)
    points,normals,tints=(np.ascontiguousarray(a) for a in (v[:,:,:3],v[:,:,3:6],v[:,:,6:]))
    cut=np.zeros(len(v),'<i4')
    out=np.empty((65536,3,10),'<f4')
    tags=np.empty(len(out),'<i4')
    n=lib.clip(len(v),ptr(points),ptr(normals),ptr(tints),1,ptr(gate),ptr(cut),len(out),ptr(out),ptr(tags))
    assert n>=0
    if not n:return
    skip[idx[cut[:len(idx)]!=0]]=True
    kept=np.concatenate([v[len(idx):][cut[len(idx):]==0],out[:n][tags[:n]==0]])
    return np.flatnonzero(np.diff(np.r_[0,skip,0])).tolist(),[(-1,kept)]

def build(source,library):
    lib=ctypes.CDLL(str(library))
    gates,patches=decode(source,True)
    for zone,key,material,start,end in GATES:
        folder=entry.base/zone
        entries,_=decode(entry.out/(zone+'.bin'))
        q,=[r for r in entries if r[0]==key]
        x,y,z,c,s,w=q[1:7]
        frame=np.array([x,y-.91,z,c,s,min(1.08,w+.03),2.86,start,end],'<f8')
        for i,stream in enumerate(entry.places.read_json(folder/'yards.json')['streams']):
            path=folder/f'yards{i:02d}.bin'
            with path.open('rb') as fp:
                for label,owner in stream:
                    token=(path.relative_to(entry.ROOT/'game').as_posix(),fp.tell())
                    if label!=material:
                        for _ in range(4):entry.places.read(fp,False)
                        continue
                    p,n,c=(entry.places.read(fp)for _ in range(3))
                    assert entry.places.read(fp,False)==0
                    v=p.reshape(-1,3)
                    if (abs(v[:,0]-x).min()>4 or abs(v[:,2]-z).min()>4):continue
                    raw=np.column_stack((v,n.reshape(-1,3),c.reshape(-1,4))).reshape(-1,3,10)
                    new=trim(raw,patches.get(token,([],[])),frame,lib)
                    if new:
                        print(zone,key,token)
                        patches[token]=new
    tmp=entry.out.parent/'yard_fix.tmp'
    tmp.write_bytes(encode(gates,patches))
    tmp.replace(entry.out.parent/'yard_fix.bin')

if __name__=='__main__':build(*map(Path,sys.argv[1:]))

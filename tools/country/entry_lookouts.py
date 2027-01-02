"""Fit a moving panel to the surveyed top station of each lookout flight."""
import ctypes
from pathlib import Path
import sys
import numpy as np
import entry
from entry_arch import replace,timber,PLACES
from entry_audit import decode
from entry_finish import encode

def bake(lib,slug,key,height,width,paint,ledger):
    src=PLACES/'entries'/(slug+'.bin')
    gates,patches=decode(src,True)
    pose=entry.interiors(slug)[key]
    x,_,z,c,s=pose[1:6]
    idx=next((i for i,q in enumerate(gates)if q[0]==key),len(gates))
    # The original fishing tower trim crosses the player's head clearance.
    # Fit a 1.78 m opening under the eaves; retain the measured sill height.
    gates[idx:idx+1]=[[key,x,height,z,c,s,width,1.78,0,.13]]
    frame=np.array([x,height,z,c,s,width+.02,1.819,-.36,1.15],'<f8')
    basis=np.array([[c,0,s],[0,1,0],[s,0,-c]])
    origin=np.array([x,height,z])
    def panel(u,h,d,w,r,t,color):
        return timber(origin,basis,(u,h,d),(w,r,t),color)
    leaf=[panel(0,.894,.021,width-.041,1.747,.064,paint)]
    for u in (-.38,-.19,0,.19,.38):
        leaf.append(panel(u*width,.893,-.013,.012,1.738,.013,'6d5746'))
    for h in (.16,1.602):
        leaf.append(panel(0,h,-.025,width-.05,.083,.033,'6e5441'))
    leaf.append(panel(width*.34,1.01,-.08,.058,.067,.109,'b79054'))
    folder=entry.base/slug
    out=np.empty((65536,3,10),'<f4')
    tags=np.empty(len(out),'<i4')
    ptr=lambda a:ctypes.c_void_p(a.ctypes.data)
    for i,stream in enumerate(entry.places.read_json(folder/'houses.json')['streams']):
        path=folder/f'houses{i:02d}.bin'
        with path.open('rb') as f:
            for label,owner in stream:
                token=path.relative_to(entry.ROOT/'game').as_posix(),f.tell()
                if str(owner)!=key:
                    for _ in range(4):entry.places.read(f,False)
                    continue
                xyz,norm,tint=(entry.places.read(f)for _ in range(3))
                assert not entry.places.read(f,False)
                cut=np.zeros(len(xyz)//9,'<i4')
                n=lib.clip(len(cut),ptr(xyz),ptr(norm),ptr(tint),1,ptr(frame),ptr(cut),len(out),ptr(out),ptr(tags))
                assert n>=0
                if not n:continue
                parts=[]
                if leaf and label=='Joinery':
                    parts.append((idx,np.concatenate(leaf)))
                    leaf=[]
                static=out[:n][tags[:n]==0]
                if len(static):parts.append((-1,static))
                patches[token]=np.flatnonzero(np.diff(np.r_[0,cut,0])).tolist(),parts
    assert not leaf
    blob=encode(gates,patches)
    replace(src,blob)
    row=next(r for r in ledger if r[0]==slug)
    row[1:]=[len(gates),len({i for _,parts in patches.values() for i,_ in parts if i>=0}),len(blob)]

if __name__=='__main__':
    lib=ctypes.CDLL(str(Path(sys.argv[1]).resolve()))
    path=entry.out/'ledger.json'
    ledger=entry.places.read_json(path)
    bake(lib,'fishnet','2119',8.6,.85,'f4ecd8',ledger)
    bake(lib,'resin','2121',19.3,.9,'8a4a34',ledger)
    import json
    replace(path,(json.dumps(ledger,indent=1)+'\n').encode())
    print(entry.verify(entry.out))
